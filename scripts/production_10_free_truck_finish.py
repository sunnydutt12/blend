"""Adapt free CC BY tipper geometry to the established two-axle production rig."""
import bpy,bmesh,math,json
from pathlib import Path
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[1]
review=bpy.data.scenes['REVIEW_Free_Tipper']
production=next(s for s in bpy.data.scenes if s.objects.get('PROD_Truck_Travel'))
C=bpy.data.collections.new('PROD_Free_Truck');production.collection.children.link(C)
root=production.objects['PROD_Truck_Travel'];body=production.objects['PROD_Truck_Suspension']
yellow=bpy.data.materials['PROD_Wet_Truck_Yellow'];inner=bpy.data.materials['PROD_Bed_Worn_Steel']
charcoal=bpy.data.materials['PROD_Thar_Wet_Textured_Trim']
for name in ['Paint_Orange','Bed_Grey']:
 m=bpy.data.materials[name]
 for n in m.node_tree.nodes:
  if n.type=='BSDF_PRINCIPLED':
   n.inputs['Coat Weight'].default_value=.7;n.inputs['Coat Roughness'].default_value=.08
def cabpos(p):return Vector((-.90*p.x,-.72*(p.y+2.6)+1.6,1.06*p.z))
def bedpos(p):return Vector((-.88*p.x,1.05-(p.y+2.09)*.65,1.42+(p.z-1.1)*.74))

def copy_mesh(src,name,transform,parent,filter_face=None):
 mesh=src.data.copy();mesh.transform(src.matrix_world)
 bm=bmesh.new();bm.from_mesh(mesh)
 if filter_face:
  bmesh.ops.delete(bm,geom=[f for f in bm.faces if not filter_face(f,mesh)],context='FACES')
 loose=[v for v in bm.verts if not v.link_faces]
 if loose:bmesh.ops.delete(bm,geom=loose,context='VERTS')
 for v in bm.verts:v.co=transform(v.co)
 bm.to_mesh(mesh);bm.free();mesh.update()
 for i,m in enumerate(mesh.materials):
  if m and m.name in {'Paint_Orange','Bed_Grey','Conspicuity','Chevron'}:mesh.materials[i]=yellow
 o=bpy.data.objects.new(name,mesh);C.objects.link(o);o.parent=parent
 return o

def cabface(f,mesh):
 p=f.calc_center_median();name=mesh.materials[f.material_index].name
 if p.y>-1.5:return False
 if name in {'Chassis','Axle','Engine','Spring','Damper','Hydraulic','Crane_Dark','Hose_Black','Plate','Plate_Back','Beacon'}:return False
 if p.z>3.08:return False
 return True
cab=copy_mesh(review.objects['Body'],'PROD_Truck_HD_Cab',cabpos,body,cabface)
# Detailed cabin replaces the source cab; existing two-axle chassis stays in place.
for o in list(production.objects):
 if o.name.startswith('PROD_Cab_'):bpy.data.objects.remove(o,do_unlink=True)
steer=copy_mesh(review.objects['Steering_Wheel'],'PROD_Truck_HD_RHD_Steering',cabpos,body)
# Imported source wheel was on the left; translate the mesh into vehicle-right.
for v in steer.data.vertices:v.co.x+=1.08
for o in list(production.objects):
 if o.name.startswith('Truck_Right_Steering_Wheel'):bpy.data.objects.remove(o,do_unlink=True)

# Preserve complete enclosed empty floor and actual bed wall geometry, shortening
# independently of the cabin rather than shrinking a four-axle truck uniformly.
for name in ['Bed','Tailgate']:
 copy_mesh(review.objects[name],'PROD_Truck_HD_'+name,bedpos,body)
oldbed_prefix=('PROD_Empty_Bed_Floor','PROD_Bed_','PROD_Tailgate_Hinge','PROD_Tailgate_Latch')
for o in list(production.objects):
 if o.name.startswith(oldbed_prefix):bpy.data.objects.remove(o,do_unlink=True)

# Reuse the source's modeled wheel treads, fasteners, hubs and dual rear tyres.
pivots=[o for o in production.objects if o.parent==root and 'radius_m' in o]
assert len(pivots)==4
for p in pivots:
 for child in list(p.children):bpy.data.objects.remove(child,do_unlink=True)
 front=p.location.y>0
 src=review.objects[('Wheel_1_' if front else 'Wheel_3_')+('Right' if p.location.x>0 else 'Left')]
 mesh=src.data.copy();mesh.transform(src.matrix_world)
 centre=src.matrix_world.translation
 for v in mesh.vertices:
  q=v.co-centre;v.co=(-q.x*.961538,-q.y*.961538,q.z*.961538)
 o=bpy.data.objects.new('PROD_Truck_HD_Wheel',mesh);C.objects.link(o);o.parent=p

for o in list(production.objects):
 if o.name.startswith('Truck_Headlight'):
  bpy.data.objects.remove(o,do_unlink=True);continue
 if o.name.startswith('Truck_Low_Beam'):
  o.location=(math.copysign(.87,o.location.x),2.59,.88);o.data.energy=800
 if o.parent==body and o.name.startswith(('PROD_Registration_Plate','PROD_Plate_Text_')) and o.location.y>0:
  o.location.y=2.60+(.012 if o.type=='FONT' else 0);o.location.z=.57
# Headlight emitters already modeled as material LED/projector faces in the source.
for name in ['LED','Projector']:
 m=bpy.data.materials.get(name)
 if m and m.use_nodes:
  for n in m.node_tree.nodes:
   if n.type=='BSDF_PRINCIPLED':n.inputs['Emission Strength'].default_value=2.5

bpy.context.window.scene=production
# Minimal upholstered cabin representation behind the Thar's tinted windows.
def box(name,loc,size,mat,parent,bevel=.025):
 mesh=bpy.data.meshes.new(name);bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
 for v in bm.verts:v.co=Vector(v.co[i]*size[i] for i in range(3))
 bm.to_mesh(mesh);bm.free();o=bpy.data.objects.new(name,mesh)
 bpy.data.collections['PROD_Free_Thar'].objects.link(o);o.parent=parent;o.location=loc;o.data.materials.append(mat)
 b=o.modifiers.new('Upholstery edges','BEVEL');b.width=bevel;b.segments=3
 return o
sb=production.objects['PROD_Thar_Suspension']
for x in [-.43,.43]:
 box('PROD_Thar_Seat_Cushion',(x,-.24,.66),(.42,.48,.11),charcoal,sb)
 box('PROD_Thar_Seat_Back',(x,-.43,1.04),(.43,.11,.63),charcoal,sb)
 box('PROD_Thar_Seat_Headrest',(x,-.43,1.43),(.22,.10,.17),charcoal,sb)
box('PROD_Thar_Dashboard',(0,.41,1.02),(1.5,.20,.22),charcoal,sb)

# Improve shot-four visibility by placing the camera inside the carriageway.
camera=production.objects['PROD_SH04_Thar_Approach_Reveal'];focus=camera.data.dof.focus_object
for f in [529,768]:
 production.frame_set(f);bpy.context.view_layer.update()
 camera.location.x=-6.8;camera.location.z=10.8
 target=production.objects['PROD_Thar_Travel'].matrix_world.translation+Vector((0,0,1.0))
 camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
 camera.keyframe_insert('location',frame=f);camera.keyframe_insert('rotation_euler',frame=f)
 focus.location=target;focus.keyframe_insert('location',frame=f)
exec(compile((ROOT/'scripts/production_08_light_ranges.py').read_text(),'production_08_light_ranges.py','exec'))
production['truck_asset']='vinish.dev Tipper Truck CC BY 4.0, shortened bed/cab/wheels with bespoke two-axle chassis'
production['production_status']='Free vehicle replacements integrated; limited lighting tests pending'
production.frame_set(648);bpy.context.view_layer.update()
out=ROOT/'scenes/work/production_cinematic_v011_free_vehicles.blend';assert not out.exists()
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print(json.dumps({'saved':str(out),'truck_objects':len(C.objects),'cab_faces':len(cab.data.polygons)}))
