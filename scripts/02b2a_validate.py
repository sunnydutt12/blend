"""Stage review, protected-state checks, daylight, silhouette candidate audit."""
import bpy,runpy,json,math,hashlib,resource
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import numpy as np
ROOT=Path(__file__).resolve().parents[1];H=runpy.run_path(str(ROOT/'scripts/02b2a_common.py'));C=H['C'];OUT=H['OUT']
V=runpy.run_path(str(ROOT/'scripts/02a_revision_validate.py'))
def checks():
    s=bpy.context.scene;cp=H['read']('stage_02b_2a_checkpoint.json');inv=H['INVENTORY'];anchors={}
    for e in inv['landmarks']:
        if not e['existing_base_anchor_xyz_m']:continue
        key=e['id'].replace('-','_');o=bpy.data.objects.get('S02B2A_'+key+'_Anchor');anchors[key]=bool(o and max(abs(o.location[i]-e['existing_base_anchor_xyz_m'][i]) for i in range(3))<.0001)
    missing=[im.filepath for im in bpy.data.images if im.users and im.source=='FILE' and not im.packed_file and not Path(bpy.path.abspath(im.filepath)).is_file()]
    p=[m for m in bpy.data.materials if m.name.startswith('S02B2A_') and m.users and m.use_nodes]
    wet=next(n for n in bpy.data.materials['S02B1_Asphalt_Dry'].node_tree.nodes if n.type=='VALUE' and n.label.startswith('WETNESS')).outputs[0].default_value
    d=dict(protected_geometry_unchanged=H['protected'](s)==cp['protected_geometry'],protected_materials_unchanged=H['material_digest'](s)==cp['protected_materials'],seven_reference_cameras_unchanged=H['R']['camera_state'](s)==cp['cameras'],neutral_lighting_unchanged=H['R']['lighting'](s)==cp['lighting'],landmark_anchors_unchanged=all(anchors.values()),source_scene_unchanged=hashlib.sha256((ROOT/cp['source']).read_bytes()).hexdigest()==cp['source_sha256'],six_lanes=sum(o.get('lane_count',0) for o in s.objects)==6,four_divider_rows=sum(o.name.startswith('S02A_') and 'LaneSeparator_' in o.name for o in s.objects)==4,asphalt_dry=wet==0,all_architectural_emission_off=all(next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value==0 for m in p),only_original_sun_in_production=all(o.name=='S02A_Daylight_Sun' for o in s.objects if o.type=='LIGHT'),no_animation_physics=not any(o.animation_data or o.rigid_body for o in s.objects),no_missing_dependencies=not missing,no_temporary_QA_scenes=not any('S02B2A_Internal' in sc.name or 'S02B2A_Daylight' in sc.name for sc in bpy.data.scenes))
    assert all(d.values()),d
    return dict(checks=d,anchors=anchors,missing_dependencies=missing)
def cameras():
    col=C['collection']('S02B2A_Review_Cameras');t=json.loads((ROOT/'scripts/scene_config_stage_02b_2a.json').read_text())['construction'];x,y=t['center_xy_m'];h=t['height_m'];a=C['R']['apartments'][0];ax,ay,_=a['base_xyz_m'];ah=a['size_xyz_m'][2];cx,cy,_=C['R']['commercial'][0]['base_xyz_m'];wx,wy,_=C['R']['commercial'][1]['base_xyz_m'];px,py=C['R']['pavilion']['center_xy_m']
    specs=[('construction_full',(x+220,y-340,170),(x,y,h*.60),45),('construction_exposed',(x+95,y-140,120),(x,y,110),60),('construction_crane',(x+90,y-120,h+55),(x-12,y,h+23),48),('apartment_facade',(ax-48,ay-47,24),(ax-8,ay,15),37),('balcony_window',(ax-22,ay-7,12),(ax-12,ay-2,11),48),('apartment_rooftop',(ax+40,ay-50,58),(ax,ay,ah),48),('commercial_facade',(cx+45,cy-40,20),(cx+8,cy,10),38),('commercial_shopfront',(cx+23,cy-8,3.5),(cx+12,cy,2),48),('glass_landmark',(wx+90,wy+65,38),(wx+8,wy,21),42),('additional_pavilion',(px+30,py-40,24),(px,py,6),42),('additional_water_tank',(18,-705,37),(-25,-640,19),50)]
    for key,pos,target,lens in specs:
        if not bpy.data.objects.get('S02B2A_DETAIL_'+key):C['camera']('S02B2A_DETAIL_'+key,pos,target,col,lens)
    return specs

def references():
    s=bpy.context.scene;state=H['render_state'](s);rows=[]
    for key,name in H['REFS']:rows.append(C['render'](s,bpy.data.objects[name],OUT/f'ref_{key}.png'))
    H['restore'](s,state);H['write']('stage_02b_2a_reference_renders.json',rows);print('Seven reference views rendered')

def details(start=0,end=11):
    s=bpy.context.scene;state=H['render_state'](s);specs=cameras();rows=[]
    for key,*_ in specs[start:end]:
        if key in ('commercial_shopfront','additional_pavilion'):
            temp=bpy.data.scenes.new('S02B2A_Isolated_Asset_Detail');temp.render.engine=s.render.engine;temp.view_settings.view_transform=s.view_settings.view_transform;temp.world=s.world
            for name in ['S02B2A_LM_C02' if key=='commercial_shopfront' else 'S02B2A_LM_S01','S02A_Lighting','S02B2A_Review_Cameras']:temp.collection.children.link(bpy.data.collections[name])
            row=C['render'](temp,bpy.data.objects['S02B2A_DETAIL_'+key],OUT/f'detail_{key}.png',1280,720,32);row['isolated_asset']=True;rows.append(row);bpy.data.scenes.remove(temp)
        else:rows.append(C['render'](s,bpy.data.objects['S02B2A_DETAIL_'+key],OUT/f'detail_{key}.png',1280,720,32))
    H['restore'](s,state);path=H['DOC']/'stage_02b_2a_detail_renders.json';d=json.loads(path.read_text()) if path.exists() else [];d=[r for r in d if r['camera'] not in {r['camera'] for r in rows}]+rows;H['write'](path.name,d);print('Detail views',start,end,'rendered')

def daylight():
    s=bpy.context.scene;tmp=bpy.data.scenes.new('S02B2A_Daylight');tmp.render.engine=s.render.engine;tmp.view_settings.view_transform=s.view_settings.view_transform;tmp.eevee.use_raytracing=True
    for col in s.collection.children:
        if col.name!='S02A_Lighting':tmp.collection.children.link(col)
    tmp.world=s.world.copy();bg=next(n for n in tmp.world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs['Strength'].default_value=.18
    col=bpy.data.collections.new('S02B2A_TEMP');tmp.collection.children.link(col);d=bpy.data.lights.new('S02B2A_TEMP_SUN','SUN');d.energy=3;d.angle=math.radians(1.5);o=bpy.data.objects.new(d.name,d);col.objects.link(o);o.rotation_euler=(.80,-.40,-.60)
    rows=[]
    for key in ['construction_exposed','apartment_facade','glass_landmark']:
        rows.append(C['render'](tmp,bpy.data.objects['S02B2A_DETAIL_'+key],OUT/f'daylight_{key}.png',1280,720,64))
    world=tmp.world;bpy.data.batch_remove(ids={tmp,col,o,d,world});H['write']('stage_02b_2a_daylight_renders.json',dict(renders=rows,temporary=True,raytracing=True,sun_energy=3,world_strength=.18,samples=64));print('Daylight tests complete; temporary light/world/scene removed')

def comparisons():
    for key,_ in H['REFS']:
        src=4 if key=='04p' else int(key)
        tiles=[V['read_image'](ROOT/f'references/{src}.png',960,540),V['read_image'](ROOT/f'previews/stage_02b_1r/ref_{key}.png',960,540),V['read_image'](OUT/f'ref_{key}.png',960,540)]
        canvas=np.ones((572,2880,4),np.float32);canvas[:32,:,:3]=.035;canvas[32:]=np.concatenate(tiles,axis=1)
        for i,title in enumerate([f'ORIGINAL REFERENCE {src}','STAGE 02B-1R V005','STAGE 02B-2A ARCHITECTURE']):V['text'](canvas,title,i*960+12,9,2)
        V['save_image'](OUT/f'ref_{key}_three_panel.png',canvas)

def distant_audit():
    s=bpy.context.scene;results={}
    targets=[('LM-S03', [('REF_00_Oblique_Aerial',(.384,.294)),('REF_03_Centred_Axial',(.490,.224))]),('LM-S04',[('REF_05_Opposite_Direction',(.225,.20))])]
    for id,picks in targets:
        candidates=[]
        for o in s.objects:
            if o.type!='MESH' or not o.name.startswith('S02A_') or not any(k in o.name for k in ['Towers_','Distant_']):continue
            scores=[]
            for name,target in picks:
                p=o.matrix_world@Vector((0,0,1));pts=[o.matrix_world@Vector(v) for v in o.bound_box];p=Vector((sum(v.x for v in pts)/8,sum(v.y for v in pts)/8,max(v.z for v in pts)))
                uv=world_to_camera_view(s,bpy.data.objects[name],p)
                scores.append(float(math.hypot((uv.x-target[0])*960,(1-uv.y-target[1])*540)) if uv.z>0 else 10000)
            candidates.append(dict(object=o.name,origin=list(o.location),per_view_top_residual_px=scores,mean_px=sum(scores)/len(scores)))
        results[id]=dict(picks=picks,top_candidates=sorted(candidates,key=lambda r:r['mean_px'])[:5],decision='UNRESOLVED — no candidate has verified identity, silhouette and cross-view parcel correspondence; all generic placeholders preserved. No duplicate tower introduced.')
    H['write']('stage_02b_2a_distant_mapping.json',results);return results

def finalise():
    s=bpy.context.scene;d=checks();d.update(C['metrics'](s));d['distant_mapping']=distant_audit();d['process_peak_rss_bytes']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss;d['gpu_memory_bytes']=None;d['gpu_memory_note']='Metal VRAM consumption is not exposed by the Blender Python API in this instance; no inferred measurement substituted.'
    d['reference_renders']=H['read']('stage_02b_2a_reference_renders.json');d['detail_renders']=H['read']('stage_02b_2a_detail_renders.json');d['daylight']=H['read']('stage_02b_2a_daylight_renders.json')
    s.camera=bpy.data.objects['REF_03_Centred_Axial'];s.render.resolution_x=960;s.render.resolution_y=540;s.eevee.taa_render_samples=32;s.render.filepath='//../../previews/stage_02b_2a/'
    bpy.ops.file.make_paths_relative()
    # Export each landmark collection and its complete dependency closure.
    saved_paths={im:im.filepath for im in bpy.data.images if im.source=='FILE'}
    for im in saved_paths:im.filepath=str(Path(bpy.path.abspath(im.filepath)).resolve())
    bpy.data.libraries.write(str(H['ASSET']/'landmark_assets.blend'),{bpy.data.collections['S02B2A_Architecture']},path_remap='RELATIVE_ALL',compress=True)
    for im,path in saved_paths.items():im.filepath=path
    d['scene']=H['save']();d['blend_bytes']=(ROOT/d['scene']).stat().st_size
    d['architecture_objects']=sum(o.name.startswith('S02B2A_') and o.type!='CAMERA' for o in s.objects)
    d['stage']='02B-2A';d['status']='REVIEW_CHECKPOINT';H['write']('stage_02b_2a_validation.json',d);print(json.dumps({k:d[k] for k in ['scene','objects','unique_meshes','evaluated_visible_triangles','unique_materials','blend_bytes']}));print('ALL CHECKS',all(d['checks'].values()))
