# Iskcon Bridge — destination render instructions

Use **Blender 4.5.17 LTS**. Open `Iskcon_Bridge_Final.blend` beside this README. No third-party add-on, MCP connection, online asset service, or simulation bake is required to render the delivered scene. Keep this folder together. Read `documentation/validation_report.json` and `documentation/KNOWN_LIMITATIONS.md` for delivery status and visual limitations; the presence of this README alone does not mean validation has passed.

The sequence is 24 fps, frames 1–960, with five camera cuts: 1–144, 145–336, 337–528, 529–768 and 769–960. EEVEE is configured at 1920×1080, 100%, 64 samples, with motion blur, ray-traced screen reflections and AgX colour management. The vehicles follow straight +Y paths in the outer-left lane, at 72 and 78 km/h. Wheel drivers read travelled world Y distance. If you reshape the paths into curves, revise rolling-distance and steering calculations before rendering.

All used image resources are embedded in the scene. Geometry, seeded rain and spray, vehicle rigs, camera cuts and compositor are local Blender data. There are no external simulation caches. `assets/` and `caches/` may be empty because those resources are embedded or procedural. Output is a numbered PNG sequence under `renders/final/` beside the blend file, never an MP4 render target. Separate frame ranges can be rendered in any order.

On the destination computer, open a supplied test frame and render one frame first. Check the GPU and graphics driver there. EEVEE uses Blender's graphics backend; Cycles CUDA/OptiX/HIP settings do not configure EEVEE. No Metal or Mac-specific GPU preference is required by this project. Linux background rendering may require a supported graphics context/display setup. Windows and Linux have **not** been independently tested. Cycles was not validated; switching engines can change lighting and require new tests.

From PowerShell in this folder, substitute your Blender installation path:

```powershell
$BlenderExe = 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
# One full-resolution test frame
& $BlenderExe -b .\Iskcon_Bridge_Final.blend -P .\scripts\render_sequence.py -- --frame 430
# Shot 2 only
& $BlenderExe -b .\Iskcon_Bridge_Final.blend -P .\scripts\render_sequence.py -- --shot 2 --resume
# Any selected frame range
& $BlenderExe -b .\Iskcon_Bridge_Final.blend -P .\scripts\render_sequence.py -- --frames 529 600 --resume
# Entire sequence; run on the destination computer
& $BlenderExe -b .\Iskcon_Bridge_Final.blend -P .\scripts\render_sequence.py -- --all --resume
```

macOS/Linux alternatives, with the Blender executable on PATH:

```sh
blender -b Iskcon_Bridge_Final.blend -P scripts/render_sequence.py -- --frame 430
blender -b Iskcon_Bridge_Final.blend -P scripts/render_sequence.py -- --shot 2 --resume
blender -b Iskcon_Bridge_Final.blend -P scripts/render_sequence.py -- --frames 529 600 --resume
blender -b Iskcon_Bridge_Final.blend -P scripts/render_sequence.py -- --all --resume
```

On macOS, the executable is commonly `/Applications/Blender.app/Contents/MacOS/Blender`. Run the full-sequence examples only on the destination render computer, not the development Mac. To resume, repeat the command with `--resume`: valid existing PNGs are skipped and incomplete outputs are rendered again. Its lightweight check validates PNG dimensions, header and end chunk, not every pixel. For parallel rendering, assign disjoint frame ranges to avoid simultaneous writers.

After verifying all 960 frames, assemble a viewing copy with a separately installed FFmpeg:

```sh
ffmpeg -framerate 24 -start_number 1 -i renders/final/frame_%04d.png -frames:v 960 -c:v libx264 -crf 18 -pix_fmt yuv420p Iskcon_Bridge_40s.mp4
```

Preserve the PNG masters. No final animation was rendered on the development Mac. `previews/viewport_playblast_40s.mp4` is a 640×360 solid viewport inspection movie, not an EEVEE animation render or a lighting reference. The five 960×540 cinematic stills remain the lighting references. `previews/topdown_lane_f0864.png` verifies both vehicles in the outermost left slow lane, farthest from the centre divider. Per-frame checks and their limits are in `documentation/final_animation_verification.json` and `documentation/FINAL_HANDOVER.md`.

Vehicle and vegetation credits are in `documentation/ASSET_LICENCES.md`; include those credits when redistributing the adapted CC BY vehicle assets.
