"""Stage 1 only: fixed P0 single-line control at saved wavelengths, resumable."""
import json,sys,time,subprocess,hashlib,os,msvcrt,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';C=Path(__file__).parent;p=argparse.ArgumentParser();p.add_argument('--run',required=True);p.add_argument('--resume',action='store_true');a=p.parse_args();O=R/a.run
if O.exists() and not a.resume:raise FileExistsError(O)
O.mkdir(parents=True,exist_ok=a.resume);lock=(O/'controller.lock').open('a+b');lock.seek(0)
try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
except OSError:raise RuntimeError('controller already active')
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as x:
  for b in iter(lambda:x.read(1048576),b''):h.update(b)
 return h.hexdigest()
manifest={'scope':'Stage 1 controlled monochromatic only; no sample 13-path GH batch, no remote','controller_sha':sha(Path(__file__)),'line_sha':sha(C/'goal1_line_node_v1.py'),'jones_code_sha':sha(C/'vector_fts_transfer_multi_v2.py'),'relay_sha':sha(C/'fast_relay_operator_v1.py'),'grid_audit_sha':sha(R/'goal1_grid_audit_01/report.json')};mp=O/'manifest.json'
if a.resume:
 if not mp.exists() or json.loads(mp.read_text())!=manifest:raise RuntimeError('manifest mismatch')
else:
 with mp.open('x') as f:json.dump(manifest,f,indent=2)
def event(**v):
 v.update(time=time.strftime('%Y-%m-%dT%H:%M:%S%z'),pid=os.getpid())
 with (O/'ledger.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(v)+'\n')
 print(json.dumps(v),flush=True)
def run(label,cmd):
 with (O/(label+'.log')).open('a',encoding='utf8') as f:
  f.write('\n'+repr(cmd)+'\n');f.flush();x=subprocess.Popen(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT);event(event='started',label=label,child_pid=x.pid);ret=x.wait()
 event(event='finished',label=label,returncode=ret)
 if ret:raise RuntimeError('child failed: '+label)
opt=ROOT/'work/06_environment/open_optics_validation_20261001/Scripts/python.exe';wavepy=ROOT/'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe';waves=sorted(float(x.stem.split('_')[1]) for x in D.glob('field_*.json') if 200<=float(x.stem.split('_')[1])<=600);waves.sort(key=lambda w:(0 if w==200 else 1 if w==400 else 2 if w==600 else 3,w));event(event='start',nodes=len(waves))
for w in waves:
 tag=('%09.3f'%w).replace('.','p');jr='goal1_jones_'+tag+'_01';line='goal1_line_'+tag+'_01'
 if w in (200.,400.,600.):jr='goal1_jones_'+str(int(w))+'_512_01'
 if w==200:line='goal1_line_200_01'
 jp=R/jr;lp=R/line
 if not (jp/'report.json').exists():
  if jp.exists():raise RuntimeError('incomplete Jones preserved: '+str(jp))
  run('jones_'+tag,[str(opt),'-B','-X','utf8','-u',str(C/'vector_fts_transfer_multi_v2.py'),'--wavelength',str(w),'--grid','512','--side-mm','16','--run',jr])
 if not (lp/'report.json').exists():
  if lp.exists():raise RuntimeError('incomplete line preserved: '+str(lp))
  run('line_'+tag,[str(wavepy),'-B','-X','utf8','-u',str(C/'goal1_line_node_v1.py'),'--wavelength',str(w),'--jones-run',jr,'--run',line])
 rep=json.loads((lp/'report.json').read_text());event(event='node',wavelength_nm=w,path=line,quality_pass=rep['local_gate_0p001_pass'],max_fwhm_nm=max(x['fwhm_nm'] for x in rep['rows']))
 if not rep['local_gate_0p001_pass']:raise RuntimeError('slow interpolation failed at '+str(w))
event(event='complete',nodes=len(waves))
