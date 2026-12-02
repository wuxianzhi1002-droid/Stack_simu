from pathlib import Path
import sys,json
import numpy as np
ROOT=Path(__file__).resolve().parents[4];R=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1'));import run_stage1 as s
P,Dp,mat,mapping,iv=s.cm.upstream.load_inputs();F=s.cm.upstream.build_frames(mapping,Dp);c1,c2,n400,_=s.cm.upstream.prism_pose(P,F,mat);D=s.cm.candidate_detector();cam=s.cm.camera_design(Dp,F,c2,D);pupil=s.nodes(4,32,12.5);J=json.loads((R/'local_jacobian_budget_v2.json').read_text());rows=[]
for m,wl in [(45,576.9293927362335),(45,580.1614901745317),(46,567.5806377802955)]:
 for field_du in [0,-.16,-.08,-.04]:
  z=s.trace(P,F,mat,m,np.array([wl]),np.array([[[field_du,0.]]]),pupil,c1,c2,n400,D,cam);uv=np.column_stack([z['u'],z['v']]);jj=next(x for x in J['rows'] if x['order']==m);t=np.array(jj['spectral_tangent_mm_per_nm']);normal=np.array([-t[1],t[0]])/np.linalg.norm(t);proj=uv@normal;rows.append({'order':m,'wavelength_nm':wl,'source_point_du_mm':field_du,'u_width_mm':float(np.ptp(uv[:,0])),'v_width_mm':float(np.ptp(uv[:,1])),'normal_width_mm':float(np.ptp(proj)),'normal_rms_about_centroid_mm':float(np.std(proj)),'centroid_uv_mm':uv.mean(0).tolist(),'native_valid':bool(np.all(z['alive']))})
x={'task_id':'TASK_OPTILAND_FIVE_FIBER_REDESIGN_20261109_02A','scope':'Native pupil bundle from zero-size source point; finite pupil geometric aberration diagnostic, not diffraction PSF or converged full ray-support envelope. Spectral normal uses nearby FSR-center tangent.','native_rays':len(rows)*len(pupil),'pupil':'4x32 equal-area, radius12.5mm','rows':rows};(R/'point_source_pupil_diagnostic.json').write_text(json.dumps(x,indent=2),encoding='utf8');print(json.dumps(x,indent=2))
