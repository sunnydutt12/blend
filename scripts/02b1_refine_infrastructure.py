"""Incremental refinement of approved v009; never rebuilds buildings/vegetation.

Open the approved checkpoint, run material_test first and inspect its images,
then apply(). Applying twice is supported. No physics, animation or wetness.
All production operations run through Blender MCP. No network dependency.
"""
import bpy, runpy, json, math, random, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
C=runpy.run_path(str(ROOT/'scripts/02b1_common.py'))
M=runpy.run_path(str(ROOT/'scripts/02b1_materials.py'))
I=runpy.run_path(str(ROOT/'scripts/02b1_infrastructure.py'))

def assign(o,m):o.data.materials.clear();o.data.materials.append(m)

def replace(o,proto,bevel_width=0,array=None):
    o.data=proto.data
    for mod in list(o.modifiers):o.modifiers.remove(mod)
    if bevel_width:C['bevel'](o,bevel_width,2)
    if array:C['repeat'](o,array[0],array[1])

def apply(save=True):
    s=bpy.context.scene;deck=bpy.data.objects['S02A_Elevated_Deck']
    assert abs(deck.dimensions.x-23.7)<.001 and abs(deck.dimensions.y-1500)<.001
    assert (C['DOC']/'stage_02b_1_material_test.json').exists(),'Render and inspect material tests first'
    # Only the stage-owned additions are regenerated. Approved environment objects
    # retain their identity and placement; selected infrastructure mesh data change.
    for name in ['S02B1_Detail','S02B1_Continuation','S02B1_Collision_Proxies','S02B1_Review_Cameras']:
        col=bpy.data.collections.get(name)
        if col:
            for o in list(col.objects):bpy.data.objects.remove(o,do_unlink=True)
            bpy.data.collections.remove(col)
    detail=C['collection']('S02B1_Detail');cont=C['collection']('S02B1_Continuation');proxies=C['collection']('S02B1_Collision_Proxies')
    mats=M['all_materials']();roadcol=bpy.data.collections['S02A_Road'];infra=bpy.data.collections['S02A_Infrastructure']
    for o in list(s.objects):
        if o.type!='MESH':continue
        if 'ThreeLanes' in o.name:assign(o,mats['asphalt']);o['surface_z_m']=8.03
        elif 'ServiceRoad' in o.name:assign(o,mats['asphalt'])
        elif 'LaneSeparator_' in o.name or 'SolidEdge_' in o.name:
            assign(o,mats['paint']);o.location.z=8.033;o.data=o.data.copy()
            for v in o.data.vertices:v.co.z=.001 if v.co.z>0 else -.001
        elif o.name=='S02A_Elevated_Deck' or o.name.startswith(('S02A_Pier','S02A_Pavement')):
            assign(o,mats['concrete'])
            if o.name.startswith('S02A_Pier') and not any(m.type=='BEVEL' for m in o.modifiers):C['bevel'](o,.025,2)
    for name,profile in [('S02A_Hero_NegX_OuterBarrier',C['R']['barriers']['outer_profile_xz']),('S02A_Reverse_PosX_OuterBarrier',C['R']['barriers']['outer_profile_xz']),('S02A_Central_Concrete_Divider',C['R']['barriers']['median_profile_xz'])]:
        proto=I['barrier']('TEMP_Barrier',detail,mats,profile);replace(bpy.data.objects[name],proto,.009,(750,(0,2,0)));bpy.data.objects.remove(proto,do_unlink=True)
    proto=I['streetlight']('TEMP_Streetlight',detail,mats)
    for o in list(s.objects):
        if o.name.startswith('S02A_Streetlight_'):replace(o,proto,.007);o['switched_off']=True;o['emission_strength']=0.0
    lampmesh=proto.data;bpy.data.objects.remove(proto,do_unlink=True)
    b=I['Batch']();h=C['R']['streetlights']['pole_height_m']
    b.frustum((0,0,0),.105,.047,h,8)
    for sign in [-1,1]:b.beam((0,0,h-.65),(sign*2.5,0,h),.07);b.cube((sign*2.5,0,h),(.88,.22,.105))
    proto=b.make('TEMP_Far_Lamp',detail,[mats['metal']]);farlampmesh=proto.data;bpy.data.objects.remove(proto,do_unlink=True)
    towers={True:I['tower']('TEMP_Tower_Near',detail,mats,True),False:I['tower']('TEMP_Tower_Far',detail,mats,False)}
    for o in list(s.objects):
        if o.name.startswith('S02A_Transmission_Tower_'):
            near=-250<o.location.y<400;replace(o,towers[near]);o['detail_level']='near' if near else 'far'
        elif o.type=='CURVE' and o.name.startswith('S02A_Cable_'):
            assign(o,mats['cable']);o.data.bevel_depth=.012;o.data.bevel_resolution=1
    for o in towers.values():bpy.data.objects.remove(o,do_unlink=True)
    # Shallow joints are visual seals; the driveable surface/proxy stays continuous.
    for y in range(-300,1050,150):
        for sign in [-1,1]:C['box'](f'S02B1_Expansion_Seal_{y}_{sign}',(sign*5.9,y,8.0304),(11,.022,.0006),detail,mats['joint'])
    # Sparse maintenance patches: continuous asphalt shading, slightly modified
    # roughness/colour, no potholes or fake geometric damage.
    patch=bpy.data.materials.get('S02B1_Asphalt_Maintenance')
    if not patch:
        patch=mats['asphalt'].copy();patch.name='S02B1_Asphalt_Maintenance'
        p=next(n for n in patch.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        source=p.inputs['Base Color'].links[0].from_socket
        M['link'](patch,M['mix'](patch,.08,source,(.035,.038,.043)),p.inputs['Base Color'])
    rng=random.Random(2187)
    for idx,y in enumerate([-360,-207,18,290,530,790,970]):
        x=rng.choice([-9.4,-5.9,2.4,9.4]);w=rng.uniform(.8,1.7);l=rng.uniform(1.8,4)
        verts=[(x+dx*w,y+dy*l,8.0308) for dx,dy in [(-.5,-.5),(.4,-.48),(.52,.37),(.22,.5),(-.48,.42)]]
        C['mesh'](f'S02B1_Maintenance_Patch_{idx}',verts,[tuple(range(5))],detail,[patch])
    # Low-cost horizon continuation: same profile, lane layout and pole phase.
    # Endpoints lie beyond the 9000m camera clipping distance for longitudinal
    # views, rather than being disguised with atmospheric effects.
    for tag,a,b in [('South',-12000,-450),('North',1050,12000)]:
        mid=(a+b)/2;length=b-a
        C['box']('S02B1_'+tag+'_Deck',(0,mid,7.5),(23.7,length,1),cont,mats['concrete'])
        for sign in [-1,1]:
            C['box'](f'S02B1_{tag}_Asphalt_{sign}',(sign*5.9,mid,8.015),(11,length,.03),cont,mats['asphalt'])
            for j,x in enumerate([4.15,7.65]):
                # Original dash centres: -448 + n*13, extending without phase jump.
                first=-448+math.ceil((a+2+448)/13)*13
                o=C['box'](f'S02B1_{tag}_Dash_{sign}_{j}',(sign*x,first,8.033),(.12,4,.002),cont,mats['paint']);C['repeat'](o,int((b-2-first)//13)+1,(0,13,0))
            for x in [.48,11.23]:C['box'](f'S02B1_{tag}_Edge_{sign}_{x}',(sign*x,mid,8.033),(.1,length,.002),cont,mats['paint'])
        for idx,(x,profile) in enumerate([(-11.625,C['R']['barriers']['outer_profile_xz']),(11.625,C['R']['barriers']['outer_profile_xz']),(0,C['R']['barriers']['median_profile_xz'])]):
            # Single extruded profile for far geometry, no thousands of bevels.
            o=I['barrier'](f'S02B1_{tag}_Barrier_{idx}',cont,mats,profile,length);o.location=(x,a,8)
            for mod in list(o.modifiers):o.modifiers.remove(mod)
        spacing=C['R']['streetlights']['spacing_m'];first=-450+math.ceil((a+450)/spacing)*spacing
        for idx in range(math.ceil((b-first)/spacing)):
            yy=first+idx*spacing
            if not a<=yy<b or -450<=yy<=1050:continue
            o=bpy.data.objects.new(f'S02B1_{tag}_Streetlight_{idx:03d}',lampmesh if -1000<yy<1600 else farlampmesh);cont.objects.link(o);o.location=(0,yy,8);o['switched_off']=True
        # Supports continue at original station phase, shared mesh/arrays.
        for x in [-5,5]:
            first=-435+math.ceil((a+435)/30)*30
            for suffix,z,size in [('Shaft',3.2,(1.6,2,6.4)),('Cap',6.6,(10,2.5,.8))]:
                o=C['box'](f'S02B1_{tag}_Pier_{suffix}_{x}',(x,first,z),size,cont,mats['concrete']);C['repeat'](o,int((b-first)//30)+1,(0,30,0))
        for sign in [-1,1]:C['box'](f'S02B1_{tag}_Service_{sign}',(sign*19,mid,.015),(6,length,.05),cont,mats['asphalt'])
    # Collision proxies are intentional overlapping alternatives, disabled for
    # display/render. No rigid-body data or animation are created.
    for sign in [-1,1]:
        o=C['box'](f'S02B1_PROXY_Road_{sign}',(sign*5.9,300,7.53),(11,1500,1),proxies,mats['concrete']);o['surface_z_m']=8.03
    for x,profile in [(-11.625,C['R']['barriers']['outer_profile_xz']),(11.625,C['R']['barriers']['outer_profile_xz']),(0,C['R']['barriers']['median_profile_xz'])]:
        o=I['barrier']('S02B1_PROXY_Barrier_'+str(x),proxies,mats,profile,1500);o.location=(x,-450,8)
        for mod in list(o.modifiers):o.modifiers.remove(mod)
    for o in proxies.objects:o.hide_render=True;o.hide_viewport=True;o.display_type='WIRE';o['role']='Future collider alternative; disabled; no rigid-body simulation'
    # Apply only the measured modest framing change, from approved values, so
    # rerunning does not compound scale changes.
    bpy.data.objects['REF_04_Top_Down_90deg'].data.ortho_scale=171
    bpy.data.objects['REF_04P_Top_Down_Perspective'].data.lens=46.4/.95
    s['stage']='02B-1 infrastructure review';s['wetness']=0.0;s['driveable_surface_z_m']=8.03
    s['primary_road_bounds_y_m']=[-450,1050];s['background_continuation_y_m']=[-12000,12000]
    for o in s.objects:
        if o.type=='CAMERA':o.data.clip_end=9000
    # Original PH import was packed by MCP; keep one relative external copy.
    for im in bpy.data.images:
        if im.name.startswith('asphalt_03'):
            f=ROOT/'textures/polyhaven/asphalt_03'/Path(im.filepath).name
            if f.exists():
                im.filepath='//../../'+str(f.relative_to(ROOT))
                if im.packed_file:im.unpack(method='REMOVE')
    for im in bpy.data.images:
        if im.source=='FILE':
            f=Path(bpy.path.abspath(im.filepath))
            if f.is_relative_to(ROOT) and f.exists():im.filepath='//../../'+str(f.relative_to(ROOT))
    s['render_profiles']=json.dumps({'working_viewport':'SOLID, material colours','validation':{'samples':32,'resolution':[960,540]},'detail_review':{'samples':32,'resolution':[1280,720]},'higher_quality_still':{'samples':128,'resolution':[1920,1080],'status':'available configuration; not rendered or benchmarked'}})
    s.camera=bpy.data.objects['REF_03_Centred_Axial']
    bpy.context.view_layer.update()
    # Reusable asset library: store source datablocks, not a duplicate city.
    assetobjects=set()
    for source,name in [('S02A_Streetlight_00','Streetlight'),('S02A_Transmission_Tower_02','Transmission_Near'),('S02A_Transmission_Tower_00','Transmission_Far'),('S02A_Hero_NegX_OuterBarrier','Outer_Barrier_2m'),('S02A_Central_Concrete_Divider','Central_Divider_2m')]:
        o=bpy.data.objects[source].copy();o.name='ASSET_S02B1_'+name;o.location=(0,0,0)
        for mod in list(o.modifiers):
            if mod.type=='ARRAY':o.modifiers.remove(mod)
        assetobjects.add(o)
    assetfile=ROOT/'assets/environment/stage_02b_1/infrastructure_library.blend'
    bpy.data.libraries.write(str(assetfile),assetobjects,path_remap='RELATIVE',fake_user=True,compress=True)
    bpy.data.batch_remove(ids=assetobjects)
    config=dict(stage='02B-1 review',foundation='scenes/milestones/s02ar_APPROVED_v009.blend',
                physical_road=C['ROAD'],surface_z_m=8.03,wetness=0,continuation_y_m=[-12000,12000],
                marking=dict(width_m=.12,dash_m=4,pitch_m=13,top_z_m=8.034),
                cameras=[C['snapshot'](o) for o in s.objects if o.type=='CAMERA' and o.name.startswith('REF_')],
                execution='Open approved checkpoint; run 02b1_material_test.py and inspect; run camera audit; run apply; run validate. Does not call greybox rebuild.')
    (ROOT/'scripts/scene_config_stage_02b_1.json').write_text(json.dumps(config,indent=2)+'\n')
    if save:print('Saved',C['save_increment']())
    print('Infrastructure applied; objects',len(s.objects))
    return config

if __name__=='__main__':apply()
