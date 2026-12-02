"""Read-only API/source-surface check; opens only an owned standalone instance."""
from __future__ import annotations
import json, subprocess, traceback, hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v3'
SRC=ROOT/'work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/geometry_05/real_reflection.zmx'
INSTALL=Path(r'D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00')
def main():
    app=None;out={'scope':'Read-only inspect source OAP surface/API only; no trace/save','source':str(SRC),'source_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest()}
    ps=subprocess.run(['tasklist.exe','/FO','CSV','/NH'],capture_output=True,text=True,check=True)
    out['preexisting_processes']=[x for x in ps.stdout.splitlines() if any(k in x.lower() for k in ('opticstudio','zemax','zosapi'))]
    if out['preexisting_processes']: raise RuntimeError('Existing OpticStudio process; refuse launch')
    try:
        from pythonnet import load
        load('netfx');import clr
        clr.AddReference(str(INSTALL/'ZOSAPI_NetHelper.dll'));import ZOSAPI_NetHelper
        out['initialized']=bool(ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(str(INSTALL)))
        clr.AddReference(str(INSTALL/'ZOSAPI_Interfaces.dll'));clr.AddReference(str(INSTALL/'ZOSAPI.dll'));import ZOSAPI
        app=ZOSAPI.ZOSAPI_Connection().CreateNewApplication();s=app.PrimarySystem
        if not s.LoadFile(str(SRC),False):raise RuntimeError('LoadFile returned false')
        out['license_valid']=bool(app.IsValidLicenseForAPI);out['mode']=str(s.Mode);out['surface_count']=int(s.LDE.NumberOfSurfaces)
        out['lde_methods']={n:[str(m) for m in getattr(s.LDE.GetType(),n).GetMethods()] if False else [] for n in []}
        out['copy_surface_overloads']=[str(m) for m in s.LDE.GetType().GetMethods() if m.Name in ('CopySurfaces','CopySurfacesFrom','InsertNewSurfaceAt','RemoveSurfacesAt')]
        out['surfaces']=[]
        for i in range(s.LDE.NumberOfSurfaces):
            r=s.LDE.GetSurfaceAt(i);row={'index':i,'type':str(r.Type),'comment':str(r.Comment),'radius_mm':float(r.Radius),'conic':float(r.Conic),'thickness_mm':float(r.Thickness),'material':str(r.Material),'coating':str(r.Coating),'semi_diameter_mm':float(r.SemiDiameter)}
            if i==3:
                row['parameters']={str(j):str(r.GetSurfaceCell(getattr(ZOSAPI.Editors.LDE.SurfaceColumn,f'Par{j}')).Value) for j in range(1,16)}
                row['cells']={str(j):{'double':float(r.GetCellAt(j).DoubleValue),'integer':int(r.GetCellAt(j).IntegerValue),'string':str(r.GetCellAt(j).StringValue)} for j in range(1,20)}
            out['surfaces'].append(row)
        out['readback_complete']=True
    except Exception:out['readback_complete']=False;out['error']=traceback.format_exc()
    finally:
        if app is not None:
            try:app.CloseApplication();out['own_application_closed']=True
            except Exception:out['close_error']=traceback.format_exc()
        (OUT/'oap_api_inspection.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(out,ensure_ascii=False,indent=2))
    return 0 if out.get('readback_complete') and out.get('own_application_closed') else 1
if __name__=='__main__':raise SystemExit(main())
