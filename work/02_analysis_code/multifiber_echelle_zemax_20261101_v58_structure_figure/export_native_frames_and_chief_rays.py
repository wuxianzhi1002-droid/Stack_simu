from pathlib import Path
import sys,json,hashlib,traceback,math,os
import numpy as np
ROOT=Path(__file__).resolve().parents[3]; CODE=Path(__file__).resolve().parent
RESULT=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58_structure_figure'
MODEL=ROOT/'work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx'
EXPECTED='ddcbbed83efc1656b5edc7170bdbbaa61c306c23f2a4b44ac659d04e98f9aeeb'
sys.path.insert(0,str(ROOT/'work/02_analysis_code/multifiber_echelle_zemax_20261101_v8')); import native_common as nc
TASK='TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01'; REPORT='REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01'
OUT=RESULT/'native_geometry_and_rays_attempt3.json'; CHECK=RESULT/'native_geometry_and_rays_attempt3_checkpoint.json'; PROGRESS=RESULT/'native_export_attempt3.log'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def clean(obj):
 if isinstance(obj,dict): return {str(k):clean(v) for k,v in obj.items()}
 if isinstance(obj,(list,tuple)): return [clean(v) for v in obj]
 if isinstance(obj,np.ndarray): return clean(obj.tolist())
 if isinstance(obj,np.generic): return clean(obj.item())
 if isinstance(obj,float): return obj if math.isfinite(obj) else None
 return obj
def save_json(p,obj):
 tmp=p.with_suffix(p.suffix+'.tmp'); tmp.write_text(json.dumps(clean(obj),ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8'); os.replace(tmp,p)
def log(s):
 with PROGRESS.open('a',encoding='utf-8') as f: f.write(s+'\n'); f.flush(); os.fsync(f.fileno())
if sha(MODEL)!=EXPECTED: raise RuntimeError('bound model SHA mismatch')
if OUT.exists() or CHECK.exists() or PROGRESS.exists(): raise FileExistsError('v58 export artifacts already exist; preserve and inspect before rerun')
if nc.processes(): raise RuntimeError(f'OpticStudio already running; refuse to connect: {nc.processes()}')
Z=app=system=None
rep={'task_id':TASK,'report_id':REPORT,'input_model':str(MODEL.relative_to(ROOT)).replace('\\','/'),'input_sha256':EXPECTED,
 'phase':'read-only native global frames and small chief-ray export','model_saved':False,'model_modified_on_disk':False,'processes_before':nc.processes(),'cases':[],'errors':[]}
try:
 log('connect_begin'); Z,app=nc.connect(); system=app.PrimarySystem; rep['owned_processes_after_connect']=nc.processes(); log('api_connected')
 system.LoadFile(str(MODEL),False); rep['model_loaded']=True; log('model_loaded')
 rep['surface_count']=int(system.LDE.NumberOfSurfaces)
 nw=int(system.SystemData.Wavelengths.NumberOfWavelengths)
 rep['wavelengths_original_um']=[float(system.SystemData.Wavelengths.GetWavelength(i).Wavelength) for i in range(1,nw+1)]
 surfaces=[]
 for i in range(rep['surface_count']):
  q=system.LDE.GetSurfaceAt(i); R,p=nc.frame(system,i)
  surfaces.append({'surface':i,'comment':str(q.Comment),'type':str(q.Type),'radius_mm':float(q.Radius),'conic':float(q.Conic),'thickness_mm':float(q.Thickness),'material':str(q.Material),'semi_diameter_mm':float(q.SemiDiameter),'global_origin_mm':p.tolist(),'local_axes_global_columns':R.tolist()})
 rep['surfaces']=surfaces; save_json(CHECK,rep); log(f'surface_frames_complete {len(surfaces)}')
 R0,p0=nc.frame(system,0); source_local=np.array([0.,0.,0.]); source_global=R0@source_local+p0
 direction_local=np.array([0.,0.,1.]); direction_global=R0@direction_local
 Rdet,pdet=nc.frame(system,36)
 rep['ray_seed']={'description':'central field ray exactly matching v57 validator input: object origin, local direction cosines (0,0,1), wavelength slot 1','field_label':'fiber_center_3','origin_surface0_local_mm':source_local.tolist(),'origin_global_mm':source_global.tolist(),'direction_surface0_local_lmn':direction_local.tolist(),'direction_global_lmn':direction_global.tolist(),'field_provenance':'v57 continuation field_number=4, x=0 mm, y=0 mm'}
 endpoints=[3,6,9,12,15,18,21,24,27,30,33,36]
 cases=[('400nm_m56_reference',0.400,56),('200nm_m111',0.200,111),('600nm_m37',0.600,37)]
 for label,wave,order in cases:
  system.SystemData.Wavelengths.GetWavelength(1).Wavelength=float(wave)
  system.LDE.GetSurfaceAt(12).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=float(order); system.UpdateStatus()
  case={'label':label,'wavelength_um':wave,'order':order,'points':[],'reached_detector':False}
  rep['cases'].append(case); log(f'case_begin {label}')
  for end in endpoints:
   try:
    rows=nc.batch(Z,system,[source_local],[direction_local],end); row=rows[0].tolist()
    xyz=np.asarray(row[3:6],float); direction=np.asarray(row[6:9],float)
    local=Rdet.T@(xyz-pdet) if np.isfinite(xyz).all() else np.array([np.nan]*3)
    point={'surface':end,'batch_result':row,'global_xyz_mm':xyz.tolist(),'global_direction_lmn':direction.tolist()}
    if end==36: point['detector_local_xyz_mm']=local.tolist()
    case['points'].append(point); log(f'{label} surface={end} status={row[0]} err={row[1]} vig={row[2]} global={xyz.tolist()}')
    case['reached_detector']=bool(end==36 and int(row[0])==1 and int(row[1])==0 and int(row[2])==0 and np.isfinite(xyz).all())
    save_json(CHECK,rep)
   except Exception as e:
    case['points'].append({'surface':end,'trace_error':repr(e)}); rep['errors'].append({'case':label,'surface':end,'error':repr(e),'traceback':traceback.format_exc()}); log(f'{label} surface={end} exception={repr(e)}'); save_json(CHECK,rep); break
  log(f'case_complete {label} reached_detector={case["reached_detector"]}')
 cont=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v57/continuation.json'
 if cont.is_file():
  old=json.loads(cont.read_text(encoding='utf-8')); f=next(q for q in old['fields'] if abs(q['x_mm'])<1e-12 and abs(q['y_mm'])<1e-12)
  p_ref=np.asarray(f['chief_ray_detector_local_mm'],float); p_new=np.asarray(rep['cases'][0]['points'][-1].get('detector_local_xyz_mm',[]),float)
  rep['v57_existing_endpoint_crosscheck']={'stored_detector_local_mm':p_ref.tolist(),'new_detector_local_xyz_mm':p_new.tolist(),'delta_mm':float(np.linalg.norm(p_new-p_ref)) if p_new.shape==(3,) else None}
 save_json(OUT,rep); log('final_json_written')
except BaseException as e:
 rep['errors'].append({'error':repr(e),'traceback':traceback.format_exc()}); log(f'outer_error {repr(e)}'); save_json(CHECK,rep)
finally:
 if app is not None:
  try: app.CloseApplication(); rep['owned_application_closed']=True; log('owned_application_closed')
  except Exception as e: rep['close_error']=repr(e); log(f'close_error {repr(e)}')
 try: rep['processes_after']=nc.processes(); save_json(OUT if OUT.exists() else CHECK,rep); log(f'processes_after {rep["processes_after"]}')
 except Exception: pass
print(json.dumps({'out':str(OUT),'checkpoint':str(CHECK),'errors':rep['errors'],'closed':rep.get('owned_application_closed'),'cases':[(q['label'],q['reached_detector'],len(q['points'])) for q in rep['cases']]},ensure_ascii=False),flush=True)
