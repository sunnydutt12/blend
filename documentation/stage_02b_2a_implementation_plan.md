# Stage 02B-2A — landmark architecture implementation proposal

Status: **Awaiting explicit implementation approval.** Stage 02B-1R is approved as the working infrastructure foundation. Location accuracy remains provisional. This document records the requested inspection and proposal, not a completed architectural stage.

## Inspected checkpoint and evidence

- Git HEAD: `24cbf53e2cb4c59eb01f0c4fd780e424d7db4fe3`.
- Live Blender MCP connected successfully; Blender **4.5.17 LTS**, EEVEE, AMD Radeon Pro 5500M, Metal.
- Open file: `scenes/work/s02b1r_infrastructure_v005.blend`; clean before and after inspection.
- Live totals: **4,971 objects; 168 unique meshes; 937,509 evaluated visible triangles; 19 scene materials; two 2K material maps**.
- Full existing geometry digest: `68c34630a258a34f5980a0c956ba812fdf5f0ab667f21b7f40a6fd30efdce53b`, matching Stage 02B-1R.
- All six originals `references/0.png` through `5.png` were viewed individually through MCP at 1400px. Seven existing Stage 02B-1R camera renders were viewed individually at 960px, followed by the live solid viewport. No new renders were made.
- Live object origins, transforms, combined bounds, seven camera settings, neutral lighting and source hashes are recorded in `stage_02b_2a_preimplementation_audit.json`. The inspection script performs no Blender edits.

**Measurement convention:** numerical dimensions below are verified values of the existing model, whose real-world dimensions remain estimates. No supplied photo has surveyed scale, camera calibration or a reliable measured building height. Floor counts are provisional visual/model-derived estimates. A model origin at half building height is not its ground anchor.

## Landmark inventory and cross-view continuity

Machine-readable inventory: `stage_02b_2a_landmark_inventory.json`. Each of its 19 entries includes original-reference associations, existing object names/collections, origins, world bounds, main footprint and wing dimensions where available, height/floor estimates, roof, facade, materials, palette, equipment, confidence and unresolved details. All mapped architectural placeholders currently belong to `S02A_Landmarks`.

| Stable ID | Landmark / current object stem (prefix `S02A_`) | References | Existing ground anchor X,Y m | Main footprint m / main height m |
|---|---|---|---|---|
| LM-C01 | Construction_Clad_Base / Open_Floors / Crane | 0,1,2,3 | -90.90,459.39 | 28×30 / 145; lower enclosure 71.99; crane top ~171.53 |
| LM-R01 | East_Apartment_00 (+ Wing, Roof) | 0–3 group; 4 tentative | 46.97,-105.32 | 24×34 / 27.60 |
| LM-R02 | East_Apartment_01 (+ Wing, Roof) | 0–3 group; 4 tentative | 50.97,-49.32 | 26×28 / 30.60 |
| LM-R03 | East_Apartment_02 (+ Wing, Roof) | 0–3 group; 4 tentative | 43.97,4.68 | 24×30 / 26.60 |
| LM-R04 | East_Apartment_03 (+ Wing, Roof) | 0–3 group | 59.97,72.68 | 28×36 / 34.60 |
| LM-R05 | East_Apartment_04 (+ Wing, Roof) | 0–3 group | 51.97,142.68 | 25×34 / 28.60 |
| LM-R06 | East_Apartment_05 (+ Wing, Roof) | 0–3 group | 67.97,214.68 | 32×36 / 32.60 |
| LM-R07 | East_Apartment_06 (+ Wing, Roof) | 0–3 group | 52.97,299.68 | 25×32 / 25.60 |
| LM-R08 | East_Apartment_07 (+ Wing, Roof) | 0–3 group | 64.97,384.68 | 28×40 / 31.60 |
| LM-R09 | East_Apartment_08 (+ Wing, Roof) | 0–3 group | 75.97,489.68 | 30×36 / 36.60 |
| LM-R10 | West_Residential_00 (+ Wing, Roof) | 5 tentative | 55.97,-240.32 | 27×36 / 36.60 |
| LM-R11 | West_Residential_01 (+ Wing, Roof) | 5 tentative | 67.97,-320.32 | 29×32 / 39.60 |
| LM-C02 | West_Commercial_Frontage (+ Steps, MajorDivisions) | 1,2; 4 tentative | -55.00,-108.80 | 24×34 / 12; stepped top 20 |
| LM-C03 | WESTGATE (+ Steps, MajorDivisions) | 5 | -65.00,-205.00 | 36×29 / 38; crown 38.5 |
| LM-C04 | West_Adjacent_Commercial (+ Steps, MajorDivisions) | 5 | -46.00,-280.00 | 29×32 / 27; crown 28 |
| LM-S01 | Pavilion_* | 0,1,2,3,4 | -39.00,-57.17 | 19×14; roof top 11.8; platform 20×15 |
| LM-S02 | Distant_Water_Tank | 5 | -25.00,-640.00 | 16m bowl diameter / 30.8 |
| LM-S03 | Smaller distant dark forward tower | 0,1,2,3 | Unresolved | No defensible current object mapping or dimensions |
| LM-S04 | SHILP-labelled reverse residential group | 5 | Unresolved | No defensible current object mapping or dimensions |

Reference numbers denote original PNGs, not independently surveyed property identities. “Group” does not mean every listed apartment is equally identifiable or visible in each view. The existing 11 apartment masses are production reconstruction slots; their one-to-one parcel identities remain provisional. Do not convert broad group membership into false certainty.

Cross-view interpretation:

- **0:** unfinished tower left, apartments right behind transmission structures; white curved pavilion in left vegetation. Tower and pavilion identity are strong; individual apartment identity is weaker.
- **1:** left commercial podium shows stacked signs and shopfronts; forward tower and right residential group remain consistent; pale pavilion is partly hidden. Shop labels are not all reliably readable.
- **2:** elevated wide angle reveals pavilion arches/roof, commercial frontage and apartment side elevations. A pale grid-faced wing between residential masses is visible; assignment to a specific existing wing is unresolved.
- **3:** centred view clearly separates the unfinished tower, smaller distant dark tower, apartment row and pavilion. Useful silhouette evidence without changing camera parameters.
- **4:** overhead image reveals apartment roof terraces, small service rooms, tanks and parapets, plus the pavilion's roof ridges. More apartment roof blocks appear than in the current model crop. Do not copy its roof equipment identically onto every model mass or move buildings to compensate.
- **5:** transmission-side buildings appear on the left; WESTGATE dark-glass landmark and commercial podium appear on the right; water tank is distant. The SHILP-labelled background group is distinct from the nearest residential row. Existing `West_Residential_*` names are misleading: both objects are at positive X, on the transmission side. Preserve names for continuity; use stable IDs and actual coordinates.

## Proposed modelling approach

**Construction tower:** preserve its anchor, footprint and envelope in the first pass. Replace the enclosed block surface with a restrained dark grey facade grid and material separation; model exposed slab edges, repeated structural columns, empty bays and the visible green screen regions. Use linked floor modules, partial perimeter safety screens and an editable yellow upper enclosure/platform. Develop mast, jib, counter-jib, bracing, counterweight and lifting cable as separate editable crane components. Keep uncertain secondary yellow elements simple and labelled provisional. No completed-skyscraper conversion, invented screen text or unsupported internal structural layout. The current upper region has 19 model slab levels at 4m pitch; this is an existing estimate, not a verified count from the photograph.

**Residential buildings:** retain each main mass/wing footprint and anchor. Prioritise LM-R01–03 and LM-R10–11, then reduced detail for receding R04–09. Use visible off-white plaster, warm beige service strips, darker window recesses, balcony stacks, slim railings, slab edges and parapets. Distinguish at least three observed facade families: paired shallow balcony stacks, recessed balconies between broad plaster piers, and predominantly rectangular window grids. Assign variations only from visible evidence; do not introduce random patterns to imply accuracy. Roof equipment is sparse and reference-supported; uncertain rear elevations use restrained continuation of the visible architectural grammar and are documented as inference. Main roof masses are placeholders, not observed lift-room dimensions. Reserve roof treatment within existing height envelopes first. Inward recesses and balcony detail fitted inside retained footprint bounds avoid moving the buildings toward the road.

**Commercial frontage:** preserve stepped masses, develop floor divisions, recessed shopfronts, opaque backing with shallow depth, cladding panels, parapets and separate editable unlit signage panels. Use blank sign faces where text is uncertain. Do not reproduce large advertisements using the supplied photographs as facade textures.

**WESTGATE:** preserve all stepped masses and anchor. Use actual curtain-wall panel geometry, shared dark blue-grey glass, thin aluminium mullions, spandrels and opaque interior-depth backing. Retain separate visible WESTGATE lettering as an editable object. Avoid expensive full interiors and per-pane unique materials. Existing vegetation remains intact; terrace planting visible in the photo is documented and deferred under this stage's vegetation restriction.

**Pavilion and water tank:** improve curved roof tessellation, ribs, arch profiles, subtle cornices and pale materials within the current pavilion envelope; avoid invented ornamental sculpture. The tank needs a clean distant bowl/stem/cap silhouette, not near-view machinery. LM-S03/S04 receive mapping and silhouette analysis first. If no existing mass can be defensibly identified, document the omission rather than place new architecture at fabricated coordinates.

## Reusable asset structure

Proposed files, created only after approval:

```
scripts/02b2a_materials.py
scripts/02b2a_generate_architecture.py
scripts/02b2a_place_landmarks.py
scripts/02b2a_validate.py
scripts/02b2a_package.py
scripts/scene_config_stage_02b_2a.json
assets/environment/stage_02b_2a/architecture_modules.blend
assets/environment/stage_02b_2a/landmark_assets.blend
scenes/work/s02b2a_landmark_architecture_v001.blend
previews/stage_02b_2a/
documentation/stage_02b_2a_report.md
```

Scene ownership: `S02B2A_Architecture/LM_<ID>` collections with a consistent ground-anchor root; separate shell, facade, roof, signage and crane subcomponents. Assets remain editable with stable IDs and source-object mappings. Only explicitly mapped primary placeholders are replaced in the new scene. The source file and historical datablocks on disk remain intact. Shared legacy materials must never be edited in place where that would change secondary city placeholders.

Module library: window A/B/C; recessed/window backing; balcony A/B/C; slim railing; slab edge; concrete column; plaster panel; shopfront and recessed entrance; parapet corner/straight; small roof room; tank and simple AC unit; construction floor and screen modules. Sparse AC geometry only where the evidence supports it. Link meshes and materials; use arrays for regular floors and bays. Combine repetitive small elements into floor/wing meshes to limit dependency-graph object overhead. Do not create an object or material for every pane, railing bar or procedural colour variation.

Near representation: dimensional frames, recesses, balcony railings and selected equipment. Medium: shared floor strips and simplified railing profiles. Far: silhouette/parapet and low-cost facade divisions. Choose representations from visibility and projected size across all review views; retain one coherent representation per landmark for the review sequence. No per-camera geometry swaps. Unused alternate LOD collections stay excluded from production and are not double-counted as visible geometry. Any future distance switching needs a separate popping/continuity check.

## Proposed geometry, materials and texture budget

All additions below are planning allowances before removal of the small placeholder meshes; totals conservatively add to the present baseline. Count evaluated instances and array/bevel output, not only base meshes.

| Architecture category | Added visible triangles |
|---|---:|
| Construction tower, screen geometry and crane | 100,000–160,000 |
| Eleven apartment masses and repeated facade/roof modules | 300,000–480,000 |
| Three commercial landmarks including WESTGATE | 100,000–170,000 |
| Pavilion, tank and limited mapped distant silhouettes | 20,000–40,000 |
| **Total proposed addition** | **520,000–850,000** |
| **Combined scene target** | **1,457,509–1,787,509** |

Additional budgets: **600–1,200 objects**, **80–140 unique meshes**, **14–20 shared architectural materials**. Combined planning totals: 5,571–6,171 objects, 248–308 unique meshes and 33–39 materials before any replaced meshes are deducted. Review triggers: 2M visible triangles, 6,500 objects, 320 unique meshes or 40 used materials. If exceeded, simplify and report the reason before expanding scope. These are practical management triggers, not device capacity guarantees.

Use project-authored, physically based plaster, aged concrete, exposed structural concrete, dark glass, aluminium, painted steel, galvanised steel, cladding and roofing materials. Surface variation should be low contrast with millimetre-scale bump, restrained grime at joints and believable roughness. Limit procedural layers; no architectural displacement or costly nested bump chains. Keep all emission at zero and surfaces dry.

Default new texture cost: **zero external maps**, using shared lightweight procedural shaders. Optional allowance: up to four **1K/2K** CC0 maps only if a material genuinely benefits. Four uncompressed 2K RGBA8 maps with mipmaps are about **85.3MiB**; RGBA32F equivalent is about **341.3MiB**, plus CPU buffers. Existing material maps are unchanged. Budget textures separately from meshes, render targets and EEVEE shadow/reflection allocations. Do not claim measured VRAM use from image sizes alone. No new HDRI or 4K/8K maps proposed.

No new third-party architectural mesh or location photograph is needed for this first pass. All actual modelling derives from supplied references and project-authored geometry. Supplied image ownership/reuse rights are unspecified; their presence does not grant a public redistribution licence. Existing Poly Haven asphalt CC0 attribution remains unchanged. If a new external asset/photo becomes necessary, record exact source URL, author, licence, relevance, local path and changes before adopting it. No paid API or external generator is proposed.

## Expected performance and comparable benchmark

The historical Stage 02B-1R seven-view mean of **5.847s** is context only. Architecture increases geometry, object management and reflective coverage; a **7–10s warmed 960×540/32-sample mean** is a provisional planning range, not a measured prediction or promise. Cold compilation may take much longer, particularly on this Intel/Metal machine. Aerial and detail views may behave differently. No new render benchmark is authorised by this planning pass.

After approval, run the source and refined scenes at identical engine, resolution, samples, camera settings, ray tracing state (off), colour management and neutral lighting. Record engine/version/device, timestamps, process state and output/write time. Record the first compilation/cache cycle separately for each scene; run at least three subsequent seven-camera cycles and report per-camera median plus dispersion, not just one aggregate mean. Alternate baseline/refined runs and repeat baseline at the end to expose drift. Use temporary copies or restore the source settings immediately without saving over the approved scene. Never flush caches or change drivers to manufacture a clean comparison. Match a viewport navigation route separately if object-count overhead becomes visible; screenshots are not frame-rate benchmarks.

## Alignment limits and silhouette evidence

The inherited outer-barrier crown spans remain **167.4px source, 130.53px orthographic model, 131.09px perspective model** at the established comparison resolution. No road, camera or coordinate correction is part of this proposal.

The construction tower appears broader relative to its body height in the photographs than the current slender greybox. Roof blocks, podium relationships and apartment counts also differ in the retained framing. Facade detail cannot resolve those massing/projection conflicts. Initially retain anchors and main envelopes, then record normalized screen-space base/top/corner and cladding-transition picks in views 0–3; use roof/parapet controls in 4/4P and WESTGATE controls in 5. Keep uncertain or occluded points explicitly flagged. Do not claim an alignment improvement merely because new detail looks convincing.

If silhouette matching requires tower width/height, apartment footprint, roof envelope or location changes, present a separate measured proposal with every affected view, pixel residuals and trade-offs. Do not silently alter dimensions, crop cameras, enlarge just one view, or force camera-specific geometry. Unknown real identities and the fixed existing layout limit what “reference matched” can honestly mean at this checkpoint.

## Implementation sequence after approval

1. Snapshot protected geometry, materials, transforms, seven camera settings, lighting, dependencies and all historical file hashes. Create the new **v001** working file from Stage 02B-1R; never overwrite the source or an approved milestone.
2. Make the landmark/source mapping explicit and generate the shared module/material library. Do not run historic environment rebuild/reset scripts.
3. Develop the unfinished tower and crane, then check all four forward silhouettes within the retained envelope. Report unresolved massing conflicts separately.
4. Develop near apartment facades and roofs, then simpler receding variants. Check roof continuity in both overhead cameras and reverse residential appearance in camera 5. Preserve every vegetation object and its data.
5. Develop the commercial frontage, WESTGATE and adjacent commercial building. Develop the pavilion/tank only to justified visibility. Resolve existing-mass mappings for distant towers or document them as unresolved.
6. Benchmark source/refined scenes under the comparable protocol. Validate protected geometry/materials/cameras/lighting, no added emissions, no wetness or animation, relative dependencies and library portability. Save unused incremental version numbers.
7. Produce seven **original / Stage 02B-1R / Stage 02B-2A** comparisons; original 4 appears in both 04 and 04P. Produce at least ten 1280×720 detail images: tower full, exposed floors, crane, apartment facade, balcony/window, rooftop, commercial facade, shopfront, WESTGATE and additional landmarks.
8. Use a separate temporary daylight scene for architectural materials/silhouettes; remove temporary lights afterwards and preserve production reference lighting. No fog, depth of field, night treatment or grading.
9. Deliver final report, inventory, validation JSON, asset register, final stage config, reproducible generation/placement/validation scripts, portable architecture libraries, incremental scene, README/status update and a ZIP containing seven comparisons, architectural details and stage documents. Commit and push the **completed review package** to the existing GitHub repository; report the verified remote commit. Stop at Stage 02B-2A review.

## Current approval boundary

Completed now: reference inspection, live read-only scene audit, preliminary landmark inventory and proposed configuration/budgets. The final report/validation, architecture assets, v001 scene, detail renders, comparison ZIP and implementation commit belong to the approved execution phase and have not been created.

**Approval requested:** implement the sequence and budgets above, retaining existing placement, primary footprints, infrastructure, vegetation, production cameras and neutral lighting. The user-supplied Stage 02B-2A request, section 18, explicitly says: “Wait for explicit approval before modifying the scene or generating architectural assets.”
