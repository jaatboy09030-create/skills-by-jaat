---
name: idiot-lighting-guide
description: "Turn a lighting audit (or a reference image plus a goal) into one execution-ready lighting plan: exact settings, light placements, material/shader changes, ordered steps, and measurable acceptance targets per step. Use when the user requests IdiotLightingGuide, wants a plan to match a reference look, or to improve/fix the lighting, colour or mood of a scene without guesswork. Part 2 of the Idiot Lighting series (IdiotLightingAudit -> Guide -> IdiotLightingManager). Holds the series' research library. Produces the plan; does not apply it."
---

# IdiotLightingGuide

Write one Markdown plan that another agent (or IdiotLightingManager) can execute with no art-direction decisions left to make. You do the diagnosis, design and value choices; the executor applies the listed changes and checks the listed targets. Every step must be measurable, because "looks better" is how lighting work drifts.

Series:
1. **IdiotLightingAudit** — measures and diagnoses (`IdiotLightingAudit.md`).
2. **IdiotLightingGuide** (this) — the plan (`IdiotLightingGuide.md`).
3. **IdiotLightingManager** — executes the plan in a measured loop.

Knowledge in this skill (read what the plan needs):
- `references/principles.md` — the agreed rules, value budgets, Kelvin palette, common mistakes. Read always.
- `references/godot.md` — engine settings, light recipes, per-shot looks, gotchas. Read for Godot; translate for other engines.
- `references/library/` — the full research (~47k words, ~510 sources):
  01 night fundamentals · 02 AAA case studies · 03 indie/narrative case studies · 04 composition & focal points · 05 colour script & grading · 06 atmosphere, fog, god rays, particles · 07 practical lights, windows, lanterns, wet stone · 08 night sky, moon, clouds · 09 Godot 4 implementation · 10 winter & snow. Open the file for the topic you are planning; cite it in the plan.

## Deliverable and scope

Write `IdiotLightingGuide.md` in the project root unless told otherwise (shot-specific name if another exists). One file: goals, targets, every change, order, checks. Do not edit the project. If no `IdiotLightingAudit.md` exists for this shot, either run the audit steps yourself (measure with `~/.claude/skills/idiot-lighting-audit/scripts/measure.py`) or ask the user to run IdiotLightingAudit first; never plan from an unmeasured impression.

## 1. Lock the brief

- Shot, camera, how to capture it, reference image(s), the one-line feeling.
- **Isolation**: does this shot share an environment/lights with other shots? If yes, the plan must use a per-shot look (store/apply/restore, see `godot.md`) or state explicitly which other shots will change and that the user accepted it.
- Hard constraints: performance budget, platforms, things the user said must not change, assets that cannot be remodelled.

## 2. Set measurable targets

From the reference measurements, write a target table:
- Whole frame: mean luminance, % dark, % bright, crushed % (with tolerance, e.g. ±2).
- Named regions: luminance and hue family (e.g. "subject wall 12–15, hue 200–215").
- **Brightness ranking** in order (the eye path).
- Framing: horizon, subject base/top, subject width as % of frame (±2%).
- A short "must read" list (e.g. "picket shadows reach the camera", "every window lit, dimmer than the door").

## 3. Design the light plan

Work in this order (each layer depends on the previous):
1. **Framing/camera** (position, height, FOV, pitch) — composition first (library/04).
2. **Kill wrong light**: camera-side fills, excess ambient, GI bounce, fog haze (library/01, 06).
3. **Key and counter-light**: dominant focal light; moon/back light direction and colour (library/01, 08).
4. **Practicals**: each glow (emissive) and each cast light separately, with position, colour (K and RGB), energy, range, attenuation, shadow, size, cull mask (library/07).
5. **Materials**: snow, wet surfaces, paint, glass, emissive levels (library/10, 07).
6. **Atmosphere**: fog values, local volumes, god-ray method, particles (library/06).
7. **Sky** if visible (library/08).
8. **Grade last**: tonemap contrast/white, exposure lock, LUT, vignette (library/05).
9. **Content additions** (props, models, particle systems) as separate, optional, costed items.

For every change give: file/node/property, current value, new value, why (principle number or library file), and expected effect on the measured targets.

## 4. Order it into checkpointed steps

Group changes into small batches (2–6 changes) in the order above. After each batch: the capture command, the measure command, and which targets must have moved and in which direction. Mark batches that are independent (can be done in parallel by separate workers, touching different files) vs dependent. Include rollback notes (old values) for every change.

## 5. Verification and stop conditions

- Final acceptance = all target-table rows within tolerance + ranking matches + the "must read" list confirmed in the side-by-side + desaturated check (focal point is brightest) + other shots unchanged (or listed).
- Regression checks: project tests, other shots sharing the environment, performance if relevant.
- Stop conditions: a target that cannot be met with settings alone becomes a content gap with a recommended asset/modelling task, not more slider pushing.

## 6. Write the guide

`IdiotLightingGuide.md`: brief → targets → isolation strategy → batches (each with changes table, capture, measure, expected deltas, rollback) → content gaps → final acceptance → sources (principle numbers, library files). Tell the user the plan's headline in a few lines and that **IdiotLightingManager** can execute it.
