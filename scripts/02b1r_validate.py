"""Neutral references, cinematic-distance material details, temporary daylight.
Temporary lights/worlds/scenes are deleted before saving the production review.
"""
import bpy,runpy,json,math,hashlib,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
R=runpy.run_path(str(ROOT/'scripts/02b1r_common.py'));C=R['C'];OUT=R['OUT']
V=runpy.run_path(str(ROOT/'scripts/02a_revision_validate.py'))

def detail_cameras():
    col=C['collection']('S02B1R_Review_Cameras')
    if col.objects:bpy.data.batch_remove(ids=set(col.objects))
    medium=C['camera']('S02B1R_Medium',(-16,-235,14),(-3,-180,8.5),col,40)
    extreme=C['camera']('S02B1R_Extreme_Asphalt',(-9.6,-218,8.23),(-9.4,-217.75,8.03),col,60)
    y=-450+7*C['R']['streetlights']['spacing_m']
    base=C['camera']('S02B1R_Streetlight_Base',(-1.4,y-3,9.0),(0,y,8.4),col,45)
    specs=[('aerial_road','REF_00_Oblique_Aerial'),('medium_road',medium.name),('driver_eye','S02B1_DETAIL_Driver_Eye'),('bumper_height','S02B1_DETAIL_Bumper_Height'),('asphalt_extreme',extreme.name),('paint_close','S02B1_DETAIL_Lane_Marking'),('outer_barrier','S02B1_DETAIL_Outer_Barrier'),('central_divider','S02B1_DETAIL_Central_Divider'),('streetlight_housing','S02B1_DETAIL_Lamp_Housing'),('transmission_tower','S02B1_DETAIL_Transmission'),('transmission_insulator','S02B1_DETAIL_Transmission_Insulator'),('underside','S02B1_DETAIL_Underside_Piers'),('concrete_support','S02B1_DETAIL_Concrete_Support')]
    return specs,base

def temporary_daylight(main,base):
    # Collections/meshes are linked read-only; the production light collection is
    # omitted from this scene. Only this scene owns the new world and test sun.
    temp=bpy.data.scenes.new('S02B1R_DIRECTIONAL_MATERIAL_VALIDATION')
    for col in main.collection.children:
        if col.name!='S02A_Lighting':temp.collection.children.link(col)
    temp.world=main.world.copy();temp.world.name='S02B1R_Temporary_Daylight'
    bg=next(n for n in temp.world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs['Color'].default_value=(.63,.70,.8,1);bg.inputs['Strength'].default_value=.18
    temp.render.engine=main.render.engine;temp.view_settings.view_transform=main.view_settings.view_transform
    temp.eevee.use_raytracing=True
    col=bpy.data.collections.new('S02B1R_TEMP_SUN');temp.collection.children.link(col)
    light=bpy.data.lights.new('S02B1R_Directional_Test_Sun','SUN');light.energy=3;light.angle=math.radians(.53)
    sun=bpy.data.objects.new(light.name,light);col.objects.link(sun);sun.rotation_euler=(math.radians(52),math.radians(-12),math.radians(-35))
    results=[]
    for key,name in [('road_barriers','S02B1_DETAIL_Driver_Eye'),('asphalt_paint','S02B1_DETAIL_Lane_Marking'),('streetlight_concrete',base.name)]:
        results.append(C['render'](temp,bpy.data.objects[name],OUT/f'daylight_{key}.png',1280,720,64))
    settings=R['lighting'](temp);settings['raytracing']=True;settings['samples']=64;settings['temporary_only']=True
    world=temp.world;bpy.data.batch_remove(ids={temp,col,sun,light,world})
    return dict(settings=settings,renders=results)

def comparison():
    for key,_ in R['REFS']:
        src=4 if key=='04p' else int(key)
        tiles=[V['read_image'](ROOT/f'references/{src}.png',960,540),V['read_image'](ROOT/f'previews/stage_02b_1/ref_{key}.png',960,540),V['read_image'](OUT/f'ref_{key}.png',960,540)]
        canvas=np.ones((572,2880,4),np.float32);canvas[:32,:,:3]=.035;canvas[32:]=np.concatenate(tiles,axis=1)
        for i,title in enumerate([f'ORIGINAL REFERENCE {src}','STAGE 02B-1 V005','STAGE 02B-1R MATERIAL REFINEMENT']):V['text'](canvas,title,i*960+12,9,2)
        V['save_image'](OUT/f'ref_{key}_three_panel.png',canvas)

def checks():
    s=bpy.context.scene;base=json.loads((R['DOC']/'stage_02b_1r_baseline.json').read_text());checkpoint=json.loads((R['DOC']/'stage_02b_1_checkpoint.json').read_text())
    m=bpy.data.materials['S02B1_Asphalt_Dry'];wet=next(n for n in m.node_tree.nodes if n.type=='VALUE' and n.label.startswith('WETNESS')).outputs[0].default_value
    missing=[im.filepath for im in bpy.data.images if im.source=='FILE' and im.users and not Path(bpy.path.abspath(im.filepath)).is_file() and not im.packed_file]
    result=dict(full_geometry_digest_unchanged=R['geometry_digest'](s)==base['geometry_sha256'],all_reference_camera_settings_unchanged=R['camera_state'](s)==base['cameras'],
                neutral_production_lighting_unchanged=R['lighting'](s)==base['lighting'],
                source_v005_sha256_unchanged=hashlib.sha256((ROOT/'scenes/work/s02b1_infrastructure_v005.blend').read_bytes()).hexdigest()==base['source_sha256'],
                approved_v009_sha256_unchanged=hashlib.sha256((ROOT/checkpoint['source']).read_bytes()).hexdigest()==checkpoint['sha256'],
                six_lanes=sum(o.get('lane_count',0) for o in s.objects)==6,four_dashed_divider_rows=sum('S02A_' in o.name and 'LaneSeparator_' in o.name for o in s.objects)==4,
                wetness_zero=wet==0,streetlights_off=all(o.data.type=='SUN' for o in s.objects if o.type=='LIGHT'),
                no_emission=all(next(n for n in bpy.data.materials[name].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value==0 for name in ['S02B1_Road_Paint','S02B1_Lens']),
                no_animation_or_physics=not any(o.animation_data or o.rigid_body for o in s.objects),missing_images_absent=not missing,
                temporary_lighting_removed=not any(s.name.startswith('S02B1R_DIRECTIONAL') for s in bpy.data.scenes))
    assert all(result.values()),result
    return result

def validate():
    s=bpy.context.scene;oldcam=s.camera;specs,base=detail_cameras()
    data=C['metrics'](s);data['checks_before']=checks()
    data['reference_renders']=[C['render'](s,bpy.data.objects[name],OUT/f'ref_{key}.png') for key,name in R['REFS']]
    data['detail_renders']=[C['render'](s,bpy.data.objects[name],OUT/f'detail_{key}.png',1280,720,32) for key,name in specs]
    data['directional_validation']=temporary_daylight(s,base)
    comparison();data['checks_after']=checks()
    s.camera=bpy.data.objects['REF_03_Centred_Axial'];s.render.resolution_x=960;s.render.resolution_y=540;s.eevee.taa_render_samples=32;s.render.filepath='//../../previews/stage_02b_1r/'
    path=R['save']();data['scene']=str(path.relative_to(ROOT));data['blend_bytes']=path.stat().st_size
    data['material_nodes']={m.name:len(m.node_tree.nodes) for m in bpy.data.materials if m.use_nodes and m.name.startswith('S02B1_')}
    R['write']('stage_02b_1r_validation.json',data)
    print('Scene',data['scene'],'triangles',data['evaluated_visible_triangles'],'textures',data['texture_images'],'checks',all(data['checks_after'].values()))
    print('Neutral render times',[round(t['seconds'],3) for t in data['reference_renders']]);return data

if __name__=='__main__':validate()
