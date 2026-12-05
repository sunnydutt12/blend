"""Make vegetation culling independent of camera-pointer update order at cuts."""
import bpy,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];s=bpy.context.scene
cameras=[m.camera for m in sorted(s.timeline_markers,key=lambda m:m.frame) if m.camera]
assert len(cameras)==5
def active(axis):
 return f'({axis}1 if frame<145 else {axis}2 if frame<337 else {axis}3 if frame<529 else {axis}4 if frame<769 else {axis}5)'
for o in bpy.data.collections['PROD_Vegetation'].objects:
 for prop in ['hide_render','hide_viewport']:
  d=o.driver_add(prop).driver
  for v in list(d.variables):d.variables.remove(v)
  for i,c in enumerate(cameras,1):
   for axis in ['X','Y']:
    v=d.variables.new();v.name=axis.lower()+str(i);v.type='TRANSFORMS';t=v.targets[0];t.id=c;t.transform_type='LOC_'+axis;t.transform_space='WORLD_SPACE'
  d.expression=f'({float(o.location.x)}-{active("x")})**2+({float(o.location.y)}-{active("y")})**2>32400'
rows=[]
for f in [72,145,337,529,769,960,529,72,337]:
 s.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();c=s.camera.evaluated_get(dg).matrix_world.translation
 trees=list(bpy.data.collections['PROD_Vegetation'].objects)
 expected=[(o.location.x-c.x)**2+(o.location.y-c.y)**2>180**2 for o in trees]
 mismatch=sum(bool(o.evaluated_get(dg).hide_render)!=e for o,e in zip(trees,expected))
 assert mismatch==0,(f,mismatch)
 rows.append(dict(frame=f,visible_tree_instances=sum(not e for e in expected),culling_mismatches=mismatch))
s['vegetation_culling_method']='Fixed five camera transform targets; frame selects camera explicitly at timeline cuts'
s.frame_set(430)
out=ROOT/'scenes/work/production_cinematic_v014_cut_culling.blend';assert not out.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
(ROOT/'documentation/production_history/vegetation_cut_validation.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps({'saved':str(out),'checks':rows}))
