"""Inspect ZOS-API overload metadata without changing or tracing a model."""
from __future__ import annotations
import hashlib, json, subprocess, sys, traceback
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v5'
INSTALL=Path(r'D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00')
SOURCE=ROOT/'work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/geometry_05/real_reflection.zmx'

def connect():
    from pythonnet import load
    load('netfx'); import clr
    clr.AddReference(str(INSTALL/'ZOSAPI_NetHelper.dll'))
    import ZOSAPI_NetHelper
    if not ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(str(INSTALL)): raise RuntimeError('initializer false')
    clr.AddReference(str(INSTALL/'ZOSAPI_Interfaces.dll')); clr.AddReference(str(INSTALL/'ZOSAPI.dll'))
    import ZOSAPI
    con=ZOSAPI.ZOSAPI_Connection(); app=con.CreateNewApplication()
    if app is None or not app.IsValidLicenseForAPI: raise RuntimeError('API license invalid')
    return ZOSAPI,con,app

def signature(m):
    return {'method':str(m.Name),'return':str(m.ReturnType.FullName),
            'parameters':[{'name':str(p.Name),'type':str(p.ParameterType.FullName)} for p in m.GetParameters()]}

def main():
    report={'scope':'Read-only reflection metadata; no lens edits, ray trace, save, POP, or user-instance access.',
            'source':str(SOURCE),'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            'python':sys.version,'executable':sys.executable,'preexisting_processes':[]}
    ps=subprocess.run(['tasklist.exe','/FO','CSV','/NH'],capture_output=True,text=True,check=True)
    report['preexisting_processes']=[x for x in ps.stdout.splitlines() if any(k in x.lower() for k in ('opticstudio','zemax','zosapi'))]
    app=None
    try:
        if report['preexisting_processes']: raise RuntimeError('preexisting OpticStudio process; refuse')
        import clr
        Z,con,app=connect(); system=app.PrimarySystem
        if not system.LoadFile(str(SOURCE),False): raise RuntimeError('LoadFile false')
        report.update(license_valid=bool(app.IsValidLicenseForAPI),license_status=str(app.LicenseStatus),surface_count=int(system.LDE.NumberOfSurfaces))
        tool=system.Tools.OpenBatchRayTrace()
        if tool is None: raise RuntimeError('batch ray tool unavailable')
        try:
            report['batch_tool_methods']=[signature(m) for m in tool.GetType().GetMethods() if m.Name in ('CreateDirectUnpol','CreateNormUnpol','CreateDirectPol','Close')]
            report['batch_tool_interfaces']=[str(i.FullName) for i in tool.GetType().GetInterfaces()]
        finally: tool.Close()
        row=system.LDE.GetSurfaceAt(3)
        report['surface3_type']=str(row.TypeName)
        report['surface_cell_methods']=[signature(m) for m in row.GetType().GetMethods() if m.Name in ('GetCellAt','GetSurfaceCell')]
        report['cell_metadata']=[]
        for j in range(1,20):
            cell=row.GetCellAt(j)
            props=[]
            for p in cell.GetType().GetProperties():
                props.append({'name':str(p.Name),'type':str(p.PropertyType.FullName),'can_read':bool(p.CanRead),'can_write':bool(p.CanWrite)})
            report['cell_metadata'].append({'column':j,'clr_type':str(cell.GetType().FullName),'properties':props})
        report['parameter_columns']=[str(v) for v in __import__('System').Enum.GetNames(clr.GetClrType(Z.Editors.LDE.SurfaceColumn)) if str(v).startswith('Par')]
        report['complete']=True
    except Exception:
        report['complete']=False; report['error']=traceback.format_exc()
    finally:
        if app is not None:
            try:app.CloseApplication();report['own_instance_closed']=True
            except Exception:report['close_error']=traceback.format_exc()
        OUT.mkdir(exist_ok=True)
        (OUT/'native_api_metadata.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({'complete':report.get('complete'),'tool_methods':report.get('batch_tool_methods'),
      'columns':report.get('parameter_columns'),'error':report.get('error'),'closed':report.get('own_instance_closed')},indent=2,ensure_ascii=False))
    return 0 if report.get('complete') else 1
if __name__=='__main__': raise SystemExit(main())
