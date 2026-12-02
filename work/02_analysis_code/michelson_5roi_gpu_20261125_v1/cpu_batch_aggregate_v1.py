"""One-pass resumable CPU aggregator; incomplete/failed modes remain explicitly pending."""
import hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';SRC=ROOT/'output/gpu_fullband_01';O=ROOT/'output/aggregate_cpu_fullband_01';CODE=Path(__file__).with_name('cpu_aggregate_node_v1.py'); O.mkdir(parents=True,exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def event(d):
 d['unix_time']=time.time();print(json.dumps(d),flush=True)
 with (O/'ledger.jsonl').open('a') as f:f.write(json.dumps(d)+'\n')
files=sorted(D.glob('field_*.json'));assert len(files)==93;env=os.environ.copy();env['OPENBLAS_NUM_THREADS']='1';env['OMP_NUM_THREADS']='1'
for mf in files:
 meta=json.loads(mf.read_text());w=float(mf.stem.split('_')[1]);tag=('%09.3f'%w).replace('.','p');src=SRC/('wave_'+tag);dst=O/('wave_'+tag);points=meta['source_tables']['5']; missing=[x['id'] for x in points if not (src/x['id']/'report.json').exists()]
 if missing:event({'wavelength_nm':w,'status':'pending','missing_modes':missing});continue
 if dst.exists():
  try:
   rep=json.loads((dst/'report.json').read_text());assert rep['node_sha256']==sha(dst/'node.npz');assert rep['modes_polarizations']==50
   for row in rep['inputs']:assert sha(src/row['mode']/('pol%d.npz'%row['pol']))==row['checkpoint_sha256']
   event({'wavelength_nm':w,'status':'reused_verified','node_sha256':rep['node_sha256']})
  except Exception as e:event({'wavelength_nm':w,'status':'failed_existing_preserved','error':repr(e)})
  continue
 with (O/(tag+'.log')).open('x') as log:
  cmd=[sys.executable,'-B',str(CODE),'--wavelength',str(w),'--run','aggregate_cpu_fullband_01/wave_'+tag]; r=subprocess.run(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
 event({'wavelength_nm':w,'status':'complete' if r.returncode==0 else 'failed_preserved','exit_code':r.returncode})
