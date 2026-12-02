"""Audit committed texture dependencies and emit portable asset register."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]

def register():
    entries=[]
    for kind,required in [('Diffuse',True),('Rough',True),('Displacement',False),('nor_gl',False)]:
        p=ROOT/'textures/polyhaven/asphalt_03'/f'asphalt_03_{kind}_2k.png'
        entries.append(dict(asset_name='Poly Haven Asphalt 03 '+kind,source='Poly Haven',source_url='https://polyhaven.com/a/asphalt_03',
                            licence='CC0-1.0',authors=['Charlotte Baglioni','Dario Barresi'],local_path=str(p.relative_to(ROOT)),
                            texture_resolution=[2048,2048],physical_tile_m=[2.05,2.05],required=required,
                            intended_use='Asphalt diffuse/roughness' if required else 'Downloaded optional map, not used or required; excluded from Git',
                            modifications='Source pixels unchanged; metre mapping, rotated blend, desaturation, macro masks and procedural bump in shader',
                            bytes=p.stat().st_size if p.exists() else None,sha256=hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None))
    for name,use,script in [('Dry asphalt','World-metre variation, tyre wear; wetness control zero','02b1_materials.py'),('Road paint','Non-emissive worn white, 2mm geometric layer','02b1_materials.py'),('Civil concrete','Deck, supports, pavement; procedural surface pores','02b1_materials.py'),('Painted concrete','World-space 2m black/white period, chips and grime','02b1_materials.py'),('Galvanised steel','Streetlights, lattice structures','02b1_materials.py'),('Infrastructure geometry','Barrier modules, streetlights, towers, simplified colliders','02b1_infrastructure.py')]:
        entries.append(dict(asset_name=name,source='Project-authored procedural asset',source_url=None,licence='Project-authored; no third-party asset licence dependency',local_path='scripts/'+script,texture_resolution=None,intended_use=use,modifications='Reference-informed, physical dimensions estimated'))
    data=dict(stage='02B-1',assets=entries,library='assets/environment/stage_02b_1/infrastructure_library.blend',
              required_external_files=[e['local_path'] for e in entries if e.get('required')],
              restore='All required maps are committed: clone/download the repository preserving its structure. No excluded dependency is required. Optional source maps may be restored through Blender MCP import_asset(source=polyhaven,id=asphalt_03,asset_type=textures,resolution=2k,file_format=png), exporting packed image bytes to the local texture folder.',
              packing='Optional transfer copy: open the review scene, File > External Data > Pack Resources, then Save As a NEW filename outside approved checkpoints. Required maps use //../../textures/... from scenes/work; library paths are remapped relative to its directory.',
              paid_assets=False,additional_providers_enabled=False)
    (ROOT/'documentation/stage_02b_1_asset_register.json').write_text(json.dumps(data,indent=2)+'\n')
    return data

if __name__=='__main__':register()
