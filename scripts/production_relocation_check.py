"""Run in a relocated copy: mechanical checks and ONE limited 960x540 still.

No animation rendering. Restores delivery render settings after the test.
"""
import bpy,runpy,json,time,traceback
from pathlib import Path
root=Path(bpy.data.filepath).resolve().parent
assert 'iskcon_relocation_' in str(root),'Open the separate temporary copy first'
runpy.run_path(str(root/'scripts/validate_scene.py'))
report_path=root/'documentation/validation_report.json'
status_path=root/'documentation/relocation_status.json'
status_path.write_text(json.dumps({'status':'scheduled','root':str(root)}))
def render_one():
 s=bpy.context.scene
 old=(s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.eevee.taa_render_samples,s.render.filepath,s.frame_current)
 started=time.perf_counter()
 try:
  status_path.write_text(json.dumps({'status':'rendering','frame':430}))
  s.frame_set(430);s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=100;s.eevee.taa_render_samples=8
  out=root/'previews/relocation_test_f0430.png';s.render.filepath=str(out)
  bpy.ops.render.render(write_still=True)
  assert out.exists() and out.stat().st_size>1000
  report=json.loads(report_path.read_text());report.update(relocated_render_passed=True,relocation_frame=430,relocation_seconds=round(time.perf_counter()-started,3),relocation_resolution=[960,540],relocation_samples=8,relocation_host='same macOS development computer; different folder')
  report_path.write_text(json.dumps(report,indent=2)+'\n')
  status_path.write_text(json.dumps({'status':'complete','seconds':report['relocation_seconds'],'file':str(out)}))
 except BaseException:
  status_path.write_text(json.dumps({'status':'error','traceback':traceback.format_exc()}))
 finally:
  s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.eevee.taa_render_samples,s.render.filepath,frame=old
  s.frame_set(frame)
 return None
bpy.app.timers.register(render_one,first_interval=1)
print('Scheduled one relocated test still:',status_path)
