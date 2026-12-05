"""Reference-led vehicle integration; run inside live Blender after Giga import."""
import bpy, bmesh, math, json
from pathlib import Path
from mathutils import Vector, Matrix
ROOT = Path(__file__).resolve().parents[1]
s=bpy.context.scene
assert bpy.data.collections.get('PROD_Cabover_Truck_Asset')
assert not bpy.data.collections.get('PROD_Vehicles')
C=bpy.data.collections.new('PROD_Vehicles');s.collection.children.link(C)
# Hidden imported hierarchies can have unevaluated identity matrix_world after reload.
for name in ('PROD_Cabover_Truck_Asset','PROD_Thar_Asset'):
    bpy.data.collections[name].hide_viewport=False
bpy.context.view_layer.update()

def material(name,color,metal=0,rough=.3,coat=.3,emit=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for k,v in {'Base Color':(*color,1),'Metallic':metal,'Roughness':rough,'Coat Weight':coat,'Coat Roughness':.07,'Emission Color':(*color,1),'Emission Strength':emit}.items():p.inputs[k].default_value=v
    return m
yellow=material('PROD_Wet_Truck_Yellow',(.72,.37,.018),.4,.24,.65)
inner=material('PROD_Bed_Worn_Steel',(.19,.14,.045),.72,.3,.3)
steel=material('PROD_Chassis_Steel',(.018,.023,.027),.72,.28,.25)
rubber=material('PROD_Wet_Rubber',(.012,.014,.017),0,.34,.22)
chrome=material('PROD_Satin_Aluminium',(.23,.27,.3),.9,.21,.3)
dark=material('PROD_Interior_Charcoal',(.008,.01,.012),0,.6,0)
head=material('PROD_Headlamp_Lens',(.92,.87,.72),.15,.1,.4,8)
tail=material('PROD_Taillamp_Lens',(.55,.004,.002),.1,.12,.4,4)
amber=material('PROD_Amber_Marker',(.8,.15,.006),.2,.16,.4,2)
plate=material('PROD_Plate_Yellow',(.7,.53,.04),.1,.28,.3)
white=material('PROD_Plate_White',(.7,.72,.7),.1,.28,.3)
skin=material('PROD_Driver_Skin',(.17,.085,.045),0,.6,.15)

def link(o,parent=None):
    for c in list(o.users_collection):c.objects.unlink(o)
    C.objects.link(o)
    if parent:o.parent=parent
    return o
def source_world(o):
    return source_world(o.parent)@o.matrix_parent_inverse@o.matrix_basis if o.parent else o.matrix_basis.copy()
def empty(name,parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None);C.objects.link(o);o.parent=parent;o.location=loc;return o
def box(name,loc,size,mat,parent,bevel=.02):
    mesh=bpy.data.meshes.new(name);bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:v.co=Vector(v.co[i]*size[i] for i in range(3))
    bm.to_mesh(mesh);bm.free()
    o=bpy.data.objects.new(name,mesh);link(o,parent);o.location=loc
    o.data.materials.append(mat)
    if bevel:
        mod=o.modifiers.new('Manufactured edges','BEVEL');mod.width=bevel;mod.segments=3
        mod=o.modifiers.new('Weighted surface normals','WEIGHTED_NORMAL')
    return o
def cylinder(name,loc,radius,depth,mat,parent,axis='X',vertices=40):
    mesh=bpy.data.meshes.new(name);bm=bmesh.new()
    bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=vertices,radius1=radius,radius2=radius,depth=depth)
    bm.to_mesh(mesh);bm.free()
    o=bpy.data.objects.new(name,mesh);link(o,parent);o.location=loc
    if axis=='X':o.rotation_euler[1]=math.pi/2
    if axis=='Y':o.rotation_euler[0]=math.pi/2
    o.data.materials.append(mat)
    for p in o.data.polygons:p.use_smooth=True
    b=o.modifiers.new('Edge round','BEVEL');b.width=.012;b.segments=2
    return o
def sphere(name,loc,scale,mat,parent):
    mesh=bpy.data.meshes.new(name);bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=1)
    bm.to_mesh(mesh);bm.free()
    o=bpy.data.objects.new(name,mesh);link(o,parent);o.location=loc;o.scale=scale;o.data.materials.append(mat)
    for p in o.data.polygons:p.use_smooth=True
    return o

truck=bpy.data.objects['PROD_Truck_Travel'];suv=bpy.data.objects['PROD_Thar_Travel']
tb=empty('PROD_Truck_Suspension',truck);sb=empty('PROD_Thar_Suspension',suv)
for body,amp in ((tb,.016),(sb,.011)):
    d=body.driver_add('location',2).driver;d.expression=f'{amp}*sin(frame*0.47)+{amp/3}*sin(frame*0.91)'
    d=body.driver_add('rotation_euler',0).driver;d.expression='.002*sin(frame*.37)'
    d=body.driver_add('rotation_euler',1).driver;d.expression='.0015*sin(frame*.51)'

# Retain the acquired Giga cab, excluding its long tandem chassis and dump bed.
# Work on world-space copies to avoid the COLLADA hierarchy and units.
kept=[]
for src in list(bpy.data.collections['PROD_Cabover_Truck_Asset'].objects):
    if src.type!='MESH' or src.name.split('GIGA_')[-1].startswith('Material') and not len(src.data.polygons):continue
    if src.type!='MESH':continue
    mesh=src.data.copy();mesh.transform(source_world(src))
    bm=bmesh.new();bm.from_mesh(mesh)
    # Original cab occupies y < .65; its wheel cutouts and interior are retained.
    doomed=[v for v in bm.verts if v.co.y>.64]
    bmesh.ops.delete(bm,geom=doomed,context='VERTS')
    # Remove the static front wheels, which are rebuilt on rolling pivots below.
    doomed=[v for v in bm.verts if v.co.z<11.78 and ((v.co.y+.17)**2+(v.co.z-11.46)**2)<.51**2 and abs(v.co.x+.83)>.58]
    if doomed:bmesh.ops.delete(bm,geom=doomed,context='VERTS')
    if not bm.faces:bm.free();bpy.data.meshes.remove(mesh);continue
    for v in bm.verts:
        p=v.co.copy();v.co=(-(p.x+.83)*1.18,(1.85-p.y)*.96,(p.z-10.989)*1.16)
    bm.to_mesh(mesh);bm.free();mesh.update()
    o=bpy.data.objects.new('PROD_Cab_'+src.name,mesh);C.objects.link(o);o.parent=tb
    # COLLADA edge-only components have no useful render surfaces.
    if src.name.startswith(('GIGA_Material4','GIGA_Material5','GIGA_Material6','GIGA_Material8')):
        o.hide_render=True
    for i,m in enumerate(mesh.materials):
        if m and m.name in {'material','Color_000_2'}:mesh.materials[i]=yellow
    kept.append(o)

for x in (-.63,.63):
    box('PROD_Truck_Chassis_Rail',(x,-.2,.8),(.13,5.2,.25),steel,tb)
for y in (-2.25,-1.3,-.3,.7,1.35):box('PROD_Chassis_Crossmember',(0,y,.82),(1.4,.12,.14),steel,tb)
for y in (-1.55,1.6):cylinder('PROD_Truck_Axle',(0,y,.52),.085,2.1,steel,truck)
cylinder('PROD_Truck_Propshaft',(0,.05,.65),.065,3.1,steel,tb,axis='Y')
for x in (-.75,.75):
    for y in (-1.55,1.6):
        for k in range(4):box('PROD_Leaf_Spring',(x,y,.68+k*.017),(.075,.95-k*.13,.016),steel,tb,.004)
cylinder('PROD_Diesel_Tank',(-.93,-.05,1.02),.27,.9,chrome,tb,axis='Y')
box('PROD_Battery_Box',(.96,-.05,1.05),(.35,.78,.42),steel,tb)

# Closed empty floor, double-wall bed and uncovered top; no contents.
box('PROD_Empty_Bed_Floor',(0,-.93,1.42),(2.23,3.84,.12),inner,tb)
for x in (-1.13,1.13):
    box('PROD_Bed_Side',(x,-.93,2.07),(.09,3.92,1.22),yellow,tb)
    box('PROD_Bed_Inner_Wall',(x*.955,-.93,2.07),(.018,3.75,1.14),inner,tb,.005)
    box('PROD_Bed_Top_Rail',(x,-.93,2.71),(.14,4.02,.12),yellow,tb)
    for y in (-2.65,-1.9,-1.15,-.4,.35):box('PROD_Bed_Vertical_Rib',(x*1.055,y,2.07),(.10,.085,1.22),yellow,tb)
for y in (-2.91,1.05):
    box('PROD_Bed_Tailgate' if y<0 else 'PROD_Bed_Headboard',(0,y,2.07),(2.31,.10,1.22),yellow,tb)
    box('PROD_Bed_End_Inner',(0,y*.975,2.07),(2.16,.014,1.14),inner,tb,.004)
for x in (-.95,.95):
    cylinder('PROD_Tailgate_Hinge',(x,-2.99,1.62),.045,.23,steel,tb)
    box('PROD_Tailgate_Latch',(x,-3.0,2.47),(.1,.06,.25),steel,tb)
    box('PROD_Rear_Mudflap',(x,-2.18,.4),(.44,.04,.5),rubber,tb)
box('PROD_Rear_Underride_Bar',(0,-2.98,.55),(2.15,.12,.14),steel,tb)

def wheel(label,parent,x,y,r,speed):
    pivot=empty(label+'_ROLL',parent,(x,y,r))
    pivot['radius_m']=r;pivot['speed_m_s']=speed
    d=pivot.driver_add('rotation_euler',0).driver
    d.expression=f'-((frame-1)/24)*{speed}/{r}'
    # Wheels rotate about +X: positive rotation rolls forward +Y.
    d.expression=f'-((frame-1)/24)*{speed}/{r}'
    return pivot

for x in (-1.03,1.03):
    for y in (-1.55,1.6):
        p=wheel('PROD_Truck_Wheel',truck,x,y,.5,20)
        cylinder('PROD_Truck_Tyre',(0,0,0),.5,.30,rubber,p)
        cylinder('PROD_Truck_Rim',(math.copysign(.16,x),0,0),.315,.025,chrome,p)
        cylinder('PROD_Truck_Hub',(math.copysign(.18,x),0,0),.14,.05,steel,p)
        for a in range(10):
            angle=a*math.tau/10
            cylinder('PROD_Truck_Wheel_Lug',(math.copysign(.21,x),math.sin(angle)*.2,math.cos(angle)*.2),.018,.027,chrome,p,vertices=12)
        for a in range(40):
            angle=a*math.tau/40
            o=box('PROD_Tread',(0,math.sin(angle)*.496,math.cos(angle)*.496),(.3,.028,.016),rubber,p,.003)
            o.rotation_euler[0]=-angle
        if y<0:
            cylinder('PROD_Dual_Rear_Tyre',(-math.copysign(.31,x),0,0),.5,.27,rubber,p)

# Split the Thar's textured wheel regions while preserving UV maps.
source=list(bpy.data.collections['PROD_Thar_Asset'].objects)
pivots={(side,axle):wheel(f'PROD_Thar_Wheel_{side}_{axle}',suv,x,y,.385,78/3.6) for side,x in ((-1,-.81),(1,.81)) for axle,y in ((0,1.20),(1,-1.25))}
wheel_faces={k:0 for k in pivots}
for src in source:
    if src.type!='MESH':continue
    mesh=src.data.copy();mesh.transform(source_world(src))
    for v in mesh.vertices:
        p=v.co.copy();v.co=(p.y-.00224,6.0-p.x,p.z-10.0659857)
    mesh.update()
    # Face-centre classification follows tyre profile, excludes fenders and spare.
    groups={k:[] for k in pivots};groups['body']=[]
    for poly in mesh.polygons:
        p=poly.center;group='body'
        if abs(p.x)>.60 and p.z<.77:
            for key,pivot in pivots.items():
                cy=pivot.location.y
                if p.x*key[0]>0 and (p.y-cy)**2+(p.z-.385)**2 < .392**2:
                    group=key;break
        groups[group].append(poly.index)
    for key,indices in groups.items():
        if not indices:continue
        part=mesh.copy();bm=bmesh.new();bm.from_mesh(part);bm.faces.ensure_lookup_table()
        keep=set(indices);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index not in keep],context='FACES')
        loose=[v for v in bm.verts if not v.link_faces]
        if loose:bmesh.ops.delete(bm,geom=loose,context='VERTS')
        if key!='body':
            center=pivots[key].location
            for v in bm.verts:v.co-=center
            wheel_faces[key]+=len(bm.faces)
        bm.to_mesh(part);bm.free()
        o=bpy.data.objects.new('PROD_Thar_'+str(key)+'_'+src.name,part);C.objects.link(o)
        o.parent=sb if key=='body' else pivots[key]
        for f in part.polygons:f.use_smooth=True
        # Reduce the multi-million triangle scan while retaining its texture.
        if len(part.polygons)>15000:
            d=o.modifiers.new('Retain textured silhouette','DECIMATE');d.ratio=.45
    bpy.data.meshes.remove(mesh)
for m in bpy.data.materials:
    if m.name=='material_0' and m.use_nodes:
        p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        for k,v in {'Coat Weight':.65,'Coat Roughness':.055}.items():p.inputs[k].default_value=v

def lights(label,root,front_y,rear_y,height,width):
    for side in (-1,1):
        x=side*width
        lens=sphere(label+'_Headlight',(x,front_y,height),(.13,.035,.11),head,root)
        ld=bpy.data.lights.new(label+'_Low_Beam','SPOT');ld.energy=2400 if label=='Truck' else 1800;ld.color=(1,.91,.77);ld.spot_size=math.radians(56);ld.spot_blend=.65;ld.shadow_soft_size=.11
        o=bpy.data.objects.new(ld.name,ld);C.objects.link(o);o.parent=root;o.location=(x,front_y+.08,height);o.rotation_euler=(Vector((0,28,-1.0)).to_track_quat('-Z','Y').to_euler())
        box(label+'_Taillight',(x,rear_y,.94),(.24,.04,.13),tail,root)
        ld=bpy.data.lights.new(label+'_Tail_Road_Glow','POINT');ld.energy=12;ld.color=(1,.005,.001);ld.shadow_soft_size=.2
        o=bpy.data.objects.new(ld.name,ld);C.objects.link(o);o.parent=root;o.location=(x,rear_y-.10,.85)
lights('Truck',tb,2.98,-3.02,.95,.77)
lights('Thar',sb,1.88,-1.91,1.02,.64)

def registration(text,parent,front_y,rear_y,z,mat):
    for y,front in ((front_y,True),(rear_y,False)):
        box('PROD_Registration_Plate',(0,y,z),(.52,.018,.12),mat,parent,.008)
        data=bpy.data.curves.new(text,'FONT');data.body=text;data.align_x='CENTER';data.align_y='CENTER';data.size=.067;data.extrude=.0005
        o=bpy.data.objects.new('PROD_Plate_Text_'+text,data);C.objects.link(o);o.parent=parent;o.location=(0,y+(.012 if front else -.012),z)
        o.rotation_euler=(math.pi/2,0,math.pi if front else 0);data.materials.append(dark)
registration('GJ 01 XX 4582',tb,3.01,-3.09,.67,plate)
registration('GJ 10 JK 1234',sb,1.95,-1.98,.61,white)

# Seated driver silhouettes on vehicle-right (+X), behind tinted windscreens.
for label,body,y,z in (('Truck',tb,2.08,1.82),('Thar',sb,.42,1.06)):
    sphere(label+'_RHD_Driver_Torso',(.48,y,z),(.20,.15,.31),dark,body)
    sphere(label+'_RHD_Driver_Head',(.48,y+.02,z+.40),(.10,.11,.14),skin,body)
    bpy.ops.mesh.primitive_torus_add(major_radius=.15,minor_radius=.018,major_segments=32,minor_segments=8)
    o=link(bpy.context.object,body);o.name=label+'_Right_Steering_Wheel';o.location=(.48,y+.31,z+.10);o.rotation_euler[0]=math.radians(62);o.data.materials.append(dark)
    for dx in (-.12,.12):sphere(label+'_Driver_Arm',(.48+dx,y+.18,z+.10),(.055,.23,.055),dark,body)

for name in ('PROD_Truck_Asset','PROD_Cabover_Truck_Asset','PROD_Thar_Asset'):
    c=bpy.data.collections[name];c.hide_render=True;c.hide_viewport=True
s.frame_set(240);bpy.context.view_layer.update()
s['production_status']='Vehicles integrated; lighting/weather and visual validation pending'
bpy.ops.file.pack_all()
out=ROOT/'scenes/work/production_cinematic_v003.blend';assert not out.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print(json.dumps({'saved':str(out),'retained_cab_parts':len(kept),'thar_wheel_faces':{str(k):v for k,v in wheel_faces.items()},'vehicle_objects':len(C.objects)}))
