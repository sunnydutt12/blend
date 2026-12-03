"""Replace mapped primary architectural placeholders only; retain all anchors."""
import bpy,runpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[1]
H=runpy.run_path(str(ROOT/'scripts/02b2a_common.py'));C=H['C']
G=runpy.run_path(str(ROOT/'scripts/02b2a_generate_architecture.py'));Batch=G['Batch'];M=G['M']
BASE=C['R'];CFG=json.loads((ROOT/'scripts/scene_config_stage_02b_2a.json').read_text())

def landmark(id,anchor):
    col=bpy.data.collections.new('S02B2A_'+id);bpy.data.collections['S02B2A_Architecture'].children.link(col)
    root=bpy.data.objects.new('S02B2A_'+id+'_Anchor',None);col.objects.link(root);root.location=anchor;root['landmark_id']=id;root['anchor_policy']='unchanged from inherited model'
    return col,root

def parent_all(col,root):
    for o in col.objects:
        if o!=root and o.parent is None:o.parent=root

def apartment(e,i):
    col,root=landmark(f'LM_R{i+1:02d}',e['base_xyz_m']);w,d,h=e['size_xyz_m'];dx,dy,ww,dd,hh=e['wing'];family=i%3
    for part,(cx,cy,a,b,z) in enumerate([(0,0,w,d,h),(dx,dy,ww,dd,hh)]):
        bat=Batch();mat=['Plaster_Ivory','Plaster_Warm','Plaster_Cool'][family]
        bat.box((cx,cy,z/2),(a,b,z),mat);bat.box((cx,cy,.40),(a+.12,b+.12,.8),'Concrete')
        bat.make(f'LM_R{i+1:02d}_Shell_{part}',col,.045)
        floors=max(5,round(z/3.15));pitch=(z-1.1)/floors
        # Each facade is one linked repeated floor mesh, avoiding pane objects.
        for side,(span,rot,pos) in enumerate([(a,0,(cx,cy-b/2-.12,1.0)),(a,math.pi,(cx,cy+b/2+.12,1.0)),(b,-math.pi/2,(cx-a/2-.12,cy,1.0)),(b,math.pi/2,(cx+a/2+.12,cy,1.0))]):
            # Internal wing faces intersect the main mass; omit concealed modules.
            if part==1 and side in (2,0 if dy>=0 else 1):continue
            bat=Batch();bays=max(3,round(span/3.4));bay=span/bays
            for j in range(bays):
                x=-span/2+bay*(j+.5)
                if i in range(3,9):
                    # Far facade: dimensional outer frame, dark pane and central mullion.
                    bat.box((x,-.10,1.35),(min(1.8,bay*.65)+.16,.18,1.96),'Frame_Aluminium')
                    bat.box((x,-.205,1.35),(min(1.8,bay*.65),.025,1.8),'Glass_Residential')
                    bat.box((x,-.23,1.35),(.05,.035,1.8),'Frame_Aluminium')
                elif (j+family)%3==0 and side in (0,2) and part==0:
                    G['balcony'](bat,x,0,min(bay-.22,3.1),(j+i)%3)
                else:G['window'](bat,x,.55,min(1.7,bay*.60),min(1.9,pitch-.8),(j+i+side)%3)
            # Continuous floor trim and vertical pilaster ends, not painted lines.
            bat.box((0,.04,pitch-.15),(span,.16,.13),'Slab_Edge')
            for xx in (-span/2+.10,span/2-.10):bat.box((xx,.0,pitch/2),(.18,.18,pitch),mat)
            if family==1:bat.box((span*.19,.03,pitch/2),(.30,.14,pitch),'Plaster_Warm')
            o=bat.make(f'LM_R{i+1:02d}_Facade_{part}_{side}',col);o.location=pos;o.rotation_euler.z=rot;C['repeat'](o,floors,(0,0,pitch))
        bat=Batch();bat.box((cx,cy,z+.06),(a,b,.12),'Roofing')
        for sx in (-1,1):bat.box((cx+sx*(a/2-.12),cy,z+.54),(.24,b,1.08),'Plaster_Ivory')
        for sy in (-1,1):bat.box((cx,cy+sy*(b/2-.12),z+.54),(a,.24,1.08),'Plaster_Ivory')
        if part==0:
            bat.box((cx+a*.22,cy+b*.15,z+1.1),(4.3,5.1,2.2),'Plaster_Warm')
            bat.box((cx+a*.22,cy+b*.15,z+2.26),(4.6,5.4,.15),'Slab_Edge')
            for j in range(2 if i in (0,1,2,9,10) else 1):bat.cylinder((cx-a*.18+j*1.8,cy+b*.18,z+.15),.63,1.25,'Ceramic',16)
            # Sparse roof service condenser, no invented units on every balcony.
            bat.box((cx-a*.3,cy-b*.25,z+.45),(1.1,.55,.8),'Ceramic')
            for k in range(9):bat.box((cx-a*.3-.45+k*.11,cy-b*.25-.285,z+.45),(.025,.025,.63),'Frame_Aluminium')
        bat.make(f'LM_R{i+1:02d}_Roof_{part}',col,.025)
    parent_all(col,root)

def commercial(e,j):
    col,root=landmark(f'LM_C{j+2:02d}',e['base_xyz_m']);w,d,h=e['size_xyz_m'];glass=e['name']=='WESTGATE'
    masses=[(0,0,h/2,w,d,h)]+e['steps']
    for part,(cx,cy,cz,a,b,z) in enumerate(masses):
        bottom=cz-z/2;top=cz+z/2;bat=Batch();bat.box((cx,cy,cz),(a,b,z),'Cladding' if glass and part==0 else 'Plaster_Ivory')
        bat.make(f'LM_C{j+2:02d}_Shell_{part}',col,.045)
        # Avoid facades on thin roof slabs and buried portions of overlapping step masses.
        if z>5:
            for side,(span,rot,pos) in enumerate([(a,0,(cx,cy-b/2-.16,bottom)),(a,math.pi,(cx,cy+b/2+.16,bottom)),(b,-math.pi/2,(cx-a/2-.16,cy,bottom)),(b,math.pi/2,(cx+a/2+.16,cy,bottom))]):
                if part>0 and side in (1,2):continue
                bat=Batch();pitch=3.3 if glass and part==0 else 3.6;bays=max(2,round(span/(2.5 if glass and part==0 else 3.8)));bay=span/bays
                for k in range(bays):
                    x=-span/2+bay*(k+.5)
                    if glass and part==0:
                        sub=Batch();G['curtain'](sub,bay,pitch)
                        for v in sub.v:bat.v.append((v[0]+x,v[1],v[2]))
                        offset=len(bat.v)-len(sub.v);bat.f.extend(tuple(offset+i for i in f) for f in sub.f);bat.mi.extend(sub.mi)
                    else:G['window'](bat,x,.75,min(bay-.28,2.7),1.95,k,True)
                if not glass:bat.box((0,-.09,pitch-.15),(span,.22,.25),'Slab_Edge')
                o=bat.make(f'LM_C{j+2:02d}_Facade_{part}_{side}',col);o.location=(pos[0],pos[1],bottom+(.1 if glass else 3.7));o.rotation_euler.z=rot
                C['repeat'](o,max(1,int((z-(0 if glass else 3.7))/pitch)),(0,0,pitch))
        bat=Batch();bat.box((cx,cy,top+.05),(a,b,.10),'Roofing')
        for sx in (-1,1):bat.box((cx+sx*(a/2-.12),cy,top+.48),(.24,b,.96),'Cladding')
        for sy in (-1,1):bat.box((cx,cy+sy*(b/2-.12),top+.48),(a,.24,.96),'Cladding')
        bat.make(f'LM_C{j+2:02d}_Parapet_{part}',col,.025)
    # Shopfronts face the bridge (+X), with real recessed backing and blank sign boards.
    bat=Batch();n=max(3,round(d/3.8));bay=d/n
    for k in range(n):
        sub=Batch();G['shopfront'](sub,bay-.12,3.6);offset=len(bat.v);bat.v.extend((v[0]-d/2+bay*(k+.5),v[1],v[2]) for v in sub.v);bat.f.extend(tuple(offset+i for i in f) for f in sub.f);bat.mi.extend(sub.mi)
    o=bat.make(f'LM_C{j+2:02d}_Shopfronts_Signage',col);o.rotation_euler.z=math.pi/2;o.location=(w/2+.16,0,0)
    if glass:
        # Exact text is visible in reference 5; no invented brand names.
        data=bpy.data.curves.new('S02B2A_WESTGATE_Letters','FONT');data.body='WESTGATE';data.size=1.4;data.extrude=.025;data.align_x='CENTER';data.materials.append(M['Lettering'])
        o=bpy.data.objects.new('S02B2A_LM_C03_WESTGATE_Sign',data);col.objects.link(o);o.location=(w/2+.24,0,h+.2);o.rotation_euler=(math.pi/2,0,math.pi/2)
    parent_all(col,root)

def smaller(originals):
    for id,stem,anchor in [('LM_S01','Pavilion',[*BASE['pavilion']['center_xy_m'],0]),('LM_S02','Distant_Water_Tank',[*BASE['water_tank']['center_xy_m'],0])]:
        col,root=landmark(id,anchor)
        for old in originals:
            if not old.name.startswith('S02A_'+stem):continue
            # Bake inherited world placement into local asset vertices, preserving shape.
            m=old.data.copy();m.transform(Matrix.Translation(-Vector(anchor))@old.matrix_world);m.materials.clear();m.materials.append(M['Plaster_Ivory'])
            o=bpy.data.objects.new('S02B2A_'+id+'_'+old.name[5:],m);col.objects.link(o);C['bevel'](o,.025,2)
        if id=='LM_S01':
            bat=Batch();p=BASE['pavilion'];w,d,h=p['size_xyz_m'];rise=p['roof_rise_m']
            for yy in (-d/2,-d*.25,0,d*.25,d/2):
                for i in range(32):
                    t=i*math.pi/32;tt=(i+1)*math.pi/32
                    bat.beam((w/2*math.cos(t),yy,h+rise*math.sin(t)+.32),(w/2*math.cos(tt),yy,h+rise*math.sin(tt)+.32),.13,'Slab_Edge')
            for x in (-w*.35,0,w*.35):bat.cylinder((x,0,h+rise+.32),.10,.65,'Plaster_Ivory',10)
            bat.make('LM_S01_Roof_Ribs',col,.015)
        parent_all(col,root)

def place():
    s=bpy.context.scene;checkpoint=H['read']('stage_02b_2a_checkpoint.json')
    assert H['protected'](s)==checkpoint['protected_geometry']
    assert not bpy.data.collections.get('S02B2A_Architecture'),'Stage already placed; reopen v001 for deterministic rebuild'
    col=bpy.data.collections.new('S02B2A_Architecture');s.collection.children.link(col)
    originals=[bpy.data.objects[n] for n in H['REPLACE'] if n in bpy.data.objects]
    towercol,root=landmark('LM_C01',[*CFG['construction']['center_xy_m'],0]);G['tower'](towercol,CFG['construction']);parent_all(towercol,root)
    for i,e in enumerate(BASE['apartments']):apartment(e,i)
    for j,e in enumerate(BASE['commercial']):commercial(e,j)
    smaller(originals)
    bpy.data.batch_remove(ids=set(originals))
    s['stage_02b_2a']='Architecture implementation, awaiting review'
    bpy.context.view_layer.update()
    assert H['protected'](s)==checkpoint['protected_geometry']
    assert H['material_digest'](s)==checkpoint['protected_materials']
    assert H['R']['camera_state'](s)==checkpoint['cameras']
    assert H['R']['lighting'](s)==checkpoint['lighting']
    q=H['read']('stage_02b_2a_internal_qa.json');q.update(status='VISUALLY_INSPECTED_BEFORE_PLACEMENT',corrections=['Recessed facade pane was occluded by backing: backing moved behind glazing, re-rendered and verified.','Full tower view widened to include crane; shopfront and glass module framed fully.'],limitations=['Glass uses opaque thin-pane EEVEE approximation; full refraction/interiors are deferred.','Neutral QA has a simple world; production surrounding geometry supplies additional visual context.']);H['write']('stage_02b_2a_internal_qa.json',q)
    print('Saved',H['save']());print(json.dumps(C['metrics'](s)))
if __name__=='__main__':place()
