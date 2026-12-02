"""Native conical reflective grating sign/unit test: zero,+/-1 and blaze orders."""
from pathlib import Path
import sys,json,math,traceback,importlib.util,argparse
import numpy as np
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name;MODELS=ROOT/'work/01_simulation_models'/C.name
P=C.with_name('multifiber_echelle_zemax_20261101_v13')/'run_native_p1.py';sp=importlib.util.spec_from_file_location('native_helpers',P);b=importlib.util.module_from_spec(sp);sp.loader.exec_module(b);nc=b.nc
def main():
 a=argparse.ArgumentParser();a.add_argument('--task-id',default=nc.TASK);a.add_argument('--report-id',default=nc.REPORT);a.add_argument('--identity-check-only',action='store_true');v=a.parse_args()
 if v.task_id!=nc.TASK or v.report_id!=nc.REPORT:print('task/report mismatch');return 2
 if v.identity_check_only:print('identity_pass');return 0
 if (OUT/'conical_grating.json').exists():raise FileExistsError('preserve native test')
 r={'task_id':nc.TASK,'report_id':nc.REPORT,'phase':'P1 conical direction gate','entry_sha256':nc.sha(Path(__file__)),'cases':[],'errors':[]};app=None
 try:
  if nc.processes():raise RuntimeError('existing native application')
  Z,app=nc.connect();s=app.PrimarySystem;s.New(False);s.LDE.GetSurfaceAt(0).Thickness=-100
  g=nc.insert(Z,s,1,'DiffractionGrating',thick=100,mat='MIRROR',semi=1000);g.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par1).DoubleValue=.079;s.SystemData.Wavelengths.GetWavelength(1).Wavelength=.4
  alpha=np.deg2rad(63.435);gamma=np.deg2rad(10);di=np.array([np.sin(gamma),-np.cos(gamma)*np.sin(alpha),-np.cos(gamma)*np.cos(alpha)]);t=-100/di[2];origin=np.array([-t*di[0],-t*di[1],0.])
  for m in [0,-1,1,55,56,57]:
   g.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=m;s.UpdateStatus();p=nc.batch(Z,s,[origin],[di],1);q=nc.batch(Z,s,[origin],[di],2);actual=q[0,3:6]-p[0,3:6];actual/=np.linalg.norm(actual);tt=di[:2].copy();tt[1]+=m*.4*.079;expected=np.array([*tt,np.sqrt(1-tt@tt)]);err=float(np.arctan2(np.linalg.norm(np.cross(actual,expected)),actual@expected));r['cases'].append({'order':m,'wavelength_um':.4,'input_direction_local':di.tolist(),'expected_output_local':expected.tolist(),'native_output_local':actual.tolist(),'angle_error_rad':err,'pass':err<=1e-7 and np.all(q[:,1:3]==0)})
  MODELS.mkdir(parents=True,exist_ok=True);path=MODELS/'native_conical_grating_sign_test.zmx';s.SaveAs(str(path));r['model_sha256']=nc.sha(path);r['model_path']=str(path);r['all_pass']=all(q['pass'] for q in r['cases'])
 except Exception:r['errors'].append(traceback.format_exc())
 finally:
  if app is not None:app.CloseApplication();r['owned_application_closed']=True
  b.dump(OUT/'conical_grating.json',r)
 print(json.dumps(r));return 0 if r.get('all_pass') and not r['errors'] else 1
if __name__=='__main__':raise SystemExit(main())
