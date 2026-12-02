from __future__ import annotations
import json,hashlib,sys,math
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
CODE=Path(__file__).resolve().parent; ROOT=CODE.parents[2]
RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
sys.path.insert(0,str(CODE));import wavefront_huygens_pilot as w
GEOM=RES/'v57_fullband_geometry_refined_0p25nm.json'
SRC_PATH=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
SRC=json.loads(SRC_PATH.read_text(encoding='utf-8'))['nodes']; G=json.loads(GEOM.read_text(encoding='utf-8'))
HALF=w.DET_HALF; DET=w.SURF['Fixed_8192_detector']; PITCH_UM=9.0

def trace(f,m,lam):
 src=next(x for x in SRC if x['fiber']==f and x['node']==21);origin=np.array([src['field_x_mm'],src['field_y_mm'],0.])
 out={'fiber':f,'order':m,'wavelength_nm':float(lam)}
 try:q=w.trace_path(origin,[0,0,1],lam/1000.,m)
 except Exception as e:out.update(status='trace_exception',error=str(e));return out
 if q['status']!='ok':out.update(status=q['status'],first_loss=q.get('at'));return out
 den=float(DET['R'][:,2]@q['direction'])
 if abs(den)<1e-12:out.update(status='parallel_detector');return out
 t=float((DET['P']-q['p'])@DET['R'][:,2]/den)
 if t<=0:out.update(status='behind_detector');return out
 xy=(DET['R'].T@(q['p']+t*q['direction']-DET['P']))[:2];margin=HALF-max(abs(xy[0]),abs(xy[1]))
 out.update(status='detector_plane',detector_xy_mm=xy.tolist(),inside_active_square=bool(margin>=0),detector_edge_margin_mm=float(margin))
 return out

# Directly compute every 0.125 nm midpoint between adjacent in-array 0.25 nm track samples.
by={}
for r in G['scan_rows']:
 if r.get('status')=='detector_plane' and r.get('inside_active_square'):
  by[(int(r['fiber']),int(r['order']),round(float(r['wavelength_nm']),6))]=r
mid_tasks=set();segments=[]
for f in range(1,6):
 for m in range(37,112):
  pts=sorted((l,r) for (ff,mm,l),r in by.items() if ff==f and mm==m)
  grp=[];groups=[]
  for q in pts:
   if grp and q[0]-grp[-1][0]>.251:groups.append(grp);grp=[]
   grp.append(q)
  if grp:groups.append(grp)
  for grp in groups:
   segments.append((f,m,grp[0][0],grp[-1][0],len(grp)))
   for (a,_),(b,_) in zip(grp[:-1],grp[1:]):
    if abs((b-a)-.25)<1e-7:mid_tasks.add((f,m,round((a+b)/2,6)))
mid_rows=[]
for i,(f,m,lam) in enumerate(sorted(mid_tasks),1):
 r=trace(f,m,lam);mid_rows.append(r)
 if i%500==0:print(f'progress {i}/{len(mid_tasks)}',flush=True)
mid_by={(r['fiber'],r['order'],r['wavelength_nm']):r for r in mid_rows}
# Evaluate fixed PCHIP wavelength-to-centroid mapping calibrated only at the frozen direct 0.25 nm nodes.
metrics=[];detail=[]
for f,m,a,b,n in segments:
 pts=sorted((l,r) for (ff,mm,l),r in by.items() if ff==f and mm==m and a-1e-8<=l<=b+1e-8)
 if len(pts)<4:continue
 xs=np.array([x for x,r in pts]); xy=np.array([r['detector_xy_mm'] for x,r in pts]); interp=PchipInterpolator(xs,xy,axis=0)
 segerrs=[]
 for (l0,r0),(l1,r1) in zip(pts[:-1],pts[1:]):
  lm=round((l0+l1)/2,6);h=mid_by.get((f,m,lm))
  if not h or h.get('status')!='detector_plane' or not h.get('inside_active_square'):continue
  j=np.searchsorted(xs,lm)
  if j==0 or j==len(xs):continue
  pred=np.asarray(interp(lm));actual=np.asarray(h['detector_xy_mm']);err=(pred-actual)*1000/PITCH_UM
  # Local dispersion tangent from the direct +/-0.125 nm points, not the interpolation error itself.
  # The direct 0.25 nm calibration nodes bracket this midpoint; use them for local tangent.
  lo=next((r for x,r in pts if abs(x-(lm-.125))<1e-7),None);hi=next((r for x,r in pts if abs(x-(lm+.125))<1e-7),None)
  if lo.get('status')!='detector_plane' or hi.get('status')!='detector_plane':continue
  deriv=(np.asarray(hi['detector_xy_mm'])-np.asarray(lo['detector_xy_mm']))/.25
  speed=np.linalg.norm(deriv)*1000/PITCH_UM
  if speed<=0:continue
  unit=deriv/np.linalg.norm(deriv); along=float(err@unit); cross=float(np.linalg.norm(err-along*unit)); eqnm=along/speed
  row={'fiber':f,'order':m,'segment_nm':[a,b],'holdout_nm':lm,'xy_error_px':float(np.linalg.norm(err)),'dispersion_error_px':along,'cross_dispersion_error_px':cross,'equivalent_wavelength_error_nm':eqnm,'local_dispersion_px_per_nm':speed,'track_monotonicity_sign':[int(np.sign(np.diff(xy[:,0]).mean())),int(np.sign(np.diff(xy[:,1]).mean()))]}
  detail.append(row);segerrs.append(row)
 if segerrs:
  e=np.array([abs(x['equivalent_wavelength_error_nm']) for x in segerrs]);p=np.array([x['xy_error_px'] for x in segerrs]);c=np.array([x['cross_dispersion_error_px'] for x in segerrs])
  metrics.append({'fiber':f,'order':m,'segment_nm':[a,b],'holdouts':len(segerrs),'max_abs_wavelength_residual_nm':float(e.max()),'rms_wavelength_residual_nm':float(np.sqrt(np.mean(e**2))),'p99_abs_wavelength_residual_nm':float(np.quantile(e,.99)),'max_sensor_xy_residual_px':float(p.max()),'max_cross_dispersion_residual_px':float(c.max())})
inputs={'v57_zmx_sha256':'DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB','v53_surface_table_sha256':'66A10D25B4E2BFB9087C9F9C5E86A0F0724CD7A2DD57FB1413787C96CC8ED6E5','source_node_table_sha256':hashlib.sha256(SRC_PATH.read_bytes()).hexdigest().upper(),'geometry_0p25_sha256':hashlib.sha256(GEOM.read_bytes()).hexdigest().upper(),'wavefront_code_sha256':hashlib.sha256((CODE/'wavefront_huygens_pilot.py').read_bytes()).hexdigest().upper(),'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper()}
out={'identity':'v57 fixed candidate only','calibration':'per-fiber, per-order, per-contiguous-active-array-segment PCHIP of detector-local x(lambda),y(lambda), using all direct 0.25 nm nodes; holdout is direct geometry at intervening 0.125 nm midpoints','error_definition':'sensor x/y Euclidean error in 9um pixels; error projected onto local dispersion tangent is equivalent wavelength residual; orthogonal component reported separately','assumptions':['centerline source node21 only','uniform no efficiency assumptions','only centerline tracks inside detector active square are included','does not yet define image extraction windows or finite-core PSF/LSF'], 'segments':len(segments),'midpoint_trace_count':len(mid_rows),'midpoint_inside_array_count':sum(r.get('inside_active_square',False) for r in mid_rows),'evaluated_branch_count':len(metrics),'holdout_count':len(detail),'inputs_sha256':inputs,'branch_metrics':metrics,'worst_by_wavelength_residual':sorted(metrics,key=lambda x:x['max_abs_wavelength_residual_nm'],reverse=True)[:30],'worst_individual_holdouts':sorted(detail,key=lambda x:abs(x['equivalent_wavelength_error_nm']),reverse=True)[:100],'all_holdout_details':detail,'midpoint_direct_traces':mid_rows,'status':'IN PROGRESS: geometric wavelength-calibration residual only; not extraction LSF or 0.020 nm acceptance'}
outp=RES/'v57_calibration_0p25nm_holdout_0p125.json';outp.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps({'midpoints':len(mid_rows),'inside':out['midpoint_inside_array_count'],'segments':len(segments),'evaluated':len(metrics),'holdouts':len(detail),'worst':out['worst_by_wavelength_residual'][:5],'output':str(outp)},ensure_ascii=False),flush=True)
