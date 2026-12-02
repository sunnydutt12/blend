"""Read-only reference/scene audit; compatible with Blender 4.5 and Python 3.

Run with system Python for image metadata, or execute in Blender for scene data.
Prints JSON only. Never edits Blender data, saves a blend, or renders.
Visual observations below were recorded after individual image inspection.
"""
from pathlib import Path
import hashlib
import json
import struct

ROOT = Path(__file__).resolve().parents[1]
OBSERVATIONS = {
    "0.png": "Oblique flyover view; striped barriers, piers, construction tower and crane left, pylons and apartments right.",
    "1.png": "Lower axial view; three lanes each way, central twin-arm poles, commercial frontage left, apartments right.",
    "2.png": "Higher wide axial view; skyline and tree coverage, white ornamental pavilion left, pylon corridor right.",
    "3.png": "Near-centred axial view; barrier profiles, median poles, construction tower and parallel service roads.",
    "4.png": "Top-down view; two internal dashed dividers per carriageway, narrow median, pole spacing, trees, roofs and service roads.",
    "5.png": "Opposite direction; pylons and apartments left, WESTGATE commercial building right, distant elevated water tank.",
    "truck-front.png": "Yellow cab-over tipper; black grille/bumper, rectangular lamps, paired mirrors, wipers, right-hand steering; GJ 01 XX 4582.",
    "truck-back.png": "Open bed visible above shut tailgate; hinges/latches, hazard stripes, rectangular lamps, underride bar, dual rear tyres; matching plate.",
    "truck-left.png": "Two axles; ribbed bed, cab steps, tank and chassis plumbing; empty open top, no cover visible.",
    "truck-right.png": "Opposite profile; steering visible, bed ribs, tank and equipment box, rear mudguards; details require reconciliation across views.",
    "jeep-front.png": "Black short-wheelbase SUV; round lamps, five visible vertical grille openings, broad fenders, wipers, right-hand steering; blank plate.",
    "jeep-back.png": "Hardtop SUV; rear spare alloy wheel, rectangular red perimeter lamps, hinges and rear wiper area; blank plate.",
    "jeep-left.png": "One side door, exposed hinges, side step, hardtop seams, alloy wheels and rear spare; fuel flap visible aft.",
    "jeep-right.png": "Opposite profile; steering visible, one side door, hinges, fender trim, side step and spare projection.",
}


def reference_inventory():
    result = []
    for path in sorted((ROOT / "references").glob("*.png")):
        data = path.read_bytes()
        if data[:8] != b"\x89PNG\r\n\x1a\n":
            raise ValueError("Invalid PNG: " + str(path))
        width, height = struct.unpack(">II", data[16:24])
        result.append({
            "file": path.relative_to(ROOT).as_posix(),
            "width_px": width,
            "height_px": height,
            "sha256": hashlib.sha256(data).hexdigest(),
            "visual_observation": OBSERVATIONS.get(path.name, "Not reviewed"),
            "physical_scale_measured": False,
        })
    return result


def scene_snapshot():
    try:
        import bpy
    except ImportError:
        return None
    scene = bpy.context.scene
    return {
        "blender_version": bpy.app.version_string,
        "filepath": bpy.data.filepath,
        "scene": scene.name,
        "engine": scene.render.engine,
        "unit_scale": scene.unit_settings.scale_length,
        "unit_system": scene.unit_settings.system,
        "fps": scene.render.fps / scene.render.fps_base,
        "frame_range": [scene.frame_start, scene.frame_end],
        "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        "objects": [{"name": obj.name, "type": obj.type,
                     "location": list(obj.matrix_world.translation),
                     "dimensions": list(obj.dimensions)} for obj in scene.objects],
    }


if __name__ == "__main__":
    print(json.dumps({"references": reference_inventory(),
                      "scene": scene_snapshot()}, indent=2))
