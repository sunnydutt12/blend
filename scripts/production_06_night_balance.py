"""Exposure and foliage corrections from actual aerial night tests."""
import bpy,bmesh,random,math,json,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];s=bpy.context.scene
sky=bpy.data.lights['PROD_Overcast_Urban_Sky'];sky.energy=180000;sky.color=(.44,.47,.5);sky.use_shadow=False
s.eevee.light_threshold=.00001
bpy.data.objects['PROD_SH05_Two_Vehicle_Aerial'].data.lens=28
source=bpy.data.objects['jacaranda_tree_LOD0']
bm=bmesh.new();bm.from_mesh(source.data)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index!=2],context='FACES')
for v in bm.verts:v.tag=False
keep=[];remove=[];rng=random.Random(4582);components=0
for start in bm.verts:
    if start.tag:continue
    stack=[start];start.tag=True;verts=[]
    while stack:
        v=stack.pop();verts.append(v)
        for edge in v.link_edges:
            q=edge.other_vert(v)
            if not q.tag:q.tag=True;stack.append(q)
    components+=1
    if rng.random()<.08:
        center=sum((v.co for v in verts),verts[0].co*0)/len(verts)
        for v in verts:v.co=center+(v.co-center)*2.4
        keep.extend(verts)
    else:remove.extend(verts)
bmesh.ops.delete(bm,geom=remove,context='VERTS')
leaf=bpy.data.meshes.new('PROD_Jacaranda_Preserved_Leaf_Clusters');bm.to_mesh(leaf);bm.free()
data=bpy.data.meshes['PROD_Jacaranda_Shared_Roadside_LOD']
bm=bmesh.new();bm.from_mesh(data)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index==2],context='FACES')
bm.from_mesh(leaf);bm.to_mesh(data);bm.free();data.update()
bpy.data.meshes.remove(leaf)
for o in bpy.data.collections['PROD_Vegetation'].objects:o.data=data
s.frame_set(72)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'scenes/work/production_cinematic_v008.blend'),compress=True)
print(json.dumps({'leaf_components_original':components,'kept_leaf_vertices':len(keep),'shared_tree_polygons':len(data.polygons),'sky_watts':sky.energy,'sky_shadows':sky.use_shadow}))
