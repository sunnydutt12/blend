# Stage 02B-1 — road and infrastructure review

Implementation and review package delivered. **Visual approval is pending.**
Stage 02A-R foundation was approved by the user at Git `fbdd2f9`.
Stage 02B-2 and all later production work remain outside this delivery.

Latest scene: [scenes/work/s02b1_infrastructure_v005.blend](../scenes/work/s02b1_infrastructure_v005.blend).
Recovery copy: [scenes/milestones/s02ar_APPROVED_v009.blend](../scenes/milestones/s02ar_APPROVED_v009.blend).
Original `scenes/work/s02ar_flyover_refined_v009.blend` and its approved configuration remain byte-for-byte unchanged.
Checkpoint SHA-256: `663f09c51ac594730467aaacb0a9df100e96f044594c5532a50e14fce0caa487`.

## What changed

The existing environment was refined in place. The greybox builder was never called.
All 4,136 protected building, vegetation, landmark and ground objects were compared
against the approved file: no transform or mesh-vertex differences at 0.00001 m tolerance.
Seven reference cameras share the same editable environment. No photographic road planes,
camera-specific duplicates, arbitrary curvature, vehicles, animation, physics, rain or night setup.

- Dry asphalt uses Poly Haven Asphalt 03 diffuse/roughness at its published 2.05 m scale,
  blended across two rotations, with broad nonperiodic modulation, restrained tyre-polished
  bands, procedural millimetre aggregate and seven subtle irregular maintenance patches.
  No true displacement, potholes or large cracks. Wetness is exposed on the asphalt shader
  and remains **0**. Source pixels are unchanged.
- White paint has granular wear, no emission and a 2 mm geometric layer, with a small
  clearance over the asphalt to prevent z-fighting. Exactly two dashed divider rows per
  carriageway. The reference-supported working proportions remain 4 m dashes, 13 m pitch,
  0.12 m width; solid edge lines are 0.10 m. These are estimates, not surveyed paint lengths.
- Existing tapered concrete profiles retain their footprint and height. Reusable 2 m
  modules have 9 mm two-segment bevels, painted 2 m black/white repeats, shallow visible
  joints, continuous world-space wear masks and concrete surface bump. Paint does not
  reset on every instance. Expansion seals are visual only; the driving surface is continuous.
- Streetlights retain their shared station phase, approximately 36.196 m spacing and
  9.882 m pole height. They now have tapered round poles, segmented rising twin arms,
  base flanges/bolts, access hatch, flattened housings and separate lens material.
  Lens emission is independently editable and zero. No streetlight LIGHT objects exist.
- Concrete deck, pier shafts/caps and pavement receive shared concrete shading; visible
  support edges are bevelled. The primary structure remains a slab on paired columns/caps.
  Hidden structural systems and unsourced reinforcement were not invented.
- Transmission towers retain their positions and working height of approximately 57.974 m.
  Near structures have denser four-sided bracing, spatial crossarms, individual insulator
  discs and clamps. Far structures use a simpler mesh. Continuous cables keep 4 m sag
  per 180 m span; radius is refined from 25 to 12 mm. These values are modelling estimates.
- Simplified collinear continuation extends from the primary ends to Y = ±12,000 m.
  It preserves deck elevation, all six lanes, barrier profile, dash phase, pole phase and
  support phase. Far lamps use a reduced shared mesh. Continuation ends are offscreen
  or beyond the reference cameras' 9,000 m clip distance; no abrupt end was seen in the
  seven validation images. No fog, DOF, darkness or grading was added to hide boundaries.
- Five simplified, continuous collision proxies are separately named and disabled in both
  viewport and render. They contain no rigid-body data. Road-proxy top is Z = 8.03 m.

## Verified model dimensions and camera decision

The primary deck is **1,500 × 23.7 m**. Its structural top is Z = 8.0 m;
the existing asphalt layer top is **Z = 8.03 m**. Lanes remain **3.5 m** wide.
Hero travel stays +Y on negative X, outer-left lane centre X = -9.4 m.
These are verified dimensions of the model; real location dimensions remain estimates.
There was **no physical road-width change**, landmark relocation or coordinate change.

Orthographic camera height cannot change road width in its image. REF 04's scale of
180 and REF 04P's focal-distance ratio intentionally produced almost identical road-plane
framing: approximately 126.4 px deck width at 960×540. Existing reference barrier picks
span approximately 167.4 px. Deck edges versus barrier centres differ slightly, so these
numbers are a diagnostic comparison rather than an exact like-for-like survey.

Five framing trials were evaluated for each top-down camera. A full width-oriented zoom
substantially worsened surrounding frontage/canopy context and cropping. The selected
conservative factor **0.95** improves road, existing landmark and broad context RMS together:

| View | Road-line RMS px | Landmark RMS px | Broad context RMS px |
|---|---:|---:|---:|
| REF_04_Top_Down_90deg | 14.61 → 12.48 | 42.16 → 34.45 | 12.99 → 10.41 |
| REF_04P_Top_Down_Perspective | 14.50 → 12.36 | 30.05 → 24.01 | 15.91 → 12.17 |

REF 04 orthographic scale: **180 → 171**. REF 04P focal length: **46.4 → 48.8421 mm**.
Camera locations, rotations, height and shifts are unchanged. All other reference lens
parameters are unchanged. Far clipping increases to 9,000 m to support continuation.
The resulting deck projection is about 133.1 px: **the full width mismatch remains**.

The audit includes barrier/median/lane projections, repeated light stations, estimated
service-road context bands, apartment bounds and a canopy boundary. Broad context picks
have 8–15 px uncertainty/occlusion; several footprint-specific discrepancies persist.
This is a measured compromise, not recovered camera metadata or proof of exact alignment.
Road controls are correlated and landmark correspondences remain provisional. The full
camera trials and before/after parameters are in [camera audit](stage_02b_1_camera_audit.json).

## Material test and review views

A separate **48 m material test scene** was built and inspected before global surfacing.
Aerial, medium, bumper, paint, barrier and lamp images remain in the review directory as
`material_test_*.png`. Aggregate contrast and paint wear were adjusted after close-up review.
The separate test scene remains in the review blend and does not add production-scene objects.

Seven three-panel images show **original reference LEFT, approved Stage 02A-R MIDDLE,
Stage 02B-1 RIGHT**. Panels are 960×540; canvases add a title strip.

- [REF 00 comparison](../previews/stage_02b_1/ref_00_three_panel.png)
- [REF 01 comparison](../previews/stage_02b_1/ref_01_three_panel.png)
- [REF 02 comparison](../previews/stage_02b_1/ref_02_three_panel.png)
- [REF 03 comparison](../previews/stage_02b_1/ref_03_three_panel.png)
- [REF 04 comparison](../previews/stage_02b_1/ref_04_three_panel.png)
- [REF 04p comparison](../previews/stage_02b_1/ref_04p_three_panel.png)
- [REF 05 comparison](../previews/stage_02b_1/ref_05_three_panel.png)

Infrastructure detail images are 1280×720, EEVEE, 32 samples:

- [Bumper Height](../previews/stage_02b_1/detail_bumper_height.png) — 1.95 s
- [Driver Eye](../previews/stage_02b_1/detail_driver_eye.png) — 1.91 s
- [Lane Marking](../previews/stage_02b_1/detail_lane_marking.png) — 2.03 s
- [Outer Barrier](../previews/stage_02b_1/detail_outer_barrier.png) — 2.04 s
- [Central Divider](../previews/stage_02b_1/detail_central_divider.png) — 2.17 s
- [Streetlight Pole](../previews/stage_02b_1/detail_streetlight_pole.png) — 2.00 s
- [Lamp Housing](../previews/stage_02b_1/detail_lamp_housing.png) — 1.88 s
- [Transmission](../previews/stage_02b_1/detail_transmission.png) — 2.10 s
- [Transmission Insulator](../previews/stage_02b_1/detail_transmission_insulator.png) — 1.97 s
- [Underside Piers](../previews/stage_02b_1/detail_underside_piers.png) — 2.34 s
- [Concrete Support](../previews/stage_02b_1/detail_concrete_support.png) — 2.33 s

Initial diagnostic camera occlusion was corrected by moving review cameras only.
Every final reference/detail image was inspected through Blender MCP.

## Performance and device verification

Blender 4.5.17 LTS, EEVEE, **AMD Radeon Pro 5500M / Metal**, confirmed by the active GPU
API and successful scene renders. This does not establish Cycles GPU support.
GPU VRAM capacity is the previously verified 8 GB; free VRAM is not exposed here.

| Metric | Approved Stage 02A-R | Stage 02B-1 |
|---|---:|---:|
| Scene objects, including review cameras/proxies | 4,266 | 4,968 |
| Unique source meshes | 96 | 168 |
| Visible evaluated mesh/curve triangles | 285,660 | 937,509 |
| Unique scene materials | 11 | 19 |
| Required texture images | 0 | 2 × 2048² |
| Seven reference mean render seconds | 1.098 | 1.578 |

The seven before/after timings use identical cameras/poses, 960×540, 32 samples and
EEVEE; only the two documented top-down framing parameters change. Times include PNG
writing. Shader caches and system load vary. An earlier cold pass took up to 5.96 s;
the final warmed measurements below are not a guaranteed future rendering rate.

| Camera | Before seconds | After seconds |
|---|---:|---:|
| REF_00_Oblique_Aerial | 1.045 | 1.664 |
| REF_01_Lower_Axial | 1.082 | 1.495 |
| REF_02_Higher_Wide | 1.111 | 1.528 |
| REF_03_Centred_Axial | 1.086 | 1.508 |
| REF_04_Top_Down_90deg | 1.061 | 1.542 |
| REF_05_Opposite_Direction | 1.138 | 1.593 |
| REF_04P_Top_Down_Perspective | 1.165 | 1.716 |

Viewport redraw in the same 1568×975 window, REF 03 camera view, solid material colours,
two warmups then twelve redraws: **26.88 → 31.76 ms**
per redraw. This measures redraw/operator time, not continuous navigation FPS.
The working viewport stays SOLID. Preview profiles use 32 samples; a documented 128-sample
1920×1080 still profile is available for later testing, not used for final production here.

Two shared maps total 31.92 MiB on disk.
Estimated RGBA float CPU buffers are at most 128 MiB; the conservative RGBA32F plus mipmap
GPU estimate is 170.7 MiB. These estimates exclude
framebuffers, geometry, shader caches and other Blender memory; actual GPU storage varies.
The compact review blend is **756,428 bytes**, with external shared maps.

## Reuse, portability and rebuild

`assets/environment/stage_02b_1/infrastructure_library.blend` contains five reusable
objects at local origin zero: streetlight, near/far tower, outer barrier and divider.
Barrier assets are individual 2 m modules, with no 750-copy array embedded.
They can be appended normally. Materials remain editable node trees.

All required maps are committed. Scene image paths are project-relative, including all
six reference camera images. A relocated copy was actually opened under a separate `/tmp`
project root containing only copied references and required maps: **8 used images, 0 missing**.
The original review scene was reopened afterward. Optional unused normal/displacement maps
and the redundant packed bootstrap v001 stay local and ignored; they are not dependencies.
See [asset register](stage_02b_1_asset_register.json) for source/licence, hashes, restore and
optional Pack Resources instructions. Original PH maps are 16-bit PNGs; no purchased assets
or new providers were used. All other shaders/geometry are project-authored.

Rebuild through Blender MCP, preserving the repository structure:

1. Open `scenes/milestones/s02ar_APPROVED_v009.blend` in Blender 4.5 LTS.
2. Execute `scripts/02b1_material_test.py` using `runpy.run_path(..., run_name='__main__')`;
   inspect the separate material-test images.
3. Execute `scripts/02b1_camera_audit.py` to reproduce documented trials/selection.
4. Execute `scripts/02b1_refine_infrastructure.py`; this modifies selected infrastructure
   and stage-owned additions, without calling the original greybox builder.
5. Execute `scripts/02b1_validate.py`; it creates review cameras, checks protected geometry,
   renders comparisons/details and saves a fresh unused `s02b1_infrastructure_vNNN.blend`.
6. Run `python3 scripts/02b1_asset_audit.py` and `python3 scripts/02b1_report.py` locally
   to regenerate registers/reports from measured records. The viewport benchmark helper
   documents the optional equivalent UI timing procedure.

`scene_config_stage_02ar_approved.json` is frozen. Stage-specific changes are recorded in
`scene_config_stage_02b_1.json`; historic scripts/configs/reports remain preserved.
Two sequential refinement calls each produced **4957 objects**, identical
recorded fingerprints and no stage-object accumulation. That fingerprint covers names,
types, transforms, mesh counts and camera scales/lenses, not complete shader trees.
Protected environment vertices were checked separately against the approved blend.

## Geometry and continuity checks

- checkpoint_sha256_unchanged: **PASS**
- six_lanes: **PASS**
- four_primary_divider_rows: **PASS**
- seven_reference_cameras: **PASS**
- camera_poses_unchanged: **PASS**
- deck_1500_by_23_7: **PASS**
- wetness_disabled: **PASS**
- no_object_animation: **PASS**
- no_rigid_body: **PASS**
- streetlights_off: **PASS**
- missing_images_absent: **PASS**
- proxies_disabled: **PASS**
- continuous_asphalt_top_8_03: **PASS**

Detailed check data, camera projections and all timings are in
[validation JSON](stage_02b_1_validation.json).

## Remaining discrepancies and technical limits

- The top-down road remains narrower than the source. Stronger camera zoom improves road
  lines but worsens the surrounding scene. Resolving the full mismatch requires a separately
  justified shared layout/camera reconciliation; physical dimensions were not changed here.
- Source metadata, surveyed dimensions and close-up engineering drawings are unavailable.
  Barrier profile/stripe scale, lamp construction, tower member sections and insulators
  remain reference-informed approximations; they are not certified civil/electrical designs.
- Pavilion, pylon parallax, frontage proportions, light-station correspondences and skyline
  framing retain the Stage 02A-R residuals. Geometry identity is preserved, not newly surveyed.
- Concrete weathering is procedural. Fixtures are simplified manufactured forms without
  every fastener or optic; surface quality needs user review at the supplied close-up scale.
  This package does not claim final photorealistic approval from numerical checks alone.
- Far continuation is a lightweight, flat background solution. Surrounding ground/city
  extent is finite; new extreme aerial or future moving cameras require additional coverage
  review. Only the delivered validation views have been inspected for end visibility.
- Collision proxies are prepared alternatives, not validated physics simulations. No vehicle
  suspension, contact, impact behaviour, rain or wet reflections has been tested.
- EEVEE preview timings do not predict animation, rainy-night or final cinematic performance.
  No continuous-navigation benchmark, precise GPU-memory usage or Cycles benchmark is claimed.

Stop at **Stage 02B-1 review**. Stage 02B-2 has not started.
