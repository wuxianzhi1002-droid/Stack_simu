"""Sequential resumable single-GPU physical wavelength controller; failures isolated."""
import argparse,fcntl,hashlib,json,os,subprocess,sys,time,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]; DATA=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data'; R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1'; CODE=ROOT/'work/02_analysis_code/michelson_5roi_gpu_20261125_v1'; OUT=ROOT/'output/gpu_fullband_01'; LOG=ROOT/'logs/gpu_fullband_01'; OUT.mkdir(parents=True,exist_ok=True); LOG.mkdir(parents=True,exist_ok=True)
a=argparse.ArgumentParser();a.add_argument('--wavelength',type=float);a.add_argument('--modes',nargs='*');a=a.parse_args();t0=time.time();lock=open(OUT/'controller.lock','a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def event(kind,**kw):
 d={'unix_time':time.time(),'kind':kind,**kw};print(json.dumps(d),flush=True)
 with (OUT/'ledger.jsonl').open('a') as f:f.write(json.dumps(d)+'\n');f.flush();os.fsync(f.fileno())
def call(script,args,tag):
 with (LOG/(tag+'.log')).open('a') as f:
  f.write('\nSTART '+time.strftime('%FT%TZ',time.gmtime())+' '+repr(args)+'\n');f.flush();t=time.time();r=subprocess.run(['bash',str(CODE/script),*args],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT);f.write('\nEXIT '+str(r.returncode)+' ELAPSED '+str(time.time()-t)+'\n')
 event('command_exit',tag=tag,code=r.returncode,elapsed_s=time.time()-t);return r.returncode
files=sorted(DATA.glob('field_*.json'));assert len(files)==93,('unexpected fields',len(files));rows=[]
for path in files:
 meta=json.loads(path.read_text()); wl=float(path.stem.split('_')[1]); rows.append((wl,path,meta))
if a.wavelength is not None:rows=[x for x in rows if abs(x[0]-a.wavelength)<1e-7];assert len(rows)==1
manifest={'worker_sha256':sha(CODE/'gpu_wave_worker_v3.py'),'jones_sha256':sha(CODE/'gpu_jones_v3.py'),'controller_sha256':sha(Path(__file__)),'field_count':93,'model':'fixed q<=.006 numerical truncation; 13 coherent paths, PEC; no ghost','worker_dtype':'float64/complex128','total_modes':2325}
mp=OUT/'production_manifest.json'
if mp.exists():
 if json.loads(mp.read_text())!=manifest:raise ValueError('production manifest changed')
else:
 with mp.open('x') as f:json.dump(manifest,f,indent=2)
event('controller_start',pid=os.getpid(),wavelength_count=len(rows),modes=a.modes)
for wl,path,meta in rows:
 if shutil.disk_usage(OUT).free<3*1024**3:event('disk_limit',free=shutil.disk_usage(OUT).free);break
 tag=('%09.3f'%wl).replace('.','p');j='gpu_prod_jones_'+tag;run='gpu_fullband_01/wave_'+tag;source=DATA/meta['file'];event('wave_start',wavelength_nm=wl,field_sha256=sha(source),metadata_sha256=sha(path))
 if sha(source)!=meta['sha256']:event('wave_failed',wavelength_nm=wl,reason='field_sha_mismatch');continue
 jdir=R/j
 if not (jdir/'report.json').exists() or not (jdir/'transfer.npz').exists():
  if jdir.exists():event('wave_failed',wavelength_nm=wl,reason='incomplete_jones_preserved');continue
  if call('run_jones_v3.sh',['--wavelength',str(wl),'--run',j],tag+'_jones')!=0:event('wave_failed',wavelength_nm=wl,reason='jones_failed');continue
 ids=[x['id'] for x in meta['source_tables']['5']];assert len(ids)==25 and len(set(ids))==25
 if a.modes is not None:
  if not set(a.modes).issubset(ids):raise ValueError('invalid mode')
  ids=[x for x in ids if x in a.modes]
 args=['--wavelength',str(wl),'--jones-run',j,'--run',run,'--resume','--modes',*ids]
 rc=call('run_wave_worker_v3.sh',args,tag+'_bulk')
 if rc:
  event('bulk_failed',wavelength_nm=wl,reason='retry_individual_modes')
  for mode in ids:
   rep=ROOT/'output'/run/mode/'report.json'
   if rep.exists():continue
   one=['--wavelength',str(wl),'--jones-run',j,'--run',run,'--resume','--modes',mode]
   rc1=call('run_wave_worker_v3.sh',one,tag+'_'+mode)
   if rc1:event('mode_failed',wavelength_nm=wl,mode=mode,code=rc1)
 complete=[];failed=[]
 for mode in ids:
  d=ROOT/'output'/run/mode
  try:
   rep=json.loads((d/'report.json').read_text());assert rep['wavelength_nm']==wl and rep['mode']==mode
   for pol in (0,1):
    r=json.loads((d/f'pol{pol}.json').read_text());assert sha(d/f'pol{pol}.npz')==r['checkpoint_sha256'];assert min(x['max_error'] for x in r['attempts'])<1e-3
   complete.append(mode)
  except Exception as ex:failed.append({'mode':mode,'error':repr(ex)})
 event('wave_finished',wavelength_nm=wl,completed=len(complete),failed=failed,elapsed_total_s=time.time()-t0)
event('controller_finished',elapsed_s=time.time()-t0)
