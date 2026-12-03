"""Portable 1K Poly Haven plaster finish; no true displacement or heavy normals."""
import bpy,json,shutil,runpy,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];DIR=ROOT/'textures/polyhaven/plastered_wall_05';DIR.mkdir(parents=True,exist_ok=True)
def apply():
    images={};files=[]
    for key in ['Diffuse','Rough','Displacement']:
        dest=DIR/f'plastered_wall_05_{key}_1k.jpg'
        if not dest.exists():
            im=next(im for im in bpy.data.images if im.name.startswith('plastered_wall_05_'+key))
            if im.packed_file:dest.write_bytes(im.packed_file.data)
            else:shutil.copy2(bpy.path.abspath(im.filepath),dest)
        im=bpy.data.images.load(str(dest),check_existing=True)
        if key!='Diffuse':im.colorspace_settings.name='Non-Color'
        images[key]=im;files.append(dict(path=str(dest.relative_to(ROOT)),bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),role='Bump height only; no actual displacement' if key=='Displacement' else key))
    for m in [m for m in bpy.data.materials if m.name.startswith('S02B2A_') and any(x in m.name for x in ['Plaster_','Concrete','Slab_Edge'])]:
        if m.get('plaster_05_applied'):continue
        ns=m.node_tree.nodes;ls=m.node_tree.links;p=next(n for n in ns if n.type=='BSDF_PRINCIPLED');g=ns.new('ShaderNodeNewGeometry');v=ns.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[3].default_value=.5;ls.new(g.outputs['Position'],v.inputs[0])
        tex={}
        for key,im in images.items():
            n=ns.new('ShaderNodeTexImage');n.image=im;n.projection='BOX';n.projection_blend=.22;ls.new(v.outputs['Vector'],n.inputs['Vector']);tex[key]=n
        old=p.inputs['Base Color'].links[0].from_socket if p.inputs['Base Color'].is_linked else None
        mix=ns.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.16;mix.inputs[1].default_value=m.diffuse_color
        if old:ls.new(old,mix.inputs[1])
        ls.new(tex['Diffuse'].outputs['Color'],mix.inputs[2]);ls.new(mix.outputs[0],p.inputs['Base Color'])
        mr=ns.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=0;mr.inputs['From Max'].default_value=1;mr.inputs['To Min'].default_value=.62;mr.inputs['To Max'].default_value=.88;ls.new(tex['Rough'].outputs[0],mr.inputs['Value']);ls.new(mr.outputs[0],p.inputs['Roughness'])
        b=ns.new('ShaderNodeBump');b.inputs['Distance'].default_value=.0012;b.inputs['Strength'].default_value=.22;ls.new(tex['Displacement'].outputs[0],b.inputs['Height']);ls.new(b.outputs[0],p.inputs['Normal'])
        m['plaster_05_applied']=True
    # Delete the unused imported full displacement shader and temporary cached images.
    unused=bpy.data.materials.get('plastered_wall_05')
    if unused and not unused.users:bpy.data.materials.remove(unused)
    for im in list(bpy.data.images):
        if im.name.startswith('plastered_wall_05') and not im.users:bpy.data.images.remove(im)
    H=runpy.run_path(str(ROOT/'scripts/02b2a_common.py'))
    H['write']('stage_02b_2a_texture_sources.json',dict(asset='Plastered Wall 05',id='plastered_wall_05',source='https://polyhaven.com/a/plastered_wall_05',author='Charlotte Baglioni',licence='CC0',physical_tile_m=[2,2],resolution=[1024,1024],files=files,modifications='Diffuse multiplied at 16% into shared tinted plaster; roughness remapped .62–.88; height used only as 1.2mm bump at .22 strength; world-space 2m box projection. Imported normal map discarded.'))
    print('Applied portable photographic plaster finish:',len(files),'1K maps')
if __name__=='__main__':apply()
