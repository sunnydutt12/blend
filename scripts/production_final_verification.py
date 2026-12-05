"""Run inside the live Blender after establishing vf_state for viewport capture.

Evaluates every frame and captures a solid Workbench viewport sequence. Never
calls the scene render engine. Temporary settings are restored on completion.
"""
import bpy, json, math, time, traceback
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / 'production/Iskcon_Bridge_Final_Production'
TEMP = Path('/tmp/iskcon_final_viewport')
s = bpy.context.scene
a = next(a for a in bpy.context.screen.areas if a.type == 'VIEW_3D')
sp = a.spaces.active
saved = globals()['VIEWPORT_SAVED_STATE']
truck = bpy.data.objects['PROD_Truck_Travel']
thar = bpy.data.objects['PROD_Thar_Travel']
wheels = [o for o in s.objects if 'radius_m' in o]
trees = list(bpy.data.collections['PROD_Vegetation'].objects)
effects = [o for o in s.objects if o.name.startswith(('PROD_Rain_', 'PROD_Spray_')) and o.modifiers]
rows, issues, pops = [], [], []
previous = None
state = {'status': 'scheduled', 'completed_frames': 0}
status_path = TEMP / 'status.json'
start_time = time.perf_counter()

def write_status():
    status_path.write_text(json.dumps(state, indent=2))

def restore():
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.filepath = saved['render']
    sp.shading.type=saved['shading'];sp.shading.color_type=saved['color']
    sp.overlay.show_overlays=saved['overlay']
    sp.region_3d.view_rotation,sp.region_3d.view_location,sp.region_3d.view_distance,sp.region_3d.view_perspective=saved['view']
    for o,hidden in saved['hidden']:o.hide_set(hidden)
    s.frame_set(saved['frame'])

def inside(point):
    p=world_to_camera_view(s,s.camera,point)
    return p.z>0 and 0<=p.x<=1 and 0<=p.y<=1

def tick():
    global previous
    try:
        sp.region_3d.view_perspective='CAMERA'
        s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
        for unused in range(4):
            f=len(rows)+1
            if f>960:break
            s.frame_set(f);bpy.context.view_layer.update()
            dg=bpy.context.evaluated_depsgraph_get()
            t=truck.matrix_world.translation.copy();u=thar.matrix_world.translation.copy()
            camera=s.camera.evaluated_get(dg).matrix_world.copy()
            shot=max(i for i,cut in enumerate((1,145,337,529,769),1) if f>=cut)
            assert s.camera.name.startswith(f'PROD_SH{shot:02d}')
            assert abs(t.x+9.4)<.001 and abs(u.x+9.4)<.001
            assert abs(t.y-(-300+20*(f-1)/24))<.002
            assert abs(u.y-(-420+(78/3.6)*(f-1)/24))<.002
            assert t.y-u.y>53.39
            wheel_error=max(abs(w.rotation_euler.x+(w.parent.matrix_world.translation.y-float(w.parent['initial_y_m']))/float(w['radius_m'])) for w in wheels)
            assert wheel_error<.003
            cp=camera.translation
            culled=[not o['production_shot_visibility'][shot-1] for o in trees]
            assert all(bool(o.evaluated_get(dg).hide_render)==h for o,h in zip(trees,culled))
            assert all(not o.hide_render for o in effects if not o.name.startswith(('PROD_Rain_Shot01','PROD_Rain_Shot05')))
            visible_t=inside(t+Vector((0,0,1.3)));visible_u=inside(u+Vector((0,0,1.1)))
            if shot==1 and (visible_t or visible_u):issues.append([f,'vehicle in establishing frustum'])
            if shot in (2,3) and not visible_t:issues.append([f,'truck centre outside camera'])
            if shot==4 and not visible_u:issues.append([f,'Thar centre outside camera'])
            if shot==5 and not (visible_t and visible_u):issues.append([f,'two-vehicle shot framing'])
            step=angle=0
            if previous and previous['shot']==shot:
                step=(cp-previous['camera'].translation).length
                angle=camera.to_quaternion().rotation_difference(previous['camera'].to_quaternion()).angle
                assert step<2 and angle<.02
                for tree,old,new in zip(trees,previous['culled'],culled):
                    if old!=new:
                        pts=[world_to_camera_view(s,s.camera,tree.matrix_world@Vector(c)) for c in tree.bound_box]
                        if any(p.z>0 for p in pts) and min(p.x for p in pts)<1 and max(p.x for p in pts)>0 and min(p.y for p in pts)<1 and max(p.y for p in pts)>0:
                            pops.append({'frame':f,'tree':tree.name,'distance_m':(tree.location-cp).length,'note':'frustum-overlapping culling transition; solid viewport review required'})
            rows.append({'frame':f,'shot':shot,'truck_y':t.y,'thar_y':u.y,'gap_m':t.y-u.y,'wheel_error_rad':wheel_error,'camera_step_m':step,'camera_rotation_step_rad':angle,'truck_centre_in_frustum':visible_t,'thar_centre_in_frustum':visible_u,'visible_trees':sum(not h for h in culled)})
            previous={'shot':shot,'camera':camera,'culled':culled}
            s.render.filepath=str(TEMP/f'frame_{f:04d}.png')
            with bpy.context.temp_override(area=a,region=next(r for r in a.regions if r.type=='WINDOW')):
                bpy.ops.render.opengl(write_still=True,view_context=True)
            state.update(status='capturing',completed_frames=f,seconds=round(time.perf_counter()-start_time,2));write_status()
        if len(rows)==960:
            report={'status':'ALL_960_FRAMES_EVALUATED','base_git_checkpoint':'501ed52','scene_modified':True,'correction':'Stable per-shot foliage visibility removes moving-distance culling pops','lane_correction':False,'lane':'outermost left slow lane, negative-X carriageway travelling +Y','lane_center_x_m':-9.4,'lane_edges_x_m':[-11.15,-7.65],'truck_speed_kmh':72,'thar_speed_kmh':78,'initial_gap_m':rows[0]['gap_m'],'final_gap_m':rows[-1]['gap_m'],'framing_issues':issues,'frustum_culling_transitions':pops,'frames':rows,'viewport_capture':{'engine':'solid viewport / Workbench; bpy.ops.render.opengl','resolution':[640,360],'frames':960,'fps':24},'limitations':['Solid viewport cannot validate headlight reflections, volumetric rain appearance or final rendered fidelity.','Frustum bounds are conservative; they do not prove absence of all mesh intersections.'],'seconds':round(time.perf_counter()-start_time,2)}
            (PACKAGE/'documentation/final_animation_verification.json').write_text(json.dumps(report,indent=2)+'\n')
            state.update(status='complete',framing_issues=len(issues),frustum_culling_transitions=len(pops));write_status();restore();return None
        return .05
    except BaseException:
        state.update(status='error',traceback=traceback.format_exc());write_status();restore();return None

write_status()
bpy.app.timers.register(tick,first_interval=.5)
print('Scheduled 960-frame solid viewport verification:',status_path)
