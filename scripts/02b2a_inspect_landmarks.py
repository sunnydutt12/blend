"""Read-only Blender audit for the Stage 02B-2A approval plan. Run via MCP.

Writes a JSON inspection record only; never changes datablocks, renders or saves Blender.
"""
import bpy, json, runpy, hashlib
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]

def inspect():
    s = bpy.context.scene
    dirty = bpy.data.is_dirty
    helpers = runpy.run_path(str(ROOT / 'scripts/02b1r_common.py'))
    groups = ('Construction', 'East_Apartment', 'West_Residential', 'West_Commercial',
              'WESTGATE', 'West_Adjacent', 'Pavilion', 'Distant_Water')
    rows = []
    for o in s.objects:
        if not any(o.name.startswith('S02A_' + n) for n in groups):
            continue
        pts = [o.matrix_world @ Vector(v) for v in o.bound_box]
        rows.append(dict(name=o.name, collections=[c.name for c in o.users_collection],
                         origin=list(o.location), rotation=list(o.rotation_euler), scale=list(o.scale),
                         bounds_min=[min(v[i] for v in pts) for i in range(3)],
                         bounds_max=[max(v[i] for v in pts) for i in range(3)]))
    record = dict(status='PREIMPLEMENTATION_READ_ONLY', file=bpy.data.filepath,
                  source_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
                  dirty_before=dirty, metrics=helpers['C']['metrics'](s),
                  geometry_sha256=helpers['geometry_digest'](s),
                  cameras=helpers['camera_state'](s), lighting=helpers['lighting'](s),
                  landmarks=rows,
                  references=[dict(path=f'references/{i}.png', sha256=hashlib.sha256(
                      (ROOT / f'references/{i}.png').read_bytes()).hexdigest()) for i in range(6)])
    assert bpy.data.is_dirty == dirty
    record['dirty_after'] = bpy.data.is_dirty
    path = ROOT / 'documentation/stage_02b_2a_preimplementation_audit.json'
    path.write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({k: record[k] for k in ('status', 'file', 'dirty_before', 'dirty_after', 'metrics', 'geometry_sha256')}))
    print('Inspection record:', path)

if __name__ == '__main__':
    inspect()
