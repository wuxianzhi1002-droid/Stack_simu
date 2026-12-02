from pathlib import Path
import sys,json,time
import numpy as np
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1'));import run_stage1 as s

def main():
 a=json.loads((OUT/'local_jacobian_budget_v2.json').read_text());P,Dp,mat,mapping,iv=s.cm.upstream.load_inputs();F=s.cm.upstream.build_frames(mapping,Dp);c1,c2,n400,_=s.cm.upstream.prism_pose(P,F,mat);D=s.cm.candidate_detector();cam=s.cm.camera_design(Dp,F,c2,D);rows=[];skipped=[]
 for z in a['rows'][:-1]:
  m=z['order'];wl=z['wavelength_nm'];next_wl=wl*m/(m+1)
  nxt=next(v for v in iv if int(v['m'])==m+1)
  if not nxt['lo']<=next_wl<=nxt['hi']:
   skipped.append({'order':m,'next_order':m+1,'reason':'matched m-lambda outside clipped next-order FSR','requested_wavelength_nm':next_wl,'FSR_nm':[nxt['lo'],nxt['hi']]});continue
  q=s.trace(P,F,mat,m+1,np.array([next_wl]),np.zeros((1,1,2)),np.zeros((1,2)),c1,c2,n400,D,cam)
  tangent=np.array(z['spectral_tangent_mm_per_nm']);normal=np.array([-tangent[1],tangent[0]])/np.linalg.norm(tangent);delta=np.array([float(q['u'][0]),float(q['v'][0])])-np.array(z['ccd_uv_mm']);gap=abs(normal@delta);jn=np.array(z['normal_projection_J']);width=z['linear_200um_core_normal_width_mm']
  rows.append(dict(order=m,next_order=m+1,lambda_nm=wl,next_lambda_nm=next_wl,local_order_center_gap_normal_mm=float(gap),optimistic_Mmax_no_clearance={str(p):float(gap/(4*p*abs(jn[0])+width)) for p in [.4,.8,1.2,2.0]},warning='Parallel-strip linear approximation at center pupil; not a global necessary or sufficient separation test. No aberration or safety margin included.'))
 result={'task_id':a['task_id'],'scope':'Independent baseline adjacent-order linear packing estimate only; no redesigned prism/camera','native_rays_new':len(rows),'skipped':skipped,'normal_center_gap_range_mm':[min(x['local_order_center_gap_normal_mm'] for x in rows),max(x['local_order_center_gap_normal_mm'] for x in rows)],'Mmax_range_by_pitch_mm':{str(p):[min(x['optimistic_Mmax_no_clearance'][str(p)] for x in rows),max(x['optimistic_Mmax_no_clearance'][str(p)] for x in rows)] for p in [.4,.8,1.2,2.]},'rows':rows}
 (OUT/'local_packing_budget_v2.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
if __name__=='__main__':main()
