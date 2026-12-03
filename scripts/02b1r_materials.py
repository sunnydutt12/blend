"""Controlled shader refinement; production geometry/cameras are untouched.

Asphalt retains its existing PH blend, tyre bands and wetness architecture.
Concrete/paint/metal keep shared material identities while their node trees improve.
No extra textures, displacement, emission, providers or geometry generation.
"""
import bpy,runpy,math,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
M=runpy.run_path(str(ROOT/'scripts/02b1_materials.py'))
R=runpy.run_path(str(ROOT/'scripts/02b1r_common.py'))
new=M['new'];noise=M['noise'];vec=M['vector'];mix=M['mix'];ramp=M['ramp'];link=M['link'];mathn=M['mathn'];sep=M['separate'];bump=M['bump']

def voronoi(m,pos,scale):
    n=m.node_tree.nodes.new('ShaderNodeTexVoronoi');n.feature='F1';n.distance='EUCLIDEAN';n.inputs['Scale'].default_value=scale;link(m,pos,n.inputs['Vector']);return n

def asphalt(m):
    if m.get('stage02b1r_version',0)>=2:return
    nt=m.node_tree;p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');pos=next(n for n in nt.nodes if n.type=='NEW_GEOMETRY').outputs['Position']
    if m.get('stage02b1r_refined'):
        # The first experiment's nested bump/warped image coordinates caused a
        # costly Metal cold compilation. Remove them, keeping the visible grain,
        # original two-rotation blend, tyre bands and roughness refinement.
        mapping=next(n for n in nt.nodes if n.type=='VECT_MATH' and n.operation=='MULTIPLY' and abs(n.inputs[1].default_value[0]-1/2.05)<.001)
        add=next((e.to_node for e in mapping.outputs[0].links if e.to_node.type=='VECT_MATH' and e.to_node.operation=='ADD'),None)
        if add:
            for e in list(add.outputs[0].links):link(m,mapping.outputs[0],e.to_socket)
        b=p.inputs['Normal'].links[0].from_node
        if b.type=='BUMP' and b.inputs['Normal'].is_linked:link(m,b.inputs['Normal'].links[0].from_socket,p.inputs['Normal'])
        reachable=set()
        def visit(n):
            if n in reachable:return
            reachable.add(n)
            for sock in n.inputs:
                for edge in sock.links:visit(edge.from_node)
        visit(next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'))
        for n in list(nt.nodes):
            if n not in reachable:nt.nodes.remove(n)
        m['stage02b1r_version']=2;m['coordinate_warp_uv_max']=0;m['micro_cavity_depth_m']=0
        return
    # Edit the existing 8mm-scale, high-contrast noise instead of discarding the
    # shader. A smaller, lower-contrast grain avoids an artificial sandpaper look.
    for n in list(nt.nodes):
        if n.type=='TEX_NOISE' and abs(n.inputs['Scale'].default_value-125)<.01:
            n.inputs['Scale'].default_value=210;n.inputs['Detail'].default_value=1.4;n.label='Fine aggregate, ~4.8mm characteristic spacing'
            for output in n.outputs:
                for edge in list(output.links):
                    target=edge.to_node
                    if target.type=='VALTORGB':
                        target.color_ramp.elements[0].color=(.032,.036,.041,1);target.color_ramp.elements[1].color=(.088,.093,.10,1)
        elif n.type=='BUMP':n.inputs['Distance'].default_value=.0008;n.inputs['Strength'].default_value=.26
    # Preserve the original two rotated image reads and broad blend mask; a
    # single refined bump is enough. Do not nest derivatives or warp image UVs.
    oldrough=p.inputs['Roughness'].links[0].from_socket
    rough=mathn(m,'ADD',oldrough,mathn(m,'MULTIPLY',mathn(m,'SUBTRACT',noise(m,pos,240,1),.5),.045));link(m,rough,p.inputs['Roughness'])
    m['stage02b1r_refined']=True;m['stage02b1r_version']=2;m['aggregate_bump_depth_m']=.0008;m['micro_cavity_depth_m']=0;m['coordinate_warp_uv_max']=0

def concrete(striped=False):
    m,p,pos=new('Painted_Barrier' if striped else 'Civil_Concrete',(.355,.345,.32),.84)
    axes=sep(m,pos);macro=noise(m,vec(m,pos,(.7,.38,1)),.6,1)
    bare=ramp(m,macro,(.325,.317,.295),(.375,.365,.34))
    pores=voronoi(m,pos,330);cavity=mathn(m,'MAXIMUM',0,mathn(m,'SUBTRACT',.10,pores.outputs['Distance']))
    color=bare
    if striped:
        phase=mathn(m,'ADD',axes['Y'],mathn(m,'MULTIPLY',axes['Z'],.65))
        stripe=mathn(m,'LESS_THAN',mathn(m,'FRACT',mathn(m,'DIVIDE',phase,2)),.5)
        paint=ramp(m,stripe,(.020,.023,.026),(.66,.65,.615))
        tone=ramp(m,noise(m,vec(m,pos,(1,.8,.12)),2,1),(.92,.915,.9),(1,1,.98))
        paint=mix(m,.45,paint,tone,'MULTIPLY')
        # Very low coverage abrasion, masked in broad patches; no repeating
        # binary salt-and-pepper threshold over every square metre.
        abrasion=mathn(m,'MULTIPLY',mathn(m,'GREATER_THAN',noise(m,pos,180,1),.79),mathn(m,'GREATER_THAN',macro,.60))
        paint=mix(m,mathn(m,'MULTIPLY',abrasion,.38),paint,bare)
        base=mathn(m,'MINIMUM',1,mathn(m,'MAXIMUM',0,mathn(m,'DIVIDE',mathn(m,'SUBTRACT',8.25,axes['Z']),.25)))
        color=mix(m,mathn(m,'MULTIPLY',base,.18),paint,(.12,.115,.10))
        streak=noise(m,vec(m,pos,(.2,2.2,.055)),2,2)
        color=mix(m,.045,color,ramp(m,streak,(.11,.115,.108),(.43,.435,.41)))
        # Existing geometric bevels and 2m module seams remain untouched.
        height=mathn(m,'ADD',noise(m,pos,310,1),mathn(m,'MULTIPLY',cavity,-2))
    else:
        # Thin formwork panel/lift witness lines are shader marks only. Normal
        # orientation selects underside grids versus horizontal column lifts.
        g=next(n for n in m.node_tree.nodes if n.type=='NEW_GEOMETRY');norm=sep(m,g.outputs['Normal'])
        flat=mathn(m,'GREATER_THAN',mathn(m,'ABSOLUTE',norm['Z']),.8)
        lift=mathn(m,'LESS_THAN',mathn(m,'FRACT',mathn(m,'DIVIDE',axes['Z'],1.5)),.0018)
        deck=mathn(m,'LESS_THAN',mathn(m,'FRACT',mathn(m,'DIVIDE',axes['Y'],3)),.0012)
        seam=mathn(m,'ADD',mathn(m,'MULTIPLY',flat,deck),mathn(m,'MULTIPLY',mathn(m,'SUBTRACT',1,flat),lift))
        color=mix(m,mathn(m,'MULTIPLY',seam,.07),bare,(.20,.20,.185))
        height=mathn(m,'SUBTRACT',noise(m,pos,310,1),mathn(m,'ADD',mathn(m,'MULTIPLY',cavity,2),mathn(m,'MULTIPLY',seam,.12)))
    link(m,color,p.inputs['Base Color']);link(m,mathn(m,'ADD',.79,mathn(m,'MULTIPLY',noise(m,pos,80,1),.12)),p.inputs['Roughness']);bump(m,p,height,.00045,.25)
    m['stage02b1r_refined']=True;m['micro_bump_depth_m']=.00045;m['macro_colour_range']='0.325..0.375 linear, muted warm grey';return m

def marking():
    m,p,pos=new('Road_Paint',(.65,.64,.60),.76)
    axes=sep(m,pos);x=mathn(m,'ABSOLUTE',axes['X'])
    # Match existing white-line centres exactly; geometry stays unchanged.
    masks=[]
    edgewav=mathn(m,'MULTIPLY',noise(m,vec(m,pos,(.4,1,1)),85,1),.0010)
    for centre,width in [(.48,.1),(4.15,.12),(7.65,.12),(11.23,.1)]:
        d=mathn(m,'ABSOLUTE',mathn(m,'SUBTRACT',x,centre));edge=mathn(m,'SUBTRACT',width/2,d)
        masks.append(mathn(m,'MINIMUM',1,mathn(m,'MAXIMUM',0,mathn(m,'MULTIPLY',mathn(m,'SUBTRACT',edge,edgewav),650))))
    cover=masks[0]
    for mask in masks[1:]:cover=mathn(m,'MAXIMUM',cover,mask)
    grain=noise(m,pos,330,1);coat=ramp(m,grain,(.58,.575,.54),(.68,.67,.63))
    rare=mathn(m,'GREATER_THAN',noise(m,pos,410,1),.78)
    cover=mathn(m,'MULTIPLY',cover,mathn(m,'SUBTRACT',1,mathn(m,'MULTIPLY',rare,.23)))
    # Blend to matching dark aggregate at sub-mm visual edges; opaque shader
    # avoids alpha sorting and does not add geometry or active light.
    substrate=ramp(m,noise(m,pos,210,1),(.062,.066,.07),(.083,.088,.094))
    link(m,mix(m,cover,substrate,coat),p.inputs['Base Color']);link(m,mathn(m,'ADD',.73,mathn(m,'MULTIPLY',grain,.1)),p.inputs['Roughness']);bump(m,p,grain,.00020,.18)
    p.inputs['Emission Strength'].default_value=0;m['visual_edge_irregularity_max_m']=.001;m['geometry_unchanged']=True

def metal():
    m,p,pos=new('Galvanised_Steel',(.35,.38,.40),.43,.9)
    cells=voronoi(m,pos,170)
    bw=m.node_tree.nodes.new('ShaderNodeRGBToBW');link(m,cells.outputs['Color'],bw.inputs[0])
    link(m,ramp(m,bw.outputs[0],(.31,.335,.355),(.39,.415,.435)),p.inputs['Base Color'])
    link(m,mathn(m,'ADD',.38,mathn(m,'MULTIPLY',noise(m,pos,250,1),.11)),p.inputs['Roughness']);bump(m,p,noise(m,pos,450,1),.000018,.12)
    return m

def simple(name,color,rough,metallic,coat=0):
    m,p,pos=new(name,color,rough,metallic);p.inputs['Coat Weight'].default_value=coat;p.inputs['Coat Roughness'].default_value=.25
    link(m,mathn(m,'ADD',rough-.025,mathn(m,'MULTIPLY',noise(m,pos,140,1),.05)),p.inputs['Roughness']);return m,p

def apply():
    main=bpy.context.scene;before=R['geometry_digest'](main);cameras=R['camera_state'](main);lighting=R['lighting'](main)
    asphalt(bpy.data.materials['S02B1_Asphalt_Dry']);asphalt(bpy.data.materials['S02B1_Asphalt_Maintenance'])
    concrete();concrete(True);marking();metal()
    simple('Housing',(.21,.235,.255),.37,.86,.12)
    m,p=simple('Lens',(.52,.55,.53),.21,0,.2);p.inputs['IOR'].default_value=1.47;p.inputs['Transmission Weight'].default_value=.12;p.inputs['Emission Strength'].default_value=0
    simple('Insulator',(.11,.14,.135),.26,.05,.22);simple('Cable',(.025,.028,.03),.57,.4)
    assert before==R['geometry_digest'](main) and cameras==R['camera_state'](main) and lighting==R['lighting'](main)
    settings={m.name:{k:m[k] for k in m.keys()} for m in bpy.data.materials if m.name.startswith('S02B1_')}
    R['write']('stage_02b_1r_material_settings.json',dict(materials=settings,new_textures=0,geometry_sha256=before,wetness=0,production_lighting_unchanged=True))
    print('Material refinement applied; geometry, cameras and lighting unchanged')

if __name__=='__main__':apply()
