"""Native pupil setting sweep; no Huygens until actual local cone is matched."""
from pathlib import Path
import importlib.util,json,traceback
import numpy as np
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name
P=C.with_name('multifiber_echelle_zemax_20261101_v31')/'probe_native_huygens_pupil.py';sp=importlib.util.spec_from_file_location('pupil_v31',P);v31=importlib.util.module_from_spec(sp);sp.loader.exec_module(v31);nc=v31.nc
def main():
 if (OUT/'pupil_settings_sweep.json').exists():raise FileExistsError('preserve sweep')
 r={'task_id':nc.TASK,'report_id':nc.REPORT,'entry_sha256':nc.sha(Path(__file__)),'cases':[],'errors':[]};app=None
 try:
  if nc.processes():raise RuntimeError('existing native instance')
  old=json.loads((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v20/native_p1_seed_report.json').read_text(encoding='utf-8'));Z,app=nc.connect();s=app.PrimarySystem;s.LoadFile(old['model_path'],False);named=old['named_surfaces'];s.LDE.GetSurfaceAt(named['R1_relay_OAP']).IsStop=True;s.SystemData.Aperture.ApertureType=Z.SystemData.ZemaxApertureType.ObjectSpaceNA;s.SystemData.Aperture.ApertureValue=.00625;s.SystemData.Fields.SetFieldType(Z.SystemData.FieldType.ObjectHeight);s.SystemData.Fields.GetField(1).X=0;s.SystemData.Fields.GetField(1).Y=0;s.SystemData.Fields.AddField(0,1.8,1);s.SystemData.RayAiming.UseRayAimingCache=False
  pupil=np.array([[0,0],[1,0],[-1,0],[0,1],[0,-1],[1/np.sqrt(2),1/np.sqrt(2)],[-1/np.sqrt(2),-1/np.sqrt(2)]])
  for tele in [False,True]:
   for aiming in ['Off','Paraxial','Real']:
    s.SystemData.Aperture.TelecentricObjectSpace=tele;s.SystemData.RayAiming.RayAiming=getattr(Z.SystemData.RayAimingMethod,aiming);s.UpdateStatus();raw=v31.norm_rays(Z,s,named['R1_relay_OAP'],pupil);di=raw[:,3:6]/np.linalg.norm(raw[:,3:6],axis=1)[:,None];na=np.linalg.norm(di[:,:2],axis=1)
    gate=bool(np.all(raw[:,1:3]==0) and na[0]<1e-5 and np.max(np.abs(na[1:]-.00625))<.0000625)
    r['cases'].append({'telecentric_object':tele,'aiming':aiming,'raw_rays':raw.tolist(),'actual_source_directions':di.tolist(),'actual_na':na.tolist(),'gate_pass':gate});print(json.dumps({'telecentric':tele,'aiming':aiming,'NA':na.tolist(),'pass':gate}),flush=True)
  r['matching_settings']=[{k:q[k] for k in ['telecentric_object','aiming']} for q in r['cases'] if q['gate_pass']]
 except Exception:r['errors'].append(traceback.format_exc())
 finally:
  if app is not None:app.CloseApplication();r['owned_application_closed']=True
  v31.dump(OUT/'pupil_settings_sweep.json',r)
 print(json.dumps({'matches':r.get('matching_settings'),'errors':r['errors']}));return 0 if not r['errors'] else 1
if __name__=='__main__':raise SystemExit(main())
