import json,hashlib,importlib.util,sys,time,traceback
from pathlib import Path
ROOT=Path.cwd(); T=ROOT/'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1'; EX=T/'executor'; B4=EX/'b4b'; cfg=json.loads((T/'dispatch/stage_B4B_f275_local_refinement_v1.json').read_text(encoding='utf-8')); CAM0=json.loads((T/'dispatch/stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8')); CASES=json.loads((EX/'b2/case_list_v1.json').read_text(encoding='utf-8'))['cases']
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def loadmod(name,path):
 sp=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(sp);sys.modules[name]=m;sp.loader.exec_module(m); return m
b2=loadmod('b2_frozen_v5',EX/'b2/run_b2_upstream_pilot_v5.py'); b2.OUT=B4/'raw';b2.LOG=B4/'logs';b2.CHECK=B4/'checkpoints';b2.OUT.mkdir(exist_ok=True);b2.LOG.mkdir(exist_ok=True);b2.CHECK.mkdir(exist_ok=True)
b3=loadmod('b3b_frozen_v1',EX/'b3b/run_b3b_native_frozen_v1.py');b3.RAW=B4/'raw';b3.RES=B4/'results';b3.LOG=B4/'logs';b3.MODELS=B4/'models'; b3.RAW.mkdir(exist_ok=True);b3.RES.mkdir(exist_ok=True);b3.LOG.mkdir(exist_ok=True);b3.MODELS.mkdir(exist_ok=True)
case_by_id={x['case_id']:x for x in CASES}; completed=[]
for idx,t in enumerate(cfg['targets_17']):
 arm=t['arm']; order=int(t['order']); lam=float(t['actual_lambda_nm']); case_id=t['case_id']; b2raw=None;b3raw=None; b2hash=None;b3hash=None
 try:
  if t['status']=='reuse_original':
   case=case_by_id[case_id]
   b2file=EX/'b2/results'/f"B2_{case_id}_m{order:03d}_l{lam:.9f}nm_v5.npz"
   if not b2file.exists(): raise FileNotFoundError(b2file)
   b2raw=str(b2file.relative_to(ROOT)).replace('\\','/');b2hash=sha(b2file)
   b3file=EX/'b3b/raw'/f"B3b_selected_{arm}_q-1_{case_id}_v1.npz"
   if not b3file.exists(): raise FileNotFoundError(b3file)
   b3raw=str(b3file.relative_to(ROOT)).replace('\\','/');b3hash=sha(b3file)
   # Reuse the original native trace, but write a new B4b camera-ready copy with a distinct field map.
   import numpy as np
   with np.load(b3file,allow_pickle=False) as zz: native={k:zz[k] for k in zz.files}
   camera_out=B4/'raw'/f"B4b_native_{arm}_{case_id}_m{order:03d}_f275_v2.npz"
   np.savez_compressed(camera_out,**native,camera_f_mm=np.array(cfg['camera_f_mm']),camera_lens_radius_mm=np.array(cfg['lens_clear_radii_mm'][arm]))
   b3raw=str(camera_out.relative_to(ROOT)).replace('\\','/');b3hash=sha(camera_out)
   state='reuse_original'
  else:
   case={'case_id':case_id,'wavelength_nm':lam,'order':order}
   s2,p2,j2=b2.run_case(case_id,lam,order); b2raw=str(Path(p2).relative_to(ROOT)).replace('\\','/');b2hash=sha(p2)
   b3.locate_input=lambda c, _p=Path(p2): _p
   arm_spec=next(a for a in b3.GEOM['arms'] if a['name']==arm)
   p3,j3,s3=b3.run(case,arm_spec,-1,'selected') # return order: raw, json, summary
   # Fresh v2 raw adds canonical camera_* fields while preserving all native source/grism data and original names.
   import numpy as np
   with np.load(p3,allow_pickle=False) as zz: native={k:zz[k] for k in zz.files}
   camera_out=B4/'raw'/f"B4b_native_{arm}_{case_id}_m{order:03d}_f275_v2.npz"
   np.savez_compressed(camera_out,**native,camera_f_mm=np.array(cfg['camera_f_mm']),camera_lens_radius_mm=np.array(cfg['lens_clear_radii_mm'][arm]))
   p3=camera_out
   b3raw=str(Path(p3).relative_to(ROOT)).replace('\\','/');b3hash=sha(p3);state='new_native'
  row={'task_id':cfg['task_id'],'arm':arm,'case_id':case_id,'order':order,'node_index_17':int(t['node_index_17']),'lambda_nm':lam,'state':state,'b2_raw':b2raw,'b2_sha256':b2hash,'b3_raw':b3raw,'b3_sha256':b3hash,'camera_raw':b3raw,'camera_sha256':b3hash,'b2_module_sha256':sha(EX/'b2/run_b2_upstream_pilot_v5.py'),'b3b_module_sha256':sha(EX/'b3b/run_b3b_native_frozen_v1.py')}
  completed.append(row)
  (B4/'results/B4b_target_case_index_v1.json').write_text(json.dumps({'task_id':cfg['task_id'],'completed':completed,'total_targets':len(cfg['targets_17']),'next_index':idx+1},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
  if (idx+1)%5==0 or idx==len(cfg['targets_17'])-1: print(json.dumps({'completed':idx+1,'total':len(cfg['targets_17']),'latest':row},ensure_ascii=False),flush=True)
 except Exception as e:
  err={'target_index':idx,'target':t,'type':type(e).__name__,'message':str(e),'traceback':traceback.format_exc()}; (B4/'logs'/f'failure_target_{idx:03d}.json').write_text(json.dumps(err,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); (B4/'checkpoints/B4b_checkpoint_v1.json').write_text(json.dumps({'task_id':cfg['task_id'],'failed_target_index':idx,'completed':completed,'error':err},ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); raise
print(json.dumps({'status':'native_targets_complete','completed':len(completed),'new_native':sum(x['state']=='new_native' for x in completed),'reused':sum(x['state']=='reuse_original' for x in completed)},ensure_ascii=False),flush=True)
