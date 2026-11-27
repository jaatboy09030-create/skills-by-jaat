"""Measure a render against a reference image (or a render on its own) for lighting work.

Usage:
  python measure.py RENDER [--ref REFERENCE] [--out DIR] [--regions regions.json] [--label NAME]

Writes to DIR (default: ./lighting_measure):
  <label>_compare.png   reference | render side by side (render only, if no reference)
  <label>_values.png    both images as greyscale with a 3-band posterise (the notan / value read)
  <label>_stats.md      a Markdown table of the numbers below
  <label>_stats.json    the same numbers, machine-readable

Numbers (per image):
  - mean / median luminance (0-100), % dark (<25%), % mid, % bright (>75%), % crushed (<2%), % clipped (>98%)
  - a 3x3 grid of regions plus any named regions: mean luminance, mean hex colour, hue (deg), saturation
  - the 8 brightest blobs (where the eye goes first), as % of frame (x, y) and their luminance
With --ref, each row also shows the render-minus-reference difference.

Named regions file (optional), fractions of the frame:
  {"sky": [0, 0, 1, 0.3], "house": [0.27, 0.25, 0.73, 0.62], "door": [0.47, 0.48, 0.53, 0.62]}

Needs Pillow; uses numpy when it is installed (faster) but works without it.
"""
import argparse
import colorsys
import json
import os
import sys

from PIL import Image, ImageFilter, ImageOps

W, H = 640, 360  # analysis resolution (both images are resized to this)


def load(path):
    im = Image.open(path).convert("RGB")
    return im.resize((W, H), Image.LANCZOS)


def lum_list(im):
    g = im.convert("L")
    try:
        return list(g.get_flattened_data())
    except AttributeError:
        return list(g.getdata())


def global_stats(im):
    px = lum_list(im)
    n = len(px)
    s = sorted(px)
    pct = lambda cond: round(100.0 * sum(1 for p in px if cond(p)) / n, 1)
    return {
        "mean": round(sum(px) / n / 2.55, 1),
        "median": round(s[n // 2] / 2.55, 1),
        "dark_pct": pct(lambda p: p < 64),
        "mid_pct": pct(lambda p: 64 <= p <= 191),
        "bright_pct": pct(lambda p: p > 191),
        "crushed_pct": pct(lambda p: p < 5),
        "clipped_pct": pct(lambda p: p > 250),
    }


def region_stats(im, box):
    x0, y0, x1, y1 = box
    c = im.crop((int(x0 * W), int(y0 * H), max(int(x1 * W), int(x0 * W) + 1), max(int(y1 * H), int(y0 * H) + 1)))
    small = c.resize((1, 1), Image.BOX).getpixel((0, 0))
    r, g, b = [v / 255 for v in small]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    lum = sum(lum_list(c)) / max(1, c.width * c.height) / 2.55
    return {
        "lum": round(lum, 1),
        "hex": "#%02x%02x%02x" % small,
        "hue": round(h * 360),
        "sat": round(s, 2),
    }


def grid_regions():
    names = [["top-left", "top", "top-right"], ["left", "centre", "right"], ["bottom-left", "bottom", "bottom-right"]]
    out = {}
    for j in range(3):
        for i in range(3):
            out[names[j][i]] = [i / 3, j / 3, (i + 1) / 3, (j + 1) / 3]
    return out


def bright_spots(im, count=8):
    g = im.convert("L").filter(ImageFilter.GaussianBlur(4))
    px = lum_list(g)
    taken = []
    order = sorted(range(len(px)), key=lambda i: -px[i])
    for i in order:
        x, y = i % W, i // W
        if all((x - tx) ** 2 + (y - ty) ** 2 > 40 ** 2 for tx, ty, _ in taken):
            taken.append((x, y, px[i]))
            if len(taken) >= count:
                break
    return [{"x_pct": round(100 * x / W), "y_pct": round(100 * y / H), "lum": round(v / 2.55)} for x, y, v in taken]


def notan(im):
    g = ImageOps.grayscale(im)
    return g.point(lambda p: 0 if p < 64 else (128 if p < 170 else 255))


def measure(im, regions):
    return {
        "global": global_stats(im),
        "regions": {k: region_stats(im, v) for k, v in regions.items()},
        "bright_spots": bright_spots(im),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("render")
    ap.add_argument("--ref")
    ap.add_argument("--out", default="lighting_measure")
    ap.add_argument("--regions")
    ap.add_argument("--label", default="measure")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    regions = grid_regions()
    if a.regions:
        with open(a.regions, encoding="utf-8") as f:
            regions.update(json.load(f))

    ren = load(a.render)
    ref = load(a.ref) if a.ref else None
    result = {"render": measure(ren, regions)}
    if ref is not None:
        result["reference"] = measure(ref, regions)

    # images
    if ref is not None:
        cmp_ = Image.new("RGB", (W * 2, H)); cmp_.paste(ref, (0, 0)); cmp_.paste(ren, (W, 0))
        val = Image.new("L", (W * 2, H)); val.paste(notan(ref), (0, 0)); val.paste(notan(ren), (W, 0))
    else:
        cmp_, val = ren, notan(ren)
    cmp_.save(os.path.join(a.out, a.label + "_compare.png"))
    val.save(os.path.join(a.out, a.label + "_values.png"))

    # markdown
    lines = ["# Lighting measurements: %s" % a.label, ""]
    rg, fg = result["render"]["global"], result.get("reference", {}).get("global")
    lines += ["## Whole frame", "", "| Metric | Render | Reference | Diff |", "|---|---|---|---|"]
    for k in rg:
        rv = rg[k]; fv = fg[k] if fg else ""
        d = "%+.1f" % (rv - fv) if fg else ""
        lines.append("| %s | %s | %s | %s |" % (k, rv, fv, d))
    lines += ["", "## Regions (lum 0-100, hex, hue deg, sat 0-1)", "",
              "| Region | Render | Reference | Lum diff |", "|---|---|---|---|"]
    for k, r in result["render"]["regions"].items():
        f = result.get("reference", {}).get("regions", {}).get(k)
        fmt = lambda s: "%s %s h%d s%.2f" % (s["lum"], s["hex"], s["hue"], s["sat"])
        lines.append("| %s | %s | %s | %s |" % (k, fmt(r), fmt(f) if f else "", "%+.1f" % (r["lum"] - f["lum"]) if f else ""))
    lines += ["", "## Brightest spots (where the eye lands, in order)", ""]
    for name in ("render", "reference"):
        if name in result:
            sp = ", ".join("(%d%%, %d%%) %d" % (s["x_pct"], s["y_pct"], s["lum"]) for s in result[name]["bright_spots"])
            lines.append("- **%s:** %s" % (name, sp))
    with open(os.path.join(a.out, a.label + "_stats.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(a.out, a.label + "_stats.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1)
    print("\n".join(lines))


if __name__ == "__main__":
    sys.exit(main())
