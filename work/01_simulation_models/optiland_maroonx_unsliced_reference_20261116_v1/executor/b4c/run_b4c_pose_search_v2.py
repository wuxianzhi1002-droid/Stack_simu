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


# Bounded shared-red-plane optimization and complete final remap.
from scipy.spatial import ConvexHull,cKDTree
from scipy.spatial.distance import cdist

def load_records():
 out=[]
 for item in records:
  src=ROOT/Path(item['native_raw'].replace('\\','/'))
  assert hashlib.sha256(src.read_bytes()).hexdigest()==item['native_sha256'],item['case_id']
  with np.load(src,allow_pickle=False) as z:data={k:z[k] for k in z.files}
  out.append({**item,'data':data})
 return out
DATA=load_records()
def map_case(item,pose):
 arm=item['arm'];active_pose=pose if arm=='red' else (0.,0.,0.);fr=FR[arm];spec=fr['spec'];data=item['data']
 basis=K.plane_basis(spec['x_axis_global'],spec['y_axis_global'],spec['nominal_axis_global'],*active_pose,float(CFG['reference_camera_f_mm']),fr['lens'],fr['roll'],fr['shift'])
 p=data['positions'][:,-1];d=data['directions'][:,-1];alive=data['valid'][:,-1].astype(bool)
 r=K.map_native(p,d,alive,spec,float(CFG['reference_camera_f_mm']),fr['lens_radius'],basis,fr['pixels'],fr['pixel_mm'])
 z=np.asarray(spec['nominal_axis_global'],float);z/=np.linalg.norm(z);den=d@z
 forward=alive&np.isfinite(r['lens_t_mm'])&(r['lens_t_mm']>0)&(den>1e-12)&np.isfinite(r['lens_hit']).all(1)
 normal=basis['normal'];center=basis['center'];uv=r['uv'];
 residual=(r['hit']-center)@normal
 post_valid=r['lens_valid']&np.isfinite(r['post']).all(1)&(np.linalg.norm(r['post'],axis=1)>0)
 return {'native':data,'basis':basis,'lens_hit':r['lens_hit'],'lens_t':r['lens_t_mm'],'lens_radial':r['lens_radial_mm'],'lens_forward':forward,'lens_valid':r['lens_valid'],'qf':r['qf'],'post':r['post'],'post_valid':post_valid,'hit':r['hit'],'uv':uv,'plane_valid':r['valid'],'inside':r['inside'],'plane_residual':residual,'fiber':data['fiber_id'],'ray_id':data['ray_id'],'weight':data['source_weight'],'control':data['is_geometry_control'].astype(bool),'accepted':data['accepted_branch'].astype(bool),'native_valid':alive}
def build_groups(items,pose,nodes_target):
 buckets={}
 stride=16//(nodes_target-1)
 for item in items:
  ni=item['node_index_17']
  if ni is not None and nodes_target<17 and int(ni)%stride:continue
  m=map_case(item,pose)
  for f in range(1,6):
   mask=m['plane_valid']&(m['fiber']==f);pts=m['uv'][mask]
   if len(pts)<3:continue
   hull=pts[ConvexHull(pts).vertices]
   buckets.setdefault((item['arm'],item['order'],f),[]).append({'lambda':item['lambda_nm'],'hull':hull,'pts':pts,'ids':m['ray_id'][mask],'weight':m['weight'][mask],'control':m['control'][mask],'case':item['case_id']})
 groups=[]
 for (arm,order,f),seq in buckets.items():
  seq.sort(key=lambda q:q['lambda']);pieces=[]
  if len(seq)==1:pieces=[seq[0]['hull']]
  else:
   for a,b in zip(seq[:-1],seq[1:]):
    p=np.vstack([a['hull'],b['hull']]);pieces.append(p[ConvexHull(p).vertices])
  p=np.vstack(pieces);groups.append({'arm':arm,'order':order,'fiber':f,'nodes':seq,'pieces':pieces,'bbox':np.array([p.min(0),p.max(0)])})
 return groups
def box_gap(a,b,pix):return float(np.linalg.norm(np.maximum(np.maximum(a[0]-b[1],b[0]-a[1]),0))/pix)
def gap_summary(groups,pix):
 best={k:(float('inf'),None) for k in ('same_order','adjacent_order','nonadjacent_order')};bad=[]
 for i,A in enumerate(groups):
  for B in groups[i+1:]:
   kind='same_order' if A['order']==B['order'] else ('adjacent_order' if abs(A['order']-B['order'])==1 else 'nonadjacent_order')
   if box_gap(A['bbox'],B['bbox'],pix)>min(best[kind][0],10.):continue
   low=float('inf')
   for ha in A['pieces']:
    ba=np.array([ha.min(0),ha.max(0)])
    for hb in B['pieces']:
     if box_gap(ba,np.array([hb.min(0),hb.max(0)]),pix)>min(low,10.):continue
     low=min(low,float(cdist(ha,hb).min()/pix))
   if low<best[kind][0]:best[kind]=(low,(A,B))
   if low<2.:
    pa=np.vstack([q['pts'] for q in A['nodes']]);pb=np.vstack([q['pts'] for q in B['nodes']]);dd,ii=cKDTree(pa).query(pb);j=int(np.argmin(dd));k=int(ii[j]);oa=np.cumsum([0]+[len(q['pts']) for q in A['nodes']]);ob=np.cumsum([0]+[len(q['pts']) for q in B['nodes']]);ia=int(np.searchsorted(oa[1:],k,side='right'));ib=int(np.searchsorted(ob[1:],j,side='right'));qa=A['nodes'][ia];qb=B['nodes'][ib];ka=k-oa[ia];kb=j-ob[ib]
    bad.append({'kind':kind,'first':[A['order'],A['fiber']],'second':[B['order'],B['fiber']],'hull_lower_px':low,'nearest_sample_pair_px':float(dd[j]/pix),'witnesses':[{'case_id':qa['case'],'lambda_nm':qa['lambda'],'ray_id':int(qa['ids'][ka]),'is_control':bool(qa['control'][ka]),'source_weight':float(qa['weight'][ka])},{'case_id':qb['case'],'lambda_nm':qb['lambda'],'ray_id':int(qb['ids'][kb]),'is_control':bool(qb['control'][kb]),'source_weight':float(qb['weight'][kb])}]})
 return best,bad
def eval_pose(pose,nodes):
 groups=build_groups(DATA,pose,nodes);res={}
 for arm in ('blue','red'):
  best,bad=gap_summary([g for g in groups if g['arm']==arm],FR[arm]['pixel_mm']);res[arm]={'gaps':{k:(v[0] if v[1] else None) for k,v in best.items()},'witness':{k:([v[1][0]['order'],v[1][0]['fiber'],v[1][1]['order'],v[1][1]['fiber']] if v[1] else None) for k,v in best.items()},'uncertified_count':len(bad),'counterexamples_lt2':sum(x['nearest_sample_pair_px']<2 for x in bad),'examples':bad}
 vals=[v for a in res.values() for v in a['gaps'].values() if v is not None]
 return min(vals) if vals else 0.,res

bounds=[tuple(CFG['red_bounds'][k]) for k in ('delta_mm','dz_dx','dz_dy')]
initial=tuple(float(CFG['start_pose_red'][k]) for k in ('delta_mm','dz_dx','dz_dy'))
# Include parent-provided starting pose and deterministic bounded space filling. Each pose is common over all orders/lambdas/fibers.
trials=[initial];rng=np.random.default_rng(20261117)
while len(trials)<40:
 q=tuple(float(rng.uniform(lo,hi)) for lo,hi in bounds)
 if all(np.linalg.norm((np.asarray(q)-np.asarray(old))/np.array([.3,.007,.006]))>.08 for old in trials):trials.append(q)
history=[]
for it,pose in enumerate(trials,1):
 levels={}
 for nodes in (5,9,17):
  val,arms=eval_pose(pose,nodes);levels[str(nodes)]={'min_gap_px':val,'arms':{a:{k:v for k,v in q.items() if k!='examples'} for a,q in arms.items()}}
 history.append({'trial':it,'pose':dict(delta_mm=pose[0],dz_dx=pose[1],dz_dy=pose[2]),'proxy':False,'objective':'minimum conservative local union hull gap over same/adjacent/nonadjacent order and fiber envelopes','levels':levels})
 (CHECK/'B4c_search_checkpoint_v2.json').write_text(json.dumps({'task_id':CFG['task_id'],'completed_trials':it,'history':history},indent=2),encoding='utf-8')
 if it%5==0:print(json.dumps({'trial':it,'pose':pose,'gap17':levels['17']['min_gap_px']},flush=True))

def obj(h):return h['levels']['17']['min_gap_px']
best=max(history,key=lambda h:(obj(h),-np.linalg.norm((np.array([h['pose'][k] for k in ('delta_mm','dz_dx','dz_dy')])-np.array(initial))/np.array([.3,.007,.006]))))
bestpose=tuple(best['pose'][k] for k in ('delta_mm','dz_dx','dz_dy'))
(OUT/'B4c_pose_search_history_v2.json').write_text(json.dumps({'task_id':CFG['task_id'],'seed':20261117,'trial_limit':40,'trials_completed':len(history),'bounds':CFG['red_bounds'],'initial_pose':dict(zip(('delta_mm','dz_dx','dz_dy'),initial)),'selected_pose':best['pose'],'selected_objective_px':obj(best),'history':history,'method':'direct full saved native science+control finite sample hull evaluation at 5/9/17 levels; no proxy'},indent=2),encoding='utf-8')
print(json.dumps({'search_done':len(history),'selected_pose':best['pose'],'gap17':obj(best)},flush=True))
# Final shared pose mapped arrays and accounting.
final_cases=[]
for i,item in enumerate(DATA):
 arm=item['arm'];pose=bestpose if arm=='red' else (0.,0.,0.);m=map_case(item,pose);fr=FR[arm];out=RAW/f"B4c_final_{arm}_{item['case_id']}_m{item['order']:03d}_v2.npz"
 np.savez_compressed(out,ray_id=m['ray_id'],fiber_id=m['fiber'],source_weight=m['weight'],is_geometry_control=m['control'],accepted_branch=m['accepted'],native_valid=m['native_valid'],input_valid_by_surface=m['native']['valid'],native_loss_reason=m['native']['loss_reason'],native_raw_path=np.array(item['native_raw']),native_raw_sha256=np.array(item['native_sha256']),camera_f_mm=np.array(275.),red_pose=np.array(pose),camera_lens_hit_global_mm=m['lens_hit'],camera_lens_t_mm=m['lens_t'],camera_lens_radial_mm=m['lens_radial'],camera_lens_forward=m['lens_forward'],camera_lens_valid=m['lens_valid'],camera_original_focal_point_global_mm=m['qf'],camera_post_direction=m['post'],camera_post_valid=m['post_valid'],camera_plane_hit_global_mm=m['hit'],camera_plane_uv_mm=m['uv'],camera_plane_normal_global=m['basis']['normal'],camera_pixel_u_axis_global=m['basis']['u'],camera_pixel_v_axis_global=m['basis']['v'],camera_ccd_center_global_mm=m['basis']['center'],camera_plane_residual_mm=m['plane_residual'],camera_plane_geom_valid=m['plane_valid'],camera_ccd_inside=m['inside'])
 row={'arm':arm,'case_id':item['case_id'],'aliases':item['aliases'],'order':item['order'],'lambda_nm':item['lambda_nm'],'node_index_17':item['node_index_17'],'native_raw':item['native_raw'],'native_sha256':item['native_sha256'],'mapped_raw':str(out.relative_to(ROOT)).replace('\\','/'),'mapped_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'records':len(m['ray_id']),'lens_forward_count':int(m['lens_forward'].sum()),'lens_valid_count':int(m['lens_valid'].sum()),'plane_valid_count':int(m['plane_valid'].sum()),'ccd_inside_count':int(m['inside'].sum()),'science_input_weight_by_fiber':{},'science_lens_weight_by_fiber':{},'science_ccd_weight_by_fiber':{},'control_input_count_by_fiber':{},'control_lens_count_by_fiber':{},'control_ccd_count_by_fiber':{}}
 for f in range(1,6):
  sci=(m['fiber']==f)&(~m['control']);ctl=(m['fiber']==f)&m['control'];row['science_input_weight_by_fiber'][str(f)]=float(m['weight'][sci].sum());row['science_lens_weight_by_fiber'][str(f)]=float(m['weight'][sci&m['lens_valid']].sum());row['science_ccd_weight_by_fiber'][str(f)]=float(m['weight'][sci&m['inside']].sum());row['control_input_count_by_fiber'][str(f)]=int(ctl.sum());row['control_lens_count_by_fiber'][str(f)]=int((ctl&m['lens_valid']).sum());row['control_ccd_count_by_fiber'][str(f)]=int((ctl&m['inside']).sum())
 final_cases.append(row)
 if i%20==0:print(json.dumps({'final_map':i+1,'of':len(DATA)},flush=True))
# Final full envelope at 5/9/17 including control points and point-distance witnesses.
final_levels=[]
for n in (5,9,17):
 val,arms=eval_pose(bestpose,n);final_levels.append({'nodes':n,'minimum_gap_px':val,'arms':arms})
pose_out={'task_id':CFG['task_id'],'status':'NEEDS_REPAIR','camera_model':'ideal angular reference camera plane; not a physical OAP camera','f_mm':275.,'red_pose':best['pose'],'blue_pose':{'delta_mm':0.,'dz_dx':0.,'dz_dy':0.},'red_plane_equation_unrolled_lens_frame':'z = 275 + delta + dz_dx*x + dz_dy*y mm','pixel_basis':'orthonormal axes from independent world-plane kernel; fixed per-arm global roll and translation; included in every raw','roll_deg':{a:FR[a]['roll'] for a in FR},'translation_mm':{a:FR[a]['shift'].tolist() for a in FR},'lens_radii_mm':{a:FR[a]['lens_radius'] for a in FR},'pixels':{a:FR[a]['pixels'].tolist() for a in FR},'pixel_mm':{a:FR[a]['pixel_mm'] for a in FR},'native_trace':False,'unique_native_cases':109,'rays_per_case':23445,'geometry_kernel':'review/B4c_independent_world_plane_v1.py; 11 analytical geometry controls passed; parent uses independent scalar recalculation'}
(OUT/'B4c_final_pose_v2.json').write_text(json.dumps(pose_out,indent=2),encoding='utf-8')
(OUT/'B4c_final_mapped_index_v2.json').write_text(json.dumps({'task_id':CFG['task_id'],'pose':pose_out,'cases':final_cases},indent=2),encoding='utf-8')
(OUT/'B4c_final_gap_levels_v2.json').write_text(json.dumps({'task_id':CFG['task_id'],'pose':best['pose'],'criteria_px':2.,'complete_envelope_includes_geometry_controls':True,'levels':final_levels},indent=2),encoding='utf-8')
files=[Path(__file__),OUT/'B4c_geometry_controls_and_initial_regression_v2.json',OUT/'B4c_pose_search_history_v2.json',OUT/'B4c_final_pose_v2.json',OUT/'B4c_final_mapped_index_v2.json',OUT/'B4c_final_gap_levels_v2.json']+[RAW/Path(x['mapped_raw']).name for x in final_cases]
man={'task_id':CFG['task_id'],'scope':'bounded B4c shared reference-plane search and 109 final full-population mapped arrays','file_count':len(files),'files':[]}
for p in files:man['files'].append({'path':str(p.relative_to(TASK)).replace('\\','/'),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(OUT/'B4c_manifest_v2.json').write_text(json.dumps(man,indent=2),encoding='utf-8')
for e in man['files']:
 p=TASK/e['path'];assert p.stat().st_size==e['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256']
print(json.dumps({'complete':True,'selected_pose':best['pose'],'levels':[{k:v for k,v in x.items() if k not in ('arms',)} for x in final_levels],'manifest_files':len(files)},indent=2),flush=True)
