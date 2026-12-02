"""Prepare configuration and manually inspected 2D controls for Stage 02A-R.

System-Python only; no scene operations. The frozen baseline is preserved.
Coordinates use image top-left origin (u right, v down); picks are approximate.
Run once before the Blender refinement/calibration workflow.
"""
from pathlib import Path
import json
import shutil

ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'scripts/scene_config.json'
BASE=ROOT/'scripts/scene_config_stage_02a_baseline.json'
if not BASE.exists(): shutil.copyfile(P,BASE)
cfg=json.loads(BASE.read_text())
cfg['stage']='02A-R — awaiting review, Stage 02A not approved'
cfg['refinement']={
 'baseline_scene':'scenes/work/s02a_flyover_greybox_v005.blend',
 'control_points':'documentation/camera_control_points.json',
 'calibration':{'max_iterations':65,'huber_delta_normalized':0.025,'camera_regularization':0.001,
                'lens_bounds_mm':[20,85],'shift_bounds':[-0.18,0.18],
                'geometry_iterations':3,'point_uncertainty_preview_px':[3,12]},
 'barriers':{'outer_profile_xz':[[-.225,0],[.225,0],[.20,.20],[.105,.60],[.10,1.0],[-.10,1.0],[-.105,.60],[-.20,.20]],
             'median_profile_xz':[[-.4,0],[.4,0],[.28,.22],[.17,.65],[.17,.85],[-.17,.85],[-.17,.65],[-.28,.22]],
             'module_length_m':2,'stripe_period_m':2.0,'stripe_white_fraction':0.5,'stripe_slope_y_per_z':0.65},
 'streetlights':{'spacing_m':34.5,'first_y_m':-434,'pole_height_m':9.7,'base_radius_m':.105,'top_radius_m':.047,
                 'arm_root_height_m':9.0,'arm_tip_height_m':9.7,'arm_half_span_m':3.1,
                 'arm_radius_m':.045,'fixture_size_m':[.88,.22,.105],'fixture_pitch_degrees':-5},
 'piers':{'x_centers_m':[-5,5],'size_xyz_m':[1.6,2.0,6.4],'cap_xyz_m':[10.0,2.5,.8],
          'first_y_m':-435,'spacing_m':30,'shaft_center_z_m':3.2,'cap_center_z_m':6.6},
 'markings':{'width_m':.12,'dash_length_m':4.0,'dash_pitch_m':13.0,'edge_width_m':.10},
 'construction':{'center_xy_m':[-75,350],'width_m':28,'depth_m':30,'height_m':105,'cladding_height_m':60,
                 'floor_pitch_m':4,'slab_thickness_m':.35,'column_width_m':.75,
                 'crane_mast_offset_xy_m':[2,0],'crane_height_above_roof_m':25,
                 'crane_jib_height_above_roof_m':21,'crane_jib_x_offsets_m':[-40,12],
                 'crane_mast_width_m':1.1,'crane_jib_depth_m':1.1},
 'apartments':[
  {'name':'East_Apartment_00','base_xyz_m':[49,-105,0],'size_xyz_m':[24,34,37],'wing':[14,9,18,22,33]},
  {'name':'East_Apartment_01','base_xyz_m':[53,-49,0],'size_xyz_m':[26,28,40],'wing':[10,10,16,20,35]},
  {'name':'East_Apartment_02','base_xyz_m':[46,5,0],'size_xyz_m':[24,30,36],'wing':[14,-8,17,18,30]},
  {'name':'East_Apartment_03','base_xyz_m':[62,73,0],'size_xyz_m':[28,36,44],'wing':[11,11,18,21,38]},
  {'name':'East_Apartment_04','base_xyz_m':[54,143,0],'size_xyz_m':[25,34,38],'wing':[12,-7,18,19,32]},
  {'name':'East_Apartment_05','base_xyz_m':[70,215,0],'size_xyz_m':[32,36,42],'wing':[13,10,20,21,35]},
  {'name':'East_Apartment_06','base_xyz_m':[55,300,0],'size_xyz_m':[25,32,35],'wing':[13,9,16,18,30]},
  {'name':'East_Apartment_07','base_xyz_m':[67,385,0],'size_xyz_m':[28,40,41],'wing':[15,-9,17,22,36]},
  {'name':'East_Apartment_08','base_xyz_m':[78,490,0],'size_xyz_m':[30,36,46],'wing':[13,9,20,20,39]},
  {'name':'West_Residential_00','base_xyz_m':[58,-240,0],'size_xyz_m':[27,36,46],'wing':[13,10,17,20,39]},
  {'name':'West_Residential_01','base_xyz_m':[70,-320,0],'size_xyz_m':[29,32,49],'wing':[12,8,18,19,43]}],
 'commercial':[
  {'name':'West_Commercial_Frontage','base_xyz_m':[-46,-120,0],'size_xyz_m':[24,34,18],
   'steps':[[0,-10,10,26,14,20],[0,11,7,22,12,14]]},
  {'name':'WESTGATE','base_xyz_m':[-65,-205,0],'size_xyz_m':[36,29,38],
   'steps':[[0,0,37.5,29,24,2],[8,-18,9,35,14,18],[-18,-5,13,15,32,26]]},
  {'name':'West_Adjacent_Commercial','base_xyz_m':[-46,-280,0],'size_xyz_m':[29,32,27],
   'steps':[[0,0,27,23,26,2],[11,3,11,16,20,22]]}],
 'pavilion':{'center_xy_m':[-35,-30],'size_xyz_m':[19,14,8],'roof_rise_m':3.5,'roof_thickness_m':.3,
             'arch_radius_m':2.4,'arch_count':3,'arch_segments':12},
 'water_tank':{'center_xy_m':[-25,-640],'stem_height_m':25,'stem_radius_m':2.2,'bowl_radius_m':8,'bowl_depth_m':5},
 'pylons':{'x_m':33,'y_positions_m':[-350,-170,10,190,370,550,730,910],
           'levels_z_halfwidth_m':[[0,4.0],[12,2.9],[26,1.8],[40,1.1],[50,.45],[55,0]],
           'crossarms_z_halfspan_m':[[31,7.5],[40,6.0],[48,4.5]],'height_m':55,
           'leg_width_m':.14,'brace_width_m':.075,'brace_pitch_m':4,
           'cable_radius_m':.025,'cable_sag_m':4,'cable_segments':24},
 'vegetation_zones':[
  {'name':'East_Roadside','bounds_xy_m':[22,36,-450,1050],'count':300,'height_range_m':[6,13],'radius_range_m':[3,6]},
  {'name':'West_Roadside','bounds_xy_m':[-38,-22,-450,1050],'count':320,'height_range_m':[6,14],'radius_range_m':[3,6]},
  {'name':'West_Garden','bounds_xy_m':[-145,-30,-80,700],'count':430,'height_range_m':[7,16],'radius_range_m':[3,7]},
  {'name':'East_Midground','bounds_xy_m':[75,190,-600,1100],'count':330,'height_range_m':[6,15],'radius_range_m':[3,7]},
  {'name':'West_Reverse_Green','bounds_xy_m':[-180,-30,-800,-320],'count':190,'height_range_m':[6,13],'radius_range_m':[3,6]}],
 'skyline_zones':[
  {'name':'East_LowRise','bounds_xy_m':[95,550,-1000,1650],'count':440,'height_range_m':[7,19],'footprint_range_m':[9,20]},
  {'name':'West_LowRise','bounds_xy_m':[-550,-150,-1000,1650],'count':460,'height_range_m':[7,20],'footprint_range_m':[9,21]},
  {'name':'Forward_Distant','bounds_xy_m':[-700,700,1000,2200],'count':350,'height_range_m':[12,46],'footprint_range_m':[15,30]},
  {'name':'Reverse_Distant','bounds_xy_m':[-650,650,-1900,-750],'count':300,'height_range_m':[10,43],'footprint_range_m':[14,30]},
  {'name':'East_Towers','bounds_xy_m':[170,600,-800,1800],'count':45,'height_range_m':[45,85],'footprint_range_m':[20,34]},
  {'name':'West_Towers','bounds_xy_m':[-650,-210,-1000,1900],'count':45,'height_range_m':[40,80],'footprint_range_m':[20,34]}],
 'ground_size_xyz_m':[2600,4400,.3],
 'road_profile_decision':'Retain flat deck. A genuine crest is not established across multiple views; do not infer elevation from one vanishing profile.',
 'coverage':{'candidate_detail_y_m':[-350,650],'tracking_camera_margin_m':75,
             'continuous_deck_y_m':[-450,1050],'background_y_m':[-1900,2200]},
 'materials':{'Building':[.56,.55,.51],'Apartment':[.65,.64,.59],'Vegetation':[.22,.31,.20],
              'Ground':[.40,.41,.37],'Metal':[.28,.30,.30]},
 'daylight':{'world_color':[.68,.73,.78,1],'strength':.8,'sun_energy':2.0}
}
P.write_text(json.dumps(cfg,indent=2)+'\n')

views={}
# Observed straight-line road profiles: VP and intersections near image bottom.
# Intermediate row samples are interpolated from visually picked line endpoints;
# they are not independent survey measurements and are labelled accordingly.
road_profiles={
 0:([.330,.413],{ 'barrier_neg':.475,'median':.760,'barrier_pos':1.04,
                              'lane_neg_1':.665,'lane_neg_2':.570,'lane_pos_1':.850,'lane_pos_2':.945}),
 1:([.520,.313],{'barrier_neg':.080,'median':.590,'barrier_pos':1.075,
                              'lane_neg_1':.420,'lane_neg_2':.250,'lane_pos_1':.752,'lane_pos_2':.915}),
 2:([.520,.232],{'barrier_neg':.290,'median':.540,'barrier_pos':.790,
                              'lane_neg_1':.457,'lane_neg_2':.374,'lane_pos_1':.623,'lane_pos_2':.707}),
 3:([.490,.310],{'barrier_neg':.115,'median':.500,'barrier_pos':.980,
                              'lane_neg_1':.372,'lane_neg_2':.244,'lane_pos_1':.660,'lane_pos_2':.820}),
 5:([.490,.300],{'barrier_pos':.225,'median':.500,'barrier_neg':.780,
                              'lane_pos_1':.410,'lane_pos_2':.320,'lane_neg_1':.595,'lane_neg_2':.687})}
points={
0:{'tower_top':[.250,.096],'tower_base':[.251,.446],'tower_clad_top':[.250,.302],
   'crane_mast_top':[.248,.023],'crane_jib_left':[.151,.021],'crane_jib_right':[.275,.027],
   'pavilion_roof':[.080,.665],'pylon_2_top':[.633,.080],'pylon_2_base':[.627,.535],
   'pylon_3_top':[.497,.263],'pylon_3_base':[.496,.465],
   'light_10_left':[.594,.491],'light_10_right':[.665,.491],
   'apartment_roof':[.923,.332]},
1:{'tower_top':[.437,.083],'tower_base':[.433,.285],'tower_clad_top':[.432,.196],
   'crane_mast_top':[.432,.035],'crane_jib_left':[.365,.034],'crane_jib_right':[.448,.039],
   'pavilion_roof':[.235,.360],'pylon_2_top':[.680,.039],'pylon_2_base':[.675,.357],
   'pylon_3_top':[.595,.177],'pylon_3_base':[.594,.339],
   'light_9_left':[.554,.478],'light_9_right':[.642,.477],
   'commercial_roof_left':[.002,.473],'commercial_roof_right':[.160,.497],
   'apartment_roof':[.902,.178]},
2:{'tower_top':[.432,.057],'tower_base':[.432,.244],'tower_clad_top':[.430,.163],
   'crane_mast_top':[.431,.016],'crane_jib_left':[.363,.015],'crane_jib_right':[.445,.020],
   'pavilion_roof':[.255,.369],'pylon_2_top':[.699,.087],'pylon_2_base':[.697,.425],
   'pylon_3_top':[.599,.174],'pylon_3_base':[.597,.321],
   'light_11_left':[.514,.649],'light_11_right':[.603,.656],
   'commercial_roof_left':[.002,.604],'commercial_roof_right':[.155,.611],
   'apartment_roof':[.909,.292]},
3:{'tower_top':[.368,.075],'tower_base':[.368,.357],'tower_clad_top':[.366,.253],
   'crane_mast_top':[.368,.012],'crane_jib_left':[.304,.011],'crane_jib_right':[.389,.018],
   'pavilion_roof':[.059,.558],'pylon_2_top':[.682,.014],'pylon_2_base':[.675,.451],
   'pylon_3_top':[.599,.179],'pylon_3_base':[.597,.370],
   'light_9_left':[.465,.474],'light_9_right':[.533,.475],
   'apartment_roof':[.927,.245]},
5:{'pylon_1_top':[.293,.049],'pylon_1_base':[.291,.616],
   'pylon_0_top':[.414,.192],'pylon_0_base':[.414,.402],
   'light_14_left':[.450,.580],'light_14_right':[.530,.570],
   'westgate_roof_left':[.802,.243],'westgate_roof_right':[.973,.241],
   'water_tank':[.541,.256],'reverse_apartment_roof':[.081,.331]}}
for i,(vp,edges) in road_profiles.items():
 controls=[{'id':'road_vanishing_point','type':'vanishing','uv':vp,'weight':2.0,'uncertainty_preview_px':4}]
 for key,end in edges.items():
  rows=(.65,.90) if key.startswith('barrier') or key=='median' else (.83,)
  for v in rows:
   u=vp[0]+(end-vp[0])*(v-vp[1])/(1-vp[1])
   if 0<=u<=1:
    controls.append({'id':f'{key}_row_{v}','type':'road_line','anchor':key,'uv':[u,v],
                     'weight':1.3,'uncertainty_preview_px':5,'method':'interpolated from manually inspected straight-line profile'})
 for key,uv in points[i].items():
  controls.append({'id':key,'type':'landmark','anchor':key,'uv':uv,'weight':.7 if 'base' not in key else .35,
                   'uncertainty_preview_px':8 if 'base' not in key else 12,'method':'manual visual pick; base may be partly occluded'})
 views[str(i)]={'reference':f'{i}.png','camera':cfg['cameras'][i]['name'],'controls':controls}
top=[]
for key,v in {'barrier_pos':.350,'lane_pos_2':.403,'lane_pos_1':.447,'median':.505,
              'lane_neg_1':.562,'lane_neg_2':.605,'barrier_neg':.660}.items():
 for u in (.2,.8):top.append({'id':f'{key}_{u}','type':'top_road_line','anchor':key,'uv':[u,v],'weight':1.5,'uncertainty_preview_px':3})
for n,u in zip((15,14,13,12),(.103,.352,.570,.839)):
 top.append({'id':f'light_{n}_center','type':'landmark','anchor':f'light_{n}_center','uv':[u,.505],'weight':.5,'uncertainty_preview_px':8})
views['4']={'reference':'4.png','camera':cfg['cameras'][4]['name'],'controls':top,
            'vanishing_point':'not applicable to exact vertical orthographic projection'}
controls={'coordinate_convention':'Normalised top-left origin; u right, v down; Blender projection converted from bottom-left.',
 'source':'Manually inspected original supplied reference images; provisional image picks, not a survey or automatic feature match.',
 'correspondence_caveat':'Landmark identity is shared across views. Repeated pylon/light station correspondences are provisional and can be revised; errors include association uncertainty.',
 'metrics_caveat':'Road samples on each fitted line are correlated; road-line residuals do not establish correct longitudinal distances. Overall RMS is unweighted unless explicitly labelled.',
 'views':views}
(ROOT/'documentation/camera_control_points.json').write_text(json.dumps(controls,indent=2)+'\n')
(ROOT/'previews/stage_02a_revision').mkdir(parents=True,exist_ok=True)
print('Prepared config and',sum(len(v['controls']) for v in views.values()),'controls; baseline config frozen.')
