"""Equivalent viewport redraw timing. Call measure('approved', True) with
approved checkpoint open; reopen review scene and call measure('stage02b1').
Never saves either scene. UI redraw timing is not an interactive FPS guarantee.
"""
import bpy,time,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def measure(label,reset=False):
    w=bpy.context.window_manager.windows[0]
    with bpy.context.temp_override(window=w):
        for a in w.screen.areas:
            if a.type=='VIEW_3D':
                a.spaces.active.shading.type='SOLID';a.spaces.active.shading.color_type='MATERIAL'
                a.spaces.active.region_3d.view_perspective='CAMERA'
        bpy.ops.wm.redraw_timer(type='DRAW_WIN_SWAP',iterations=2)
        t=time.perf_counter();bpy.ops.wm.redraw_timer(type='DRAW_WIN_SWAP',iterations=12);dt=time.perf_counter()-t
    p=ROOT/'documentation/stage_02b_1_viewport.json'
    data={'method':'Same window REF03 CAMERA/SOLID material colours, 2 warmup redraws then 12 DRAW_WIN_SWAP iterations. Operator wall time includes overhead, not navigation FPS.','measurements':[]} if reset else json.loads(p.read_text())
    row=dict(stage=label,seconds_wall=dt,seconds_wall_per_iteration=dt/12,window=[w.width,w.height]);data['measurements'].append(row)
    p.write_text(json.dumps(data,indent=2)+'\n');print(row);return row
