"""Daylight review, continuity, portability, device and performance audit."""
import bpy, runpy, json, time, math, hashlib
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parents[1]
C=runpy.run_path(str(ROOT/'scripts/02b1_common.py'))
# Reuse image-buffer/font helpers only. No old-stage main/build calls.
V=runpy.run_path(str(ROOT/'scripts/02a_revision_validate.py'))
OUT=C['OUT']

def details():
    col=C['collection']('S02B1_Review_Cameras')
    if col.objects:
        for o in list(col.objects):bpy.data.objects.remove(o,do_unlink=True)
    y=-450+7*C['R']['streetlights']['spacing_m']
    specs=[('Bumper_Height',(-9.4,-220,8.65),(-9.4,-195,8.03),32),
           ('Driver_Eye',(-9.4,-220,9.53),(-9.4,-180,8.5),38),
           ('Lane_Marking',(-6.5,-216,9.2),(-7.65,-214,8.034),48),
           ('Outer_Barrier',(-9.4,-217,9.53),(-11.625,-206,8.5),44),
           ('Central_Divider',(-2.4,-211,9.53),(0,-198,8.5),42),
           ('Streetlight_Pole',(-7,y-17,12),(0,y,13),32),
           ('Lamp_Housing',(-4.5,y-2,17),(-2.3,y,17.82),55),
           ('Transmission', (-8,-105,29),(30,-21.1656,29),30),
           ('Transmission_Insulator',(20,-26,40.4),(24,-21.1656,41.7),60),
           ('Underside_Piers',(-17,-248,4),(0,-208,5),28),
           ('Concrete_Support',(-15,-236,3),(-5,-225,4),38)]
    return [C['camera']('S02B1_DETAIL_'+name,pos,target,col,lens) for name,pos,target,lens in specs]

def checks():
    s=bpy.context.scene;cp=json.loads((C['DOC']/'stage_02b_1_checkpoint.json').read_text())
    checksum=hashlib.sha256((ROOT/cp['source']).read_bytes()).hexdigest()
    cameras=[o for o in s.objects if o.type=='CAMERA' and o.name.startswith('REF_')]
    old=json.loads((C['DOC']/'stage_02b_1_baseline.json').read_text())['cameras']
    transforms={o.name:C['snapshot'](o) for o in cameras}
    unchangedpose=all(all(abs(a-b)<1e-5 for a,b in zip(e[k],transforms[e['name']][k])) for e in old for k in ['position','rotation'])
    matwet=bpy.data.materials['S02B1_Asphalt_Dry'];wet=next(n for n in matwet.node_tree.nodes if n.name=='Wetness').outputs[0].default_value
    missing=[];textures=[]
    for im in bpy.data.images:
        if im.source!='FILE' or im.name=='Render Result':continue
        path=Path(bpy.path.abspath(im.filepath))
        if not path.is_file() and not im.packed_file:missing.append(im.filepath)
        if im.name.startswith('asphalt_03'):textures.append(dict(name=im.name,path=im.filepath,packed=bool(im.packed_file),dimensions=list(im.size),exists=path.exists()))
    ds=bpy.data.objects['S02A_Elevated_Deck'].dimensions
    checks=dict(checkpoint_sha256_unchanged=checksum==cp['sha256'],six_lanes=sum(o.get('lane_count',0) for o in s.objects)==6,
                four_primary_divider_rows=sum('S02A_' in o.name and 'LaneSeparator_' in o.name for o in s.objects)==4,
                seven_reference_cameras=len(cameras)==7,camera_poses_unchanged=unchangedpose,
                deck_1500_by_23_7=abs(ds.y-1500)<.001 and abs(ds.x-23.7)<.001,
                wetness_disabled=wet==0,no_object_animation=not any(o.animation_data for o in s.objects),
                no_rigid_body=not any(o.rigid_body for o in s.objects),
                streetlights_off=not any(o.type=='LIGHT' and o.data.type!='SUN' for o in s.objects),
                missing_images_absent=not missing,
                proxies_disabled=all(o.hide_render and o.hide_viewport for o in bpy.data.collections['S02B1_Collision_Proxies'].objects))
    # Geometry continuity: primary and continuation top elevations exactly equal.
    tops={o.name:round(max((o.matrix_world@Vector(p)).z for p in o.bound_box),6) for o in s.objects if o.name.endswith('ThreeLanes') or (o.name.startswith('S02B1_') and '_Asphalt_' in o.name)}
    checks['continuous_asphalt_top_8_03']=all(abs(z-8.03)<1e-5 for z in tops.values())
    endpoints=[]
    for cam in cameras:
        rows=[]
        for yy in [-12000,12000]:
            points=[world_to_camera_view(s,cam,Vector((x,yy,8))) for x in [-11.85,11.85]]
            dist=(cam.location-Vector((0,yy,8))).length
            rows.append(dict(y=yy,distance_m=dist,projected_uv=[[p.x,1-p.y,p.z] for p in points],beyond_far_clip=all(p.z>cam.data.clip_end or p.z<0 for p in points)))
        endpoints.append(dict(camera=cam.name,ends=rows))
    assert all(checks.values()),checks
    return dict(checks=checks,missing_images=missing,textures=textures,road_tops=tops,cameras=list(transforms.values()),continuation_endpoints=endpoints)

def protected_geometry():
    # Read approved meshes into a temporary datablock namespace for a direct
    # comparison of every protected building/tree transform and vertex position.
    s=bpy.context.scene;current={o.name:o for o in s.objects}
    before_objects=set(bpy.data.objects);before_meshes=set(bpy.data.meshes);before_scenes=set(bpy.data.scenes)
    before_cameras=set(bpy.data.cameras);before_curves=set(bpy.data.curves);before_lights=set(bpy.data.lights);before_cols=set(bpy.data.collections);before_materials=set(bpy.data.materials);before_worlds=set(bpy.data.worlds);before_images=set(bpy.data.images)
    with bpy.data.libraries.load(str(ROOT/'scenes/milestones/s02ar_APPROVED_v009.blend'),link=False) as (src,dst):dst.scenes=['Scene']
    ref=dst.scenes[0];compared=0;differences=[]
    cols=['S02A_Landmarks','S02A_Vegetation','S02A_Ground']
    for o in ref.objects:
        original=o.name.rsplit('.',1)[0] if o.name.rsplit('.',1)[-1].isdigit() else o.name
        target=current.get(original)
        if not target:continue
        if not any(c.name.split('.')[0] in cols for c in o.users_collection):continue
        if 'ServiceRoad' in original or 'Pavement' in original:continue
        compared+=1
        # These objects are unparented. Imported scene matrix_world can be stale
        # before its dependency graph evaluates; compare stored local transforms.
        bad=max(abs(a-b) for a,b in zip([*o.location,*o.rotation_euler,*o.scale],[*target.location,*target.rotation_euler,*target.scale]))>1e-5
        if o.type=='MESH':
            bad|=len(o.data.vertices)!=len(target.data.vertices)
            if not bad:bad|=any((v.co-w.co).length>1e-5 for v,w in zip(o.data.vertices,target.data.vertices))
        if bad:differences.append(original)
    temporary=set()
    for db,old in [(bpy.data.objects,before_objects),(bpy.data.scenes,before_scenes),(bpy.data.collections,before_cols),(bpy.data.meshes,before_meshes),(bpy.data.cameras,before_cameras),(bpy.data.curves,before_curves),(bpy.data.lights,before_lights),(bpy.data.materials,before_materials),(bpy.data.worlds,before_worlds),(bpy.data.images,before_images)]:temporary.update(set(db)-old)
    bpy.data.batch_remove(ids=temporary)
    return dict(compared_objects=compared,differences=differences,method='Approved checkpoint appended temporarily; compare stored local transforms (all unparented) and all mesh vertex positions. Tolerance 0.00001m.')

def comparisons(refs):
    import numpy as np
    for key,cam,baseline in refs:
        source=4 if key=='04p' else int(key)
        tiles=[V['read_image'](ROOT/f'references/{source}.png',960,540),V['read_image'](ROOT/'previews/stage_02a_revision'/('ref_04p_perspective.png' if key=='04p' else f'ref_{key}_refined.png'),960,540),V['read_image'](OUT/f'ref_{key}.png',960,540)]
        canvas=np.ones((572,2880,4),np.float32);canvas[:32,:,:3]=.035;canvas[32:]=np.concatenate(tiles,axis=1)
        for j,title in enumerate([f'ORIGINAL REFERENCE {source}','APPROVED STAGE 02A-R V009','STAGE 02B-1 INFRASTRUCTURE']):V['text'](canvas,title,j*960+12,9,2)
        V['save_image'](OUT/f'ref_{key}_three_panel.png',canvas)

def validate():
    s=bpy.context.scene;original=s.camera
    cams=details();refs=[(f'{i:02d}',e['name'],i) for i,e in enumerate(C['BASE']['cameras'])]+[('04p','REF_04P_Top_Down_Perspective',6)]
    data=C['metrics'](s);data['geometry']=checks()
    data['protected_environment']=protected_geometry();assert not data['protected_environment']['differences']
    data['reference_renders']=[C['render'](s,bpy.data.objects[name],OUT/f'ref_{key}.png') for key,name,_ in refs]
    data['detail_renders']=[C['render'](s,cam,OUT/('detail_'+cam.name.replace('S02B1_DETAIL_','').lower()+'.png'),1280,720,32) for cam in cams]
    comparisons(refs)
    A=runpy.run_path(str(ROOT/'scripts/02a_camera_calibration.py'))
    data['historic_controls_after']=A['evaluate'](True)
    s.camera=original;s.render.resolution_x=960;s.render.resolution_y=540;s.eevee.taa_render_samples=32
    s.render.filepath='//../../previews/stage_02b_1/'
    for im in bpy.data.images:
        if im.source=='FILE':
            f=Path(bpy.path.abspath(im.filepath))
            if f.is_relative_to(ROOT) and f.exists():im.filepath='//../../'+str(f.relative_to(ROOT))
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':area.spaces.active.shading.type='SOLID';area.spaces.active.shading.color_type='MATERIAL'
    path=C['save_increment']();data['scene']=str(path.relative_to(ROOT));data['blend_bytes']=path.stat().st_size
    C['write']('stage_02b_1_validation.json',data)
    print(json.dumps({k:v for k,v in data.items() if k not in ['historic_controls_after','geometry']},indent=2))
    return data

if __name__=='__main__':validate()
