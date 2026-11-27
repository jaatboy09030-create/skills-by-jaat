# Lighting and art-direction principles (the rules the research agreed on)

Condensed from `library/01–10` (~510 sources: GDC/SIGGRAPH talks, Naughty Dog, Rockstar, Sucker Punch, Guerrilla, Remedy, Santa Monica, FromSoftware, Firewatch, INSIDE, Journey, film cinematography). Numbers are starting points; the reference image always wins.

## 1. Before you touch a light
1. **Know which shot.** Get the reference image and the exact camera it belongs to. A reference for the title screen is not a reference for gameplay; never retune a global environment for one shot without isolating it (see `godot.md` "per-shot looks").
2. **Name the feeling in one line** ("someone kept this warm for me"). Every value decision follows from it. [03, 05]
3. **Value before hue.** Read the reference in greyscale first (measure.py `_values.png`). If the notan (3-value pattern) doesn't match, no colour fix will. [01, 05]

## 2. Hierarchy: one boss per shot
4. **One key light / one dominant.** The brightest, highest-contrast, warmest spot is where the eye goes; everything else supports it. If a shot gets muddy, delete lights and rebuild from the key (Naughty Dog). [01, 02, 04]
5. **Write the brightness ranking down** before lighting, e.g. focal flame > hero lamp > secondary practicals > windows > moon glow / cloud rims > lit snow > sky > silhouettes. Verify it with measure.py "brightest spots". [04, 07, 08]
6. **Every light has a visible or believable source** (practicals, moon, window). Fill/bounce must read as bounce from something. [02]
7. **Light is the strongest leading line.** Paths, reflections and pools of light should point at the dominant. [04, 07]

## 3. Night specifically
8. **Night is designed, not simulated** ("Hollywood darkness"): it must feel dark but the important things stay readable. A black frame is a failure. [01]
9. **The moon is a back/side light, never a front light.** It rims silhouettes (roof snow, pine edges). A moon/fill light from the camera side flattens the subject into a lit wall — the most common mistake. [01, critique]
10. **Blue moonlight is a convention** (Purkinje effect). Keep the blue gentle and desaturated (¼–½ CTB in film terms), teal-slate (hue ~200–215°), not violet (220°+). The moon *disc* stays ivory. [01, 05, 08]
11. **Ambient is a navy floor, not a light**: shadows never pure black (coloured blacks, e.g. `#08141a`), but ambient low enough that practicals dominate. [01, 05]
12. **Typical night value budget** (measured on a strong reference): mean luminance ~17%, ~84% of pixels under 25%, <1% over 75%, ~0% crushed. Only practicals, the moon and its rims go bright. [05]
13. **Silhouettes are darker than the sky behind them**; lit snow is 4–8× brighter than the night sky; only the moon, its glow and cloud rims are brighter than snow. [08]

## 4. Colour
14. **Warm vs cool must be motivated** (warm = people/home/fire; cool = the world outside). Keep warm pools few and small inside a large cold field: cozy comes from the warm, lonely from how much cold surrounds it. [03, 05, 10]
15. **One accent hue, protected** (e.g. a red mailbox). It must survive global desaturation (per-material exemption, not a global saturation knob). [05]
16. **Kelvin palette:** fire 1900 K, lantern 2200 K (`#ffad5c`), windows 2400 K, moon key ~7500 K look, sky fill ~12000 K look. [05, 07]
17. **Saturated orange only at the focal points**; secondary warm areas less saturated. [01]

## 5. Practicals (windows, lamps, doors)
18. **Glow and cast light are separate systems.** A glowing pane is an emissive material; real lights only where light must *touch* something the viewer looks at (sill, snow, path, fence). [07, 09]
19. **Shadows toward the camera come from backlight**: put the light behind the occluder relative to the lens (a lamp just behind a fence throws picket shadows at the player). A second light on the camera side will fill those shadows in — dim or remove it. [07]
20. **Windows are a pattern, dimmer than the focal point** (~50–60% of it), with variation per window (curtains, per-room brightness). [04, 07]
21. **Wet stone = darker albedo + low roughness + Fresnel**, and it only reads if a bright source sits behind it from the camera's view. [07, 10]

## 6. Atmosphere
22. **Two fog layers**: lit volumetric fog for halos and shafts up close; cheap distance/height fog for depth. [06, 09]
23. **God rays need a source + an occluder with gaps + local density**, not more fog everywhere. Fog lit by a light near/behind the camera produces a flat haze (wash). [06]
24. **Aerial perspective at night runs to dark blue**, each layer back one value step closer to the fog/sky colour. [06]
25. **Particles carry emotion and scale** (snowfall, embers, moths) but must stay dimmer than the focal point. [04, 06]

## 7. Composition (lighting and framing are one job)
26. **Three planes**: dark framing foreground, lit midground subject, soft background. [04]
27. **Camera height is emotional**: eye level, level horizon, mid lens (~35–50 mm, vertical FOV ~36–56°) = "home"; low + wide + tilted = menace. [04]
28. **Symmetric subject + asymmetric accents** (moon one side, accent colour the other) = calm but alive. [04]
29. **Text/UI sits in a dark band**, dimmer than the focal light, never over it. [04]

## 8. Process (how studios actually work)
30. **Colour key / colour script first**, lighting second. [02, 03, 05]
31. **Grey pass**: light it in greyscale/lighting-only view before colour. [01]
32. **Change one thing, look, measure, repeat.** Keep a log of what each change did. [02]
33. **Review checks every iteration**: desaturated frame — is the dominant the brightest? squint — does the notan read? side by side with the reference at the same framing. [02, 04]
34. **Hand-grade last** (LUT / tonemap contrast), never to rescue bad lighting. [02, 05]

## Common mistakes (all seen in practice)
- Front/fill light flattening the subject; fog lit from behind the camera creating haze.
- Too much ambient (no darkness) or zero ambient (black holes).
- Every light the same brightness (no hierarchy); the hero lamp outshining the focal point.
- Violet "night blue"; pure-white snow; pure-black shadows.
- A global environment retuned for one shot, breaking another shot.
- Declaring a match by eye from the layout alone instead of measuring regions and values.
