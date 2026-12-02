"""Stage 2A only. Execute through Blender MCP using runpy.run_path().

Owns S02A_* collections only. Rebuilds their contents without duplicates.
Defaults are removed only when matching Blender's unmodified startup objects.
Saves to a new incremented work revision; never overwrites an existing blend.
"""
import bpy
from mathutils import Vector
from pathlib import Path
import json
import math
import random
import time

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "scripts/scene_config.json").read_text())
ROAD = CFG["road"]
RNG = random.Random(CFG["seed"])
PREFIX = "S02A_"
COLS = {}
MATS = {}
LANDMARKS = []


def material(name, color):
    mat = bpy.data.materials.get(PREFIX + name) or bpy.data.materials.new(PREFIX + name)
    mat.use_nodes = True
    mat.diffuse_color = (*color, 1)
    node = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    node.inputs["Base Color"].default_value = (*color, 1)
    node.inputs["Roughness"].default_value = 0.85
    MATS[name] = mat
    return mat


def collection(name):
    col = bpy.data.collections.new(PREFIX + name)
    bpy.context.scene.collection.children.link(col)
    COLS[name] = col
    return col


def mesh_object(name, vertices, faces, col, mat):
    mesh = bpy.data.meshes.new(PREFIX + name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(PREFIX + name, mesh)
    COLS[col].objects.link(obj)
    mesh.materials.append(MATS[mat])
    return obj


def box(name, loc, size, col="Landmarks", mat="Building"):
    x, y, z = [v / 2 for v in size]
    verts = [(-x,-y,-z),(-x,-y,z),(-x,y,-z),(-x,y,z),
             (x,-y,-z),(x,-y,z),(x,y,-z),(x,y,z)]
    obj = mesh_object(name, verts, [(0,4,6,2),(1,3,7,5),(0,1,5,4),
                                  (2,6,7,3),(0,2,3,1),(4,5,7,6)], col, mat)
    obj.location = loc
    return obj


def repeat(obj, count, offset):
    mod = obj.modifiers.new("Editable linked repetition", "ARRAY")
    mod.count = int(count)
    mod.use_relative_offset = False
    mod.use_constant_offset = True
    mod.constant_offset_displace = offset
    return obj


def beam(name, a, b, width=0.15, col="Infrastructure", mat="Metal"):
    a, b = Vector(a), Vector(b)
    obj = box(name, (a+b)/2, (width,width,(b-a).length), col, mat)
    obj.rotation_euler = (b-a).to_track_quat("Z", "Y").to_euler()
    return obj


def cylinder(name, loc, radius, depth, col="Infrastructure", mat="Metal", sides=12):
    verts = [(radius*math.cos(i*2*math.pi/sides),radius*math.sin(i*2*math.pi/sides),z)
             for z in (-depth/2,depth/2) for i in range(sides)]
    faces = [tuple(reversed(range(sides))),tuple(range(sides,2*sides))]
    faces += [(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
    obj=mesh_object(name,verts,faces,col,mat)
    obj.location=loc
    return obj


def landmark(name, loc, size, refs, mat="Building", category="building"):
    obj=box(name,(loc[0],loc[1],loc[2]+size[2]/2),size,mat=mat)
    obj["reference_images"] = ", ".join(refs)
    obj["dimension_status"] = "provisional estimate"
    LANDMARKS.append({"name":name,"base_xyz_m":list(loc),"dimensions_xyz_m":list(size),
                      "references":refs,"category":category,"status":"provisional estimate",
                      "extent_scope":"named primary mass; secondary wings/roof/bowl may extend beyond this box"})
    return obj


def barrier(name,x,width,height):
    # Continuous tapered concrete cross section. Stripe assignment occurs on faces.
    z=ROAD["deck_top"]
    profile=[(-width/2,0),(width/2,0),(width*.25,height*.45),
             (width*.20,height),(-width*.20,height),(-width*.25,height*.45)]
    verts=[(px,py,pz) for py in (0,2) for px,pz in profile]
    n=len(profile)
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    obj=mesh_object(name,verts,faces,"Road","BarrierStripe")
    obj.location=(x,ROAD["y_start"],z)
    repeat(obj,math.ceil(ROAD["length"]/2),(0,2,0))
    return obj


def setup():
    for col in list(bpy.data.collections):
        if col.name.startswith(PREFIX):
            for obj in list(col.objects):
                bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.collections.remove(col)
    # Avoid deleting user additions. Only remove unmodified startup objects.
    defaults={"Cube":("MESH",(0,0,0)),"Camera":("CAMERA",(7.35889,-6.92579,4.95831)),
              "Light":("LIGHT",(4.07625,1.00545,5.90386))}
    for name,(kind,loc) in defaults.items():
        obj=bpy.data.objects.get(name)
        if obj and obj.type==kind and (obj.location-Vector(loc)).length<.02 and not obj.animation_data:
            bpy.data.objects.remove(obj,do_unlink=True)
    for name in ("Road","Supports","Ground","Landmarks","Vegetation","Infrastructure","Cameras","Lighting"):
        collection(name)
    for name,color in {"Asphalt":(.075,.085,.095),"Concrete":(.43,.44,.43),
                       "Marking":(.85,.85,.79),"Building":(.47,.49,.50),
                       "Apartment":(.62,.61,.56),"Construction":(.37,.36,.30),
                       "GlassMass":(.19,.26,.28),"Vegetation":(.18,.27,.17),
                       "Metal":(.22,.25,.27),"Ground":(.30,.32,.29),
                       "White":(.82,.81,.75),"Black":(.025,.03,.035)}.items():
        material(name,color)
    mat=material("BarrierStripe",(.8,.8,.75))
    nt=mat.node_tree
    for node in list(nt.nodes):
        if node.type not in {"BSDF_PRINCIPLED","OUTPUT_MATERIAL"}:
            nt.nodes.remove(node)
    # World-space procedural alternating black/white, angled across the face.
    tex=nt.nodes.new("ShaderNodeTexCoord")
    sep=nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tex.outputs["Object"],sep.inputs[0])
    add=nt.nodes.new("ShaderNodeMath");add.operation="ADD"
    nt.links.new(sep.outputs["Y"],add.inputs[0]);nt.links.new(sep.outputs["Z"],add.inputs[1])
    ping=nt.nodes.new("ShaderNodeMath");ping.operation="PINGPONG";ping.inputs[1].default_value=1
    nt.links.new(add.outputs[0],ping.inputs[0])
    step=nt.nodes.new("ShaderNodeMath");step.operation="GREATER_THAN";step.inputs[1].default_value=.5
    nt.links.new(ping.outputs[0],step.inputs[0])
    ramp=nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color=(.02,.025,.03,1)
    ramp.color_ramp.elements[1].color=(.85,.85,.8,1)
    nt.links.new(step.outputs[0],ramp.inputs[0])
    bsdf=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED")
    nt.links.new(ramp.outputs[0],bsdf.inputs["Base Color"])
    scene=bpy.context.scene
    scene.unit_settings.system="METRIC";scene.unit_settings.scale_length=1
    scene.render.engine=CFG["production"]["engine"]
    scene.render.resolution_x=960;scene.render.resolution_y=540;scene.render.resolution_percentage=100
    scene.render.fps=24;scene.frame_start=1;scene.frame_end=960;scene.frame_set(1)
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGB"
    scene.eevee.taa_render_samples=CFG["stage_2a"]["render_samples"]
    scene.world=bpy.data.worlds.get(PREFIX+"Daylight") or bpy.data.worlds.new(PREFIX+"Daylight")
    scene.world.use_nodes=True
    bg=next(n for n in scene.world.node_tree.nodes if n.type=="BACKGROUND")
    bg.inputs["Color"].default_value=(.55,.65,.75,1);bg.inputs["Strength"].default_value=.65
    sun_data=bpy.data.lights.new(PREFIX+"Daylight_Sun","SUN");sun_data.energy=2.0;sun_data.angle=.15
    sun=bpy.data.objects.new(PREFIX+"Daylight_Sun",sun_data);COLS["Lighting"].objects.link(sun)
    sun.rotation_euler=(math.radians(28),math.radians(-25),math.radians(-35))
    scene["stage"]="2A greybox - awaiting approval";scene["seed"]=CFG["seed"]


def roads():
    r=ROAD;length=r["length"];mid=r["y_start"]+length/2;z=r["deck_top"]
    half=r["median_width"]/2;running=3*r["lane_width"]
    inner=half+r["edge_margin"];outer=inner+running
    deck_width=2*(outer+r["edge_margin"]+r["barrier_width"])
    box("Ground",(0,mid,-.18),(1000,2600,.3),"Ground","Ground")
    box("Elevated_Deck",(0,mid,z-r["deck_thickness"]/2),(deck_width,length,r["deck_thickness"]),"Road","Concrete")
    for sign,label in [(-1,"Hero_NegX"),(1,"Reverse_PosX")]:
        road=box(label+"_ThreeLanes",(sign*(half+(running+2*r["edge_margin"])/2),mid,z+.015),
                 (running+2*r["edge_margin"],length,.03),"Road","Asphalt")
        road["lane_count"]=3
        road["lane_width_m"]=r["lane_width"]
        for j in (1,2):
            stripe=box(label+"_LaneSeparator_"+str(j),(sign*(inner+j*r["lane_width"]),r["y_start"]+2,z+.04),
                       (r["marking_width"],r["dash_length"],.012),"Road","Marking")
            repeat(stripe,int(length/r["dash_pitch"]),(0,r["dash_pitch"],0))
        for tag,x in [("Inner",half+.08),("Outer",outer+.08)]:
            box(label+"_SolidEdge_"+tag,(sign*x,mid,z+.04),(.10,length,.012),"Road","Marking")
        barrier(label+"_OuterBarrier",sign*(outer+r["edge_margin"]+r["barrier_width"]/2),r["barrier_width"],r["barrier_height"])
        box(label+"_ServiceRoad",(sign*r["service_road_center_x_abs"],mid,.015),(r["service_road_width"],length,.05),"Ground","Asphalt")
        for x in r["pavement_centers_x_abs"]:
            box(label+"_Pavement_"+str(x),(sign*x,mid,.13),(2,length,.25),"Ground","Concrete")
        col=box(label+"_Pier",(sign*5,r["y_start"]+15,3.2),(1.5,2.1,6.4),"Supports","Concrete")
        repeat(col,math.ceil(length/r["pier_spacing"]),(0,r["pier_spacing"],0))
        cap=box(label+"_PierCap",(sign*5,r["y_start"]+15,6.6),(10,2.6,.8),"Supports","Concrete")
        repeat(cap,math.ceil(length/r["pier_spacing"]),(0,r["pier_spacing"],0))
    barrier("Central_Concrete_Divider",0,r["median_width"],.85)
    for i,y in enumerate(range(int(r["y_start"])+16,int(r["y_start"]+length),int(r["light_spacing"]))):
        pole=cylinder("Streetlight_%02d_Pole"%i,(0,y,z+5),.085,10)
        for sign in (-1,1):
            beam("Streetlight_%02d_Arm_%d"%(i,sign),(0,y,z+9.35),(sign*3.3,y,z+10),.09)
            box("Streetlight_%02d_OffFixture_%d"%(i,sign),(sign*3.3,y,z+10),(.85,.25,.12),"Infrastructure","White")
        pole["switched_off"]=True
    return deck_width


def landmarks():
    refs=["0.png","1.png","2.png","3.png"]
    tower=CFG["landmark_parameters"]["construction_tower"]
    tx,ty,_=tower["base_xyz_m"];th=tower["height_m"];clad=tower["cladding_height_m"]
    landmark("Construction_Tower",(tx,ty,0),(tower["width_m"],tower["depth_m"],th),refs,"Construction")
    box("Tower_Clad_LowerMass",(tx,ty,clad/2),(30,33,clad),mat="GlassMass")
    for z in range(int(clad)+1,int(th),4):
        box("Tower_Slab_%d"%z,(tx,ty,z),(30,33,.45),mat="Concrete")
    for dx in (-13,0,13):
        for dy in (-14,14):
            box("Tower_Column_%d_%d"%(dx,dy),(tx+dx,ty+dy,(th+clad)/2),(1,1,th-clad),mat="Construction")
    beam("Crane_Mast",(tx,ty,th-5),(tx,ty,th+25),.8)
    beam("Crane_Jib",(tx-31,ty,th+21),(tx+37,ty,th+21),.65)
    beam("Crane_Hook",(tx+32,ty,th+21),(tx+32,ty,th+11),.08)
    LANDMARKS.append({"name":"Construction_Crane","base_xyz_m":[tx,ty,th-5],
                      "dimensions_xyz_m":[68,0.8,30],"references":refs,
                      "category":"crane assembly","status":"provisional estimate"})
    for i,y in enumerate(range(-120,640,66)):
        x=45+(i%3)*2;h=35+(i%4)*3
        landmark("East_Apartment_%02d"%i,(x,y,0),(30,39,h),["0.png","1.png","2.png","3.png","4.png","5.png"],"Apartment")
        box("East_Apartment_Wing_%02d"%i,(x+12,y+13,h*.43),(18,20,h*.86),mat="Apartment")
    for i,y in enumerate((-350,-265,-205)):
        landmark("West_Apartment_%02d"%i,(-72,y,0),(28,35,51-i*4),["5.png"],"Apartment")
    landmark("West_Commercial_Frontage",(-48,-165,0),(25,36,19),["1.png","2.png","5.png"],"Apartment")
    landmark("WESTGATE",(-70,-150,0),(36,30,36),["5.png"],"GlassMass")
    landmark("White_Ornamental_Pavilion",(-35,-30,0),(19,14,8),["0.png","1.png","2.png","3.png","4.png"],"White","pavilion")
    # A simple barrel roof conveys the pavilion silhouette without architectural detail.
    for i in range(9):
        x=-35+(i-4)*2.2;h=8+3.5*math.sqrt(max(0,1-((i-4)/4.5)**2))
        box("Pavilion_Roof_%02d"%i,(x,-30,h),(2.3,15,.65),mat="White")
    landmark("Distant_Water_Tank",(-25,-640,0),(4,4,25),["5.png"],"White","water tank")
    cylinder("Water_Tank_Bowl",(-25,-640,28),8,6,"Landmarks","White",16)
    for i in range(95):
        x=RNG.choice((-1,1))*RNG.uniform(115,420);y=RNG.uniform(-850,1300)
        h=RNG.uniform(12,65)
        box("Skyline_LOD_%03d"%i,(x,y,h/2),(RNG.uniform(14,32),RNG.uniform(16,35),h),mat="Building")
    LANDMARKS.append({"name":"Distant_Skyline_Zone","base_xyz_m":[0,300,0],"dimensions_xyz_m":[850,2150,65],"references":["0.png","1.png","2.png","3.png","5.png"],"category":"instanced/simple masses","status":"provisional estimate"})


def vegetation():
    # Shared low-poly editable crown mesh, with deterministic instance placement.
    verts=[(math.cos(i*math.tau/8)*rr,math.sin(i*math.tau/8)*rr,z)
           for z,rr in [(-.7,.5),(0,1),(.8,.55)] for i in range(8)]
    faces=[tuple(reversed(range(8))),tuple(range(16,24))]
    faces += [(j*8+i,j*8+(i+1)%8,(j+1)*8+(i+1)%8,(j+1)*8+i) for j in range(2) for i in range(8)]
    prototype=mesh_object("TreeZone_Crown_000",verts,faces,"Vegetation","Vegetation")
    for sign in (-1,1):
        for row in CFG["tree_zone_rows_x_abs"]:
            for i,y in enumerate(range(-440,1050,13)):
                obj=prototype if sign==-1 and row==CFG["tree_zone_rows_x_abs"][0] and i==0 else bpy.data.objects.new(PREFIX+"TreeZone_%d_%d_%03d"%(sign,row,i),prototype.data)
                if obj!=prototype:COLS["Vegetation"].objects.link(obj)
                obj.location=(sign*(row+RNG.uniform(-2,2)),y+RNG.uniform(-4,4),RNG.uniform(5,8))
                obj.scale=(RNG.uniform(3,5),RNG.uniform(4,6),RNG.uniform(4,6))
    LANDMARKS.append({"name":"Roadside_Tree_Zones","base_xyz_m":[0,300,0],"dimensions_xyz_m":[74,1500,14],"references":["0.png","1.png","2.png","3.png","4.png","5.png"],"category":"linked low-poly crown placeholders","status":"provisional estimate"})


def power():
    ys=list(range(-350,1051,180));x=30
    for k,y in enumerate(ys):
        h=55;levels=[(0,4.3),(20,2.5),(38,1.4),(50,.7),(55,0)]
        for j in range(len(levels)-1):
            z0,w0=levels[j];z1,w1=levels[j+1]
            for sx in (-1,1):
                for sy in (-1,1):
                    beam("Pylon_%02d_Leg_%d_%d_%d"%(k,j,sx,sy),(x+sx*w0,y+sy*w0,z0),(x+sx*w1,y+sy*w1,z1),.15)
            for z in range(int(z0),int(z1),5):
                t=(z-z0)/(z1-z0);w=w0+(w1-w0)*t
                wn=w0+(w1-w0)*min(1,t+5/(z1-z0))
                for sy in (-1,1):
                    beam("Pylon_%02d_Brace_%d_%d"%(k,z,sy),(x-w,y+sy*w,z),(x+wn,y+sy*wn,min(z+5,z1)),.09)
                for sx in (-1,1):
                    beam("Pylon_%02d_SideBrace_%d_%d"%(k,z,sx),(x+sx*w,y-w,z),(x+sx*wn,y+wn,min(z+5,z1)),.09)
        for z,arm in ((31,8),(40,6),(48,4)):
            beam("Pylon_%02d_Crossarm_%d"%(k,z),(x-arm,y,z),(x+arm,y,z),.18)
    for k in range(len(ys)-1):
        for z,arm in ((31,8),(40,6),(48,4)):
            for sign in (-1,1):
                curve=bpy.data.curves.new(PREFIX+"PowerLine","CURVE");curve.dimensions="3D";curve.bevel_depth=.035;curve.bevel_resolution=0
                spline=curve.splines.new("POLY");spline.points.add(16)
                for i,p in enumerate(spline.points):
                    t=i/16;p.co=(x+sign*arm,ys[k]+t*180,z-4*4*t*(1-t),1)
                obj=bpy.data.objects.new(PREFIX+"PowerLine_%02d_%d_%d"%(k,z,sign),curve);COLS["Infrastructure"].objects.link(obj);curve.materials.append(MATS["Metal"])
    LANDMARKS.append({"name":"Transmission_Corridor","base_xyz_m":[30,300,0],"dimensions_xyz_m":[16,1450,55],"tower_y_coordinates_m":ys,"references":["0.png","1.png","2.png","3.png","4.png","5.png"],"category":"electrical infrastructure","status":"provisional estimate"})


def cameras():
    for entry in CFG["cameras"]:
        data=bpy.data.cameras.new(entry["name"]);obj=bpy.data.objects.new(entry["name"],data)
        COLS["Cameras"].objects.link(obj);obj.location=entry["position"]
        data.clip_end=5000;data.clip_start=.2
        if "ortho_scale" in entry:
            data.type="ORTHO";data.ortho_scale=entry["ortho_scale"]
            obj.rotation_euler=(0,0,-math.pi/2)
        else:
            data.lens=entry["lens_mm"];data.sensor_width=36
            obj.rotation_euler=(Vector(entry["target"])-obj.location).to_track_quat("-Z","Y").to_euler()
        image=bpy.data.images.load(str(ROOT/"references"/entry["reference"]),check_existing=True)
        image.filepath="//../../references/"+entry["reference"]
        data.show_background_images=True
        bg=data.background_images.new();bg.image=image;bg.alpha=.25;bg.display_depth="FRONT"
        obj["reference"]=entry["reference"];obj["matching_status"]="approximate; uncalibrated references"
    scene=bpy.context.scene;scene.camera=bpy.data.objects.get("REF_03_Centred_Axial")
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_perspective="CAMERA"
                area.spaces.active.clip_end=5000
                area.spaces.active.shading.type="SOLID"
                area.spaces.active.shading.color_type="MATERIAL"
                area.spaces.active.shading.use_scene_world=True
                area.spaces.active.shading.use_scene_lights=True


def save_increment():
    folder=ROOT/"scenes/work";folder.mkdir(parents=True,exist_ok=True)
    revision=1
    while (folder/("s02a_flyover_greybox_v%03d.blend"%revision)).exists():revision+=1
    target=folder/("s02a_flyover_greybox_v%03d.blend"%revision)
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    return str(target)


def build():
    started=time.perf_counter()
    setup();width=roads();landmarks();vegetation();power();cameras()
    bpy.context.view_layer.update()
    camera_map=[{"name":o.name,"position_xyz_m":list(o.location),
                 "rotation_xyz_degrees":[math.degrees(x) for x in o.rotation_euler],
                 "lens_mm":o.data.lens,"type":o.data.type,"ortho_scale":o.data.ortho_scale,
                 "reference":o.get("reference")} for o in bpy.context.scene.objects if o.type=="CAMERA"]
    (ROOT/"documentation/landmark_map_stage_02a.json").write_text(json.dumps({"coordinate_system":"metres; Z up; hero +Y on negative X; all physical sizes estimated","landmarks":LANDMARKS,"validation_cameras":camera_map},indent=2))
    result={"build_seconds":time.perf_counter()-started,"deck_width_m":width,
            "length_m":ROAD["length"],"objects":len(bpy.context.scene.objects),"saved":save_increment()}
    print(json.dumps(result,indent=2))


if __name__=="__main__":build()
