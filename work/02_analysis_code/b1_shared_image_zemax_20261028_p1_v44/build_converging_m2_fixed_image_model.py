"""P1 v44: save the native candidate with converging M2 and one fixed image plane."""
from __future__ import annotations
import hashlib,importlib.util,json,subprocess,traceback,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
HELPER=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v13/trace_shared_image.py"
BASE=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v36/b1_shared_image_nominal_two_oap_v36.zmx"
MODEL_DIR=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v44"
MODEL=MODEL_DIR/"b1_shared_image_nominal_two_oap_v44.zmx"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v44"
R1=-406.4;Y01=-406.4;F1=203.2
R2=-812.8;Y02=-812.8;F2=406.4;Q=813.0
spec=importlib.util.spec_from_file_location("b1_h_v27",HELPER);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def owned_processes():
    p=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True).stdout.splitlines()
    return [x for x in p if any(k in x.lower() for k in ("opticstudio","zemax","zosapi"))]
def main():
    OUT.mkdir(parents=True,exist_ok=True);MODEL_DIR.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()) or MODEL.exists():raise RuntimeError("v44 output/model exists; preserve and increment")
    pre=owned_processes();r={"task_id":"TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01","phase":"P1","version":"v44",
      "purpose":"Save a new native P1 candidate using negative M2 curvature/OACF-Y0 signs found by an in-memory native sign sweep, with one common plane at the measured image focus",
      "base_model":str(BASE),"base_model_sha256":sha(BASE),"model_path":str(MODEL),"preexisting_processes":pre,
      "lens_design_basis":"For a parabola, vertex curvature radius magnitude is twice focal length (Ansys OpticStudio User Guide: Off-Axis Conic Freeform; How to model an off-axis parabolic mirror). To preserve 45-degree fold, use |Y0/R|=1.",
      "target_parameters":{"M1":{"f_mm":F1,"R_mm":R1,"OACF_Y0_mm":Y01},"M2":{"f_mm":F2,"R_mm":R2,"OACF_Y0_mm":Y02},"object_surface0_thickness_mm":386.4,"object_to_M1_vertex_distance_mm":406.4,"M2_image_distance_mm":Q,"basis":"M1 in-memory scan confirmed collimation at p=406.4 mm; M2 native curvature/OACF sign sweep showed the converging branch at negative/negative signs and focus near q=813 mm. This is a nominal Zemax model, not a purchased mirror prescription."},
      "errors":[]}
    app=None
    try:
        if pre:raise RuntimeError("Pre-existing OpticStudio process; refusing to start")
        Z,con,app=h.connect();s=app.PrimarySystem
        if not s.LoadFile(str(BASE),False):raise RuntimeError("Base model load failed")
        s.LDE.GetSurfaceAt(0).Thickness=386.4
        for idx,R,Y0,label in ((3,R1,Y01,"M1 nominal f=203.2 mm; R=2f"),(6,R2,Y02,"M2 nominal f=406.4 mm; R=2f")):
            row=s.LDE.GetSurfaceAt(idx);row.Radius=R;row.Conic=-1.;row.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par13).DoubleValue=Y0;row.Comment=label
        # Keep the fixed common image at 406.4 mm physical distance along -Z from the M2 vertex.
        m2=s.LDE.GetSurfaceAt(6);cb2=s.LDE.GetSurfaceAt(7)
        m2.Thickness=-Q/(2**.5);cb2.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=Q/(2**.5)
        s.UpdateStatus()
        if not s.SaveAs(str(MODEL)) and not MODEL.is_file():raise RuntimeError("SaveAs did not create v44 model")
        r.update({"build_opticstudio_version":str(app.OpticStudioVersion),"build_license_valid":bool(app.IsValidLicenseForAPI),"model_sha256":sha(MODEL),"surface_readback":[]})
        for idx in (3,6):
            row=s.LDE.GetSurfaceAt(idx);cell=row.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par13)
            R,o=h.frame(s,idx)
            r["surface_readback"].append({"surface_index":idx,"comment":str(row.Comment),"radius_mm":float(row.Radius),"conic":float(row.Conic),"OACF_Y0_mm":float(cell.DoubleValue),"semi_diameter_mm":float(row.SemiDiameter),"global_vertex_mm":o.tolist(),"global_rotation":R.tolist()})
        R8,o8=h.frame(s,8);r["fixed_image_frame"]={"origin_mm":o8.tolist(),"rotation":R8.tolist()}
        r["build_checks_pass"]=bool(abs(float(s.LDE.GetSurfaceAt(3).Radius)-R1)<1e-9 and abs(float(s.LDE.GetSurfaceAt(3).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par13).DoubleValue)-Y01)<1e-9 and abs(float(s.LDE.GetSurfaceAt(6).Radius)-R2)<1e-9 and abs(float(s.LDE.GetSurfaceAt(6).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par13).DoubleValue)-Y02)<1e-9)
    except Exception:r["errors"].append(traceback.format_exc())
    finally:
        if app is not None:
            try:app.CloseApplication();r["owned_build_instance_closed"]=True
            except Exception:r["build_instance_close_error"]=traceback.format_exc()
        for _ in range(40):
            r["post_build_preexisting_processes"]=owned_processes()
            if not r["post_build_preexisting_processes"]:break
            time.sleep(.5)
    # Reopen the exact saved native model in a fresh owned application and read back the OAP parameters/frames.
    app2=None
    try:
        if r.get("post_build_preexisting_processes"):raise RuntimeError("OpticStudio still active after owned builder close; refusing second instance")
        Z2,con2,app2=h.connect();s2=app2.PrimarySystem
        if not s2.LoadFile(str(MODEL),False):raise RuntimeError("Could not reopen saved v27 model")
        r["reopen_readback"]={"opticstudio_version":str(app2.OpticStudioVersion),"license_valid":bool(app2.IsValidLicenseForAPI),"model_sha256":sha(MODEL),"surfaces":[]}
        for idx in (3,6):
            row=s2.LDE.GetSurfaceAt(idx);R,o=h.frame(s2,idx)
            r["reopen_readback"]["surfaces"].append({"index":idx,"radius_mm":float(row.Radius),"conic":float(row.Conic),"Y0_mm":float(row.GetSurfaceCell(Z2.Editors.LDE.SurfaceColumn.Par13).DoubleValue),"vertex_mm":o.tolist(),"rotation":R.tolist()})
        r["reopen_pass"]=bool(len(r["reopen_readback"]["surfaces"])==2 and abs(r["reopen_readback"]["surfaces"][0]["radius_mm"]-R1)<1e-9 and abs(r["reopen_readback"]["surfaces"][0]["Y0_mm"]-Y01)<1e-9 and abs(r["reopen_readback"]["surfaces"][1]["radius_mm"]-R2)<1e-9 and abs(r["reopen_readback"]["surfaces"][1]["Y0_mm"]-Y02)<1e-9)
    except Exception:r["errors"].append(traceback.format_exc())
    finally:
        if app2 is not None:
            try:app2.CloseApplication();r["owned_reopen_instance_closed"]=True
            except Exception:r["reopen_instance_close_error"]=traceback.format_exc()
        r["model_sha256_after"]=sha(MODEL) if MODEL.exists() else None
        r["model_file_unchanged_since_save"]=r["model_sha256_after"]==r.get("model_sha256")
        (OUT/"model_build_report.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return 0 if r.get("build_checks_pass") and r.get("reopen_pass") and not r["errors"] else 1
if __name__=="__main__":raise SystemExit(main())
