# Stage 02B-1R — controlled infrastructure refinement

**Delivered for visual review; infrastructure is not declared photorealistic by automated checks.**
Stage 02B-2 has not started. No vehicles, animation, physics, rain, wetness, night lighting,
new buildings or vegetation were developed.

Scene: [scenes/work/s02b1r_infrastructure_v005.blend](../scenes/work/s02b1r_infrastructure_v005.blend). Source: `scenes/work/s02b1_infrastructure_v005.blend`.
All previous milestones, scripts, configurations, reports and reference images are preserved.
The approved v009 original and recovery copy match SHA-256 `663f09c51ac594730467aaacb0a9df100e96f044594c5532a50e14fce0caa487`.

## Changes and material settings

This pass changes shared shaders only. **Every production mesh vertex, topology,
stored transform, sampled modifier setting and cable point/radius has the same recorded
digest as v005**: `68c34630a258a34f5980a0c956ba812fdf5f0ab667f21b7f40a6fd30efdce53b`. Road dimensions remain 1500 × 23.7 m,
3 × 3.5 m lanes in each direction, surface Z = 8.03 m. These are verified model dimensions,
not surveyed real-world measurements. Original reference camera transforms, focal lengths,
orthographic scales, shifts and production lighting remain unchanged. Three additional
review cameras do not alter the seven reference cameras.

- Asphalt retains the original two-rotation 2.05 m Poly Haven diffuse blend, macro masks,
  six-lane tyre bands, roughness map and Wetness control. Grain characteristic spacing
  changes from about 8 mm to 4.8 mm; procedural colour contrast is reduced. Bump depth
  changes from 1.8 to **0.8 mm**, strength 0.42 to **0.26**. Fine roughness modulation is
  ±0.0225. Wetness stays **zero**; no displacement geometry is created.
- Road paint retains all geometry and lane positions. Opaque edge colour transitions use
  up to **1 mm** world-space irregularity, restrained fine abrasion and a 0.2 mm bump.
  Off-white coat variation is subtle; edges blend toward the surrounding asphalt value.
  Roughness varies approximately 0.73–0.83. Emission is zero. The inherited anti-z-fighting
  geometry remains: asphalt top 8.030 m, paint bottom 8.032 m, top 8.034 m. That modelling
  clearance was not silently changed; it remains a limitation for sub-millimetre macro shots.
- Concrete broad colour variation is narrowed from roughly 0.23–0.46 to **0.325–0.375**
  linear grey, removing the conspicuous soft/cloudy underside appearance. Micro-pore bump
  is **0.45 mm** with restrained formwork/lift witness lines in the shader. These are plausible
  surface estimates, not newly inferred structural systems or surveyed joint locations.
- Barriers retain exact profiles, stripe phase/period and geometric module seams. Hard
  binary speckles are replaced by very low-coverage abrasion, slight paint variation,
  subtle vertical streaking and dirt confined mainly to the lower 0.25 m. World coordinates
  keep masks continuous across modules. No repeated stamped stain or damaged geometry.
- Galvanised metal has lower-contrast approximately 6 mm spangle variation, 0.38–0.49
  roughness and **18 micrometre** fine bump. Housing clearcoat/roughness emphasises the
  existing bevels without modifying them. Lens IOR is 1.47, transmission weight 0.12,
  roughness about 0.21 and emission **zero**. Existing flange, mounting hardware,
  connections and double arms remain intact. Insulators use restrained ceramic coating;
  cables retain their routes, thickness and near/far geometry strategy.

No new image textures, paid assets or providers. The same two 2K PH Asphalt 03 maps remain
CC0, authored by Charlotte Baglioni and Dario Barresi:
[Poly Haven Asphalt 03](https://polyhaven.com/a/asphalt_03). Source file hashes are unchanged.
Other shaders are project-authored. See [asset register](stage_02b_1r_asset_register.json)
and [material settings](stage_02b_1r_material_settings.json).

## Reference reconciliation — comparable measurements

The source's **167.4 px** is now explicitly measured between the two outer barrier
**crown centre-lines**, at the same image columns. Picks are v=0.350 and 0.660 in a
960×540 preview; approximate combined pick uncertainty is 4.2 px. The previous 126.4
and 133.1 px figures described **deck outer edges**, so they are not identical endpoints.
The audit separately records crown centres, crown inner edges and deck outer edges.

Current comparable crown-centre spans are **130.53 px (04)** and **131.09 px (04P)**.
The distinction corrects the reporting, but does not explain away the discrepancy.

All diagnostic camera changes were confined to temporary linked scene copies and deleted.
The audit uses all six original views and the existing multi-view road/landmark controls.
It tests orthographic scale, focal zoom and perspective heights; records apartment bounds,
service-road context, canopy boundary, lane/median projections, pole station residuals,
and pylon base/top parallax. Single shared width sensitivities across all six views are
analytical diagnostics only: no road mesh was scaled or duplicated.

| Diagnostic trial | Crown span px | Road-line RMS px | Context RMS px |
|---|---:|---:|---:|
| 04 ORTHO / baseline | 130.53 | 12.48 | 10.41 |
| 04 ORTHO / road_width_zoom_only | 165.77 | 3.01 | 39.04 |
| 04P PERSPECTIVE / baseline | 131.09 | 12.36 | 12.17 |
| 04P PERSPECTIVE / road_width_zoom_only | 166.49 | 3.00 | 35.20 |
| 04P PERSPECTIVE / perspective_lower_height | 167.30 | 3.00 | 34.85 |
| 04P PERSPECTIVE / perspective_higher_height | 104.06 | 21.24 | 33.95 |

Width-matching trials reduce road residuals to about 3 px while materially worsening
surrounding context and footprint cropping. Orthographic height cannot change scale;
perspective height changes the parallax of elevated towers/roofs relative to ground.
A uniform reference crop/zoom would affect the entire environment, not just road width.
No calibrated sensor frame/crop transform is supplied by the PNGs.

Additional dimensionless checks show the source crown span is about **7.13 lane-divider
spacings**, versus **6.64 lane widths** in the model. Source picked pole spacings are not
uniform (about 239, 209 and 258 px). Service-road centres are partly obscured and are
at a different elevation; their broad measured ratio is not a survey. Thus focal length,
crop, local setbacks and station correspondence cannot be uniquely disentangled here.

**No better shared solution has been demonstrated for adoption. No permanent calibration,
width, setback, building, vegetation or landmark change is proposed in this delivery.**
Any later such change requires explicit approval and its own measured cross-view trade-offs.
Existing pavilion/framing, streetlight correspondence and transmission parallax residuals
remain. Full per-control results: [camera audit](stage_02b_1r_camera_audit.json).

## Review images and lighting

Seven three-panel comparisons: source LEFT, Stage 02B-1 MIDDLE, Stage 02B-1R RIGHT.
Each panel is 960×540; a separate title strip is added.

- [REF 00 comparison](../previews/stage_02b_1r/ref_00_three_panel.png)
- [REF 01 comparison](../previews/stage_02b_1r/ref_01_three_panel.png)
- [REF 02 comparison](../previews/stage_02b_1r/ref_02_three_panel.png)
- [REF 03 comparison](../previews/stage_02b_1r/ref_03_three_panel.png)
- [REF 04 comparison](../previews/stage_02b_1r/ref_04_three_panel.png)
- [REF 04p comparison](../previews/stage_02b_1r/ref_04p_three_panel.png)
- [REF 05 comparison](../previews/stage_02b_1r/ref_05_three_panel.png)

Thirteen neutral-light detail images at 1280×720 include every requested distance and asset:

- [aerial road](../previews/stage_02b_1r/detail_aerial_road.png)
- [medium road](../previews/stage_02b_1r/detail_medium_road.png)
- [driver eye](../previews/stage_02b_1r/detail_driver_eye.png)
- [bumper height](../previews/stage_02b_1r/detail_bumper_height.png)
- [asphalt extreme](../previews/stage_02b_1r/detail_asphalt_extreme.png)
- [paint close](../previews/stage_02b_1r/detail_paint_close.png)
- [outer barrier](../previews/stage_02b_1r/detail_outer_barrier.png)
- [central divider](../previews/stage_02b_1r/detail_central_divider.png)
- [streetlight housing](../previews/stage_02b_1r/detail_streetlight_housing.png)
- [transmission tower](../previews/stage_02b_1r/detail_transmission_tower.png)
- [transmission insulator](../previews/stage_02b_1r/detail_transmission_insulator.png)
- [underside](../previews/stage_02b_1r/detail_underside.png)
- [concrete support](../previews/stage_02b_1r/detail_concrete_support.png)

Three additional 1280×720 material validation images use a separate temporary scene:

- [road barriers](../previews/stage_02b_1r/daylight_road_barriers.png)
- [asphalt paint](../previews/stage_02b_1r/daylight_asphalt_paint.png)
- [streetlight concrete](../previews/stage_02b_1r/daylight_streetlight_concrete.png)

That setup uses a directional sun (energy 3, angular diameter 0.53°), lower world fill
(0.18), natural geometry shadows and EEVEE ray tracing at 64 samples. The production
sun/world are not edited. The temporary scene/light/world are deleted before saving.
There is no added fog, depth of field, exposure treatment, grading or darkness.

## Performance investigation

Blender 4.5.17 LTS / EEVEE / AMD Radeon Pro 5500M / Metal. The accepted 8 GB VRAM
capacity is unchanged; free VRAM is not exposed by the inspected APIs.
Production reference previews use identical cameras, 960×540 and 32 samples.

The first experiment added nested asphalt bump and warped texture coordinates. Its first
reference render took **148.87 s**; a process sample showed
Metal pipeline compilation. Warm reference renders were around 4.2 s. The MCP request
hit its 300-second timeout, but Blender continued normally, wrote all results and saved
experimental v002. No approved file was overwritten and no restart was needed.

The delivered shader removes those experimental branches and keeps a single asphalt bump
plus the original rotated texture blend. The first revised probe took **19.72 s**;
the next probe took **10.74 s**. A later reopened-scene probe took
**3.48 s**. These are measured probes, not guarantees
about a cold driver cache on another workstation.

The unchanged v005 baseline initially averaged **1.646 s**, then
averaged **4.410 s** when rechecked later in the same session. Because
even the unchanged file slowed, the full wall-time difference cannot be attributed to
the refinement. Driver/cache/system conditions are uncontrolled; no specific thermal or
memory cause has been verified. Equivalent rechecked timings are reported below.

| Camera | v005 recheck seconds | Final refinement seconds |
|---|---:|---:|
| REF_00_Oblique_Aerial | 4.948 | 4.975 |
| REF_01_Lower_Axial | 4.060 | 5.558 |
| REF_02_Higher_Wide | 4.046 | 6.100 |
| REF_03_Centred_Axial | 4.097 | 6.013 |
| REF_04_Top_Down_90deg | 4.070 | 6.276 |
| REF_05_Opposite_Direction | 4.720 | 6.032 |
| REF_04P_Top_Down_Perspective | 4.928 | 5.974 |

Final mean **5.847 s**; rechecked baseline mean **4.410 s**.
The measured final mean is **32.6% higher** than the rechecked baseline.
The micro-pore/metal shaders add sampling cost; the shader tree simplification addresses
the clearest avoidable compilation cost. Temporary 64-sample directional tests are not
included in this neutral comparison. Future user workloads may differ.

Production geometry stays **937,509 visible evaluated triangles**
and **168 unique meshes**. Objects change only from 4,968 to 4,971
because of three review cameras. There are 19 used scene materials
and the same two 2048² image maps. Conservative RGBA32F+mipmap estimate remains
170.7 MiB, excluding geometry/framebuffers/caches.
Working viewport remains solid; no subdivision or new production mesh is introduced.
Review blend size is 742,357 bytes with project-relative external maps.
Neutral detail renders range from 4.39 to
8.13 s. The three temporary 64-sample directional
tests take 7.06, 7.34, 8.79 s.

## Validation and reproducibility

- full_geometry_digest_unchanged: PASS
- all_reference_camera_settings_unchanged: PASS
- neutral_production_lighting_unchanged: PASS
- source_v005_sha256_unchanged: PASS
- approved_v009_sha256_unchanged: PASS
- six_lanes: PASS
- four_dashed_divider_rows: PASS
- wetness_zero: PASS
- streetlights_off: PASS
- no_emission: PASS
- no_animation_or_physics: PASS
- missing_images_absent: PASS
- temporary_lighting_removed: PASS

Rebuild through Blender MCP with the repository structure intact:

1. Open the preserved Stage 02B-1 v005 scene.
2. Run `02b1r_common.py` as main to capture a baseline and save a fresh R revision.
3. Run `02b1r_camera_audit.py` for temporary-only diagnostics.
4. Run `02b1r_materials.py` to refine the existing shared shaders.
5. Run `02b1r_validate.py` to render neutral references, distance details and temporary
   directional validation, check continuity and save another unused R revision.
6. Run `02b1r_package.py` through MCP to export reusable assets/materials and a fresh
   review revision. Optional relocation test: copy that scene plus references and required
   textures under the same relative folders and reopen it through MCP.
7. Run `python3 scripts/02b1r_report.py` to regenerate this evidence-based report/register.

The material refinement is idempotent; it does not compound noise/bump layers on rerun.
Existing source scripts/configurations are not rewritten. No additional asset download
is required. Assets remain project-relative; final dependency and checkpoint checks are
recorded in [validation JSON](stage_02b_1r_validation.json).

## Remaining limitations and approval checkpoint

The top-down mismatch remains unresolved, with comparable endpoints and explicit trial
trade-offs now documented. Close-up microdetail remains procedural and partly limited by
the 2K source-map resolution; material acceptance is a visual decision. Reference lighting
is deliberately unchanged, so greybox buildings/vegetation still appear in the review.
The retained paint clearance needs separate approval if an eventual extreme macro shot
requires physically seated paint geometry. No real-world survey accuracy is claimed.
Another inherited geometric limitation is the streetlight base flange/access hatch:
their low local positions put them partly inside the median. Material changes cannot
expose hidden hardware. A localized flange/hatch mounting correction would need a
separate geometry decision; this pass does not move the pole, its top or those components.
Relocation was tested by opening a copied final scene under a separate project root:
eight used images were found, none missing, and the original review file was reopened.

Stop at **Stage 02B-1R review** and wait for explicit approval. Stage 02B-2 is not started.
