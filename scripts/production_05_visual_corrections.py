"""Corrections justified by the first front-tracking cinematic test."""
import bpy,math,json,random
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];s=bpy.context.scene
c=bpy.data.objects['PROD_SH03_Truck_Front_Tracking']
# Keep this low camera inside the carriageway, clear of the outer barrier.
for fc in c.animation_data.action.fcurves:
    if fc.data_path=='location' and fc.array_index==0:
        for k in fc.keyframe_points:k.co[1]=-6.8
for f in (337,528):
    s.frame_set(f);target=Vector((-9.4,-300+20*(f-1)/24,9.5))
    c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();c.keyframe_insert('rotation_euler',frame=f)

for o in bpy.data.collections['PROD_Vehicles'].objects:
    if o.type=='LIGHT' and o.data.type=='SPOT':o.data.energy=800 if o.name.startswith('Truck') else 650
    if o.name.startswith('Truck_Headlight') and o.type=='MESH':
        # Rectangular lamp surfaces follow the modern reference.
        mesh=bpy.data.meshes.new(o.name+'_Rectangular')
        verts=[(-.13,-.025,-.075),(.13,-.025,-.075),(.13,-.025,.075),(-.13,-.025,.075),(-.13,.025,-.075),(.13,.025,-.075),(.13,.025,.075),(-.13,.025,.075)]
        mesh.from_pydata(verts,[],[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]);mesh.materials.append(bpy.data.materials['PROD_Headlamp_Lens'])
        o.data=mesh;o.scale=(1,1,1)
m=bpy.data.materials['PROD_Headlamp_Lens'];p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Emission Strength'].default_value=2
bpy.data.lights['PROD_Overcast_Urban_Sky'].energy=1500000
bpy.data.lights['PROD_Overcast_Urban_Sky'].color=(.44,.47,.5)
bpy.data.objects['PROD_SH04_Thar_Approach_Reveal'].data.lens=85

for m in bpy.data.materials:
    if not m.use_nodes:continue
    N=m.node_tree.nodes;L=m.node_tree.links;p=next((n for n in N if n.type=='BSDF_PRINCIPLED'),None)
    if not p:continue
    if 'Asphalt' in m.name:
        for n in N:
            if n.type=='TEX_NOISE' and n.inputs['Scale'].default_value==.35:
                geo=N.new('ShaderNodeNewGeometry');L.new(geo.outputs['Position'],n.inputs['Vector'])
        p.inputs['Coat Weight'].default_value=.7;p.inputs['Coat Roughness'].default_value=.14
    if m.name in {'S02B2A_Glass_Residential','S02B2A_Interior_Dark'}:
        geo=N.new('ShaderNodeNewGeometry');snap=N.new('ShaderNodeVectorMath');snap.operation='SNAP';snap.inputs[1].default_value=(2.4,3.5,3)
        rand=N.new('ShaderNodeTexWhiteNoise');step=N.new('ShaderNodeMath');step.operation='GREATER_THAN';step.inputs[1].default_value=.76
        mult=N.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=.11
        L.new(geo.outputs['Position'],snap.inputs[0]);L.new(snap.outputs[0],rand.inputs['Vector']);L.new(rand.outputs['Value'],step.inputs[0]);L.new(step.outputs[0],mult.inputs[0]);L.new(mult.outputs[0],p.inputs['Emission Strength'])

# The first test exposed too few visible droplets in the headlight cones.
m=bpy.data.materials['PROD_Rain_Water'];p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Transmission Weight'].default_value=.25
o=bpy.data.objects['PROD_Raindrop_Prototype']
for v in o.data.vertices:v.co.x*=1.8;v.co.y*=1.8
for label in ('Truck','Thar'):
    o=bpy.data.objects[f'PROD_Rain_{label}_Headlight_Volume']
    rng=random.Random(4582+(0 if label=='Truck' else 1))
    points=[(rng.uniform(-8,8),rng.uniform(-18,30),rng.uniform(.06,14)) for _ in range(22000)]
    mesh=bpy.data.meshes.new(o.name+'_Dense');mesh.from_pydata(points,[],[]);o.data=mesh

# Link rolling angle to evaluated world-space travel distance on the straight +Y paths.
for o in bpy.data.collections['PROD_Vehicles'].objects:
    if 'radius_m' not in o:continue
    root=o.parent;start=float(root['initial_y_m']);d=o.driver_add('rotation_euler',0).driver
    for v in list(d.variables):d.variables.remove(v)
    v=d.variables.new();v.name='travel_y';v.type='TRANSFORMS';t=v.targets[0];t.id=root;t.transform_type='LOC_Y';t.transform_space='WORLD_SPACE'
    d.expression=f'-(travel_y-({start}))/{float(o["radius_m"])}'
    o['rolling_distance_method']='Evaluated vehicle world Y minus start Y; production paths are straight +Y'

s.frame_set(430)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'scenes/work/production_cinematic_v006.blend'),compress=True)
print('Saved visual corrections and distance-linked wheel drivers')
