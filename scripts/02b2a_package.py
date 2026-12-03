"""Build Stage 02B-2A documentation, registers and review ZIP locally.

Run after live MCP validation/export/portability tests. Does not launch Blender.
"""
import json,hashlib,statistics,zipfile,struct,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];DOC=ROOT/'documentation';OUT=ROOT/'previews/stage_02b_2a'
def read(name):return json.loads((DOC/name).read_text())
def write(name,data):(DOC/name).write_text(json.dumps(data,indent=2)+'\n')
def file_record(p):return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def package():
    val=read('stage_02b_2a_validation.json');perf=read('stage_02b_2a_performance.json');tower=read('stage_02b_2a_tower_reconciliation.json');port=read('stage_02b_2a_portability.json');tex=read('stage_02b_2a_texture_sources.json');cp=read('stage_02b_2a_checkpoint.json')
    assert port['status']=='PASS' and not port['module_dependency_missing']
    assert all(val['checks'].values()) and all(val['final_checks']['checks'].values())
    val['portability']=port;write('stage_02b_2a_validation.json',val)
    summary={}
    for label in sorted({r['label'] for r in perf['runs']}):
        warm=[r for r in perf['runs'] if r['label']==label and not r['cold']]
        times=[v['seconds'] for r in warm for v in r['renders']]
        summary[label]=dict(warm_cycles=len(warm),warm_samples=len(times),warm_mean_seconds=statistics.mean(times),warm_median_seconds=statistics.median(times),warm_min_seconds=min(times),warm_max_seconds=max(times),per_camera={c:dict(median=statistics.median(ts),min=min(ts),max=max(ts)) for c in {v['camera'] for r in warm for v in r['renders']} if (ts:=[v['seconds'] for r in warm for v in r['renders'] if v['camera']==c])})
    perf['summary']=summary;perf['interpretation']='Settings match, but times drift substantially within identical checkpoints. First/cache-transition cycles are separated; true machine-cold caches were not forced. Recheck pair is sequential, not a controlled thermal/OS experiment. Do not infer the entire difference as architecture-only cost.';write('stage_02b_2a_performance.json',perf)
    register=dict(stage='02B-2A',status='REVIEW_CHECKPOINT',external_assets=[tex],project_authored=dict(licence='No separate third-party asset licence claimed for project-authored geometry/materials.',libraries=[file_record(p) for p in sorted((ROOT/'assets/environment/stage_02b_2a').glob('*.blend'))],materials='18 authored shared shader definitions; final scene uses 32 total materials including infrastructure and city.'),existing_assets='Stage 02B-1R infrastructure and Poly Haven Asphalt 03 are unchanged; see previous asset register.',supplied_references='Reference photographs supplied by user; no independent reuse licence inferred.',paid_providers_used=False)
    write('stage_02b_2a_asset_register.json',register)
    try:
        vm=subprocess.run(['vm_stat'],capture_output=True,text=True,check=True).stdout
    except Exception as ex:vm='Unavailable: '+str(ex)
    write('stage_02b_2a_memory.json',dict(timestamp=time.strftime('%Y-%m-%dT%H:%M:%S%z'),process_peak_rss_bytes=val['process_peak_rss_bytes'],process_measurement='macOS getrusage ru_maxrss bytes; peak for the Blender process over the session, not isolated incremental scene RAM.',system_vm_stat=vm,system_measurement='System-wide VM page counters at package time, not Blender-only allocation.',gpu_memory_bytes=None,gpu_note=val['gpu_memory_note'],used_material_texture_gpu_estimate_bytes=val['texture_gpu_estimate_bytes'],cpu_image_float_buffer_upper_bytes=val['texture_cpu_float_buffer_upper_bytes'],texture_estimate_note='Image-size estimate only; excludes meshes, render targets, shadow/reflection buffers, reference-image GPU use, drivers and caches.'))
    cfg=json.loads((ROOT/'scripts/scene_config_stage_02b_2a.json').read_text());cfg.update(status='REVIEW_CHECKPOINT_AWAITING_APPROVAL',final_scene=val['scene'],actual_counts={k:val[k] for k in ['objects','unique_meshes','evaluated_visible_triangles','unique_materials','texture_images']},detail_tiers={'near':['LM-R01','LM-R02','LM-R03','LM-R10','LM-R11'],'far':['LM-R04','LM-R05','LM-R06','LM-R07','LM-R08','LM-R09'],'policy':'One shared production representation per landmark; no per-camera swaps.'});(ROOT/'scripts/scene_config_stage_02b_2a.json').write_text(json.dumps(cfg,indent=2)+'\n')
    rows='\n'.join(f"| {r['label']} / {r['cycle']} | {'First/cache transition' if r['cold'] else 'Warmed'} | {statistics.mean(v['seconds'] for v in r['renders']):.3f} | {min(v['seconds'] for v in r['renders']):.3f}–{max(v['seconds'] for v in r['renders']):.3f} |" for r in perf['runs'])
    checks='\n'.join(f'- {k}: **PASS**' for k in val['checks'])
    old=tower['original'];new=tower['revised'];b=summary['baseline'];r=summary['refined'];br=summary['baseline_recheck'];rr=summary['refined_recheck']
    report=f'''# Stage 02B-2A — landmark architecture review

**Status: implementation review checkpoint; visual approval pending.** Stage 02B-1R is the approved working foundation. Stage 02B-2B has not started. This package develops the primary architecture without changing road infrastructure, vegetation, production cameras or landmark location anchors.

## Delivery

- Production scene: `{val['scene']}`.
- Review images: `previews/stage_02b_2a/`.
- External review archive: `Stage_02B-2A_Review.zip` at project root.
- Reusable libraries: `assets/environment/stage_02b_2a/architecture_modules.blend` and `landmark_assets.blend`.
- Machine-readable inventory, validation, asset register, performance, tower reconciliation, distant mapping, internal QA, portability and memory records use the `documentation/stage_02b_2a_` prefix.
- Implementation config: `scripts/scene_config_stage_02b_2a.json`; the original proposed config and implementation plan are preserved as planning records.
- Foundation commit: `24cbf53e2cb4c59eb01f0c4fd780e424d7db4fe3`. The delivery commit is reported separately after committing; no self-referential hash is embedded in this archive.

## Architecture developed

The unfinished tower has a wider reference-supported body, a gridded lower enclosure, repeated exposed slab/column modules, open structural bays, restrained green screen geometry, yellow upper platform/enclosure and a separate lattice crane with mast, jib, counter-jib, counterweight, cabin and lifting cable. It remains unfinished.

Eleven apartment reconstruction slots retain their ground anchors and main/wing shells. Near buildings have actual recessed frame geometry, projecting balconies, railings, slab trims, pilasters, parapets and sparse rooftop service forms. Far buildings use simpler dimensional frame/pane modules. Repeated floors use arrays; individual facade and roof meshes remain editable. Materials and facade families vary across buildings. Exact parcel identity, many bay layouts and equipment placements remain inferred, so this is reference-informed architecture rather than a verified as-built reconstruction.

The commercial frontage and adjacent landmark have stepped shells, dimensional shopfronts, shallow entrance depth, separate blank signage faces, floor trims and parapets. WESTGATE has a dark curtain-wall grid, spandrels and editable visible roof lettering. No random brands were introduced. Existing pavilion geometry was preserved as the basis for smoother curved-roof ribs, arch and surface refinement; the distant water tank received restrained silhouette/surface refinement. All lighting emission stays disabled.

This is an architectural review environment. The preserved secondary-city boxes and vegetation crowns remain placeholders. The deliverable is not represented as final cinematic photorealism or final site accuracy.

## Dimensions and tower reconciliation

**Every real-world dimension is estimated.** Numeric values below describe model parameters, not survey accuracy. World anchor remains X={new['center_xy_m'][0]:.5f}, Y={new['center_xy_m'][1]:.5f}, Z=0m in all views.

| Tower parameter | Previous model | Revised model |
|---|---:|---:|
| Body width | {old['width_m']:.3f}m | {new['width_m']:.3f}m |
| Body depth | {old['depth_m']:.3f}m | {new['depth_m']:.3f}m |
| Body/platform level | {old['height_m']:.3f}m | {new['height_m']:.3f}m |
| Enclosed lower section | {old['cladding_height_m']:.3f}m | {new['cladding_height_m']:.3f}m |
| Exposed-floor pitch | {old['floor_pitch_m']:.3f}m | {new['floor_pitch_m']:.3f}m |

The upper yellow enclosure extends about 3.9m above the body/platform level. The repeated upper floor module has 18 instances. The previous crane envelope was retained approximately: top about {new['height_m']+new['crane_height_above_roof_m']:.2f}m above ground, with a roughly 75.16m jib/counter-jib span. Its detailed lattice is new, but no unsupported manufacturer identity is claimed.

Four forward views constrain two lower-body horizontal silhouette limits plus the Y positions of the top and enclosure transition. These 16 provisional scalar measurements improve from **{tower['original_pixel_rms']:.3f}px RMS to {tower['revised_pixel_rms']:.3f}px RMS** at 960×540. They are not a whole-location score. Picks are manual, approximately 6px uncertain, with vegetation occlusion and uncertain facade-centre correspondences. A free depth fit ran to an implausible bound; it was rejected and depth was restrained toward a provisional 32m prior near the old 30m estimate. Remaining horizontal offsets cannot be repaired by changing dimensions alone while the anchor/cameras are fixed. See reconciliation JSON for all per-view residuals.

Apartment main and wing dimensions remain the inherited estimates. Balconies project approximately 1.4m from facade planes; roof service forms and parapets refine the former generic roof cap. Their counts/positions are modelling inferences supported only at group-character level. Commercial main/step masses remain inherited estimates, with added parapet/profile depth. Actual complete bounds and original object mappings are recorded per landmark in the inventory.

## Reference limitations and unresolved mapping

All six location originals and seven Stage 02B-1R reference-camera views were inspected individually before implementation. No camera-specific geometry or perspective distortion was introduced. Some original photographs show incompatible proportions/coverage under the fixed current reconstruction; added facade detail does not resolve them.

The smaller dark forward tower and SHILP-labelled reverse group were compared against projected existing skyline candidates. The audit records the five closest candidates and screen-space residuals, but none has reliable identity and cross-view silhouette/parcel correspondence. Their existing placeholders remain unchanged; no duplicate towers were created.

The top-down crown-span issue remains open: **167.4px original, 130.53px orthographic model, 131.09px perspective model**. Production road width and camera settings remain unchanged. Apartment roof counts, pavilion position/visibility and commercial relationships still provide later calibration evidence; no new coordinate correction is adopted here.

## Materials, sources and optical limits

Shared project-authored plaster, concrete, slab edges, dark glass, aluminium, painted railings, lower cladding, roofing, safety green, yellow construction steel, ceramic, sign faces and lettering use restrained surface variation. No architecture displacement or exaggerated grunge is enabled.

Photographic PBR source: **Plastered Wall 05**, Charlotte Baglioni, Poly Haven, **CC0**: https://polyhaven.com/a/plastered_wall_05. Three 1K maps are retained under `textures/polyhaven/plastered_wall_05/`: diffuse, roughness and height. Diffuse is blended into the tinted plaster at 16%; roughness is remapped .62–.88; height supplies a 1.2mm bump at .22 strength. Tile size is 2×2m with box projection. The imported normal map was discarded. No true displacement is used. Asset register includes exact file hashes, sizes and modifications. Existing Asphalt 03 textures are untouched.

Residential and curtain-wall panes use efficient **opaque thin-pane EEVEE approximations**, with restrained metallic/specular/coat response and dark backing. They are editable shader surfaces, not ray-traced refractive glass. Lightweight curtain/backing geometry exists, but opaque pane treatment limits its visibility. Full optical transmission and detailed interiors are not validated by this stage; future close-up/night glass work may need a different representation. Temporary daylight tests enable EEVEE ray tracing, but production ray tracing remains off for comparable neutral reference renders. No paid API, generated media provider or purchased asset was used.

## Internal quality validation and optimisation

Six isolated 1280×720 tests preceded extensive placement: tower, crane, apartment facade, balcony/window, commercial shopfront and curtain-wall module. Visual inspection caught a backing plane covering the facade window; this was corrected and re-rendered before placement. Full tower framing was widened to include the crane; shopfront/glass module framing was corrected.

An initial detailed trial evaluated at 11.46M triangles because small bevels multiplied across repeated facade components. Removing unnecessary subpixel bevels and concealed internal wing faces, then using simpler far facades, reduced the final total to **{val['evaluated_visible_triangles']:,} triangles** without changing protected geometry. Working trials v002/v003 are preserved; final output is v006. No approved scene was overwritten. Base-mesh count alone was never used as the geometry budget.

The reusable library contains standalone windows, balcony/window, railing, slab, column, facade panel, shopfront, curtain wall, parapet, roof-room, condenser, construction floor and crane modules. Production architecture uses one fixed detail representation per landmark across all views; no camera-dependent swapping is used.

## Performance and memory

| Metric | Stage 02B-1R | Stage 02B-2A |
|---|---:|---:|
| Scene objects | {cp['metrics']['objects']:,} | {val['objects']:,} |
| Unique meshes | {cp['metrics']['unique_meshes']:,} | {val['unique_meshes']:,} |
| Visible evaluated triangles | {cp['metrics']['evaluated_visible_triangles']:,} | {val['evaluated_visible_triangles']:,} |
| Used scene materials | {cp['metrics']['unique_materials']} | {val['unique_materials']} |
| Used material image maps | 2 × 2K | 2 × 2K + 3 × 1K |

Net addition: **{val['evaluated_visible_triangles']-cp['metrics']['evaluated_visible_triangles']:,} triangles** and **{val['unique_meshes']-cp['metrics']['unique_meshes']} unique meshes**, within the accepted planning range. Object growth stays low because floors/bays are batched and repeated. Used-material total includes removal of unused greybox materials, so its net difference is not the number of authored shader definitions.

Blender **4.5.17 LTS**, **EEVEE**, **AMD Radeon Pro 5500M / Metal**. All comparison benchmark renders use seven unchanged cameras, 960×540, 32 samples, ray tracing off and identical neutral lighting. Wall timings include PNG write. First/cache-transition cycles are separated; genuinely cold machine/shader caches were not forced. Three subsequent seven-camera warm cycles were recorded for each main checkpoint; a later baseline/refined pair was rechecked after reopening.

| Checkpoint / cycle | Cache classification | Mean seconds | Per-view range seconds |
|---|---|---:|---:|
{rows}

Across the three main warm cycles, baseline mean **{b['warm_mean_seconds']:.3f}s**, median **{b['warm_median_seconds']:.3f}s**; refined mean **{r['warm_mean_seconds']:.3f}s**, median **{r['warm_median_seconds']:.3f}s**. The later warm recheck gives baseline **{br['warm_mean_seconds']:.3f}s** and refined **{rr['warm_mean_seconds']:.3f}s**. The latter refined mean remains within the 7–10s planning allowance, although individual views reach **{rr['warm_max_seconds']:.3f}s**. The sequential recheck difference is approximately **{(rr['warm_mean_seconds']/br['warm_mean_seconds']-1)*100:.1f}%**, but substantial within-checkpoint drift prevents assigning that entire difference to architecture alone. This is no claim of a performance improvement. Full per-camera medians/ranges and timestamps are retained in the performance JSON.

Final compressed scene size: **{val['blend_bytes']:,} bytes**. Material-map GPU allocation estimate: **{val['texture_gpu_estimate_bytes']/1024**2:.1f}MiB**; CPU float image-buffer upper estimate **{val['texture_cpu_float_buffer_upper_bytes']/1024**2:.1f}MiB**. These exclude geometry, render targets, driver caches and reference-image use. Blender process peak RSS at validation: **{val['process_peak_rss_bytes']/1024**3:.2f}GiB**, a session peak rather than an isolated scene allocation. macOS VM counters are captured separately. Actual Metal VRAM consumption is unavailable through this Blender API; it is recorded as unavailable rather than estimated from total RAM.

## Review images

Seven three-panel comparisons use **original / Stage 02B-1R / Stage 02B-2A**, each 2880×572. Original 4 is used for both orthographic 04 and perspective 04P. Seven standalone reference renders are also included.

Eleven individual architectural detail images, each at least 1280×720: tower full, exposed floors, crane, apartment facade, balcony/window, rooftop, commercial facade, shopfront, glass landmark, pavilion and water tank. **Shopfront and pavilion images are isolated asset views** because protected vegetation occluded them in the production scene. This isolation is documented per render; no production vegetation was moved or hidden. Other reference comparisons show the intact environment.

Three temporary daylight validations assess exposed structure, apartment facade and WESTGATE. They use a separate test world/sun and ray tracing; the entire temporary setup is removed afterwards. Six internal module tests are included for inspection. The ZIP excludes benchmark/probe duplicates and all Blender binaries.

## Validation and portability

{checks}

After restoring the saved review scene, the checks were repeated and passed. All 17 implemented landmark anchors are unchanged. Historical source scene SHA-256 is unchanged. The original production sun is the only light; emission, rain, wetness, animation and collision physics remain absent.

A relocated copy under `/tmp/blender-stage02b2a-portability/` was opened through MCP with project-relative reference/texture dependencies. Both the standalone module library and full landmark library were appended successfully. The first test exposed incorrect relative image paths in a library export; export now temporarily resolves paths absolutely before writing relative library dependencies, then restores production paths. Corrected libraries passed the relocated append test with no missing maps. No `/tmp` texture dependency is required by the final production scene.

## Rebuild and modification

Use the running Blender through MCP. Do not launch background Blender and do not run the historic environment reset scripts.

1. Open `scenes/work/s02b1r_infrastructure_v005.blend`.
2. Load `02b2a_common.py` using `runpy.run_path`; call `checkpoint()` to create an unused versioned work file. Existing versions are preserved.
3. Run `02b2a_fit_tower.py` to regenerate the approved dimension-fit config and evidence.
4. Run `02b2a_asset_qa.py`; inspect the six images. These tests are isolated and are removed after rendering.
5. Run `02b2a_place_landmarks.py` once on the unmodified stage source copy. It checks protected state and replaces only mapped architectural placeholders.
6. Run `02b2a_texture_finish.py` using the three committed local maps; no network download is required.
7. Load `02b2a_validate.py`; call `references()`, `details(0,11)`, `daylight()`, `comparisons()` and `finalise()`. It saves an unused scene version and exports landmark assets.
8. Load `02b2a_portability.py`; call `prepare()` to refresh module/landmark libraries and copy dependencies. Open its printed copied scene in a separate MCP call, call `verify()`, then reopen the saved production scene. Never save over an approved milestone.
9. Run the equivalent `benchmark(label,cycle)` calls before/after changes when measuring performance; record first-cycle and warmed observations separately. Baseline benchmarks must run on the baseline file, refined benchmarks on the refined file, with render settings restored afterwards.
10. Run `python3 scripts/02b2a_package.py` locally to regenerate reports/registers and the review archive. The validation data's final scene path is authoritative if version numbers advance.

## Review boundary

The architecture package is ready for visual review. Remaining site calibration, exact apartment identities, unsupported hidden elevations, glass optics/interiors and unresolved distant tower mappings are explicit limitations. Protected vegetation/secondary-city placeholders continue to constrain overall realism. No infrastructure alignment correction or production-camera adjustment is proposed for adoption here. **Stop at Stage 02B-2A; Stage 02B-2B requires explicit approval.**
'''
    (DOC/'stage_02b_2a_report.md').write_text(report)
    readme=(ROOT/'README.txt').read_text();a=readme.index('CURRENT REVIEW');bidx=readme.index('CONTINUITY AND RECOVERY')
    readme=readme[:a]+f'''CURRENT REVIEW
Stage 02B-1R is the approved infrastructure foundation.
Stage 02B-2A landmark architecture is delivered for review; approval pending.
Open {val['scene']}.
Read documentation/stage_02b_2a_report.md and previews/stage_02b_2a/.
External review: Stage_02B-2A_Review.zip at project root.
Road infrastructure, vegetation, 17 landmark anchors, seven reference cameras
and neutral lighting are unchanged. Top-down location calibration remains open.
Stage 02B-2B has not started.

'''+readme[bidx:]
    readme+='\nSTAGE 02B-2A REBUILD\nSee documentation/stage_02b_2a_report.md for the current pipeline.\nThe earlier Stage 02B-1R rebuild instructions above are historical.\nCurrent architecture libraries: assets/environment/stage_02b_2a/.\nThree new 1K Poly Haven plaster maps are CC0; see stage asset register.\n'
    # Keep repeated local packaging idempotent.
    first=readme.find('\nSTAGE 02B-2A REBUILD\n');last=readme.rfind('\nSTAGE 02B-2A REBUILD\n')
    if first!=last:readme=readme[:first]+readme[last:]
    (ROOT/'README.txt').write_text(readme)
    images=sorted(p for p in OUT.glob('*.png') if p.name.startswith(('ref_','detail_','daylight_','internal_')))
    assert len([p for p in images if p.name.endswith('_three_panel.png')])==7
    assert len([p for p in images if p.name.startswith('detail_')])==11
    assert len([p for p in images if p.name.startswith('internal_')])==6
    for p in images:
        if p.name.startswith(('detail_','daylight_','internal_')):
            w,h=struct.unpack('>II',p.read_bytes()[16:24]);assert w>=1280 and h>=720,(p,w,h)
    docs=sorted(DOC.glob('stage_02b_2a*'));scripts=sorted(ROOT.glob('scripts/02b2a_*.py'))+sorted(ROOT.glob('scripts/scene_config_stage_02b_2a*.json'))
    files=images+docs+scripts
    manifest=dict(stage='02B-2A',final_scene=val['scene'],image_count=len(images),comparison_count=7,detail_count=11,daylight_count=3,internal_count=6,files=[file_record(p) for p in files if p.name!='stage_02b_2a_review_manifest.json'])
    write('stage_02b_2a_review_manifest.json',manifest)
    files=[p for p in files if p.name!='stage_02b_2a_review_manifest.json']+[DOC/'stage_02b_2a_review_manifest.json']
    dest=ROOT/'Stage_02B-2A_Review.zip'
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in files:z.write(p,p.relative_to(ROOT))
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None;assert not any(n.endswith('.blend') for n in z.namelist())
    print('Review ZIP:',dest,'bytes',dest.stat().st_size,'images',len(images));print('Warm summaries',json.dumps(summary,indent=1))
if __name__=='__main__':package()
