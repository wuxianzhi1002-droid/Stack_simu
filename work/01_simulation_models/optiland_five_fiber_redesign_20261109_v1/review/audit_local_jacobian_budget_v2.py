from pathlib import Path
import sys,json,hashlib,time
import numpy as np
ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1'))
import run_stage1 as s

def main():
 t=time.time(); paths={'camera':ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1/build_camera_model.py','prism':ROOT/'work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1/build_prism_model.py'}
 expected={'camera':'702b8afd2d361552d941c2b2fa225ab0afe7c29b49603ae0a0c6191b27e2e4eb','prism':'007c9874c1e172b38f4fb9c4e05a92de151eb8359d8e6f343964bdb3e094c3f6'}
 hashes={k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in paths.items()};assert hashes==expected
 P,Dp,mat,mapping,iv=s.cm.upstream.load_inputs();F=s.cm.upstream.build_frames(mapping,Dp);c1,c2,n400,_=s.cm.upstream.prism_pose(P,F,mat);D=s.cm.candidate_detector();cam=s.cm.camera_design(Dp,F,c2,D)
 h=.00005;dl=.0005;fields=np.array([[0,0],[h,0],[-h,0],[0,h],[0,-h]],float);pupil=np.zeros((1,2));rows=[]
 for b in iv:
  m=int(b['m']);wl=(b['lo']+b['hi'])/2;lams=np.array([wl-dl,wl,wl+dl]);z=s.trace(P,F,mat,m,lams,np.tile(fields[None],(3,1,1)),pupil,c1,c2,n400,D,cam)
  uv=np.column_stack([z['u'],z['v']]).reshape(3,5,2);J=np.column_stack([(uv[1,1]-uv[1,2])/(2*h),(uv[1,3]-uv[1,4])/(2*h)]);tangent=(uv[2,0]-uv[0,0])/(2*dl);normal=np.array([-tangent[1],tangent[0]])/np.linalg.norm(tangent);jn=normal@J
  core_width=.2*np.linalg.norm(jn);center_normal_per_mm=abs(jn[0]);pitch_touch=core_width/center_normal_per_mm if center_normal_per_mm>1e-12 else None
  rows.append(dict(order=m,wavelength_nm=wl,ccd_uv_mm=uv[1,0].tolist(),J_ccd_mm_per_source_mm=J.tolist(),spectral_tangent_mm_per_nm=tangent.tolist(),normal_projection_J=jn.tolist(),linear_200um_core_normal_width_mm=core_width,du_pitch_for_local_touch_mm=pitch_touch,p400_local_center_to_core_width_ratio=.4*center_normal_per_mm/core_width,all_native_alive=bool(np.all(z['alive'])),all_at_ccd=bool(np.all(z['inside']))))
 na=12.5/np.sqrt(300**2+12.5**2);budget=[]
 for M in [1,.5,.25,.1,.05]:
  budget.append(dict(M=M,ideal_image_core_um=200*M,physical_pitch_min_um=400,image_pitch_min_um=400*M,source_side_accepted_NA_approx=M*na,uniform_radiance_accepted_fraction_approx=(M*na/.22)**2))
 result=dict(task_id='TASK_OPTILAND_FIVE_FIBER_REDESIGN_20261109_02A',scope='Independent native local Jacobian only, not full-core convergence or a redesigned model',native_rays=88*3*5,hashes=hashes,NA_accept=na,relay_budget=budget,rows=rows,local_pitch_touch_range_mm=[min(x['du_pitch_for_local_touch_mm'] for x in rows),max(x['du_pitch_for_local_touch_mm'] for x in rows)],elapsed_seconds=time.time()-t)
 (OUT/'local_jacobian_budget_v2.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
if __name__=='__main__':main()
