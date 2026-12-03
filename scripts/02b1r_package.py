"""Export reusable current materials/assets and a fresh review revision."""
import bpy,runpy,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=runpy.run_path(str(ROOT/'scripts/02b1r_common.py'))
V=runpy.run_path(str(ROOT/'scripts/02b1r_validate.py'))

def package():
    s=bpy.context.scene;data=json.loads((R['DOC']/'stage_02b_1r_validation.json').read_text())
    folder=ROOT/'assets/environment/stage_02b_1r';folder.mkdir(parents=True,exist_ok=True)
    copies=set()
    for source,name in [('S02A_Streetlight_00','Streetlight'),('S02A_Transmission_Tower_02','Transmission_Near'),('S02A_Transmission_Tower_00','Transmission_Far'),('S02A_Hero_NegX_OuterBarrier','Outer_Barrier_2m'),('S02A_Central_Concrete_Divider','Central_Divider_2m')]:
        o=bpy.data.objects[source].copy();o.name='ASSET_S02B1R_'+name;o.location=(0,0,0)
        for m in list(o.modifiers):
            if m.type=='ARRAY':o.modifiers.remove(m)
        copies.add(o)
    materials={m for m in bpy.data.materials if m.name.startswith('S02B1_')}
    bpy.data.libraries.write(str(folder/'infrastructure_materials.blend'),copies|materials,path_remap='RELATIVE',fake_user=True,compress=True)
    bpy.data.batch_remove(ids=copies)
    s.camera=bpy.data.objects['REF_03_Centred_Axial'];s['stage']='02B-1R controlled material refinement; review pending'
    for im in bpy.data.images:
        if im.source=='FILE':
            p=Path(bpy.path.abspath(im.filepath))
            if p.exists() and p.is_relative_to(ROOT):im.filepath='//../../'+str(p.relative_to(ROOT))
    data['checks_after']=V['checks']();path=R['save']();data['scene']=str(path.relative_to(ROOT));data['blend_bytes']=path.stat().st_size
    data['production_raytracing']=s.eevee.use_raytracing
    R['write']('stage_02b_1r_work.json',dict(scene=data['scene'],status='Final Stage 02B-1R review package; approval pending'))
    R['write']('stage_02b_1r_validation.json',data);print('Final package',data['scene'],'checks',all(data['checks_after'].values()))

if __name__=='__main__':package()
