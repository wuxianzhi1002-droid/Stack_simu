"""Read AddRay signatures and cell headers; does not execute a trace."""
from pathlib import Path
import json,subprocess,sys,traceback
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v6'
INSTALL=Path(r'D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00')
SOURCE=ROOT/'work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/geometry_05/real_reflection.zmx'
def main():
    out={'scope':'Read-only API signatures and cell labels; no model edits or ray trace.'};app=None
    ps=subprocess.run(['tasklist.exe','/FO','CSV','/NH'],capture_output=True,text=True,check=True)
    out['existing']=[x for x in ps.stdout.splitlines() if any(k in x.lower() for k in ('opticstudio','zemax','zosapi'))]
    try:
        if out['existing']: raise RuntimeError('pre-existing process; refuse')
        from pythonnet import load
        load('netfx');import clr
        clr.AddReference(str(INSTALL/'ZOSAPI_NetHelper.dll'));import ZOSAPI_NetHelper
        if not ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(str(INSTALL)):raise RuntimeError('init false')
        clr.AddReference(str(INSTALL/'ZOSAPI_Interfaces.dll'));clr.AddReference(str(INSTALL/'ZOSAPI.dll'));import ZOSAPI
        con=ZOSAPI.ZOSAPI_Connection();app=con.CreateNewApplication()
        if app is None or not app.IsValidLicenseForAPI:raise RuntimeError('invalid license')
        s=app.PrimarySystem;s.LoadFile(str(SOURCE),False)
        tool=s.Tools.OpenBatchRayTrace()
        try:
            direct=tool.CreateDirectUnpol(1,ZOSAPI.Tools.RayTrace.RaysType.Real,0,3)
            iface=clr.GetClrType(ZOSAPI.Tools.RayTrace.IRayTraceDirectUnpolData)
            out['direct_methods']=[{'name':m.Name,'return':m.ReturnType.FullName,'args':[{'n':p.Name,'t':p.ParameterType.FullName} for p in m.GetParameters()]} for m in iface.GetMethods()]
        finally:tool.Close()
        out['surface3_cells']=[{'col':i,'header':str(s.LDE.GetSurfaceAt(3).GetCellAt(i).Header),'dtype':str(s.LDE.GetSurfaceAt(3).GetCellAt(i).DataType),'value':str(s.LDE.GetSurfaceAt(3).GetCellAt(i).Value)} for i in range(s.LDE.GetSurfaceAt(3).NumberOfColumns)]
        out['surface3_type']=str(s.LDE.GetSurfaceAt(3).TypeName);out['ok']=True
    except Exception:out['ok']=False;out['error']=traceback.format_exc()
    finally:
        if app is not None:
            try:app.CloseApplication();out['closed']=True
            except Exception:out['close_error']=traceback.format_exc()
        OUT.mkdir(exist_ok=True);(OUT/'direct_trace_api.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({'ok':out.get('ok'),'direct_methods':out.get('direct_methods'),'surface3_type':out.get('surface3_type'),'cells':out.get('surface3_cells'),'error':out.get('error'),'closed':out.get('closed')},ensure_ascii=False,indent=2))
    return 0 if out.get('ok') else 1
if __name__=='__main__':raise SystemExit(main())
