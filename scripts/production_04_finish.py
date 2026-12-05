"""Camera-visible environment finish using shared Jacaranda geometry."""
import bpy,random,math,json,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];s=bpy.context.scene
assert not bpy.data.collections.get('PROD_Vegetation')
source=bpy.data.objects['jacaranda_tree_LOD0']
source.hide_render=False;source.hide_viewport=False
mod=source.modifiers.new('Nighttime roadside LOD','DECIMATE');mod.ratio=.025
dg=bpy.context.evaluated_depsgraph_get()
data=bpy.data.meshes.new_from_object(source.evaluated_get(dg),depsgraph=dg)
data.name='PROD_Jacaranda_Shared_Roadside_LOD'
source.hide_render=True;source.hide_viewport=True
C=bpy.data.collections.new('PROD_Vegetation');s.collection.children.link(C)
rng=random.Random(4582)
centres=[];count=0
# Preserve the established distribution, thin close duplicates and instance one LOD.
for old in bpy.data.collections['S02A_Vegetation'].objects:
    x,y,z=old.location
    if y < -450 or y > 1050 or abs(x)>175:continue
    if any((x-a)**2+(y-b)**2<55 for a,b in centres):continue
    centres.append((x,y));o=bpy.data.objects.new(f'PROD_Jacaranda_{count:03d}',data);C.objects.link(o)
    height=rng.uniform(7.5,12.5);scale=height/19.47
    o.location=(x,y,.02);o.rotation_euler[2]=rng.random()*math.tau;o.scale=(scale*rng.uniform(.85,1.05),scale*rng.uniform(.85,1.05),scale)
    count+=1
bpy.data.collections['S02A_Vegetation'].hide_render=True
bpy.data.collections['S02A_Vegetation'].hide_viewport=True

# Thin water accumulation in irregular road-edge depressions.
C=bpy.data.collections['PROD_Weather'];water=bpy.data.materials['PROD_Rain_Water']
for k in range(60):
    x=rng.choice((-10.6,-1.15,1.15,10.6))+rng.uniform(-.25,.25);y=rng.uniform(-430,1010)
    rx=rng.uniform(.18,.42);ry=rng.uniform(.7,2.5)
    verts=[]
    for j in range(14):
        a=j*math.tau/14;r=rng.uniform(.86,1.10)
        verts.append((x+math.cos(a)*rx*r,y+math.sin(a)*ry*r,8.042))
    mesh=bpy.data.meshes.new('PROD_Shallow_Puddle');mesh.from_pydata(verts,[],[tuple(range(14))]);mesh.materials.append(water)
    o=bpy.data.objects.new(f'PROD_Shallow_Puddle_{k:02d}',mesh);C.objects.link(o)
    o['nominal_water_depth_m']=.003

# Subtle distant inhabited windows; roadway fixtures remain dark.
for m in bpy.data.materials:
    if not m.use_nodes:continue
    p=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if p and m.name in {'S02B2A_Glass_Residential','S02B2A_Interior_Dark'}:
        p.inputs['Emission Color'].default_value=(.36,.20,.07,1);p.inputs['Emission Strength'].default_value=.07

# Small-scale weathering on the truck's paint and bed steel retains the silhouette.
for name in ('PROD_Wet_Truck_Yellow','PROD_Bed_Worn_Steel'):
    m=bpy.data.materials[name];N=m.node_tree.nodes;L=m.node_tree.links
    p=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    tc=N.new('ShaderNodeTexCoord');noise=N.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=55;noise.inputs['Detail'].default_value=3
    bump=N.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.15;bump.inputs['Distance'].default_value=.0007
    L.new(tc.outputs['Object'],noise.inputs['Vector']);L.new(noise.outputs['Fac'],bump.inputs['Height']);L.new(bump.outputs['Normal'],p.inputs['Normal'])

# Snapshot the finished development setup before any visual test.
bpy.ops.file.pack_all();s.frame_set(430)
out=ROOT/'scenes/work/production_cinematic_v005.blend';assert not out.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print(json.dumps({'saved':str(out),'shared_tree_polygons':len(data.polygons),'tree_instances':count,'puddles':60,'rendered_frames':0}))
