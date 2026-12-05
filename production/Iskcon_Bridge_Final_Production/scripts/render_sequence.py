"""Portable Blender 4.5 render launcher. Never runs unless explicitly invoked.

Blender CLI: blender -b Iskcon_Bridge_Final.blend -P scripts/render_sequence.py -- --shot 1
Run only on the destination render computer, after production validation.
"""
import argparse
from pathlib import Path

SHOTS = {1: (1, 144), 2: (145, 336), 3: (337, 528), 4: (529, 768), 5: (769, 960)}


def parse_args(argv):
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('--shot', type=int, choices=SHOTS)
    group.add_argument('--frames', nargs=2, type=int, metavar=('START', 'END'))
    group.add_argument('--frame', type=int)
    group.add_argument('--all', action='store_true')
    p.add_argument('--resume', action='store_true', help='Skip valid existing PNG outputs.')
    p.add_argument('--output', default='//renders/final/')
    args = p.parse_args(argv)
    start, end = SHOTS[args.shot] if args.shot else args.frames if args.frames else (args.frame, args.frame) if args.frame is not None else (1, 960)
    if not 1 <= start <= end <= 960:
        p.error('Frame range must satisfy 1 <= START <= END <= 960.')
    return args, start, end


def valid_png(path, width, height):
    """Check header, intended dimensions and terminal chunk before resuming."""
    import struct
    if not path.is_file() or path.stat().st_size < 45:
        return False
    with path.open('rb') as f:
        header = f.read(24)
        f.seek(-12, 2)
        trailer = f.read(12)
    return (header[:8] == b'\x89PNG\r\n\x1a\n' and header[12:16] == b'IHDR'
            and struct.unpack('>II', header[16:24]) == (width, height)
            and trailer == b'\x00\x00\x00\x00IEND\xaeB`\x82')


def run(argv):
    import bpy
    args, start, end = parse_args(argv)
    if bpy.app.version[:2] != (4, 5):
        raise RuntimeError('Use Blender 4.5 LTS for the validated production project.')
    if not bpy.data.filepath:
        raise RuntimeError('Open the packaged production scene first.')
    s = bpy.context.scene
    if not s.camera:
        raise RuntimeError('No production camera is assigned.')
    cut_frames = {m.frame for m in s.timeline_markers if m.camera}
    if not {1, 145, 337, 529, 769}.issubset(cut_frames):
        raise RuntimeError('One or more required camera cuts are missing.')
    if (s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage) != (1920, 1080, 100):
        raise RuntimeError('Expected validated 1920x1080 production settings at 100%.')
    if s.render.fps != 24 or s.render.fps_base != 1:
        raise RuntimeError('Expected 24 fps.')
    output = Path(bpy.path.abspath(args.output))
    output.mkdir(parents=True, exist_ok=True)
    s.render.image_settings.file_format = 'PNG'
    s.render.use_file_extension = True
    s.render.use_overwrite = True
    # Render direct frame samples: no stateful sequential simulation dependence.
    for frame in range(start, end + 1):
        target = output / f'frame_{frame:04d}.png'
        if args.resume and valid_png(target, 1920, 1080):
            print(f'Skipping complete frame {frame}: {target}', flush=True)
            continue
        s.frame_set(frame)
        s.render.filepath = str(target)
        bpy.ops.render.render(write_still=True, scene=s.name)
        print(f'Completed frame {frame}: {target}', flush=True)


if __name__ == '__main__':
    import sys
    run(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
