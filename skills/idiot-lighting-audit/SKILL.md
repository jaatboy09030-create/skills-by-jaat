---
name: idiot-lighting-audit
description: "Audit the lighting, colour and composition of a game/3D scene against a reference image or against established art-direction principles, and write one measured, evidence-backed report. Use when the user requests IdiotLightingAudit, says a scene 'doesn't look like the reference', asks why lighting looks flat/washed out/muddy, or wants a lighting critique. Part 1 of the Idiot Lighting series (Audit -> IdiotLightingGuide -> IdiotLightingManager). Reviews and reports; does not change the scene."
---

# IdiotLightingAudit

Find out exactly why a rendered shot does not look like its target and write every substantiated gap into one Markdown report, ranked by visual impact, with numbers. The most common failure this skill exists to prevent: matching the *layout* of a reference, then declaring it close while value, light direction and colour are completely different. Measure; never eyeball a match.

This is part 1 of the series:
1. **IdiotLightingAudit** (this) — measure and diagnose. Output: `IdiotLightingAudit.md`.
2. **IdiotLightingGuide** — turn the audit into an exact, ordered fix plan with targets. Output: `IdiotLightingGuide.md`.
3. **IdiotLightingManager** — execute the guide in a measured loop with critic subagents until targets are met.
Run them in order for a full pass; each can also run alone.

Shared knowledge (read before judging):
- `~/.claude/skills/idiot-lighting-guide/references/principles.md` — the 34 agreed rules and common mistakes.
- `~/.claude/skills/idiot-lighting-guide/references/godot.md` — engine settings and gotchas.
- `~/.claude/skills/idiot-lighting-guide/references/library/01–10` — full research (read the relevant file when a finding needs depth).

Measuring tool: `~/.claude/skills/idiot-lighting-audit/scripts/measure.py` (Pillow; see its docstring).

## Output and mutation boundary

Default report: `IdiotLightingAudit.md` in the project root (or the user's location; use a shot-specific name if one exists for another shot). Put measurement images in a sibling folder (e.g. `lighting_audit/`). Do not edit scenes, materials, shaders or settings; temporary screenshots and measurements only. Running the game with a screenshot flag is fine; changing project files is not.

## 1. Pin down the shot and the target

1. **Which shot is the reference for?** Title screen, first gameplay view, a cutscene? If ambiguous, ask — a past failure was applying a gameplay reference to the title. Record the scene, camera node, and how to reproduce the frame (dev flag, timestamp, player position).
2. **Collect the target**: the reference image(s), any mock-ups, and the user's own words about mood. With no reference, audit against `principles.md` and the stated mood.
3. **Write the one-line feeling** the shot must carry; it settles disputes later.
4. Record engine, renderer, tonemapper, resolution, and whether the title/gameplay share one environment.

## 2. Capture the render correctly

- Render from the **game camera at the target framing and resolution**, not the editor viewport. Use or add a screenshot path the project already has; if none exists, note it as a gap and capture what you can.
- Capture the moment the reference depicts (after fades, with particles settled).
- If framing differs, note it — composition gaps are findings too — but also crop/align for region comparison.

## 3. Measure

Run: `python -I ~/.claude/skills/idiot-lighting-audit/scripts/measure.py RENDER --ref REFERENCE --out lighting_audit --label v1`
Add a `regions.json` naming the subject's parts (sky, subject wall, focal point, foreground ground, left/right framing, key props) as frame fractions. Record from the output:
- Whole frame: mean, median, % dark, % bright, % crushed, % clipped.
- Per region: luminance, hex, hue, saturation — and the difference.
- Brightest spots in order: does the eye land on the same thing in both?
- The `_values.png` notan: do the light/dark shapes match?
Also measure framing: where the horizon, subject base/top, and key edges sit as % of frame height/width.

## 4. Diagnose causes, not symptoms

For each measured gap, find the mechanism in the scene (open the actual environment, lights, materials). Use the principle checks:
- **Light direction**: is the subject lit from the camera side (moon/fill/ambient/GI bounce) when the reference backlights it? This is the most common root cause of a "flat, bright wall".
- **Hierarchy**: write the reference's brightness ranking and the render's. Which element is out of order?
- **Value budget**: mean/dark% vs the reference; which regions carry the excess?
- **Hue family**: cool shadows teal/slate vs violet; warm practicals saturated only at the focal point; coloured vs crushed blacks.
- **Atmosphere**: fog density/anisotropy causing haze; missing local density for shafts.
- **Practicals**: glass emissive? cast light separate? shadows toward camera (backlight) or filled in by a camera-side light?
- **Materials**: pure-white snow, missing wetness, wrong paint colour, emissive too hot.
- **Composition**: camera height/distance/FOV, framing devices, accent placement, text band.
- **Missing elements**: things in the reference that do not exist in the scene (props, particles, sky features). Mark these separately as content gaps, with cost (geometry/modelling vs settings).
A cause is confirmed only when you found the setting/node responsible; otherwise label it a hypothesis.

## 5. Optional independent critic

For an unanchored read, spawn one subagent with only the two image paths, `measure.py`, and `principles.md`, asking for its own ranked difference list. Merge its findings, noting agreements and disagreements. Do not give it your conclusions.

## 6. Write the report

`IdiotLightingAudit.md`:
1. **Shot & target** — what, where, how to reproduce, the one-line feeling, side-by-side image link.
2. **Scoreboard** — whole-frame metrics table (render / reference / diff) and the brightness ranking comparison.
3. **Findings**, ranked by visual impact. Each: ID (L-01…), region/element, measured gap (numbers), cause (confirmed/hypothesis, with file/node/setting), the principle it breaks (cite `principles.md` number), fix direction with a target value, cost (setting / material / shader / geometry / new asset).
4. **Content gaps** — elements missing entirely.
5. **What already matches** — so later work does not break it.
6. **Coverage & limits** — what was not inspected (other shots sharing the environment, animated elements, other resolutions).

Finish by telling the user the top 5 findings in plain language, and that **IdiotLightingGuide** turns the report into a fix plan.
