"""Measured camera/shared-anchor fitting using Blender projection utilities.

runpy.run_path(...), then capture_baseline(), fit_camera_only(), fit_shared().
No meshes are changed here. The camera-only pass precedes shared layout edits.
The optimiser is bounded finite-difference damped least squares (NumPy only).
"""
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector, Matrix, Quaternion
from pathlib import Path
import json, math, copy
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
CP=json.loads((ROOT/'documentation/camera_control_points.json').read_text())
BASE=json.loads((ROOT/'scripts/scene_config_stage_02a_baseline.json').read_text())
CFG=json.loads((ROOT/'scripts/scene_config.json').read_text())
MET=ROOT/'documentation/camera_alignment_metrics.json'
W,H=960,540


def anchor(key, refined=False):
    r=CFG['refinement'];b=BASE['landmark_parameters']['construction_tower']
    if refined:
        t=r['construction'];tx,ty=t['center_xy_m'];ht=t['height_m'];cl=t['cladding_height_m']
        cx,cy=t['crane_mast_offset_xy_m'];cz=t['crane_height_above_roof_m'];jz=t['crane_jib_height_above_roof_m'];jl,jr=t['crane_jib_x_offsets_m']
    else:
        tx,ty,_=b['base_xyz_m'];ht=b['height_m'];cl=b['cladding_height_m'];cx=cy=0;cz=25;jz=21;jl=-31;jr=37
    points={'tower_top':(tx,ty,ht),'tower_base':(tx,ty,0),'tower_clad_top':(tx,ty,cl),
            'crane_mast_top':(tx+cx,ty+cy,ht+cz),
            'crane_jib_left':(tx+jl,ty,ht+jz),'crane_jib_right':(tx+jr,ty,ht+jz)}
    px,py=r['pavilion']['center_xy_m'] if refined else (-35,-30)
    points['pavilion_roof']=(px,py,11.5)
    points['water_tank']=(*r['water_tank']['center_xy_m'],28) if refined else (-25,-640,28)
    apartment=r['apartments'][0] if refined else {'base_xyz_m':[45,-120,0],'size_xyz_m':[30,39,35]}
    ax,ay,az=apartment['base_xyz_m'];sx,sy,sz=apartment['size_xyz_m']
    points['apartment_roof']=(ax+sx/2,ay-sy/2,az+sz)
    com=r['commercial'][0] if refined else {'base_xyz_m':[-48,-165,0],'size_xyz_m':[25,36,19]}
    x,y,z=com['base_xyz_m'];a,d,h=com['size_xyz_m']
    points['commercial_roof_left']=(x-a/2,y-d/2,z+h)
    points['commercial_roof_right']=(x+a/2,y-d/2,z+h)
    west=r['commercial'][1] if refined else {'base_xyz_m':[-70,-150,0],'size_xyz_m':[36,30,36]}
    x,y,z=west['base_xyz_m'];a,d,h=west['size_xyz_m']
    # Camera 5 looks toward -Y: world negative X appears at image right.
    points['westgate_roof_left']=(x+a/2,y+d/2,z+h)
    points['westgate_roof_right']=(x-a/2,y+d/2,z+h)
    apt=r['apartments'][9] if refined else {'base_xyz_m':[45,-120,0],'size_xyz_m':[30,39,35]}
    x,y,z=apt['base_xyz_m'];a,d,h=apt['size_xyz_m']
    points['reverse_apartment_roof']=(x+a/2,y+d/2,z+h)
    if key in points:return points[key]
    parts=key.split('_')
    if parts[0]=='pylon':
        i=int(parts[1]);p=r['pylons']
        x=p['x_m'] if refined else 30
        ys=p['y_positions_m'] if refined else [-350,-170,10,190,370,550,730,910]
        return (x,ys[i],p['height_m'] if refined and parts[2]=='top' else (55 if parts[2]=='top' else 0))
    if parts[0]=='light':
        i=int(parts[1]);l=r['streetlights']
        y=l['first_y_m']+i*l['spacing_m'] if refined else -434+i*32
        span=l['arm_half_span_m'] if refined else 3.3
        x={'left':-span,'right':span,'center':0}[parts[2]]
        return (x,y,8+(l['arm_tip_height_m'] if refined else 10))
    raise KeyError(key)


def project(cam, xyz):
    p=world_to_camera_view(bpy.context.scene,cam,Vector(xyz))
    return np.array([p.x,1-p.y],dtype=float)


def predict(cam, control, view, refined=False):
    kind=control['type'];uv=control['uv'];sign=-1 if view=='5' else 1
    if kind=='vanishing':return project(cam,(0,cam.location.y+sign*1e7,8))
    if kind=='landmark':
        xyz=anchor(control['anchor'],refined)
        if view=='5' and control['anchor'].startswith('light_'):
            xyz=(-xyz[0],xyz[1],xyz[2])
        return project(cam,xyz)
    xs={'barrier_neg':-11.625,'barrier_pos':11.625,'median':0,
        'lane_neg_1':-4.15,'lane_neg_2':-7.65,'lane_pos_1':4.15,'lane_pos_2':7.65}
    key=control['anchor'];x=xs[key];z=9 if key.startswith('barrier') else (8.85 if key=='median' else 8.04)
    if kind=='top_road_line':
        a=project(cam,(x,-1000,z));b=project(cam,(x,1500,z))
        v=a[1]+(uv[0]-a[0])*(b[1]-a[1])/(b[0]-a[0]+1e-12)
        return np.array([uv[0],v])
    a=project(cam,(x,cam.location.y+sign*30,z));b=project(cam,(x,cam.location.y+sign*4000,z))
    u=a[0]+(uv[1]-a[1])*(b[0]-a[0])/(b[1]-a[1]+1e-12)
    return np.array([u,uv[1]])


def snapshot(cam):
    return {'name':cam.name,'position':list(cam.location),'rotation_euler':list(cam.rotation_euler),
            'lens_mm':cam.data.lens,'shift_x':cam.data.shift_x,'shift_y':cam.data.shift_y,
            'type':cam.data.type,'ortho_scale':cam.data.ortho_scale}


def evaluate(refined=False):
    views={};all_errors=[]
    for key,view in CP['views'].items():
        cam=bpy.data.objects[view['camera']];records=[];errors=[];groups={}
        for c in view['controls']:
            pred=predict(cam,c,key,refined);delta=pred-np.array(c['uv'])
            px=delta*np.array([W,H]);e=float(np.linalg.norm(px));errors.append(e);all_errors.append(e)
            groups.setdefault(c['type'],[]).append(e)
            in_front=True
            if c['type']=='landmark':
                local=cam.matrix_world.inverted()@Vector(anchor(c['anchor'],refined));in_front=local.z<0
            records.append({'id':c['id'],'type':c['type'],'observed_uv':c['uv'],'in_front_of_camera':bool(in_front),
                            'projected_uv':pred.tolist(),'error_preview_px':e,
                            'uncertainty_preview_px':c['uncertainty_preview_px']})
        views[key]={'camera':snapshot(cam),'count':len(errors),'rms_preview_px':float(np.sqrt(np.mean(np.square(errors)))),
                    'median_preview_px':float(np.median(errors)),
                    'by_type_rms_px':{k:float(np.sqrt(np.mean(np.square(v)))) for k,v in groups.items()},'controls':records}
    return {'rms_preview_px':float(np.sqrt(np.mean(np.square(all_errors)))),
            'mean_preview_px':float(np.mean(all_errors)),'control_count':len(all_errors),'views':views}


def capture_baseline():
    assert Path(bpy.data.filepath).name=='s02a_flyover_greybox_v005.blend', 'Open the requested v005 baseline first'
    data={'baseline_scene':CFG['refinement']['baseline_scene'],'normalisation':'top-left u,v; pixel errors at 960x540',
          'method':'world_to_camera_view; line controls compare intersection at observed image row/column; bounded robust finite-difference least squares',
          'caveats':CP['metrics_caveat'],'baseline':evaluate(False)}
    MET.write_text(json.dumps(data,indent=2));print('Baseline RMS:',data['baseline']['rms_preview_px'])


def solve(fun,p,lo,hi,steps,iterations=60):
    p=np.clip(np.array(p,float),lo,hi);lo=np.array(lo);hi=np.array(hi);steps=np.array(steps)
    damping=.003
    for _ in range(iterations):
        residual=fun(p)
        if not np.all(np.isfinite(residual)):break
        # Huber weights operate on scalar normalised residual components.
        weights=np.sqrt(np.minimum(1,.025/(np.abs(residual)+1e-9)))
        jac=np.column_stack([(fun(np.minimum(hi,p+np.eye(len(p))[j]*steps[j]))-residual)/steps[j] for j in range(len(p))])
        j=jac*weights[:,None];r=residual*weights
        scale=np.maximum(np.sum(j*j,axis=0),1e-8)
        try:delta=np.linalg.solve(j.T@j+damping*np.diag(scale),-j.T@r)
        except np.linalg.LinAlgError:break
        candidate=np.clip(p+delta,lo,hi)
        objective=lambda a:float(np.sum(np.where(np.abs(a)<.025,a*a,.05*np.abs(a)-.000625)))
        if objective(fun(candidate))<objective(residual):
            movement=np.max(np.abs(candidate-p)/(steps+1e-10));p=candidate;damping=max(1e-7,damping/2)
            if movement<.05:break
        else:damping=min(1e7,damping*5)
    fun(p)
    return p


def fit_one(key,refined=False):
    view=CP['views'][str(key)];cam=bpy.data.objects[view['camera']]
    if str(key)=='4':
        initial=[cam.location.x,cam.location.y,cam.data.ortho_scale]
        def apply(p):
            cam.matrix_world=Matrix.LocRotScale(Vector((p[0],p[1],150)),Quaternion((0,0,1),-math.pi/2),Vector((1,1,1)))
            cam.data.ortho_scale=p[2]
        low=[-5,-150,110];high=[5,150,180];steps=[.01,.02,.02]
        scales=[5,20,50]
    else:
        direction=cam.rotation_euler.to_quaternion()@Vector((0,0,-1));sign=-1 if str(key)=='5' else 1
        yaw=math.atan2(direction.x,direction.y*sign);pitch=math.asin(-direction.z)
        initial=[*cam.location,yaw,pitch,0,cam.data.lens,cam.data.shift_x,cam.data.shift_y]
        low=[-75,-425,12,-.4,.015,-.02,20,-.12,-.18]
        high=[75,220,100,.4,.48,.02,85,.12,.18]
        if str(key)=='5':
            low[1]=-120;high[1]=-70
            low[3]=-.04;high[3]=.04;low[7]=-.03;high[7]=.03
        if str(key)=='3':
            # Keep centred road symmetry; a small fixed principal-point offset
            # accounts for the observed vanishing point at u=.49.
            for idx,val in ((0,0),(3,0),(5,0),(7,.01)):
                low[idx]=val;high[idx]=val
            low[2]=19.5;high[2]=40
            low[4]=.04;high[4]=.17;low[8]=-.06;high[8]=.06
        steps=[.02,.05,.02,.0001,.0001,.0001,.03,.00005,.00005]
        scales=[60,400,50,.3,.3,.02,50,.10,.12]
        def apply(p):
            x,y,z,yaw,pitch,roll,lens,sx,sy=p
            direction=Vector((math.sin(yaw)*math.cos(pitch),sign*math.cos(yaw)*math.cos(pitch),-math.sin(pitch)))
            rotation=direction.to_track_quat('-Z','Y')@Quaternion((0,0,1),roll)
            cam.matrix_world=Matrix.LocRotScale(Vector((x,y,z)),rotation,Vector((1,1,1)))
            cam.data.lens=lens;cam.data.shift_x=sx;cam.data.shift_y=sy
    initial=np.array(initial)
    def residual(p):
        apply(p)
        values=[]
        for c in view['controls']:
            d=predict(cam,c,str(key),refined)-np.array(c['uv'])
            # Same units in both dimensions at 16:9. Weights reflect association confidence.
            values.extend(d*np.array([1,H/W])*math.sqrt(c['weight']))
        values.extend(.001*(p-initial)/np.array(scales))
        return np.array(values)
    solve(residual,initial,low,high,steps,CFG['refinement']['calibration']['max_iterations'])
    return snapshot(cam)


def save_camera_config():
    for entry in CFG['cameras']:
        if entry['name'] not in bpy.data.objects:continue
        snap=snapshot(bpy.data.objects[entry['name']])
        entry.update(position=snap['position'],rotation_euler=snap['rotation_euler'],
                     lens_mm=snap['lens_mm'],shift_x=snap['shift_x'],shift_y=snap['shift_y'])
        if snap['type']=='ORTHO':entry['ortho_scale']=snap['ortho_scale']
    (ROOT/'scripts/scene_config.json').write_text(json.dumps(CFG,indent=2)+'\n')


def fit_camera_only():
    data=json.loads(MET.read_text())
    for key in ('0','1','2','3','4','5'):fit_one(key,False)
    data['camera_only']=evaluate(False)
    MET.write_text(json.dumps(data,indent=2));save_camera_config()
    print('Camera-only RMS:',data['camera_only']['rms_preview_px'])


def fit_shared():
    r=CFG['refinement'];t=r['construction'];pv=r['pavilion'];py=r['pylons'];l=r['streetlights']
    origin_pylons=list(py['y_positions_m'])
    def getp():return [*t['center_xy_m'],t['height_m'],t['cladding_height_m']/t['height_m'],
                      t['crane_height_above_roof_m'],*t['crane_jib_x_offsets_m'],*pv['center_xy_m'],py['x_m'],0,
                      py['height_m'],l['pole_height_m'],l['spacing_m'],l['first_y_m'],l['arm_half_span_m']]
    initial=np.array(getp(),float)
    low=[-150,100,65,.40,15,-60,5,-39,-130,24,-70,42,8,30,-450,2.5]
    high=[-35,750,145,.70,35,-25,32,-28,100,30,70,65,12,38,-415,4]
    steps=[.05,.10,.05,.001,.05,.05,.05,.03,.05,.03,.05,.05,.02,.01,.03,.01]
    scales=[80,500,80,.3,20,40,30,60,200,35,140,25,4,8,35,1.5]
    def apply(p):
        t['center_xy_m']=list(p[:2]);t['height_m']=float(p[2]);t['cladding_height_m']=float(p[2]*p[3])
        t['crane_height_above_roof_m']=float(p[4]);t['crane_jib_height_above_roof_m']=float(p[4]-4)
        t['crane_jib_x_offsets_m']=list(p[5:7]);pv['center_xy_m']=list(p[7:9])
        py['x_m']=float(p[9]);py['y_positions_m']=[float(y+p[10]) for y in origin_pylons];py['height_m']=float(p[11])
        l['pole_height_m']=float(p[12]);l['arm_tip_height_m']=float(p[12]);l['arm_root_height_m']=float(p[12]-.65)
        l['spacing_m']=float(p[13]);l['first_y_m']=float(p[14]);l['arm_half_span_m']=float(p[15])
    for iteration in range(CFG['refinement']['calibration']['geometry_iterations']):
        for key in ('0','1','2','3','4','5'):fit_one(key,True)
        def residual(p):
            apply(p);values=[]
            for key,v in CP['views'].items():
                cam=bpy.data.objects[v['camera']]
                for c in v['controls']:
                    if c['type']=='landmark':values.extend((predict(cam,c,key,True)-np.array(c['uv']))*np.array([1,H/W])*math.sqrt(c['weight']))
            values.extend(.002*(p-initial)/np.array(scales))
            return np.array(values)
        initial=solve(residual,initial,low,high,steps,40)
        print('Shared iteration',iteration+1,'RMS',evaluate(True)['rms_preview_px'])
    for key in ('0','1','2','3','4','5'):fit_one(key,True)
    data=json.loads(MET.read_text());data['refined']=evaluate(True)
    data['improvement_percent']=100*(1-data['refined']['rms_preview_px']/data['baseline']['rms_preview_px'])
    data['manual_control_uncertainty']='Approximately 3-12 preview pixels; correspondence uncertainty can be larger. No held-out ground truth.'
    MET.write_text(json.dumps(data,indent=2));save_camera_config()
    print('Final measured RMS',data['refined']['rms_preview_px'],'improvement',data['improvement_percent'])


def reassociate_repeated_features(reassign=True):
    """Select actual repeat instances; never relocate geometry for a camera.

    Initial station guesses are uncertain. Preserve observed image coordinates,
    record the selected world-instance indices, then re-evaluate the same revised
    control set in both the stored baseline cameras and the refined cameras.
    """
    for key,v in CP['views'].items():
        if not reassign:continue
        if key=='4':continue
        cam=bpy.data.objects[v['camera']]
        for family in ('light','pylon'):
            groups={}
            for c in v['controls']:
                if c.get('anchor','').startswith(family+'_'):
                    groups.setdefault(c['anchor'].split('_')[1],[]).append(c)
            used=set()
            for old,controls in groups.items():
                candidates=[]
                for idx in (range(45) if family=='light' else range(8)):
                    if idx in used:continue
                    errors=[]
                    for c in controls:
                        candidate=copy.deepcopy(c);candidate['anchor']=f'{family}_{idx}_'+c['anchor'].split('_')[2]
                        xyz=anchor(candidate['anchor'],True)
                        local=cam.matrix_world.inverted()@Vector(xyz)
                        if local.z>=-1:errors.append(1e5);continue
                        errors.append(float(np.linalg.norm((predict(cam,candidate,key,True)-np.array(c['uv']))*np.array([W,H]))))
                    candidates.append((sum(errors)/len(errors),idx))
                _,chosen=min(candidates);used.add(chosen)
                for c in controls:
                    c.setdefault('original_station_guess',c['anchor'])
                    c['anchor']=f'{family}_{chosen}_'+c['anchor'].split('_')[2]
                    c['association_method']='closest jointly projected repeat instance after camera-only and shared-anchor fit; uncertain, not independently verified'
    (ROOT/'documentation/camera_control_points.json').write_text(json.dumps(CP,indent=2)+'\n')
    data=json.loads(MET.read_text());saved={k:snapshot(bpy.data.objects[v['camera']]) for k,v in CP['views'].items()}
    data.setdefault('initial_station_guess_baseline',copy.deepcopy(data['baseline']))
    for key,v in CP['views'].items():
        cam=bpy.data.objects[v['camera']];s=data['baseline']['views'][key]['camera']
        cam.location=s['position'];cam.rotation_euler=s['rotation_euler'];cam.data.lens=s['lens_mm'];cam.data.shift_x=s['shift_x'];cam.data.shift_y=s['shift_y'];cam.data.ortho_scale=s['ortho_scale']
    bpy.context.view_layer.update()
    data['baseline']=evaluate(False)
    for key,v in CP['views'].items():
        cam=bpy.data.objects[v['camera']];s=saved[key]
        cam.location=s['position'];cam.rotation_euler=s['rotation_euler'];cam.data.lens=s['lens_mm'];cam.data.shift_x=s['shift_x'];cam.data.shift_y=s['shift_y'];cam.data.ortho_scale=s['ortho_scale']
    bpy.context.view_layer.update()
    data['association_change']='Repeated feature station IDs revised after initial fit; baseline and final are evaluated on the same final correspondence set. Initial station-guess baseline retained separately.'
    MET.write_text(json.dumps(data,indent=2))
    print('Re-associated repeated features and recalculated baseline.')


def fit_residential_and_frontage():
    """One shared residential-zone translation and one shared frontage mass fit.

    Uses all associated reference views together; no camera-specific geometry.
    Roof-corner identities remain provisional and are reported as such.
    """
    r=CFG['refinement'];apt=r['apartments'][0];com=r['commercial'][0]
    apt_original=copy.deepcopy(r['apartments']);com_original=copy.deepcopy(com)
    initial=[apt['base_xyz_m'][0],apt['base_xyz_m'][1],apt['size_xyz_m'][2],
             com['base_xyz_m'][0],com['base_xyz_m'][1],com['size_xyz_m'][2]]
    def apply(p):
        dx=p[0]-apt_original[0]['base_xyz_m'][0];dy=p[1]-apt_original[0]['base_xyz_m'][1];dh=p[2]-apt_original[0]['size_xyz_m'][2]
        for e,old in zip(r['apartments'],apt_original):
            e['base_xyz_m']=[old['base_xyz_m'][0]+dx,old['base_xyz_m'][1]+dy,0]
            e['size_xyz_m'][2]=old['size_xyz_m'][2]+dh
            e['wing'][4]=max(12,old['wing'][4]+dh)
        com['base_xyz_m']=[float(p[3]),float(p[4]),0];com['size_xyz_m'][2]=float(p[5])
    def residual(p):
        apply(p);values=[]
        for key,v in CP['views'].items():
            for c in v['controls']:
                if c.get('anchor','') in ('apartment_roof','commercial_roof_left','commercial_roof_right'):
                    values.extend((predict(bpy.data.objects[v['camera']],c,key,True)-np.array(c['uv']))*np.array([1,H/W]))
        values.extend(.003*(np.array(p)-initial)/np.array([70,180,25,70,150,15]))
        return np.array(values)
    solve(residual,initial,[45,-150,22,-120,-150,12],[120,100,48,-55,0,24],[.03,.05,.02,.03,.05,.02],60)
    save_camera_config();print('Shared residential/frontage fitted:',apt['base_xyz_m'],apt['size_xyz_m'],com['base_xyz_m'])


def phase_visibility_check():
    """Small longitudinal camera-only search to keep unmatched near lamps out.

    All fixtures stay in one shared grid. No per-camera object hiding is used.
    """
    choices={}
    for key in ('0','1','2','3','5'):
        view=CP['views'][key];cam=bpy.data.objects[view['camera']]
        controls=[c for c in view['controls'] if c.get('anchor','').startswith('light_')]
        if not controls:continue
        chosen={int(c['anchor'].split('_')[1]) for c in controls};main_v=sum(c['uv'][1] for c in controls)/len(controls)
        start_y=cam.location.y;original=cam.matrix_world.copy();candidates=[]
        for dy in np.linspace(-15,15,61):
            if key=='5' and start_y+dy>-65:continue
            mat=original.copy();mat.translation.y=start_y+dy;cam.matrix_world=mat
            errs=[]
            for c in view['controls']:
                errs.append(float(np.linalg.norm((predict(cam,c,key,True)-np.array(c['uv']))*np.array([W,H]))))
            penalty=0
            for idx in range(44):
                if idx in chosen:continue
                xyz=anchor(f'light_{idx}_center',True);local=cam.matrix_world.inverted()@Vector(xyz)
                if local.z>=-1:continue
                u,v=project(cam,xyz)
                left=anchor(f'light_{idx}_left',True);right=anchor(f'light_{idx}_right',True)
                span=abs(project(cam,left)[0]-project(cam,right)[0])
                observed_span=abs(controls[0]['uv'][0]-controls[-1]['uv'][0])
                if .04<u<.96 and -.05<v<1.1 and (v>main_v+.13 or span>observed_span*1.6):penalty+=120
            candidates.append((float(np.mean(np.square(np.minimum(errs,150))))+penalty*penalty,dy))
        _,dy=min(candidates);mat=original.copy();mat.translation.y=start_y+dy;cam.matrix_world=mat;choices[key]=float(dy)
    save_camera_config();data=json.loads(MET.read_text());data['camera_only_foreground_phase_adjustments_m']=choices;MET.write_text(json.dumps(data,indent=2))
    print('Camera phase visibility adjustments:',choices)


def final_metrics():
    data=json.loads(MET.read_text());data['refined']=evaluate(True)
    baseline=data['baseline'];final=data['refined'];stable_before=[];stable_after=[];roads_before=[];roads_after=[]
    for key,b in baseline['views'].items():
        after={c['id']:c for c in final['views'][key]['controls']}
        for c in b['controls']:
            if c['type'] in ('road_line','top_road_line','vanishing'):
                roads_before.append(c['error_preview_px']);roads_after.append(after[c['id']]['error_preview_px'])
            u,v=c['projected_uv']
            if c.get('in_front_of_camera',True) and 0<=u<=1 and 0<=v<=1:
                stable_before.append(c['error_preview_px']);stable_after.append(after[c['id']]['error_preview_px'])
    rms=lambda x:float(np.sqrt(np.mean(np.square(x))))
    data['stable_baseline_in_frame_subset']={'selection':'Fixed set of controls whose BASELINE projections are in front of the camera and within the image; same IDs evaluated after refinement. Includes uncertain associations. No independent test set.',
        'count':len(stable_before),'baseline_rms_px':rms(stable_before),'refined_rms_px':rms(stable_after),'improvement_percent':100*(1-rms(stable_after)/rms(stable_before))}
    data['road_constraints']={'baseline_rms_px':rms(roads_before),'refined_rms_px':rms(roads_after),'improvement_percent':100*(1-rms(roads_after)/rms(roads_before)),'note':'Correlated line observations, not independent point matches'}
    data['improvement_percent']=100*(1-final['rms_preview_px']/baseline['rms_preview_px'])
    MET.write_text(json.dumps(data,indent=2));save_camera_config();print(json.dumps(data['stable_baseline_in_frame_subset']));print(json.dumps(data['road_constraints']))
