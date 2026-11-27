---
name: idiot-vfx
description: "Design, build, integrate, review and optimise game VFX (attacks, hits, slashes, projectiles, explosions, magic, fire, smoke, embers, snow, weather, ambient, UI feedback, game feel) the way professional studios do, primarily in Godot 4 (GPUParticles, particle shaders, spatial VFX shaders, trails, decals, CompositorEffects). Use when the user requests IdiotVFX, asks to make or improve an effect, says an effect looks cheap/flat/stock/weak, wants hits to feel impactful, or asks about VFX performance. Backed by a 10-report research library (~360 sources). Builds and verifies effects; produces a short effect sheet."
---

# IdiotVFX

Make effects that read clearly, feel powerful, live in the world and stay cheap, by following what the research found studios actually do. The failure this skill prevents: piling particles and shader features onto an effect with no timing, no value hierarchy and no integration, then judging it frozen in the editor.

## Knowledge (read before designing)

- `references/VFX-RESEARCH.md` — the synthesis: consensus rules, the effect template, combat numbers, the master shader, environment, performance, Godot playbook, pro workflow, 20 commandments. **Read every time.**
- `references/library/` — depth, numbers and Godot code per topic. Open what the effect needs:
  01 fundamentals (readability, shape, timing, value, layering, critique) · 02 AAA studio case studies · 03 combat/attack (hit stack, hitstop, trauma shake, slashes, trails, muzzle flash, explosions, telegraphs, dissolves) · 04 stylised/anime (thresholded shapes, 2s/3s, stepped ramps, outlines, impact frames) · 05 Godot toolbox (every particle property, particle shaders, sub-emitters, trails, collision, CompositorEffects, version changes) · 06 shaders & textures (master shader, erosion, panning, flowmaps, ramps, packing, flipbooks, 6-way smoke) · 07 environmental (fire, embers, smoke, snow, rain, fog, fireflies, moths, lightning) · 08 performance (overdraw, budgets, pooling, pipeline stutter) · 09 integration (lights, bloom, post, camera, sound sync, haptics, residue) · 10 workflow & community (pro loop, critique, asset packs, learning).
- Code snippets in the library are starting points, not yet compiled in any project: compile and test each one.

Read project instructions first (CLAUDE.md, MEMORY/docs). If the project has its own art direction, tone or a lighting recipe, the effect must fit it (e.g. a melancholy game wants restraint: fewer, slower, softer particles).

## 1. Brief (never skip)

Answer in an **effect sheet** (keep it in the project's docs or the effect scene's header comment):
- **Purpose**: what does it tell the player (hit confirm, danger area, heal, ambience, mood)? Gameplay importance (high/medium/low) → how loud it may be.
- **Trigger and duration**: what fires it, how long gameplay needs it, one-shot / loop / start-loop-end.
- **Context**: where it is seen (camera distance, lighting, background value, how many at once in the worst case).
- **Reference**: real footage, slow motion, anime, other games. Find a hook.
- **Tone**: one line from the game's art direction.

## 2. Design on paper

- **Envelope**: anticipation (in the character/source animation + optional telegraph) → impact peaking within the first ~25% of life → short dissipation by erosion. Write frame/ms timings. If it feels long, it is too long.
- **Layers**: primary (gameplay read, clear silhouette), secondary (motion/impact support), tertiary (sparks/motes/dust, optional). Each element has a job; cut anything that has none.
- **Shape language**: circles safe, spikes dangerous, stretched sparks = speed/power, round dots = magic.
- **Value plan**: body in mid-values; the single brightest value spent once (impact/core); darker darks beside the core; no pure black/white. One dominant hue plus a small accent, consistent with the game's colour meanings.
- **Channels list**: everything that fires on the impact frame — visual, light flash, hitstop, camera, sound, rumble, decal/residue. For combat use the numbers in VFX-RESEARCH §3 (hitstop, flash, shake, muzzle flash, audio sync), scaled to the game's weight.

## 3. Block in, in context

- Build a crude greyscale version in the real scene (or a fixed-camera "VFX lab" scene with gameplay lighting): simple shapes, unlit/simple shaders, few emitters.
- Retime until it feels right **at gameplay speed and in slow motion** with no style. Only then continue.

## 4. Build (Godot 4)

- **One scene per effect** with `@export` tunables and `play()` / `stop()` (Start/Loop/End when looping). Group layers as children.
- Tool choice per VFX-RESEARCH §7: GPUParticles3D + ParticleProcessMaterial for most; `shader_type particles` + `emit_subparticle()` for custom motion; swipe/ring meshes + AnimationPlayer for slashes and shockwaves; trails; decals for residue; screen-texture/CompositorEffect only for brief screen hits.
- **One master draw shader** reused across effects: greyscale data textures (no `source_color`, linear), panning + layered noise, UV distortion, **alpha erosion driven by particle colour alpha**, gradient-ramp colour, HDR emissive 2–10× above the glow threshold, depth fade (soft particles), optional Fresnel.
- Add irregularity: size/speed/rotation randomness, variants, uneven timing (stylised: `fixed_fps` 12 or 8, `interpolate = false`).
- **Integration**: short-lived unshadowed flash light with zero volumetric-fog energy; flicker lights for fire (layered noise / 10 Hz light string + slight position jitter); decals that cool and fade; shared global wind uniform for anything wind-affected; sound on the impact frame; hitstop that freezes both parties with a time-scale-independent restore timer; trauma-based camera shake (trauma², smooth noise, clamped, directional); caps on new shakes/sounds per frame.
- **Asset packs**: retime, recolour through a gradient map, replace the hero texture, kitbash emitters, tie to light/decal/camera/sound, so it does not look stock. Respect pack licences (e.g. keep licensed packs out of public repos).

## 5. Review (evidence, not impressions)

Capture the effect in the game at target resolution: a video or a frame strip (e.g. a dev flag that saves screenshots at fixed times, or Godot Movie Maker), plus slow motion. Check:
- [ ] Reads at gameplay distance and speed; silhouette survives a blur/squint test.
- [ ] Peak lands in the first ~25%; nothing linear; not too long.
- [ ] One brightest moment; no clipped white body, no pure black; dominant hue + accent.
- [ ] Every element has a job; tertiary never overpowers primary.
- [ ] Impact frame fires all planned channels together; aftermath is slow.
- [ ] Works on every background/lighting where it appears; matches the game's tone.
- [ ] Desaturated check: importance ranking still correct.
- [ ] Accessibility: shake intensity and flash toggles respected; no harsh full-screen strobing.
For a second opinion, spawn a critic subagent with only the capture, the effect sheet and `VFX-RESEARCH.md`; ask for specific, changeable notes ("impact needs more speed"), then verify each against the capture.

## 6. Optimise and harden

- Pixels are the cost: trim quads (fitted meshes), shrink and shorten large transparent cards, lower `amount` (not `amount_ratio`, which saves nothing), use mesh particles for hero shapes.
- Tight `visibility_aabb`; priority tiers (essential / flavour / ambient) for heavy scenes; GPU simulation only for large counts.
- Warm every effect once at load (render it behind cover) to avoid first-use pipeline stutter; avoid big `preprocess`.
- Re-check emissive looks after engine upgrades (Godot 4.6 moved glow before tonemapping, default Screen mode).
- Profile the worst-case moment with the visual profiler / RenderDoc at a fixed resolution.

## 7. Finish

- Run the project's tests; confirm nothing else changed visually.
- Update the effect sheet and the project's docs/changelog/memory.
- Tell the user what the effect does, what was verified (captures, slow motion, profiler) and what was not (e.g. not played in a full session, not tested on low-end hardware).
- If a technique or gotcha cost an iteration, add it to the relevant `references/library/` file so the skill keeps learning.
