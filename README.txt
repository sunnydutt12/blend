Ahmedabad Iskcon Flyover — Blender cinematic project

Blender 4.5.17 LTS / EEVEE / metric units / Z up.

CURRENT STATUS
Stage 2A greybox delivered for review. Stage 2B, vehicles, weather, animation,
collision and final production rendering remain pending approval.

OPEN THE PROJECT
Open scenes/work/s02a_flyover_greybox_v005.blend in Blender 4.5 LTS.
Earlier incremental versions v001-v004 are preserved in the same directory.
The six named REF_* cameras share one editable 1,500 m flyover environment.

REVIEW
documentation/stage_02a_validation_report.txt describes visual differences,
unresolved camera/layout issues, hardware and measured performance.
previews/stage_02a/ contains six 960x540 renders and six side-by-side comparisons
(reference LEFT, greybox RIGHT). Camera matches and physical sizes are estimates.

REBUILD
scripts/scene_config.json is the shared configuration.
scripts/02a_build_flyover_greybox.py rebuilds the owned S02A_* collections,
uses a deterministic seed and saves a new incremental .blend revision.
In Blender's Python Console, with PROJECT_ROOT replaced by your clone path:

  import runpy
  runpy.run_path('PROJECT_ROOT/scripts/02a_build_flyover_greybox.py', run_name='__main__')

The stage validation functions are in scripts/02a_validate_greybox.py.
The reference audit script also runs with system Python without modifying Blender.
Production operations in the original session were executed through Blender MCP.

STRUCTURE
references/       Original 14 supplied PNG reference images
scripts/          Reusable build/audit/validation scripts and shared configuration
assets/           Future reusable vehicle and environment assets
textures/         Future texture maps
scenes/work/      Incremental working Blender scenes
scenes/milestones/ Future approved production milestones
previews/         Greybox review renders and reference comparisons
renders/          Future final image sequences
documentation/   Plans, reference inventory, landmark coordinates and validation

PORTABILITY
Scripts derive the project root from their own location; keep the folder structure.
Camera overlays use relative reference paths. Existing audit/performance records
retain original-machine absolute paths as historical records, not runtime settings.
Use the latest scene for review; v001 is the initial greybox, not the final revision.
No paid generation providers or purchased assets were used.

This repository includes user-supplied reference imagery. No licence granting
third-party reuse of that imagery is asserted by this repository.
