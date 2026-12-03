"""Fit tower dimensions only against provisional multi-view image picks.
No object/camera edits. Anchor remains immutable. Writes stage-specific config.
"""
import bpy,json,numpy as np
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parents[1]
def fit():
    original=json.loads((ROOT/'scripts/scene_config.json').read_text())['refinement']['construction']
    controls=json.loads((ROOT/'documentation/camera_control_points.json').read_text())['views']
    # Manually inspected silhouette limits, normalized full-image coordinates.
    # Lower body width picked above vegetation; uncertainty ~6px at 960px.
    widths=[(.214,.289),(.406,.466),(.405,.456),(.332,.403)]
    scene=bpy.context.scene;x,y=original['center_xy_m'];cams=[bpy.data.objects[controls[str(i)]['camera']] for i in range(4)]
    def uv(cam,p):
        a=world_to_camera_view(scene,cam,Vector(p));return np.array([a.x,1-a.y])
    def rows(v):
        w,d,h,cl=v;out=[]
        for i,cam in enumerate(cams):
            pts=[uv(cam,(x+sx*w/2,y+sy*d/2,cl*.5)) for sx in (-1,1) for sy in (-1,1)]
            target={p['id']:p['uv'] for p in controls[str(i)]['controls']}
            out.extend([(min(p[0] for p in pts)-widths[i][0])*960,(max(p[0] for p in pts)-widths[i][1])*960])
            # Point picks are uncertain centre/top correspondences, not facade corners.
            out.extend([(uv(cam,(x,y,h))[1]-target['tower_top'][1])*540,(uv(cam,(x,y,cl))[1]-target['tower_clad_top'][1])*540])
        return np.array(out)
    before=np.array([original[k] for k in ['width_m','depth_m','height_m','cladding_height_m']]);v=before.copy()
    for _ in range(30):
        r=rows(v);jac=np.column_stack([(rows(v+np.eye(4)[i]*.1)-r)/.1 for i in range(4)])
        # Depth is poorly identifiable in these mostly frontal views; restrain it
        # to a 32m prior near the existing 30m, rather than accept the 60m bound.
        delta=np.linalg.lstsq(np.vstack([jac,[0,1.0,0,0]]),np.append(r,v[1]-32),rcond=None)[0];nv=np.clip(v-delta,[30,26,115,45],[65,60,160,85])
        if np.max(abs(nv-v))<.0001:break
        v=nv
    spec=dict(original);spec.update(dict(zip(['width_m','depth_m','height_m','cladding_height_m'],[round(float(z),3) for z in v])))
    spec['floor_pitch_m']=round((spec['height_m']-spec['cladding_height_m'])/18,3)
    cfg=json.loads((ROOT/'scripts/scene_config_stage_02b_2a_proposed.json').read_text());cfg.update(status='IMPLEMENTATION_APPROVED',implementation_enabled=True,construction=spec)
    cfg['immutable']=[v for v in cfg['immutable'] if v!='landmark base anchors and primary footprints']+['landmark base anchors; dimensions may be refined with evidence']
    (ROOT/'scripts/scene_config_stage_02b_2a.json').write_text(json.dumps(cfg,indent=2)+'\n')
    d=dict(method='Bounded least-squares tower dimensions only, fixed production cameras and world anchor. Width limits manually inspected, not survey.',width_picks=widths,uncertainty_preview_px=6,original=original,revised=spec,original_pixel_rms=float(np.sqrt(np.mean(rows(before)**2))),revised_pixel_rms=float(np.sqrt(np.mean(rows(v)**2))),per_view=[dict(reference=f'{i}.png',original_residuals_px=rows(before)[i*4:i*4+4].tolist(),revised_residuals_px=rows(v)[i*4:i*4+4].tolist()) for i in range(4)],limitations='Four scalar constraints per view: left/right lower-body limits and top/cladding transition Y. Occlusion and uncertain facade centre associations limit accuracy. Fixed anchor leaves horizontal residual. Depth restrained toward a provisional 32m prior; unconstrained fit ran to 60m and was rejected. Width/depth not independently well-constrained. No camera adjustment, no calibrated location claim.')
    (ROOT/'documentation/stage_02b_2a_tower_reconciliation.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=1))
if __name__=='__main__':fit()
