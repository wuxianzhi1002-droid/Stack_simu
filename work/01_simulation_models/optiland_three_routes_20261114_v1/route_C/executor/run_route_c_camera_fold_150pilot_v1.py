from __future__ import annotations
import hashlib,importlib.util,json,sys,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent;ROOT=Path.cwd();sp=importlib.util.spec_from_file_location('route_c_engine_v13',HERE/'route_c_engine_v13.py');E=importlib.util.module_from_spec(sp);sys.modules[sp.name]=E;sp.loader.exec_module(E)
ctx=E.context(200.,camera_fold=True);scene=E.build_scene(ctx);m44=next(x for x in ctx['intervals'] if x['m']==44);waves=[(131,200.),(44,float(np.nextafter(m44['hi'],m44['lo'])))]
out=[]
with threadpool_limits(limits=1):
 for no,(m,w) in enumerate(waves,1):
  t=time.time();rec=E.trace_condition(ctx,scene,m,w);p=E.write_condition_raw(scene,rec,m,w,'routec_camera_fold_150pilot_v1')
  r={'task_id':E.TASK_ID,'candidate':'f75_D25_200mm_camera_fold_150mm_square_once','condition':no,'order':m,'wavelength_nm':w,'raw':p.relative_to(ROOT).as_posix(),'raw_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'elapsed_s':time.time()-t,'ccd_weight_by_fiber':{str(f):float(rec['weight_by_surface'][scene['fiber_id']==f,-1].sum()) for f in range(1,6)},'ccd_inside_rays_by_fiber':{str(f):int(np.sum(rec['ccd_inside']&(scene['fiber_id']==f))) for f in range(1,6)},'loss_reason_counts':{str(k):int(np.sum(rec['loss_reason']==k)) for k in np.unique(rec['loss_reason'])},'return_prism':int(rec['return_prism_intersection'].sum()),'return_OAP':int(rec['entrance_OAP_return_intersection'].sum())}
  (HERE/'checkpoints'/f'camera_fold_150pilot_{no:02d}_v1.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');out.append(r);print(json.dumps(r,ensure_ascii=False),flush=True)
(HERE/'checkpoints'/'camera_fold_150pilot_v1.json').write_text(json.dumps({'task_id':E.TASK_ID,'candidate':'f75_D25_200mm_camera_fold_150mm_square_once','conditions':out,'ray_histories':len(scene['fiber_id'])*len(out)},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
