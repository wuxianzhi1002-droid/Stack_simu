from __future__ import annotations
import json, hashlib, time, sys
from pathlib import Path
import numpy as np
CODE=Path(__file__).resolve().parent
ROOT=CODE.parents[2]
RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
sys.path.insert(0,str(CODE))
import wavefront_huygens_pilot as w
SCHEDULE=RES/'v57_fullband_lsf_candidate_schedule_20261103.json'
SOURCE_NODES=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
OUT=RES/'v57_handoff_midpoint_top50_fine_recheck_v1'
OUT.mkdir(parents=True,exist_ok=True)
SCH=json.loads(SCHEDULE.read_text(encoding='utf-8'))
NODES=json.loads(SOURCE_NODES.read_text(encoding='utf-8'))['nodes']
BY_FIBER={f:[x for x in NODES if int(x['fiber'])==f] for f in range(1,6)}
CENTER={f:next(x for x in BY_FIBER[f] if int(x['node'])==21) for f in range(1,6)}
DET=w.SURF['Fixed_8192_detector']; HALF=36.864

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def ap_margin(local,s):
 a=s['aperture'];v=np.asarray(local[:2],float)-np.array([a.get('dx',0),a.get('dy',0)])
 if a['type']=='circle': return float(a['radius']-np.linalg.norm(v))
 return float(np.min(np.asarray(a['half'],float)-np.abs(v)))
def trace(f,m,lam):
 src=CENTER[f];origin=np.array([src['field_x_mm'],src['field_y_mm'],0.]);row={'fiber':f,'order':m,'wavelength_nm':float(lam)}
 try:q=w.trace_path(origin,[0,0,1],lam/1000.,m)
 except Exception as e:return row|{'state':'trace_exception','first_loss':'trace_exception','error':repr(e)}
 if q['status']!='ok':
  out={'state':q['status'],'first_loss':q.get('at')}
  if q.get('at') in w.SURF and q.get('local') is not None:out['first_loss_aperture_margin_mm']=ap_margin(q['local'],w.SURF[q['at']])
  return row|out
 ap=[{'surface':h['surface'],'margin_mm':ap_margin(h['local'],w.SURF[h['surface']])} for h in q['hits']]
 den=float(DET['R'][:,2]@q['direction'])
 if abs(den)<1e-12:return row|{'state':'parallel_detector','first_loss':'detector_plane','surface_margins':ap}
 t=float((DET['P']-q['p'])@DET['R'][:,2]/den)
 if t<=0:return row|{'state':'behind_detector','first_loss':'detector_plane','surface_margins':ap}
 xy=(DET['R'].T@(q['p']+t*q['direction']-DET['P']))[:2];margin=HALF-max(abs(xy[0]),abs(xy[1]))
 return row|{'state':'in_array' if margin>=0 else 'outside_array','detector_xy_mm':xy.tolist(),'edge_margin_mm':float(margin),'edge_margin_px':float(margin*1000/9),'surface_margins':ap,'minimum_surface_margin_mm':min(a['margin_mm'] for a in ap)}
def transition(a,b,fa,fm, left_inside, cache):
 # Use a cached midpoint result if available and bisect the centerline in the original bracket.
 lo=float(a);hi=float(b);slo=bool(left_inside)
 for _ in range(9):
  mid=(lo+hi)/2.;key=(fa,fm,round(mid,9))
  q=cache.get(key)
  if q is None:q=trace(fa,fm,mid);cache[key]=q
  inside=q['state']=='in_array'
  if inside==slo:lo=mid
  else:hi=mid
 return {'lambda_inside_nm':lo if slo else hi,'lambda_outside_nm':hi if slo else lo,'bracket_after_9_bisections_nm':[lo,hi],'residual_width_nm':hi-lo}

def write_json(path,data): path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
meta={'identity':'v57 direct geometry recheck: all 739 saved 0.25nm handoff midpoints plus fine local scan around top50 centerline branch-margin candidates','schedule_sha256':sha(SCHEDULE),'source_nodes_sha256':sha(SOURCE_NODES),'trace_code_sha256':sha(CODE/'wavefront_huygens_pilot.py'),'runner_sha256':sha(__file__),'active_detector_half_width_mm':HALF,'pixel_pitch_um':9,'source':'v60 node21 chief only','fine_minimum_grid_step_nm':0.025,'fine_minimum_halfwidth_nm':0.5,'transition_refinement':'9 bisections of each saved 0.25nm state-change bracket (nominal final interval 0.00048828125nm)'}
cp_path=OUT/'checkpoint.json'; cache={};mid_rows=[];min_rows=[];trans_rows=[]
# 1. Directly trace every saved handoff midpoint; also retain existing endpoints to compare state.
for idx,h in enumerate(SCH['handoff_transition_probes']):
 f=int(h['fiber']);m=int(h['order']);a,b=map(float,h['bracket_nm']);mid=(a+b)/2.;key=(f,m,round(mid,9));r=trace(f,m,mid);cache[key]=r
 lp=next(x for x in h['probes'] if x['role']=='left');rp=next(x for x in h['probes'] if x['role']=='right')
 direct_left=trace(f,m,float(lp['wavelength_nm']));direct_right=trace(f,m,float(rp['wavelength_nm']))
 cache[(f,m,round(float(lp['wavelength_nm']),9))]=direct_left;cache[(f,m,round(float(rp['wavelength_nm']),9))]=direct_right
 row={'fiber':f,'order':m,'saved_bracket_nm':[a,b],'midpoint_nm':mid,'saved_endpoint_states':[bool(h['inside_left']),bool(h['inside_right'])],'direct_endpoint_states':[direct_left['state']=='in_array',direct_right['state']=='in_array'],'midpoint':r,'midpoint_matches_linear_edge_margin_prediction':None}
 if 'edge_margin_mm' in direct_left and 'edge_margin_mm' in direct_right and 'edge_margin_mm' in r:
  predicted=(direct_left['edge_margin_mm']+direct_right['edge_margin_mm'])/2
  row['linear_midpoint_margin_mm']=predicted;row['midpoint_margin_nonlinearity_mm']=r['edge_margin_mm']-predicted
  row['midpoint_matches_linear_edge_margin_prediction']=abs(row['midpoint_margin_nonlinearity_mm'])<1e-9
 li=direct_left['state']=='in_array';ri=direct_right['state']=='in_array'
 if li!=ri:row['refined_transition']=transition(a,b,f,m,li,cache)
 else:row['endpoint_state_changed_vs_saved']=([li,ri]!=[bool(h['inside_left']),bool(h['inside_right'])])
 mid_rows.append(row)
 if (idx+1)%50==0:
  write_json(cp_path,{'metadata':meta,'stage':'handoff_midpoints','completed':idx+1,'total':len(SCH['handoff_transition_probes']),'rows':mid_rows,'cache_size':len(cache),'updated_epoch_s':time.time()})
write_json(OUT/'handoff_midpoint_recheck.json',{'metadata':meta,'rows':mid_rows})
# 2. Fine wavelength scans around each saved top-50 sampled branch minimum, bounded by its branch interval.
branches={}
for x in SCH['branch_segment_minima']:branches.setdefault((int(x['fiber']),int(x['order'])),[]).append(x)
for idx,c in enumerate(SCH['lowest_centerline_margins_px']):
 f=int(c['fiber']);m=int(c['order']);lam0=float(c['wavelength_nm']);candidates=branches.get((f,m),[]);containing=[x for x in candidates if float(x['segment_nm'][0])-1e-8<=lam0<=float(x['segment_nm'][1])+1e-8];branch=(containing or candidates);branch=min(branch,key=lambda x:abs(float(x.get('minimum_margin_lambda_nm',lam0))-lam0)) if branch else {};seg=branch.get('segment_nm',[max(200,lam0-.5),min(600,lam0+.5)])
 lo=max(float(seg[0]),lam0-.5,200.);hi=min(float(seg[1]),lam0+.5,600.)
 grid=np.unique(np.round(np.linspace(lo,hi,max(2,int(round((hi-lo)/.025))+1)),9));rr=[]
 for lam in grid:
  key=(f,m,float(lam));r=cache.get(key)
  if r is None:r=trace(f,m,float(lam));cache[key]=r
  rr.append(r)
 valid=[r for r in rr if 'edge_margin_px' in r]
 old=float(c.get('nearest_edge_pixels',c.get('detector_edge_margin_mm',0)*1000/9))
 best=min(valid,key=lambda r:r['edge_margin_px']) if valid else None
 states=[r['state']=='in_array' for r in rr];crossings=[]
 for x,y,si,sj in zip(rr[:-1],rr[1:],states[:-1],states[1:]):
  if si!=sj:crossings.append({'bracket_nm':[x['wavelength_nm'],y['wavelength_nm']],'width_nm':y['wavelength_nm']-x['wavelength_nm'],'inside_left':si,'inside_right':sj})
 min_rows.append({'fiber':f,'order':m,'saved_minimum_nm':lam0,'saved_margin_px':old,'segment_nm':seg,'fine_scan_nm':[float(grid[0]),float(grid[-1])],'step_nm_max':float(np.max(np.diff(grid))) if len(grid)>1 else None,'n_direct_samples':len(rr),'fine_minimum_margin_px':None if best is None else best['edge_margin_px'],'fine_minimum_lambda_nm':None if best is None else best['wavelength_nm'],'minimum_change_px':None if best is None else best['edge_margin_px']-old,'state_transition_brackets':crossings,'samples':rr})
 if (idx+1)%5==0:
  write_json(cp_path,{'metadata':meta,'stage':'top50_fine_minima','completed':idx+1,'total':len(SCH['lowest_centerline_margins_px']),'midpoints_done':len(mid_rows),'rows':min_rows,'cache_size':len(cache),'updated_epoch_s':time.time()})
# Summary and final hashes.
mid_inside=sum(r['midpoint']['state']=='in_array' for r in mid_rows);mid_plane=sum(r['midpoint']['state'] in ('in_array','outside_array') for r in mid_rows)
refined=[r['refined_transition']['residual_width_nm'] for r in mid_rows if 'refined_transition' in r]
summary={'metadata':meta,'handoff_midpoints':{'n':len(mid_rows),'direct_detector_plane':mid_plane,'direct_in_array':mid_inside,'midpoint_outside_or_blocked':len(mid_rows)-mid_inside,'direct_endpoints_disagree_saved':sum(r.get('endpoint_state_changed_vs_saved',False) for r in mid_rows),'direct_transition_bisections':len(refined),'max_final_transition_bracket_nm':max(refined) if refined else None,'max_abs_midpoint_vs_linear_margin_mm':max((abs(r.get('midpoint_margin_nonlinearity_mm',0)) for r in mid_rows),default=None)},'top50_minima':{'n':len(min_rows),'overall_fine_minimum_px':min((r['fine_minimum_margin_px'] for r in min_rows if r['fine_minimum_margin_px'] is not None),default=None),'overall_fine_minimum_case':min(min_rows,key=lambda r:r['fine_minimum_margin_px'] if r['fine_minimum_margin_px'] is not None else float('inf')),'state_change_bracket_count':sum(len(r['state_transition_brackets']) for r in min_rows)},'scope_limit':'Chief-ray centerline geometry only; no finite-core/NA, diffraction/order efficiencies, or unmodeled solids. Sampled/bisected boundary is not a rigorous continuous-wavelength proof.'}
write_json(OUT/'top50_fine_minima.json',{'metadata':meta,'rows':min_rows})
write_json(OUT/'summary.json',summary)
write_json(cp_path,{'metadata':meta,'stage':'complete','completed':len(min_rows),'total':len(min_rows),'midpoints_done':len(mid_rows),'cache_size':len(cache),'summary_sha256':sha(OUT/'summary.json'),'updated_epoch_s':time.time()})
print(json.dumps({'summary':str(OUT/'summary.json'),'summary_sha256':sha(OUT/'summary.json'),'midpoint_count':len(mid_rows),'top50_count':len(min_rows),'cache_traces':len(cache),'minimum_margin_px':summary['top50_minima']['overall_fine_minimum_px'],'n_handoff_bisected':len(refined),'max_transition_bracket_nm':summary['handoff_midpoints']['max_final_transition_bracket_nm']},ensure_ascii=False),flush=True)
