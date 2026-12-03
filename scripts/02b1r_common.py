"""Stage 02B-1R shared helpers. Live Blender MCP only; no foundation rebuild."""
import bpy,json,hashlib,runpy,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
C=runpy.run_path(str(ROOT/'scripts/02b1_common.py'))
OUT=ROOT/'previews/stage_02b_1r';OUT.mkdir(parents=True,exist_ok=True)
DOC=ROOT/'documentation'
REFS=[(f'{i:02d}',c['name']) for i,c in enumerate(C['BASE']['cameras'])]+[('04p','REF_04P_Top_Down_Perspective')]

def write(name,data):(DOC/name).write_text(json.dumps(data,indent=2)+'\n')

def geometry_digest(scene):
    h=hashlib.sha256();meshes={}
    for o in sorted(scene.objects,key=lambda o:o.name):
        if o.type not in {'MESH','CURVE'}:continue
        row=[o.name,o.type,list(o.location),list(o.rotation_euler),list(o.scale),o.hide_render,o.hide_viewport]
        row.append([(m.type,[(k,getattr(m,k)) for k in ['count','width','segments'] if hasattr(m,k)]) for m in o.modifiers])
        h.update(json.dumps(row,sort_keys=True).encode())
        if o.type=='MESH':
            if o.data not in meshes:
                m=o.data;mh=hashlib.sha256();a=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',a);mh.update(a.tobytes())
                a=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',a);mh.update(a.tobytes())
                a=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('loop_total',a);mh.update(a.tobytes());meshes[m]=mh.digest()
            h.update(meshes[o.data])
        else:
            h.update(str((o.data.bevel_depth,o.data.bevel_resolution)).encode())
            for spline in o.data.splines:
                a=np.empty(len(spline.points)*4,np.float32);spline.points.foreach_get('co',a);h.update(a.tobytes())
    return h.hexdigest()

def camera_state(scene):return [C['snapshot'](bpy.data.objects[name]) for _,name in REFS]

def lighting(scene):
    bg=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
    return dict(world_color=list(bg.inputs['Color'].default_value),world_strength=bg.inputs['Strength'].default_value,
                lights=[dict(name=o.name,kind=o.data.type,energy=o.data.energy,angle=getattr(o.data,'angle',None),position=list(o.location),rotation=list(o.rotation_euler)) for o in scene.objects if o.type=='LIGHT'])

def save():
    i=1
    while (ROOT/f'scenes/work/s02b1r_infrastructure_v{i:03d}.blend').exists():i+=1
    p=ROOT/f'scenes/work/s02b1r_infrastructure_v{i:03d}.blend';bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True);return p

def baseline():
    assert Path(bpy.data.filepath).name=='s02b1_infrastructure_v005.blend'
    scene=bpy.context.scene;cam=scene.camera;d=C['metrics'](scene)
    d.update(geometry_sha256=geometry_digest(scene),cameras=camera_state(scene),lighting=lighting(scene),
             source_sha256=hashlib.sha256((ROOT/'scenes/work/s02b1_infrastructure_v005.blend').read_bytes()).hexdigest())
    d['renders']=[C['render'](scene,bpy.data.objects[name],OUT/f'baseline_{key}.png') for key,name in REFS]
    d['initial_renders']=list(d['renders'])
    scene.camera=cam;write('stage_02b_1r_baseline.json',d);print('Baseline objects',d['objects'],'geometry',d['geometry_sha256']);print('Saved new work scene',save())

if __name__=='__main__':baseline()
