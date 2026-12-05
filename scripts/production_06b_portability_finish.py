"""Apply the final portable performance/effect adjustments after night_balance.

Run once before production_07_package.py. No rendering or file reset.
"""
import bpy,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];s=bpy.context.scene
for index,o in enumerate(list(bpy.data.collections['PROD_Vegetation'].objects)):
    if index%2:
        bpy.data.objects.remove(o,do_unlink=True);continue
    for prop in ('hide_render','hide_viewport'):
        d=o.driver_add(prop).driver
        for v in list(d.variables):d.variables.remove(v)
        for name,path in [('cx','camera.location[0]'),('cy','camera.location[1]')]:
            v=d.variables.new();v.name=name;v.type='SINGLE_PROP';v.targets[0].id_type='SCENE';v.targets[0].id=s;v.targets[0].data_path=path
        d.expression=f'({float(o.location.x)}-cx)**2+({float(o.location.y)}-cy)**2>180**2'
m=bpy.data.materials['S02A_Ground'];p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
p.inputs['Base Color'].default_value=(.025,.032,.022,1);p.inputs['Roughness'].default_value=.72
C=bpy.data.collections['PROD_Weather'];streak=bpy.data.objects['PROD_Raindrop_Prototype'];rng=random.Random(45821)
raw=(ROOT/'scripts/production_03_weather.py').read_text()
exec(raw[raw.index('def meshobj('):raw.index('def cube(')])
exec(raw[raw.index('def graph('):raw.index("rain('PROD_Rain_Corridor'")])
for shot,start,end,speed in [(1,1,144,3.0),(5,769,960,20.8)]:
    locator=bpy.data.objects.new(f'PROD_Camera{shot}_Rain_Locator',None);C.objects.link(locator)
    con=locator.constraints.new('COPY_LOCATION');con.target=bpy.data.objects[f'PROD_SH0{shot}_'+('Aerial_Empty_Flyover' if shot==1 else 'Two_Vehicle_Aerial')]
    o=rain(f'PROD_Rain_Shot{shot:02d}_Foreground',8000,((-18,18),(-24,30),(-18,22)),locator,speed)
    for prop in ('hide_render','hide_viewport'):o.driver_add(prop).driver.expression=f'frame<{start} or frame>{end}'
o=bpy.data.objects['PROD_Road_Splash_Crowns'];N,L,inp,out=graph(o,'PROD_Animated_Rain_Impacts')
p=N.new('GeometryNodeInputPosition');sep=N.new('ShaderNodeSeparateXYZ');L.new(p.outputs[0],sep.inputs[0]);t=N.new('GeometryNodeInputSceneTime').outputs['Seconds']
phase=mathnode(N,L,'ADD',mathnode(N,L,'MULTIPLY',t,36),mathnode(N,L,'MULTIPLY',sep.outputs['Y'],1.23))
wave=mathnode(N,L,'ABSOLUTE',mathnode(N,L,'SINE',phase))
z=mathnode(N,L,'ADD',8.045,mathnode(N,L,'MULTIPLY',mathnode(N,L,'SUBTRACT',sep.outputs['Z'],8.045),wave))
pos=combine(N,L,sep.outputs['X'],sep.outputs['Y'],z);setp=N.new('GeometryNodeSetPosition');L.new(inp.outputs[0],setp.inputs['Geometry']);L.new(pos,setp.inputs['Position']);L.new(setp.outputs[0],out.inputs[0])
bpy.data.objects['PROD_SH05_Two_Vehicle_Aerial'].data.lens=26
print('Final performance and effect adjustments applied; no render executed')
