"""Editable modular architecture, no environment reset. Live Blender MCP only."""
import bpy, math, runpy, json, random
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
H=runpy.run_path(str(ROOT/'scripts/02b2a_common.py'));C=H['C']
M=runpy.run_path(str(ROOT/'scripts/02b2a_materials.py'))['create']()
class Batch:
    def __init__(self):self.v=[];self.f=[];self.mi=[]
    def add(self,vs,fs,mat):
        n=len(self.v);self.v.extend(vs);self.f.extend(tuple(n+i for i in f) for f in fs);self.mi.extend([list(M).index(mat)]*len(fs))
    def box(self,loc,size,mat='Plaster_Ivory'):
        x,y,z=loc;a,b,c=[q/2 for q in size]
        self.add([(x+i*a,y+j*b,z+k*c) for i,j,k in [(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]],[(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)],mat)
    def beam(self,a,b,width,mat='Painted_Railing'):
        a=Vector(a);b=Vector(b);v=b-a;q=v.to_track_quat('Z','Y');w=width/2
        vs=[a+q@Vector((i*w,j*w,k*v.length)) for i,j,k in [(-1,-1,0),(-1,-1,1),(-1,1,0),(-1,1,1),(1,-1,0),(1,-1,1),(1,1,0),(1,1,1)]]
        self.add([tuple(p) for p in vs],[(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)],mat)
    def cylinder(self,loc,r,h,mat='Ceramic',n=16):
        x,y,z=loc;vs=[(x+r*math.cos(i*math.tau/n),y+r*math.sin(i*math.tau/n),z+k*h) for k in (0,1) for i in range(n)]
        fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)];self.add(vs,fs,mat)
    def make(self,name,col,bevel=0):
        o=C['mesh']('S02B2A_'+name,self.v,self.f,col,list(M.values()),self.mi)
        # Remove unused material slots for honest used-material accounting, retaining face assignments.
        used=sorted(set(self.mi));index={v:i for i,v in enumerate(used)};o.data.materials.clear()
        for i in used:o.data.materials.append(list(M.values())[i])
        for p,i in zip(o.data.polygons,self.mi):p.material_index=index[i]
        if bevel:C['bevel'](o,bevel,2)
        return o

def window(b,x=0,z=0,w=1.5,h=1.65,variant=0,commercial=False):
    # Front is -Y: backing, curtains and pane have separate real depths.
    b.box((x,.05,z+h/2),(w+.20,.16,h+.18),'Interior_Dark')
    if variant%3!=1:
        b.box((x-w*.24,-.047,z+h/2),(w*.36,.035,h*.90),'Curtain_Linen')
    b.box((x,-.072,z+h/2),(w,.026,h),'Glass_Curtain' if commercial else 'Glass_Residential')
    for xx in (-w/2,w/2,0):b.box((x+xx,-.13,z+h/2),(.055,.13,h+.12),'Frame_Aluminium')
    for zz in (z,z+h):b.box((x,-.13,zz),(w+.12,.15,.06),'Frame_Aluminium')
    b.box((x,-.19,z-.07),(w+.28,.39,.10),'Slab_Edge')
    # Visible light-coloured reveals project beyond the pane, giving an actual recess.
    for xx in (-w/2-.09,w/2+.09):b.box((x+xx,-.055,z+h/2),(.12,.35,h+.22),'Plaster_Warm')

def balcony(b,x=0,z=0,w=3.0,variant=0):
    b.box((x,-.62,z),(w,1.4,.16),'Slab_Edge')
    for zz in (.15,1.1):b.beam((x-w/2,-1.28,z+zz),(x+w/2,-1.28,z+zz),.045)
    for i in range(13):
        xx=x-w/2+i*w/12;b.beam((xx,-1.28,z+.12),(xx,-1.28,z+1.1),.023)
    for sx in (-1,1):
        b.beam((x+sx*w/2,-1.28,z+1.1),(x+sx*w/2,0,z+1.1),.045)
        for j in range(1,5):b.beam((x+sx*w/2,-j*.25,z+.12),(x+sx*w/2,-j*.25,z+1.1),.023)
    window(b,x,z+.18,1.55,2.1,variant)
    if variant==2:b.box((x+w*.35,-.55,z+.30),(.40,.38,.46),'Ceramic')

def curtain(b,w=2.6,h=3.3):
    b.box((0,.22,h/2),(w,.12,h),'Interior_Dark')
    b.box((0,.09,.48),(w,.12,.94),'Cladding')
    b.box((0,-.01,h*.59),(w-.07,.035,h*.77),'Glass_Curtain')
    for x in (-w/2,w/2):b.box((x,-.06,h/2),(.065,.16,h),'Frame_Aluminium')
    for z in (0,h):b.box((0,-.06,z),(w,.16,.075),'Frame_Aluminium')
    b.box((0,.10,h-.12),(w,.13,.21),'Cladding')

def shopfront(b,w=3.6,h=3.7):
    b.box((0,.40,h/2),(w,.18,h),'Interior_Dark')
    for x in (-w*.32,w*.32):window(b,x,.28,w*.30,h-1.0,1,True)
    b.box((0,.0,1.6),(w*.29,.04,2.75),'Glass_Curtain')
    for x in (-w*.15,w*.15):b.box((x,-.08,1.6),(.055,.1,2.8),'Frame_Aluminium')
    b.beam((.15,-.15,1.0),(.15,-.15,1.65),.025,'Frame_Aluminium')
    b.box((0,-.10,h-.27),(w,.22,.52),'Sign_Face')
    b.box((0,-.5,.08),(w,1.3,.16),'Slab_Edge')

def tower(col,spec):
    w,d,h,cl,pitch=[spec[k] for k in ('width_m','depth_m','height_m','cladding_height_m','floor_pitch_m')]
    b=Batch();b.box((0,0,cl/2),(w,d,cl),'Cladding')
    # Fine lower facade grid, distinct from open upper floors.
    for x in [(-w/2+i*w/18) for i in range(19)]:
        for sy in (-1,1):b.box((x,sy*(d/2+.03),cl/2),(.10,.10,cl),'Frame_Aluminium')
    for y in [(-d/2+i*d/14) for i in range(15)]:
        for sx in (-1,1):b.box((sx*(w/2+.03),y,cl/2),(.10,.10,cl),'Frame_Aluminium')
    for z in [i*3.6 for i in range(int(cl/3.6)+1)]:
        b.box((0,-d/2-.03,z),(w,.12,.10),'Frame_Aluminium');b.box((0,d/2+.03,z),(w,.12,.10),'Frame_Aluminium')
        for sx in (-1,1):b.box((sx*w/2,0,z),(.12,d,.10),'Frame_Aluminium')
    base=b.make('LM_C01_Lower_Enclosure',col,.025)
    b=Batch();b.box((0,0,0),(w,d,.28),'Concrete')
    for x in [-w/2+.5+i*(w-1)/6 for i in range(7)]:
        for y in (-d/2+.5,0,d/2-.5):b.box((x,y,pitch/2),(.58,.65,pitch),'Concrete')
    b.box((w*.18,0,pitch/2),(w*.14,d*.22,pitch),'Concrete')
    floor=b.make('LM_C01_Construction_Floor_Module',col);floor.location.z=cl
    C['repeat'](floor,max(1,round((h-cl)/pitch)),(0,0,pitch))
    b=Batch()
    # Open screen mesh: widely spaced thin strips preserve actual openings.
    for sx in (-1,1):
        for y in [-d/2+i*d/10 for i in range(11)]:b.box((sx*(w/2+.18),y,(h+cl)/2),(.025,.065,h-cl),'Safety_Green')
        for j in range(int((h-cl)/.6)):
            z=cl+j*.6;b.box((sx*(w/2+.18),d*.24,z),(.025,d*.48,.035),'Safety_Green')
    b.box((0,0,h),(w+1.4,d+1.4,.38),'Concrete')
    for sy in (-1,1):b.box((0,sy*(d/2+.7),h+2.0),(w+1.4,.12,3.8),'Crane_Yellow')
    for sx in (-1,1):b.box((sx*(w/2+.7),0,h+2.0),(.12,d+1.4,3.8),'Crane_Yellow')
    b.make('LM_C01_Screens_Upper_Platform',col,.015)
    b=Batch();cx=2;cy=0;top=h+spec['crane_height_above_roof_m'];jz=top-4;left,right=spec['crane_jib_x_offsets_m'];mw=.7
    for sx in (-1,1):
        for sy in (-1,1):b.beam((cx+sx*mw,sy*mw,h-5),(cx+sx*mw,sy*mw,top),.12,'Crane_Yellow')
    for j in range(math.ceil((top-h+5)/2.4)):
        z=h-5+j*2.4
        for sy in (-1,1):b.beam((cx-mw,sy*mw,z),(cx+mw,sy*mw,min(z+2.4,top)),.08,'Crane_Yellow')
        for sx in (-1,1):b.beam((cx+sx*mw,-mw,z),(cx+sx*mw,mw,min(z+2.4,top)),.08,'Crane_Yellow')
    for yy,zz in [(-.7,0),(.7,0),(0,1.4)]:b.beam((left,yy,jz+zz),(right,yy,jz+zz),.12,'Crane_Yellow')
    n=math.ceil((right-left)/2.4)
    for j in range(n):
        x=left+j*(right-left)/n;xx=left+(j+1)*(right-left)/n
        for sy in (-1,1):b.beam((x,sy*.7,jz),(xx,0,jz+1.4),.07,'Crane_Yellow')
    b.beam((left+4,0,jz),(cx,0,top),.035,'Painted_Railing');b.beam((right-2,0,jz),(cx,0,top),.035,'Painted_Railing')
    b.box((right-3,0,jz-.6),(3.6,2,1.3),'Concrete');b.box((cx+1.8,0,jz-.6),(2.3,1.7,1.6),'Crane_Yellow')
    b.beam((left+12,0,jz),(left+12,0,jz-14),.035,'Painted_Railing');b.box((left+12,0,jz-14),(.35,.30,.65),'Painted_Railing')
    crane=b.make('LM_C01_Crane',col,.012)
    return base,crane

def prototypes():
    s=bpy.data.scenes.new('S02B2A_Internal_Asset_QA');col=bpy.data.collections.new('S02B2A_Prototype_Library');s.collection.children.link(col)
    cfg=json.loads((ROOT/'scripts/scene_config_stage_02b_2a.json').read_text())
    tower(col,cfg['construction'])
    for key,fn in [('Apartment_Window',lambda b:window(b)),('Balcony_Window',lambda b:balcony(b,variant=2)),('Commercial_Shopfront',lambda b:shopfront(b)),('Curtain_Wall',lambda b:curtain(b))]:
        b=Batch();fn(b);o=b.make('Module_'+key,col,.008);o.location.x=250
    b=Batch();b.box((0,.35,0),(3.8,.4,3.3),'Plaster_Ivory');window(b,0,-.7,1.5,1.8,0);o=b.make('Module_Apartment_Facade',col,.008);o.location.x=250
    # This scene is isolated and never linked into production.
    return s,col
if __name__=='__main__':prototypes()
