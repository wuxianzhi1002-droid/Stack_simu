"""Native direct-ray readback through the first OAP and downstream source planes."""
from pathlib import Path
import csv,hashlib,json,subprocess,sys,traceback
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v9'
INSTALL=Path(r'D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00')
SOURCE=ROOT/'work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/geometry_05/real_reflection.zmx'
def connect():
 from pythonnet import load
 load('netfx');import clr
 clr.AddReference(str(INSTALL/'ZOSAPI_NetHelper.dll'));import ZOSAPI_NetHelper
 if not ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(str(INSTALL)):raise RuntimeError('initializer false')
 clr.AddReference(str(INSTALL/'ZOSAPI_Interfaces.dll'));clr.AddReference(str(INSTALL/'ZOSAPI.dll'));import ZOSAPI
 con=ZOSAPI.ZOSAPI_Connection();app=con.CreateNewApplication()
 if app is None or not app.IsValidLicenseForAPI:raise RuntimeError('invalid API license')
 return ZOSAPI,con,app
def frame(s,i):
 raw=s.LDE.GetGlobalMatrix(i,*([0.]*12))
 if not raw[0]:raise RuntimeError(f'GetGlobalMatrix failed {i}')
 v=[float(x) for x in raw[1:]]
 import numpy as np
 return np.array(v[:9]).reshape(3,3),np.array(v[9:12])
def trace(Z,s,end,pts):
 tool=s.Tools.OpenBatchRayTrace()
 if tool is None:raise RuntimeError('no batch trace tool')
 try:
  d=tool.CreateDirectUnpol(len(pts),Z.Tools.RayTrace.RaysType.Real,0,end)
  for x,y in pts:d.AddRay(1,float(x),float(y),0.,0.,0.,1.)
  tool.RunAndWaitForCompletion()
  if not d.StartReadingResults():raise RuntimeError('StartReadingResults false')
  rows=[]
  for i in range(len(pts)):
   z=d.ReadNextResult(0,0,0,*([0.]*10))
   rows.append([bool(z[0]),int(z[1]),int(z[2]),int(z[3]),*[float(a) for a in z[4:]]])
  return rows
 finally:tool.Close()
def main():
 out={'scope':'Read-only native direct rays to surfaces 1-5; original model never saved.', 'source':str(SOURCE), 'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'points_mm':[[0,0],[-.25,0],[.25,0],[0,-.25],[0,.25]],'surfaces':[],'preexisting':[]}
 ps=subprocess.run(['tasklist.exe','/FO','CSV','/NH'],capture_output=True,text=True,check=True);out['preexisting']=[x for x in ps.stdout.splitlines() if any(k in x.lower() for k in ('opticstudio','zemax','zosapi'))];app=None
 try:
  if out['preexisting']:raise RuntimeError('preexisting process; refuse')
  import numpy as np
  Z,con,app=connect();s=app.PrimarySystem;s.LoadFile(str(SOURCE),False)
  out['license_valid']=bool(app.IsValidLicenseForAPI);out['license_status']=str(app.LicenseStatus)
  pts=[tuple(x) for x in out['points_mm']]
  for end in range(1,6):
   raw=trace(Z,s,end,pts);R,o=frame(s,end);a=np.array(raw,dtype=float)
   # Direct result: bool, ray id, error, vignette, XYZ, LMN, l2m2n2, intensity.
   local_pos=a[:,4:7];local_dir=a[:,7:10]
   glob_pos=local_pos@R.T+o;glob_dir=local_dir@R.T
   out['surfaces'].append({'end_surface':end,'type':str(s.LDE.GetSurfaceAt(end).TypeName),'material':str(s.LDE.GetSurfaceAt(end).Material),
      'rotation':R.ravel().tolist(),'origin_mm':o.tolist(),'status':[r[0] for r in raw],'ray_number':[r[1] for r in raw],'error':[r[2] for r in raw],'vigcode':[r[3] for r in raw],
      'local_xyz_mm':local_pos.tolist(),'local_lmn':local_dir.tolist(),'global_xyz_mm':glob_pos.tolist(),'global_lmn':glob_dir.tolist(),'aux_l2m2n2':a[:,10:13].tolist(),'aux_last':a[:,13].tolist()})
  out['source_sha256_after']=hashlib.sha256(SOURCE.read_bytes()).hexdigest();out['source_unchanged']=out['source_sha256_after']==out['source_sha256']
  out['ok']=out['source_unchanged'] and all(all(s['status']) and all(e==0 for e in s['error']) for s in out['surfaces'])
 except Exception:out['ok']=False;out['error']=traceback.format_exc()
 finally:
  if app is not None:
   try:app.CloseApplication();out['owned_instance_closed']=True
   except Exception:out['close_error']=traceback.format_exc()
  OUT.mkdir(exist_ok=True);(OUT/'native_segment_trace.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
  if out.get('surfaces'):
   with (OUT/'native_segment_trace.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['end_surface','ray','x_mm','y_mm','z_mm','l','m','n','status','error','vignette'])
    for q in out['surfaces']:
     for i,p in enumerate(q['global_xyz_mm']):w.writerow([q['end_surface'],i,*p,*q['global_lmn'][i],q['status'][i],q['error'][i],q['vigcode'][i]])
 print(json.dumps({'ok':out.get('ok'),'license':out.get('license_status'),'summary':[{'surface':s['end_surface'],'type':s['type'],'xyz':s['global_xyz_mm'][0],'dir':s['global_lmn'][0]} for s in out.get('surfaces',[])],'error':out.get('error'),'closed':out.get('owned_instance_closed')},ensure_ascii=False,indent=2));return 0 if out.get('ok') else 1
if __name__=='__main__':raise SystemExit(main())
