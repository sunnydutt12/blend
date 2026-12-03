"""Isolated prototype daylight renders before architecture placement."""
import bpy,runpy,math,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
H=runpy.run_path(str(ROOT/'scripts/02b2a_common.py'));C=H['C'];OUT=H['OUT']
def light_scene(s,col):
    s.render.engine=bpy.context.scene.render.engine
    s.eevee.use_raytracing=True
    s.view_settings.view_transform=bpy.context.scene.view_settings.view_transform
    s.world=bpy.data.worlds.new('S02B2A_QA_Daylight_World');s.world.use_nodes=True
    bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs['Color'].default_value=(.57,.67,.82,1);bg.inputs['Strength'].default_value=.45
    d=bpy.data.lights.new('S02B2A_QA_Sun','SUN');d.energy=2.4;d.angle=math.radians(3)
    o=bpy.data.objects.new(d.name,d);col.objects.link(o);o.rotation_euler=(.65,-.5,-.45)
    return o

def run():
    G=runpy.run_path(str(ROOT/'scripts/02b2a_generate_architecture.py'));s,col=G['prototypes']();light_scene(s,col)
    cfg=json.loads((ROOT/'scripts/scene_config_stage_02b_2a.json').read_text());h=cfg['construction']['height_m']
    rows=[]
    specs=[('construction_tower',(260,-390,165),(0,0,h*.60),40,'tower'),('construction_crane',(100,-140,h+60),(0,0,h+23),55,'crane'),('apartment_facade',(254,-6,2),(250,0,.5),50,'Module_Apartment_Facade'),('balcony_window',(254,-7,3),(250,-.4,1.3),50,'Module_Balcony_Window'),('commercial_shopfront',(255,-9,3.2),(250,0,1.7),43,'Module_Commercial_Shopfront'),('glass_curtain_wall',(254,-8,3),(250,0,1.7),48,'Module_Curtain_Wall')]
    objects=[o for o in col.objects if o.type=='MESH']
    for key,pos,target,lens,filter in specs:
        for o in objects:
            o.hide_render=not (('LM_C01' in o.name) if filter=='tower' else ('LM_C01_Crane' in o.name) if filter=='crane' else filter in o.name)
        cam=C['camera']('S02B2A_QA_'+key,pos,target,col,lens)
        rows.append(C['render'](s,cam,OUT/f'internal_{key}.png',1280,720,32))
    for o in objects:o.hide_render=False
    # Export only editable mesh prototype objects with their dependency closure.
    bpy.data.libraries.write(str(H['ASSET']/'architecture_modules.blend'),set(objects),path_remap='RELATIVE_ALL',compress=True)
    H['write']('stage_02b_2a_internal_qa.json',dict(renders=rows,status='RENDERED_AWAITING_VISUAL_INSPECTION',production_lighting_untouched=True))
    world=s.world;owned=set(col.objects);data={o.data for o in owned}
    bpy.data.batch_remove(ids=owned|data|{s,col,world})
    print('Six internal assets rendered; prototype scene and lighting removed')
if __name__=='__main__':run()
