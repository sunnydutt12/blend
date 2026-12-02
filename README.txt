Ahmedabad Iskcon Flyover — Blender cinematic project

CURRENT REVIEW
Stage 02A-R foundation approved at fbdd2f9. Stage 02B-1 infrastructure delivered
for visual review. Stage 02B-2 and later stages have not started.
Open scenes/work/s02b1_infrastructure_v005.blend in Blender 4.5.17 LTS.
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
