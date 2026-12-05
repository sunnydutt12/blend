"""Package the existing verified scene; no Blender operations or rendering."""
from pathlib import Path
import hashlib,json,zipfile

ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'production/Iskcon_Bridge_Final_Production'
manifest_path=P/'documentation/package_manifest.json'
m=json.loads(manifest_path.read_text())
scene=P/'Iskcon_Bridge_Final.blend'
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
validation=json.loads((P/'documentation/validation_report.json').read_text())
assert validation['relocated_render_passed'] and validation['verified_scene_sha256']==sha(scene)
r=json.loads((P/'documentation/final_animation_verification.json').read_text())
assert len(r['frames'])==960 and not r['framing_issues']
assert (P/'previews/viewport_playblast_40s.mp4').is_file()
for f in [72,240,430,648,864]:
    assert list((P/'previews').glob(f'shot*_f{f:04d}.png'))
m.update(base_git_checkpoint='501ed52',scene_sha256=sha(scene),scene_bytes=scene.stat().st_size,
 relocation_render_seconds=validation['relocation_seconds'],relocation_samples=8,
 final_verification='documentation/final_animation_verification.json',
 final_handover='documentation/FINAL_HANDOVER.md',lane='outermost left slow lane, negative-X carriageway travelling +Y',
 lane_position_corrected=False,all_960_frames_evaluated=True,
 viewport_playblast={'path':'previews/viewport_playblast_40s.mp4','resolution':[640,360],'fps':24,'frames':960,'duration_seconds':40,'method':'solid viewport / Workbench, not EEVEE'},
 topdown_lane_screenshot='previews/topdown_lane_f0864.png',
 preview_note='All five 960x540 cinematic previews regenerated from the final relocated scene at 8 samples after the foliage culling correction. Previous previews are preserved in Git checkpoint 501ed52.',
 relocation_repeated=True,relocation_note='Final modified scene copied to a separate temporary folder, opened and validated there; representative stills rendered from that relocated scene.')
for preview in m['representative_stills']:preview['samples']=8
files=[p for p in sorted(P.rglob('*')) if p.is_file() and p.name not in {'package_manifest.json','SHA256SUMS.txt'}]
assert not any(p.suffix.lower() in {'.zip','.glb','.blend1'} or '__pycache__' in p.parts for p in files)
assert sum(p.suffix=='.blend' for p in files)==1
m['files']=[{'path':str(p.relative_to(P)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in files]
manifest_path.write_text(json.dumps(m,indent=2)+'\n')
files.append(manifest_path)
(P/'SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.relative_to(P).as_posix()}\n' for p in sorted(files)))
archive=ROOT/'production/Iskcon_Bridge_Final_Production.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in sorted(P.rglob('*')):
        if p.is_file():z.write(p,str(p.relative_to(P.parent)))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert len(z.namelist())==len(files)+1
print(json.dumps({'archive':str(archive),'archive_bytes':archive.stat().st_size,'archive_sha256':sha(archive),'scene_sha256':sha(scene),'files':len(files)+1,'crc_check':'passed'},indent=2))
