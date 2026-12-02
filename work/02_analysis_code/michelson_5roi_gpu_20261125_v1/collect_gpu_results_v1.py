"""Pull explicit remote wave and aggregated node files non-destructively and verify hashes."""
import argparse,hashlib,json,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];DATA=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';OUT=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/collected_production_01';REMOTE='/mnt/stack_simu_data/STACK_simu/michelson_5roi_gpu_20261125_v1/output';SSH='C:/Users/wuxianzhi/paratera_config';p=argparse.ArgumentParser();p.add_argument('--aggregate-only',action='store_true');p.add_argument('--wavelength',type=float,action='append');a=p.parse_args();OUT.mkdir(parents=True,exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def fetch(remote,dest):
 if dest.exists():return 'existing'
 temp=dest.with_name(dest.name+'.incoming_'+str(time.time_ns()));src='GPU-cloud4090:'+REMOTE+'/'+remote
 cmd=['scp','-F',SSH,'-o','BatchMode=yes','-o','ConnectTimeout=12','-o','StrictHostKeyChecking=yes',src,str(temp)];r=subprocess.run(cmd,capture_output=True,text=True)
 if r.returncode:raise RuntimeError('scp failed '+remote+': '+r.stderr)
 # The destination can only be created when absent; no user data is replaced.
 with dest.open('xb') as out,temp.open('rb') as inp:
  for b in iter(lambda:inp.read(1048576),b''):out.write(b)
 return 'downloaded'
rows=[]
for mf in sorted(DATA.glob('field_*.json')):
 w=float(mf.stem.split('_')[1]);
 if a.wavelength and w not in a.wavelength:continue
 tag=('%09.3f'%w).replace('.','p');meta=json.loads(mf.read_text(encoding='utf8'));node=OUT/'nodes'/tag;node.mkdir(parents=True,exist_ok=True);record={'wavelength_nm':w,'status':'pending','files':{},'errors':[]}
 try:
  for name in ('report.json','node.npz'):
   dest=node/name;fetch('aggregate_cpu_fullband_01/wave_'+tag+'/'+name,dest);record['files'][str(dest.relative_to(ROOT))]=sha(dest)
  rep=json.loads((node/'report.json').read_text());assert rep['node_sha256']==sha(node/'node.npz') and rep['modes_polarizations']==50
  if not a.aggregate_only:
   for point in meta['source_tables']['5']:
    mode=point['id'];local=OUT/'modes'/tag/mode;local.mkdir(parents=True,exist_ok=True)
    for name in ('manifest.json','report.json','pol0.json','pol1.json','pol0.npz','pol1.npz'):
     dest=local/name;fetch('gpu_fullband_01/wave_'+tag+'/'+mode+'/'+name,dest);record['files'][str(dest.relative_to(ROOT))]=sha(dest)
    for pol in (0,1):
     rec=json.loads((local/f'pol{pol}.json').read_text()); assert sha(local/f'pol{pol}.npz')==rec['checkpoint_sha256'];assert min(x['max_error'] for x in rec['attempts'])<1e-3
  record['status']='aggregate_verified' if a.aggregate_only else 'all_checkpoints_verified'
 except Exception as e:record['status']='failed_or_not_ready';record['errors'].append(repr(e))
 rows.append(record);print(json.dumps({'wavelength_nm':w,'status':record['status'],'errors':record['errors']}),flush=True)
with (OUT/('collection_manifest_'+str(time.time_ns())+'.json')).open('x',encoding='utf8') as f:json.dump({'scope':'Explicit non-destructive collection with per-file hashes; incomplete waves are failures and never inferred complete.','rows':rows},f,indent=2)
