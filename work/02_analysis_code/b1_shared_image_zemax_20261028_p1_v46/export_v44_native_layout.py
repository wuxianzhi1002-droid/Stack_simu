"""Export native OpticStudio 3D layouts for the frozen B1 v44 model."""
from __future__ import annotations
import hashlib, importlib.util, json, subprocess, traceback
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
HELPER=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v13/trace_shared_image.py"
MODEL=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v44/b1_shared_image_nominal_two_oap_v44.zmx"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v46"
INSTALL=Path(r"D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00")
spec=importlib.util.spec_from_file_location("b1_layout_helper",HELPER)
h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)

def sha(path:Path)->str:return hashlib.sha256(path.read_bytes()).hexdigest()
def active_processes():
    rows=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True).stdout.splitlines()
    return [row for row in rows if any(key in row.lower() for key in ("opticstudio","zemax","zosapi"))]

def main()->int:
    OUT.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()):raise RuntimeError("v46 output is nonempty; preserve it and increment")
    report={"task_id":"TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01","phase":"P1","version":"v46",
        "source_model":str(MODEL),"source_model_sha256_before":sha(MODEL),
        "renderer":"OpticStudio ZOS-API native Tools.Layouts.Open3DViewerExport; no reconstructed mesh or hand-drawn rays",
        "views":[],"errors":[],"preexisting_processes":active_processes()}
    app=None
    try:
        if report["preexisting_processes"]:raise RuntimeError("Pre-existing OpticStudio process; refusing to open another instance")
        Z,connection,app=h.connect();system=app.PrimarySystem
        if not system.LoadFile(str(MODEL),False):raise RuntimeError("Could not load v44 source model")
        report.update({"opticstudio_version":str(app.OpticStudioVersion),"api_license_valid":bool(app.IsValidLicenseForAPI),
            "surface_count":int(system.LDE.NumberOfSurfaces)})
        if not app.IsValidLicenseForAPI:raise RuntimeError("OpticStudio API license invalid")
        system.SystemData.Wavelengths.GetWavelength(1).Wavelength=.4
        system.UpdateStatus()
        # Capture the actual optical prescription before touching draw-only flags.
        signature=[]
        for i in range(system.LDE.NumberOfSurfaces):
            row=system.LDE.GetSurfaceAt(i);matrix=system.LDE.GetGlobalMatrix(i,*([0.]*12))
            signature.append({"surface":i,"type":str(row.TypeName),"radius_mm":float(row.Radius),
                "conic":float(row.Conic),"thickness_mm":float(row.Thickness),"material":str(row.Material),
                "semi_diameter_mm":float(row.SemiDiameter),"global_matrix":[float(x) for x in matrix[1:]]})
        report["optical_signature_before"]=signature
        import System
        for camera in ("YZ","Isometric"):
            tool=system.Tools.Layouts.Open3DViewerExport()
            try:
                path=OUT/f"v44_native_layout_{camera}.png"
                tool.SaveImageAsFile=True;tool.OutputFileName=str(path)
                tool.OutputPixelWidth=2000;tool.OutputPixelHeight=1400
                tool.StartSurface=0;tool.EndSurface=8;tool.NumberOfRays=81
                tool.Wavelength=1;tool.Field=1;tool.DeleteVignetted=False;tool.FletchRays=True
                tool.HideXBars=True;tool.DrawParaxialPupils=False
                tool.SurfaceLineThickness=Z.Tools.Layouts.LineThicknessOptions.Thick
                tool.RaysLineThickness=Z.Tools.Layouts.LineThicknessOptions.Standard
                tool.SetCameraViewpoint(System.Enum.Parse(Z.Tools.Layouts.CameraViewpointOptions,camera))
                returned=tool.RunAndWaitForCompletion()
                row={"camera":camera,"path":str(path),"return":bool(returned),"succeeded":bool(tool.Succeeded),
                    "error":str(tool.ErrorMessage),"exists":path.is_file()}
                if path.is_file():row.update({"size_bytes":path.stat().st_size,"sha256":sha(path)})
                report["views"].append(row)
            finally:tool.Close()
        signature_after=[]
        for i in range(system.LDE.NumberOfSurfaces):
            row=system.LDE.GetSurfaceAt(i);matrix=system.LDE.GetGlobalMatrix(i,*([0.]*12))
            signature_after.append({"surface":i,"type":str(row.TypeName),"radius_mm":float(row.Radius),
                "conic":float(row.Conic),"thickness_mm":float(row.Thickness),"material":str(row.Material),
                "semi_diameter_mm":float(row.SemiDiameter),"global_matrix":[float(x) for x in matrix[1:]]})
        report["optical_signature_unchanged_by_export"]=signature_after==signature
    except Exception:report["errors"].append(traceback.format_exc())
    finally:
        if app is not None:
            try:app.CloseApplication();report["owned_instance_closed"]=True
            except Exception:report["close_error"]=traceback.format_exc()
        report["source_model_sha256_after"]=sha(MODEL)
        report["source_model_unchanged"]=report["source_model_sha256_after"]==report["source_model_sha256_before"]
        report["passed"]=bool(len(report["views"])==2 and all(v["succeeded"] and v["exists"] for v in report["views"])
            and report.get("optical_signature_unchanged_by_export") and report["source_model_unchanged"] and not report["errors"])
        (OUT/"native_layout_report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return 0 if report["passed"] else 1

if __name__=="__main__":raise SystemExit(main())
