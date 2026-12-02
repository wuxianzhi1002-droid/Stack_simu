from pathlib import Path
import json,hashlib,importlib.util,time,sys,traceback
import numpy as np
T=Path(r'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1');EX=T/'executor';C1=EX/'c1a';CFG=json.loads((T/'dispatch/stage_C1A_all_orders_coarse_v1.json').read_text(encoding='utf-8-sig'));B4C=json.loads((EX/'b4c/results/B4c_final_mapped_index_v3.json').read_text(encoding='utf-8'));B3MASTER=json.loads((EX/'b3b/checkpoints/B3b_master_checkpoint_v1.json').read_text(encoding='utf-8'))
# Hash gate before any resume/production.
assert hashlib.sha256((T/'dispatch/stage_C1A_all_orders_coarse_v1.json').read_bytes()).hexdigest()=='1896d3c8aa81a3918ad8e5ba82fcc7520174ac7e19979ee4adc3ee34aa5bb01d'
for p,h in CFG['frozen_inputs'].items(): assert hashlib.sha256((T/p).read_bytes()).hexdigest()==h,p

def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
b2=load('b2_c1a_prod',C1/'run_b2_c1a_v1.py');b3=load('b3_c1a_prod',C1/'run_b3b_c1a_v1.py');audit=load('frozen_audit_c1a',T/'review/frozen_native_case_audit_v2.py')
b2.OUT=C1/'raw';b2.LOG=C1/'logs';b2.CHECK=C1/'checkpoints';b3.RAW=C1/'raw';b3.RES=C1/'results';b3.LOG=C1/'logs';b3.MODELS=C1/'models'
# Resume by exact target ID; re-audit every existing C1a pair, never count duplicates by file totals.
index_path=C1/'results/C1a_case_index_v1.json';done={}
if index_path.exists():
 old=json.loads(index_path.read_text(encoding='utf-8'));done={x['target_case_id']:x for x in old['cases']}
smoke_path=C1/'checkpoints/C1a_smoke_checkpoint_v1.json'
smoke=json.loads(smoke_path.read_text(encoding='utf-8')) if smoke_path.exists() else {'cases':[]}
for q in smoke.get('cases',[]):
 target=next(x for x in CFG['targets'] if x['target_case_id']==q['target_case_id'])
 assert target['status']=='new_native' and target['arm']==q['arm'] and target['order']==q['order'] and target['node_index_17']==q.get('node_index_17',target['node_index_17']) and abs(target['lambda_nm']-q['lambda_nm'])<1e-10
 p2=Path(q['B2_raw'].replace('\\','/'));p3=Path(q['B3_native_raw'].replace('\\','/'))
 if not p2.is_absolute(): p2=Path.cwd()/p2
 if not p3.is_absolute(): p3=Path.cwd()/p3
 assert p2.exists() and p3.exists(),q['target_case_id']
 assert hashlib.sha256(p2.read_bytes()).hexdigest()==q['B2_sha256'] and hashlib.sha256(p3.read_bytes()).hexdigest()==q['B3_native_sha256']
 ar=audit.audit_case(p2,p3,q['arm'],q['order'],q['lambda_nm']);assert ar['passed'],q['target_case_id']
 row=done.get(q['target_case_id'])
 if row is None:
  row={'target_case_id':q['target_case_id'],'arm':q['arm'],'order':q['order'],'node_index_17':target['node_index_17'],'lambda_nm':q['lambda_nm'],'status':'new_native_smoke_registered','native_B2_raw':str(p2),'native_B2_sha256':q['B2_sha256'],'native_B3_raw':str(p3),'native_B3_sha256':q['B3_native_sha256'],'records':23445,'B2_seconds':q['B2_seconds'],'B3_seconds':q['B3_seconds'],'smoke_elapsed_seconds':q['seconds_total'],'B2_bytes':q['bytes_B2'],'B3_bytes':q['bytes_B3'],'native_audit':'PASS','audit':ar,'run_provenance':'smoke output registered; see C1a_smoke_checkpoint_v1.json'}
  done[q['target_case_id']]=row
 else:
  assert row.get('native_B2_sha256')==q['B2_sha256'] and row.get('native_B3_sha256')==q['B3_native_sha256'],q['target_case_id']
  row['smoke_run']={'elapsed_seconds':q['seconds_total'],'B2_seconds':q['B2_seconds'],'B3_seconds':q['B3_seconds'],'B2_bytes':q['bytes_B2'],'B3_bytes':q['bytes_B3'],'same_output_hashes_as_registered_batch':True}
  row['duplicate_execution_note']='The smoke case was run again by batch v1 before resume logic; both timings are preserved and deterministic raw hashes agree.'
 row['smoke_audit']=ar
# Restore exact frozen reuse targets missing from the interrupted index; verify both B3 and mapped B4c raws.
for e in CFG['targets']:
 if e['status']!='reuse_native' or e['target_case_id'] in done: continue
 p3=Path(e['existing_B3_native_raw'].replace('\\','/'))
 if not p3.is_absolute(): p3=Path.cwd()/p3
 assert p3.exists() and hashlib.sha256(p3.read_bytes()).hexdigest()==e['existing_B3_native_sha256'],e['target_case_id']
 mapped=next(x for x in B4C['cases'] if x['arm']==e['arm'] and x['order']==e['order'] and abs(x['lambda_nm']-e['existing_actual_lambda_nm'])<1e-8)
 pm=Path(mapped['mapped_raw'].replace('\\','/'))
 if not pm.is_absolute(): pm=Path.cwd()/pm
 assert pm.exists() and hashlib.sha256(pm.read_bytes()).hexdigest()==mapped['mapped_sha256'],e['target_case_id']
 done[e['target_case_id']]={'target_case_id':e['target_case_id'],'original_case_id':e['existing_case_id'],'arm':e['arm'],'order':e['order'],'node_index_17':e['node_index_17'],'requested_lambda_nm':e['lambda_nm'],'actual_lambda_nm':e['existing_actual_lambda_nm'],'status':'reuse_native','native_B3_raw':str(p3),'native_B3_sha256':e['existing_B3_native_sha256'],'native_B2_raw':None,'native_B2_sha256':None,'camera_mapped_raw':mapped['mapped_raw'],'camera_mapped_sha256':mapped['mapped_sha256'],'records':23445,'native_audit':'previously parent-audited B3 case; original file/hash verified','source_weights_by_fiber':None,'accepted_weights_by_fiber':None,'lens_weights_by_fiber':None,'ccd_weights_by_fiber':None,'working_F':'inherited from B4c parent audit for exact same native case','body_status':'inherited from B4b/B4c audits for exact native case'}
index_path.write_text(json.dumps({'task_id':CFG['task_id'],'cases':[done[x['target_case_id']] for x in CFG['targets'] if x['target_case_id'] in done]},indent=2),encoding='utf-8')
for e in CFG['targets']:
 tid=e['target_case_id']
 if e['status']=='reuse_native':
  p3=Path(e['existing_B3_native_raw']); assert hashlib.sha256(p3.read_bytes()).hexdigest()==e['existing_B3_native_sha256'],tid
  # Match exact (arm, order, wavelength) B4c mapped case; no camera-ready duplicates.
  mapped=next(x for x in B4C['cases'] if x['arm']==e['arm'] and x['order']==e['order'] and abs(x['lambda_nm']-e['existing_actual_lambda_nm'])<1e-8)
  pm=Path(mapped['mapped_raw']);assert hashlib.sha256(pm.read_bytes()).hexdigest()==mapped['mapped_sha256']
  row={'target_case_id':tid,'original_case_id':e['existing_case_id'],'arm':e['arm'],'order':e['order'],'node_index_17':e['node_index_17'],'requested_lambda_nm':e['lambda_nm'],'actual_lambda_nm':e['existing_actual_lambda_nm'],'status':'reuse_native','native_B3_raw':str(p3),'native_B3_sha256':e['existing_B3_native_sha256'],'native_B2_raw':None,'native_B2_sha256':None,'camera_mapped_raw':mapped['mapped_raw'],'camera_mapped_sha256':mapped['mapped_sha256'],'records':23445,'native_audit':'previously parent-audited B3 case; original file/hash verified','source_weights_by_fiber':None,'accepted_weights_by_fiber':None,'lens_weights_by_fiber':None,'ccd_weights_by_fiber':None,'working_F':'inherited from B4c parent audit for exact same native case','body_status':'inherited from B4b/B4c audits for exact native case'}
  done[tid]=row
 else:
  if tid in done:
   row=done[tid];p2=Path(row['native_B2_raw']);p3=Path(row['native_B3_raw']);assert p2.exists() and p3.exists() and hashlib.sha256(p2.read_bytes()).hexdigest()==row['native_B2_sha256'] and hashlib.sha256(p3.read_bytes()).hexdigest()==row['native_B3_sha256']
   if row.get('native_audit')!='PASS':
    a=audit.audit_case(p2,p3,e['arm'],e['order'],e['lambda_nm']);row['audit']=a;row['native_audit']='PASS' if a['passed'] else 'FAIL';assert a['passed'],tid
   continue
  tid=e['target_case_id'];lam=float(e['lambda_nm']);m=int(e['order']);arm=e['arm'];t0=time.perf_counter()
  try:
   s2,p2,j2=b2.run_case(tid,lam,m);case={'case_id':tid,'wavelength_nm':lam,'order':m};aspec=next(a for a in b3.GEOM['arms'] if a['name']==arm);p3,j3,s3=b3.run(case,aspec,-1,'selected');a=audit.audit_case(p2,p3,arm,m,lam)
   row={'target_case_id':tid,'arm':arm,'order':m,'node_index_17':e['node_index_17'],'lambda_nm':lam,'status':'new_native','native_B2_raw':str(p2),'native_B2_sha256':hashlib.sha256(p2.read_bytes()).hexdigest(),'native_B3_raw':str(p3),'native_B3_sha256':hashlib.sha256(p3.read_bytes()).hexdigest(),'records':int(s3['source_records']),'B2_seconds':float(s2['case_elapsed_s']),'B3_seconds':float(s3['elapsed_s']),'elapsed_seconds':time.perf_counter()-t0,'B2_bytes':p2.stat().st_size,'B3_bytes':p3.stat().st_size,'native_audit':'PASS' if a['passed'] else 'FAIL','audit':a,'source_weight_full_by_fiber':{str(k):float(np.sum(s2 and np.load(p2)['source_weight'][np.load(p2)['fiber_id']==k])) for k in range(1,6)},'accepted_input_weight_by_fiber':{str(k):float(np.sum(np.load(p2)['source_weight'][(np.load(p2)['fiber_id']==k)&np.load(p2)['accepted_branch']&(~np.load(p2)['is_geometry_control'])])) for k in range(1,6)},'grism_exit_weight_by_fiber':{str(q['fiber_id']):q['grism_exit_weight'] for q in s3['per_fiber']},'geometry_controls_total':8085,'valid_rays_per_surface':s3['active_records_by_stage'],'body_audit':s3['convex_solid_audit'],'working_F_status':'pending exact per source/core/control pupil calculation','camera_mapping_status':'pending frozen B4c plane mapping'}
   done[tid]=row;checkpoint={'task_id':CFG['task_id'],'state':'RUNNING','completed_targets':len(done),'target_total':len(CFG['targets']),'last_target':tid,'cases':[done[q['target_case_id']] for q in CFG['targets'] if q['target_case_id'] in done]};(C1/'checkpoints/C1a_progress_v1.json').write_text(json.dumps(checkpoint,indent=2),encoding='utf-8');index_path.write_text(json.dumps({'task_id':CFG['task_id'],'cases':checkpoint['cases']},indent=2),encoding='utf-8')
   print(json.dumps({'done':len(done),'of':255,'target':tid,'arm':arm,'order':m,'lambda_nm':lam,'audit':row['native_audit'],'elapsed':round(row['elapsed_seconds'],2)}),flush=True)
   if not a['passed']:
    checkpoint['state']='STOP_NATIVE_AUDIT_FAILURE';(C1/'checkpoints/C1a_progress_v1.json').write_text(json.dumps(checkpoint,indent=2),encoding='utf-8');raise RuntimeError(f"native audit failed {tid}: {a['tests']}")
  except Exception as ex:
   err={'target_case_id':tid,'type':type(ex).__name__,'message':str(ex),'traceback':traceback.format_exc()};(C1/'logs'/f'C1a_failure_{tid}.json').write_text(json.dumps(err,indent=2),encoding='utf-8');(C1/'checkpoints/C1a_progress_v1.json').write_text(json.dumps({'task_id':CFG['task_id'],'state':'STOP_ERROR','completed_targets':len(done),'target_total':255,'failure':err},indent=2),encoding='utf-8');raise
# Ensure all targets represented exactly once.
rows=[done[x['target_case_id']] for x in CFG['targets']];assert len(rows)==255 and len({x['target_case_id'] for x in rows})==255
(C1/'results/C1a_case_index_v1.json').write_text(json.dumps({'task_id':CFG['task_id'],'target_count':255,'new_native_count':sum(x['status'] in ('new_native','new_native_smoke_registered') for x in rows),'reuse_native_count':sum(x['status']=='reuse_native' for x in rows),'cases':rows},indent=2),encoding='utf-8')
print(json.dumps({'native_stage_complete':True,'targets':len(rows),'new_native':sum(x['status']=='new_native' for x in rows),'reused':sum(x['status']=='reuse_native' for x in rows)},indent=2),flush=True)
