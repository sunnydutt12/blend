"""Representative 48m section in a separate scene, before global application."""
import bpy, runpy, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
C=runpy.run_path(str(ROOT/'scripts/02b1_common.py'))
M=runpy.run_path(str(ROOT/'scripts/02b1_materials.py'))
I=runpy.run_path(str(ROOT/'scripts/02b1_infrastructure.py'))

def build_and_render():
    main=bpy.context.scene
    old=bpy.data.scenes.get('S02B1_Material_Test')
    if old:
        for o in list(old.objects):bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.scenes.remove(old)
    s=bpy.data.scenes.new('S02B1_Material_Test');s.world=main.world;s.render.engine=main.render.engine
    s.view_settings.view_transform=main.view_settings.view_transform
    col=bpy.data.collections.new('S02B1_Test_Section');s.collection.children.link(col)
    mats=M['all_materials']()
    C['box']('TEST_Deck',(0,0,7.5),(23.7,48,1),col,mats['concrete'])
    for sign in [-1,1]:
        C['box']('TEST_Asphalt',(sign*5.9,0,8.015),(11,48,.03),col,mats['asphalt'])
        for x in [4.15,7.65]:
            o=C['box']('TEST_Dashed_Paint',(sign*x,-22,8.034),( .12,4,.002),col,mats['paint']);C['repeat'](o,4,(0,13,0))
        o=I['barrier']('TEST_Outer_Barrier',col,mats,C['R']['barriers']['outer_profile_xz']);o.location=(sign*11.625,-24,8);C['repeat'](o,24,(0,2,0))
    o=I['barrier']('TEST_Central_Divider',col,mats,C['R']['barriers']['median_profile_xz']);o.location=(0,-24,8);C['repeat'](o,24,(0,2,0))
    o=I['streetlight']('TEST_Lamp',col,mats);o.location=(0,8,8)
    sun=bpy.data.objects['S02A_Daylight_Sun'].copy();sun.data=sun.data.copy();sun.name='TEST_Daylight';col.objects.link(sun)
    specs=[('Aerial',(-24,-34,30),(0,0,8),38),('Medium',(-8,-19,11.8),(0,9,10),38),('Bumper',(-9.4,-20,8.65),(-8.5,-7,8.04),32),('Paint',(-6.5,-22,9.2),(-7.65,-21.5,8.034),48),('Barrier',(-9.6,-16,9.4),(-11.625,-7,8.6),44),('Lamp',(-5,-2,16.5),(0,8,17.7),55)]
    records=[]
    for name,pos,target,lens in specs:
        cam=C['camera']('TEST_'+name,pos,target,col,lens)
        records.append(C['render'](s,cam,C['OUT']/f'material_test_{name.lower()}.png',1280,720,32))
    C['write']('stage_02b_1_material_test.json',dict(scene=s.name,section_m=48,rendered_before_global_application=True,renders=records,review='Inspect through MCP before calling global refinement. Dryness=0 wetness; normal geometry unchanged.'))
    print(json.dumps(records))

if __name__=='__main__':build_and_render()
