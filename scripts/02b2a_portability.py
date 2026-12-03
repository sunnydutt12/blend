"""Export final reusable modules and prepare a relocated dependency test copy."""
import bpy,runpy,shutil,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];H=runpy.run_path(str(ROOT/'scripts/02b2a_common.py'))
TMP=Path('/tmp/blender-stage02b2a-portability')
def prepare():
    # Refresh standalone prototypes with final production shaders. No production edits.
    src=H['ASSET']/'architecture_modules.blend'
    with bpy.data.libraries.load(str(src),link=False) as (a,b):b.objects=[n for n in a.objects if n in {'S02B2A_Module_'+k for k in ['Apartment_Window','Balcony_Window','Commercial_Shopfront','Curtain_Wall','Apartment_Facade']}]
    loaded=[o for o in b.objects if o]
    for o in loaded:
        o.location=(0,0,0)
        for i,m in enumerate(o.data.materials):
            name=re.sub(r'\.\d{3}$','',m.name);target=bpy.data.materials.get(name)
            if target:o.data.materials[i]=target
    copies=[]
    for name in ['S02B2A_LM_C01_Construction_Floor_Module','S02B2A_LM_C01_Crane']:
        o=bpy.data.objects[name].copy();o.name='S02B2A_Module_'+('Construction_Floor' if 'Floor_Module' in name else 'Construction_Crane');o.parent=None;o.location=(0,0,0);copies.append(o)
    G=runpy.run_path(str(ROOT/'scripts/02b2a_generate_architecture.py'));Batch=G['Batch'];tempcol=bpy.data.collections.new('S02B2A_Temporary_Component_Export')
    for key,size,mat in [('Floor_Slab',(3.4,3.4,.18),'Slab_Edge'),('Structural_Column',(.58,.65,3.2),'Concrete'),('Facade_Panel',(3.4,.22,3.2),'Plaster_Ivory'),('Parapet',(3.4,.24,1.0),'Plaster_Ivory'),('Roof_Service_Room',(4.3,5.1,2.2),'Plaster_Warm')]:
        b=Batch();b.box((0,0,size[2]/2),size,mat);loaded.append(b.make('Module_'+key,tempcol,.02))
    b=Batch()
    for z in (.10,1.10):b.beam((-.7,0,z),(.7,0,z),.045)
    for j in range(8):b.beam((-.7+j*.2,0,.10),(-.7+j*.2,0,1.10),.023)
    loaded.append(b.make('Module_Railing',tempcol))
    b=Batch();b.box((0,0,.4),(1.1,.55,.8),'Ceramic')
    for j in range(9):b.box((-.45+j*.11,-.285,.4),(.025,.025,.63),'Frame_Aluminium')
    loaded.append(b.make('Module_AC_Condenser',tempcol,.01))
    saved_paths={im:im.filepath for im in bpy.data.images if im.source=='FILE'}
    for im in saved_paths:im.filepath=str(Path(bpy.path.abspath(im.filepath)).resolve())
    bpy.data.libraries.write(str(src),set(loaded+copies),path_remap='RELATIVE_ALL',compress=True)
    bpy.data.libraries.write(str(H['ASSET']/'landmark_assets.blend'),{bpy.data.collections['S02B2A_Architecture']},path_remap='RELATIVE_ALL',compress=True)
    for im,path in saved_paths.items():im.filepath=path
    meshes={o.data for o in loaded};bpy.data.batch_remove(ids=set(loaded+copies)|{tempcol})
    bpy.data.batch_remove(ids={m for m in meshes if not m.users})
    for m in list(bpy.data.materials):
        if m.name.startswith('S02B2A_') and re.search(r'\.\d{3}$',m.name) and not m.users:bpy.data.materials.remove(m)
    for im in list(bpy.data.images):
        if im.name.startswith('plastered_wall_05') and not im.users:bpy.data.images.remove(im)
    files={Path(bpy.data.filepath),*H['ASSET'].glob('*.blend')}
    for im in bpy.data.images:
        if im.users and im.source=='FILE' and not im.packed_file:
            p=Path(bpy.path.abspath(im.filepath)).resolve();assert p.is_relative_to(ROOT),p;files.add(p)
    for p in files:
        dest=TMP/p.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
    path=TMP/Path(bpy.data.filepath).relative_to(ROOT)
    H['write']('stage_02b_2a_portability.json',dict(status='COPIED_AWAITING_REOPEN_TEST',copied_root=str(TMP),scene=str(path),files=[str(p.relative_to(ROOT)) for p in sorted(files)]))
    print('Relocation test scene:',path)
def verify():
    missing=[];relative=[]
    scene_image_count=sum(im.users>0 and im.source=='FILE' for im in bpy.data.images)
    for im in bpy.data.images:
        if not im.users or im.source!='FILE':continue
        if not im.packed_file and not Path(bpy.path.abspath(im.filepath)).is_file():missing.append(im.filepath)
        relative.append(im.filepath.startswith('//') or bool(im.packed_file))
    with bpy.data.libraries.load(str(TMP/'assets/environment/stage_02b_2a/architecture_modules.blend'),link=False) as (a,b):
        names=list(a.objects);b.objects=[n for n in names if 'Balcony_Window' in n]
    with bpy.data.libraries.load(str(TMP/'assets/environment/stage_02b_2a/landmark_assets.blend'),link=False) as (la,lb):lb.collections=['S02B2A_Architecture']
    assert lb.collections[0] is not None
    landmark_missing=[im.filepath for o in lb.collections[0].all_objects if o.type in {'MESH','CURVE'} for m in o.data.materials if m and m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and (im:=n.image) and not im.packed_file and not Path(bpy.path.abspath(im.filepath)).is_file()]
    assert not landmark_missing,landmark_missing
    assert b.objects and b.objects[0] is not None
    imported=b.objects[0];mats=list(imported.data.materials)
    lib_missing=[im.filepath for m in mats if m and m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and (im:=n.image) and not im.packed_file and not Path(bpy.path.abspath(im.filepath)).is_file()]
    data=H['read']('stage_02b_2a_portability.json');data.update(status='PASS' if not missing and not lib_missing and all(relative) else 'FAIL',scene_file_images_before_append=scene_image_count,used_file_images_including_appended_libraries=sum(im.users>0 and im.source=='FILE' for im in bpy.data.images),missing_files=missing,all_paths_relative_or_packed=all(relative),standalone_module_append_passed=True,landmark_library_append_passed=True,module_dependency_missing=lib_missing,library_object_names=names)
    H['write']('stage_02b_2a_portability.json',data)
    print(data)
    assert not missing and not lib_missing and all(relative)
    H['write']('stage_02b_2a_portability.json',data);print('Relocated scene and standalone module dependencies PASS')
