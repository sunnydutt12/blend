"""Reusable metric visual assets, refining existing infrastructure silhouettes."""
import bpy, runpy, math
from pathlib import Path
from mathutils import Vector
C=runpy.run_path(str(Path(__file__).with_name('02b1_common.py')))
B=runpy.run_path(str(Path(__file__).with_name('02a_refine_flyover_greybox.py')))['Batch']

class Batch(B):
    def make(self,name,col,materials):return C['mesh'](name,self.v,self.f,col,materials,self.mi)
    def tube(self,a,b,r0,r1=None,sides=12,material=0):
        a,b=Vector(a),Vector(b);delta=b-a;q=delta.to_track_quat('Z','Y')
        verts=[a+q@Vector((r*math.cos(i*math.tau/sides),r*math.sin(i*math.tau/sides),z)) for r,z in [(r0,0),(r1 or r0,delta.length)] for i in range(sides)]
        self.add(verts,[tuple(reversed(range(sides))),tuple(range(sides,2*sides))]+[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)],material)

def barrier(name,col,mats,profile,length=2):
    n=len(profile);verts=[(x,y,z) for y in (0,length) for x,z in profile]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    o=C['mesh'](name,verts,faces,col,[mats['barrier']]);C['bevel'](o,.009,2)
    o['asset_role']='visual barrier; continuous un-bevelled collision proxy separately available'
    return o

def streetlight(name,col,mats):
    s=C['R']['streetlights'];h=s['pole_height_m'];b=Batch()
    b.cube((0,0,.05),(.3,.3,.1),0);b.frustum((0,0,.1),.115,.105,.32,20)
    b.frustum((0,0,.42),s['base_radius_m'],s['top_radius_m'],h-.42,20)
    # Flush access hatch and bolted flange are visible from adjacent lanes.
    b.cube((0,-s['base_radius_m']-.001,.7),(.085,.008,.24),2)
    for x in [-.105,.105]:
        for y in [-.105,.105]:b.frustum((x,y,.102),.018,.018,.025,6)
    for sign in [-1,1]:
        pts=[(0,0,h-.65),(sign*.65,0,h-.43),(sign*1.35,0,h-.2),(sign*2,0,h-.04),(sign*2.5,0,h)]
        for a,bb in zip(pts,pts[1:]):b.tube(a,bb,.043,.035,12)
        # Flattened closed housing, dark seam and separate non-emissive lens.
        b.cube((sign*2.5,0,h-.015),(.88,.22,.09),2)
        b.cube((sign*2.5,0,h-.066),(.74,.175,.012),1)
        b.cube((sign*2.1,0,h+.015),(.16,.11,.1),0)
    o=b.make(name,col,[mats['metal'],mats['lens'],mats['housing']]);C['bevel'](o,.007,2)
    o['switched_off']=True;o['emission_strength']=0.0;o['pole_height_m']=h
    return o

def tower(name,col,mats,detailed=True):
    p=C['R']['pylons'];scale=p['height_m']/55;levels=[(z*scale,w) for z,w in p['levels_z_halfwidth_m']];b=Batch()
    for (z,w),(zz,ww) in zip(levels,levels[1:]):
        for sx in [-1,1]:
            for sy in [-1,1]:b.beam((sx*w,sy*w,z),(sx*ww,sy*ww,zz),.14)
        count=math.ceil((zz-z)/(2.5 if detailed else 5))
        for j in range(count):
            t=j/count;tt=(j+1)/count;a=z+(zz-z)*t;aa=z+(zz-z)*tt;u=w+(ww-w)*t;uu=w+(ww-w)*tt
            for side in [-1,1]:
                for flip in [-1,1]:
                    b.beam((flip*u,side*u,a),(-flip*uu,side*uu,aa),.055)
                    b.beam((side*u,flip*u,a),(side*uu,-flip*uu,aa),.055)
                b.beam((-u,side*u,a),(u,side*u,a),.065)
                b.beam((side*u,-u,a),(side*u,u,a),.065)
    for z,arm in p['crossarms_z_halfspan_m']:
        z*=scale
        for sign in [-1,1]:
            # Two rails form a true spatial cross-arm rather than a single rod.
            for yy in [-.32,.32]:
                b.beam((0,yy,z),(sign*arm,yy,z),.12)
                b.beam((0,yy,z+1.6),(sign*arm,yy,z),.085)
            for j in range(1,int(arm)+1):
                x=sign*j;b.beam((x,-.32,z),(x,.32,z),.06)
            if detailed:
                for j in range(9):
                    b.frustum((sign*arm,0,z-.8+j*.08),.14,.1,.045,12,1)
            else:b.frustum((sign*arm,0,z-.8),.11,.11,.8,6,1)
            b.tube((sign*arm,0,z-.86),(sign*arm,0,z+.05),.025,sides=8)
            b.cube((sign*arm,0,z-.8),(.25,.2,.055),0)
    if detailed:
        for sx in [-1,1]:
            for sy in [-1,1]:b.cube((sx*4,sy*4,.12),(.6,.6,.24),2)
    return b.make(name,col,[mats['metal'],mats['insulator'],mats['concrete']])
