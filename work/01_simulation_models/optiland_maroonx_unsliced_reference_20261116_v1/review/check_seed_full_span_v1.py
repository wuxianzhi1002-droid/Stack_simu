from pathlib import Path
import json,math,importlib.util,time
import numpy as np
T=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('pupil',T/'review/audit_seed_pupil_jacobian_v1.py');U=importlib.util.module_from_spec(spec);spec.loader.exec_module(U)
R=U.R;S=U.S;R.cross=S.cross
seeds=json.loads((T/'review/axis_seed_search_v1.json').read_text(encoding='utf-8'))['seeds']
checks=json.loads((T/'review/seed_pupil_jacobian_audit_v1.json').read_text(encoding='utf-8'))['rows']
start=time.time();rows=[]
for ch in checks:
 if not ch['all_pupil_and_axis_budget_checks']:continue
 seed=seeds[ch['seed_index']];arms=[];good=True
 for arm,c in zip(seed['arms'],ch['pupil_checks']):
  P=dict(seed['parameters']);fac=c['selected_nominal_F']/P['camera_F'];P['camera_F']=c['selected_nominal_F'];P['fcam']*=fac
  points=[];invalid=0;total=0
  for m,l,h in R.science(P,arm['band_nm']):
   for f in range(1,6):
    xy,_=R.mapped_group(P,arm['model'],m,l,h,f,sum(arm['band_nm'])/2,nodes=9,boundary=16)
    mask=np.isfinite(xy).all(-1);invalid+=int((~mask).sum());total+=mask.size
    if mask.any():points.append(xy[mask])
  if points:
   pts=np.concatenate(points);mn=pts.min(0);mx=pts.max(0);span=mx-mn
  else:span=np.array([math.inf,math.inf]);mn=np.full(2,np.nan);mx=mn
  fits=not invalid and bool((span<=122.88).all())
  formats=[]
  for s in span:
   choices=[n for n in [4096,6144,8192] if n*.015>=s]
   formats.append(choices[0] if choices else None)
  arms.append({'parameters':P,'cross_model':arm['model'],'band_nm':arm['band_nm'],'span_mm':span.tolist(),'sensor_center_offset_mm':((mn+mx)/2).tolist(),'invalid':invalid,'total':total,'fits_maximum_reference_detector':fits,'smallest_reference_pixels_axes':formats,'pupil_check':c})
  good &= fits
 rows.append({'seed_index':ch['seed_index'],'arm_count':seed['arm_count'],'all_arms_span_fit':bool(good),'arms':arms})
 survivors=[r for r in rows if r['all_arms_span_fit']]
 (T/'review/full_span_progress_v1.json').write_text(json.dumps({'checked':len(rows),'survivors':len(survivors),'elapsed_s':time.time()-start}),encoding='utf-8')
result={'scope':'Finite sampled full-FSR boundary span after effective F/# correction; does not yet verify inter-trace gaps, native reflection, wave PSF or real efficiency','rows':rows,'survivors':survivors,'runtime_s':time.time()-start,'native_trace':False,'instrument_qualified':False}
(T/'review/seed_full_span_v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'tested':len(rows),'survivors':len(survivors),'arm_counts':{n:sum(r['arm_count']==n for r in survivors) for n in [1,2,3]},'runtime':time.time()-start,'indices':[r['seed_index'] for r in survivors]},ensure_ascii=False))
