"""Shared, restrained architecture shaders. No external dependencies or emission."""
import bpy
PALETTE={
'Plaster_Ivory':((.66,.63,.55),.77,0),'Plaster_Warm':((.52,.47,.38),.8,0),
'Plaster_Cool':((.51,.53,.52),.78,0),'Concrete':((.39,.37,.33),.86,0),
'Slab_Edge':((.54,.51,.45),.78,0),'Glass_Residential':((.055,.082,.086),.19,.25),
'Glass_Curtain':((.035,.067,.078),.14,.42),'Frame_Aluminium':((.23,.25,.24),.34,.78),
'Painted_Railing':((.18,.19,.17),.47,.48),'Interior_Dark':((.013,.017,.019),.9,0),
'Curtain_Linen':((.46,.41,.32),.87,0),'Cladding':((.34,.32,.28),.44,.25),
'Roofing':((.31,.29,.25),.85,0),'Safety_Green':((.04,.16,.10),.83,0),
'Crane_Yellow':((.62,.35,.035),.38,.45),'Sign_Face':((.065,.073,.069),.55,.1),
'Lettering':((.8,.78,.67),.55,0),'Ceramic':((.60,.61,.57),.32,0)}
def create():
    result={}
    for key,(colour,rough,metal) in PALETTE.items():
        name='S02B2A_'+key
        if bpy.data.materials.get(name):result[key]=bpy.data.materials[name];continue
        m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*colour,1)
        ns=m.node_tree.nodes;ls=m.node_tree.links;p=next(n for n in ns if n.type=='BSDF_PRINCIPLED')
        p.inputs['Base Color'].default_value=(*colour,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
        if key.startswith('Glass'):
            p.inputs['IOR'].default_value=1.48;p.inputs['Coat Weight'].default_value=.35
            # Opaque thin-pane approximation for EEVEE: darkness behind panes supplies depth.
            # Transmission disabled to avoid expensive/incorrect whole-building refraction.
        elif key not in {'Interior_Dark','Lettering'}:
            tc=ns.new('ShaderNodeTexCoord');noise=ns.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=2.5;noise.inputs['Detail'].default_value=2
            ls.new(tc.outputs['Object'],noise.inputs['Vector'])
            ramp=ns.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*(v*.93 for v in colour),1);ramp.color_ramp.elements[1].color=(*(min(1,v*1.04) for v in colour),1)
            ls.new(noise.outputs['Fac'],ramp.inputs[0]);ls.new(ramp.outputs[0],p.inputs['Base Color'])
            if key.startswith(('Plaster','Concrete','Slab')) or key in {'Roofing','Cladding'}:
                grain=ns.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=180;grain.inputs['Detail'].default_value=1
                ls.new(tc.outputs['Object'],grain.inputs['Vector']);b=ns.new('ShaderNodeBump');b.inputs['Distance'].default_value=.0006;b.inputs['Strength'].default_value=.22
                ls.new(grain.outputs['Fac'],b.inputs['Height']);ls.new(b.outputs[0],p.inputs['Normal'])
        m['source']='Project-authored architectural material';m['emission_disabled']=True;result[key]=m
    return result
if __name__=='__main__':create()
