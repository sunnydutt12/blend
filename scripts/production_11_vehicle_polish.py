"""Correct proportions, seating and review-only dependencies before still tests."""
import bpy,math,re,json
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];s=bpy.context.scene
assert s.objects.get('PROD_Truck_HD_Cab')
cab=s.objects['PROD_Truck_HD_Cab'];trim=bpy.data.materials['PROD_Thar_Wet_Textured_Trim']
for v in cab.data.vertices:v.co.z/=1.06
cab.data.materials.append(trim);slot=len(cab.data.materials)-1
for f in cab.data.polygons:
 m=cab.data.materials[f.material_index]
 if m and m.name in {'Alu','Chrome'} and f.center.y>2.45 and 1.05<f.center.z<2.15:f.material_index=slot
for name in ['PROD_Truck_HD_Bed','PROD_Truck_HD_Tailgate']:
 o=s.objects[name]
 for v in o.data.vertices:v.co.z=1.30+(v.co.z-1.42)/.74*.97
for o in s.objects:
 if o.name.startswith(('Thar_RHD','Thar_Driver','Thar_Right')):
  # Idempotent final positions: driver's head remains behind the windshield.
  if o.name=='Thar_RHD_Driver_Head':o.location.y=.09
  elif o.name=='Thar_RHD_Driver_Torso':o.location.y=.07
  elif o.name=='Thar_Right_Steering_Wheel':o.location.y=.38
  else:o.location.y=.25
for f,extra in [(529,0),(768,-23)]:
 s.frame_set(f);bpy.context.view_layer.update();c=s.objects['PROD_SH04_Thar_Approach_Reveal']
 c.location.y+=extra
 target=s.objects['PROD_Thar_Travel'].matrix_world.translation+Vector((0,0,1))
 c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
 c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_euler',frame=f)
# Fine roughness variation on yellow paint and inner bed steel.
for name,lo,hi in [('PROD_Wet_Truck_Yellow',.18,.29),('PROD_Bed_Worn_Steel',.23,.41)]:
 m=bpy.data.materials[name];N=m.node_tree.nodes;L=m.node_tree.links
 p=next(n for n in N if n.type=='BSDF_PRINCIPLED')
 t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=19;t.inputs['Detail'].default_value=3
 r=N.new('ShaderNodeMapRange');r.inputs['To Min'].default_value=lo;r.inputs['To Max'].default_value=hi
 L.new(t.outputs['Fac'],r.inputs['Value']);L.new(r.outputs['Result'],p.inputs['Roughness'])

# The source scenes, studio cyclorama and HDRI are not production dependencies.
for review in [r for r in bpy.data.scenes if r.name.startswith('REVIEW_Free_')]:
 objs=list(review.objects);bpy.data.scenes.remove(review)
 for o in objs:
  if not o.users_scene:bpy.data.objects.remove(o,do_unlink=True)
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
for i in bpy.data.images:
 if i.source=='FILE' and i.packed_file:i.filepath='//assets/embedded/'+re.sub(r'[^A-Za-z0-9_.-]','_',i.name)
for group in (bpy.data.materials,bpy.data.images,bpy.data.meshes,bpy.data.node_groups,bpy.data.objects,bpy.data.collections):
 for data in group:
  if data.library_weak_reference:data.library_weak_reference.filepath=''
for w in [o for o in s.objects if o.name.startswith('PROD_Thar_Wheel_') and 'radius_m' in o]:
 d=w.animation_data.drivers[0].driver;v=next(v for v in d.variables if v.name=='travel')
 assert v.type=='TRANSFORMS' and v.targets[0].transform_space=='WORLD_SPACE'
s.frame_set(648);bpy.context.view_layer.update()
s['production_status']='Free-asset vehicle candidate; visual tests pending'
out=ROOT/'scenes/work/production_cinematic_v012_free_vehicle_polish.blend';assert not out.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print(json.dumps({'saved':str(out),'objects':len(s.objects),'scenes':len(bpy.data.scenes),'packed_images':sum(bool(i.packed_file) for i in bpy.data.images if i.users)}))
