"""Local, resumable GH5 Gram batch, one child at a time; no qualification claim."""
import argparse, json, os, sys, time, subprocess, hashlib, msvcrt
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]; R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1'; D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data'; C=Path(__file__).parent
p=argparse.ArgumentParser();p.add_argument('--run',required=True);p.add_argument('--resume',action='store_true');p.add_argument('--limit',type=int,default=0);a=p.parse_args(); O=R/a.run
if O.exists() and not a.resume: raise FileExistsError(O)
O.mkdir(parents=True,exist_ok=a.resume)
lock=(O/'controller.lock').open('a+b'); lock.seek(0)
try: msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
except OSError: raise RuntimeError('Batch controller already active')
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as x:
  for b in iter(lambda:x.read(1048576),b''):h.update(b)
 return h.hexdigest()
manifest={'controller_sha256':sha(Path(__file__)),'pilot_sha256':sha(C/'pilot_svd_gram_mode_v2.py'),'p0_sha256':sha(C/'p0_operator_v1.py'),'relay_sha256':sha(C/'fast_relay_operator_v1.py'),'jones_sha256':sha(C/'vector_fts_transfer_multi_v2.py'),'note':'5 slow OPD nodes, four independent checks per mode; nominal PEC reference; no ghost; actual qualification pending'}
mp=O/'manifest.json'
if a.resume:
 if not mp.exists() or json.loads(mp.read_text(encoding='utf8'))!=manifest:raise RuntimeError('controller version mismatch')
else:
 with mp.open('x',encoding='utf8') as f:json.dump(manifest,f,indent=2)
def event(**kw):
 kw['time']=time.strftime('%Y-%m-%dT%H:%M:%S%z');kw['controller_pid']=os.getpid()
 with (O/'ledger.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(kw,ensure_ascii=False)+'\n')
 print(json.dumps(kw,ensure_ascii=False),flush=True)
def launch(label,cmd):
 log=O/(label+'.log')
 with log.open('a',encoding='utf8') as f:
  f.write('\n--- '+time.strftime('%Y-%m-%d %H:%M:%S')+' '+repr(cmd)+' ---\n');f.flush()
  child=subprocess.Popen(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT);event(event='started',label=label,child_pid=child.pid);rc=child.wait()
 event(event='finished',label=label,returncode=rc)
 if rc:raise RuntimeError('Child failed; inspect '+str(log))
files=sorted(D.glob('field_*.json')); entries=[]
for f in files:
 m=json.loads(f.read_text(encoding='utf8')); w=float(f.stem.split('_')[1]);entries.append((w,m))
if len(entries)!=93:raise ValueError('Expected 93 frozen fields, found '+str(len(entries)))
entries.sort(key=lambda x:(0 if x[0]==400 else 1 if x[0]==200 else 2 if x[0]==600 else 3,x[0]))
opt=ROOT/'work/06_environment/open_optics_validation_20261001/Scripts/python.exe'; wavepy=ROOT/'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe'; completed=0; start=time.monotonic()
event(event='controller_started',wavelengths=len(entries),limit=a.limit)
for w,m in entries:
 tag=('%09.3f'%w).replace('.','p'); jr='batch_jones_'+tag; jp=R/jr
 if w in (200.,400.,600.) and (R/('vector_fts_'+str(int(w))+'_16mm_01')/'transfer.npz').exists():jr='vector_fts_'+str(int(w))+'_16mm_01';jp=R/jr
 if not (jp/'report.json').exists():
  if jp.exists():raise RuntimeError('Incomplete Jones output: '+str(jp))
  launch('jones_'+tag,[str(opt),'-B','-X','utf8','-u',str(C/'vector_fts_transfer_multi_v2.py'),'--wavelength',str(w),'--grid','1024','--side-mm','16','--run',jr])
 modes=m['source_tables']['5'];modes=sorted(modes,key=lambda q:(0 if q['id']=='2_2' else 1 if q['id']=='0_0' else 2,q['id']))
 for q in modes:
  mode=q['id']; name='batch_gram_'+tag+'_'+mode; out=R/name
  # Preserve and reuse completed earlier identical physics controls.
  if w==400 and mode=='2_2' and (R/'pilot_400_mode22_01/report.json').exists(): event(event='prior_control',wavelength_nm=w,mode=mode,path='pilot_400_mode22_01');continue
  if w==200 and mode=='0_0' and (R/'pilot_200_mode00_v2_01/report.json').exists(): event(event='prior_control',wavelength_nm=w,mode=mode,path='pilot_200_mode00_v2_01');continue
  if (out/'report.json').exists():continue
  cmd=[str(wavepy),'-B','-X','utf8','-u',str(C/'pilot_svd_gram_mode_v2.py'),'--wavelength',str(w),'--mode',mode,'--jones-run',jr,'--run',name]
  if out.exists():cmd.append('--resume')
  launch('gram_'+tag+'_'+mode,cmd)
  rep=json.loads((out/'report.json').read_text(encoding='utf8'));err=max(max(q['slow_cross_check_errors']+q['reference_slow_cross_check_errors']) for q in rep['summary']);edge=max(q['p0_edge_E2_fraction'] for q in rep['summary']);event(event='quality',wavelength_nm=w,mode=mode,max_cross_error_normalized_arm_a=err,p0_edge_fraction=edge,flag=bool(err>1e-3 or edge>0.01));completed+=1
  if a.limit and completed>=a.limit:event(event='bounded_stop',completed=completed,elapsed_s=time.monotonic()-start);sys.exit(0)
event(event='batch_complete',new_modes=completed,elapsed_s=time.monotonic()-start)
