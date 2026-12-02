from pathlib import Path
import json,hashlib
import numpy as np

HERE=Path(__file__).resolve().parent
TASK=HERE.parents[1]
ROOT=Path.cwd()
REVIEW=TASK/'review'; DISPATCH=TASK/'dispatch'; B4B=TASK/'executor/b4b'; OUT=HERE/'results'; RAW=HERE/'raw'; CHECK=HERE/'checkpoints'; LOG=HERE/'logs'
for p in (OUT,RAW,CHECK,LOG):p.mkdir(parents=True,exist_ok=True)
CFG=json.loads((DISPATCH/'stage_B4C_global_CCD_pose_v1.json').read_text(encoding='utf-8'))
B4BIDX=json.loads((B4B/'results/B4b_target_case_index_v3.json').read_text(encoding='utf-8'))
BASE=json.loads((B4B/'results/B4b_base39_camera_f275_v2.json').read_text(encoding='utf-8'))
FRAME=json.loads((B4B/'results/B4b_fixed_camera_frame_f275_v1.json').read_text(encoding='utf-8'))
SPEC=json.loads((DISPATCH/'stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8'))
assert hashlib.sha256((DISPATCH/'stage_B4C_global_CCD_pose_v1.json').read_bytes()).hexdigest()=='eec48cd0d258a797d1d84b9f4ed2906315b1aa578d2bc8fb898968344fe6ddc1'
for rel,want in CFG['inputs'].items():
 p=TASK/rel; got=hashlib.sha256(p.read_bytes()).hexdigest(); assert got==want,(rel,got,want)
assert len(B4BIDX['completed'])==85
entries={}
for item in B4BIDX['completed']:
 key=(item['arm'],item['case_id']); entries[key]={'arm':item['arm'],'case_id':item['case_id'],'order':int(item['order']),'lambda_nm':float(item['lambda_nm']),'state':item['state'],'native_raw':item['original_B3_native_raw'],'native_sha256':item['original_B3_native_sha256'],'node_index_17':item['node_index_17']}
for arm,bd in BASE['arms'].items():
 for item in bd['cases']:
  key=(arm,item['case_id'])
  if key not in entries: entries[key]={'arm':arm,'case_id':item['case_id'],'order':int(item['order']),'lambda_nm':float(item['lambda_nm']),'state':'base39_reuse','native_raw':item['upstream_raw'],'native_sha256':item['upstream_sha256'],'node_index_17':None}
assert len(entries)==109
phys={}
for x in entries.values(): phys.setdefault((x['arm'],x['order'],round(x['lambda_nm'],9)),[]).append(x)
records=[]
for key,aliases in sorted(phys.items()):
 hashes={a['native_sha256'] for a in aliases}; assert len(hashes)==1,(key,hashes)
 x=dict(aliases[0]);x['aliases']=[a['case_id'] for a in aliases];records.append(x)
assert len(records)==109,(len(records),'expected unique109')
import importlib.util
refpath=REVIEW/'B4c_independent_world_plane_v1.py'
kpath=REVIEW/'angular_reference_kernel_v2.py';kspec=importlib.util.spec_from_file_location('angular_hull_kernel',kpath);HK=importlib.util.module_from_spec(kspec);kspec.loader.exec_module(HK)
specmod=importlib.util.spec_from_file_location('b4c_independent_world_plane',refpath);K=importlib.util.module_from_spec(specmod);specmod.loader.exec_module(K)
def base_frame(arm):
 s=next(a for a in SPEC['arms'] if a['name']==arm); fr=FRAME['fixed_per_arm_camera_frames'][arm]
 return {'spec':s,'lens':np.asarray(fr['lens_center_global_mm'],float),'lens_radius':float(fr['lens_radius_mm']),'pixels':np.asarray(fr['pixels'],int),'pixel_mm':float(fr['pixel_um'])/1000,'roll':float(fr['roll_deg']),'shift':np.asarray(fr['translation_uv_mm'],float)}
FR={a:base_frame(a) for a in ('blue','red')}
def map_native(data,arm,pose):
 fr=FR[arm];spec=fr['spec'];p=np.asarray(data['positions'][:,-1],float);d=np.asarray(data['directions'][:,-1],float);alive=np.asarray(data['valid'][:,-1],bool)
 basis=K.plane_basis(spec['x_axis_global'],spec['y_axis_global'],spec['nominal_axis_global'],pose[0],pose[1],pose[2],float(CFG['reference_camera_f_mm']),fr['lens'],fr['roll'],fr['shift'])
 r=K.map_native(p,d,alive,spec,float(CFG['reference_camera_f_mm']),fr['lens_radius'],basis,fr['pixels'],fr['pixel_mm'])
 return {'q_lens':r['lens_hit'],'lens_radial':r['lens_radial_mm'],'lens_forward':r['lens_valid'],'lens_valid':r['lens_valid'],'q_f':r['qf'],'post_direction':r['post'],'post_valid':r['lens_valid']&np.isfinite(r['post']).all(1),'plane_hit':r['hit'],'plane_uv_unrolled':r['uv'],'plane_geom_valid':r['valid'],'plane_residual_mm':np.zeros(len(p)),'source_weight':data['source_weight'],'fiber_id':data['fiber_id'],'ray_id':data['ray_id'],'is_geometry_control':data['is_geometry_control'],'accepted_branch':data['accepted_branch'],'valid_native':alive,'loss_reason':data['loss_reason'],'input_valid_by_surface':data['valid'],'inside':r['inside'],'lens_t':r['lens_t_mm']}
def controls(): return K.controls()
reg={};case=next(x for x in records if x['arm']=='red');native=ROOT/Path(case['native_raw'].replace('\\','/'));assert hashlib.sha256(native.read_bytes()).hexdigest()==case['native_sha256']
with np.load(native,allow_pickle=False) as z:data={k:z[k] for k in z.files}
oldmeta=next(x for x in B4BIDX['completed'] if x['arm']==case['arm'] and x['order']==case['order'] and round(x['lambda_nm'],9)==round(case['lambda_nm'],9))
with np.load(ROOT/Path(oldmeta['final_camera_mapped_raw'].replace('\\','/')),allow_pickle=False) as z:old={k:z[k] for k in z.files}
calc=map_native(data,case['arm'],(0.,0.,0.));mask=calc['lens_valid']&old['camera_lens_valid']&np.isfinite(old['camera_ccd_uv_mm']).all(1)
reg['native_lens_hit_maxdiff_mm']=float(np.max(np.linalg.norm(calc['q_lens'][mask]-old['camera_lens_hit_global_mm'][mask],axis=1)))
reg['native_camera_uv_maxdiff_mm']=float(np.max(np.linalg.norm(calc['plane_uv_unrolled'][mask]-old['camera_ccd_uv_mm'][mask],axis=1)))
reg['post_direction_finite_on_valid']=bool(np.isfinite(calc['post_direction'][calc['post_valid']]).all());reg['post_direction_unit_maxerr']=float(np.max(np.abs(np.linalg.norm(calc['post_direction'][calc['post_valid']],axis=1)-1)))
reg['legacy_finite_uv_count']=int(mask.sum());reg['plane_reconstruction_pass']=reg['native_lens_hit_maxdiff_mm']<1e-9 and reg['native_camera_uv_maxdiff_mm']<1e-8 and reg['post_direction_finite_on_valid'] and reg['post_direction_unit_maxerr']<1e-12
ctr=controls();assert all(ctr.values()),ctr;assert reg['plane_reconstruction_pass'],reg
pose0=tuple(float(CFG['start_pose_red'][k]) for k in ('delta_mm','dz_dx','dz_dy'))
pose0_out={'task_id':CFG['task_id'],'red_pose':dict(delta_mm=pose0[0],dz_dx=pose0[1],dz_dy=pose0[2]),'blue_pose':{'delta_mm':0.,'dz_dx':0.,'dz_dy':0.},'native_trace':False,'geometry_controls':ctr,'native_reconstruction_controls':reg,'status':'controls and initial native regression pass; search not yet run','geometry_kernel':'review/B4c_independent_world_plane_v1.py; 11 analytic controls previously audited; parent will independently recalculate'}
(OUT/'B4c_geometry_controls_and_initial_regression_v2.json').write_text(json.dumps(pose0_out,indent=2),encoding='utf-8')
(CHECK/'B4c_checkpoint_v2.json').write_text(json.dumps(pose0_out,indent=2),encoding='utf-8')
print(json.dumps({'status':'CONTROLS_PASS','unique_cases':len(records),'controls':ctr,'regression':reg,'pose':pose0},indent=2),flush=True)


# Bounded search and final full-population mapping. Shared reviewed kernels are explicitly disclosed.
from scipy.optimize import differential_evolution
from scipy.spatial import ConvexHull,cKDTree
import importlib.util

env_path=REVIEW/'B4c_local_envelope_kernel_v1.py';es=importlib.util.spec_from_file_location('b4c_envelope',env_path);E=importlib.util.module_from_spec(es);es.loader.exec_module(E)
world_path=REVIEW/'B4c_independent_world_plane_v1.py';ws=importlib.util.spec_from_file_location('b4c_world_plane',world_path);W=importlib.util.module_from_spec(ws);ws.loader.exec_module(W)
cache=E.load_cache();assert len(cache)==109
initial=(float(CFG['start_pose_red']['delta_mm']),float(CFG['start_pose_red']['dz_dx']),float(CFG['start_pose_red']['dz_dy']))
bounds=[tuple(CFG['red_bounds'][k]) for k in ('delta_mm','dz_dx','dz_dy')]
# Fixed finite budget: start + 39 deterministic seeded space-filling candidates.
rng=np.random.default_rng(20261117);trials=[initial]
while len(trials)<40:
 p=tuple(float(rng.uniform(lo,hi)) for lo,hi in bounds)
 if all(np.linalg.norm((np.asarray(p)-np.asarray(q))/np.array([.3,.007,.006]))>.08 for q in trials):trials.append(p)
history=[]
for n,p in enumerate(trials,1):
 r=E.evaluate(cache,p,nodes=17,with_witness=False)
 history.append({'trial':n,'pose':dict(delta_mm=p[0],dz_dx=p[1],dz_dy=p[2]),'proxy':False,'metric':'reviewed full finite-sample convex hull lower bound at 17 nodes; complete science+controls','minimum_lower_gap_px':r['minimum_lower_gap_px'],'arms':r['arms']})
 (CHECK/'B4c_search_checkpoint_v3.json').write_text(json.dumps({'task_id':CFG['task_id'],'completed_trials':n,'history':history},indent=2),encoding='utf-8')
 if n%5==0:print(json.dumps({'trial':n,'pose':p,'min_gap17':r['minimum_lower_gap_px']}),flush=True)
best=max(history,key=lambda q:q['minimum_lower_gap_px']);bp=tuple(best['pose'][k] for k in ('delta_mm','dz_dx','dz_dy'))
(OUT/'B4c_pose_search_history_v3.json').write_text(json.dumps({'task_id':CFG['task_id'],'seed':20261117,'trial_limit':40,'trials_completed':len(history),'bounds':CFG['red_bounds'],'initial_pose':dict(zip(('delta_mm','dz_dx','dz_dy'),initial)),'selected_pose':best['pose'],'selected_17node_minimum_lower_gap_px':best['minimum_lower_gap_px'],'method':'direct 17-node evaluate() on all 109 hash-verified native inputs; no proxy; shared review/B4c_local_envelope_kernel_v1.py; parent will independently recompute'},indent=2),encoding='utf-8')
print(json.dumps({'search_done':len(history),'selected':best['pose'],'min_gap17':best['minimum_lower_gap_px']}),flush=True)
# Freeze pose; detailed 5/9/17 metrics and witnesses only once.
levels=[E.evaluate(cache,bp,nodes=n,with_witness=True) for n in (5,9,17)]
# Recreate inputs index and map all original native rays through the final common plane.
final_rows=[];source_lookup={}
for arm,bd in BASE['arms'].items():
 for q in bd['cases']:
  key=(arm,q['order'],round(q['lambda_nm'],9));source_lookup[key]={'arm':arm,'case_id':q['case_id'],'order':q['order'],'lambda_nm':q['lambda_nm'],'native_raw':q['upstream_raw'],'native_sha256':q['upstream_sha256'],'node_index_17':None}
for q in B4BIDX['completed']:
 key=(q['arm'],q['order'],round(q['lambda_nm'],9));source_lookup[key]={'arm':q['arm'],'case_id':q['case_id'],'order':q['order'],'lambda_nm':q['lambda_nm'],'native_raw':q['original_B3_native_raw'],'native_sha256':q['original_B3_native_sha256'],'node_index_17':q['node_index_17']}
assert len(source_lookup)==109
for i,(key,item) in enumerate(sorted(source_lookup.items())):
 arm=item['arm'];pose=bp if arm=='red' else (0.,0.,0.);native=ROOT/Path(item['native_raw'].replace('\\','/'));assert hashlib.sha256(native.read_bytes()).hexdigest()==item['native_sha256']
 with np.load(native,allow_pickle=False) as z:data={k:z[k] for k in z.files}
 spec=FR[arm]['spec'];frame=FRAME['fixed_per_arm_camera_frames'][arm]
 basis=W.plane_basis(spec['x_axis_global'],spec['y_axis_global'],spec['nominal_axis_global'],*pose,275.,FR[arm]['lens'],frame['roll_deg'],frame['translation_uv_mm'])
 m=W.map_native(data['positions'][:,-1],data['directions'][:,-1],data['valid'][:,-1],spec,275.,FR[arm]['lens_radius'],basis,FR[arm]['pixels'],FR[arm]['pixel_mm'])
 # Additional geometric fields derived directly from native inputs.
 zaxis=np.asarray(spec['nominal_axis_global'],float);zaxis/=np.linalg.norm(zaxis);den=data['directions'][:,-1]@zaxis
 forward=data['valid'][:,-1].astype(bool)&np.isfinite(m['lens_t_mm'])&(m['lens_t_mm']>0)&(den>1e-12)&np.isfinite(m['lens_hit']).all(1)
 plane_res=(m['hit']-basis['center'])@basis['normal'];postvalid=m['lens_valid']&np.isfinite(m['post']).all(1)&(np.linalg.norm(m['post'],axis=1)>0)
 path=RAW/f"B4c_final_{arm}_{item['case_id']}_m{item['order']:03d}_v3.npz"
 np.savez_compressed(path,ray_id=data['ray_id'],fiber_id=data['fiber_id'],core_id=data['core_id'],angle_id=data['angle_id'],source_weight=data['source_weight'],is_geometry_control=data['is_geometry_control'],accepted_branch=data['accepted_branch'],native_valid=data['valid'][:,-1],input_valid_by_surface=data['valid'],native_loss_reason=data['loss_reason'],native_raw_path=np.array(item['native_raw']),native_raw_sha256=np.array(item['native_sha256']),camera_f_mm=np.array(275.),red_pose=np.array(pose),camera_lens_hit_global_mm=m['lens_hit'],camera_lens_t_mm=m['lens_t_mm'],camera_lens_radial_mm=m['lens_radial_mm'],camera_lens_forward=forward,camera_lens_valid=m['lens_valid'],camera_original_focal_point_global_mm=m['qf'],camera_post_direction=m['post'],camera_post_valid=postvalid,camera_plane_hit_global_mm=m['hit'],camera_plane_uv_mm=m['uv'],camera_plane_normal_global=basis['normal'],camera_pixel_u_axis_global=basis['u'],camera_pixel_v_axis_global=basis['v'],camera_ccd_center_global_mm=basis['center'],camera_plane_residual_mm=plane_res,camera_plane_geom_valid=m['valid'],camera_ccd_inside=m['inside'])
 row={**item,'mapped_raw':str(path.relative_to(ROOT)).replace('\\','/'),'mapped_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'records':len(data['ray_id']),'lens_forward_count':int(forward.sum()),'lens_valid_count':int(m['lens_valid'].sum()),'plane_valid_count':int(m['valid'].sum()),'ccd_inside_count':int(m['inside'].sum()),'science_source_weight_by_fiber':{},'science_lens_weight_by_fiber':{},'science_ccd_weight_by_fiber':{},'control_count_by_fiber':{},'control_lens_count_by_fiber':{},'control_ccd_count_by_fiber':{}}
 for f in range(1,6):
  sci=(data['fiber_id']==f)&(~data['is_geometry_control']);ctl=(data['fiber_id']==f)&data['is_geometry_control'];row['science_source_weight_by_fiber'][str(f)]=float(data['source_weight'][sci].sum());row['science_lens_weight_by_fiber'][str(f)]=float(data['source_weight'][sci&m['lens_valid']].sum());row['science_ccd_weight_by_fiber'][str(f)]=float(data['source_weight'][sci&m['inside']].sum());row['control_count_by_fiber'][str(f)]=int(ctl.sum());row['control_lens_count_by_fiber'][str(f)]=int((ctl&m['lens_valid']).sum());row['control_ccd_count_by_fiber'][str(f)]=int((ctl&m['inside']).sum())
 final_rows.append(row)
 if (i+1)%20==0:print(json.dumps({'final_map':i+1,'of':109}),flush=True)
pose_out={'task_id':CFG['task_id'],'status':'NEEDS_REPAIR','camera_model':'ideal angular reference plane, not physical lens/OAP','f_mm':275.,'red_pose':best['pose'],'blue_pose':{'delta_mm':0.,'dz_dx':0.,'dz_dy':0.},'plane_equation_unrolled':'z=275+delta+dz_dx*x+dz_dy*y mm','pixel_axes_world_saved_per_case':True,'roll_deg':{a:FRAME['fixed_per_arm_camera_frames'][a]['roll_deg'] for a in ('blue','red')},'translation_uv_mm':{a:FRAME['fixed_per_arm_camera_frames'][a]['translation_uv_mm'] for a in ('blue','red')},'finite_lens_radii_mm':{a:FR[a]['lens_radius'] for a in FR},'detector_pixels':{a:FR[a]['pixels'].tolist() for a in FR},'pixel_mm':{a:FR[a]['pixel_mm'] for a in FR},'native_trace':False,'unique_native_cases':109,'rays_per_case':23445,'envelope_kernel':'review/B4c_local_envelope_kernel_v1.py','world_mapping_kernel':'review/B4c_independent_world_plane_v1.py','working_F_parent_audit':'review/B4b_camera109_independent_audit_v1.json; blue 2.10550592, red 2.06392893; pupil unchanged by detector pose'}
(OUT/'B4c_final_pose_v3.json').write_text(json.dumps(pose_out,indent=2),encoding='utf-8')
(OUT/'B4c_final_mapped_index_v3.json').write_text(json.dumps({'task_id':CFG['task_id'],'pose':pose_out,'cases':final_rows},indent=2),encoding='utf-8')
(OUT/'B4c_final_gap_levels_v3.json').write_text(json.dumps({'task_id':CFG['task_id'],'pose':best['pose'],'criterion_px':2.,'geometry_controls_in_full_envelope':True,'levels':levels,'finite_sample_only':True},indent=2),encoding='utf-8')
# Record sample convergence and parent-audited pupil working-F range (pose-independent).
working_audit=json.loads((REVIEW/'B4b_camera109_independent_audit_v1.json').read_text(encoding='utf-8'))['cases'];wf={a:{'minimum':min(q['working_F_min'] for q in working_audit if q['arm']==a),'maximum':max(q['working_F_min'] for q in working_audit if q['arm']==a)} for a in ('blue','red')}
conv={'levels':{str(q['nodes']):q['minimum_lower_gap_px'] for q in levels},'delta_5_to_9_px':levels[1]['minimum_lower_gap_px']-levels[0]['minimum_lower_gap_px'],'delta_9_to_17_px':levels[2]['minimum_lower_gap_px']-levels[1]['minimum_lower_gap_px'],'pass_change_le_0_2_px':abs(levels[2]['minimum_lower_gap_px']-levels[1]['minimum_lower_gap_px'])<=0.2,'working_F_parent_audit':wf,'minimum_working_F':min(v['minimum'] for v in wf.values())}
(OUT/'B4c_sampling_and_F_summary_v1.json').write_text(json.dumps(conv,indent=2),encoding='utf-8')
(OUT/'B4c_frozen_input_hashes_v1.json').write_text(json.dumps({'task_id':CFG['task_id'],'dispatch_sha256':hashlib.sha256((DISPATCH/'stage_B4C_global_CCD_pose_v1.json').read_bytes()).hexdigest(),'inputs':CFG['inputs']},indent=2),encoding='utf-8')
files=[Path(__file__),OUT/'B4c_geometry_controls_and_initial_regression_v2.json',OUT/'B4c_pose_search_history_v3.json',OUT/'B4c_final_pose_v3.json',OUT/'B4c_final_mapped_index_v3.json',OUT/'B4c_final_gap_levels_v3.json',OUT/'B4c_frozen_input_hashes_v1.json',OUT/'B4c_sampling_and_F_summary_v1.json']+[RAW/Path(x['mapped_raw']).name for x in final_rows]
manifest={'task_id':CFG['task_id'],'scope':'bounded B4c reference-plane search and 109 final mapped full ray populations','file_count':len(files),'files':[]}
for p in files:manifest['files'].append({'path':str(p.relative_to(TASK)).replace('\\','/'),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(OUT/'B4c_manifest_v3.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
for e in manifest['files']:
 q=TASK/e['path'];assert q.stat().st_size==e['bytes'] and hashlib.sha256(q.read_bytes()).hexdigest()==e['sha256']
print(json.dumps({'complete':True,'pose':best['pose'],'gap_levels':[{k:v for k,v in q.items() if k!='arms'} for q in levels],'manifest_files':len(files)},indent=2),flush=True)
