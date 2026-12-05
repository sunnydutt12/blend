"""Read/evaluate a packaged Blender scene, without rendering or changing geometry.

blender -b Iskcon_Bridge_Final.blend -P scripts/validate_scene.py
Writes only documentation/validation_report.json beside the opened blend.
"""
import bpy,json,math,hashlib,itertools
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
s=bpy.context.scene;root=Path(bpy.data.filepath).resolve().parent
assert s.render.engine=='BLENDER_EEVEE_NEXT'
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1920,1080,100)
assert (s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,960,24,1)
assert s.render.filepath=='//renders/final/frame_'
assert not bpy.data.libraries and not bpy.data.cache_files
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.users)
assert not any('/Users/' in p or '/var/' in p or ':\\' in p for p in bpy.utils.blend_paths(absolute=False,packed=False,local=True))
assert not any(o.particle_systems for o in s.objects)
assert not any(n.type in {'SIMULATION_INPUT','SIMULATION_OUTPUT'} for g in bpy.data.node_groups for n in g.nodes)
cuts=[(m.frame,m.camera.name) for m in s.timeline_markers if m.camera]
assert [f for f,c in cuts]==[1,145,337,529,769]
truck=bpy.data.objects['PROD_Truck_Travel'];suv=bpy.data.objects['PROD_Thar_Travel']
wheels=[o for o in s.objects if 'radius_m' in o]
assert len(wheels)==8
assert s.objects.get('PROD_Truck_HD_Cab') and s.objects.get('PROD_Thar_HD_Bonet_upper panel')
assert abs(float(s.get('thar_wheelbase_m',0))-2.4485)<.001
rows=[]
trees=list(bpy.data.collections['PROD_Vegetation'].objects)
assert [sum(int(o['production_shot_visibility'][i]) for o in trees) for i in range(5)]==[93,148,122,113,103]
assert s.eevee.taa_render_samples==64 and s.render.use_motion_blur
assert s.view_settings.view_transform=='AgX' and s.render.image_settings.file_format=='PNG'
for name in ('Lens','Lens_Dim','S02B1_Lens','S02B1_Housing'):
    mat=bpy.data.materials[name]
    assert not mat.node_tree.animation_data
    for node in mat.node_tree.nodes:
        if node.type=='BSDF_PRINCIPLED':assert node.inputs['Emission Strength'].default_value==0
        elif node.type=='EMISSION':assert node.inputs['Strength'].default_value==0
frames=sorted(set([1,144,145,240,336,337,430,528,529,648,768,769,864,960]))
for f in frames:
    s.frame_set(f);bpy.context.view_layer.update()
    t=truck.matrix_world.translation;u=suv.matrix_world.translation
    expected_t=-300+20*(f-1)/24;expected_u=-420+(78/3.6)*(f-1)/24
    assert abs(t.y-expected_t)<.002 and abs(u.y-expected_u)<.002
    assert abs(t.x+9.4)<.001 and abs(u.x+9.4)<.001 and abs(t.z-8.03)<.001
    assert t.y-u.y>50
    max_error=0
    for w in wheels:
        start=float(w.parent['initial_y_m']);distance=w.parent.matrix_world.translation.y-start
        expected=-distance/float(w['radius_m']);actual=w.rotation_euler.x
        error=abs(expected-actual);max_error=max(error,max_error)
        assert error<.003,(w.name,error)
    shot=max(i for i,start in enumerate((1,145,337,529,769),1) if f>=start)
    assert s.camera.name.startswith(f'PROD_SH{shot:02d}')
    # The conservative vehicle half widths fit inside the 3.5m production lane.
    assert -11.15 < t.x-1.255 and t.x+1.255 < -7.65
    dg=bpy.context.evaluated_depsgraph_get();camera_pos=s.camera.evaluated_get(dg).matrix_world.translation
    expected=[not o['production_shot_visibility'][shot-1] for o in trees]
    culling_errors=sum(bool(o.evaluated_get(dg).hide_render)!=e for o,e in zip(trees,expected))
    assert culling_errors==0,(f,culling_errors)
    rows.append(dict(frame=f,camera=s.camera.name,truck_y=t.y,suv_y=u.y,gap_m=t.y-u.y,wheel_error_rad=max_error,visible_tree_instances=sum(not e for e in expected),culling_mismatches=culling_errors))

# Check actual replacement asset widths against the lane, including cab mirrors.
s.frame_set(430);bpy.context.view_layer.update()
asset_bounds={}
for label,collection in [('truck','PROD_Free_Truck'),('thar','PROD_Free_Thar')]:
    objs=bpy.data.collections[collection].objects
    points=[o.matrix_world@Vector(corner) for o in objs if o.type=='MESH' for corner in o.bound_box]
    lo=min(p.x for p in points);hi=max(p.x for p in points)
    assert lo>-11.15 and hi<-7.65,(label,lo,hi)
    asset_bounds[label]=dict(min_x=lo,max_x=hi,width_m=hi-lo)

def effect_signature(frame):
    s.frame_set(frame);dg=bpy.context.evaluated_depsgraph_get();groups={}
    for inst in dg.object_instances:
        if inst.is_instance and inst.parent and inst.parent.original.name.startswith(('PROD_Rain_','PROD_Spray_')):
            name=inst.parent.original.name;sample=groups.setdefault(name,[])
            if len(sample)<12:sample.append(tuple(round(x,5) for row in inst.matrix_world for x in row))
    assert len([k for k in groups if k.startswith('PROD_Rain_')])>=3,'Rain volumes missing'
    assert len([k for k in groups if k.startswith('PROD_Spray_')])==8,'Tyre spray systems missing'
    rows=sorted(groups.items())
    return hashlib.sha256(repr(rows).encode()).hexdigest()
a=effect_signature(220);effect_signature(864);b=effect_signature(220)
assert a==b,'Weather changed when sampled out of sequence'
report=dict(status='TECHNICAL_CHECKS_PASSED',blender=bpy.app.version_string,scene=root.name+'/'+Path(bpy.data.filepath).name,cuts=cuts,trajectory_samples=rows,vehicle_lane_bounds=asset_bounds,thar_wheelbase_m=2.4485,weather_out_of_order_hash=a,packed_used_images=sum(bool(i.packed_file) for i in bpy.data.images if i.source=='FILE' and i.users),external_libraries=0,external_simulation_caches=0,rendered_in_this_check=False,relocated_render_passed=False,windows_linux_tested=False,visual_fidelity_certified=False)
(root/'documentation').mkdir(exist_ok=True)
(root/'documentation/validation_report.json').write_text(json.dumps(report,indent=2)+'\n')
s.frame_set(430)
print(json.dumps(report))
