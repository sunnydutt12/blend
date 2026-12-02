# Stage 02A-R — geometry and reference alignment review

**Status: review package complete; Stage 02A is NOT approved. Stage 02B has not started.**

Latest scene: [scenes/work/s02ar_flyover_refined_v009.blend](../scenes/work/s02ar_flyover_refined_v009.blend). Baseline: `s02a_flyover_greybox_v005.blend`.
All original reference images, baseline previews and prior scene versions are retained.
One shared editable scene, metric units and Z-up. The 1,500 m deck and exactly three
lanes per direction are preserved. Hero +Y / negative-X / outer-left lane remains
unchanged. No vehicles, animation, rain, night setup, final textures or paid assets.

## Measured alignment

146 normalised image controls are recorded in
[camera_control_points.json](camera_control_points.json). Coordinates use top-left
origin, u right and v down. Picks were made by visual inspection of the supplied
images, generally with 3–12 preview-pixel uncertainty; occluded bases and repeat
instance associations can be less certain. Intermediate road-row controls are
interpolated from picked straight-line profiles and are correlated observations.

Blender `world_to_camera_view` supplies projection. Road constraints measure the
intersection of a projected world-space line with the observed image row/column;
they do not invent a surveyed longitudinal station. Vanishing-point controls use
a far point along the shared road direction. Landmarks use shared semantic anchors.

The initial camera-only pass preceded geometry changes. Bounded finite-difference
damped least squares with Huber weighting fitted pose, focal length and lens shift;
subsequent alternating fits adjusted shared tower/pavilion/infrastructure anchors.
Residential and frontage masses were assessed across their associated views.
Physical corridor clearances were then enforced. Near/far pylon order and some
streetlight station guesses were corrected after visual review. The baseline was
re-evaluated using the same final correspondence IDs; initial guesses are retained
in the metrics history. Final visibility adjustments are recorded in configuration.

**The fixed baseline-in-frame, in-front subset of 129 controls improves
from 91.48 to 39.59 RMS pixels
(56.7% reduction).** Road constraints improve from
40.15 to 18.43 RMS pixels
(54.1% reduction), at 960×540.

These are fitting residuals, not independent accuracy measurements. There is no
held-out ground truth. The all-control RMS below includes extreme off-frame and
behind-camera baseline projections and a zero-weight top-down diagnostic; it must
not be used as a headline improvement percentage. See the full per-control data in
[camera_alignment_metrics.json](camera_alignment_metrics.json).

| Reference | Controls | Baseline all-control RMS px | Revised all-control RMS px |
|---|---:|---:|---:|
| 0 | 25 | 111.62 | 41.32 |
| 1 | 27 | 1803.89 | 40.91 |
| 2 | 27 | 185.04 | 36.49 |
| 3 | 25 | 517.37 | 60.22 |
| 4 | 21 | 214.67 | 27.11 |
| 5 | 21 | 52.47 | 30.22 |

Lens shift and pose are under-constrained without camera metadata. Relatively large
shift estimates remain on REF_00_Oblique_Aerial, REF_01_Lower_Axial, REF_02_Higher_Wide; some
parameters reach bounds. Their physical values are estimates, not recovered lenses.
No exact multi-view match or definite contradiction between the images is claimed.

## Shared geometry changes

- Tapered outer barriers and a separate median profile; configurable stripe angle,
  period and duty cycle. Exactly two dashed dividers per carriageway, with solid
  edge lines. Marking widths, dash length and pitch are configurable.
- Tapered non-emissive streetlights, diagonal arms and thin fixtures, shared as a
  reusable mesh. No actual streetlight light sources exist.
- Editable piers/caps and service roads/pavements. Nominal underside-of-cap clearance
  is about 6.2 m in the model, before the ground surface thickness; this is an estimate.
- Lower clad construction mass with **no solid block behind the upper floors**.
  Slabs, columns and lattice crane remain editable geometry.
- Irregular residential footprints, major wings, roof levels and visible gaps;
  stepped WESTGATE and commercial masses. This is volume work, not window detailing.
- Pavilion barrel roof and open arches, plus the distant stem-and-bowl water tank.
- Editable transmission lattice, crossarms, insulators and continuous sagging cables.
  Pylon footprint checks find no overlap with primary residential mass rectangles.
- Reference-informed low-rise, midground and distant urban zones use linked geometry.
  Irregular clustered canopy placeholders replace the repeated avenues; local
  top-down green zones improve continuity. Nearby buildings remain actual meshes.

All physical dimensions remain provisional visual estimates. The current fitted
construction height is 145.0 m; it is **not surveyed**.
The corridor constraint takes precedence over a lower unconstrained image error,
because the unconstrained fit put pylons through building masses.

## Camera review and remaining mismatches

| View | Improvements | Still unresolved |
|---|---|---|
| 00 oblique | Better road coverage, city layers, editable supports and less uniform apartments | Pavilion visibility/vertical placement, exact tower framing, apartment setbacks and some streetlight projections |
| 01 lower axial | Road convergence and stepped left commercial massing; open construction silhouette | Prominent fixture phase/scale, partially occluded pavilion and exact façade corners |
| 02 higher wide | Horizon and city extent improved; unintended near pylon placement reviewed in the shared corridor | Exact apartment roof projections, pavilion position, city density and canopy coverage |
| 03 centred | X=0, no yaw/roll, symmetric road; nearest fixture phase and lens widened for crane headroom | Foreground fixture still differs in size/height; tower/crane headroom and pavilion retain significant residuals |
| 04 orthographic | Exact vertical engineering camera and measurable cross-section | Orthographic projection cannot match roof-side perspective or top/base parallax of a tall pylon; footprint/phase errors remain |
| 04P perspective | Separate exact vertical perspective camera; building sides become visible | Approximate height/focal scale; not a uniquely calibrated source camera; pylon/pavilion parallax remains imperfect |
| 05 reverse | Same world with pylons/apartments left and commercial masses right; wider lens for near pylon headroom | WESTGATE proportions, nearest pylon/fixture framing, water-tank projection and distant road termination |

`REF_04_Top_Down_90deg` is labelled ENGINEERING / ORTHOGRAPHIC in its purpose property.
`REF_04P_Top_Down_Perspective` is labelled REFERENCE MATCH / PERSPECTIVE.
Both point exactly down Z. The engineering camera was not tilted to imitate the photo.

No real crest has been established across multiple references. The deck stays level;
neither a crest nor hidden ends were invented to make one image fit. Remaining
differences are reconstruction/correspondence errors, not proof the sources disagree.

## Coverage without animation

Uninterrupted 40-second travel is 777.8–833.3 m
for the truck and 833.3–888.9 m for the Jeep.
Braking and the final stop will reduce actual travel, but neither timing nor starting
positions is finalised here.

The 1,500 m main deck has 461.1 m slack after the worst travel
distance plus nominal 75 m camera margins at both ends. The candidate detailed region
Y=-350..650 is 1,000 m. It leaves only 111.1 m total around an uninterrupted fastest
Jeep path; reserving 75 m at both ends would exceed that region by
38.9 m. Tracking and establishing coverage must therefore be allocated by shot,
or benefit from the later braking distance reduction.

Main-deck end cuts project into validation views. Projection was checked, not full
occlusion or every future camera. Background urban geometry extends beyond the main
deck, but does not hide its physical termination. Lightweight background road/deck
continuations, shot restrictions or an explicitly justified future extension will be
needed before final camera approval. None is silently substituted for a real crest.
See [coverage data](stage_02a_revision_coverage.json) and the annotated overview.

## Performance and repeatability

Blender 4.5.17 LTS, EEVEE, 960×540, 32 samples, AMD Radeon Pro 5500M via Metal.
The retained macOS report lists 8 GB VRAM. Available/free VRAM is not exposed by the
inspected APIs. No performance figure here is a prediction for rain or final rendering.

| Metric | Stage 02A baseline | Stage 02A-R |
|---|---:|---:|
| Scene objects including review cameras | 1463 | 4266 |
| Unique source mesh datablocks | 955 | 96 |
| Evaluated triangles, meshes and curves | 91404 | 285660 |
| Six-reference average render seconds | 2.102 | 1.017 |

Wall times include PNG writing. Cache warmth/system load differ, so the lower measured
average does not demonstrate a guaranteed speed-up. Linked meshes reduce source data
while the denser city/canopies increase total objects and evaluated geometry.

| Render camera | Seconds |
|---|---:|
| REF_00_Oblique_Aerial | 0.982 |
| REF_01_Lower_Axial | 1.047 |
| REF_02_Higher_Wide | 1.032 |
| REF_03_Centred_Axial | 1.018 |
| REF_04_Top_Down_90deg | 0.986 |
| REF_05_Opposite_Direction | 1.038 |
| REF_04P_Top_Down_Perspective | 1.045 |
| DIAG_Full_Environment_Overview | 1.005 |
| DIAG_Road_Cross_Section | 1.065 |
| DIAG_Service_Road_And_Piers | 1.029 |
| DIAG_Streetlight_Closeup | 1.029 |
| DIAG_Construction_Silhouette | 0.999 |
| DIAG_Transmission_Silhouette | 1.030 |

Two sequential builds in the same loaded script namespace produced 4260
objects each and identical recorded fingerprints. With diagnostics the scene contains
13 cameras: six original validation cameras, one vertical perspective camera and six
technical cameras. No duplicate accumulation was found. The fingerprint checks names,
transforms, mesh vertex/face counts and camera settings, not every vertex coordinate.
See [rebuild check](stage_02a_revision_rebuild_check.json) and
[performance data](stage_02a_revision_performance.json).

## Review images

Three-panel canvases show original LEFT, v005 MIDDLE, refined RIGHT. Source images
are resized to 960×540 per panel, with an additional title strip; scene renders remain
960×540. Original files remain full resolution and unchanged.

- REF 00: [original](../references/0.png), [v005](../previews/stage_02a/ref_00_greybox.png), [refined](../previews/stage_02a_revision/ref_00_refined.png), [three-panel](../previews/stage_02a_revision/ref_00_three_panel.png), [control overlay](../previews/stage_02a_revision/ref_00_controls.png).
- REF 01: [original](../references/1.png), [v005](../previews/stage_02a/ref_01_greybox.png), [refined](../previews/stage_02a_revision/ref_01_refined.png), [three-panel](../previews/stage_02a_revision/ref_01_three_panel.png), [control overlay](../previews/stage_02a_revision/ref_01_controls.png).
- REF 02: [original](../references/2.png), [v005](../previews/stage_02a/ref_02_greybox.png), [refined](../previews/stage_02a_revision/ref_02_refined.png), [three-panel](../previews/stage_02a_revision/ref_02_three_panel.png), [control overlay](../previews/stage_02a_revision/ref_02_controls.png).
- REF 03: [original](../references/3.png), [v005](../previews/stage_02a/ref_03_greybox.png), [refined](../previews/stage_02a_revision/ref_03_refined.png), [three-panel](../previews/stage_02a_revision/ref_03_three_panel.png), [control overlay](../previews/stage_02a_revision/ref_03_controls.png).
- REF 04: [original](../references/4.png), [v005](../previews/stage_02a/ref_04_greybox.png), [refined](../previews/stage_02a_revision/ref_04_refined.png), [three-panel](../previews/stage_02a_revision/ref_04_three_panel.png), [control overlay](../previews/stage_02a_revision/ref_04_controls.png).
- REF 05: [original](../references/5.png), [v005](../previews/stage_02a/ref_05_greybox.png), [refined](../previews/stage_02a_revision/ref_05_refined.png), [three-panel](../previews/stage_02a_revision/ref_05_three_panel.png), [control overlay](../previews/stage_02a_revision/ref_05_controls.png).

- [Vertical perspective image](../previews/stage_02a_revision/ref_04p_perspective.png) and [comparison](../previews/stage_02a_revision/ref_04p_three_panel.png).
- [Annotated environment overview](../previews/stage_02a_revision/diag_full_environment_annotated.png).
- [Deck cross-section](../previews/stage_02a_revision/diag_road_cross_section.png).
- [Service roads and supporting piers](../previews/stage_02a_revision/diag_service_road_piers.png).
- [Streetlight](../previews/stage_02a_revision/diag_streetlight.png).
- [Open construction/crane silhouette](../previews/stage_02a_revision/diag_construction_silhouette.png).
- [Transmission silhouette](../previews/stage_02a_revision/diag_transmission_silhouette.png).

## Rebuild sequence

The committed `scripts/scene_config.json` is the solved configuration and source of
truth. In Blender, execute through MCP:

```python
import runpy
runpy.run_path('PROJECT_ROOT/scripts/02a_refine_flyover_greybox.py', run_name='__main__')
runpy.run_path('PROJECT_ROOT/scripts/02a_revision_validate.py', run_name='__main__')
```

The build writes a fresh unused `s02ar_flyover_refined_vNNN.blend`; validation adds
technical cameras and renders to `previews/stage_02a_revision/`. Save another unused
revision after validation to preserve those technical cameras. Owned S02A collections
are rebuilt; unowned user objects are retained. Original references and milestones
are not overwritten. Shared materials, mesh normals, seed, lane count and camera
types are validated. Final config reproduces the reviewed scene without rerunning fit.

`02a_revision_prepare.py` is the historical preparation step and **resets the solved
configuration**; do not run it for a normal rebuild. The frozen baseline config is
`scene_config_stage_02a_baseline.json`. `02a_camera_calibration.py` exposes baseline,
camera-only, association, shared fit and metric functions for further supervised
calibration. Re-optimisation changes the solution and is separate from reconstruction.

## Repository review

`.gitignore` now excludes local environments/caches, .env files and private-key /
credential file formats. No likely credential was found by the limited project-text
heuristic scan. This is not a comprehensive secret audit. Historical absolute paths,
hardware information and supplied imagery are already present in the public repo;
no tracked file was deleted/untracked and no Git history was rewritten.

There are 14 files over 5 MiB and 0 over 100 MiB. Blender revisions and
review PNGs are intentional deliverables. Future full-resolution sequences and caches
should be reviewed for LFS or separate artifact hosting. No new licence to reuse the
supplied reference imagery is asserted. Details: [repository audit](stage_02a_revision_repository_audit.json).

Review corrections remain necessary before Stage 02A approval. Stage 02B remains gated.
