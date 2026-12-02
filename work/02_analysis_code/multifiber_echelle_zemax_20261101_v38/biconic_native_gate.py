"""Native Biconic sag/normal gate before any biconic design optimization."""
from pathlib import Path
import sys,json,importlib.util,traceback
import numpy as np
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name;MODELS=ROOT/'work/01_simulation_models'/C.name
P=C.with_name('multifiber_echelle_zemax_20261101_v20')/'run_native_candidate.py';sp=importlib.util.spec_from_file_location('biconic_api_helpers',P);base=importlib.util.module_from_spec(sp);sp.loader.exec_module(base);nc=base.nc
def sag_gradient(x,y,cx,cy,kx,ky):
 A=(1+kx)*cx*cx;B=(1+ky)*cy*cy;rad=1-A*x*x-B*y*y;s=np.sqrt(np.maximum(rad,1e-30));N=cx*x*x+cy*y*y;den=1+s;z=N/den
 gx=(2*cx*x*den+N*A*x/s)/(den*den);gy=(2*cy*y*den+N*B*y/s)/(den*den)
 return z,gx,gy,rad
def intersect(o,d,cx,cy,kx,ky):
 # Native sheet Newton intersection starting at tangent plane, never full quadric roots.
 t=-o[:,2]/d[:,2]
 for _ in range(10):
  p=o+t[:,None]*d;z,gx,gy,rad=sag_gradient(p[:,0],p[:,1],cx,cy,kx,ky);f=p[:,2]-z;der=d[:,2]-gx*d[:,0]-gy*d[:,1];t-=np.clip(f/der,-100,100)
 p=o+t[:,None]*d;z,gx,gy,rad=sag_gradient(p[:,0],p[:,1],cx,cy,kx,ky);valid=(t>1e-6)&(rad>=0)&(np.abs(p[:,2]-z)<1e-7)
 n=np.column_stack((-gx,-gy,np.ones(len(p))));n/=np.linalg.norm(n,axis=1)[:,None];out=d-2*np.sum(d*n,axis=1)[:,None]*n
 return p,out,t,valid
def main():
 if (OUT/'native_biconic_gate.json').exists():raise FileExistsError('preserve gate')
 r={'task_id':nc.TASK,'report_id':nc.REPORT,'phase':'P1 native biconic capability/sag/normal gate','entry_sha256':nc.sha(Path(__file__)),'sag_cases':[],'ray_cases':[],'errors':[]};app=None
 try:
  if nc.processes():raise RuntimeError('existing native instance')
  Z,app=nc.connect();s=app.PrimarySystem;s.New(False);s.LDE.GetSurfaceAt(0).Thickness=100;q=nc.insert(Z,s,1,'Biconic',thick=-100,mat='MIRROR',radius=-500,conic=-1,semi=100)
  sd=Z.Editors.LDE.ISurfaceBiconic(q.SurfaceData);sd.XRadius=-650;sd.XConic=-.5;s.UpdateStatus();r['surface_readback']={'type':str(q.Type),'YRadius':float(q.Radius),'YConic':float(q.Conic),'XRadius':float(sd.XRadius),'XConic':float(sd.XConic),'material':str(q.Material)}
  for x,y in [(0,0),(10,0),(0,10),(30,40),(-30,40),(60,-50)]:
   raw=s.LDE.GetSag(1,float(x),float(y),0.,0.);expected=float(sag_gradient(x,y,-1/650,-1/500,-.5,-1)[0]);r['sag_cases'].append({'xy_mm':[x,y],'native_raw':[str(v) for v in raw],'expected_sag_mm':expected,'difference_mm':float(raw[1])-expected})
  origins=np.array([[x,y,0] for x,y in [(-30,-40),(0,0),(30,40),(60,-50)]]);dire=np.tile([0.,0.,1.],(len(origins),1));hit=nc.batch(Z,s,origins,dire,1);end=nc.batch(Z,s,origins,dire,2)
  for o,di,hi,ee in zip(origins,dire,hit,end):
   local=hi[3:6]-[0,0,100];z,gx,gy,rad=sag_gradient(*local[:2],-1/650,-1/500,-.5,-1);normal=np.array([-gx,-gy,1]);normal/=np.linalg.norm(normal);expected=di-2*(di@normal)*normal;actual=ee[3:6]-hi[3:6];actual/=np.linalg.norm(actual);err=float(np.arctan2(np.linalg.norm(np.cross(actual,expected)),actual@expected));r['ray_cases'].append({'source_mm':o.tolist(),'native_hit_mm':hi[3:6].tolist(),'expected_out':expected.tolist(),'native_endpoint_out':actual.tolist(),'angle_error_rad':err,'native_codes':ee[:3].tolist()})
  r['sag_gate_pass']=max(abs(q['difference_mm']) for q in r['sag_cases'])<1e-8;r['normal_gate_pass']=max(q['angle_error_rad'] for q in r['ray_cases'])<1e-7;MODELS.mkdir(parents=True,exist_ok=True);path=MODELS/'native_biconic_sag_normal_gate.zmx';s.SaveAs(str(path));r['model_path']=str(path);r['model_sha256']=nc.sha(path)
 except Exception:r['errors'].append(traceback.format_exc())
 finally:
  if app is not None:app.CloseApplication();r['owned_application_closed']=True
  base.dump(OUT/'native_biconic_gate.json',r)
 print(json.dumps(r,ensure_ascii=False));return 0 if not r['errors'] and r.get('sag_gate_pass') and r.get('normal_gate_pass') else 1
if __name__=='__main__':raise SystemExit(main())
