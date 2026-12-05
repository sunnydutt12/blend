"""Prepare the production timeline in the live Blender; never render.

Run once on production_cinematic_v001.blend after the two asset imports.
Vehicle candidates remain excluded pending the cab-over truck decision.
"""
import bpy
import json
import math
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / 'production/Iskcon_Bridge_Final_Production'
s = bpy.context.scene
assert Path(bpy.data.filepath).name == 'production_cinematic_v001.blend'
assert not bpy.data.collections.get('PROD_Sequence')
c = bpy.data.collections.new('PROD_Sequence')
s.collection.children.link(c)

def empty(name, location):
    o = bpy.data.objects.new(name, None)
    c.objects.link(o)
    o.location = location
    o.empty_display_type = 'PLAIN_AXES'
    return o

def linear(o):
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR'

def path_rig(label, y0, speed):
    data = bpy.data.curves.new(label + '_EditablePath', 'CURVE')
    data.dimensions = '3D'
    data.path_duration = 960
    sp = data.splines.new('POLY')
    sp.points.add(1)
    y1 = y0 + speed * 959 / 24
    for p, y in zip(sp.points, (y0, y1)):
        p.co = (-9.4, y, 8.03, 1)
    curve = bpy.data.objects.new(label + '_EditablePath', data)
    c.objects.link(curve)
    curve.hide_render = True
    rig = empty(label + '_Travel', (0, 0, 0))
    constraint = rig.constraints.new('FOLLOW_PATH')
    constraint.name = 'Continuous distance along editable trajectory'
    constraint.target = curve
    constraint.use_fixed_location = True
    constraint.use_curve_follow = True
    constraint.forward_axis = 'FORWARD_Y'
    constraint.up_axis = 'UP_Z'
    constraint.offset_factor = 0
    constraint.keyframe_insert('offset_factor', frame=1)
    constraint.offset_factor = 1
    constraint.keyframe_insert('offset_factor', frame=960)
    linear(rig)
    rig['speed_kmh'] = speed * 3.6
    rig['initial_y_m'] = y0
    rig['wheel_rotation_contract'] = 'angle radians = -(distance travelled / wheel radius); pending vehicle integration'
    return rig

truck = path_rig('PROD_Truck', -300, 20)
suv = path_rig('PROD_Thar', -420, 78 / 3.6)

def pose(camera, frame, position, target):
    camera.location = position
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat('-Z', 'Y').to_euler()
    camera.keyframe_insert('location', frame=frame)
    camera.keyframe_insert('rotation_euler', frame=frame)

def ty(f):
    return -300 + 20 * (f-1)/24

def sy(f):
    return -420 + (78/3.6) * (f-1)/24

shots = [
    (1, 144, 'Aerial_Empty_Flyover', 35),
    (145, 336, 'Truck_Rear_Descent', 48),
    (337, 528, 'Truck_Front_Tracking', 50),
    (529, 768, 'Thar_Approach_Reveal', 60),
    (769, 960, 'Two_Vehicle_Aerial', 40),
]
for marker in list(s.timeline_markers):
    s.timeline_markers.remove(marker)
for i, (start, end, name, lens) in enumerate(shots, 1):
    data = bpy.data.cameras.new(f'PROD_SH{i:02d}_{name}')
    camera = bpy.data.objects.new(data.name, data)
    c.objects.link(camera)
    data.lens = lens
    data.clip_start = .1
    data.clip_end = 2500
    data.dof.use_dof = True
    focus = empty(data.name + '_Focus', (0, 0, 0))
    data.dof.focus_object = focus
    data.dof.aperture_fstop = 8 if i in (1,5) else 5.6
    for f in (start, end):
        t = (f - start) / (end-start)
        y = ty(f)
        if i == 1:
            pos = (-72+12*t, -45+18*t, 92-8*t)
            target = (0, 105+18*t, 8)
        elif i == 2:
            pos = (-16+3*t, y-34+10*t, 24-11*t)
            target = (-9.4, y, 9.8)
        elif i == 3:
            pos = (-14+2*t, y+23, 10.2)
            target = (-9.4, y, 9.5)
        elif i == 4:
            pos = (-17, y-14, 13.6)
            target = (-9.4, sy(f)+12, 9.2)
        else:
            mid = (y+sy(f))/2
            pos = (-56+6*t, mid-42, 41-4*t)
            target = (-9.4, mid+6, 9.4)
        pose(camera, f, pos, target)
        focus.location = target
        focus.keyframe_insert('location', frame=f)
    linear(camera)
    linear(focus)
    marker = s.timeline_markers.new(f'SHOT_{i:02d}_{name}', frame=start)
    marker.camera = camera
    if i == 1:
        s.camera = camera

s.frame_start, s.frame_end = 1, 960
s.render.fps, s.render.fps_base = 24, 1
s.render.engine = 'BLENDER_EEVEE_NEXT'
s.render.resolution_x, s.render.resolution_y = 1920, 1080
s.render.resolution_percentage = 100
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_mode = 'RGB'
s.render.image_settings.color_depth = '8'
s.render.filepath = '//renders/final/frame_'
s.render.use_file_extension = True
s.render.use_motion_blur = True
s.render.motion_blur_shutter = .5
s.eevee.taa_render_samples = 64
s.eevee.use_raytracing = True
s.eevee.use_shadows = True
s.view_settings.view_transform = 'AgX'
s.view_settings.exposure = 0
s.view_settings.gamma = 1
s['iskcon_production_validated'] = False
s['production_status'] = 'WORK IN PROGRESS: cab-over truck decision required; cameras and paths blocked; vehicles/weather not integrated'
s['cancelled_standalone_stages'] = '02B-2B, 02B-2C, 02B-2D; essential remaining work belongs in production'
s['source_checkpoint'] = 'a1ec73aa0b67e14df5db21686297e9c77de179aa'
s['source_scene'] = 's02b2a_landmark_architecture_v006.blend'
# Remove the existing daylight source; preserve the foundation in its original file.
for o in s.objects:
    if o.type == 'LIGHT':
        o.hide_render = True
        o.hide_viewport = True
for m in bpy.data.materials:
    if m.use_nodes and ('Lens' in m.name or 'Housing' in m.name):
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                n.inputs['Emission Strength'].default_value = 0
            elif n.type == 'EMISSION':
                n.inputs['Strength'].default_value = 0
w = s.world.copy() if s.world else bpy.data.worlds.new('PROD_Midnight')
w.name = 'PROD_Midnight'
s.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs['Color'].default_value = (.08,.095,.12,1)
bg.inputs['Strength'].default_value = .025

# Imported candidates are retained for inspection, never presented as final vehicles.
for name in ('PROD_Truck_Asset','PROD_Thar_Asset'):
    coll = bpy.data.collections[name]
    coll.hide_render = True
    coll.hide_viewport = True

rows = []
for f in (1,144,145,336,337,528,529,768,769,960):
    s.frame_set(f)
    bpy.context.view_layer.update()
    t = truck.matrix_world.translation
    u = suv.matrix_world.translation
    rows.append(dict(frame=f,camera=s.camera.name,truck=list(t),suv=list(u),gap_m=t.y-u.y))
assert min(r['gap_m'] for r in rows) > 50
assert len({r['camera'] for r in rows}) == 5
s.frame_set(1)
# Preserve transient downloaded resources before the asset importer clears its files.
bpy.ops.file.pack_all()
out = ROOT/'scenes/work/production_cinematic_v002.blend'
assert not out.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
report = dict(status=s['production_status'],source=s['source_checkpoint'],scene=str(out.relative_to(ROOT)),trajectory_checks=rows,truck_speed_kmh=72,suv_speed_kmh=78,rendered_frames=0,portability_validated=False)
(PACKAGE/'documentation/sequence_checkpoint.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
