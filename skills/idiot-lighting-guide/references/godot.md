# Godot 4.x lighting recipes and gotchas (tested in Godot 4.7, Forward+)

From `library/09` plus what was proven in practice on *Unsent*. For Unity/Unreal, map the same ideas to Volume/Post-process, Exponential Height Fog, light channels/layers.

## Environment
| Setting | Night-exterior starting point | Notes |
|---|---|---|
| `tonemap_mode` | AgX (4) | rolls lamps/fire to white without hue skew |
| `tonemap_agx_contrast` / `tonemap_agx_white` (4.6+) | 1.15–1.25 / 8–10 | raise contrast here, not with Adjustments > Contrast (post-tonemap, shifts hues) |
| `tonemap_exposure` | 0.8–1.05, auto-exposure off | lock it; tune lights, not exposure |
| `ambient_light_energy` (sky source) | 0.05–0.2 | the "navy floor"; lower = practicals dominate |
| `glow_intensity` / `glow_bloom` / `glow_hdr_threshold` | 0.35–0.5 / 0.02–0.03 / 1.2–1.4 | 4.6+ glow blends pre-tonemap, default Screen mode is much brighter than old Soft Light: old 0.7/0.06 is too hot |
| emissive values | 3–10 for windows/glass/flames | well above the glow threshold; lit snow stays < 1 |
| `volumetric_fog_density` / `_anisotropy` | 0.005–0.011 / 0.2–0.6 | high anisotropy + a light in front of the camera = flat glowing haze |
| SSR | on, max_steps 48, fade_out 2 | for wet stone; needs low roughness |
| SDFGI | lower `sdfgi_energy` (~0.7) at night or use LightmapGI | SDFGI bounce lifts walls the camera faces |

## Lights
- **Moon** DirectionalLight3D: placed *behind* the subject relative to camera, energy ~0.6, colour slate (≈0.62, 0.69, 0.88), `light_volumetric_fog_energy` 0.5–1 (3+ only when building shafts with a FogVolume beam-catcher).
- **Fill** DirectionalLight3D: 0.02–0.05, no shadows, no fog energy. More than this flattens the subject.
- **Hero lamp / fence shadows**: OmniLight3D *behind* the occluder, `shadow_enabled`, `light_size` 0.04–0.08 (contact-hardening), range 6–10, attenuation 1.2–2.2. Dim any lamp light on the camera side or it fills the shadows.
- **Doorway**: OmniLight3D inside the opening, energy 8–14, range ~12, shadows on → warm spill down steps and path.
- **Path / ground pool**: small OmniLight3D 0.5 m above the ground, energy ~1.3, range ~5.5.
- **Isolate a light to one object**: put the object's meshes on a spare render layer (`mesh.layers |= 1 << 3`) and set the light's `light_cull_mask = 8`. Stops a warm wash tinting trees.
- **Window pools on snow (optional)**: SpotLight3D per window, projector texture of the mullions, cull mask = ground only.

## Materials and shaders
- **Emissive glass on an imported prop**: swap surfaces whose material name contains "glass"/"bulb" for an emissive StandardMaterial3D (`emission_energy_multiplier` 3–7).
- **Curtain windows**: one spatial shader on all panes; `EMISSION = lamp_color * energy * folds * gap * vgrad * per-window-random` with a `warmth` uniform driven by script.
- **Snow**: up-facing mask `smoothstep(0.25, 0.75, world_normal.y)`, colour ≈ (0.72–0.82, 0.76–0.85, 0.84–0.9), never pure white; sparse sparkle optional.
- **Weathered paint**: tint >1 plus a low per-material saturation (`mix(luma, rgb, sat)`).
- **Wet cobbles**: albedo ×0.45–0.6, roughness 0.15–0.3, SSR on.
- **Sky shader colours**: `source_color` uniforms are sRGB → enter sRGB values (linear numbers look nearly black).

## Per-shot looks (title vs gameplay)
Store the gameplay Environment/light values, apply the shot's own values when the shot starts, restore them during a cut to black. Keep the swapped set explicit (exposure, ambient, glow, AgX, fog density/anisotropy, moon basis/colour/fog energy, fill energy, sky params, SDFGI energy).

## Camera
- `Camera3D.fov` is vertical with `KEEP_HEIGHT`. 45–56 cinematic, 70 gameplay. A cinematic first view can open narrower and widen on the first movement.
- DOF: near-only blur for framing foreground; never far blur over a starry sky.

## Measuring in Godot
- Screenshot from a fixed camera with a dev flag (e.g. `--titleshot`, `--tour`): `get_viewport().get_texture().get_image().save_png(path)` after a few frames.
- Do not judge with the editor viewport; use the game camera at the target resolution.

## Gotchas (each cost an iteration)
- A light/fill from the camera side turns the subject into a lit wall — the #1 reason a night render looks "nothing like" the reference.
- Fog anisotropy + moon in front of the camera = blue-violet haze over everything.
- Glow tuned before 4.6 is too bright after 4.6.
- `get_child`-free scene edits: after adding `class_name` scripts run `--headless --import` once.
- Imported glTF texture "missing" = broken JPEG from a float buffer; re-save with PIL and force reimport.
