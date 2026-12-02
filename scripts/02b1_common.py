"""Stage 02B-1 helpers. Run only inside Blender 4.5 through Blender MCP."""
import bpy, bmesh, json, math, time, hashlib, gpu
from pathlib import Path
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'previews/stage_02b_1'
DOC=ROOT/'documentation'
BASE=json.loads((ROOT/'scripts/scene_config_stage_02ar_approved.json').read_text())
R=BASE['refinement']; ROAD=BASE['road']

def write(name,data):
    (DOC/name).write_text(json.dumps(data,indent=2)+'\n')

def snapshot(o):
    d=o.data
    return dict(name=o.name,position=list(o.location),rotation=list(o.rotation_euler),type=d.type,
                lens_mm=d.lens,ortho_scale=d.ortho_scale,shift_x=d.shift_x,shift_y=d.shift_y)

def save_increment():
    folder=ROOT/'scenes/work'; i=1
    while (folder/f's02b1_infrastructure_v{i:03d}.blend').exists(): i+=1
    p=folder/f's02b1_infrastructure_v{i:03d}.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
    return p

def collection(name,scene=None):
    col=bpy.data.collections.get(name)
    if col:return col
    col=bpy.data.collections.new(name); (scene or bpy.context.scene).collection.children.link(col)
    return col

def mesh(name,verts,faces,col,materials=(),indices=None):
    d=bpy.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update()
    bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
    o=bpy.data.objects.new(name,d);col.objects.link(o)
    for m in materials:d.materials.append(m)
    if indices:
        for p,idx in zip(d.polygons,indices):p.material_index=idx
    return o

def box(name,loc,size,col,mat):
    x,y,z=[v/2 for v in size]
    o=mesh(name,[(a*x,b*y,c*z) for a,b,c in [(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]],
           [(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)],col,[mat])
    o.location=loc;return o

def bevel(o,width=.01,segments=2):
    m=o.modifiers.new('Small manufactured edge radius','BEVEL');m.width=width;m.segments=segments
    return m

def repeat(o,count,offset):
    m=o.modifiers.new('Shared infrastructure repetition','ARRAY');m.count=count
    m.use_relative_offset=False;m.use_constant_offset=True;m.constant_offset_displace=offset
    return m

def camera(name,pos,target,col,lens=40):
    d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);col.objects.link(o);o.location=pos
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    d.lens=lens;d.clip_start=.05;d.clip_end=15000;return o

def render(scene,cam,path,width=960,height=540,samples=32):
    scene.camera=cam;scene.render.resolution_x=width;scene.render.resolution_y=height
    scene.render.resolution_percentage=100;scene.eevee.taa_render_samples=samples
    scene.render.image_settings.file_format='PNG';scene.render.filepath=str(path)
    t=time.perf_counter();bpy.ops.render.render(write_still=True,scene=scene.name)
    return dict(camera=cam.name,path=str(path.relative_to(ROOT)),seconds=time.perf_counter()-t,
                resolution=[width,height],samples=samples,engine=scene.render.engine)

def metrics(scene):
    dg=bpy.context.evaluated_depsgraph_get();tri=0;unique={o.data for o in scene.objects if o.type=='MESH'}
    for o in scene.objects:
        if o.type not in {'MESH','CURVE'} or o.hide_render:continue
        ev=o.evaluated_get(dg);m=ev.to_mesh()
        if m:m.calc_loop_triangles();tri+=len(m.loop_triangles);ev.to_mesh_clear()
    mats={m for o in scene.objects if o.type in {'MESH','CURVE'} for m in o.data.materials if m}
    images={n.image for m in mats if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image}
    return dict(objects=len(scene.objects),unique_meshes=len(unique),evaluated_visible_triangles=tri,
                unique_materials=len(mats),texture_images=len(images),
                texture_gpu_estimate_bytes=sum(i.size[0]*i.size[1]*4*(4 if i.is_float else 1)*4/3 for i in images),
                texture_cpu_float_buffer_upper_bytes=sum(i.size[0]*i.size[1]*16 for i in images),
                device=dict(renderer=gpu.platform.renderer_get(),vendor=gpu.platform.vendor_get(),backend=gpu.platform.backend_type_get()),
                engine=scene.render.engine,blender=bpy.app.version_string)

def baseline():
    s=bpy.context.scene
    assert Path(bpy.data.filepath).name=='s02ar_flyover_refined_v009.blend'
    assert len(s.objects)==4266
    data=metrics(s);data['recorded_baseline']=dict(objects=4266,unique_meshes=96,evaluated_triangles=285660)
    data['cameras']=[snapshot(o) for o in s.objects if o.type=='CAMERA' and o.name.startswith('REF_')]
    oldcam=s.camera;oldpath=s.render.filepath
    data['renders']=[render(s,bpy.data.objects[e['name']],OUT/f'baseline_{i:02d}.png') for i,e in enumerate(data['cameras'])]
    s.camera=oldcam;s.render.filepath=oldpath
    write('stage_02b_1_baseline.json',data)
    path=save_increment();print('Working copy:',path);print(json.dumps(data))
