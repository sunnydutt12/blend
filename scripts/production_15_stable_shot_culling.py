"""Keep the moving 180m foliage budget stable within each camera shot."""
import bpy,json,shutil
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'production/Iskcon_Bridge_Final_Production'
s=bpy.context.scene
assert Path(bpy.data.filepath)==P/'Iskcon_Bridge_Final.blend'
backup=ROOT/'scenes/work/production_cinematic_v015_pre_final_verification.blend'
if not backup.exists():shutil.copy2(bpy.data.filepath,backup)
cuts=[1,145,337,529,769];ends=[144,336,528,768,960]
cameras=[m.camera for m in sorted(s.timeline_markers,key=lambda m:m.frame) if m.camera]
segments=[]
for c,start,end in zip(cameras,cuts,ends):
    s.frame_set(start);a=c.matrix_world.translation.copy();a.z=0
    s.frame_set(end);b=c.matrix_world.translation.copy();b.z=0
    segments.append((a,b))
counts=[0]*5
for o in bpy.data.collections['PROD_Vegetation'].objects:
    p=o.location.copy();p.z=0;visibility=[]
    for i,(a,b) in enumerate(segments):
        d=b-a;fraction=max(0,min(1,(p-a).dot(d)/d.length_squared))
        visible=(p-(a+fraction*d)).length<=180
        visibility.append(int(visible));counts[i]+=visible
    o['production_shot_visibility']=visibility
    for prop in ['hide_render','hide_viewport']:
        driver=o.driver_add(prop).driver
        for v in list(driver.variables):driver.variables.remove(v)
        driver.expression=f'{not visibility[0]} if frame<145 else {not visibility[1]} if frame<337 else {not visibility[2]} if frame<529 else {not visibility[3]} if frame<769 else {not visibility[4]}'
s['vegetation_culling_method']='Stable per-shot union of 180m horizontal radius along each linear camera segment; no intra-shot visibility changes'
s.frame_set(648)
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1920,1080,100)
assert s.render.filepath=='//renders/final/frame_' and s.eevee.taa_render_samples==64
bpy.ops.wm.save_as_mainfile(filepath=str(P/'Iskcon_Bridge_Final.blend'),compress=True)
print(json.dumps({'stable_tree_counts_per_shot':counts,'saved':bpy.data.filepath,'lane_changes':False}))
