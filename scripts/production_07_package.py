"""Remove unused development data and save an embedded-resource transfer candidate.

Only run after cinematic test frames have been inspected. This does not certify
subjective visual fidelity, render frames, or claim cross-platform testing.
"""
import bpy,json,re,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT/'production/Iskcon_Bridge_Final_Production'
s=bpy.context.scene
assert bpy.data.collections.get('PROD_Vehicles') and bpy.data.collections.get('PROD_Weather')
for name in ('PROD_Truck_Asset','PROD_Cabover_Truck_Asset','PROD_Thar_Asset','S02A_Vegetation','jacaranda_tree_LOD0'):
    c=bpy.data.collections.get(name)
    if c:
        for o in list(c.all_objects):bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.collections.remove(c)
for o in list(bpy.data.objects):
    if o.type=='CAMERA' and not o.name.startswith('PROD_SH'):
        bpy.data.objects.remove(o,do_unlink=True)
    elif o.name=='S02A_Daylight_Sun':bpy.data.objects.remove(o,do_unlink=True)
# Source/review text blocks and reference backplates are not delivery dependencies.
for data in list(bpy.data.texts):bpy.data.texts.remove(data)
for camera in bpy.data.cameras:
    camera.background_images.clear()
# Add-on service settings are not render dependencies or transferable asset data.
# Preserve only the local listener defaults needed to keep this development session usable.
for key in list(s.keys()):
    if key.startswith('blendermcp_') and key not in {'blendermcp_auto_start_server','blendermcp_port','blendermcp_server_running'}:
        del s[key]
bpy.data.orphans_purge(do_recursive=True)
for c in list(bpy.data.collections):
    if not c.objects and not c.children:bpy.data.collections.remove(c)
bpy.ops.file.pack_all()
for i in bpy.data.images:
    if i.source=='FILE' and i.packed_file:
        name=re.sub(r'[^A-Za-z0-9_.-]','_',i.name)
        i.filepath='//assets/embedded/'+name
for group in (bpy.data.materials,bpy.data.images,bpy.data.meshes,bpy.data.node_groups):
    for data in group:
        if data.library_weak_reference:
            data.library_weak_reference.filepath=''
for font in bpy.data.fonts:
    if font.filepath and font.filepath!='<builtin>' and not font.packed_file:
        font.pack()
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.eevee.taa_render_samples=64;s.render.filepath='//renders/final/frame_'
s.frame_start=1;s.frame_end=960;s.render.fps=24;s.render.fps_base=1
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
s['iskcon_production_validated']=False
s['production_status']='Portable production candidate; relocated validation and visual-quality gate pending'
s['source_scene']='s02b2a_landmark_architecture_v006.blend'
s['platform_tested']='macOS / Intel AMD Metal only; no Windows or Linux test'
s.frame_set(430)
out=PACKAGE/'Iskcon_Bridge_Final.blend'
assert not out.exists(),'Do not overwrite an existing delivered package'
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
used=[i for i in bpy.data.images if i.source=='FILE' and i.users]
assert all(i.packed_file for i in used)
assert not bpy.data.libraries and not bpy.data.cache_files
print(json.dumps({'saved':str(out),'bytes':out.stat().st_size,'packed_used_images':len(used),'external_libraries':len(bpy.data.libraries),'external_caches':len(bpy.data.cache_files),'objects':len(s.objects)}))
