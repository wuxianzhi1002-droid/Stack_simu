"""Native Huygens interface probe gated by the actual ObjectSpaceNA pupil rays."""
from pathlib import Path
import json,sys,traceback,argparse,importlib.util
import numpy as np
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name;MODELS=ROOT/'work/01_simulation_models'/C.name
P=C.with_name('multifiber_echelle_zemax_20261101_v20')/'run_native_candidate.py';sp=importlib.util.spec_from_file_location('psf_native_helpers',P);base=importlib.util.module_from_spec(sp);sp.loader.exec_module(base);nc=base.nc;dump=base.dump
def norm_rays(Z,s,end,pupils):
 t=s.Tools.OpenBatchRayTrace()
 try:
  d=t.CreateNormUnpol(len(pupils),Z.Tools.RayTrace.RaysType.Real,end)
  for x,y in pupils:d.AddRay(1,0.,0.,float(x),float(y),getattr(Z.Tools.RayTrace.OPDMode,'None'))
  t.RunAndWaitForCompletion();d.StartReadingResults();R,p=nc.frame(s,end);out=[]
  for _ in pupils:
   a=d.ReadNextResult(0,0,0,*([0.0]*11));pos=R@np.array([float(v) for v in a[4:7]])+p;out.append([int(a[0]),int(a[2]),int(a[3]),*pos])
  return np.array(out)
 finally:t.Close()
def main():
 p=argparse.ArgumentParser();p.add_argument('--task-id',default=nc.TASK);p.add_argument('--report-id',default=nc.REPORT);p.add_argument('--identity-check-only',action='store_true');a=p.parse_args()
 if a.task_id!=nc.TASK or a.report_id!=nc.REPORT:print('identity mismatch');return 2
 if a.identity_check_only:print('identity_pass');return 0
 if (OUT/'huygens_pupil_probe.json').exists():raise FileExistsError('preserve probe')
 r={'task_id':nc.TASK,'report_id':nc.REPORT,'phase':'P1/P2 native pupil and Huygens interface only','entry_sha256':nc.sha(Path(__file__)),'errors':[],'psf_cases':[]};app=None
 try:
  if nc.processes():raise RuntimeError('existing native instance')
  olddir=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v20';old=json.loads((olddir/'native_p1_seed_report.json').read_text(encoding='utf-8'));r['input_model_sha256']=nc.sha(old['model_path'])
  if r['input_model_sha256']!='54c098a8ed95af2c63d1ab8c0c5e8e57ea423a6d1e4b04293407d54372682e8e':raise ValueError('model SHA changed')
  OUT.mkdir(parents=True,exist_ok=True);MODELS.mkdir(parents=True,exist_ok=True);Z,app=nc.connect();r['owned_processes']=nc.processes();s=app.PrimarySystem;s.LoadFile(old['model_path'],False)
  named=old['named_surfaces'];s.LDE.GetSurfaceAt(named['R1_relay_OAP']).IsStop=True;s.SystemData.Aperture.ApertureType=Z.SystemData.ZemaxApertureType.ObjectSpaceNA;s.SystemData.Aperture.ApertureValue=.00625
  s.SystemData.Fields.SetFieldType(Z.SystemData.FieldType.ObjectHeight);s.SystemData.Fields.GetField(1).X=0;s.SystemData.Fields.GetField(1).Y=0
  if s.SystemData.Fields.NumberOfFields==1:s.SystemData.Fields.AddField(0,1.8,1)
  s.SystemData.RayAiming.RayAiming=Z.SystemData.RayAimingMethod.Real;s.SystemData.RayAiming.UseRobustRayAiming=True
  s.SystemData.Wavelengths.GetWavelength(1).Wavelength=.4;s.LDE.GetSurfaceAt(named['Echelle_79lpm']).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=56;s.UpdateStatus()
  r['native_source_settings']={'aperture_type':str(s.SystemData.Aperture.ApertureType),'aperture_value':float(s.SystemData.Aperture.ApertureValue),'stop_surface':int(s.LDE.StopSurface),'field_type':str(s.SystemData.Fields.GetFieldType()),'field_points_mm':[[float(s.SystemData.Fields.GetField(i).X),float(s.SystemData.Fields.GetField(i).Y)] for i in range(1,s.SystemData.Fields.NumberOfFields+1)],'object_surface':0,'image_surface':s.LDE.NumberOfSurfaces-1,'ray_aiming':str(s.SystemData.RayAiming.RayAiming),'source_model':'physical plane atsource0; nominal local axis z, full disk integration not performed by this probe'}
  pupils=np.array([[0,0],[1,0],[-1,0],[0,1],[0,-1],[1/np.sqrt(2),1/np.sqrt(2)],[-1/np.sqrt(2),-1/np.sqrt(2)]])
  raw=norm_rays(Z,s,named['R1_relay_OAP'],pupils);dire=raw[:,3:6]/np.linalg.norm(raw[:,3:6],axis=1)[:,None];na=np.linalg.norm(dire[:,:2],axis=1)
  direct=nc.batch(Z,s,np.zeros((len(pupils),3)),np.column_stack((pupils*.00625,np.sqrt(1-np.sum((pupils*.00625)**2,axis=1)))),named['R1_relay_OAP'])
  err=np.linalg.norm(dire-np.column_stack((pupils*.00625,np.sqrt(1-np.sum((pupils*.00625)**2,axis=1)))),axis=1)
  r['normalized_pupil_vs_physical']={'pupil_xy':pupils.tolist(),'native_normalized_ray_rows':raw.tolist(),'actual_source_directions':dire.tolist(),'actual_na':na.tolist(),'direct_physical_rays':direct.tolist(),'direction_difference_from_requested_cone':err.tolist(),'gate_pass':bool(np.all(raw[:,1:3]==0) and np.max(np.abs(na[1:]-.00625))<=.0000625 and na[0]<1e-5)}
  dump(OUT/'pupil_checkpoint.json',r)
  path=MODELS/'native_source_pupil_huygens_probe.zmx';s.SaveAs(str(path));r['probe_model_path']=str(path);r['probe_model_sha256']=nc.sha(path)
  if not r['normalized_pupil_vs_physical']['gate_pass']:raise RuntimeError('Native normalized pupil does not match full requested source NA; do not run Huygens until repaired')
  for nm,sample,delta in [(400,64,1.0),(400,128,1.0),(200,64,50.0)]:
   s.SystemData.Wavelengths.GetWavelength(1).Wavelength=nm/1000;m=round(old['work_order_factor']/(nm/1000*.079));s.LDE.GetSurfaceAt(named['Echelle_79lpm']).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=m;s.UpdateStatus()
   an=s.Analyses.New_Analysis(Z.Analysis.AnalysisIDM.HuygensPsf)
   try:
    settings=Z.Analysis.Settings.Psf.IAS_HuygensPsf(an.GetSettings());settings.Field.SetFieldNumber(1);settings.Wavelength.SetWavelengthNumber(1);settings.PupilSampleSize=getattr(Z.Analysis.SampleSizes,f'S_{sample}x{sample}');settings.ImageSampleSize=Z.Analysis.SampleSizes.S_256x256;settings.ImageDelta=delta;settings.Normalize=False;settings.UseCentroid=True;settings.UsePolarization=False
    cfg=OUT/f'huygens_{nm}nm_pupil{sample}.CFG';settings.SaveTo(str(cfg));an.ApplyAndWaitForCompletion();res=an.GetResults();res.GetTextFile(str(OUT/f'huygens_{nm}nm_pupil{sample}.txt'))
    case={'wavelength_nm':nm,'order':m,'pupil_sample':sample,'image_sample':256,'image_delta_setting_um':delta,'normalize':False,'centroid':True,'field_mm':[0,0],'number_of_data_grids':int(res.NumberOfDataGrids),'settings_path':str(cfg)}
    if res.NumberOfDataGrids:
     grid=res.GetDataGrid(0);v=grid.Values;arr=np.array([[float(v[i,j]) for j in range(v.GetLength(1))] for i in range(v.GetLength(0))]);np.savez_compressed(OUT/f'huygens_{nm}nm_pupil{sample}.npz',intensity=arr)
     case.update({'grid_Nx':int(grid.Nx),'grid_Ny':int(grid.Ny),'grid_Dx':float(grid.Dx),'grid_Dy':float(grid.Dy),'grid_MinX':float(grid.MinX),'grid_MinY':float(grid.MinY),'XLabel':str(grid.XLabel),'YLabel':str(grid.YLabel),'ValueLabel':str(grid.ValueLabel),'raw_peak':float(arr.max()),'raw_sum':float(arr.sum()),'all_finite':bool(np.all(np.isfinite(arr)))})
    r['psf_cases'].append(case);dump(OUT/'huygens_probe_checkpoint.json',r)
   finally:an.Close()
  r['qualification']='Native interface/source-pupil probe only; not extended source, pixel integration, or fullband LSF qualification.'
 except Exception:r['errors'].append(traceback.format_exc())
 finally:
  if app is not None:app.CloseApplication();r['owned_application_closed']=True
  dump(OUT/'huygens_pupil_probe.json',r)
 print(json.dumps({k:r.get(k) for k in ['task_id','errors','psf_cases']},ensure_ascii=False));return 0 if not r['errors'] else 1
if __name__=='__main__':raise SystemExit(main())
