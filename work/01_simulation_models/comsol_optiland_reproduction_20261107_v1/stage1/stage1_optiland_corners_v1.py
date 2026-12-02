from pathlib import Path
import sys,json,hashlib,time
import numpy as np
p=Path(__file__).resolve().parent;root=p.parents[3];camdir=root/'work/01_simulation_models/optiland_paper_camera_20261106_v1';prismdir=root/'work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1';sys.path.insert(0,str(camdir));sys.path.insert(0,str(prismdir));import build_camera_model as base;import build_prism_model as upstream
f=json.loads((p.parent/'frozen_prescription.json').read_text(encoding='utf8'));P,dpaper,material,mapping,intervals=upstream.load_inputs();F=upstream.build_frames(mapping,dpaper);c1,c2,n400,_=upstream.prism_pose(P,F,material);D=base.candidate_detector();cam=base.camera_design(dpaper,F,c2,D);cases=[(128,205.123),(103,253.652),(65,400.),(48,546.079),(44,588.2417337702772),(44,588.389),(44,599.271),(44,600.)]
fields=np.array([[0.,0.],[-.01,-.015],[-.01,.015],[.01,-.015],[.01,.015]]);pupil=np.array(f['source']['pupil_xy_opt_mm']);H=np.array(F['H'])
for order,lam in cases:
 model=upstream.build_system(P,F,material,order,'dispersive_CaF2',c1,c2,n400);base.add_camera_detector(model,F,cam);rays=base.make_rays(F,D,P,lam,pupil,fields);stages=[];t=time.time()
 for surf in model.surfaces:
  surf.trace(rays);pos=(H@np.column_stack([rays.x,rays.y,rays.z]).T).T;direct=(H@np.column_stack([rays.L,rays.M,rays.N]).T).T;stages.append((pos.copy(),direct.copy(),np.asarray(rays.i).copy()))
 pos=stages[-1][0];u,v,ix,iy,inside=base.pixel_indices(pos,D,F);np.savez_compressed(p/f'stage1_optiland_{lam:.9f}nm_{order}_corners_v1.npz',positions=np.stack([x[0] for x in stages]),directions=np.stack([x[1] for x in stages]),intensity=np.stack([x[2] for x in stages]),u_mm=u,v_mm=v,ix=ix,iy=iy,inside=inside)
print(json.dumps({'status':'NATIVE_OPTILAND_CORNERS_COMPLETE','order':order,'wavelength_nm':lam,'rays':len(u),'inside':int(inside.sum()),'positive':int((np.asarray(rays.i)>0).sum()),'elapsed_s':time.time()-t,'stages':len(stages)}))
