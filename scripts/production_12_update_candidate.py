"""Save the reviewed free-asset scene into the portable candidate package.

Keeps the prior packaged scene as a development checkpoint. No rendering.
"""
import bpy,re,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT/'production/Iskcon_Bridge_Final_Production'
s=bpy.context.scene
assert s.objects.get('PROD_Truck_HD_Cab') and s.objects.get('PROD_Thar_HD_Bonet_upper panel')
assert not bpy.app.is_job_running('RENDER')
for other in list(bpy.data.scenes):
 if other!=s:bpy.data.scenes.remove(other)
for o in list(bpy.data.objects):
 if not o.users_scene:bpy.data.objects.remove(o,do_unlink=True)
for text in list(bpy.data.texts):bpy.data.texts.remove(text)
for cam in bpy.data.cameras:cam.background_images.clear()
bpy.data.orphans_purge(do_recursive=True)
# Blender may retain an empty library record after evaluated source meshes are
# detached. Never remove a library while any datablock still links to it.
linked=[]
for prop in bpy.data.bl_rna.properties:
 if prop.type=='COLLECTION':
  group=getattr(bpy.data,prop.identifier,None)
  if group is not None:
   linked.extend(d for d in group if isinstance(d,bpy.types.ID) and d.library)
assert not linked,[(d.name,d.library.filepath) for d in linked]
for lib in list(bpy.data.libraries):bpy.data.libraries.remove(lib)
bpy.ops.file.pack_all()
for i in bpy.data.images:
 if i.source=='FILE' and i.packed_file:i.filepath='//assets/embedded/'+re.sub(r'[^A-Za-z0-9_.-]','_',i.name)
for group in (bpy.data.materials,bpy.data.images,bpy.data.meshes,bpy.data.node_groups,bpy.data.objects,bpy.data.collections):
 for data in group:
  if data.library_weak_reference:data.library_weak_reference.filepath=''
for key in list(s.keys()):
 if key.startswith('blendermcp_') and key not in {'blendermcp_auto_start_server','blendermcp_port','blendermcp_server_running'}:del s[key]
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.eevee.taa_render_samples=64;s.render.filepath='//renders/final/frame_'
s['production_status']='Free-asset production candidate; technical validation and relocation report are separate from visual-fidelity certification'
s['iskcon_production_validated']=False
s.frame_set(430);bpy.context.view_layer.update()
out=PACKAGE/'Iskcon_Bridge_Final.blend'
backup=ROOT/'scenes/work/production_cinematic_v009_pre_free_vehicles.blend'
if out.exists() and not backup.exists():shutil.copy2(out,backup)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
assert len(bpy.data.scenes)==1 and not bpy.data.libraries and not bpy.data.cache_files
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.users)
for name in ['assets/vehicles','assets/vegetation','assets/architecture','assets/textures','assets/hdri','caches','renders/final']:(PACKAGE/name).mkdir(parents=True,exist_ok=True)
print(json.dumps({'saved':str(out),'bytes':out.stat().st_size,'objects':len(s.objects),'packed_images':sum(bool(i.packed_file) for i in bpy.data.images if i.users)}))
