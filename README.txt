Ahmedabad Iskcon Flyover — Blender cinematic project

Blender 4.5.17 LTS / EEVEE / metric units / Z up.

CURRENT STATUS
Stage 02A-R refinement delivered for review; Stage 02A is NOT approved. Stage 2B, vehicles, weather, animation,
collision and final production rendering remain pending approval.

OPEN THE PROJECT
Open scenes/work/s02ar_flyover_refined_v009.blend in Blender 4.5 LTS.
Original Stage 02A v001-v005 and all refinement working revisions are preserved.
Seven reference cameras (including orthographic and perspective top-down views)
and six technical cameras share one editable 1,500 m flyover environment.

REVIEW
documentation/stage_02a_revision_report.md describes visual differences,
unresolved camera/layout issues, hardware and measured performance.
previews/stage_02a_revision/ contains 13 scene renders, annotated diagnostics,
control overlays and three-panel comparisons: reference LEFT, v005 MIDDLE,
refinement RIGHT. Original Stage 02A previews remain in previews/stage_02a/.
Camera matches and physical sizes are estimates; significant residuals remain.

REBUILD
scripts/scene_config.json is the shared configuration.
scripts/02a_refine_flyover_greybox.py rebuilds the owned S02A_* collections,
uses a deterministic seed and saves a new incremental .blend revision.
In Blender's Python Console, with PROJECT_ROOT replaced by your clone path:

  import runpy
  runpy.run_path('PROJECT_ROOT/scripts/02a_refine_flyover_greybox.py', run_name='__main__')

Render the review package using scripts/02a_revision_validate.py, then save a fresh
revision to retain the technical cameras. Read the report for calibration/rebuild
details. Do not run 02a_revision_prepare.py for a normal rebuild: it resets the
solved configuration. The old baseline config and scripts remain preserved.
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
Use the latest refinement scene for review; original Stage 02A v005 is the baseline.
Stage 02B remains gated on explicit approval of Stage 02A.
No paid generation providers or purchased assets were used.

This repository includes user-supplied reference imagery. No licence granting
third-party reuse of that imagery is asserted by this repository.
