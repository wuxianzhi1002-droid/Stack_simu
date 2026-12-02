from __future__ import annotations
import hashlib,importlib.util,json,sys,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent;ROOT=Path.cwd();sp=importlib.util.spec_from_file_location('route_c_engine_v11',HERE/'route_c_engine_v13.py');E=importlib.util.module_from_spec(sp);sys.modules[sp.name]=E;sp.loader.exec_module(E)
ctx=E.context(200.,camera_fold=True);scene=E.build_scene(ctx)
with threadpool_limits(limits=1):
 t=time.time();rec=E.trace_condition(ctx,scene,65,400.);p=E.write_condition_raw(scene,rec,65,400.,'routec_camera_fold_smoke_v3');elapsed=time.time()-t
progress=[]
for j in range(1,rec['position_design_mm'].shape[1]):
 seg=rec['position_design_mm'][:,j]-rec['position_design_mm'][:,j-1];v=np.einsum('ij,ij->i',seg,rec['direction_design'][:,j-1]);alive=rec['weight_by_surface'][:,j-1]>0
 progress.append({'surface':rec['model_surface_names'][j-1],'prior_alive':int(alive.sum()),'positive':int(np.sum(alive&np.isfinite(v)&(v>1e-7))),'nonpositive_or_missing':int(np.sum(alive&(~np.isfinite(v)|(v<=1e-7))))})
out={'task_id':E.TASK_ID,'candidate':'f75_D25_200mm_camera_fold_once','status':'SMOKE_COMPLETE','order':65,'wavelength_nm':400.,'ray_histories':len(scene['fiber_id']),'entry_to_grating_mm':200.,'fold':ctx['camera_fold'],'detector':ctx['detector'],'ccd_weight_by_fiber':{str(f):float(rec['weight_by_surface'][scene['fiber_id']==f,-1].sum()) for f in range(1,6)},'ccd_inside_count_by_fiber':{str(f):int(np.sum(rec['ccd_inside']& (scene['fiber_id']==f))) for f in range(1,6)},'loss_reason_counts':{str(k):int(np.sum(rec['loss_reason']==k)) for k in np.unique(rec['loss_reason'])},'return_prism':int(rec['return_prism_intersection'].sum()),'return_OAP':int(rec['entrance_OAP_return_intersection'].sum()),'positive_path_checks':progress,'raw':p.relative_to(ROOT).as_posix(),'raw_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'elapsed_s':elapsed}
(HERE/'checkpoints'/'camera_fold_smoke_v3.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');(HERE/'models'/'route_c_camera_fold_v3.json').write_text(json.dumps(ctx['candidate'],indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps(out,indent=2,ensure_ascii=False))
if any(x['nonpositive_or_missing'] for x in progress):raise SystemExit('forward path failure')
