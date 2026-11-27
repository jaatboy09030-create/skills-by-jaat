---
name: idiot-lighting-manager
description: "Execute a lighting plan (IdiotLightingGuide.md) or a 'make it look like this reference' request in a measured iterate-and-critique loop: apply a batch, screenshot from the game camera, measure against targets, have an independent critic subagent compare, repeat until the targets are met, then update project docs. Use when the user requests IdiotLightingManager, or wants lighting matched/fixed end to end. Part 3 of the Idiot Lighting series (IdiotLightingAudit -> IdiotLightingGuide -> Manager); with no guide it runs the audit and guide steps first."
---

# IdiotLightingManager

Own the result: the shot must measurably match its target, not just look closer. Workers and critics produce evidence; you decide. A critic report or a single nice screenshot is not completion.

Series:
1. **IdiotLightingAudit** — `~/.claude/skills/idiot-lighting-audit/SKILL.md`
2. **IdiotLightingGuide** — `~/.claude/skills/idiot-lighting-guide/SKILL.md` (holds `references/principles.md`, `godot.md`, `library/`)
3. **IdiotLightingManager** (this)

Tool: `python -I ~/.claude/skills/idiot-lighting-audit/scripts/measure.py RENDER --ref REF --out DIR --label vN [--regions regions.json]`

## 1. Load or build the contract

- If `IdiotLightingGuide.md` exists for this shot: read it fully; it is the contract (targets, batches, isolation, acceptance).
- If only `IdiotLightingAudit.md` exists: follow IdiotLightingGuide to write the guide first.
- If neither: run IdiotLightingAudit, then IdiotLightingGuide. Confirm with the user which shot the reference is for before touching anything.
- Read project instructions (e.g. CLAUDE.md, MEMORY folders) and the shared `principles.md`.

## 2. Baseline

Capture the shot from the game camera at target resolution (project screenshot flag or a small dev hook). Measure it as `v0`. Capture **every other shot that shares the environment/lights** as well (e.g. the title screen) so you can prove you did not break them. Record test commands the project already has.

## 3. The loop (per batch)

1. **Apply** the batch exactly as written (or, for small edits, do it yourself). Keep old values for rollback.
2. **Capture** the shot (and the shared shots every few batches).
3. **Measure** against the reference: `--label vN`. Compare the numbers to the batch's expected deltas and the target table.
4. **Look** at the side by side and the `_values.png` notan yourself.
5. **Decide**: keep, adjust (one parameter, smaller step), or roll back. Change one variable at a time when a target overshoots.
6. **Log** in a compact ledger: version, changes, key metrics, decision.

Every 2–3 batches, or when progress stalls, **spawn an independent critic subagent** with only: the reference path, the latest render path, `measure.py`, and `principles.md`. Ask for a ranked, measured list of remaining differences and concrete fixes. Do not tell it what you changed or expect. Treat its list as evidence: verify each claim against the images and scene before acting; reject claims the measurements contradict.

Parallel workers are worth it only for independent content (e.g. one models a prop in Blender while another rewrites a sky shader) on separate files; give each a self-contained packet (goal, files it owns, acceptance numbers, do-not-touch list). Lighting values that interact stay with you.

## 4. When settings alone cannot close a gap

If a target will not move after two honest attempts, stop pushing sliders. Classify it as a content gap (missing prop, wrong geometry, needs a texture/particle system/model), estimate cost, and either do it (if in scope and the user wants it) or report it.

## 5. Acceptance

Done when:
- All target-table rows are within tolerance; the brightness ranking and eye path match.
- The "must read" list is visibly true in the side by side.
- Desaturated check: the focal point is the brightest thing.
- Shared shots unchanged (or changes listed and accepted).
- Project tests still pass.
Save the final side by side (e.g. `compare_final.png`) and the measurement report.

## 6. Report and remember

- Update the project's docs/changelog/memory as the project requires (what changed, where, why, the per-shot look if any, new gotchas).
- Tell the user plainly: what now matches (with the key numbers: mean, dark %, ranking), what still differs and why (content gaps), what was not verified (e.g. played in motion, other resolutions), and nothing committed unless they asked.
- Add any new gotcha that cost an iteration to `~/.claude/skills/idiot-lighting-guide/references/godot.md` (or `principles.md` if engine-independent), so the series keeps learning.
