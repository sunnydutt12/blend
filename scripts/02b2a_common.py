"""Stage 02B-2A helpers. Execute inside the live Blender via MCP."""
import bpy, json, runpy, hashlib, math, time, resource
from pathlib import Path
from types import SimpleNamespace
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
C=runpy.run_path(str(ROOT/'scripts/02b1_common.py'))
R=runpy.run_path(str(ROOT/'scripts/02b1r_common.py'))
OUT=ROOT/'previews/stage_02b_2a';OUT.mkdir(exist_ok=True)
DOC=ROOT/'documentation';ASSET=ROOT/'assets/environment/stage_02b_2a';ASSET.mkdir(parents=True,exist_ok=True)
REFS=R['REFS']
INVENTORY=json.loads((DOC/'stage_02b_2a_landmark_inventory.json').read_text())
REPLACE={o['name'] for e in INVENTORY['landmarks'] for o in e['existing_objects']}
def write(name,data):(DOC/name).write_text(json.dumps(data,indent=2)+'\n')
def read(name):return json.loads((DOC/name).read_text())
def protected(s):return R['geometry_digest'](SimpleNamespace(objects=[o for o in s.objects if o.name not in REPLACE and not o.name.startswith('S02B2A_')]))
def material_digest(s):
    rows=[]
    mats={m for o in s.objects if o.name not in REPLACE and not o.name.startswith('S02B2A_') and o.type in {'MESH','CURVE'} for m in o.data.materials if m}
    for m in sorted(mats,key=lambda m:m.name):
        nodes=[]
        if m.use_nodes:
            for n in m.node_tree.nodes:
                inputs=[]
                for i in n.inputs:
                    if hasattr(i,'default_value'):
                        v=i.default_value
                        if not isinstance(v,(str,int,float,bool)):v=list(v) if hasattr(v,'__iter__') else str(v)
                        inputs.append([i.identifier,v])
                nodes.append([n.name,n.type,n.label,inputs,getattr(getattr(n,'image',None),'filepath',None)])
        rows.append([m.name,list(m.diffuse_color),nodes,[(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in m.node_tree.links] if m.use_nodes else []])
    return hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()
def save():
    i=1
    while (ROOT/f'scenes/work/s02b2a_landmark_architecture_v{i:03d}.blend').exists():i+=1
    p=ROOT/f'scenes/work/s02b2a_landmark_architecture_v{i:03d}.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True);return str(p.relative_to(ROOT))
def restore(s,state):
    s.camera=bpy.data.objects[state['camera']];s.render.resolution_x=state['width'];s.render.resolution_y=state['height'];s.render.filepath=state['filepath'];s.eevee.taa_render_samples=state['samples']
def render_state(s):return dict(camera=s.camera.name,width=s.render.resolution_x,height=s.render.resolution_y,filepath=s.render.filepath,samples=s.eevee.taa_render_samples)
def checkpoint():
    s=bpy.context.scene
    assert Path(bpy.data.filepath).name=='s02b1r_infrastructure_v005.blend'
    d=dict(protected_geometry=protected(s),protected_materials=material_digest(s),cameras=R['camera_state'](s),lighting=R['lighting'](s),render_state=render_state(s),metrics=C['metrics'](s),source_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),source=str(Path(bpy.data.filepath).relative_to(ROOT)))
    write('stage_02b_2a_checkpoint.json',d)
    print('New working scene',save());print('Protected geometry',d['protected_geometry'])
def benchmark(label,cycle):
    s=bpy.context.scene;state=render_state(s);rows=[]
    try:
        for key,name in REFS:
            r=C['render'](s,bpy.data.objects[name],OUT/f'benchmark_{label}_{key}.png')
            rows.append(r)
    finally:restore(s,state)
    p=DOC/'stage_02b_2a_performance.json';d=json.loads(p.read_text()) if p.exists() else {'protocol':'First cycle per checkpoint is cold/cache transition; 3 warm cycles per scene, 960x540 32 samples ray tracing off. Wall seconds include PNG write. No cache flush. GPU memory unavailable through Blender API.','runs':[]}
    d['runs'].append(dict(label=label,cycle=cycle,timestamp=time.strftime('%Y-%m-%dT%H:%M:%S%z'),cold=cycle==0,renders=rows,process_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
    write('stage_02b_2a_performance.json',d);print(label,cycle,[round(r['seconds'],3) for r in rows])
