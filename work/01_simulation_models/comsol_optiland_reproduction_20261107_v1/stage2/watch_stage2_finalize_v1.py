from pathlib import Path
import ctypes,csv,hashlib,json,os,subprocess,sys,time,traceback
p=Path(__file__).resolve().parent;state=p/'stage2_live_checkpoint_v1.json';out=p/'stage2_postprocess_status_v1.json';pid=int(sys.argv[1])
def alive(pid):
 h=ctypes.windll.kernel32.OpenProcess(0x1000,False,pid)
 if not h:return False
 code=ctypes.c_ulong();ok=ctypes.windll.kernel32.GetExitCodeProcess(h,ctypes.byref(code));ctypes.windll.kernel32.CloseHandle(h);return bool(ok and code.value==259)
def save(d):out.write_text(json.dumps(d,indent=2),encoding='utf8')
try:
 save({'status':'waiting_for_base_orders','runner_pid':pid})
 while True:
  try:d=json.loads(state.read_text(encoding='utf8'))
  except (OSError,json.JSONDecodeError):time.sleep(5);continue
  if d.get('status')=='base_orders_complete':break
  if d.get('status')=='needs_diagnosis' or not alive(pid):
   save({'status':'blocked_before_postprocessing','last_runner_state':d,'runner_alive':alive(pid)});sys.exit(2)
  time.sleep(20)
 assert len(set(d['completed_orders']))==88
 for cmd in ([sys.executable,'fit_stage2_calibration_v3.py'],[sys.executable,'summarize_stage2_geometry_v1.py'],[sys.executable,'write_stage2_report_v1.py']):
  name='stage2_postprocess_'+Path(cmd[1]).stem+'.log'; save({'status':'running_postprocessing','command':cmd})
  with (p/name).open('xb') as f:r=subprocess.run(cmd,cwd=p,stdout=f,stderr=subprocess.STDOUT)
  if r.returncode:raise RuntimeError(f'{cmd} failed, see {name}')
 fit=json.loads((p/'stage2_wavelength_fit_summary_v3.json').read_text());geo=json.loads((p/'stage2_sampled_geometry_summary_v1.json').read_text());assert len(fit)==88
 outputs=[]
 for f in sorted(p.iterdir()):
  if f.is_file() and f.name not in ('stage2_manifest_v1.json','stage2_postprocess_status_v1.json'):
   h=hashlib.sha256()
   with f.open('rb') as fd:
    for chunk in iter(lambda:fd.read(1048576),b''):h.update(chunk)
   outputs.append({'name':f.name,'bytes':f.stat().st_size,'sha256':h.hexdigest()})
 manifest={'task_id':'TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01','phase':2,'status':'READY_FOR_INDEPENDENT_REVIEW','files':outputs,'limitations':geo['limitations'],'fit_max_heldout_nm':max(x['heldout_lambda_max_abs_nm'] for x in fit),'fit_max_heldout_normal_pixel':max(x['heldout_max_abs_normal_pixel'] for x in fit)}
 (p/'stage2_manifest_v1.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
 save({'status':'ready_for_independent_review','manifest':'stage2_manifest_v1.json','geometry_summary':'stage2_sampled_geometry_summary_v1.json','fit_summary':'stage2_wavelength_fit_summary_v3.json','stage3_started':False})
except Exception:
 save({'status':'postprocess_failed','traceback':traceback.format_exc()});raise
