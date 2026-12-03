Ahmedabad Iskcon Flyover — Blender cinematic project

CURRENT REVIEW
Stage 02B-1 geometry conditionally accepted; Stage 02B-1R materials and reference
reconciliation delivered for review. Stage 02B-2 has not started.
Open scenes/work/s02b1r_infrastructure_v005.blend.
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
