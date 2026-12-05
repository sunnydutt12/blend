"""Deterministic midnight weather: Geometry Nodes, no external simulation caches.

Run inside Blender only after production_02_vehicles.py has completed.
"""
import bpy, bmesh, math, random, json
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
s=bpy.context.scene
assert bpy.data.objects.get('PROD_Truck_Suspension')
assert not bpy.data.collections.get('PROD_Weather')
C=bpy.data.collections.new('PROD_Weather');s.collection.children.link(C)
rng=random.Random(4582)

def meshobj(name,verts,faces=(),parent=None):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);C.objects.link(o);o.parent=parent;return o
def cube(name,loc,size):
    verts=[tuple((1 if k & (1<<i) else -1)*size[i]/2 for i in range(3)) for k in range(8)]
    faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=meshobj(name,verts,faces);o.location=loc;return o
def mat(name,color,rough=.15,transmission=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough
    p.inputs['IOR'].default_value=1.333;p.inputs['Transmission Weight'].default_value=transmission
    p.inputs['Coat Weight'].default_value=.6
    return m
water=mat('PROD_Rain_Water',(.52,.59,.65),.07,.72)
spray=mat('PROD_Spray_Droplets',(.32,.38,.43),.2,.45)

# Seeded triangle streaks are instances; time only changes point positions.
streak=meshobj('PROD_Raindrop_Prototype',[(-.0012,0,-.13),(.0012,0,-.13),(0,0,.13), (0,-.0012,-.13),(0,.0012,-.13)],[(0,1,2),(3,4,2)])
streak.data.materials.append(water);streak.hide_render=True;streak.hide_set(True)
bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.007)
mesh=bpy.data.meshes.new('PROD_Spray_Prototype');bm.to_mesh(mesh);bm.free()
drop=bpy.data.objects.new(mesh.name,mesh);C.objects.link(drop);drop.data.materials.append(spray);drop.hide_render=True;drop.hide_set(True)

def graph(o,name):
    g=bpy.data.node_groups.new(name,'GeometryNodeTree')
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    mod=o.modifiers.new(name,'NODES');mod.node_group=g
    nodes,links=g.nodes,g.links
    inp=nodes.new('NodeGroupInput');out=nodes.new('NodeGroupOutput')
    return nodes,links,inp,out
def mathnode(N,L,operation,a,b=None,c=None):
    n=N.new('ShaderNodeMath');n.operation=operation
    if operation=='WRAP':b,c=c,b
    for socket,v in zip(n.inputs,(a,b,c)):
        if v is None:continue
        if hasattr(v,'node'):L.new(v,socket)
        else:socket.default_value=v
    return n.outputs[0]
def combine(N,L,x,y,z):
    n=N.new('ShaderNodeCombineXYZ')
    for socket,v in zip(n.inputs,(x,y,z)):
        if hasattr(v,'node'):L.new(v,socket)
        else:socket.default_value=v
    return n.outputs[0]
def instance(N,L,geometry,prototype,scale=(1,1,1)):
    info=N.new('GeometryNodeObjectInfo');info.inputs['Object'].default_value=prototype;info.inputs['As Instance'].default_value=False
    inst=N.new('GeometryNodeInstanceOnPoints');L.new(geometry,inst.inputs['Points']);L.new(info.outputs['Geometry'],inst.inputs['Instance']);inst.inputs['Scale'].default_value=scale
    return inst.outputs['Instances']

def rain(name,count,bounds,parent=None,relative_speed=0):
    points=[(rng.uniform(*bounds[0]),rng.uniform(*bounds[1]),rng.uniform(*bounds[2])) for _ in range(count)]
    o=meshobj(name,points,parent=parent)
    N,L,inp,out=graph(o,name+'_Deterministic')
    position=N.new('GeometryNodeInputPosition');sep=N.new('ShaderNodeSeparateXYZ');L.new(position.outputs[0],sep.inputs[0])
    time=N.new('GeometryNodeInputSceneTime').outputs['Seconds']
    z=mathnode(N,L,'SUBTRACT',sep.outputs['Z'],mathnode(N,L,'MULTIPLY',time,10.5))
    z=mathnode(N,L,'WRAP',z,bounds[2][0],bounds[2][1])
    y=sep.outputs['Y']
    if relative_speed:
        y=mathnode(N,L,'SUBTRACT',y,mathnode(N,L,'MULTIPLY',time,relative_speed))
        y=mathnode(N,L,'WRAP',y,bounds[1][0],bounds[1][1])
    pos=combine(N,L,sep.outputs['X'],y,z)
    setp=N.new('GeometryNodeSetPosition');L.new(inp.outputs[0],setp.inputs['Geometry']);L.new(pos,setp.inputs['Position'])
    geo=instance(N,L,setp.outputs[0],streak)
    L.new(geo,out.inputs[0]);o['seed']=4582;o['cache_required']=False
    return o
rain('PROD_Rain_Corridor',120000,((-48,48),(-460,1080),(8.08,48)))
for label,speed in (('Truck',20),('Thar',78/3.6)):
    root=bpy.data.objects[f'PROD_{label}_Travel']
    rain(f'PROD_Rain_{label}_Headlight_Volume',7000,((-8,8),(-18,30),(.06,14)),root,speed)
    for side,x in ((-1,-1.02 if label=='Truck' else -.81),(1,1.02 if label=='Truck' else .81)):
        for axle,y in ((0,1.6 if label=='Truck' else 1.2),(1,-1.55 if label=='Truck' else -1.25)):
            points=[(rng.uniform(-1,1),rng.random(),rng.uniform(.8,2.1)) for _ in range(450)]
            o=meshobj(f'PROD_Spray_{label}_{side}_{axle}',points,parent=root);o.location=(x,y,.08)
            N,L,inp,out=graph(o,o.name+'_Time')
            pos=N.new('GeometryNodeInputPosition');sep=N.new('ShaderNodeSeparateXYZ');L.new(pos.outputs[0],sep.inputs[0])
            time=N.new('GeometryNodeInputSceneTime').outputs['Seconds']
            age=mathnode(N,L,'ADD',time,sep.outputs['Y']);age=mathnode(N,L,'WRAP',age,0,.42)
            xspread=mathnode(N,L,'MULTIPLY',sep.outputs['X'],mathnode(N,L,'MULTIPLY',age,1.4))
            back=mathnode(N,L,'MULTIPLY',age,-speed*.6)
            z=mathnode(N,L,'SUBTRACT',mathnode(N,L,'MULTIPLY',sep.outputs['Z'],age),mathnode(N,L,'MULTIPLY',mathnode(N,L,'MULTIPLY',age,age),4.9))
            z=mathnode(N,L,'MAXIMUM',z,0)
            point=combine(N,L,xspread,back,z)
            setp=N.new('GeometryNodeSetPosition');L.new(inp.outputs[0],setp.inputs['Geometry']);L.new(point,setp.inputs['Position'])
            geo=instance(N,L,setp.outputs[0],drop,(1,2,1));L.new(geo,out.inputs[0])
            o['speed_link_m_s']=speed;o['cache_required']=False

# Road splash crowns use deterministic looping ages, never sequential particles.
verts=[];faces=[]
for _ in range(1000):
    x=rng.uniform(-10.9,10.9);y=rng.uniform(-440,1040);r=rng.uniform(.025,.09)
    for i in range(8):
        a=i*math.tau/8;start=len(verts)
        verts.extend([(x+math.cos(a)*r,y+math.sin(a)*r,8.045),(x+math.cos(a+.12)*r,y+math.sin(a+.12)*r,8.045),(x+math.cos(a)*r*.8,y+math.sin(a)*r*.8,8.045+r*.55)])
        faces.append((start,start+1,start+2))
o=meshobj('PROD_Road_Splash_Crowns',verts,faces);o.data.materials.append(water)
o['note']='Small persistent rain-impact crowns; animated falling rain and vehicle spray provide motion'

# Low-lying atmosphere; a single static volume is portable and cache-free.
o=cube('PROD_Urban_Rain_Haze',(0,300,28),(450,1640,56))
m=bpy.data.materials.new('PROD_Haze_Volume');m.use_nodes=True;N=m.node_tree.nodes;N.clear()
out=N.new('ShaderNodeOutputMaterial');v=N.new('ShaderNodeVolumePrincipled')
v.inputs['Density'].default_value=.0045;v.inputs['Color'].default_value=(.34,.38,.43,1);v.inputs['Anisotropy'].default_value=.28
m.node_tree.links.new(v.outputs['Volume'],out.inputs['Volume']);o.data.materials.append(m)

# Soft urban sky bounce provides a restrained silhouette fill; roadway lamps stay off.
ld=bpy.data.lights.new('PROD_Overcast_Urban_Sky','AREA');ld.energy=18000;ld.color=(.40,.47,.58);ld.shape='RECTANGLE';ld.size=260;ld.size_y=1200
o=bpy.data.objects.new(ld.name,ld);C.objects.link(o);o.location=(0,280,120)
s.eevee.volumetric_tile_size='8';s.eevee.volumetric_samples=48
s.eevee.use_volumetric_shadows=True

for m in bpy.data.materials:
    if not m.use_nodes:continue
    p=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not p:continue
    if 'Asphalt' in m.name:
        for link in list(m.node_tree.links):
            if link.to_node==p and link.to_socket==p.inputs['Roughness']:m.node_tree.links.remove(link)
        N=m.node_tree.nodes;L=m.node_tree.links
        coords=N.new('ShaderNodeTexCoord');noise=N.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.35;noise.inputs['Detail'].default_value=3
        L.new(coords.outputs['Object'],noise.inputs['Vector'])
        ramp=N.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.36;ramp.color_ramp.elements[0].color=(.055,.055,.055,1)
        ramp.color_ramp.elements[1].position=.63;ramp.color_ramp.elements[1].color=(.26,.26,.26,1)
        L.new(noise.outputs['Fac'],ramp.inputs[0]);L.new(ramp.outputs['Color'],p.inputs['Roughness'])
        p.inputs['Coat Weight'].default_value=.9;p.inputs['Coat Roughness'].default_value=.06
    elif any(k in m.name for k in ('Concrete','Painted_Barrier','Road_Paint')):
        p.inputs['Coat Weight'].default_value=.4;p.inputs['Coat Roughness'].default_value=.11
        if not p.inputs['Roughness'].is_linked:p.inputs['Roughness'].default_value=.29
    elif m.name in ('S02A_Apartment','S02A_Building'):
        N=m.node_tree.nodes;L=m.node_tree.links
        tc=N.new('ShaderNodeTexCoord');brick=N.new('ShaderNodeTexBrick')
        brick.inputs['Color1'].default_value=(.12,.13,.12,1);brick.inputs['Color2'].default_value=(.025,.032,.036,1);brick.inputs['Mortar'].default_value=(.16,.15,.12,1)
        brick.inputs['Scale'].default_value=.7;brick.inputs['Mortar Size'].default_value=.045;brick.inputs['Brick Width'].default_value=1.5;brick.inputs['Row Height'].default_value=1.1
        L.new(tc.outputs['Object'],brick.inputs['Vector']);L.new(brick.outputs['Color'],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.4

s.use_nodes=True;N=s.node_tree.nodes;N.clear();L=s.node_tree.links
rl=N.new('CompositorNodeRLayers');gl=N.new('CompositorNodeGlare');gl.glare_type='FOG_GLOW';gl.quality='MEDIUM';gl.threshold=1.6;gl.mix=-.92
out=N.new('CompositorNodeComposite');L.new(rl.outputs['Image'],gl.inputs['Image']);L.new(gl.outputs['Image'],out.inputs['Image'])
s['production_status']='Vehicles, camera drafts and procedural weather integrated; visual/portability validation pending'
s.frame_set(240)
bpy.ops.file.pack_all()
out=ROOT/'scenes/work/production_cinematic_v004.blend';assert not out.exists();bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print(json.dumps({'saved':str(out),'rain_instances':134000,'spray_instances':3600,'simulation_caches':0}))
