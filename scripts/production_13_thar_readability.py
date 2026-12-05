"""Cinematic soft reflection fill for the black Thar, after shot-four review."""
import bpy,math
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];s=bpy.context.scene
assert not bpy.app.is_job_running('RENDER')
m=bpy.data.materials['PROD_Thar_Black_Clearcoat']
p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
p.inputs['Base Color'].default_value=(.018,.022,.027,1)
ld=bpy.data.lights.new('PROD_Thar_Soft_Urban_Reflection','AREA')
ld.energy=240;ld.color=(.62,.66,.70);ld.shape='RECTANGLE';ld.size=7;ld.size_y=5;ld.use_shadow=False
ld.use_custom_distance=True;ld.cutoff_distance=28
if 'volume_factor' in ld.bl_rna.properties:ld.volume_factor=0
o=bpy.data.objects.new(ld.name,ld);bpy.data.collections['PROD_Weather'].objects.link(o)
o.parent=s.objects['PROD_Thar_Travel'];o.location=(-4,6,7)
o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
o['purpose']='Cinematic soft city-bounce approximation, travelling with the vehicle for consistent reflections'
s['thar_readability_fill']='240W soft area, 7x5m, 28m cutoff; non-diegetic cinematic reflection fill, no added road streetlights'
out=ROOT/'scenes/work/production_cinematic_v013_thar_readability.blend';assert not out.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print('Saved Thar readability correction',out)
