from __future__ import annotations
import json,hashlib,time,sys
from pathlib import Path
import numpy as np
CODE=Path(__file__).resolve().parent;ROOT=CODE.parents[2];RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
sys.path.insert(0,str(CODE));import wavefront_huygens_pilot as w
SCHED=RES/'v57_fullband_lsf_candidate_schedule_20261103.json';NODES=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
SCH=json.loads(SCHED.read_text(encoding='utf-8'));NODE=json.loads(NODES.read_text(encoding='utf-8'))['nodes'];CENTER={f:next(x for x in NODE if int(x['fiber'])==f and int(x['node'])==21) for f in range(1,6)}
OUT=RES/'v57_all_order_handoff_coverage_recheck_v1';OUT.mkdir(parents=True,exist_ok=True);DET=w.SURF['Fixed_8192_detector'];HALF=36.864;ORDERS=range(37,112)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def ap_margin(local,s):
 a=s['aperture'];v=np.asarray(local[:2],float)-np.array([a.get('dx',0),a.get('dy',0)])
 if a['type']=='circle':return float(a['radius']-np.linalg.norm(v))
 return float(np.min(np.asarray(a['half'],float)-np.abs(v)))
def trace(f,m,lam):
 s=CENTER[f];o=np.array([s['field_x_mm'],s['field_y_mm'],0.]);
 try:q=w.trace_path(o,[0,0,1],lam/1000.,m)
 except Exception as e:return {'order':m,'state':'trace_exception','first_loss':'trace_exception','error':repr(e)}
 if q['status']!='ok':
  out={'order':m,'state':q['status'],'first_loss':q.get('at')}
  if q.get('at') in w.SURF and q.get('local') is not None:out['first_loss_margin_mm']=ap_margin(q['local'],w.SURF[q['at']])
  return out
 den=float(DET['R'][:,2]@q['direction'])
 if abs(den)<1e-12:return {'order':m,'state':'parallel_detector','first_loss':'detector_plane'}
 t=float((DET['P']-q['p'])@DET['R'][:,2]/den)
 if t<=0:return {'order':m,'state':'behind_detector','first_loss':'detector_plane'}
 xy=(DET['R'].T@(q['p']+t*q['direction']-DET['P']))[:2];margin=HALF-max(abs(xy[0]),abs(xy[1]))
 return {'order':m,'state':'in_array' if margin>=0 else 'outside_array','xy_mm':xy.tolist(),'margin_mm':float(margin),'margin_px':float(margin*1000/9),'first_loss':None if margin>=0 else 'active_detector_edge'}
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
meta={'identity':'v57 all-candidate-order geometry at every saved handoff probe and dense low-band edge grid','schedule_sha256':sha(SCHED),'source_nodes_sha256':sha(NODES),'trace_code_sha256':sha(CODE/'wavefront_huygens_pilot.py'),'runner_sha256':sha(__file__),'orders':[37,111],'source':'center node 21, chief direction','active_detector_half_width_mm':HALF,'pixel_pitch_um':9,'handoff_probe_roles':['left','midpoint','right'],'low_band_grid_nm':[200,220,0.125],'limits':'geometry-only; all candidate m tested but no physical diffraction efficiencies/order assignment, finite NA/core, wavelength continuum proof, or unmodeled mechanical solids'}
# Unique fiber/lambda set covers every saved handoff endpoint/midpoint plus every 0.125nm low-band grid point for all fibers.
points={}
def add(f,l,origin):points.setdefault((int(f),round(float(l),9)),set()).add(origin)
for h in SCH['handoff_transition_probes']:
 for q in h['probes']:
  if q['role'] in ('left','midpoint','right'):add(h['fiber'],q['wavelength_nm'],'handoff_'+q['role'])
for f in range(1,6):
 for l in np.arange(200.,220.0000001,.125):add(f,float(l),'lowband_grid')
for c in SCH['lowest_centerline_margins_px']:add(c['fiber'],c['wavelength_nm'],'top50_minimum')
keys=sorted(points);cp=OUT/'checkpoint.json';rows=[];done=set()
if cp.exists():
 old=json.loads(cp.read_text(encoding='utf-8'))
 if old.get('metadata',{}).get('runner_sha256')==meta['runner_sha256']:
  rows=old.get('rows',[]);done={(int(r['fiber']),round(float(r['wavelength_nm']),9)) for r in rows}
start=time.time()
for idx,(f,lam) in enumerate(keys):
 if (f,lam) in done:continue
 out=[trace(f,m,lam) for m in ORDERS];active=[r for r in out if r['state']=='in_array'];plane=[r for r in out if r['state'] in ('in_array','outside_array')]
 best=max(active,key=lambda x:x['margin_mm']) if active else None
 row={'fiber':f,'wavelength_nm':lam,'probe_origins':sorted(points[(f,lam)]),'n_orders_tested':len(out),'active_orders':[r['order'] for r in active],'detector_plane_orders':[r['order'] for r in plane],'any_order_in_active_array':bool(active),'best_margin_order':None if best is None else best['order'],'best_margin_mm':None if best is None else best['margin_mm'],'best_margin_px':None if best is None else best['margin_px'],'orders':out}
 rows.append(row)
 if len(rows)%10==0:
  write(cp,{'metadata':meta,'stage':'all_order_direct_traces','completed':len(rows),'total':len(keys),'rows':rows,'updated_epoch_s':time.time()})
  print(json.dumps({'completed':len(rows),'total':len(keys),'fiber':f,'lambda_nm':lam,'active_orders':len(active)},ensure_ascii=False),flush=True)
# Final summaries grouped by fiber and handoff rows with no/all active branch set.
rows.sort(key=lambda r:(r['fiber'],r['wavelength_nm']))
byfiber={}
for f in range(1,6):
 rr=[r for r in rows if r['fiber']==f];empty=[r for r in rr if not r['any_order_in_active_array']];margin=[r for r in rr if r['best_margin_px'] is not None]
 byfiber[str(f)]={'points':len(rr),'any_order_active_count':len(rr)-len(empty),'no_order_active_count':len(empty),'minimum_best_order_margin_px':min((r['best_margin_px'] for r in margin),default=None),'minimum_margin_point':min(margin,key=lambda x:x['best_margin_px']) if margin else None,'no_order_points':empty}
summary={'metadata':meta,'n_fiber_lambda_points':len(rows),'orders_tested_per_point':75,'all_order_trace_count':len(rows)*75,'by_fiber':byfiber,'joint_geometric_coverage_gaps':sum(len(v['no_order_points']) for v in byfiber.values()),'scope':'Any-order geometric union only; cannot imply actual received power or extracted spectra without order efficiencies and fixed assignment/weighting.'}
write(OUT/'all_order_coverage.json',{'metadata':meta,'rows':rows});write(OUT/'summary.json',summary);write(cp,{'metadata':meta,'stage':'complete','completed':len(rows),'total':len(keys),'summary_sha256':sha(OUT/'summary.json'),'updated_epoch_s':time.time()})
print(json.dumps({'summary':str(OUT/'summary.json'),'summary_sha256':sha(OUT/'summary.json'),'points':len(rows),'traces':len(rows)*75,'any_order_gaps':summary['joint_geometric_coverage_gaps'],'overall_min_margin_px':min((v['minimum_best_order_margin_px'] for v in byfiber.values() if v['minimum_best_order_margin_px'] is not None),default=None)},ensure_ascii=False),flush=True)
