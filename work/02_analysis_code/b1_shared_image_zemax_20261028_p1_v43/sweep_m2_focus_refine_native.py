"""P1 v43: native fine focus sweep for the converging M2 curvature sign."""
from __future__ import annotations
import csv,hashlib,importlib.util,json,subprocess,traceback
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
HELPER=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v13/trace_shared_image.py"
BASE=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v36/b1_shared_image_nominal_two_oap_v36.zmx"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v43"
QS=np.arange(800.,830.0001,.5)
WAVE=400.
SIGN_CASES=[(-1,-1),(-1,1)]
FIELDS=[{"name":n,"kind":"roi_center","x_mm":x,"y_mm":y} for n,(x,y) in {"C":(0.,0.),"Xm":(-.25,0.),"Xp":(.25,0.),"Ym":(0.,-.25),"Yp":(0.,.25)}.items()]
spec=importlib.util.spec_from_file_location("b1_helper_v38",HELPER);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def processes():
    rows=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True).stdout.splitlines()
    return [x for x in rows if any(k in x.lower() for k in ("opticstudio","zemax","zosapi"))]
def trace_from(Z,s,start,end,starts):
    tool=s.Tools.OpenBatchRayTrace()
    try:
        d=tool.CreateDirectUnpol(len(starts),Z.Tools.RayTrace.RaysType.Real,start,end)
        for xyz,lmn in starts:d.AddRay(1,*map(float,xyz),*map(float,lmn))
        tool.RunAndWaitForCompletion()
        if not d.StartReadingResults():raise RuntimeError(f"StartReadingResults false {start}->{end}")
        a=[]
        for _ in starts:
            v=d.ReadNextResult(0,0,0,*([0.]*10));a.append([bool(v[0]),int(v[1]),int(v[2]),int(v[3]),*[float(x) for x in v[4:]]])
        return np.asarray(a,float)
    finally:tool.Close()
def valid(a):return (a[:,0]==1)&(a[:,2]==0)&(a[:,3]==0)
def global_result(s,end,raw):
    R,o=h.frame(s,end);a=np.asarray(raw,float);return a[:,4:7]@R.T+o,a[:,7:10]@R.T,a[:,10:13]@R.T
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()):raise RuntimeError("v43 output exists; preserve and increment")
    rep={"task_id":"TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01","phase":"P1","version":"v43","scope":"native 0.5-mm image-distance refinement across the negative-radius M2 focus for both OACF-Y0 signs; no saved model mutation","base_model":str(BASE),"base_sha256":sha(BASE),"wavelength_nm":WAVE,"q_mm_grid":QS.tolist(),"m2_sign_cases":[{"radius_sign":a,"Y0_sign":b} for a,b in SIGN_CASES],"fields":FIELDS,"cases":[],"errors":[],"preexisting_processes":processes()}
    app=None
    try:
        if rep["preexisting_processes"]:raise RuntimeError("OpticStudio process exists; refusing start")
        Z,con,app=h.connect();s=app.PrimarySystem
        if not s.LoadFile(str(BASE),False):raise RuntimeError("LoadFile failed")
        rep.update({"opticstudio_version":str(app.OpticStudioVersion),"api_license_valid":bool(app.IsValidLicenseForAPI)})
        s.SystemData.Wavelengths.GetWavelength(1).Wavelength=WAVE/1000.;pupils=h.make_pupils();r3full=h.trace_to(Z,s,3,FIELDS,pupils)[1];good3=valid(np.asarray(r3full,float))
        R3,o3=h.frame(s,3);R6,o6=h.frame(s,6);r3=np.asarray(r3full,float)
        if not good3.all():raise RuntimeError(f"M1 trace not complete: {int(good3.sum())}/{len(good3)}")
        p3,d3,n3=global_result(s,3,r3)
        starts3=[]
        for i,v in enumerate(r3):
            cand=[v[7:10],-v[7:10]];delta=o6-p3[i];scores=[np.dot(R3@q,delta) for q in cand];starts3.append((v[4:7],cand[int(scores[1]>scores[0])]))
        m2=s.LDE.GetSurfaceAt(6);y0cell=m2.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par13)
        for rs,ys in SIGN_CASES:
            m2.Radius=float(rs*812.8);y0cell.DoubleValue=float(ys*812.8);s.UpdateStatus()
            r6=trace_from(Z,s,3,6,starts3);good6=valid(r6)
            if not good6.all():rep["errors"].append(f"M2 sign {rs}/{ys}: M2 trace {int(good6.sum())}/{len(good6)}");continue
            p6,d6,n6=global_result(s,6,r6);R6,o6=h.frame(s,6)
            for q in QS:
                m2.Thickness=-float(q)/np.sqrt(2.)
                s.LDE.GetSurfaceAt(7).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=float(q)/np.sqrt(2.)
                s.UpdateStatus();target=h.frame(s,8)[1];starts6=[]
                for i,v in enumerate(r6):
                    cand=[v[7:10],-v[7:10]];delta=target-p6[i];scores=[np.dot(R6@z,delta) for z in cand];starts6.append((v[4:7],cand[int(scores[1]>scores[0])]))
                r8=trace_from(Z,s,6,8,starts6);good8=valid(r8)
                if not good8.all():rep["cases"].append({"radius_sign":rs,"Y0_sign":ys,"q_mm":float(q),"valid":int(good8.sum()),"total":len(good8)});continue
                p8,d8,n8=global_result(s,8,r8);R8,o8=h.frame(s,8);img=(p8-o8)@R8
                center_idx=np.arange(len(FIELDS))*len(pupils);chief=img[center_idx,:2]
                X=np.asarray([[f["x_mm"],f["y_mm"],1.] for f in FIELDS]);coef=np.linalg.lstsq(X,chief,rcond=None)[0];J=coef[:2,:].T;sv=np.linalg.svd(J,compute_uv=False)
                spots=[]
                for i,f in enumerate(FIELDS):
                    lo=i*len(pupils);hi=lo+len(pupils);rads=np.linalg.norm(img[lo+1:hi,:2]-img[lo,:2],axis=1)
                    spots.append({"field":f["name"],"rms_radius_um":float(np.sqrt(np.mean(rads**2))*1000),"max_radius_um":float(rads.max()*1000)})
                centers={f["name"]:chief[i,:2].tolist() for i,f in enumerate(FIELDS)};ordered=[np.asarray(centers[n]) for n in ("C","Xm","Xp","Ym","Yp")];pairs=[]
                for i in range(5):
                    for k in range(i+1,5):
                        dist=float(np.linalg.norm(ordered[i]-ordered[k])*1000);pairs.append({"a":FIELDS[i]["name"],"b":FIELDS[k]["name"],"spacing_um":dist,"bare_440_clearance_um":dist-440.})
                item={"radius_sign":rs,"Y0_sign":ys,"q_mm":float(q),"valid":int(good8.sum()),"total":len(good8),"image_origin_global_mm":o8.tolist(),"image_rotation":R8.tolist(),"chief_image_centers_mm":centers,"jacobian_image_mm_per_object_mm":J.tolist(),"magnification_singular_values":sv.tolist(),"roi_image_axis_diameters_um":(sv*200000).tolist(),"spot_radii":spots,"center_spot_max_radius_um":spots[0]["max_radius_um"],"five_center_pair_spacing":pairs,"common_plane_pass":True}
                rep["cases"].append(item)
        rep["best_by_spot_radius"]=min((x for x in rep["cases"] if x.get("valid")==x.get("total")),key=lambda x:x["center_spot_max_radius_um"],default=None)
        rep["best_by_magnification_near_2"]=min((x for x in rep["cases"] if x.get("valid")==x.get("total")),key=lambda x:abs(float(np.mean(x["magnification_singular_values"]))-2.),default=None)
    except Exception:rep["errors"].append(traceback.format_exc())
    finally:
        if app is not None:
            try:app.CloseApplication();rep["owned_instance_closed"]=True
            except Exception:rep["close_error"]=traceback.format_exc()
        (OUT/"image_distance_sweep.json").write_text(json.dumps(rep,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    if rep["cases"]:
        fields=list(dict.fromkeys(k for c in rep["cases"] for k in c))
        with (OUT/"image_distance_sweep.csv").open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rep["cases"])
    return 0 if rep.get("best_by_spot_radius") and not rep.get("errors") else 1
if __name__=="__main__":raise SystemExit(main())
