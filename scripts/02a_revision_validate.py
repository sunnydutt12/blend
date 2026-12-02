"""Stage 02A-R review renders, annotations, three-panel comparisons and metrics.

Execute via MCP after the refinement build. Original Stage 02A images untouched.
All scene renders are 960x540 EEVEE, 32 samples. Derived comparison canvases have
three full-size panels and a separate title strip, never photographic scene planes.
"""
import bpy,gpu,json,math,time
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'scripts/scene_config.json').read_text());R=CFG['refinement']
OUT=ROOT/'previews/stage_02a_revision';OUT.mkdir(parents=True,exist_ok=True)
MET=ROOT/'documentation/stage_02a_revision_performance.json'
FONT={
'A':'01110/10001/10001/11111/10001/10001/10001','B':'11110/10001/10001/11110/10001/10001/11110',
'C':'01111/10000/10000/10000/10000/10000/01111','D':'11110/10001/10001/10001/10001/10001/11110',
'E':'11111/10000/10000/11110/10000/10000/11111','F':'11111/10000/10000/11110/10000/10000/10000',
'G':'01111/10000/10000/10111/10001/10001/01111','H':'10001/10001/10001/11111/10001/10001/10001',
'I':'11111/00100/00100/00100/00100/00100/11111','J':'00111/00010/00010/00010/10010/10010/01100',
'K':'10001/10010/10100/11000/10100/10010/10001','L':'10000/10000/10000/10000/10000/10000/11111',
'M':'10001/11011/10101/10101/10001/10001/10001','N':'10001/11001/10101/10011/10001/10001/10001',
'O':'01110/10001/10001/10001/10001/10001/01110','P':'11110/10001/10001/11110/10000/10000/10000',
'Q':'01110/10001/10001/10001/10101/10010/01101','R':'11110/10001/10001/11110/10100/10010/10001',
'S':'01111/10000/10000/01110/00001/00001/11110','T':'11111/00100/00100/00100/00100/00100/00100',
'U':'10001/10001/10001/10001/10001/10001/01110','V':'10001/10001/10001/10001/10001/01010/00100',
'W':'10001/10001/10001/10101/10101/10101/01010','X':'10001/10001/01010/00100/01010/10001/10001',
'Y':'10001/10001/01010/00100/00100/00100/00100','Z':'11111/00001/00010/00100/01000/10000/11111',
'0':'01110/10001/10011/10101/11001/10001/01110','1':'00100/01100/00100/00100/00100/00100/01110',
'2':'01110/10001/00001/00010/00100/01000/11111','3':'11110/00001/00001/01110/00001/00001/11110',
'4':'00010/00110/01010/10010/11111/00010/00010','5':'11111/10000/10000/11110/00001/00001/11110',
'6':'01110/10000/10000/11110/10001/10001/01110','7':'11111/00001/00010/00100/01000/01000/01000',
'8':'01110/10001/10001/01110/10001/10001/01110','9':'01110/10001/10001/01111/00001/00001/01110',
'-':'00000/00000/00000/11111/00000/00000/00000','.':'00000/00000/00000/00000/00000/00100/00100',
':':'00000/00100/00100/00000/00100/00100/00000','+':'00000/00100/00100/11111/00100/00100/00000',
'/':'00001/00010/00100/01000/10000/00000/00000',' ':'00000/00000/00000/00000/00000/00000/00000'}


def text(canvas,label,x,y,scale=2,color=(.95,.95,.95,1)):
    for char in label.upper():
        rows=FONT.get(char,FONT[' ']).split('/')
        for j,row in enumerate(rows):
            for i,v in enumerate(row):
                if v=='1':
                    xx=x+i*scale;yy=y+j*scale
                    if 0<=xx<canvas.shape[1]-scale and 0<=yy<canvas.shape[0]-scale:canvas[yy:yy+scale,xx:xx+scale]=color
        x+=6*scale


def read_image(path,width=None,height=None):
    im=bpy.data.images.load(str(path),check_existing=False);w,h=im.size
    values=np.empty(w*h*4,np.float32);im.pixels.foreach_get(values);values=values.reshape(h,w,4)[::-1].copy();bpy.data.images.remove(im)
    if width:
        xx=np.minimum((np.arange(width)+.5)*w/width,w-1).astype(int);yy=np.minimum((np.arange(height)+.5)*h/height,h-1).astype(int)
        values=values[yy[:,None],xx[None,:]]
    return values


def save_image(path,values):
    h,w=values.shape[:2];im=bpy.data.images.new('Review_Canvas',width=w,height=h,alpha=False)
    im.pixels.foreach_set(values[::-1].copy().ravel());im.filepath_raw=str(path);im.file_format='PNG';im.save();bpy.data.images.remove(im)


def line(canvas,a,b,color=(1,.2,.05,1),width=2):
    ax,ay=a;bx,by=b;n=max(1,int(max(abs(bx-ax),abs(by-ay))))
    for t in np.linspace(0,1,n+1):
        x=int(ax+(bx-ax)*t);y=int(ay+(by-ay)*t)
        if width<=x<canvas.shape[1]-width and width<=y<canvas.shape[0]-width:canvas[y-width:y+width+1,x-width:x+width+1]=color


def make_diagnostics():
    name='S02A_Diagnostics';old=bpy.data.collections.get(name)
    if old:
        for o in list(old.objects):bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.collections.remove(old)
    col=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(col)
    t=R['construction'];x,y=t['center_xy_m'];h=t['height_m'];p=R['pylons'];py=p['y_positions_m'][2]
    l=R['streetlights'];ly=l['first_y_m']+12*l['spacing_m'];lh=l['pole_height_m']
    specs=R.get('diagnostic_cameras',[
        {'name':'DIAG_Full_Environment_Overview','position':[750,-900,1300],'target':[0,300,0],'ortho_scale':2000},
        {'name':'DIAG_Road_Cross_Section','position':[25,-480,18],'target':[0,-432,7],'lens_mm':42},
        {'name':'DIAG_Service_Road_And_Piers','position':[-34,-420,5.5],'target':[-5,-350,5],'lens_mm':32},
        {'name':'DIAG_Streetlight_Closeup','position':[-13,ly-18,15],'target':[0,ly,8+lh/2],'lens_mm':40},
        {'name':'DIAG_Construction_Silhouette','position':[x+170,y-300,100],'target':[x,y,h*.55],'lens_mm':32},
        {'name':'DIAG_Transmission_Silhouette','position':[p['x_m']+45,py-100,32],'target':[p['x_m'],py,30],'lens_mm':35}])
    for s in specs:
        d=bpy.data.cameras.new(s['name']);o=bpy.data.objects.new(s['name'],d);col.objects.link(o);o.location=s['position'];o.rotation_euler=(Vector(s['target'])-o.location).to_track_quat('-Z','Y').to_euler();d.clip_end=6000;d.clip_start=.1
        if 'ortho_scale' in s:d.type='ORTHO';d.ortho_scale=s['ortho_scale']
        else:d.lens=s['lens_mm']
    R['diagnostic_cameras']=specs
    (ROOT/'scripts/scene_config.json').write_text(json.dumps(CFG,indent=2)+'\n')
    return specs


def collect_metrics():
    scene=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();unique={o.data for o in scene.objects if o.type=='MESH'};tris=verts=polys=0
    for o in scene.objects:
        if o.type not in ('MESH','CURVE'):continue
        ev=o.evaluated_get(dg);m=ev.to_mesh()
        if m:
            m.calc_loop_triangles();tris+=len(m.loop_triangles);verts+=len(m.vertices);polys+=len(m.polygons);ev.to_mesh_clear()
    checks={'deck_1500m':abs(bpy.data.objects['S02A_Elevated_Deck'].dimensions.y-1500)<.01,
            'two_three_lane_carriageways':sum(o.get('lane_count')==3 for o in scene.objects)==2,
            'four_dashed_rows':sum('LaneSeparator_' in o.name for o in scene.objects)==4,
            'seven_reference_cameras':sum(o.type=='CAMERA' and o.name.startswith('REF_') for o in scene.objects)==7,
            'no_animation':not any(o.animation_data for o in scene.objects),
            'streetlights_have_no_light_sources':all(o.data.type=='SUN' for o in scene.objects if o.type=='LIGHT'),
            'no_solid_upper_construction_block':'S02A_Construction_Tower' not in scene.objects,
            'metric_units':scene.unit_settings.system=='METRIC' and scene.unit_settings.scale_length==1}
    for name in ('REF_04_Top_Down_90deg','REF_04P_Top_Down_Perspective'):
        o=bpy.data.objects[name];direction=o.rotation_euler.to_quaternion()@Vector((0,0,-1));checks[name+'_vertical']=abs(direction.x)<1e-6 and abs(direction.y)<1e-6 and direction.z<-.99999
    data={'object_count':len(scene.objects),'mesh_objects':sum(o.type=='MESH' for o in scene.objects),'unique_meshes':len(unique),
          'unique_source_vertices':sum(len(m.vertices) for m in unique),'evaluated_triangles':tris,'evaluated_vertices':verts,'evaluated_polygons':polys,
          'gpu':{'renderer':gpu.platform.renderer_get(),'vendor':gpu.platform.vendor_get(),'backend':gpu.platform.backend_type_get(),
                 'vram_reported':'8 GB Radeon Pro 5500M (macOS hardware report retained from Stage 02A)','free_vram':'not available from inspected APIs'},
          'checks':checks,'settings':{'resolution':[960,540],'samples':32,'engine':scene.render.engine}}
    assert all(checks.values()),checks
    return data


def render(name,filename):
    s=bpy.context.scene;s.camera=bpy.data.objects[name];s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=100;s.eevee.taa_render_samples=32
    s.render.filepath=str(OUT/filename);t=time.perf_counter();bpy.ops.render.render(write_still=True);dt=time.perf_counter()-t
    return {'camera':name,'file':str((OUT/filename).relative_to(ROOT)),'seconds_wall_including_write':dt}


def comparisons():
    for i in range(6):
        tiles=[read_image(ROOT/f'references/{i}.png',960,540),read_image(ROOT/f'previews/stage_02a/ref_{i:02d}_greybox.png',960,540),read_image(OUT/f'ref_{i:02d}_refined.png',960,540)]
        canvas=np.ones((572,2880,4),np.float32);canvas[:32,:,:3]=.035;canvas[32:]=np.concatenate(tiles,axis=1)
        for k,title in enumerate((f'REFERENCE {i}.PNG','BASELINE STAGE 02A V005','REFINED STAGE 02A-R')):text(canvas,title,k*960+15,9,2)
        save_image(OUT/f'ref_{i:02d}_three_panel.png',canvas)
    tiles=[read_image(ROOT/'references/4.png',960,540),read_image(ROOT/'previews/stage_02a/ref_04_greybox.png',960,540),read_image(OUT/'ref_04p_perspective.png',960,540)]
    canvas=np.ones((572,2880,4),np.float32);canvas[:32,:,:3]=.035;canvas[32:]=np.concatenate(tiles,axis=1)
    for k,title in enumerate(('REFERENCE 4.PNG','BASELINE ORTHOGRAPHIC','REFINED VERTICAL PERSPECTIVE')):text(canvas,title,k*960+15,9,2)
    save_image(OUT/'ref_04p_three_panel.png',canvas)


def annotate_overview():
    a=read_image(OUT/'diag_full_environment.png');cam=bpy.data.objects['DIAG_Full_Environment_Overview'];s=bpy.context.scene
    tx,ty=R['construction']['center_xy_m'];px,py=R['pavilion']['center_xy_m'];wx,wy,_=R['commercial'][1]['base_xyz_m']
    labels=[('01 MAIN DECK START -450',(0,-450,8)),('02 MAIN DECK END +1050',(0,1050,8)),
            ('03 CONSTRUCTION / CRANE',(tx,ty,R['construction']['height_m'])),
            ('04 PAVILION',(px,py,11)),('05 WESTGATE',(wx,wy,38)),
            ('06 POWER CORRIDOR',(R['pylons']['x_m'],R['pylons']['y_positions_m'][2],30))]
    a[:28,:,:3]=.035;text(a,'STAGE 02A-R - SHARED ENVIRONMENT OVERVIEW',12,8,2)
    for i,(label,xyz) in enumerate(labels):
        p=world_to_camera_view(s,cam,Vector(xyz));xy=(int(p.x*960),int((1-p.y)*540));yy=42+i*31
        line(a,(260,yy+7),xy,width=1);a[yy-3:yy+20,8:260,:3]=.035;text(a,label,14,yy,1)
        for dx,dy in [(-5,0),(5,0),(0,-5),(0,5)]:line(a,xy,(xy[0]+dx,xy[1]+dy),width=1)
    def pix(v):
        p=world_to_camera_view(s,cam,Vector(v));return (p.x*960,(1-p.y)*540)
    pts=[pix((x,y,9)) for x,y in [(-12,-350),(12,-350),(12,650),(-12,650)]]
    for i in range(4):line(a,pts[i],pts[(i+1)%4],color=(.1,.8,1,1),width=1)
    a[505:540,:,:3]=.035;text(a,'CYAN: CANDIDATE 1000 M DETAIL REGION - NOT FINALISED',12,512,2)
    save_image(OUT/'diag_full_environment_annotated.png',a)


def export_control_overlays():
    metrics=json.loads((ROOT/'documentation/camera_alignment_metrics.json').read_text())
    cp=json.loads((ROOT/'documentation/camera_control_points.json').read_text())
    for key,view in metrics['refined']['views'].items():
        a=read_image(OUT/f'ref_{int(key):02d}_refined.png')
        for n,c in enumerate(view['controls']):
            u,v=c['observed_uv'];x,y=int(u*960),int(v*540);pu,pv=c['projected_uv'];xx,yy=int(pu*960),int(pv*540)
            line(a,(x,y),(xx,yy),color=(1,.35,.1,1),width=1)
            line(a,(x-3,y),(x+3,y),color=(.1,1,.1,1),width=1);line(a,(x,y-3),(x,y+3),color=(.1,1,.1,1),width=1)
            line(a,(xx-3,yy-3),(xx+3,yy+3),color=(1,.2,.1,1),width=1)
        a[:20,:,:3]=.035;text(a,'GREEN: OBSERVED - RED: PROJECTED - ORANGE: RESIDUAL',8,6,1)
        save_image(OUT/f'ref_{int(key):02d}_controls.png',a)


def run():
    make_diagnostics();bpy.context.view_layer.update();metrics=collect_metrics();records=[]
    for i,e in enumerate(CFG['cameras']):records.append(render(e['name'],f'ref_{i:02d}_refined.png'))
    records.append(render('REF_04P_Top_Down_Perspective','ref_04p_perspective.png'))
    for name,file in [('DIAG_Full_Environment_Overview','diag_full_environment.png'),('DIAG_Road_Cross_Section','diag_road_cross_section.png'),
                      ('DIAG_Service_Road_And_Piers','diag_service_road_piers.png'),('DIAG_Streetlight_Closeup','diag_streetlight.png'),
                      ('DIAG_Construction_Silhouette','diag_construction_silhouette.png'),('DIAG_Transmission_Silhouette','diag_transmission_silhouette.png')]:records.append(render(name,file))
    baseline=json.loads((ROOT/'documentation/stage_02a_metrics.json').read_text())
    metrics.update(renders=records,reference_camera_average_seconds=sum(x['seconds_wall_including_write'] for x in records[:6])/6,
                   all_camera_average_seconds=sum(x['seconds_wall_including_write'] for x in records)/len(records),
                   baseline_reference_average_seconds=sum(x['seconds_wall_including_write'] for x in baseline['renders'].values())/6,
                   baseline_scene=baseline['scene'],timing_caveat='Wall time including PNG write; warm caches and system load vary; not a final-production performance forecast.')
    MET.write_text(json.dumps(metrics,indent=2)+'\n');comparisons();annotate_overview();export_control_overlays()
    bpy.context.scene.camera=bpy.data.objects['REF_03_Centred_Axial']
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.type='SOLID';area.spaces.active.shading.color_type='MATERIAL'
    print(json.dumps({'objects':metrics['object_count'],'unique_meshes':metrics['unique_meshes'],'triangles':metrics['evaluated_triangles'],'six_camera_average_seconds':metrics['reference_camera_average_seconds'],'render_count':len(records)}))
    return metrics


if __name__=='__main__':run()
