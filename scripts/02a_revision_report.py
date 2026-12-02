"""Generate the Stage 02A-R review report/plan from recorded measurements.

System Python, no Blender scene modifications. Does not rerun calibration.
"""
from pathlib import Path
import json,hashlib,re,struct

ROOT=Path(__file__).resolve().parents[1]
def read(name):return json.loads((ROOT/name).read_text())
cfg=read('scripts/scene_config.json');alignment=read('documentation/camera_alignment_metrics.json')
perf=read('documentation/stage_02a_revision_performance.json');coverage=read('documentation/stage_02a_revision_coverage.json')
rebuild=read('documentation/stage_02a_revision_rebuild_check.json');r=cfg['refinement']
latest=perf['final_open_blend'];stable=alignment['stable_baseline_in_frame_subset'];road=alignment['road_constraints']

# Report only filenames if a likely credential is detected, never its contents.
patterns=[re.compile(x) for x in [r'gh[pousr]_[A-Za-z0-9]{25,}',r'AKIA[A-Z0-9]{16}',r'-----BEGIN [A-Z ]*PRIVATE KEY-----',r'sk-[A-Za-z0-9]{32,}']]
suspect=[];large=[]
for p in ROOT.rglob('*'):
    if not p.is_file() or '.git' in p.parts or '__pycache__' in p.parts:continue
    if p.stat().st_size>5*1024*1024:large.append({'file':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size})
    if p.suffix in ('.py','.json','.md','.txt') and p.stat().st_size<2*1024*1024:
        body=p.read_text(errors='replace')
        if any(pat.search(body) for pat in patterns):suspect.append(p.relative_to(ROOT).as_posix())
assert not suspect,'Potential credential material requires review in these files: '+str(suspect)
audit={'scope':'Project text files excluding .git and Python caches; heuristic check, not a comprehensive security audit',
       'likely_credential_files':suspect,'large_files_over_5MiB':large,
       'files_over_100MiB':[e for e in large if e['bytes']>100*1024*1024],
       'public_context':'Original supplied references, user registration numbers and historical machine paths/hardware records are already public in the existing repository. No tracked files were deleted or untracked; no history rewrite.',
       'ignore_changes':'Future .env files, virtualenv/cache directories, private-key formats and credentials*.json ignored; all production .blend revisions and review PNGs retained.',
       'future_review':'Full-resolution image sequences, simulation caches and future large binaries should be reviewed for Git LFS or separate artifact hosting before upload.'}
(ROOT/'documentation/stage_02a_revision_repository_audit.json').write_text(json.dumps(audit,indent=2)+'\n')

per_view=[]
for key in ('0','1','2','3','4','5'):
    before=alignment['baseline']['views'][key];after=alignment['refined']['views'][key]
    per_view.append(f"| {key} | {after['count']} | {before['rms_preview_px']:.2f} | {after['rms_preview_px']:.2f} |")
timings=[]
for e in perf['renders']:timings.append(f"| {e['camera']} | {e['seconds_wall_including_write']:.3f} |")
gallery=[]
for i in range(6):
    gallery.append(f"- REF {i:02d}: [original](../references/{i}.png), [v005](../previews/stage_02a/ref_{i:02d}_greybox.png), [refined](../previews/stage_02a_revision/ref_{i:02d}_refined.png), [three-panel](../previews/stage_02a_revision/ref_{i:02d}_three_panel.png), [control overlay](../previews/stage_02a_revision/ref_{i:02d}_controls.png).")
large_shifts=[e['name'] for e in cfg['cameras'] if abs(e.get('shift_x',0))>.1 or abs(e.get('shift_y',0))>.1]
text=f'''# Stage 02A-R — geometry and reference alignment review

**Status: review package complete; Stage 02A is NOT approved. Stage 02B has not started.**

Latest scene: [{latest}](../{latest}). Baseline: `s02a_flyover_greybox_v005.blend`.
All original reference images, baseline previews and prior scene versions are retained.
One shared editable scene, metric units and Z-up. The 1,500 m deck and exactly three
lanes per direction are preserved. Hero +Y / negative-X / outer-left lane remains
unchanged. No vehicles, animation, rain, night setup, final textures or paid assets.

## Measured alignment

{alignment['refined']['control_count']} normalised image controls are recorded in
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

**The fixed baseline-in-frame, in-front subset of {stable['count']} controls improves
from {stable['baseline_rms_px']:.2f} to {stable['refined_rms_px']:.2f} RMS pixels
({stable['improvement_percent']:.1f}% reduction).** Road constraints improve from
{road['baseline_rms_px']:.2f} to {road['refined_rms_px']:.2f} RMS pixels
({road['improvement_percent']:.1f}% reduction), at 960×540.

These are fitting residuals, not independent accuracy measurements. There is no
held-out ground truth. The all-control RMS below includes extreme off-frame and
behind-camera baseline projections and a zero-weight top-down diagnostic; it must
not be used as a headline improvement percentage. See the full per-control data in
[camera_alignment_metrics.json](camera_alignment_metrics.json).

| Reference | Controls | Baseline all-control RMS px | Revised all-control RMS px |
|---|---:|---:|---:|
{chr(10).join(per_view)}

Lens shift and pose are under-constrained without camera metadata. Relatively large
shift estimates remain on {', '.join(large_shifts) or 'none of the cameras'}; some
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
construction height is {r['construction']['height_m']:.1f} m; it is **not surveyed**.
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

Uninterrupted 40-second travel is {coverage['truck_uninterrupted_distance_m'][0]:.1f}–{coverage['truck_uninterrupted_distance_m'][1]:.1f} m
for the truck and {coverage['jeep_uninterrupted_distance_m'][0]:.1f}–{coverage['jeep_uninterrupted_distance_m'][1]:.1f} m for the Jeep.
Braking and the final stop will reduce actual travel, but neither timing nor starting
positions is finalised here.

The 1,500 m main deck has {coverage['main_deck_slack_after_max_travel_and_margins_m']:.1f} m slack after the worst travel
distance plus nominal 75 m camera margins at both ends. The candidate detailed region
Y=-350..650 is 1,000 m. It leaves only 111.1 m total around an uninterrupted fastest
Jeep path; reserving 75 m at both ends would exceed that region by
{coverage['detail_region_shortfall_for_75m_margins_m']:.1f} m. Tracking and establishing coverage must therefore be allocated by shot,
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
| Scene objects including review cameras | {perf['baseline_scene']['object_count']} | {perf['object_count']} |
| Unique source mesh datablocks | {perf['baseline_scene']['unique_mesh_datablocks']} | {perf['unique_meshes']} |
| Evaluated triangles, meshes and curves | {perf['baseline_scene']['evaluated_scene_geometry']['triangles']} | {perf['evaluated_triangles']} |
| Six-reference average render seconds | {perf['baseline_reference_average_seconds']:.3f} | {perf['reference_camera_average_seconds']:.3f} |

Wall times include PNG writing. Cache warmth/system load differ, so the lower measured
average does not demonstrate a guaranteed speed-up. Linked meshes reduce source data
while the denser city/canopies increase total objects and evaluated geometry.

| Render camera | Seconds |
|---|---:|
{chr(10).join(timings)}

Two sequential builds in the same loaded script namespace produced {rebuild['first_build_count']}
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

{chr(10).join(gallery)}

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

There are {len(large)} files over 5 MiB and {len(audit['files_over_100MiB'])} over 100 MiB. Blender revisions and
review PNGs are intentional deliverables. Future full-resolution sequences and caches
should be reviewed for LFS or separate artifact hosting. No new licence to reuse the
supplied reference imagery is asserted. Details: [repository audit](stage_02a_revision_repository_audit.json).

Review corrections remain necessary before Stage 02A approval. Stage 02B remains gated.
'''
(ROOT/'documentation/stage_02a_revision_report.md').write_text(text)

plan=read('documentation/production_plan_v002.json');plan['version']=3
plan['status']='Stage 02A technical foundation accepted; approval withheld; Stage 02A-R delivered for review; Stage 02B not authorised'
plan['stage_2a_revision_delivery']={'latest_scene':latest,'report':'documentation/stage_02a_revision_report.md',
 'previews':'previews/stage_02a_revision/','configuration':'scripts/scene_config.json',
 'controls':'documentation/camera_control_points.json','alignment_metrics':'documentation/camera_alignment_metrics.json',
 'landmark_map':'documentation/landmark_map_stage_02a_revision.json','coverage':'documentation/stage_02a_revision_coverage.json',
 'baseline_scene':cfg['refinement']['baseline_scene'],'approved':False}
for e in plan['milestones']:
 if e['stage']=='2A':e['status']='technical foundation accepted; final approval withheld pending refinement review'
 if e['stage']=='2B':e['status']='not authorised; awaits explicit Stage 02A approval'
plan['milestones'].insert(2,{'stage':'2A-R','script':'02a_refine_flyover_greybox.py','status':'delivered for review; not approved',
 'review':'Measured image controls, shared geometry refinement, coverage, diagnostics, repeatability and repository upload'})
plan['coverage_assessment']=coverage['decision'];plan['road_profile_decision']=r['road_profile_decision']
plan['refinement_dimensions_status']='All physical dimensions remain provisional, including fitted model dimensions.'
out=ROOT/'documentation/production_plan_v003.json'
out.write_text(json.dumps(plan,indent=2)+'\n')

readme=(ROOT/'README.txt').read_text()
readme=readme.replace('Stage 2A greybox delivered for review.','Stage 02A-R refinement delivered for review; Stage 02A is NOT approved.')
readme=re.sub(r'Open scenes/work/[^\s]+\.blend', 'Open '+latest, readme, count=1)
readme=readme.replace('Earlier incremental versions v001-v004 are preserved in the same directory.','Original Stage 02A v001-v005 and all refinement working revisions are preserved.')
readme=readme.replace('The six named REF_* cameras share one editable 1,500 m flyover environment.','Seven reference cameras (including orthographic and perspective top-down views)\nand six technical cameras share one editable 1,500 m flyover environment.')
readme=readme.replace('documentation/stage_02a_validation_report.txt','documentation/stage_02a_revision_report.md')
readme=readme.replace('previews/stage_02a/ contains six 960x540 renders and six side-by-side comparisons\n(reference LEFT, greybox RIGHT). Camera matches and physical sizes are estimates.',
 'previews/stage_02a_revision/ contains 13 scene renders, annotated diagnostics,\ncontrol overlays and three-panel comparisons: reference LEFT, v005 MIDDLE,\nrefinement RIGHT. Original Stage 02A previews remain in previews/stage_02a/.\nCamera matches and physical sizes are estimates; significant residuals remain.')
readme=readme.replace('scripts/02a_build_flyover_greybox.py','scripts/02a_refine_flyover_greybox.py')
readme=readme.replace('The stage validation functions are in scripts/02a_validate_greybox.py.',
 'Render the review package using scripts/02a_revision_validate.py, then save a fresh\nrevision to retain the technical cameras. Read the report for calibration/rebuild\ndetails. Do not run 02a_revision_prepare.py for a normal rebuild: it resets the\nsolved configuration. The old baseline config and scripts remain preserved.')
readme=readme.replace('Use the latest scene for review; v001 is the initial greybox, not the final revision.',
 'Use the latest refinement scene for review; original Stage 02A v005 is the baseline.\nStage 02B remains gated on explicit approval of Stage 02A.')
(ROOT/'README.txt').write_text(readme)
print('Wrote revision report, production plan v003, repository audit and updated README.')
