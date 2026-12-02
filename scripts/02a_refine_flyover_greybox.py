"""Rebuild the Stage 02A-R shared greybox from scene_config.json.

Run through Blender MCP with runpy.run_path(..., run_name='__main__').
Camera fitting is a separate, documented step; the saved configuration contains
its fitted transforms, so rebuilding does not rerun optimisation. No vehicles,
animation, final textures, paid assets or weather. Owns S02A_* collections only.
"""
import bpy
from mathutils import Vector, Matrix
from pathlib import Path
import json,math,random,runpy,time,bmesh

ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'scripts/scene_config.json').read_text())
R=CFG['refinement'];ROAD=CFG['road'];Z=ROAD['deck_top']
H=runpy.run_path(str(ROOT/'scripts/02a_build_flyover_greybox.py'))
COLS=H['COLS'];MATS=H['MATS'];PREFIX='S02A_'
LANDMARKS=[];CACHE={}
RNG=random.Random(CFG['seed'])


def obj(name,verts,faces,col,mat):
    return H['mesh_object'](name,verts,faces,col,mat)


def box(name,loc,size,col='Landmarks',mat='Building'):
    return H['box'](name,loc,size,col,mat)


def linked_box(name,loc,size,col,mat):
    if mat not in CACHE:
        prototype=box('Shared_Unit_'+mat,(0,0,0),(1,1,1),col,mat)
        CACHE[mat]=prototype.data;bpy.data.objects.remove(prototype,do_unlink=True)
    o=bpy.data.objects.new(PREFIX+name,CACHE[mat]);COLS[col].objects.link(o)
    o.location=loc;o.scale=size
    return o


class Batch:
    def __init__(self):self.v=[];self.f=[];self.mi=[]
    def add(self,verts,faces,material=0):
        n=len(self.v);self.v.extend([tuple(p) for p in verts]);self.f.extend([tuple(n+i for i in face) for face in faces]);self.mi.extend([material]*len(faces))
    def cube(self,loc,size,material=0):
        x,y,z=[s/2 for s in size];a,b,c=loc
        self.add([(a+i*x,b+j*y,c+k*z) for i,j,k in [(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]],
                 [(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)],material)
    def beam(self,a,b,width=.1,material=0):
        a,b=Vector(a),Vector(b);delta=b-a;q=delta.to_track_quat('Z','Y');middle=(a+b)/2
        x=y=width/2;z=delta.length/2
        self.add([middle+q@Vector((i*x,j*y,k*z)) for i,j,k in [(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]],
                 [(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)],material)
    def frustum(self,loc,r0,r1,height,sides=12,material=0):
        x,y,z=loc
        verts=[(x+r*math.cos(i*math.tau/sides),y+r*math.sin(i*math.tau/sides),z+dz)
               for dz,r in [(0,r0),(height,r1)] for i in range(sides)]
        faces=[tuple(reversed(range(sides))),tuple(range(sides,2*sides))]
        faces += [(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
        self.add(verts,faces,material)
    def make(self,name,col,materials):
        o=obj(name,self.v,self.f,col,materials[0])
        for mat in materials[1:]:o.data.materials.append(MATS[mat])
        for p,mi in zip(o.data.polygons,self.mi):p.material_index=mi
        return o


def setup():
    H['setup']()
    for name,color in R['materials'].items():H['material'](name,color)
    bg=next(n for n in bpy.context.scene.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs['Color'].default_value=R['daylight']['world_color'];bg.inputs['Strength'].default_value=R['daylight']['strength']
    bpy.data.objects[PREFIX+'Daylight_Sun'].data.energy=R['daylight']['sun_energy']
    # Preserve the simple procedural stripe treatment, with configured repeat/angle.
    mat=MATS['BarrierStripe'];nt=mat.node_tree
    for n in list(nt.nodes):
        if n.type not in {'BSDF_PRINCIPLED','OUTPUT_MATERIAL'}:nt.nodes.remove(n)
    tex=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tex.outputs['Object'],sep.inputs[0])
    mult=nt.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=R['barriers']['stripe_slope_y_per_z'];nt.links.new(sep.outputs['Z'],mult.inputs[0])
    add=nt.nodes.new('ShaderNodeMath');add.operation='ADD';nt.links.new(sep.outputs['Y'],add.inputs[0]);nt.links.new(mult.outputs[0],add.inputs[1])
    div=nt.nodes.new('ShaderNodeMath');div.operation='DIVIDE';div.inputs[1].default_value=R['barriers']['stripe_period_m'];nt.links.new(add.outputs[0],div.inputs[0])
    frac=nt.nodes.new('ShaderNodeMath');frac.operation='FRACT';nt.links.new(div.outputs[0],frac.inputs[0])
    step=nt.nodes.new('ShaderNodeMath');step.operation='LESS_THAN';step.inputs[1].default_value=R['barriers']['stripe_white_fraction'];nt.links.new(frac.outputs[0],step.inputs[0])
    ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.015,.02,.025,1);ramp.color_ramp.elements[1].color=(.85,.85,.8,1)
    nt.links.new(step.outputs[0],ramp.inputs[0]);bsdf=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');nt.links.new(ramp.outputs[0],bsdf.inputs['Base Color'])
    bpy.context.scene['stage']='02A-R review pending; Stage 02A not approved'


def barrier(name,x,profile):
    length=R['barriers']['module_length_m'];n=len(profile)
    verts=[(px,py,pz) for py in (0,length) for px,pz in profile]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    o=obj(name,verts,faces,'Road','BarrierStripe');o.location=(x,ROAD['y_start'],Z)
    H['repeat'](o,math.ceil(ROAD['length']/length),(0,length,0))


def roads():
    l=ROAD['length'];start=ROAD['y_start'];mid=start+l/2;mark=R['markings']
    assert ROAD['lanes_per_carriageway']==3,'Production requirement is exactly three lanes each way'
    half=ROAD['median_width']/2;running=3*ROAD['lane_width'];inner=half+ROAD['edge_margin'];outer=inner+running
    deck=2*(outer+ROAD['edge_margin']+ROAD['barrier_width'])
    box('Ground',(0,200,-.18),R['ground_size_xyz_m'],'Ground','Ground')
    thickness=ROAD['deck_thickness']
    box('Elevated_Deck',(0,mid,Z-thickness/2),(deck,l,thickness),'Road','Concrete')
    for sign,label in [(-1,'Hero_NegX'),(1,'Reverse_PosX')]:
        o=box(label+'_ThreeLanes',(sign*(half+(running+2*ROAD['edge_margin'])/2),mid,Z+.015),
              (running+2*ROAD['edge_margin'],l,.03),'Road','Asphalt');o['lane_count']=3;o['lane_width_m']=ROAD['lane_width']
        for j in (1,2):
            o=box(label+'_LaneSeparator_'+str(j),(sign*(inner+j*ROAD['lane_width']),start+2,Z+.04),(mark['width_m'],mark['dash_length_m'],.012),'Road','Marking')
            H['repeat'](o,int(l/mark['dash_pitch_m']),(0,mark['dash_pitch_m'],0))
        for tag,x in [('Inner',half+.08),('Outer',outer+.08)]:
            box(label+'_SolidEdge_'+tag,(sign*x,mid,Z+.04),(mark['edge_width_m'],l,.012),'Road','Marking')
        barrier(label+'_OuterBarrier',sign*(outer+ROAD['edge_margin']+ROAD['barrier_width']/2),R['barriers']['outer_profile_xz'])
        box(label+'_ServiceRoad',(sign*ROAD['service_road_center_x_abs'],mid,.015),(ROAD['service_road_width'],l,.05),'Ground','Asphalt')
        for x in ROAD['pavement_centers_x_abs']:box(label+'_Pavement_'+str(x),(sign*x,mid,.13),(2,l,.25),'Ground','Concrete')
    barrier('Central_Concrete_Divider',0,R['barriers']['median_profile_xz'])
    p=R['piers']
    for i,x in enumerate(p['x_centers_m']):
        shaft=box(f'Pier_{i}',(x,p['first_y_m'],p['shaft_center_z_m']),p['size_xyz_m'],'Supports','Concrete')
        H['repeat'](shaft,math.ceil(l/p['spacing_m']),(0,p['spacing_m'],0))
        cap=box(f'PierCap_{i}',(x,p['first_y_m'],p['cap_center_z_m']),p['cap_xyz_m'],'Supports','Concrete')
        H['repeat'](cap,math.ceil(l/p['spacing_m']),(0,p['spacing_m'],0))
    s=R['streetlights'];b=Batch();h=s['pole_height_m']
    b.frustum((0,0,0),s['base_radius_m'],s['top_radius_m'],h,12)
    for sign in (-1,1):
        b.beam((0,0,s['arm_root_height_m']),(sign*s['arm_half_span_m'],0,s['arm_tip_height_m']),s['arm_radius_m']*2)
        b.cube((sign*s['arm_half_span_m'],0,s['arm_tip_height_m']),s['fixture_size_m'],1)
    proto=b.make('Streetlight_00','Infrastructure',['Metal','White'])
    index=0
    while s['first_y_m']+index*s['spacing_m']<=start+l:
        y=s['first_y_m']+index*s['spacing_m']
        if y>=start:
            o=proto if index==0 else bpy.data.objects.new(PREFIX+f'Streetlight_{index:02d}',proto.data)
            if o!=proto:COLS['Infrastructure'].objects.link(o)
            o.location=(0,y,Z);o['switched_off']=True
        index+=1
    LANDMARKS.append({'name':'Flyover','base_xyz_m':[0,start,Z-1],'dimensions_xyz_m':[deck,l,1],
                      'references':['0.png','1.png','2.png','3.png','4.png','5.png'],'status':'provisional model dimensions'})


def mass(name,base,size,mat='Building',refs=None):
    x,y,z=base;a,b,h=size;o=box(name,(x,y,z+h/2),size,mat=mat)
    LANDMARKS.append({'name':name,'base_xyz_m':list(base),'dimensions_xyz_m':list(size),
                      'references':refs or ['0.png','1.png','2.png','3.png','4.png','5.png'],'status':'provisional visual estimate'})
    return o


def construction():
    t=R['construction'];x,y=t['center_xy_m'];w=t['width_m'];d=t['depth_m'];h=t['height_m'];cl=t['cladding_height_m']
    mass('Construction_Clad_Base',(x,y,0),(w,d,cl),'GlassMass',['0.png','1.png','2.png','3.png'])
    b=Batch()
    for z in np_arange(cl,h,t['floor_pitch_m']):b.cube((0,0,z),(w,d,t['slab_thickness_m']))
    for dx in (-w/2,0,w/2):
        for dy in (-d/2,d/2):b.cube((dx,dy,(h+cl)/2),(t['column_width_m'],t['column_width_m'],h-cl))
    floors=b.make('Construction_Open_Floors','Landmarks',['Concrete']);floors.location=(x,y,0)
    # Open lattice crane: two chords and triangular bracing, no solid silhouette slab.
    b=Batch();cx,cy=t['crane_mast_offset_xy_m'];mw=t['crane_mast_width_m']/2
    mast_base=h-5;mh=h+t['crane_height_above_roof_m'];jz=h+t['crane_jib_height_above_roof_m'];jl,jr=t['crane_jib_x_offsets_m']
    for sx in (-1,1):
        for sy in (-1,1):b.beam((cx+sx*mw,cy+sy*mw,mast_base),(cx+sx*mw,cy+sy*mw,mh),.10)
    for z in np_arange(mast_base,mh,2.4):
        for sy in (-1,1):b.beam((cx-mw,cy+sy*mw,z),(cx+mw,cy+sy*mw,min(z+2.4,mh)),.07)
    dep=t['crane_jib_depth_m']
    for yy in (-dep/2,dep/2):
        for zz in (jz,jz+dep):b.beam((jl,yy,zz),(jr,yy,zz),.09)
    for xx in np_arange(jl,jr,3):
        for yy in (-dep/2,dep/2):b.beam((xx,yy,jz),(min(xx+3,jr),yy,jz+dep),.065)
    b.beam((jl+3,0,jz),(cx,cy,mh),.045);b.beam((jr-2,0,jz),(cx,cy,mh),.045)
    b.beam((jl+7,0,jz),(jl+7,0,jz-12),.04)
    crane=b.make('Construction_Crane','Landmarks',['Metal']);crane.location=(x,y,0)
    LANDMARKS.append({'name':'Construction_Open_Floors_And_Crane','base_xyz_m':[x,y,cl],
                      'dimensions_xyz_m':[max(w,jr-jl),d,mh-cl],'references':['0.png','1.png','2.png','3.png'],'status':'shared fit; provisional dimensions'})


def np_arange(start,end,step):
    out=[];v=start
    while v<end:out.append(v);v+=step
    return out


def buildings():
    for e in R['apartments']:
        x,y,z=e['base_xyz_m'];w,d,h=e['size_xyz_m'];mass(e['name'],(x,y,z),(w,d,h),'Apartment')
        dx,dy,ww,dd,hh=e['wing'];box(e['name']+'_Wing',(x+dx,y+dy,hh/2),(ww,dd,hh),mat='Apartment')
        box(e['name']+'_Roof',(x,y,h+.6),(w*.74,d*.78,1.2),mat='Concrete')
    for e in R['commercial']:
        x,y,z=e['base_xyz_m'];w,d,h=e['size_xyz_m'];mat='GlassMass' if e['name']=='WESTGATE' else 'Apartment'
        mass(e['name'],(x,y,z),(w,d,h),mat)
        for i,(dx,dy,dz,a,b,c) in enumerate(e['steps']):box(e['name']+f'_Step_{i}',(x+dx,y+dy,z+dz),(a,b,c),mat=mat)
        # Major mass divisions only; not detailed windows.
        for i in (-1,1):box(e['name']+f'_MajorDivision_{i}',(x+i*w/6,y+d/2+.03,h/2),(.24,.15,h),mat='Concrete')
    for zone in R['skyline_zones']:
        x0,x1,y0,y1=zone['bounds_xy_m']
        for i in range(zone['count']):
            x=RNG.uniform(x0,x1);y=RNG.uniform(y0,y1)
            if abs(x)<30:continue
            h=RNG.uniform(*zone['height_range_m']);w=RNG.uniform(*zone['footprint_range_m']);d=RNG.uniform(*zone['footprint_range_m'])
            linked_box(zone['name']+f'_{i:04d}',(x,y,h/2),(w,d,h),'Landmarks','Building')
            if i%5==0:linked_box(zone['name']+f'_Roof_{i:04d}',(x,y,h+.8),(w*.55,d*.6,1.6),'Landmarks','Concrete')
        LANDMARKS.append({'name':zone['name'],'bounds_xy_m':zone['bounds_xy_m'],'height_range_m':zone['height_range_m'],
                          'references':['0.png','1.png','2.png','3.png','5.png'],'status':'reference-informed urban zone, individual distant footprints estimated'})


def pavilion():
    p=R['pavilion'];x,y=p['center_xy_m'];w,d,h=p['size_xyz_m'];rise=p['roof_rise_m'];th=p['roof_thickness_m']
    mass('Pavilion_Platform',(x,y,0),(w+1,d+1,.35),'White',['0.png','1.png','2.png','3.png','4.png'])
    for sign in (-1,1):box(f'Pavilion_Side_{sign}',(x+sign*(w/2-.2),y,h/2),(.4,d,h),mat='White')
    # Continuous elliptical barrel roof, thickness and open ends are visible.
    b=Batch();segments=24
    for i in range(segments):
        a=i*math.pi/segments;aa=(i+1)*math.pi/segments
        verts=[]
        for yy in (-d/2,d/2):
            for zoff in (0,th):
                for t in (a,aa):verts.append((w/2*math.cos(t),yy,h+rise*math.sin(t)+zoff))
        b.add(verts,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    roof=b.make('Pavilion_Barrel_Roof','Landmarks',['White']);roof.location=(x,y,0)
    for j in range(p['arch_count']):
        cx=x+(j-(p['arch_count']-1)/2)*5.8;rad=p['arch_radius_m'];spring=3.1
        for sx in (-1,1):box(f'Pavilion_ArchPier_{j}_{sx}',(cx+sx*(rad+.2),y-d/2,spring/2),(.45,.6,spring),mat='White')
        b=Batch()
        for i in range(p['arch_segments']):
            a=i*math.pi/p['arch_segments'];aa=(i+1)*math.pi/p['arch_segments']
            verts=[(cx+rr*math.cos(t),yy,spring+rr*math.sin(t)) for yy in (y-d/2-.3,y-d/2+.3) for rr in (rad,rad+.4) for t in (a,aa)]
            b.add(verts,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
        b.make(f'Pavilion_Arch_{j}','Landmarks',['White'])
    t=R['water_tank'];x,y=t['center_xy_m'];b=Batch()
    b.frustum((0,0,0),t['stem_radius_m'],t['stem_radius_m'],t['stem_height_m'],16)
    b.frustum((0,0,t['stem_height_m']),3,t['bowl_radius_m'],t['bowl_depth_m'],20)
    b.frustum((0,0,t['stem_height_m']+t['bowl_depth_m']),t['bowl_radius_m'],t['bowl_radius_m'],.8,20)
    o=b.make('Distant_Water_Tank','Landmarks',['White']);o.location=(x,y,0)
    LANDMARKS.append({'name':'Distant_Water_Tank','base_xyz_m':[x,y,0],'dimensions_xyz_m':[16,16,31],
                      'references':['5.png'],'status':'provisional estimate'})


def vegetation():
    b=Batch();sides=10
    verts=[(math.cos(i*math.tau/sides)*rr,math.sin(i*math.tau/sides)*rr,z)
           for z,rr in [(-.8,.3),(-.25,.9),(.25,1),(.75,.45)] for i in range(sides)]
    faces=[tuple(reversed(range(sides))),tuple(range(3*sides,4*sides))]
    faces += [(j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i) for j in range(3) for i in range(sides)]
    proto=obj('Canopy_Prototype',verts,faces,'Vegetation','Vegetation');mesh=proto.data;bpy.data.objects.remove(proto,do_unlink=True)
    exclusions=[]
    for e in R['commercial']+R['apartments']:
        x,y,_=e['base_xyz_m'];w,d,_=e['size_xyz_m'];exclusions.append((x-w/2-1,x+w/2+1,y-d/2-1,y+d/2+1))
    px,py=R['pavilion']['center_xy_m'];exclusions.append((px-12,px+12,py-10,py+10))
    for zone in R['vegetation_zones']:
        x0,x1,y0,y1=zone['bounds_xy_m'];centres=[(RNG.uniform(x0,x1),RNG.uniform(y0,y1)) for _ in range(max(8,zone['count']//9))]
        made=0
        for attempt in range(zone['count']*4):
            if made>=zone['count']:break
            cx,cy=RNG.choice(centres);x=cx+RNG.gauss(0,5);y=cy+RNG.gauss(0,10)
            if not (x0<=x<=x1 and y0<=y<=y1):continue
            if abs(x)<23:continue
            if any(a<x<b and c<y<d for a,b,c,d in exclusions):continue
            rad=RNG.uniform(*zone['radius_range_m']);ht=RNG.uniform(*zone['height_range_m'])
            o=bpy.data.objects.new(PREFIX+zone['name']+f'_Canopy_{made:04d}',mesh);COLS['Vegetation'].objects.link(o)
            o.location=(x,y,ht*.62);o.scale=(rad,rad*RNG.uniform(.8,1.25),ht*.43);o.rotation_euler.z=RNG.uniform(0,math.tau);made+=1
        LANDMARKS.append({'name':zone['name'],'bounds_xy_m':zone['bounds_xy_m'],'instances':made,
                          'references':['0.png','1.png','2.png','3.png','4.png','5.png'],'status':'deterministic clustered canopy zone; crowns are placeholders'})


def pylons():
    p=R['pylons'];height=p['height_m'];scale=height/55;b=Batch();levels=[(z*scale,w) for z,w in p['levels_z_halfwidth_m']]
    for j in range(len(levels)-1):
        z0,w0=levels[j];z1,w1=levels[j+1]
        for sx in (-1,1):
            for sy in (-1,1):b.beam((sx*w0,sy*w0,z0),(sx*w1,sy*w1,z1),p['leg_width_m'])
        count=math.ceil((z1-z0)/p['brace_pitch_m'])
        for k in range(count):
            a=k/count;aa=(k+1)/count;z=z0+(z1-z0)*a;zz=z0+(z1-z0)*aa;w=w0+(w1-w0)*a;ww=w0+(w1-w0)*aa
            for sy in (-1,1):
                b.beam((-w,sy*w,z),(ww,sy*ww,zz),p['brace_width_m'])
                b.beam((w,sy*w,z),(-ww,sy*ww,zz),p['brace_width_m'])
            for sx in (-1,1):b.beam((sx*w,-w,z),(sx*ww,ww,zz),p['brace_width_m'])
    for zz,arm in p['crossarms_z_halfspan_m']:
        zz*=scale
        for sign in (-1,1):
            b.beam((0,0,zz),(sign*arm,0,zz),.16);b.beam((0,0,zz+2),(sign*arm,0,zz),.095)
            b.frustum((sign*arm,0,zz-.8),.11,.11,.8,6)
    proto=b.make('Transmission_Tower_00','Infrastructure',['Metal'])
    for i,y in enumerate(p['y_positions_m']):
        o=proto if i==0 else bpy.data.objects.new(PREFIX+f'Transmission_Tower_{i:02d}',proto.data)
        if i:COLS['Infrastructure'].objects.link(o)
        o.location=(p['x_m'],y,0)
        LANDMARKS.append({'name':f'Transmission_Tower_{i:02d}','base_xyz_m':list(o.location),'dimensions_xyz_m':[15,8,height],
                          'references':['0.png','1.png','2.png','3.png','4.png','5.png'],'status':'shared repeat; station correspondences provisional'})
    ys=p['y_positions_m']
    for i in range(len(ys)-1):
        for zz,arm in p['crossarms_z_halfspan_m']:
            for sign in (-1,1):
                curve=bpy.data.curves.new(PREFIX+'Continuous_Cable','CURVE');curve.dimensions='3D';curve.bevel_depth=p['cable_radius_m'];curve.bevel_resolution=0
                spline=curve.splines.new('POLY');spline.points.add(p['cable_segments'])
                for j,point in enumerate(spline.points):
                    t=j/p['cable_segments'];point.co=(p['x_m']+sign*arm,ys[i]+t*(ys[i+1]-ys[i]),zz*scale-.8-4*p['cable_sag_m']*t*(1-t),1)
                o=bpy.data.objects.new(PREFIX+f'Cable_{i}_{zz}_{sign}',curve);COLS['Infrastructure'].objects.link(o);curve.materials.append(MATS['Metal'])


def cameras():
    H['cameras']()
    for e in CFG['cameras']:
        o=bpy.data.objects[e['name']]
        if 'rotation_euler' in e:o.rotation_euler=e['rotation_euler']
        o.data.shift_x=e.get('shift_x',0);o.data.shift_y=e.get('shift_y',0)
        o.data.show_background_images=False
    ortho=bpy.data.objects['REF_04_Top_Down_90deg'];ortho['purpose']='ENGINEERING: exact vertical ORTHOGRAPHIC'
    data=bpy.data.cameras.new('REF_04P_Top_Down_Perspective');o=bpy.data.objects.new('REF_04P_Top_Down_Perspective',data);COLS['Cameras'].objects.link(o)
    spec=R.get('topdown_perspective',{'position':[ortho.location.x,ortho.location.y,180],'lens_mm':44.2,'shift_x':0,'shift_y':0})
    o.location=spec['position'];o.rotation_euler=(0,0,-math.pi/2);data.lens=spec['lens_mm'];data.sensor_width=36;data.clip_end=5000
    data.shift_x=spec.get('shift_x',0);data.shift_y=spec.get('shift_y',0);o['purpose']='REFERENCE MATCH: exact vertical PERSPECTIVE';o['reference']='4.png'
    bg=data.background_images.new();bg.image=bpy.data.images.load(str(ROOT/'references/4.png'),check_existing=True);bg.alpha=.25


def save_increment():
    folder=ROOT/'scenes/work';i=1
    while (folder/f's02ar_flyover_refined_v{i:03d}.blend').exists():i+=1
    path=folder/f's02ar_flyover_refined_v{i:03d}.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path));return path


def build(save=True):
    global RNG,CACHE,LANDMARKS
    RNG=random.Random(CFG['seed']);CACHE={};LANDMARKS=[]
    start=time.perf_counter();setup();roads();construction();buildings();pavilion();vegetation();pylons();cameras()
    for mesh in {o.data for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(PREFIX)}:
        bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
    bpy.context.view_layer.update()
    bpy.context.scene['road_profile_decision']=R['road_profile_decision']
    mapdata={'coordinate_system':'metres, Z up, hero +Y negative-X carriageway; all physical dimensions provisional',
             'landmarks':LANDMARKS,'streetlight_configuration':R['streetlights'],'cameras':CFG['cameras']}
    (ROOT/'documentation/landmark_map_stage_02a_revision.json').write_text(json.dumps(mapdata,indent=2)+'\n')
    result={'build_seconds':time.perf_counter()-start,'objects':len(bpy.context.scene.objects)}
    if save:result['saved']=str(save_increment())
    print(json.dumps(result));return result


if __name__=='__main__':build()
