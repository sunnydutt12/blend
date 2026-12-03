Ahmedabad Iskcon Flyover — Blender cinematic project

CURRENT REVIEW
Stage 02B-1R is the approved infrastructure foundation.
Stage 02B-2A landmark architecture is delivered for review; approval pending.
Open scenes/work/s02b2a_landmark_architecture_v006.blend.
Read documentation/stage_02b_2a_report.md and previews/stage_02b_2a/.
External review: Stage_02B-2A_Review.zip at project root.
Road infrastructure, vegetation, 17 landmark anchors, seven reference cameras
and neutral lighting are unchanged. Top-down location calibration remains open.
Stage 02B-2B has not started.

CONTINUITY AND RECOVERY
Metric Z-up, hero +Y on negative X, outer-left lane X=-9.4m.
Primary deck 1500 x 23.7m; three 3.5m lanes each direction; surface Z=8.03m.
Approved source scenes/work/s02ar_flyover_refined_v009.blend and its copy under
scenes/milestones/ remain unchanged. Stage 02B-1 source v005 is also unchanged.
Historic scripts, configs, reports and all 14 references are preserved.
No vehicles, animation, rain, wetness, physics, night lighting or grading.
All streetlights remain switched off.

STAGE 02B-1R REBUILD THROUGH BLENDER MCP (HISTORICAL)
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
Reusable infrastructure library: assets/environment/stage_02b_1r/infrastructure_materials.blend.
Asset register: documentation/stage_02b_1r_asset_register.json.
Seven three-panel comparisons, thirteen neutral detail views and three temporary
directional-light validation renders are under previews/stage_02b_1r/.
Source width mismatch, paint clearance, hidden mounting hardware and performance
variation are documented candidly. Location calibration remains open;
Stage 02B-1R working-foundation approval does not establish final location accuracy.

references/ scripts/ assets/ textures/ scenes/ previews/ renders/ documentation/
No third-party reuse licence is asserted for the supplied reference imagery.
No paid providers or purchased assets were used.

STAGE 02B-2A REBUILD
See documentation/stage_02b_2a_report.md for the current pipeline.
The earlier Stage 02B-1R rebuild instructions above are historical.
Current architecture libraries: assets/environment/stage_02b_2a/.
Three new 1K Poly Haven plaster maps are CC0; see stage asset register.
