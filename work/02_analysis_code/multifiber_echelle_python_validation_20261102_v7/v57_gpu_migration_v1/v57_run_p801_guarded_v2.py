from __future__ import annotations
import hashlib,json,os,shutil,subprocess,time
from pathlib import Path

ROOT=Path('/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project')
RUNNER=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v7_nested.py'
OUT=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v5/f5_200nm_m110_nr64_np128_p801_s3_gpu'
MOUNT=Path('/mnt/stack_simu_data')
MIN_FREE=2_000_000_000
PER_NODE_RESERVE=10_000_000
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for block in iter(lambda:f.read(1<<20),b''):h.update(block)
 return h.hexdigest().upper()
def log(*args):
 print(time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),*args,flush=True)
def main():
 if not RUNNER.is_file(): raise SystemExit(f'missing runner: {RUNNER}')
 expected='D4D1028C6A304A827D06DD1F87B5060F2A9DAB96C871A77A335BF369DDBC5AE7'
 if sha(RUNNER)!=expected: raise SystemExit('runner SHA mismatch')
 if OUT.exists() and not (OUT/'checkpoint.json').is_file():
  raise SystemExit(f'output exists without resumable checkpoint: {OUT}')
 env=os.environ.copy()
 env['PYTHONPATH']='/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs'
 env['CUPY_CACHE_DIR']='/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/cupy_cache'
 log('START','runner_sha256='+expected,'output='+str(OUT),'min_free_bytes='+str(MIN_FREE),
     'per_node_reserve_bytes='+str(PER_NODE_RESERVE),'current_free_bytes='+str(shutil.disk_usage(MOUNT).free))
 for node in range(1,38):
  free=shutil.disk_usage(MOUNT).free
  if free < MIN_FREE+PER_NODE_RESERVE:
   log('STOP_BEFORE_NODE',node,'free_bytes',free,'required',MIN_FREE+PER_NODE_RESERVE); return 20
  cmd=['/usr/bin/python3',str(RUNNER),'64','128','801','3','gpu',str(node),'200.0','110','5']
  log('NODE_START',node,'free_bytes',free,'command='+' '.join(cmd))
  proc=subprocess.Popen(cmd,cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1)
  for line in proc.stdout:
   print(line,end='',flush=True)
  rc=proc.wait()
  if rc:
   log('NODE_FAILED',node,'returncode',rc); return rc
  cp=OUT/'checkpoint.json'
  if not cp.is_file(): log('CHECKPOINT_MISSING',node); return 21
  d=json.loads(cp.read_text(encoding='utf-8'))
  expected_nodes=list(range(1,node+1))
  if d.get('completed_nodes')!=expected_nodes or len(d.get('node_results',[]))!=node:
   log('CHECKPOINT_NODE_SET_MISMATCH',node,d.get('completed_nodes')); return 22
  rec=next((x for x in d['node_results'] if int(x['node'])==node),None)
  npz=OUT/f'node_{node:02d}.npz'
  if rec is None or not npz.is_file() or sha(npz)!=rec.get('node_npz_sha256'):
   log('NODE_HASH_MISMATCH',node); return 23
  free_after=shutil.disk_usage(MOUNT).free
  log('NODE_VERIFIED',node,'checkpoint_nodes',len(d['completed_nodes']),'node_npz_sha256',rec['node_npz_sha256'],
      'free_after_bytes',free_after,'npz_bytes',npz.stat().st_size)
  if free_after < MIN_FREE:
   log('STOP_AFTER_NODE_BELOW_MIN_FREE',node,free_after); return 24
 log('COMPLETE_37_37','free_bytes',shutil.disk_usage(MOUNT).free,'result_sha256',sha(OUT/'result.json'))
 return 0
if __name__=='__main__': raise SystemExit(main())

