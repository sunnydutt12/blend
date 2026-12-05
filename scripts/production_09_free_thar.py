"""Integrate the user-supplied CC BY Thar into the existing continuous rig.

Requires REVIEW_Free_Thar appended for inspection. Original download untouched.
Evaluates source modifiers to portable mesh copies, retaining original UVs.
"""
import bpy,bmesh,math,json
from pathlib import Path
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[1]
review=bpy.data.scenes['REVIEW_Free_Thar']
production=next(s for s in bpy.data.scenes if s.objects.get('PROD_Thar_Travel'))
assert bpy.context.scene==review
dg=bpy.context.evaluated_depsgraph_get()
C=bpy.data.collections.new('PROD_Free_Thar');production.collection.children.link(C)

def mat(name,color,rough=.3,metal=0,coat=.2,trans=0,emit=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
 p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 for k,v in {'Base Color':(*color,1),'Roughness':rough,'Metallic':metal,'Coat Weight':coat,'Coat Roughness':.06,'Transmission Weight':trans,'IOR':1.46,'Emission Color':(*color,1),'Emission Strength':emit}.items():p.inputs[k].default_value=v
 return m
paint=mat('PROD_Thar_Black_Clearcoat',(.009,.012,.015),.23,.2,.8)
trim=mat('PROD_Thar_Wet_Textured_Trim',(.018,.021,.024),.34,0,.25)
rubber=mat('PROD_Thar_Tyre_PBR',(.014,.016,.018),.42,0,.12)
alloy=mat('PROD_Thar_Machined_Alloy',(.24,.27,.29),.23,.88,.25)
glass=mat('PROD_Thar_Tinted_Safety_Glass',(.16,.20,.22),.075,0,.5,.72)
red=mat('PROD_Thar_Red_Lamp_Optic',(.42,.003,.002),.18,.15,.5,0,1.4)
clear=mat('PROD_Thar_Clear_Lamp_Optic',(.65,.67,.63),.13,.15,.5,.65)
mirror=mat('PROD_Thar_Mirror_Coating',(.7,.72,.75),.04,1,.3)
# Fine measured-scale wetness variation, avoiding chunky scan-like body normals.
for m,lo,hi,scale in [(paint,.18,.27,24),(trim,.28,.43,95),(rubber,.32,.48,140)]:
 N=m.node_tree.nodes;L=m.node_tree.links;p=next(n for n in N if n.type=='BSDF_PRINCIPLED')
 tex=N.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=2
 rem=N.new('ShaderNodeMapRange');rem.inputs['To Min'].default_value=lo;rem.inputs['To Max'].default_value=hi
 L.new(tex.outputs['Fac'],rem.inputs['Value']);L.new(rem.outputs['Result'],p.inputs['Roughness'])
 if m==trim:
  bump=N.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.12;bump.inputs['Distance'].default_value=.00025
  L.new(tex.outputs['Fac'],bump.inputs['Height']);L.new(bump.outputs['Normal'],p.inputs['Normal'])
# Preserve the packed tyre sidewall artwork on the original UVs, using subtle bump.
img=bpy.data.images.get('tire_sidewall.png')
if img:
 n=rubber.node_tree.nodes.new('ShaderNodeTexImage');n.image=img
 b=rubber.node_tree.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.18;b.inputs['Distance'].default_value=.0006
 p=next(n for n in rubber.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 rubber.node_tree.links.new(n.outputs['Color'],b.inputs['Height']);rubber.node_tree.links.new(b.outputs['Normal'],p.inputs['Normal'])
def mapped(m):
 if not m:return trim
 name=m.name
 if name=='Car Paint':return paint
 if name=='Tire':return rubber
 if name=='Glass_Black':return glass
 if name=='Glass_Red':return red
 if name=='Glass_Clear':return clear
 if name=='Mirror':return mirror
 if 'Chrome' in name or 'Silver' in name:return alloy
 return trim

scale=.83
def transform(p):return Vector((-scale*p.x,-scale*(p.y+.18)-.025,scale*(p.z-.016)))
# Real wheelbase: source 2.95m scaled to 2.4485m; front/rear centres match.
suv=production.objects['PROD_Thar_Travel'];body=production.objects['PROD_Thar_Suspension']
pivots=[o for o in production.objects if o.name.startswith('PROD_Thar_Wheel_') and 'radius_m' in o]
assert len(pivots)==4
for p in pivots:
 side=int(p.name.split('_Wheel_')[1].split('_')[0]);axle=int(p.name.split('_Wheel_')[1].split('_')[1])
 # Existing names: side +/-1; axle 0=front, 1=rear.
 p.location=(side*.861,1.19925 if axle==0 else -1.24925,.370595)
 p['radius_m']=.370595
 d=p.driver_add('rotation_euler',0).driver;d.expression='-(travel-start)/radius'
 for v in list(d.variables):d.variables.remove(v)
 v=d.variables.new();v.name='travel';v.type='TRANSFORMS';v.targets[0].id=suv;v.targets[0].transform_type='LOC_Y';v.targets[0].transform_space='WORLD_SPACE'
 for name,id,path in [('start',suv,'["initial_y_m"]'),('radius',p,'["radius_m"]')]:
  v=d.variables.new();v.name=name;v.type='SINGLE_PROP';v.targets[0].id=id;v.targets[0].data_path=path

wheel_names={'Wheel_alloys final','Wheel_Tyre','Disc Brake'}
parts=[];wheel_faces={p.name:0 for p in pivots}
for src in list(review.objects):
 if src.type!='MESH' or src.name in {'Plane.005','Wheel_alloys'} or src.name.startswith('Cutter') or src.display_type in {'WIRE','BOUNDS'}:continue
 e=src.evaluated_get(dg);mesh=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg)
 if not mesh.polygons:bpy.data.meshes.remove(mesh);continue
 mesh.transform(src.matrix_world)
 for v in mesh.vertices:v.co=transform(v.co)
 mesh.update()
 for i,m in enumerate(mesh.materials):mesh.materials[i]=mapped(m)
 if not mesh.materials:mesh.materials.append(trim)
 if src.name not in wheel_names:
  o=bpy.data.objects.new('PROD_Thar_HD_'+src.name,mesh);C.objects.link(o);o.parent=body;parts.append(o)
 else:
  # Source mirrors create four wheels in one mesh; split faces by nearest axle centre.
  groups={p:[] for p in pivots}
  for f in mesh.polygons:
   p=min(pivots,key=lambda p:(p.location-f.center).length_squared);groups[p].append(f.index)
  for p,indices in groups.items():
   if not indices:continue
   part=mesh.copy();bm=bmesh.new();bm.from_mesh(part);bm.faces.ensure_lookup_table();keep=set(indices)
   bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index not in keep],context='FACES')
   for v in bm.verts:v.co-=p.location
   bm.to_mesh(part);bm.free()
   o=bpy.data.objects.new('PROD_Thar_HD_'+src.name+'_'+p.name,part);C.objects.link(o);o.parent=p;parts.append(o);wheel_faces[p.name]+=len(part.polygons)
  bpy.data.meshes.remove(mesh)

# Remove the old scan geometry; rig, rain, spray, driver and motion remain editable.
old=[o for o in production.objects if o.type=='MESH' and o.name.startswith(('PROD_Thar_body_','PROD_Thar_(-1,','PROD_Thar_(1,'))]
for o in old:bpy.data.objects.remove(o,do_unlink=True)
# Replace floating helper lens spheres with the asset's actual lamp geometry.
for o in list(production.objects):
 if o.name.startswith(('Thar_Headlight','Thar_Taillight')):bpy.data.objects.remove(o,do_unlink=True)
for o in production.objects:
 if o.name.startswith('Thar_Low_Beam'):
  o.location=(math.copysign(.50,o.location.x),1.64,.954);o.data.energy=650
 if o.name.startswith('Thar_Tail_Road_Glow'):o.location=(math.copysign(.73,o.location.x),-1.93,.88)
# Emit from reflector geometry behind clear glass, with restrained glow.
lamp=mat('PROD_Thar_Headlamp_Reflector',(.92,.86,.72),.15,.35,.4,0,3)
for o in parts:
 if o.name=='PROD_Thar_HD_Circle':
  for i,m in enumerate(o.data.materials):
   if m==alloy:o.data.materials[i]=lamp

# Reposition registration plates onto the new bumpers and align spray emitters.
for o in production.objects:
 if o.parent==body and o.name.startswith(('PROD_Registration_Plate','PROD_Plate_Text_')):
  front=o.location.y>0
  o.location.y=2.041 if front else -1.926;o.location.z=.50
  if o.type=='FONT':o.location.y+=.012 if front else -.012
for o in production.objects:
 if o.name.startswith('PROD_Spray_') and o.parent==suv:
  # Keep emitter near its corresponding rolling tyre if the source used fixed anchors.
  o.location.x=math.copysign(.861,o.location.x);o.location.y=1.19925 if o.location.y>0 else -1.24925

bpy.context.window.scene=production
production['thar_asset']='Aakash Damare / aakash2__2, BlendSwap 31849, CC BY 4.0; rescaled, mesh-evaluated and re-shaded'
production['thar_wheelbase_m']=2.4485
production['production_status']='Free modeled Thar integrated; visual test and package update pending'
production.frame_set(648);bpy.context.view_layer.update()
out=ROOT/'scenes/work/production_cinematic_v010_free_thar.blend';assert not out.exists()
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print(json.dumps({'saved':str(out),'new_parts':len(parts),'old_scan_parts_removed':len(old),'wheel_faces':wheel_faces}))
