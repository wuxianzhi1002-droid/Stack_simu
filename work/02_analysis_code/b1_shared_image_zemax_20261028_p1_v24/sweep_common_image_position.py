"""P1 v24 design diagnostic: vary only common-image axial distance on the v23 relay."""
from __future__ import annotations
import csv,hashlib,importlib.util,json,math,subprocess,traceback
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
HELPER=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v13/trace_shared_image.py"
BASE=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v23/b1_shared_image_nominal_two_oap_v23.zmx"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v24"
Q_MM=(100.,120.,140.,150.,160.,165.,170.,180.,200.,240.,300.,406.4,500.)
spec=importlib.util.spec_from_file_location("b1_h_v24",HELPER);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def trace_from(Z,s,start,end,starts):
    tool=s.Tools.OpenBatchRayTrace()
    try:
        d=tool.CreateDirectUnpol(len(starts),Z.Tools.RayTrace.RaysType.Real,start,end)
        for xyz,lmn in starts:d.AddRay(1,*map(float,xyz),*map(float,lmn))
        tool.RunAndWaitForCompletion();d.StartReadingResults();out=[]
        for _ in starts:
            v=d.ReadNextResult(0,0,0,*([0.]*10));out.append([bool(v[0]),int(v[1]),int(v[2]),int(v[3]),*[float(x) for x in v[4:]]])
        return np.asarray(out,float)
    finally:tool.Close()
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()):raise RuntimeError("v24 results exist; increment")
    proc=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True).stdout.splitlines()
    existing=[p for p in proc if any(k in p.lower() for k in ("opticstudio","zemax","zosapi"))]
    r={"task_id":"TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01","phase":"P1","version":"v24","purpose":"one-factor common image position design sweep; diagnostic only",
       "base_model":str(BASE),"base_model_sha256":sha(BASE),"helper_sha256":sha(HELPER),"preexisting_processes":existing,"tested_image_distance_mm":list(Q_MM),"cases":[],"errors":[]};app=None
    try:
        if existing:raise RuntimeError("Pre-existing OpticStudio process; refuse")
        Z,con,app=h.connect();s=app.PrimarySystem;s.LoadFile(str(BASE),False)
        r.update({"opticstudio_version":str(app.OpticStudioVersion),"license_valid":bool(app.IsValidLicenseForAPI)})
        centers=[("C",0.,0.,"roi_center"),("Xm",-.25,0.,"roi_center"),("Xp",.25,0.,"roi_center"),("Ym",0.,-.25,"roi_center"),("Yp",0.,.25,"roi_center")]
        fields=[{"name":a,"x_mm":x,"y_mm":y,"kind":k} for a,x,y,k in centers]
        fields += [{"name":f"grid_{i}_{j}","x_mm":float(x),"y_mm":float(y),"kind":"aux_grid"} for j,y in enumerate(np.linspace(-.35,.35,5)) for i,x in enumerate(np.linspace(-.35,.35,5))]
        pupils=[{"id":0,"l":0.,"m":0.,"n":1.}]
        for q in Q_MM:
            m2=s.LDE.GetSurfaceAt(6);cb2=s.LDE.GetSurfaceAt(7)
            m2.Thickness=-q/math.sqrt(2.);cb2.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=q/math.sqrt(2.)
            s.UpdateStatus();R8,o8=h.frame(s,8)
            waves=[]
            for wave in (400.,):
                s.SystemData.Wavelengths.GetWavelength(1).Wavelength=wave/1000.;s.UpdateStatus()
                _,a3=h.trace_to(Z,s,3,fields,pupils);a3=np.asarray(a3,float);R3,o3=h.frame(s,3);R6,o6=h.frame(s,6)
                starts3=[]
                for v in a3:
                    cand=[v[7:10],-v[7:10]];delta=o6-(R3@v[4:7]+o3);dots=[np.dot(R3@c,delta) for c in cand]
                    starts3.append((v[4:7],cand[int(dots[1]>dots[0])]))
                a6=trace_from(Z,s,3,6,starts3);starts6=[]
                for v in a6:
                    cand=[v[7:10],-v[7:10]];pos=R6@v[4:7]+o6;delta=o8-pos;dots=[np.dot(R6@c,delta) for c in cand]
                    starts6.append((v[4:7],cand[int(dots[1]>dots[0])]))
                a8=trace_from(Z,s,6,8,starts6);pos8=a8[:,4:7]@R8.T+o8
                idx=np.arange(len(fields));imglocal=(pos8[idx]-o8)@R8
                mapping=h.affine_map(fields,imglocal[:,:2]);cent={f["name"]:imglocal[i,:2].tolist() for i,f in enumerate(fields) if f["kind"]=="roi_center"}
                waves.append({"wave_nm":wave,"valid_at_M1":int(np.sum((a3[:,0]==1)&(a3[:,2]==0))),"valid_at_M2":int(np.sum((a6[:,0]==1)&(a6[:,2]==0))),"valid_at_image":int(np.sum((a8[:,0]==1)&(a8[:,2]==0))),"magnification":mapping["singular_values_magnification"],"affine_jacobian":mapping["jacobian_image_mm_per_object_mm"],"roi_centers_local_mm":cent,"image_global_origin_mm":o8.tolist()})
            c={"image_distance_mm":q,"cases":waves};r["cases"].append(c);print(json.dumps(c,ensure_ascii=False),flush=True)
            (OUT/"image_position_sweep.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        with (OUT/"image_position_magnification.csv").open("w",newline="",encoding="utf-8") as fp:
            w=csv.writer(fp);w.writerow(["image_distance_mm","wave_nm","valid_M1","valid_M2","valid_image","mag_s1","mag_s2","roi","image_x_mm","image_y_mm"])
            for c in r["cases"]:
                d=c["cases"][0];
                for nm,xy in d["roi_centers_local_mm"].items():w.writerow([c["image_distance_mm"],d["wave_nm"],d["valid_at_M1"],d["valid_at_M2"],d["valid_at_image"],*d["magnification"],nm,*xy])
    except Exception:r["errors"].append(traceback.format_exc())
    finally:
        if app is not None:
            try:app.CloseApplication();r["owned_instance_closed"]=True
            except Exception:r["owned_instance_close_error"]=traceback.format_exc()
        (OUT/"image_position_sweep.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return 0 if not r["errors"] else 1
if __name__=="__main__":raise SystemExit(main())
