"""Explicit limited test stills, scheduled once; never render an animation.

runpy.run_path(path, init_globals={'TEST_FRAMES': [430]})
Poll the JSON status from the filesystem while Blender's main thread renders.
"""
import bpy,time,json,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'production/Iskcon_Bridge_Final_Production/previews'
OUT.mkdir(parents=True,exist_ok=True)
STATUS=OUT/'test_render_status.json'
FRAMES=list(globals().get('TEST_FRAMES',[72,240,430,648,864]))
SAMPLES=int(globals().get('TEST_SAMPLES',32))
assert 1<=len(FRAMES)<=5 and all(isinstance(f,int) and 1<=f<=960 for f in FRAMES)
state={'status':'scheduled','frames':FRAMES,'completed':[]}
def write():STATUS.write_text(json.dumps(state,indent=2)+'\n')
write()
def render_next():
    s=bpy.context.scene
    original=(s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.eevee.taa_render_samples,s.render.filepath,s.frame_current)
    try:
        f=FRAMES[len(state['completed'])];s.frame_set(f)
        shot=max(i for i,start in enumerate((1,145,337,529,769),1) if f>=start)
        path=OUT/f'shot{shot:02d}_f{f:04d}.png'
        state.update(status='rendering',current_frame=f);write()
        s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=100;s.eevee.taa_render_samples=SAMPLES
        s.render.filepath=str(path);t=time.perf_counter()
        bpy.ops.render.render(write_still=True)
        state['completed'].append({'frame':f,'shot':shot,'file':path.name,'seconds':round(time.perf_counter()-t,3)})
        state['status']='complete' if len(state['completed'])==len(FRAMES) else 'between_frames';write()
    except BaseException:
        state.update(status='error',traceback=traceback.format_exc());write();return None
    finally:
        s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.eevee.taa_render_samples,s.render.filepath,frame=original
        s.frame_set(frame)
    return None if state['status']=='complete' else .5
bpy.app.timers.register(render_next,first_interval=1)
print('Scheduled limited still frames',FRAMES,'status',STATUS)
