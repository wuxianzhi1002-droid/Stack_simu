from __future__ import annotations
import json,sys,hashlib
from pathlib import Path
import numpy as np
CODE=Path(__file__).resolve().parent;ROOT=CODE.parents[2];RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
sys.path.insert(0,str(CODE));import wavefront_huygens_pilot as w
SRC=json.loads((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json').read_text(encoding='utf-8'))['nodes']
FIBERS=range(1,6);ORDERS=range(37,112);LAM=np.arange(200.,600.0001,10.)
DET=w.SURF['Fixed_8192_detector'];HALF=w.DET_HALF

def aperture_margin(hit,s):
 a=s['aperture'];loc=np.asarray(hit['local'][:2],float)-np.array([a.get('dx',0),a.get('dy',0)])
 if a['type']=='circle':return float(a['radius']-np.linalg.norm(loc))
 return float(np.min(np.asarray(a['half'],float)-np.abs(loc)))

def one(origin,fiber,lam_nm,m):
 r={'fiber':fiber,'wavelength_nm':float(lam_nm),'order':int(m)}
 try:q=w.trace_path(origin,[0,0,1],lam_nm/1000.,m)
 except Exception as e:r.update(status='exception',first_loss='trace_exception',error=repr(e));return r
 r['trace_status']=q['status']
 if q['status']!='ok':r.update(status='blocked_or_no_detector_path',first_loss=q.get('at'),failure=q.get('status'));return r
 margins=[]
 for h in q['hits']:
  s=w.SURF[h['surface']];mar=aperture_margin(h,s);margins.append({'surface':h['surface'],'margin_mm':mar})
 r['aperture_margins_mm']=margins;r['min_clear_aperture_margin_mm']=min(x['margin_mm'] for x in margins)
 den=float(np.dot(q['direction'],DET['R'][:,2]))
 if abs(den)<1e-12:r.update(status='parallel_to_detector',first_loss='detector_plane');return r
 t=float(np.dot(DET['P']-q['p'],DET['R'][:,2])/den)
 if t<=0:r.update(status='behind_detector',first_loss='detector_plane');return r
 loc=DET['R'].T@(q['p']+t*q['direction']-DET['P']);xy=loc[:2];dm=HALF-max(abs(xy[0]),abs(xy[1]))
 r.update(status='reaches_detector_plane',detector_xy_mm=xy.tolist(),detector_edge_margin_mm=float(dm),inside_active_square=bool(dm>=0),nearest_edge_pixels=float(dm*1000/9),first_loss=None if dm>=0 else 'active_detector_edge',throughput='unit rays; no coating/obscuration weighting')
 return r

rows=[]
for lam in LAM:
 for m in ORDERS:
  for fib in FIBERS:
   src=next(x for x in SRC if x['fiber']==fib and x['node']==21)
   origin=np.array([src['field_x_mm'],src['field_y_mm'],0.])
   rows.append(one(origin,fib,lam,m))
summary={}
for m in ORDERS:
 for fib in FIBERS:
  rs=[r for r in rows if r['order']==m and r['fiber']==fib]
  good=[r for r in rs if r.get('inside_active_square')]
  plane=[r for r in rs if r.get('status')=='reaches_detector_plane']
  if good:summary[f'm{m}_f{fib}']={'active_sample_count':len(good),'detector_plane_count':len(plane),'wavelength_min_nm':min(r['wavelength_nm'] for r in good),'wavelength_max_nm':max(r['wavelength_nm'] for r in good),'min_array_margin_mm':min(r['detector_edge_margin_mm'] for r in good),'min_array_margin_pixels':min(r['nearest_edge_pixels'] for r in good),'max_array_margin_mm':max(r['detector_edge_margin_mm'] for r in good),'bbox_x_mm':[min(r['detector_xy_mm'][0] for r in good),max(r['detector_xy_mm'][0] for r in good)],'bbox_y_mm':[min(r['detector_xy_mm'][1] for r in good),max(r['detector_xy_mm'][1] for r in good)]}
active_by_f={}
for f in FIBERS:
 active_by_f[f]={}
 for lam in LAM:active_by_f[f][float(lam)]=sorted(r['order'] for r in rows if r['fiber']==f and r['wavelength_nm']==float(lam) and r.get('inside_active_square'))
trans=[]
for f in FIBERS:
 for a,b in zip(LAM[:-1],LAM[1:]):
  aa=set(active_by_f[f][float(a)]);bb=set(active_by_f[f][float(b)])
  if aa!=bb:trans.append({'fiber':f,'interval_nm':[float(a),float(b)],'active_orders_left':sorted(aa),'active_orders_right':sorted(bb),'candidate_boundary_orders':sorted(aa^bb)})
boxes=[]
for f in FIBERS:
 for m in ORDERS:
  ss=summary.get(f'm{m}_f{f}')
  if ss:boxes.append((f,m,ss))
possible=[]
for f in FIBERS:
 bs=[x for x in boxes if x[0]==f]
 for (f1,m1,a),(f2,m2,b) in zip(bs[:-1],bs[1:]):
  dx=max(0.,min(a['bbox_x_mm'][1],b['bbox_x_mm'][1])-max(a['bbox_x_mm'][0],b['bbox_x_mm'][0]));dy=max(0.,min(a['bbox_y_mm'][1],b['bbox_y_mm'][1])-max(a['bbox_y_mm'][0],b['bbox_y_mm'][0]))
  possible.append({'fiber':f,'orders':[m1,m2],'bbox_intersection_x_mm':dx,'bbox_intersection_y_mm':dy,'candidate_overlap':bool(dx>0 and dy>0)})
inputs={'python_runner':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper(),'v57_zmx':'DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB','v53_surface_table':'66A10D25B4E2BFB9087C9F9C5E86A0F0724CD7A2DD57FB1413787C96CC8ED6E5','v60_source_table':hashlib.sha256((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json').read_bytes()).hexdigest().upper(),'wavefront_trace_code':hashlib.sha256((CODE/'wavefront_huygens_pilot.py').read_bytes()).hexdigest().upper()}
out={'identity':'fixed v57 candidate; not v41 geometry','wavelength_grid_nm':LAM.tolist(),'lambda_step_nm':10.,'orders':list(ORDERS),'fibers':list(FIBERS),'source_node':'v60/v57-bound center node 21 for each fiber','ray_model':'sequential v57 as-built clear apertures, scalar chief rays; BODIES={} in current trace source, so only modeled surfaces can clip; prism housings/holders/detector package are not included','detector_active_square_half_width_mm':HALF,'pixel_um':9.,'raw_sample_count':len(rows),'input_sha256':inputs,'counts':{'trace_failure':sum(r.get('status') in ('blocked_or_no_detector_path','exception','parallel_to_detector','behind_detector') for r in rows),'detector_plane':sum(r.get('status')=='reaches_detector_plane' for r in rows),'inside_active_array':sum(r.get('inside_active_square',False) for r in rows)},'order_fiber_summary':summary,'order_intersection_bbox_candidates':possible,'coarse_order_handoffs_between_samples':trans,'scan_rows':rows,'status':'COARSE SCREEN ONLY; refine all branch transitions/minimum margins; no finite-core, obstruction-body, diffraction or LSF qualification'}
path=RES/'v57_fullband_geometry_coarse_10nm.json';path.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps({'count':len(rows),'counts':out['counts'],'summary_count':len(summary),'transition_count':len(trans),'possible_boxes':sum(x['candidate_overlap'] for x in possible),'output':str(path)},ensure_ascii=False),flush=True)
