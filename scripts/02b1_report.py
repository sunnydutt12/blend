"""Generate Stage 02B-1 review documentation from measured data; stdlib only."""
from pathlib import Path
import json,hashlib,statistics,struct
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text())
def dump(p,d):(ROOT/p).write_text(json.dumps(d,indent=2)+'\n')

def report():
    b=read('documentation/stage_02b_1_baseline.json');v=read('documentation/stage_02b_1_validation.json')
    a=read('documentation/stage_02b_1_camera_audit.json');vp=read('documentation/stage_02b_1_viewport.json')
    cp=read('documentation/stage_02b_1_checkpoint.json');rep=read('documentation/stage_02b_1_repeatability.json')
    portable=read('documentation/stage_02b_1_portability.json');assets=read('documentation/stage_02b_1_asset_register.json')
    assert hashlib.sha256((ROOT/cp['source']).read_bytes()).hexdigest()==cp['sha256']
    assert hashlib.sha256((ROOT/cp['recovery_copy']).read_bytes()).hexdigest()==cp['sha256']
    assert hashlib.sha256((ROOT/'scripts/scene_config_stage_02ar_approved.json').read_bytes()).hexdigest()==cp['config_sha256']
    assert all(v['geometry']['checks'].values()) and portable['passed'] and rep['identical']
    before=statistics.mean(t['seconds'] for t in b['renders']);after=statistics.mean(t['seconds'] for t in v['reference_renders'])
    cameras=[]
    for e in a['trials']:
        t=e['tests'];pre=t[0];post=t[1]
        cameras.append(f"| {e['camera']} | {pre['groups_rms_px']['top_road_line']:.2f} → {post['groups_rms_px']['top_road_line']:.2f} | {pre['groups_rms_px']['landmark']:.2f} → {post['groups_rms_px']['landmark']:.2f} | {pre['context_rms_px']:.2f} → {post['context_rms_px']:.2f} |")
    checks='\n'.join(f"- {k}: **PASS**" for k in v['geometry']['checks'])
    timings='\n'.join(f"| {x['camera']} | {next(t['seconds'] for t in b['renders'] if t['camera']==x['camera']):.3f} | {x['seconds']:.3f} |" for x in v['reference_renders'])
    gallery='\n'.join(f"- [REF {key} comparison](../previews/stage_02b_1/ref_{key}_three_panel.png)" for key in ['00','01','02','03','04','04p','05'])
    detail='\n'.join(f"- [{x['camera'].replace('S02B1_DETAIL_','').replace('_',' ')}](../{x['path']}) — {x['seconds']:.2f} s" for x in v['detail_renders'])
    txt=f'''# Stage 02B-1 — road and infrastructure review

Implementation and review package delivered. **Visual approval is pending.**
Stage 02A-R foundation was approved by the user at Git `fbdd2f9`.
Stage 02B-2 and all later production work remain outside this delivery.

Latest scene: [{v['scene']}](../{v['scene']}).
Recovery copy: [{cp['recovery_copy']}](../{cp['recovery_copy']}).
Original `{cp['source']}` and its approved configuration remain byte-for-byte unchanged.
Checkpoint SHA-256: `{cp['sha256']}`.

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
{chr(10).join(cameras)}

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

{gallery}

Infrastructure detail images are 1280×720, EEVEE, 32 samples:

{detail}

Initial diagnostic camera occlusion was corrected by moving review cameras only.
Every final reference/detail image was inspected through Blender MCP.

## Performance and device verification

Blender 4.5.17 LTS, EEVEE, **AMD Radeon Pro 5500M / Metal**, confirmed by the active GPU
API and successful scene renders. This does not establish Cycles GPU support.
GPU VRAM capacity is the previously verified 8 GB; free VRAM is not exposed here.

| Metric | Approved Stage 02A-R | Stage 02B-1 |
|---|---:|---:|
| Scene objects, including review cameras/proxies | 4,266 | {v['objects']:,} |
| Unique source meshes | 96 | {v['unique_meshes']} |
| Visible evaluated mesh/curve triangles | 285,660 | {v['evaluated_visible_triangles']:,} |
| Unique scene materials | {b['unique_materials']} | {v['unique_materials']} |
| Required texture images | 0 | 2 × 2048² |
| Seven reference mean render seconds | {before:.3f} | {after:.3f} |

The seven before/after timings use identical cameras/poses, 960×540, 32 samples and
EEVEE; only the two documented top-down framing parameters change. Times include PNG
writing. Shader caches and system load vary. An earlier cold pass took up to 5.96 s;
the final warmed measurements below are not a guaranteed future rendering rate.

| Camera | Before seconds | After seconds |
|---|---:|---:|
{timings}

Viewport redraw in the same 1568×975 window, REF 03 camera view, solid material colours,
two warmups then twelve redraws: **{vp['measurements'][0]['seconds_wall_per_iteration']*1000:.2f} → {vp['measurements'][1]['seconds_wall_per_iteration']*1000:.2f} ms**
per redraw. This measures redraw/operator time, not continuous navigation FPS.
The working viewport stays SOLID. Preview profiles use 32 samples; a documented 128-sample
1920×1080 still profile is available for later testing, not used for final production here.

Two shared maps total {(sum(e['bytes'] for e in assets['assets'] if e.get('required')))/(1024**2):.2f} MiB on disk.
Estimated RGBA float CPU buffers are at most 128 MiB; the conservative RGBA32F plus mipmap
GPU estimate is {v['texture_gpu_estimate_bytes']/1024**2:.1f} MiB. These estimates exclude
framebuffers, geometry, shader caches and other Blender memory; actual GPU storage varies.
The compact review blend is **{v['blend_bytes']:,} bytes**, with external shared maps.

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
Two sequential refinement calls each produced **{rep['first_objects']} objects**, identical
recorded fingerprints and no stage-object accumulation. That fingerprint covers names,
types, transforms, mesh counts and camera scales/lenses, not complete shader trees.
Protected environment vertices were checked separately against the approved blend.

## Geometry and continuity checks

{checks}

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
'''
    (ROOT/'documentation/stage_02b_1_report.md').write_text(txt)
    plan=read('documentation/production_plan_v003.json');plan['version']=4
    plan['status']='Stage 02A-R approved; Stage 02B-1 implementation delivered for review; Stage 02B-2 not started'
    plan['stage_2a_revision_delivery']['approved']=True
    plan['stage_02b_1_delivery']={'scene':v['scene'],'report':'documentation/stage_02b_1_report.md','previews':'previews/stage_02b_1/','status':'review pending','approved_checkpoint_sha256':cp['sha256']}
    for e in plan['milestones']:
        if e['stage'] in ['2A','2A-R']:e['status']='foundation approved by user at fbdd2f9; final photorealistic quality not implied'
        if e['stage']=='2B':e['status']='Split: 02B-1 infrastructure delivered for review; 02B-2 detailed environment not started'
    dump('documentation/production_plan_v004.json',plan)
    (ROOT/'README.txt').write_text(f'''Ahmedabad Iskcon Flyover — Blender cinematic project

CURRENT REVIEW
Stage 02A-R foundation approved at fbdd2f9. Stage 02B-1 infrastructure delivered
for visual review. Stage 02B-2 and later stages have not started.
Open {v['scene']} in Blender 4.5.17 LTS.
Read documentation/stage_02b_1_report.md and previews/stage_02b_1/.

CONTINUITY
One shared editable environment; metric Z-up, +Y hero travel on negative X.
Primary deck 1500 x 23.7 m; 3 x 3.5 m lanes each way; driving surface Z=8.03 m.
Both original and approved-copy v009 checkpoints are unchanged. No vehicles,
animation, rain, wetness, physics or night setup. All streetlights off.

REBUILD
Use Blender MCP and runpy.run_path('PROJECT_ROOT/scripts/FILENAME', run_name='__main__').
Open scenes/milestones/s02ar_APPROVED_v009.blend, then execute in order:
  02b1_material_test.py — inspect aerial/medium/close material tests first
  02b1_camera_audit.py
  02b1_refine_infrastructure.py
  02b1_validate.py
Scripts derive their root from __file__; no greybox rebuild is needed.
Frozen foundation configuration: scripts/scene_config_stage_02ar_approved.json.
Stage configuration: scripts/scene_config_stage_02b_1.json.
Do not run historical 02a_revision_prepare.py: it resets solved configuration.

ASSETS AND PORTABILITY
Keep the repository structure. Required Poly Haven CC0 maps are committed under
textures/polyhaven/asphalt_03/, with relative paths and a tested relocated scene.
Asset register: documentation/stage_02b_1_asset_register.json.
Reusable library: assets/environment/stage_02b_1/infrastructure_library.blend.
Optional packing: File > External Data > Pack Resources, Save As a NEW file.
Unused optional downloads and the redundant packed 02B-1 v001 bootstrap remain
local/ignored. Compact v002 and later work revisions are retained.

REVIEW CONTENTS
Seven three-panel source / approved foundation / new infrastructure comparisons,
eleven infrastructure details and six material-test views. All original 14
reference images and historic reviews remain unchanged. Top-down width mismatch
and other unresolved reference discrepancies are documented candidly.

STRUCTURE
references/ scripts/ assets/ textures/ scenes/work/ scenes/milestones/
previews/ renders/ documentation/

User-supplied reference imagery is included; no third-party reuse licence is asserted.
No paid generation providers or purchased assets were used.
''')
    print('Report:',len(txt.splitlines()),'lines; means',before,after)

if __name__=='__main__':report()
