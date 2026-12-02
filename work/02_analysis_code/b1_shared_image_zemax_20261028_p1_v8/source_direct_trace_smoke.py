"""Small direct-ray smoke on the frozen source OAP; no model edits or saves."""
from pathlib import Path
import json,subprocess,sys,traceback,hashlib
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v8'
INSTALL=Path(r'D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00')
SOURCE=ROOT/'work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/geometry_05/real_reflection.zmx'
def sig(m):return {'name':m.Name,'return':m.ReturnType.FullName,'args':[{'n':p.Name,'t':p.ParameterType.FullName} for p in m.GetParameters()]}
def main():
 out={'scope':'Nine direct rays from object surface 0 to native OAP; no edits/POP/save.','source':str(SOURCE),'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'preexisting':[]};app=None
 ps=subprocess.run(['tasklist.exe','/FO','CSV','/NH'],capture_output=True,text=True,check=True);out['preexisting']=[x for x in ps.stdout.splitlines() if any(k in x.lower() for k in ('opticstudio','zemax','zosapi'))]
 try:
  if out['preexisting']:raise RuntimeError('pre-existing OpticStudio process; refuse')
  from pythonnet import load
  load('netfx');import clr
  clr.AddReference(str(INSTALL/'ZOSAPI_NetHelper.dll'));import ZOSAPI_NetHelper
  if not ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(str(INSTALL)):raise RuntimeError('initializer false')
  clr.AddReference(str(INSTALL/'ZOSAPI_Interfaces.dll'));clr.AddReference(str(INSTALL/'ZOSAPI.dll'));import ZOSAPI
  con=ZOSAPI.ZOSAPI_Connection();app=con.CreateNewApplication()
  if app is None or not app.IsValidLicenseForAPI:raise RuntimeError('license invalid')
  s=app.PrimarySystem;s.LoadFile(str(SOURCE),False);tool=s.Tools.OpenBatchRayTrace()
  try:
   direct=tool.CreateDirectUnpol(9,ZOSAPI.Tools.RayTrace.RaysType.Real,0,3)
   norm=tool.CreateNormUnpol(1,ZOSAPI.Tools.RayTrace.RaysType.Real,3)
   out['direct_result_methods']=[sig(m) for m in clr.GetClrType(ZOSAPI.Tools.RayTrace.IRayTraceDirectUnpolData).GetMethods() if m.Name=='ReadNextResult']
   out['norm_result_methods']=[sig(m) for m in clr.GetClrType(ZOSAPI.Tools.RayTrace.IRayTraceNormUnpolData).GetMethods() if m.Name=='ReadNextResult']
   points=[(0.,0.),(-.25,0.),(.25,0.),(0.,-.25),(0.,.25)]
   # Center and four object-space ROI centers, in millimeters on surface 0.
   for x,y in points:direct.AddRay(1,x,y,0.,0.,0.,1.)
   out['added_rays']=int(direct.NumberOfRays)
   ok=tool.RunAndWaitForCompletion();out['tool_return']=bool(ok)
   out['has_result_data']=bool(direct.HasResultData);out['start_reading']=bool(direct.StartReadingResults())
   results=[]
   for i in range(9):
    # pythonnet returns bool + all ref arguments as a tuple.
    result=direct.ReadNextResult(0,0,0,*([0.]*10))
    results.append([str(v) if i<4 else float(v) for i,v in enumerate(result)])
   out['results']=results;out['rows']=len(results);out['source_unchanged']=hashlib.sha256(SOURCE.read_bytes()).hexdigest()==out['source_sha256'];out['ok']=out['rows']==9 and out['source_unchanged']
  finally:tool.Close()
 except Exception:out['ok']=False;out['error']=traceback.format_exc()
 finally:
  if app is not None:
   try:app.CloseApplication();out['closed']=True
   except Exception:out['close_error']=traceback.format_exc()
  OUT.mkdir(exist_ok=True);(OUT/'source_direct_smoke.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 print(json.dumps({k:out.get(k) for k in ('ok','added_rays','tool_return','has_result_data','start_reading','results','error','closed')},ensure_ascii=False,indent=2));return 0 if out.get('ok') else 1
if __name__=='__main__':raise SystemExit(main())

