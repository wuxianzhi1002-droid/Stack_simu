"""v34 full-field source-cone gate then limited native Huygens interface probe."""
from pathlib import Path
import importlib.util,json
import numpy as np
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name
P=C.with_name('multifiber_echelle_zemax_20261101_v31')/'probe_native_huygens_pupil.py';sp=importlib.util.spec_from_file_location('huygens_v31',P);v31=importlib.util.module_from_spec(sp);sp.loader.exec_module(v31);nc=v31.nc
v31.OUT=OUT;v31.MODELS=ROOT/'work/01_simulation_models'/C.name
oldnorm=v31.norm_rays
def validated_norm(Z,s,end,pupils):
 s.SystemData.Aperture.TelecentricObjectSpace=True;s.SystemData.RayAiming.RayAiming=Z.SystemData.RayAimingMethod.Off;s.SystemData.RayAiming.UseRayAimingCache=False
 s.SystemData.Fields.Normalization=Z.SystemData.FieldNormalizationType.Radial;s.UpdateStatus()
 fields=[]
 for y in [-1.6,-.8,0,.8,1.6]:
  fields.extend([[0,y],[.2,y],[-.2,y],[0,y+.2],[0,y-.2]])
 tool=s.Tools.OpenBatchRayTrace()
 try:
  data=tool.CreateNormUnpol(len(fields)*len(pupils),Z.Tools.RayTrace.RaysType.Real,end)
  for x,y in fields:
   for px,py in pupils:data.AddRay(1,float(x/1.8),float(y/1.8),float(px),float(py),getattr(Z.Tools.RayTrace.OPDMode,'None'))
  tool.RunAndWaitForCompletion();data.StartReadingResults();R,p=nc.frame(s,end);rows=[]
  for x,y in fields:
   angles=[];codes=[]
   for pupil in pupils:
    val=data.ReadNextResult(0,0,0,*([0.0]*11));point=R@np.array([float(v) for v in val[4:7]])+p;direction=point-np.array([x,y,0.]);direction/=np.linalg.norm(direction);angles.append(direction.tolist());codes.append([int(val[2]),int(val[3])])
   di=np.array(angles);na=np.linalg.norm(di[:,:2],axis=1);gate=bool(np.all(np.array(codes)==0) and na[0]<1e-5 and np.max(np.abs(na[1:]-.00625))<.0000625)
   rows.append({'source_xy_mm':[x,y],'actual_source_directions':angles,'native_error_vignette':codes,'actual_na':na.tolist(),'gate_pass':gate})
 finally:tool.Close()
 report={'task_id':nc.TASK,'report_id':nc.REPORT,'wrapper_sha256':nc.sha(Path(__file__)),'telecentric_object':True,'ray_aiming':str(s.SystemData.RayAiming.RayAiming),'field_normalization':str(s.SystemData.Fields.Normalization),'field_normalization_radius_mm':1.8,'fields':rows,'all_pass':all(q['gate_pass'] for q in rows)}
 v31.dump(OUT/'full_field_pupil_gate.json',report)
 if not report['all_pass']:raise RuntimeError('Full core/parallel fiber source cone gate failed; no Huygens')
 return oldnorm(Z,s,end,pupils)
v31.norm_rays=validated_norm
if __name__=='__main__':raise SystemExit(v31.main())
