from pathlib import Path
import json,importlib.util,numpy as np
from scipy.spatial import ConvexHull
T=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('K',T/'review/angular_reference_kernel_v2.py');K=importlib.util.module_from_spec(spec);spec.loader.exec_module(K)
G=json.loads((T/'dispatch/stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8'));cfg=json.loads((T/'dispatch/stage_B4B_f275_local_refinement_v1.json').read_text(encoding='utf-8'));D=json.loads((T/'review/B4c_global_focus_diagnostic_v3.json').read_text(encoding='utf-8'));cat=json.loads((T/'review/B3b_final_case_q_catalog_v1.json').read_text(encoding='utf-8'))['rows'];aud=json.loads((T/'review/B4b_native_refinement_audit_v1.json').read_text(encoding='utf-8'))['cases'];F=cfg['camera_f_mm'];items={}
for r in cat:
 if r['q']!=-1:continue
 with np.load(T/r['raw']) as d:m=int(d['echelle_order'][0]);L=float(d['source_lambda_nm'][0])
 items[(r['arm'],m,round(L,9))]=dict(arm=r['arm'],order=m,lambda_nm=L,case_id=r['case_id'],raw=r['raw'])
for r in aud:items[(r['arm'],r['order'],round(r['lambda_nm'],9))]=dict(arm=r['arm'],order=r['order'],lambda_nm=r['lambda_nm'],case_id=r['case_id'],raw=r['B3_raw'])
results=[]
for arm in G['arms']:
 name=arm['name'];z=np.array(arm['nominal_axis_global']);uv=np.column_stack([arm['x_axis_global'],arm['y_axis_global']]);C=np.array(arm['lens_center_mm']);cache=[]
 for r in items.values():
  if r['arm']!=name:continue
  with np.load(T/r['raw']) as d:
   ok=d['valid'][:,-1].astype(bool);p=d['positions'][ok,-1];di=d['directions'][ok,-1];den=di@z;t=((C-p)@z)/den;P=(p+t[:,None]*di-C)@uv;V=(di@uv)/den[:,None]-P/F;cache.append(dict(r=r,P=P,V=V,fid=d['fiber_id'][ok]))
 armD=next(x for x in D['arms'] if x['arm']==name);tilt=armD['approximate_flat_plane_LS'];opt=armD['minimax_flat_plane_initial_guess'];poses=[('minimax_flat',opt['delta0_mm'],opt['dz_dx'],opt['dz_dy']),('steeper_tilt',.35,-.008,0),('steeper_tilt_2',.30,-.012,0)];rows=[]
 for label,delta,tx,ty in poses:
  # The same exact physical plane for all wavelengths, orders, fibers. No case-specific refocus.
  normal=np.array([-tx,-ty,1.]);normal/=np.linalg.norm(normal);ex=np.array([1.,0.,tx]);ex/=np.linalg.norm(ex);ey=np.cross(normal,ex);basis=np.column_stack([ex,ey]);min_gap=1e9;witness=None;spanpts=[]
  for rec in cache:
   P,V=rec['P'],rec['V'];L=(F+delta+P[:,0]*tx+P[:,1]*ty)/(1-V[:,0]*tx-V[:,1]*ty);XYZ=np.column_stack([P+L[:,None]*V,L-(F+delta)]);XY=XYZ@basis;hulls=[]
   for fi in range(1,6):
    pts=XY[rec['fid']==fi];h=pts[ConvexHull(pts).vertices];hulls.append(h);spanpts.append(h)
   for fi in range(4):
    gap=K.hull_gap(hulls[fi],hulls[fi+1])/.015
    if gap<min_gap:min_gap=gap;witness=[rec['r']['case_id'],fi+1,fi+2]
  pts=np.concatenate(spanpts);rows.append(dict(label=label,delta_mm=delta,tx=tx,ty=ty,minimum_same_lambda_full_hull_gap_px=float(min_gap),witness=witness,span_unrolled_mm=np.ptp(pts,axis=0).tolist()))
 results.append(dict(arm=name,poses=rows));print(json.dumps(dict(arm=name,poses=rows),ensure_ascii=False),flush=True)
out=dict(task_id=cfg['task_id'],arms=results,scope='Planning screen only: same-lambda sampled envelopes with one exact physical CCD plane per arm. Does NOT check differing-lambda envelope, finite detector fit, obstacles or continuous coverage. No new native trace. These are diagnostics, not validated designs.')
(T/'review/B4c_global_pose_same_lambda_screen_v2.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
