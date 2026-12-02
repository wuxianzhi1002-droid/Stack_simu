"""One locked resumable dependency job: wait for production, validate, then recover."""
import argparse,fcntl,hashlib,json,os,shutil,subprocess,sys,time,traceback
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];DATA=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';B=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle';C=ROOT/'work/02_analysis_code/michelson_5roi_gpu_20261125_v1';PROD=ROOT/'output/gpu_fullband_01';LOG=ROOT/'logs';O=ROOT/'output/postproduction_dependency_01';AGG=ROOT/'output/aggregate_cpu_fullband_01';PY=sys.executable
p=argparse.ArgumentParser();p.add_argument('--self-test',action='store_true');p.add_argument('--check-once',action='store_true');p.add_argument('--resume',action='store_true');p.add_argument('--poll-seconds',type=int,default=120);a=p.parse_args()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def production_finish(rows):
 starts=[i for i,x in enumerate(rows) if x.get('kind')=='controller_start' and x.get('wavelength_count')==93 and x.get('modes') is None]
 if not starts:return None
 i=starts[-1];return next((x for x in rows[i+1:] if x.get('kind')=='controller_finished'),None)
if a.self_test:
 assert production_finish([{'kind':'controller_start','wavelength_count':1,'modes':['0_0']},{'kind':'controller_finished'},{'kind':'controller_start','wavelength_count':93,'modes':None}]) is None
 assert production_finish([{'kind':'controller_start','wavelength_count':93,'modes':None},{'kind':'wave_finished'},{'kind':'controller_finished'}]) is not None
 print(json.dumps({'self_test':'pass','pilot_completion_is_not_production_completion':True}));sys.exit(0)
if a.poll_seconds<60:raise ValueError('poll interval must be >=60s')
if O.exists() and not (a.resume or a.check_once):raise FileExistsError(O)
O.mkdir(parents=True,exist_ok=True);lock=(O/'dependency.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
def state(status,**more):
 d={'status':status,'updated_utc':time.strftime('%FT%TZ',time.gmtime()),'pid':os.getpid(),**more}; tmp=O/('state_'+str(os.getpid())+'.tmp');tmp.write_text(json.dumps(d,indent=2));os.replace(tmp,O/'state.json');print(json.dumps(d),flush=True)
def event(kind,**extra):
 with (O/'events.jsonl').open('a') as f:f.write(json.dumps({'time':time.time(),'event':kind,**extra})+'\n');f.flush();os.fsync(f.fileno())
def cmd_capture(cmd):return subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,check=True).stdout.strip()
depnames=['postproduction_dependency_v7.py','gpu_production_controller_v1.py','gpu_wave_worker_v3.py','gpu_jones_v3.py','cpu_aggregate_node_v1.py','cpu_batch_aggregate_v1.py','spectrum_core_v2.py','fullband_recovery_cpu_control_v2.py','fullband_recovery_gpu_control_v1.py','run_recovery_gpu_control_v1.sh','compare_recovery_backends_v1.py','fullband_recovery_gpu_v2.py','run_fullband_recovery_v1.sh','plot_recovery_svg_v1.py','evaluate_quality_v1.py']
depfiles=[C/x for x in depnames]+[B/'code/config.json',DATA/'instrument.npz']
def verify_deps():
 deps={str(q):sha(q) for q in depfiles};path=O/'dependency_manifest_v7.json'
 if path.exists():
  if json.loads(path.read_text())!=deps:raise RuntimeError('postprocessing dependency hash mismatch')
 else:
  with path.open('x') as f:json.dump(deps,f,indent=2)
 return deps
def ready():
 raw=(PROD/'ledger.jsonl').read_text(); lines=raw.splitlines();rows=[]
 for i,line in enumerate(lines):
  try:rows.append(json.loads(line))
  except json.JSONDecodeError:
   if i!=len(lines)-1 or raw.endswith('\n'):raise
 finish=production_finish(rows)
 if finish is None:return False,'production_not_finished'
 exitfile=LOG/'gpu_fullband_production_01.exit'
 if not exitfile.exists():return False,'production_exit_receipt_missing'
 if exitfile.read_text().strip()!='0':raise RuntimeError('production exit nonzero')
 prodlock=(PROD/'controller.lock').open('a')
 try:fcntl.flock(prodlock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 except BlockingIOError:return False,'production_controller_lock_held'
 finally:prodlock.close()
 gpu=cmd_capture(['nvidia-smi','--query-compute-apps=pid','--format=csv,noheader'])
 if gpu:return False,'gpu_busy:'+gpu.replace('\n',',')
 return True,'production_exited_gpu_idle'
def audit():
 fields=sorted(DATA.glob('field_*.json'));assert len(fields)==93;cache={};rows=[];fail=[]
 manifest=json.loads((PROD/'production_manifest.json').read_text());assert manifest['worker_sha256']==sha(C/'gpu_wave_worker_v3.py');assert manifest['controller_sha256']==sha(C/'gpu_production_controller_v1.py');assert manifest['jones_sha256']==sha(C/'gpu_jones_v3.py')
 for f in fields:
  w=float(f.stem.split('_')[1]);tag=('%09.3f'%w).replace('.','p');meta=json.loads(f.read_text());points=meta['source_tables']['5'];assert len(points)==25
  try:
   assert sha(DATA/meta['file'])==meta['sha256'];maxerr=0.;maxedge=0.;counts=[]
   for point in points:
    mode=point['id'];d=PROD/('wave_'+tag)/mode;r=json.loads((d/'report.json').read_text());assert r['wavelength_nm']==w and r['mode']==mode;m=json.loads((d/'manifest.json').read_text());assert m['dtype']=='float64/complex128' and m['gpu_devices']==1 and m['mode']==mode and m['wavelength_nm']==w
    for path,digest in m['sha256'].items():
     file=Path(path); key=(path,file.stat().st_size,file.stat().st_mtime_ns)
     if key not in cache:cache[key]=sha(file)
     assert cache[key]==digest,('input_hash',path)
    for pol in (0,1):
     rec=json.loads((d/f'pol{pol}.json').read_text());q=d/f'pol{pol}.npz';assert sha(q)==rec['checkpoint_sha256'];assert rec['polarization']==pol and rec['svd_sample_relative']<=1e-6 and rec['svd_frobenius_relative_estimate']<=1e-6;assert rec['attempts'][-1]['max_error']<1e-3;maxerr=max(maxerr,rec['attempts'][-1]['max_error']);maxedge=max(maxedge,rec['p0_edge_E2_fraction'])
     with np.load(q) as z:
      n=len(z['slow_opd_m']);assert n in (5,9,17,33);assert len(z['gram_a'])==5 and z['gram_a'].shape==(5,13,13);assert z['gram_b'].shape==(n,5,13,13) and z['gram_cross_slow'].shape==(n,5,13,13);assert z['reference_arm_a'].shape==(5,) and z['reference_arm_b'].shape==(n,5) and z['reference_cross_slow'].shape==(n,5);assert all(np.all(np.isfinite(z[k])) for k in z.files);counts.append(n)
   rows.append({'wavelength_nm':w,'modes':25,'polarizations':50,'max_scan_error':maxerr,'max_p0_edge_E2_fraction':maxedge,'slow_node_counts':sorted(set(counts))})
  except Exception as ex:fail.append({'wavelength_nm':w,'error':repr(ex)})
 report={'scope':'93 frozen wavelengths, 25 modes, 2 pol, input/checkpoint SHA, finite arrays, adaptive scan/SVD gates. High edge E2 fraction is recorded as warning, not declared converged.','verified_wavelength_count':len(rows),'expected':93,'failed':fail,'rows':rows};payload=json.dumps(report,sort_keys=True,indent=2);q=O/('production_audit_'+hashlib.sha256(payload.encode()).hexdigest()[:16]+'.json')
 if q.exists():
  if q.read_text()!=payload:raise RuntimeError('audit report hash collision or corruption')
 else:
  with q.open('x') as f:f.write(payload)
 if fail or len(rows)!=93:raise RuntimeError('production completeness/quality gate failed: '+str(len(fail)))
 return report
def run_step(name,cmd,artifact,check=None):
 done=O/(name+'.done.json');artifact=Path(artifact)
 if done.exists():
  d=json.loads(done.read_text());
  if not artifact.is_file() or sha(artifact)!=d['sha256']:raise RuntimeError('completed step artifact mismatch '+name)
  for q,digest in d.get('extra_sha256',{}).items():
   if not Path(q).is_file() or sha(Path(q))!=digest:raise RuntimeError('completed step data mismatch '+name)
  event('reused_step',step=name);return
 if artifact.exists():raise RuntimeError('partial step artifact exists, preserve and inspect: '+name)
 state('RUNNING',step=name);event('start_step',step=name,command=cmd);env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PROJECT_ROOT=str(ROOT)); logfile=O/(name+'.log')
 with logfile.open('a') as f:r=subprocess.run(cmd,cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT)
 if r.returncode or not artifact.is_file():raise RuntimeError('step failed '+name+' exit '+str(r.returncode)+'; see '+str(logfile))
 if check:check(artifact)
 extra={};data=artifact.parent/'data.npz'
 if data.exists():extra[str(data)]=sha(data)
 done.write_text(json.dumps({'artifact':str(artifact),'sha256':sha(artifact),'extra_sha256':extra,'command':cmd},indent=2));event('step_complete',step=name)
def compare_check(p):
 d=json.loads(p.read_text());bad={k:v for k,v in d['rows'].items() if v.get('mismatch',0)>0 or v.get('max_abs_over_cpu_peak',0)>1e-5}
 if bad:raise RuntimeError('CPU/GPU recovery closure failed: '+json.dumps(bad))
def aggregate_check(p):
 d=json.loads(p.read_text());assert d['modes_polarizations']==50 and d['node_sha256']==sha(p.parent/'node.npz'); assert len(d['inputs'])==50 and len({(x['mode'],x['pol']) for x in d['inputs']})==50
 tag=('%09.3f'%d['wavelength_nm']).replace('.','p')
 for x in d['inputs']:
  source=PROD/('wave_'+tag)/x['mode']/('pol%d.npz'%x['pol']);assert sha(source)==x['checkpoint_sha256']
try:
 verify_deps()
 while True:
  ok,why=ready()
  if ok:break
  state('WAITING',reason=why);event('waiting',reason=why)
  if a.check_once:sys.exit(0)
  time.sleep(a.poll_seconds)
 if a.check_once:state('PRECONDITIONS_READY',reason=why);sys.exit(0)
 verify_deps();state('AUDITING_PRODUCTION');report=audit();event('production_audit_passed',waves=len(report['rows']))
 if shutil.disk_usage(ROOT).free<3*1024**3:raise RuntimeError('less than 3 GiB disk free')
 # Existing five verified aggregated nodes are required for the small, independent closure.
 for w in (199.,200.,201.113,204.,209.):aggregate_check(AGG/('wave_'+('%09.3f'%w).replace('.','p'))/'report.json')
 cpu=O/'cpu_control';gpu=O/'gpu_control';cmp=O/'backend_compare';nodes_path=str(AGG)
 run_step('cpu_control',[PY,'-B',str(C/'fullband_recovery_cpu_control_v2.py'),'--nodes',nodes_path,'--output',str(cpu),'--boundary','guard'],cpu/'report.json')
 ok,why=ready()
 if not ok:raise RuntimeError('GPU became busy before control: '+why)
 run_step('gpu_control',['bash',str(C/'run_recovery_gpu_control_v1.sh'),'--nodes',nodes_path,'--output',str(gpu),'--boundary','guard'],gpu/'report.json')
 run_step('backend_compare',[PY,'-B',str(C/'compare_recovery_backends_v1.py'),'--cpu',str(cpu),'--gpu',str(gpu),'--output',str(cmp)],cmp/'report.json',compare_check)
 # Batch aggregator processes all nodes; its ledger is checked explicitly afterwards.
 run_step('aggregate_all',[PY,'-B',str(C/'cpu_batch_aggregate_v1.py')],O/'aggregate_complete.json') if False else None
 marker=O/'aggregate_complete.json'
 if not marker.exists():
  state('RUNNING',step='aggregate_all');env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1');
  with (O/'aggregate_all.log').open('a') as f:rc=subprocess.run([PY,'-B',str(C/'cpu_batch_aggregate_v1.py')],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT).returncode
  if rc:raise RuntimeError('batch aggregation process failed')
  node_records=[]
  for f in sorted(DATA.glob('field_*.json')):
   w=float(f.stem.split('_')[1]);q=AGG/('wave_'+('%09.3f'%w).replace('.','p'))/'report.json';aggregate_check(q);node_records.append({'wavelength_nm':w,'node_sha256':json.loads(q.read_text())['node_sha256']})
  marker.write_text(json.dumps({'count':len(node_records),'nodes':node_records},indent=2));event('step_complete',step='aggregate_all')
 else:
  m=json.loads(marker.read_text());assert m['count']==93
  for x in m['nodes']:
   q=AGG/('wave_'+('%09.3f'%x['wavelength_nm']).replace('.','p'))/'report.json';aggregate_check(q);assert json.loads(q.read_text())['node_sha256']==x['node_sha256']
 status=[]
 for bound in ('hard','guard'):
  result=O/('recovery_'+bound);fig=O/('figures_'+bound);qual=O/('quality_'+bound)
  ok,why=ready()
  if not ok:raise RuntimeError('GPU became busy before '+bound+': '+why)
  run_step('recovery_'+bound,['bash',str(C/'run_fullband_recovery_v1.sh'),'--nodes',nodes_path,'--output',str(result),'--boundary',bound],result/'report.json')
  run_step('figures_'+bound,[PY,'-B',str(C/'plot_recovery_svg_v1.py'),'--input',str(result),'--output',str(fig)],fig/'report.json')
  run_step('quality_'+bound,[PY,'-B',str(C/'evaluate_quality_v1.py'),'--nodes',nodes_path,'--recovery',str(result),'--output',str(qual)],qual/'quality.json')
  q=json.loads((qual/'quality.json').read_text());r=json.loads((result/'report.json').read_text());grid=max(r['integration_metrics']['ratio_phase_grid_max_abs']);direct=max(max(r['integration_metrics'][f'{typ}_{mult}x_direct_error_over_ac_peak']) for typ in ('sample','reference') for mult in (2,4));passed=q['wavelength_holdout_pass'] and grid<2e-5 and direct<1e-5 and not q['failed_nodes'] and not q['recovery_node_hash_mismatches'];status.append({'boundary':bound,'status':'ENGINEERING_CANDIDATE_REVIEW_REQUIRED' if passed else 'ENGINEERING_CANDIDATE_WITH_UNPASSED_CHECKS','holdout_ratio_max_abs':q['wavelength_holdout_ratio_max_abs'],'grid_ratio_max_abs':grid,'ratio_comparison_threshold':2e-5,'direct_integration_error_over_ac_peak':direct,'direct_comparison_threshold':1e-5})
 state('FINISHED',classification=status,limitations=['upstream OAP and GH5 convergence unresolved','q<=.006 numerical truncation','ghost omitted','nominal source/QE and PEC; no absolute SNR']);event('finished',classification=status)
except Exception as e:
 event('stopped',error=repr(e),traceback=traceback.format_exc());state('STOPPED_REVIEW_REQUIRED',error=repr(e));raise
