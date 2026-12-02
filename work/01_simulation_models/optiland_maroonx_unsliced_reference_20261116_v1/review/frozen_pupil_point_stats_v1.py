"""Exact finite source-point pupil grouping at frozen f275 camera lens plane. Not whole-field F."""
from pathlib import Path
import json,numpy as np
from scipy.spatial.distance import pdist
T=Path(__file__).resolve().parents[1];G=json.loads((T/'dispatch/stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8'))
def stats(path,arm):
 a=next(x for x in G['arms'] if x['name']==arm);z=np.array(a['nominal_axis_global']);C=np.array(a['lens_center_mm']);basis=np.column_stack([a['x_axis_global'],a['y_axis_global']]);worst=None;bad=[];ng=0
 with np.load(path) as d:
  active=d['valid'][:,-1].astype(bool);p=d['positions'][:,-1];v=d['directions'][:,-1];den=v@z;t=((C-p)@z)/den;Q=p+t[:,None]*v;P=(Q-C)@basis;fid=d['fiber_id'];ctrl=d['is_geometry_control'].astype(bool);core=d['core_id'];weights=d['source_weight'];allforward=bool((t[active]>0).all() and (den[active]>0).all());maxr=float(np.max(np.linalg.norm(P[active],axis=1)))
  for fi in range(1,6):
   for ct in (False,True):
    for ci in np.unique(core[(fid==fi)&(ctrl==ct)]):
     ix=active&(fid==fi)&(ctrl==ct)&(core==ci);pts=P[ix];n=len(pts);ng+=1
     if n!=(49 if ct else 48):bad.append(dict(fiber=fi,is_control=ct,core_id=int(ci),active_angles=n))
     D=float(pdist(pts).max()) if n>=2 else 0.
     row=dict(fiber=fi,is_control=ct,core_id=int(ci),active_angles=n,diameter_mm=D,working_F=275./D if D>0 else None)
     if worst is None or D>worst['diameter_mm']:worst=row
  return dict(arm=arm,groups=ng,all_forward=allforward,incomplete_source_point_groups=bad,worst=worst,working_F_min=worst['working_F'],pass_F2=bool(not bad and allforward and worst['working_F']>=2),max_lens_radius_mm=maxr,source_weight_by_fiber=[float(weights[fid==fi].sum()) for fi in range(1,6)],native_active_weight_by_fiber=[float(weights[(fid==fi)&active].sum()) for fi in range(1,6)])
if __name__=='__main__':
 A=json.loads((T/'review/B4b_camera109_independent_audit_v1.json').read_text(encoding='utf-8'));case=next(r for r in A['cases'] if r['arm']=='red' and r['case_id']=='fsr_m41_lo');s=stats(T.parents[2]/case['native'],'red');assert abs(s['working_F_min']-2.0639289255476143)<1e-12 and s['pass_F2'];Path(__file__).with_suffix('.controls.json').write_text(json.dumps(s,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(pass_F2=s['pass_F2'],groups=s['groups'],F=s['working_F_min'])))
