"""Physically scaled dry infrastructure shaders; no generated/paid imagery.

World-position mapping avoids stretched UVs on 1500m meshes. PH Asphalt03
2.05m tiles are blended at two rotations with broad nonperiodic modulation.
All bump depths are in metres. Wetness is exposed and defaults to zero.
"""
import bpy, runpy, math
from pathlib import Path
C=runpy.run_path(str(Path(__file__).with_name('02b1_common.py')))
ROOT=C['ROOT']

def new(name,color,rough=.75,metal=0):
    m=bpy.data.materials.get('S02B1_'+name) or bpy.data.materials.new('S02B1_'+name)
    m.use_nodes=True;m.node_tree.nodes.clear();m.diffuse_color=(*color,1)
    n=m.node_tree.nodes;l=m.node_tree.links
    p=n.new('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    out=n.new('ShaderNodeOutputMaterial');l.new(p.outputs[0],out.inputs['Surface'])
    g=n.new('ShaderNodeNewGeometry')
    m['coordinates']='world metres';return m,p,g.outputs['Position']

def mathn(m,op,a,b=None):
    n=m.node_tree.nodes.new('ShaderNodeMath');n.operation=op
    for i,v in enumerate([a,b]):
        if v is None:continue
        if isinstance(v,(float,int)):n.inputs[i].default_value=v
        else:m.node_tree.links.new(v,n.inputs[i])
    return n.outputs[0]

def vector(m,pos,scale):
    n=m.node_tree.nodes.new('ShaderNodeVectorMath');n.operation='MULTIPLY';n.inputs[1].default_value=scale;m.node_tree.links.new(pos,n.inputs[0]);return n.outputs[0]

def noise(m,pos,scale,detail=2):
    n=m.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
    m.node_tree.links.new(pos,n.inputs['Vector']);return n.outputs['Fac']

def ramp(m,fac,low,high,positions=(0,1)):
    n=m.node_tree.nodes.new('ShaderNodeValToRGB')
    for e,col,t in zip(n.color_ramp.elements,[low,high],positions):e.color=(*col,1);e.position=t
    m.node_tree.links.new(fac,n.inputs[0]);return n.outputs[0]

def mix(m,f,a,b,blend='MIX'):
    n=m.node_tree.nodes.new('ShaderNodeMixRGB');n.blend_type=blend
    for i,v in enumerate([f,a,b]):
        if isinstance(v,(int,float)):n.inputs[i].default_value=v
        elif isinstance(v,tuple):n.inputs[i].default_value=(*v,1)
        else:m.node_tree.links.new(v,n.inputs[i])
    return n.outputs[0]

def link(m,src,dst):m.node_tree.links.new(src,dst)

def bump(m,p,height,distance,strength=.2,normal=None):
    n=m.node_tree.nodes.new('ShaderNodeBump');n.inputs['Distance'].default_value=distance;n.inputs['Strength'].default_value=strength
    link(m,height,n.inputs['Height'])
    if normal:link(m,normal,n.inputs['Normal'])
    link(m,n.outputs[0],p.inputs['Normal']);return n.outputs[0]

def separate(m,pos):
    n=m.node_tree.nodes.new('ShaderNodeSeparateXYZ');link(m,pos,n.inputs[0]);return n.outputs

def texture(m,kind,pos):
    file=ROOT/'textures/polyhaven/asphalt_03'/f'asphalt_03_{kind}_2k.png'
    im=bpy.data.images.load(str(file),check_existing=True)
    if kind!='Diffuse':im.colorspace_settings.name='Non-Color'
    im.filepath='//../../'+str(file.relative_to(ROOT))
    if im.packed_file:im.unpack(method='REMOVE')
    n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;n.extension='REPEAT';link(m,pos,n.inputs['Vector']);return n.outputs['Color']

def asphalt():
    m,p,pos=new('Asphalt_Dry',(.055,.059,.064),.86)
    texpos=vector(m,pos,(1/2.05,1/2.05,1/2.05))
    rot=m.node_tree.nodes.new('ShaderNodeVectorRotate');rot.rotation_type='AXIS_ANGLE';rot.inputs['Axis'].default_value=(0,0,1);rot.inputs['Angle'].default_value=1.931
    link(m,texpos,rot.inputs['Vector'])
    mask=noise(m,pos,.27,1)
    base=mix(m,mask,texture(m,'Diffuse',texpos),texture(m,'Diffuse',rot.outputs[0]))
    # PH source has warm dirt: restrained neutralisation and a darker road value.
    bw=m.node_tree.nodes.new('ShaderNodeRGBToBW');link(m,base,bw.inputs[0])
    neutral=mix(m,.85,base,bw.outputs[0]);toned=mix(m,.40,neutral,(.045,.05,.058))
    macro=noise(m,vector(m,pos,(.6,.11,1)),.16,2)
    toned=mix(m,.28,toned,ramp(m,macro,(.025,.029,.034),(.105,.11,.118)))
    grain=noise(m,pos,125,2)
    toned=mix(m,.24,toned,ramp(m,grain,(.018,.022,.027),(.135,.14,.145),(.28,.73)))
    axes=separate(m,pos)
    # Shared tyre-polished bands, not extra geometry or lane-divider rows.
    bands=[]
    for x in [-9.4,-5.9,-2.4,2.4,5.9,9.4]:
        for dx in [-.75,.75]:
            d=mathn(m,'ABSOLUTE',mathn(m,'SUBTRACT',axes['X'],x+dx))
            bands.append(mathn(m,'MAXIMUM',0,mathn(m,'SUBTRACT',1,mathn(m,'MULTIPLY',d,2.5))))
    band=bands[0]
    for b in bands[1:]:band=mathn(m,'MAXIMUM',band,b)
    band=mathn(m,'MULTIPLY',band,noise(m,vector(m,pos,(1,.06,1)),1.6,1))
    toned=mix(m,mathn(m,'MULTIPLY',band,.11),toned,(.025,.028,.032))
    wet=m.node_tree.nodes.new('ShaderNodeValue');wet.label='WETNESS — keep 0 during Stage 02B-1';wet.name='Wetness';wet.outputs[0].default_value=0
    link(m,mix(m,mathn(m,'MULTIPLY',wet.outputs[0],.65),toned,(.008,.01,.012)),p.inputs['Base Color'])
    rough=mathn(m,'ADD',.68,mathn(m,'MULTIPLY',texture(m,'Rough',texpos),.22))
    rough=mathn(m,'SUBTRACT',rough,mathn(m,'MULTIPLY',band,.07))
    link(m,mathn(m,'SUBTRACT',rough,mathn(m,'MULTIPLY',wet.outputs[0],.55)),p.inputs['Roughness'])
    # Object-space normal map is not used on un-UV'd road; height-based grain
    # stays correctly oriented on all segments and doesn't require tangent UVs.
    bump(m,p,grain,.0018,.42)
    m['physical_tile_size_m']=2.05;m['wetness']=0.0;m['aggregate_bump_depth_m']=.0018
    return m

def concrete(striped=False):
    m,p,pos=new('Painted_Barrier' if striped else 'Civil_Concrete',(.35,.34,.31),.84)
    macro=noise(m,pos,.44,2);fine=noise(m,pos,125,2)
    bare=ramp(m,macro,(.23,.22,.20),(.46,.445,.405))
    color=bare
    if striped:
        axes=separate(m,pos)
        phase=mathn(m,'ADD',axes['Y'],mathn(m,'MULTIPLY',axes['Z'],.65))
        stripe=mathn(m,'LESS_THAN',mathn(m,'FRACT',mathn(m,'DIVIDE',phase,2)),.5)
        paint=ramp(m,stripe,(.018,.021,.025),(.69,.68,.63))
        chips=mathn(m,'GREATER_THAN',noise(m,pos,33,2),.72)
        paint=mix(m,chips,paint,bare)
        # Continuous world masks avoid identical weathering on every 2m module.
        grime=ramp(m,noise(m,vector(m,pos,(.7,.22,1.5)),1,2),(.28,.27,.245),(.9,.89,.84))
        color=mix(m,.24,paint,grime,blend='MULTIPLY')
    link(m,color,p.inputs['Base Color']);bump(m,p,fine,.0009,.3)
    m['stripe_period_m']=2 if striped else 0;m['weathering']='world-space continuous, no per-module tile reset'
    return m

def marking():
    m,p,pos=new('Road_Paint',(.64,.63,.59),.78)
    n=noise(m,pos,110,2);wear=ramp(m,n,(.18,.18,.17),(.70,.69,.64),(.22,.65))
    link(m,wear,p.inputs['Base Color']);bump(m,p,n,.0003,.15)
    p.inputs['Emission Strength'].default_value=0;return m

def metal():
    m,p,pos=new('Galvanised_Steel',(.36,.39,.42),.42,.86)
    link(m,ramp(m,noise(m,pos,180,1),(.23,.26,.29),(.49,.52,.55)),p.inputs['Base Color'])
    bump(m,p,noise(m,pos,240,1),.00006,.13);return m

def all_materials():
    mats=dict(asphalt=asphalt(),concrete=concrete(),barrier=concrete(True),paint=marking(),metal=metal())
    for key,col,rough,metallic in [('cable',(.022,.024,.026),.53,.55),('insulator',(.12,.15,.14),.28,.1),('housing',(.24,.27,.3),.43,.85),('lens',(.55,.58,.57),.3,0),('joint',(.045,.044,.04),.93,0)]:
        mats[key]=new(key.title(),col,rough,metallic)[0]
    p=next(n for n in mats['lens'].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Emission Strength'].default_value=0;mats['lens']['emission_control']=0.0
    return mats
