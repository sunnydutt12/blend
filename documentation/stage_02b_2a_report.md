# Stage 02B-2A — landmark architecture review

**Status: implementation review checkpoint; visual approval pending.** Stage 02B-1R is the approved working foundation. Stage 02B-2B has not started. This package develops the primary architecture without changing road infrastructure, vegetation, production cameras or landmark location anchors.

## Delivery

- Production scene: `scenes/work/s02b2a_landmark_architecture_v006.blend`.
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

**Every real-world dimension is estimated.** Numeric values below describe model parameters, not survey accuracy. World anchor remains X=-90.90354, Y=459.38689, Z=0m in all views.

| Tower parameter | Previous model | Revised model |
|---|---:|---:|
| Body width | 28.000m | 49.927m |
| Body depth | 30.000m | 32.385m |
| Body/platform level | 145.000m | 142.429m |
| Enclosed lower section | 71.991m | 70.001m |
| Exposed-floor pitch | 4.000m | 4.024m |

The upper yellow enclosure extends about 3.9m above the body/platform level. The repeated upper floor module has 18 instances. The previous crane envelope was retained approximately: top about 168.92m above ground, with a roughly 75.16m jib/counter-jib span. Its detailed lattice is new, but no unsupported manufacturer identity is claimed.

Four forward views constrain two lower-body horizontal silhouette limits plus the Y positions of the top and enclosure transition. These 16 provisional scalar measurements improve from **11.180px RMS to 6.247px RMS** at 960×540. They are not a whole-location score. Picks are manual, approximately 6px uncertain, with vegetation occlusion and uncertain facade-centre correspondences. A free depth fit ran to an implausible bound; it was rejected and depth was restrained toward a provisional 32m prior near the old 30m estimate. Remaining horizontal offsets cannot be repaired by changing dimensions alone while the anchor/cameras are fixed. See reconciliation JSON for all per-view residuals.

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

An initial detailed trial evaluated at 11.46M triangles because small bevels multiplied across repeated facade components. Removing unnecessary subpixel bevels and concealed internal wing faces, then using simpler far facades, reduced the final total to **1,704,793 triangles** without changing protected geometry. Working trials v002/v003 are preserved; final output is v006. No approved scene was overwritten. Base-mesh count alone was never used as the geometry budget.

The reusable library contains standalone windows, balcony/window, railing, slab, column, facade panel, shopfront, curtain wall, parapet, roof-room, condenser, construction floor and crane modules. Production architecture uses one fixed detail representation per landmark across all views; no camera-dependent swapping is used.

## Performance and memory

| Metric | Stage 02B-1R | Stage 02B-2A |
|---|---:|---:|
| Scene objects | 4,971 | 5,108 |
| Unique meshes | 168 | 276 |
| Visible evaluated triangles | 937,509 | 1,704,793 |
| Used scene materials | 19 | 32 |
| Used material image maps | 2 × 2K | 2 × 2K + 3 × 1K |

Net addition: **767,284 triangles** and **108 unique meshes**, within the accepted planning range. Object growth stays low because floors/bays are batched and repeated. Used-material total includes removal of unused greybox materials, so its net difference is not the number of authored shader definitions.

Blender **4.5.17 LTS**, **EEVEE**, **AMD Radeon Pro 5500M / Metal**. All comparison benchmark renders use seven unchanged cameras, 960×540, 32 samples, ray tracing off and identical neutral lighting. Wall timings include PNG write. First/cache-transition cycles are separated; genuinely cold machine/shader caches were not forced. Three subsequent seven-camera warm cycles were recorded for each main checkpoint; a later baseline/refined pair was rechecked after reopening.

| Checkpoint / cycle | Cache classification | Mean seconds | Per-view range seconds |
|---|---|---:|---:|
| baseline / 0 | First/cache transition | 1.820 | 1.683–1.985 |
| baseline / 1 | Warmed | 2.473 | 2.029–3.193 |
| baseline / 2 | Warmed | 4.070 | 3.387–4.727 |
| baseline / 3 | Warmed | 6.146 | 5.526–6.456 |
| refined / 0 | First/cache transition | 3.119 | 2.606–4.041 |
| refined / 1 | Warmed | 4.527 | 4.348–4.718 |
| refined / 2 | Warmed | 5.945 | 4.985–7.393 |
| refined / 3 | Warmed | 6.787 | 6.577–6.999 |
| baseline_recheck / 0 | First/cache transition | 3.932 | 3.661–4.854 |
| baseline_recheck / 1 | Warmed | 3.800 | 3.678–3.898 |
| refined_recheck / 0 | First/cache transition | 5.783 | 5.078–6.960 |
| refined_recheck / 1 | Warmed | 8.894 | 7.476–10.397 |

Across the three main warm cycles, baseline mean **4.230s**, median **4.096s**; refined mean **5.753s**, median **5.852s**. The later warm recheck gives baseline **3.800s** and refined **8.894s**. The latter refined mean remains within the 7–10s planning allowance, although individual views reach **10.397s**. The sequential recheck difference is approximately **134.1%**, but substantial within-checkpoint drift prevents assigning that entire difference to architecture alone. This is no claim of a performance improvement. Full per-camera medians/ranges and timestamps are retained in the performance JSON.

Final compressed scene size: **1,097,694 bytes**. Material-map GPU allocation estimate: **186.7MiB**; CPU float image-buffer upper estimate **176.0MiB**. These exclude geometry, render targets, driver caches and reference-image use. Blender process peak RSS at validation: **3.75GiB**, a session peak rather than an isolated scene allocation. macOS VM counters are captured separately. Actual Metal VRAM consumption is unavailable through this Blender API; it is recorded as unavailable rather than estimated from total RAM.

## Review images

Seven three-panel comparisons use **original / Stage 02B-1R / Stage 02B-2A**, each 2880×572. Original 4 is used for both orthographic 04 and perspective 04P. Seven standalone reference renders are also included.

Eleven individual architectural detail images, each at least 1280×720: tower full, exposed floors, crane, apartment facade, balcony/window, rooftop, commercial facade, shopfront, glass landmark, pavilion and water tank. **Shopfront and pavilion images are isolated asset views** because protected vegetation occluded them in the production scene. This isolation is documented per render; no production vegetation was moved or hidden. Other reference comparisons show the intact environment.

Three temporary daylight validations assess exposed structure, apartment facade and WESTGATE. They use a separate test world/sun and ray tracing; the entire temporary setup is removed afterwards. Six internal module tests are included for inspection. The ZIP excludes benchmark/probe duplicates and all Blender binaries.

## Validation and portability

- protected_geometry_unchanged: **PASS**
- protected_materials_unchanged: **PASS**
- seven_reference_cameras_unchanged: **PASS**
- neutral_lighting_unchanged: **PASS**
- landmark_anchors_unchanged: **PASS**
- source_scene_unchanged: **PASS**
- six_lanes: **PASS**
- four_divider_rows: **PASS**
- asphalt_dry: **PASS**
- all_architectural_emission_off: **PASS**
- only_original_sun_in_production: **PASS**
- no_animation_physics: **PASS**
- no_missing_dependencies: **PASS**
- no_temporary_QA_scenes: **PASS**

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
