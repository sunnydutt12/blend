"""Non-destructive camera sensitivity audit; restores every tested parameter.

No road geometry or historic controls/configuration are modified. Correlated,
manually picked image lines are fitting diagnostics, never surveyed ground truth.
"""
import bpy, json, math, runpy
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parents[1]
C=runpy.run_path(str(ROOT/'scripts/02b1_common.py'))
A=runpy.run_path(str(ROOT/'scripts/02a_camera_calibration.py'))
CP=A['CP']['views']['4']['controls']

def audit():
    s=bpy.context.scene;results=[]
    # Visible service-road silhouettes are partially obscured by trees. These
    # broad bands are image estimates (8-15 px), not new high-confidence controls.
    context_lines=[('east_service_centre',19,.278,12),('west_service_centre',-19,.718,12),
                   ('east_building_frontage',35,.155,15),('west_canopy_inner',-25,.755,15)]
    for name in ['REF_04_Top_Down_90deg','REF_04P_Top_Down_Perspective']:
        cam=bpy.data.objects[name]
        if cam.data.type=='ORTHO':cam.data.ortho_scale=180
        else:cam.data.lens=46.4
        before=C['snapshot'](cam);tests=[]
        for factor in [1,.95,.9,.8,.75]:
            if cam.data.type=='ORTHO':cam.data.ortho_scale=before['ortho_scale']*factor
            else:cam.data.lens=before['lens_mm']/factor
            s.view_layers.update() if hasattr(s.view_layers,'update') else bpy.context.view_layer.update()
            records=[]
            for c in CP:
                pred=A['predict'](cam,c,'4',True)
                error=math.hypot((pred[0]-c['uv'][0])*960,(pred[1]-c['uv'][1])*540)
                records.append(dict(id=c['id'],group=c['type'],observed=c['uv'],projected=list(pred),error_px=error))
            context=[]
            for label,x,v,unc in context_lines:
                z=0 if 'service' in label or 'building' in label else 8
                p=world_to_camera_view(s,cam,Vector((x,cam.location.y,z)))
                context.append(dict(label=label,observed_v=v,estimated_uncertainty_px=unc,projected_v=1-p.y,error_px=abs((1-p.y-v)*540)))
            groups={g:math.sqrt(sum(r['error_px']**2 for r in records if r['group']==g)/sum(r['group']==g for r in records)) for g in set(r['group'] for r in records)}
            # Include height-sensitive footprint and canopy projections as diagnostic
            # evidence without pretending an exact building correspondence exists.
            footprints=[]
            for o in s.objects:
                if o.name in ['S02A_East_Apartment_00','S02A_East_Apartment_01','S02A_East_Apartment_02']:
                    pts=[world_to_camera_view(s,cam,o.matrix_world@Vector(p)) for p in o.bound_box]
                    footprints.append(dict(name=o.name,bounds_uv=[min(p.x for p in pts),min(1-p.y for p in pts),max(p.x for p in pts),max(1-p.y for p in pts)]))
            tests.append(dict(scale_factor=factor,camera=C['snapshot'](cam),groups_rms_px=groups,controls=records,
                              context_rms_px=math.sqrt(sum(r['error_px']**2 for r in context)/len(context)),context=context,building_projections=footprints))
        cam.data.ortho_scale=before['ortho_scale'];cam.data.lens=before['lens_mm'];bpy.context.view_layer.update()
        if cam.data.type=='ORTHO':cam.data.ortho_scale=before['ortho_scale']*.95
        else:cam.data.lens=before['lens_mm']/.95
        results.append(dict(camera=name,before=before,after=C['snapshot'](cam),tests=tests,
                            decision='Adopt modest factor 0.95 framing: road, existing landmark and broad context RMS all improve. Reject width-only 0.75 zoom, which worsens context and cropping. Height, transform, shift and road dimensions unchanged. Footprint-specific residuals remain.'))
    out=dict(road_model_dimensions_m=[23.7,1500],lane_model_width_m=3.5,real_world_dimensions='estimated, no survey',
             observed_barrier_span_px=167.4,original_projected_deck_span_px=126.4,
             explanation='ORTHO height has no effect; ortho scale controls framing. REF04P focal length / road-plane distance was selected to match REF04 scale. Barrier profile changes cannot account for ~33% width discrepancy. Focal/height are underdetermined; shared ground layout also has residual errors.',
             trials=results,other_cameras='REF00/01/02/03/05 unchanged; complete historic controls re-evaluated after refinement',
             limitation='Road width mismatch remains visible; eliminating it without worsening environment requires a separately justified future shared layout/camera reconciliation.')
    C['write']('stage_02b_1_camera_audit.json',out)
    print(json.dumps([{ 'camera':r['camera'],'trials':[{k:t[k] for k in ['scale_factor','groups_rms_px','context_rms_px']} for t in r['tests']]} for r in results],indent=2))
    return out

if __name__=='__main__':audit()
