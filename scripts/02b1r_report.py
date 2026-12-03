"""Generate the controlled refinement review report from recorded evidence."""
import json,hashlib,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(name):return json.loads((ROOT/'documentation'/name).read_text())
def write(name,data):(ROOT/'documentation'/name).write_text(json.dumps(data,indent=2)+'\n')

def report():
    b=read('stage_02b_1r_baseline.json');v=read('stage_02b_1r_validation.json');a=read('stage_02b_1r_camera_audit.json')
    exp=read('stage_02b_1r_compile_investigation.json');settings=read('stage_02b_1r_material_settings.json');cp=read('stage_02b_1_checkpoint.json')
    probe=read('stage_02b_1r_optimisation_probe.json');warm=read('stage_02b_1r_optimisation_warm_probe.json');reload=read('stage_02b_1r_reload_probe.json')
    assert all(v['checks_after'].values())
    for path in [cp['source'],cp['recovery_copy']]:assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==cp['sha256']
    mean=lambda xs:statistics.mean(x['seconds'] for x in xs)
    trials='\n'.join(f"| {t['source_camera'].replace('REF_04_Top_Down_90deg','04 ORTHO').replace('REF_04P_Top_Down_Perspective','04P PERSPECTIVE')} / {t['label']} | {t['comparable_endpoints'][0]['span_px']:.2f} | {t['road_rms_px']:.2f} | {t['context_rms_px']:.2f} |" for t in a['trials'])
    timed='\n'.join(f"| {x['camera']} | {next(t['seconds'] for t in b['renders'] if t['camera']==x['camera']):.3f} | {x['seconds']:.3f} |" for x in v['reference_renders'])
    checks='\n'.join('- '+k+': PASS' for k in v['checks_after'])
    refs='\n'.join(f'- [REF {k} comparison](../previews/stage_02b_1r/ref_{k}_three_panel.png)' for k in ['00','01','02','03','04','04p','05'])
    details='\n'.join(f"- [{Path(x['path']).stem.replace('detail_','').replace('_',' ')}](../{x['path']})" for x in v['detail_renders'])
    daylight='\n'.join(f"- [{Path(x['path']).stem.replace('daylight_','').replace('_',' ')}](../{x['path']})" for x in v['directional_validation']['renders'])
    asset=read('stage_02b_1_asset_register.json');asset['stage']='02B-1R';asset['library']='assets/environment/stage_02b_1r/infrastructure_materials.blend'
    asset['refinement_script']='scripts/02b1r_materials.py';asset['refinement_notes']=settings
    for e in asset['assets']:
        if e.get('required'):
            assert hashlib.sha256((ROOT/e['local_path']).read_bytes()).hexdigest()==e['sha256']
            e['modifications']+='; Stage 02B-1R refines existing shader grain/roughness; source file unchanged'
    asset['dependencies_unchanged']=True;write('stage_02b_1r_asset_register.json',asset)
    text=f'''# Stage 02B-1R — controlled infrastructure refinement

**Delivered for visual review; infrastructure is not declared photorealistic by automated checks.**
Stage 02B-2 has not started. No vehicles, animation, physics, rain, wetness, night lighting,
new buildings or vegetation were developed.

Scene: [{v['scene']}](../{v['scene']}). Source: `scenes/work/s02b1_infrastructure_v005.blend`.
All previous milestones, scripts, configurations, reports and reference images are preserved.
The approved v009 original and recovery copy match SHA-256 `{cp['sha256']}`.

## Changes and material settings

This pass changes shared shaders only. **Every production mesh vertex, topology,
stored transform, sampled modifier setting and cable point/radius has the same recorded
digest as v005**: `{b['geometry_sha256']}`. Road dimensions remain 1500 × 23.7 m,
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
{trials}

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

{refs}

Thirteen neutral-light detail images at 1280×720 include every requested distance and asset:

{details}

Three additional 1280×720 material validation images use a separate temporary scene:

{daylight}

That setup uses a directional sun (energy 3, angular diameter 0.53°), lower world fill
(0.18), natural geometry shadows and EEVEE ray tracing at 64 samples. The production
sun/world are not edited. The temporary scene/light/world are deleted before saving.
There is no added fog, depth of field, exposure treatment, grading or darkness.

## Performance investigation

Blender 4.5.17 LTS / EEVEE / AMD Radeon Pro 5500M / Metal. The accepted 8 GB VRAM
capacity is unchanged; free VRAM is not exposed by the inspected APIs.
Production reference previews use identical cameras, 960×540 and 32 samples.

The first experiment added nested asphalt bump and warped texture coordinates. Its first
reference render took **{exp['reference_renders'][0]['seconds']:.2f} s**; a process sample showed
Metal pipeline compilation. Warm reference renders were around 4.2 s. The MCP request
hit its 300-second timeout, but Blender continued normally, wrote all results and saved
experimental v002. No approved file was overwritten and no restart was needed.

The delivered shader removes those experimental branches and keeps a single asphalt bump
plus the original rotated texture blend. The first revised probe took **{probe['seconds']:.2f} s**;
the next probe took **{warm['seconds']:.2f} s**. A later reopened-scene probe took
**{reload['seconds']:.2f} s**. These are measured probes, not guarantees
about a cold driver cache on another workstation.

The unchanged v005 baseline initially averaged **{mean(b['initial_renders']):.3f} s**, then
averaged **{mean(b['renders']):.3f} s** when rechecked later in the same session. Because
even the unchanged file slowed, the full wall-time difference cannot be attributed to
the refinement. Driver/cache/system conditions are uncontrolled; no specific thermal or
memory cause has been verified. Equivalent rechecked timings are reported below.

| Camera | v005 recheck seconds | Final refinement seconds |
|---|---:|---:|
{timed}

Final mean **{mean(v['reference_renders']):.3f} s**; rechecked baseline mean **{mean(b['renders']):.3f} s**.
The measured final mean is **{(mean(v['reference_renders'])/mean(b['renders'])-1)*100:.1f}% higher** than the rechecked baseline.
The micro-pore/metal shaders add sampling cost; the shader tree simplification addresses
the clearest avoidable compilation cost. Temporary 64-sample directional tests are not
included in this neutral comparison. Future user workloads may differ.

Production geometry stays **{v['evaluated_visible_triangles']:,} visible evaluated triangles**
and **{v['unique_meshes']} unique meshes**. Objects change only from 4,968 to {v['objects']:,}
because of three review cameras. There are {v['unique_materials']} used scene materials
and the same two 2048² image maps. Conservative RGBA32F+mipmap estimate remains
{v['texture_gpu_estimate_bytes']/1024**2:.1f} MiB, excluding geometry/framebuffers/caches.
Working viewport remains solid; no subdivision or new production mesh is introduced.
Review blend size is {v['blend_bytes']:,} bytes with project-relative external maps.
Neutral detail renders range from {min(x['seconds'] for x in v['detail_renders']):.2f} to
{max(x['seconds'] for x in v['detail_renders']):.2f} s. The three temporary 64-sample directional
tests take {', '.join(f"{x['seconds']:.2f}" for x in v['directional_validation']['renders'])} s.

## Validation and reproducibility

{checks}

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
'''
    (ROOT/'documentation/stage_02b_1r_report.md').write_text(text)
    cfg=dict(stage='02B-1R review pending',source_scene='scenes/work/s02b1_infrastructure_v005.blend',scene=v['scene'],geometry_sha256=b['geometry_sha256'],cameras=b['cameras'],lighting=b['lighting'],material_settings=settings,road_dimensions_unchanged=True,wetness=0)
    (ROOT/'scripts/scene_config_stage_02b_1r.json').write_text(json.dumps(cfg,indent=2)+'\n')
    s=f'''Ahmedabad Iskcon Flyover — Blender cinematic project

CURRENT REVIEW
Stage 02B-1 geometry conditionally accepted; Stage 02B-1R materials and reference
reconciliation delivered for review. Stage 02B-2 has not started.
Open {v['scene']}.
Read documentation/stage_02b_1r_report.md and previews/stage_02b_1r/.
Production geometry, seven reference cameras and neutral lighting are unchanged.

CONTINUITY AND RECOVERY
Metric Z-up, hero +Y on negative X, outer-left lane X=-9.4m.
Primary deck 1500 x 23.7m; three 3.5m lanes each direction; surface Z=8.03m.
Approved source scenes/work/s02ar_flyover_refined_v009.blend and its copy under
scenes/milestones/ remain unchanged. Stage 02B-1 source v005 is also unchanged.
Historic scripts, configs, reports and all 14 references are preserved.
No vehicles, animation, rain, wetness, physics, night lighting or grading.
All streetlights remain switched off.

REBUILD THROUGH BLENDER MCP
Open scenes/work/s02b1_infrastructure_v005.blend, then run in order:
  scripts/02b1r_common.py
  scripts/02b1r_camera_audit.py
  scripts/02b1r_materials.py
  scripts/02b1r_validate.py
  scripts/02b1r_package.py
Use runpy.run_path('PROJECT_ROOT/scripts/FILE.py', run_name='__main__').
All new saves use unused version numbers. Do not run the historic greybox reset.
Then run python3 scripts/02b1r_report.py locally for documentation/registers.
Earlier pipeline instructions remain in the corresponding historic stage reports.

ASSETS AND REVIEW
Required Poly Haven CC0 maps remain committed and unchanged under textures/.
Keep repository folders intact; scene paths are relative. Optional packed copy:
File > External Data > Pack Resources, then Save As a NEW file.
Reusable current library: assets/environment/stage_02b_1r/infrastructure_materials.blend.
Asset register: documentation/stage_02b_1r_asset_register.json.
Seven three-panel comparisons, thirteen neutral detail views and three temporary
directional-light validation renders are under previews/stage_02b_1r/.
Source width mismatch, paint clearance, hidden mounting hardware and performance
variation are documented candidly. Visual approval remains pending.

references/ scripts/ assets/ textures/ scenes/ previews/ renders/ documentation/
No third-party reuse licence is asserted for the supplied reference imagery.
No paid providers or purchased assets were used.
'''
    (ROOT/'README.txt').write_text(s)
    plan=read('production_plan_v004.json');plan['version']=5
    plan['status']='Stage 02B-1 geometry conditionally accepted; Stage 02B-1R delivered for visual review; Stage 02B-2 not started'
    plan['stage_02b_1_delivery']['status']='geometry conditionally accepted; materials refined in Stage 02B-1R'
    plan['stage_02b_1r_delivery']=dict(scene=v['scene'],report='documentation/stage_02b_1r_report.md',previews='previews/stage_02b_1r/',status='review pending',geometry_unchanged=True)
    write('production_plan_v005.json',plan)
    print('Generated Stage 02B-1R report',len(text.splitlines()),'lines')

if __name__=='__main__':report()
