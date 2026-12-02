"""MCP-driven Stage 2A validation; renders only when render_one() is called.

Run via runpy.run_path(), then call collect_metrics(), render_one(index),
make_comparison(index), and finish(). No vehicle/weather/animation operations.
"""
import bpy
import gpu
import json
import time
import math
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/"scripts/scene_config.json").read_text())
OUT=ROOT/"previews/stage_02a"
OUT.mkdir(parents=True,exist_ok=True)
METRICS_PATH=ROOT/"documentation/stage_02a_metrics.json"


def update_metrics(key,value):
    data=json.loads(METRICS_PATH.read_text()) if METRICS_PATH.exists() else {}
    data[key]=value
    METRICS_PATH.write_text(json.dumps(data,indent=2))
    return data


def collect_metrics():
    scene=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    source_meshes={o.data for o in scene.objects if o.type=="MESH"}
    evaluated={"vertices":0,"polygons":0,"triangles":0}
    for obj in scene.objects:
        if obj.type not in {"MESH","CURVE"}:continue
        e=obj.evaluated_get(dg);mesh=e.to_mesh()
        if mesh:
            mesh.calc_loop_triangles()
            evaluated["vertices"]+=len(mesh.vertices)
            evaluated["polygons"]+=len(mesh.polygons)
            evaluated["triangles"]+=len(mesh.loop_triangles)
            e.to_mesh_clear()
    gpu_info={}
    for field in ("renderer_get","vendor_get","version_get","backend_type_get","device_type_get"):
        fn=getattr(gpu.platform,field,None)
        if fn:
            try:gpu_info[field]=fn()
            except Exception as exc:gpu_info[field]=str(exc)
    checks={
        "exactly_six_validation_cameras":sum(o.type=="CAMERA" for o in scene.objects)==6,
        "four_dashed_separator_rows":sum("LaneSeparator_" in o.name for o in scene.objects)==4,
        "two_three_lane_carriageways":sum(o.get("lane_count")==3 for o in scene.objects)==2,
        "no_animation":not any(o.animation_data for o in scene.objects),
        "only_daylight_sun":all(o.data.type=="SUN" for o in scene.objects if o.type=="LIGHT"),
        "frame_range_1_960":(scene.frame_start,scene.frame_end)==(1,960),
        "preview_960_540":(scene.render.resolution_x,scene.render.resolution_y)==(960,540),
        "topdown_exact_vertical":abs(bpy.data.objects["REF_04_Top_Down_90deg"].rotation_euler.x)<1e-8 and abs(bpy.data.objects["REF_04_Top_Down_90deg"].rotation_euler.y)<1e-8,
        "road_deck_1500m":abs(bpy.data.objects["S02A_Elevated_Deck"].dimensions.y-1500)<.01,
    }
    data={"blender":bpy.app.version_string,"gpu":gpu_info,"object_count":len(scene.objects),
          "mesh_object_count":sum(o.type=="MESH" for o in scene.objects),
          "unique_mesh_datablocks":len(source_meshes),
          "unique_source_vertices":sum(len(m.vertices) for m in source_meshes),
          "unique_source_polygons":sum(len(m.polygons) for m in source_meshes),
          "evaluated_scene_geometry":evaluated,"checks":checks,
          "render_settings":{"engine":scene.render.engine,"samples":scene.eevee.taa_render_samples,"resolution":[960,540]}}
    update_metrics("scene",data)
    print(json.dumps(data,indent=2))
    assert all(checks.values()), "Stage 2A structural validation failed"
    return data


def render_one(index):
    entry=CFG["cameras"][index]
    scene=bpy.context.scene
    scene.camera=bpy.data.objects[entry["name"]]
    scene.render.filepath=str(OUT/("ref_%02d_greybox.png"%index))
    t=time.perf_counter()
    bpy.ops.render.render(write_still=True)
    duration=time.perf_counter()-t
    data=json.loads(METRICS_PATH.read_text()) if METRICS_PATH.exists() else {}
    timings=data.get("renders",{})
    timings[entry["reference"]]={"camera":entry["name"],"seconds_wall_including_write":duration,
                                "file":scene.render.filepath,"resolution":[960,540]}
    update_metrics("renders",timings)
    print(json.dumps(timings[entry["reference"]],indent=2))
    return duration


def make_comparison(index):
    # The source reference and greybox PNG share an sRGB image buffer, sampled at
    # 960x540. Comparison is an image artifact, never a scene background plane.
    paths=[ROOT/"references"/CFG["cameras"][index]["reference"],OUT/("ref_%02d_greybox.png"%index)]
    tiles=[]
    for path in paths:
        im=bpy.data.images.load(str(path),check_existing=False)
        w,h=im.size
        buffer=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(buffer)
        buffer=buffer.reshape(h,w,4)
        yy=np.minimum((np.arange(540)+.5)*h/540,h-1).astype(int)
        xx=np.minimum((np.arange(960)+.5)*w/960,w-1).astype(int)
        tiles.append(buffer[yy[:,None],xx[None,:],:])
        bpy.data.images.remove(im)
    canvas=np.concatenate(tiles,axis=1)
    im=bpy.data.images.new("S02A_Comparison_%02d"%index,width=1920,height=540,alpha=False)
    im.pixels.foreach_set(canvas.ravel())
    im.filepath_raw=str(OUT/("ref_%02d_comparison_reference_LEFT_greybox_RIGHT.png"%index))
    im.file_format="PNG";im.save()
    target=im.filepath_raw;bpy.data.images.remove(im)
    print(target)
    return target


def viewport_benchmark():
    # Measures UI redraw wall time; this is not interactive playback FPS.
    saved=[]
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                saved.append((area.spaces.active,area.spaces.active.shading.type))
                area.spaces.active.shading.type="SOLID"
                area.spaces.active.shading.color_type="MATERIAL"
    timings=[]
    try:
        for i in range(3):
            start=time.perf_counter()
            result=bpy.ops.wm.redraw_timer(type="DRAW_WIN",iterations=1)
            timings.append({"seconds":time.perf_counter()-start,"operator_result":list(result)})
        update_metrics("viewport_redraw",{"mode":"SOLID","trials":timings,
                       "meaning":"Whole-window redraw wall time, not playback FPS or material-preview benchmark"})
    except Exception as exc:
        update_metrics("viewport_redraw",{"error":str(exc),"measured_trials":timings})
    finally:
        for space,_ in saved:
            # Solid view is deliberate for the final responsive greybox workspace.
            space.shading.type="SOLID";space.shading.color_type="MATERIAL"
    print(json.dumps(timings))


def finish():
    bpy.context.scene.camera=bpy.data.objects["REF_03_Centred_Axial"]
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                space=area.spaces.active
                space.region_3d.view_perspective="CAMERA"
                space.overlay.show_overlays=False
                space.shading.type="SOLID";space.shading.color_type="MATERIAL"
    # Save to a fresh revision, preserving the requested v001 deliverable.
    folder=ROOT/"scenes/work";version=1
    while (folder/("s02a_flyover_greybox_v%03d.blend"%version)).exists():version+=1
    path=folder/("s02a_flyover_greybox_v%03d.blend"%version)
    bpy.ops.wm.save_as_mainfile(filepath=str(path))
    update_metrics("final_open_blend",str(path))
    print(str(path))
