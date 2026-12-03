"""Comparable endpoints and temporary linked-scene camera trials; no adoption."""
import bpy,json,math,runpy,copy,struct
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parents[1]
R=runpy.run_path(str(ROOT/'scripts/02b1r_common.py'));C=R['C']
A=runpy.run_path(str(ROOT/'scripts/02a_camera_calibration.py'))

def rms(xs):return math.sqrt(sum(x*x for x in xs)/len(xs))

def audit():
    main=bpy.context.scene;before=R['camera_state'](main);digest=R['geometry_digest'](main)
    temp=main.copy();temp.name='S02B1R_DIAGNOSTIC_ONLY'
    col=bpy.data.collections.new('S02B1R_TEMP_CAMERAS');temp.collection.children.link(col)
    original_predict=A['predict'];controls=A['CP']['views'];top=controls['4']['controls'];trials=[]
    for name in ['REF_04_Top_Down_90deg','REF_04P_Top_Down_Perspective']:
        src=bpy.data.objects[name];cam=src.copy();cam.data=src.data.copy();col.objects.link(cam)
        settings=C['snapshot'](src)
        for label,focal,scale,height in [('baseline',src.data.lens,src.data.ortho_scale,src.location.z),
             ('road_width_zoom_only',src.data.lens*1.27,src.data.ortho_scale/1.27,src.location.z),
             ('perspective_lower_height',src.data.lens,src.data.ortho_scale,190),
             ('perspective_higher_height',src.data.lens,src.data.ortho_scale,300)]:
            if src.data.type=='ORTHO' and 'height' in label:continue
            cam.data.lens=focal;cam.data.ortho_scale=scale;cam.location.z=height;temp.camera=cam
            # Update only the temporary scene's graph. Production objects stay shared/read-only.
            with bpy.context.temp_override(scene=temp,view_layer=temp.view_layers[0]):bpy.context.view_layer.update()
            def proj(x,y,z):
                p=world_to_camera_view(temp,cam,Vector((x,y,z)));return [p.x,1-p.y]
            endpoints=[]
            for kind,x,z in [('barrier_crown_centres',11.625,9),('barrier_crown_inner_edges',11.525,9),('deck_outer_edges',11.85,8)]:
                ends=[proj(xx,cam.location.y,z) for xx in [-x,x]]
                endpoints.append(dict(kind=kind,world_x=[-x,x],z_m=z,uv=ends,span_px=abs(ends[0][1]-ends[1][1])*540))
            records=[]
            for p in top:
                pred=original_predict(cam,p,'4',True)
                err=math.hypot((pred[0]-p['uv'][0])*960,(pred[1]-p['uv'][1])*540)
                records.append(dict(id=p['id'],group=p['type'],observed=p['uv'],projected=list(pred),error_px=err))
            context=[]
            for key,x,v,z in [('east_service_centre',19,.278,0),('west_service_centre',-19,.718,0),('east_apartment_frontage',35,.155,0),('west_canopy_inner',-25,.755,8)]:
                uv=proj(x,cam.location.y,z);context.append(dict(id=key,observed_v=v,estimated_uncertainty_px=15,projected_v=uv[1],error_px=abs(uv[1]-v)*540))
            traces=[]
            for o in main.objects:
                if o.name in ['S02A_East_Apartment_00','S02A_East_Apartment_01','S02A_East_Apartment_02']:
                    pts=[world_to_camera_view(temp,cam,o.matrix_world@Vector(p)) for p in o.bound_box]
                    traces.append(dict(name=o.name,bounds_uv=[min(p.x for p in pts),min(1-p.y for p in pts),max(p.x for p in pts),max(1-p.y for p in pts)]))
            trials.append(dict(source_camera=name,label=label,parameters=C['snapshot'](cam),comparable_endpoints=endpoints,
                               road_rms_px=rms([p['error_px'] for p in records if p['group']=='top_road_line']),
                               landmark_rms_px=rms([p['error_px'] for p in records if p['group']=='landmark']),context_rms_px=rms([p['error_px'] for p in context]),
                               controls=records,context=context,building_bounds=traces,
                               ground_lane_to_service_width_ratio=3.5/6,
                               streetlight_station_correspondence='Existing station IDs retained; repeated stations are uncertain. Full UV residuals recorded above.',
                               tower_parallax='Existing pylon 2 base/top controls retained. Orthographic projection cannot reproduce their perspective displacement.'))
        bpy.data.batch_remove(ids={cam,cam.data})
    bpy.data.batch_remove(ids={temp,col})
    # Across ALL six originals, evaluate a single hypothetical horizontal road-scale
    # correction analytically, without changing a mesh, a camera or a landmark.
    shared=[]
    xs={'barrier_neg':-11.625,'barrier_pos':11.625,'median':0,'lane_neg_1':-4.15,'lane_neg_2':-7.65,'lane_pos_1':4.15,'lane_pos_2':7.65}
    for factor in [1,1.05,1.27]:
        views=[]
        for key,view in controls.items():
            cam=bpy.data.objects[view['camera']];err=[]
            for control in view['controls']:
                if control['type'] not in ['road_line','top_road_line']:continue
                x=xs[control['anchor']]*factor;z=9 if control['anchor'].startswith('barrier') else (8.85 if control['anchor']=='median' else 8.04)
                if control['type']=='top_road_line':
                    aa=A['project'](cam,(x,-1000,z));bb=A['project'](cam,(x,1500,z));v=aa[1]+(control['uv'][0]-aa[0])*(bb[1]-aa[1])/(bb[0]-aa[0]+1e-12);e=abs(v-control['uv'][1])*540
                else:
                    sign=-1 if key=='5' else 1;aa=A['project'](cam,(x,cam.location.y+sign*30,z));bb=A['project'](cam,(x,cam.location.y+sign*4000,z));u=aa[0]+(control['uv'][1]-aa[1])*(bb[0]-aa[0])/(bb[1]-aa[1]+1e-12);e=abs(u-control['uv'][0])*960
                err.append(e)
            views.append(dict(reference=key,rms_px=rms(err),count=len(err)))
        shared.append(dict(hypothetical_width_factor=factor,lane_width_if_applied_m=3.5*factor,views=views,adopted=False))
    png=[];p=ROOT/'references/4.png';data=p.read_bytes();offset=8
    while offset+12<=len(data):
        n=int.from_bytes(data[offset:offset+4],'big');kind=data[offset+4:offset+8].decode();png.append(kind);offset+=n+12
    result=dict(endpoint_definition='Reference outer barrier crown centre-lines, v=.350 and .660, same observed image columns u=.2/.8, manually picked +/-3px per line; not deck edges. At 960x540 span=167.4px, combined pick uncertainty about 4.2px. Inner crown edges and outer deck edges are reported separately, never substituted.',
                source_dimensions_px=[1672,941],source_png_chunks=sorted(set(png)),crop_assessment='No calibrated original sensor frame or crop transform supplied. A uniform crop/zoom affects service roads, buildings and station spacing as well as the main road; it cannot independently repair their width ratios.',
                trials=trials,all_view_shared_width_diagnostics=shared,
                dimensionless_diagnostics=dict(source_barrier_span_px=167.4,source_lane_divider_spacing_px=[23.76,23.22],
                    source_span_in_lane_spacings=167.4/23.49,model_span_in_lane_widths=23.25/3.5,
                    source_light_station_spacing_px=[239.04,209.28,258.24],source_service_centre_span_px_estimate=237.6,
                    source_service_to_barrier_span_ratio_estimate=237.6/167.4,model_coplanar_service_to_barrier_ratio=38/23.25,
                    caveat='Source service centres are occluded estimates; poles are above the road, service surfaces below it. Ratios across different elevations require perspective correction, so coplanar values are diagnostics only. Nonuniform station picks/IDs cannot uniquely recover real spacing.'),
                finding='No demonstrated shared correction meets both road and surrounding-environment constraints. Width-only zoom trades road residual against context/footprint/parallax. Physical widening is outside accepted estimates and is not proposed for adoption.',
                proposed_changes_requiring_approval=[],future_approval_scope='Any camera pose/lens/scale or shared landmark/setback adjustment requires explicit approval; further surveyed or calibrated source information would reduce ambiguity.',
                production_cameras_before=before,production_cameras_after=R['camera_state'](main),geometry_before=digest,geometry_after=R['geometry_digest'](main),
                all_originals_used=[str(i)+'.png' for i in range(6)],historic_all_view_controls=A['evaluate'](True))
    assert result['production_cameras_before']==result['production_cameras_after'] and result['geometry_before']==result['geometry_after']
    R['write']('stage_02b_1r_camera_audit.json',result)
    print(json.dumps([dict(camera=t['source_camera'],trial=t['label'],barrier_span=t['comparable_endpoints'][0]['span_px'],road_rms=t['road_rms_px'],context_rms=t['context_rms_px']) for t in trials],indent=2))
    return result

if __name__=='__main__':audit()
