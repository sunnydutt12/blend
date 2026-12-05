"""Bound EEVEE lamp influence in the low-threshold night scene."""
import bpy
for o in bpy.data.objects:
    if o.type!='LIGHT':continue
    light=o.data
    if light.name=='PROD_Overcast_Urban_Sky':
        distance=1800
    elif o.name.startswith(('Truck_Low_Beam','Thar_Low_Beam')):
        distance=95
    elif 'Tail_Road_Glow' in o.name:
        distance=8
    else:continue
    assert 'use_custom_distance' in light.bl_rna.properties
    light.use_custom_distance=True;light.cutoff_distance=distance
print('Configured explicit night-light influence distances')
