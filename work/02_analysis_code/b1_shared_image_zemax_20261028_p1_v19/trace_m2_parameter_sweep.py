"""P1 v19 diagnostic: isolate M2 OACF intersection versus native surface parameters."""
from __future__ import annotations
import csv, hashlib, importlib.util, json, subprocess, traceback
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
HELPER = ROOT / "work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v13/trace_shared_image.py"
BASE = ROOT / "work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v17/b1_shared_image_nominal_two_oap_v10.zmx"
OUT = ROOT / "work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v19"
WAVES = (200., 400., 600.)
PUPILS = [
    (0, 0., 0.), (1, .0125, 0.), (2, .008838834764831846, .008838834764831846),
    (3, 0., .0125), (4, -.008838834764831846, .008838834764831846),
    (5, -.0125, 0.), (6, -.008838834764831846, -.008838834764831846),
    (7, 0., -.0125), (8, .008838834764831846, -.008838834764831846),
]
# Radius and OACF Y0 are varied independently. Baseline is preserved on disk.
CASES = [
    ("baseline_v17", 406.4, 406.4),
    ("baseline_sign_v15", 406.4, -406.4),
    ("radius_2f_y0_f", 812.8, 406.4),
    ("radius_2f_y0_2f", 812.8, 812.8),
    ("radius_f_y0_half_f", 406.4, 203.2),
    ("radius_2f_y0_minus_f", 812.8, -406.4),
]

spec = importlib.util.spec_from_file_location("b1_v13_helpers_v19", HELPER)
h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def trace_one(Z, s, end, pup):
    tool=s.Tools.OpenBatchRayTrace()
    try:
        data=tool.CreateDirectUnpol(1,Z.Tools.RayTrace.RaysType.Real,0,end)
        data.AddRay(1,0.,0.,0.,pup[1],pup[2],(1.-pup[1]**2-pup[2]**2)**.5)
        tool.RunAndWaitForCompletion()
        if not data.StartReadingResults(): raise RuntimeError("StartReadingResults false")
        v=data.ReadNextResult(0,0,0,*([0.]*10))
        return [bool(v[0]),int(v[1]),int(v[2]),int(v[3]),*[float(x) for x in v[4:]]]
    finally: tool.Close()

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()): raise RuntimeError("v19 results exist; increment version")
    pre=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True).stdout
    existing=[x for x in pre.splitlines() if any(k in x.lower() for k in ("opticstudio","zemax","zosapi"))]
    report={"task_id":"TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01","phase":"P1","version":"v19",
      "purpose":"Native OACF parameter sensitivity only; diagnostic, not P1 acceptance",
      "baseline_model":str(BASE),"baseline_model_sha256":sha(BASE),"helper":str(HELPER),"helper_sha256":sha(HELPER),
      "preexisting_processes":existing,"cases":[],"errors":[]}
    app=None
    try:
        if existing: raise RuntimeError("Pre-existing OpticStudio process; refusing to start")
        Z,con,app=h.connect();s=app.PrimarySystem
        report.update({"opticstudio_version":str(app.OpticStudioVersion),"license_valid":bool(app.IsValidLicenseForAPI)})
        outcsv=OUT/"m2_native_intersection_sweep.csv"
        with outcsv.open("w",newline="",encoding="utf-8") as f:
            w=csv.writer(f);w.writerow(["case","wave_nm","pupil","success","ray_number","error_code","vignette","x","y","z","l","m","n","l2","m2","n2","opd","intensity"])
            for name,radius,y0 in CASES:
                if not s.LoadFile(str(BASE),False): raise RuntimeError("LoadFile baseline failed")
                row=s.LDE.GetSurfaceAt(6)
                row.Radius=float(radius)
                row.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par13).DoubleValue=float(y0)
                s.UpdateStatus()
                c={"name":name,"radius_mm":radius,"OACF_Y0_mm":y0,"wavelengths":[]}
                for wave in WAVES:
                    s.SystemData.Wavelengths.GetWavelength(1).Wavelength=wave/1000.;s.UpdateStatus()
                    cases=[]
                    for p in PUPILS:
                        v=trace_one(Z,s,6,p)
                        w.writerow([name,wave,p[0],int(v[0]),v[1],v[2],v[3],*v[4:]])
                        cases.append({"pupil":p[0],"success":v[0],"ray_number":v[1],"error_code":v[2],"vignette_code":v[3],"xyz_lmn_opd_intensity":v[4:]})
                    c["wavelengths"].append({"wave_nm":wave,"valid":sum(q["success"] and q["error_code"]==0 for q in cases),"total":len(cases),"rays":cases})
                report["cases"].append(c)
                (OUT/"parameter_sweep_report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
                print(json.dumps({"case":name,"radius":radius,"Y0":y0,"valid_by_wave":[q["valid"] for q in c["wavelengths"]]},ensure_ascii=False),flush=True)
    except Exception:
        report["errors"].append(traceback.format_exc())
    finally:
        if app is not None:
            try:app.CloseApplication();report["owned_instance_closed"]=True
            except Exception:report["owned_instance_close_error"]=traceback.format_exc()
        (OUT/"parameter_sweep_report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return 0 if not report["errors"] else 1

if __name__=="__main__": raise SystemExit(main())
