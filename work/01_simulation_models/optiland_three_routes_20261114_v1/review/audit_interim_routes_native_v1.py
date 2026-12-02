from pathlib import Path
import json,hashlib,time
import numpy as np
B=Path('work/01_simulation_models/optiland_three_routes_20261114_v1'); O=B/'review'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01','scope':'Independent interim audit of current saved A/B outputs. No new native solve, no route pass.','inputs':{},'A':{},'B':{}}
for q in (0,1,2):
 p=B/f'route_A/executor/results/routeA_full_summary_v6_d25_q+{q}_v6.json'; d=json.loads(p.read_text(encoding='utf-8'));out['inputs'][str(p)]=sha(p)
 nums=[v for r in d for v in r['inside_CCD'].values()]
 aa={'conditions':len(d),'orders':sorted(set(r['order'] for r in d)),'histories':sum(r['rays'] for r in d),'zero_fiber_conditions':sum(v==0 for v in nums),'minimum_CCD_weight_of_quadrature':min(nums),'maximum_direction_residual':max(r['native_cross_grating_direction_residual'] for r in d),'minimum_forward_mm_in_report':min(r['minimum_forward_segment_mm_among_transmitted'] for r in d if r['minimum_forward_segment_mm_among_transmitted'] is not None),'raw_checks':[]}
 for m in (44,65,87,131):
  r=next(x for x in d if x['order']==m and '_wl08.' in x['raw_file']);p=B/'route_A/executor/raw'/r['raw_file'];z=np.load(p);w=z['weight_by_surface'];v=z['direction_design'];f=z['forward_distance_by_segment_mm'];live=w[:,1:]>0
  aa['raw_checks'].append({'file':p.name,'sha_ok':sha(p)==r['sha256'],'shape':list(w.shape),'negative_weights':int((w<0).sum()),'growing_weights':int((np.diff(w,axis=1)>1e-12).sum()),'nonforward_active_segments':int(((f<=0)&live).sum()),'unit_direction_maxerr_active':float(np.max(np.abs(np.linalg.norm(v,axis=-1)[w>0]-1))), 'inside_count':int(z['ccd_active'].sum())})
 out['A'][str(q)]=aa
p=B/'route_B/results/global_path_audit_summary_v1.json';d=json.loads(p.read_text(encoding='utf-8'));out['inputs'][str(p)]=sha(p)
out['B']['reported_first_loss_stage_counts']=d['first_loss_stage_counts'];out['B']['reported_raw_files']=d['raw_files'];out['B']['reported_histories']=d['ray_histories'];out['B']['counts_warning']='Geometric intersection tallies may include repeated hits and already dead segment coordinates; not equivalent to surviving-power loss.'
mp=next((B/'route_B/results/collision_overlays').glob('*_global_mask_v1.npz'));z=np.load(mp);rp=B/'route_B/raw'/str(z['raw_file']);r=np.load(rp);w=r['weight_by_surface'];loss=z['loss_stage'];actual=z['weight_by_surface_corrected'];expected=w.copy()
for k in range(w.shape[1]):expected[loss<=k,k:]=0
out['B']['overlay_check']={'mask':str(mp),'mask_sha256':sha(mp),'raw':str(rp),'raw_sha256':sha(rp),'first_loss_stage_definition':'k means blocker before surface k; all weights k onward must be zero','differing_weight_cells_from_required_rule':int(np.sum(np.abs(expected-actual)>1e-15)),'reported_CCD_weight_sum':float(actual[:,-1].sum()),'required_CCD_weight_sum':float(expected[:,-1].sum()),'not_a_valid_physical_loss_estimate_yet':'Must first ensure intersections use forward/live segments and valid apertures; this check only tests documented index semantics.'}
out['validation']='L1 independent audit executed; finite saved sample consistency only; all route/system qualification pending.'
(O/'interim_routes_native_review_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:{q:{a:b for a,b in x.items() if a not in ('raw_checks','orders')} for q,x in v.items()} if k=='A' else v for k,v in out.items() if k in ('A','B')},ensure_ascii=False,indent=2))
