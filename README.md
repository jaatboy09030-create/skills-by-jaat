# Skills by Jaat

Claude Code skills for game art direction: **lighting** and **VFX**, built on deep research (about 870 cited sources across two 10-report studies). Godot 4 first, with principles that apply to any engine.

## The skills

### Lighting series (run in order, or each on its own)
| Skill | Say | What it does | Output |
|---|---|---|---|
| [`idiot-lighting-audit`](skills/idiot-lighting-audit/SKILL.md) | "IdiotLightingAudit", "why doesn't this look like the reference" | Pins down which shot the reference belongs to and captures that shot from the game camera. Measures it against the reference (brightness, how much of the frame is dark, region colours, where the eye lands, a light/dark pattern view) and finds the setting causing each gap. Changes nothing. | `IdiotLightingAudit.md` |
| [`idiot-lighting-guide`](skills/idiot-lighting-guide/SKILL.md) | "IdiotLightingGuide" | Turns the audit into an exact plan: target numbers, every light, material and setting change with old and new values, ordered batches, a check after each batch, rollback notes. Holds the lighting research library. | `IdiotLightingGuide.md` |
| [`idiot-lighting-manager`](skills/idiot-lighting-manager/SKILL.md) | "IdiotLightingManager" | Executes the plan in a loop (apply → screenshot → measure → decide), with independent critic agents and protection for other shots. Stops when the targets are met. | The finished shot |

Shared parts:
- [`measure.py`](skills/idiot-lighting-audit/scripts/measure.py): compares a render with a reference (Pillow).
- [`principles.md`](skills/idiot-lighting-guide/references/principles.md): 34 lighting rules.
- [`godot.md`](skills/idiot-lighting-guide/references/godot.md): Godot 4 settings, recipes and gotchas.
- 10 research reports (~510 sources): night fundamentals, AAA and indie case studies, composition, colour and grading, atmosphere, practical lights, night skies, Godot 4 lighting, snow.

### VFX
| Skill | Say | What it does |
|---|---|---|
| [`idiot-vfx`](skills/idiot-vfx/SKILL.md) | "IdiotVFX", "make/improve this effect", "hits don't feel impactful" | Covers the full pro loop: brief, design on paper (timing, layers, values, impact-frame channels), grey block-in, building in Godot (one reusable effect shader, lights, decals, wind, hitstop, shake), review from captures, optimisation, finish. |

Includes [`VFX-RESEARCH.md`](skills/idiot-vfx/references/VFX-RESEARCH.md) (synthesis plus "20 commandments") and 10 reports (~360 sources):
- fundamentals, AAA studios;
- combat and attack effects, stylised and anime;
- the Godot toolbox, shaders and textures;
- environmental effects, performance;
- integration, workflow.

## Install

Copy the folders from `skills/` into your Claude Code skills directory:

```powershell
git clone https://github.com/jaatboy09030-create/skills-by-jaat
Copy-Item -Recurse skills-by-jaat\skills\* "$env:USERPROFILE\.claude\skills\"
```

On macOS/Linux: `cp -r skills-by-jaat/skills/* ~/.claude/skills/`

For a single project only, copy them into `<project>/.claude/skills/` instead. The lighting skills refer to each other at `~/.claude/skills/...`, so install all three together at user level.

Requirements:
- `measure.py` needs Python 3 and Pillow; numpy is optional.
- The Godot recipes target Godot 4.4–4.7 (Forward+).

## Notes
- Research files mark claims that rest only on a search snippet "(snippet)" and the researcher's own reasoning "(analysis)". Reddit and X are thin, because they block automated reading.
- Code snippets in the libraries are starting points. Compile and test them in your project before relying on them.
- The skills are meant to keep learning: when a gotcha costs an iteration, add it to the relevant reference file.
