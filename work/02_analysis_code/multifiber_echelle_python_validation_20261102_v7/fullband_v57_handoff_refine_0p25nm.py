from __future__ import annotations
import json,hashlib
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
CODE=Path(__file__).resolve().parent;ROOT=CODE.parents[2];RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
import sys;sys.path.insert(0,str(CODE));import wavefront_huygens_pilot as w
coarse10=json.loads((RES/'v57_fullband_geometry_coarse_10nm.json').read_text(encoding='utf-8'))
coarse2=json.loads((RES/'v57_fullband_geometry_coarse_2nm.json').read_text(encoding='utf-8'))
SRC=json.loads((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json').read_text(encoding='utf-8'))['nodes']
HALF=w.DET_HALF;DET=w.SURF['Fixed_8192_detector'];ORDERS=set(range(37,112));FIBERS=range(1,6)

def ap_margin(local,s):
 a=s['aperture'];v=np.asarray(local[:2],float)-np.array([a.get('dx',0),a.get('dy',0)])
 if a['type']=='circle':return float(a['radius']-np.linalg.norm(v))
 return float(np.min(np.asarray(a['half'],float)-np.abs(v)))
def trace(f,m,lam):
 src=next(x for x in SRC if x['fiber']==f and x['node']==21);origin=np.array([src['field_x_mm'],src['field_y_mm'],0.])
 row={'fiber':f,'order':m,'wavelength_nm':float(lam)}
 try:q=w.trace_path(origin,[0,0,1],lam/1000.,m)
 except Exception as e:row.update(status='trace_exception',first_loss='trace_exception',error=str(e));return row
 if q['status']!='ok':
  row.update(status=q['status'],first_loss=q.get('at'))
  if q.get('at') in w.SURF and q.get('local') is not None:row['first_loss_aperture_margin_mm']=ap_margin(q['local'],w.SURF[q['at']])
  return row
 margins=[{'surface':h['surface'],'margin_mm':ap_margin(h['local'],w.SURF[h['surface']])} for h in q['hits']]
 den=float(DET['R'][:,2]@q['direction'])
 if abs(den)<1e-12:row.update(status='parallel_detector',first_loss='detector_plane');return row
 t=float((DET['P']-q['p'])@DET['R'][:,2]/den)
 if t<=0:row.update(status='behind_detector',first_loss='detector_plane');return row
 xy=(DET['R'].T@(q['p']+t*q['direction']-DET['P']))[:2];margin=HALF-max(abs(xy[0]),abs(xy[1]))
 row.update(status='detector_plane',first_loss=None if margin>=0 else 'active_detector_edge',surface_aperture_margins_mm=margins,min_surface_aperture_margin_mm=min(x['margin_mm'] for x in margins),detector_xy_mm=xy.tolist(),detector_edge_margin_mm=float(margin),nearest_edge_pixels=float(margin*1000/9),inside_active_square=bool(margin>=0))
 return row
# Collect all 10 nm intervals for each of five fibers and include active orders seen anywhere in each 10 nm span on either sampling level.
tasks={};interval_meta=[]
for f in FIBERS:
 for a in np.arange(200.,600.,10.):
  b=a+10.;sid=f'f{f}_{int(a)}_{int(b)}';cand=set()
  for source in (coarse10,coarse2):
   for r in source['scan_rows']:
    if r['fiber']==f and a-1e-9<=r['wavelength_nm']<=b+1e-9 and r.get('inside_active_square'):cand.add(int(r['order']))
  cand|={m+q for m in list(cand) for q in (-1,1) if 37<=m+q<=111}
  interval_meta.append({'id':sid,'fiber':f,'interval_nm':[a,b],'candidate_orders':sorted(cand)})
  lamgrid=np.round(np.linspace(a,b,41),6) # 0.25 nm spacing, includes both sides and midpoint
  for m in cand:
   for lam in lamgrid:
    key=(f,m,float(lam));entry=tasks.setdefault(key,{'interval_ids':[]})
    entry['interval_ids'].append(sid)
rows=[]
for (f,m,lam),meta in sorted(tasks.items()):
 r=trace(f,m,lam);r['interval_ids']=meta['interval_ids'];rows.append(r)
# Summarize active centerline segments and extrema by fiber/order. A sampled boundary is bracketed within 0.25 nm; this is a grid bracket, not a rigorous optical interpolation bound.
segments={};transition_brackets=[]
for f in FIBERS:
 for m in range(37,112):
  rr=sorted([r for r in rows if r['fiber']==f and r['order']==m],key=lambda r:r['wavelength_nm'])
  if not rr:continue
  states=[bool(r.get('inside_active_square',False)) for r in rr]
  good=[r for r in rr if r.get('inside_active_square')]
  if good:
   groups=[];g=[good[0]]
   for p in good[1:]:
    if p['wavelength_nm']-g[-1]['wavelength_nm']<=0.251:g.append(p)
    else:groups.append(g);g=[p]
   groups.append(g)
   segments[f'f{f}_m{m}']=[{'wavelength_nm':[g[0]['wavelength_nm'],g[-1]['wavelength_nm']],'sample_count':len(g),'min_array_margin_pixels':min(x['nearest_edge_pixels'] for x in g),'min_array_margin_sample_nm':min(g,key=lambda x:x['nearest_edge_pixels'])['wavelength_nm']} for g in groups]
  for p,q in zip(rr[:-1],rr[1:]):
   if p.get('inside_active_square',False)!=q.get('inside_active_square',False):transition_brackets.append({'fiber':f,'order':m,'lambda_bracket_nm':[p['wavelength_nm'],q['wavelength_nm']],'bracket_width_nm':q['wavelength_nm']-p['wavelength_nm'],'inside_left':bool(p.get('inside_active_square',False)),'inside_right':bool(q.get('inside_active_square',False))})
# Per wavelength group, count active orders and measure nearest centerline spacing for adjacent m centers on the same fixed detector plane.
by_fk={}
for r in rows:
 if r.get('status')=='detector_plane' and r.get('inside_active_square'):
  by_fk.setdefault((r['fiber'],r['wavelength_nm']),{})[r['order']]=np.asarray(r['detector_xy_mm'])
coactive=[]
for (f,lam),d in sorted(by_fk.items()):
 ms=sorted(d);adj=[(a,b) for a,b in zip(ms[:-1],ms[1:]) if b==a+1]
 if adj:
  sep=[{'orders':[a,b],'center_separation_um':float(np.linalg.norm(d[a]-d[b])*1000)} for a,b in adj]
  coactive.append({'fiber':f,'wavelength_nm':lam,'active_orders':ms,'adjacent_order_center_spacing':sep,'minimum_spacing_um':min(x['center_separation_um'] for x in sep)})
# Pairwise nearest distances between adjacent order centerline polylines (different wavelengths allowed; reports track crossing candidates, not PSF crosstalk).
track_pairs=[]
for f in FIBERS:
 for m in range(37,111):
  a=np.asarray([r['detector_xy_mm'] for r in rows if r['fiber']==f and r['order']==m and r.get('inside_active_square')],float)
  b=np.asarray([r['detector_xy_mm'] for r in rows if r['fiber']==f and r['order']==m+1 and r.get('inside_active_square')],float)
  if len(a) and len(b):
   d=cdist(a,b);i,j=np.unravel_index(np.argmin(d),d.shape);track_pairs.append({'fiber':f,'orders':[m,m+1],'nearest_track_center_separation_um':float(d[i,j]*1000),'point_a_mm':a[i].tolist(),'point_b_mm':b[j].tolist(),'within_one_pixel':bool(d[i,j]*1000<9)})
inputs={'v57_zmx_sha256':'DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB','v53_surface_table_sha256':'66A10D25B4E2BFB9087C9F9C5E86A0F0724CD7A2DD57FB1413787C96CC8ED6E5','v60_source_table_sha256':hashlib.sha256((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json').read_bytes()).hexdigest().upper(),'wavefront_trace_code_sha256':hashlib.sha256((CODE/'wavefront_huygens_pilot.py').read_bytes()).hexdigest().upper(),'coarse10_sha256':hashlib.sha256((RES/'v57_fullband_geometry_coarse_10nm.json').read_bytes()).hexdigest().upper(),'coarse2_sha256':hashlib.sha256((RES/'v57_fullband_geometry_coarse_2nm.json').read_bytes()).hexdigest().upper(),'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper()}
out={'identity':'v57 fixed candidate; geometry scan only; v41 scan not used','refinement':'for each of 200 fiber×10-nm intervals, candidate orders are those landing in array in either coarse scan plus adjacent m; direct trace at 0.25 nm intervals including left/mid/right','interval_count':len(interval_meta),'unique_direct_trace_count':len(rows),'unique_lambda_nodes':sorted(set(r['wavelength_nm'] for r in rows)),'detector_active_half_width_mm':HALF,'pixels':8192,'pixel_pitch_um':9.,'source_nodes':'center node21 of each fiber; no core-area/NA-angle coverage','mechanical_boundary':'sequential surface clear apertures only; v57 Python model has BODIES={} and no mirror/detector package solids; do not infer absence of physical obstruction','transition_brackets_nm':transition_brackets,'order_segments_by_fiber_order':segments,'same_wavelength_adjacent_order_centers':coactive,'adjacent_order_track_nearest_centerline':track_pairs,'counts':{'rows':len(rows),'detector_plane':sum(r.get('status')=='detector_plane' for r in rows),'in_active_array':sum(r.get('inside_active_square',False) for r in rows),'transitions':len(transition_brackets),'no_active_order_sample_on_refined_grid':sum(1 for f in FIBERS for lam in sorted(set(r['wavelength_nm'] for r in rows if r['fiber']==f)) if not any(r['fiber']==f and r['wavelength_nm']==lam and r.get('inside_active_square') for r in rows))},'input_sha256':inputs,'status':'REFINED CENTERLINE GEOMETRY ONLY; no full core, NA cone, actual solids, PSF/LSF or finite-interval proof','scan_rows':rows,'intervals':interval_meta}
outp=RES/'v57_fullband_geometry_refined_0p25nm.json';outp.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps({'intervals':len(interval_meta),'traces':len(rows),'active':out['counts']['in_active_array'],'transitions':len(transition_brackets),'within_one_pixel_pairs':sum(x['within_one_pixel'] for x in track_pairs),'output':str(outp)},ensure_ascii=False),flush=True)
