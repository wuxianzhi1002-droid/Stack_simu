"""Independent positive first-segment conical grating fixture; endpoints define din."""
from pathlib import Path
import sys,json,traceback,importlib.util,argparse
import numpy as np
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name;MODELS=ROOT/'work/01_simulation_models'/C.name
P=C.with_name('multifiber_echelle_zemax_20261101_v13')/'run_native_p1.py';sp=importlib.util.spec_from_file_location('native_helpers_v23',P);b=importlib.util.module_from_spec(sp);sp.loader.exec_module(b);nc=b.nc
def main():
 p=argparse.ArgumentParser();p.add_argument('--task-id',default=nc.TASK);p.add_argument('--report-id',default=nc.REPORT);p.add_argument('--identity-check-only',action='store_true');a=p.parse_args()
 if a.task_id!=nc.TASK or a.report_id!=nc.REPORT:print('task/report mismatch');return 2
 if a.identity_check_only:print('identity_pass');return 0
 if (OUT/'conical_grating.json').exists():raise FileExistsError('preserve native fixture')
 r={'task_id':nc.TASK,'report_id':nc.REPORT,'phase':'P1 corrected conical direction gate','entry_sha256':nc.sha(Path(__file__)),'cases':[],'errors':[]};app=None
 try:
  if nc.processes():raise RuntimeError('existing native instance')
  Z,app=nc.connect();s=app.PrimarySystem;s.New(False);s.LDE.GetSurfaceAt(0).Thickness=100
  g=nc.insert(Z,s,1,'DiffractionGrating',thick=-100,mat='MIRROR',semi=1000);g.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par1).DoubleValue=.079;s.SystemData.Wavelengths.GetWavelength(1).Wavelength=.4
  aa=np.deg2rad(63.435);gg=np.deg2rad(10);nominal=np.array([np.sin(gg),np.cos(gg)*np.sin(aa),np.cos(gg)*np.cos(aa)]);t=100/nominal[2];origin=np.array([-t*nominal[0],-t*nominal[1],0.])
  for m in [0,-1,1,-55,-56,-57]:
   g.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=m;s.UpdateStatus();hit=nc.batch(Z,s,[origin],[nominal],1);end=nc.batch(Z,s,[origin],[nominal],2)
   din=hit[0,3:6]-origin;din/=np.linalg.norm(din);actual=end[0,3:6]-hit[0,3:6];actual/=np.linalg.norm(actual);tt=din[:2].copy();tt[1]+=m*.4*.079;expected=np.array([*tt,-np.sqrt(1-tt@tt)]);err=float(np.arctan2(np.linalg.norm(np.cross(actual,expected)),actual@expected))
   r['cases'].append({'order':m,'wavelength_um':.4,'source_position_global_mm':origin.tolist(),'grating_position_global_mm':hit[0,3:6].tolist(),'after_position_global_mm':end[0,3:6].tolist(),'actual_input_from_endpoints':din.tolist(),'expected_output_global':expected.tolist(),'actual_output_from_endpoints':actual.tolist(),'actual_groove_incidence_deg':float(np.rad2deg(np.arcsin(din[0]))),'direction_error_rad':err,'grating_tangential_residual':(actual[:2]-din[:2]-[0,m*.4*.079]).tolist(),'pass':err<=1e-7 and np.all(end[:,1:3]==0)})
  MODELS.mkdir(parents=True,exist_ok=True);model=MODELS/'native_positive_conical_grating_fixture.zmx';s.SaveAs(str(model));r['model_path']=str(model);r['model_sha256']=nc.sha(model);r['all_pass']=all(q['pass'] for q in r['cases'])
 except Exception:r['errors'].append(traceback.format_exc())
 finally:
  if app is not None:app.CloseApplication();r['owned_application_closed']=True
  b.dump(OUT/'conical_grating.json',r)
 print(json.dumps({k:r.get(k) for k in ['task_id','all_pass','errors']}));return 0 if r.get('all_pass') and not r['errors'] else 1
if __name__=='__main__':raise SystemExit(main())
