"""P1 v26 controlled two-factor Zemax design sweep: M2 curvature and common image distance."""
from __future__ import annotations
import csv,hashlib,importlib.util,json,math,subprocess,traceback
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
HELPER=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v13/trace_shared_image.py"
BASE=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v23/b1_shared_image_nominal_two_oap_v23.zmx"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v26"
RADII=(203.2,300.,406.4,500.,600.,700.,812.8,1000.,1200.)
DISTANCES=(40.,50.,60.,70.,80.,90.,100.,120.,160.,200.,300.,406.4)
WAVE=400.
spec=importlib.util.spec_from_file_location("b1_h_v26",HELPER);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ray_trace(Z,s,start,end,rays):
    tool=s.Tools.OpenBatchRayTrace()
    try:
        d=tool.CreateDirectUnpol(len(rays),Z.Tools.RayTrace.RaysType.Real,start,end)
        for xyz,lmn,w in rays:d.AddRay(1,*map(float,xyz),*map(float,lmn))
        tool.RunAndWaitForCompletion();d.StartReadingResults();out=[]
        for _ in rays:
            v=d.ReadNextResult(0,0,0,*([0.]*10));out.append([bool(v[0]),int(v[1]),int(v[2]),int(v[3]),*[float(x) for x in v[4:]]])
        return np.asarray(out,float)
    finally:tool.Close()
def ray_global(s,end,raw):
    R,o=h.frame(s,end);a=np.asarray(raw,float)
    return a[:,4:7]@R.T+o,R,o
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()):raise RuntimeError("v26 output exists; increment")
    procs=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True).stdout.splitlines()
    existing=[p for p in procs if any(k in p.lower() for k in ("opticstudio","zemax","zosapi"))]
    r={"task_id":"TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01","phase":"P1","version":"v26","purpose":"separate M2 curvature and image distance while checking magnification and central-pupil blur",
       "base_model":str(BASE),"base_model_sha256":sha(BASE),"helper_sha256":sha(HELPER),"preexisting_processes":existing,"wavelength_nm":WAVE,"radii_mm":list(RADII),"image_distances_mm":list(DISTANCES),"cases":[],"errors":[]};app=None
    try:
        if existing:raise RuntimeError("Pre-existing OpticStudio process; refuse")
        Z,con,app=h.connect();s=app.PrimarySystem;s.LoadFile(str(BASE),False)
        r.update({"opticstudio_version":str(app.OpticStudioVersion),"license_valid":bool(app.IsValidLicenseForAPI)})
        s.SystemData.Wavelengths.GetWavelength(1).Wavelength=WAVE/1000.;s.UpdateStatus()
        fields=h.make_fields()
        # One chief ray per field for the affine map, plus a 9-ray pupil fan at C for focus quality.
        rays=[]
        for f in fields:rays.append((f,[0.,0.,1.],0))
        for p in h.make_pupils()[1:]:rays.append((fields[0],[p["l"],p["m"],p["n"]],1))
        input_rays=[([f["x_mm"],f["y_mm"],0.],d,w) for f,d,w in rays]
        with (OUT/"m2_design_sweep.csv").open("w",newline="",encoding="utf-8") as fp:
            wcsv=csv.writer(fp);wcsv.writerow(["radius_mm","OACF_Y0_mm","image_distance_mm","valid_M1","valid_M2","valid_image","mag_s1","mag_s2","C_RMS_um","C_max_radius_um","boundary_max_um","roi_center_spacing_um","case_pass"])
            for rad in RADII:
                m2=s.LDE.GetSurfaceAt(6);m2.Radius=float(rad);m2.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par13).DoubleValue=float(rad)
                for q in DISTANCES:
                    m2.Thickness=-q/math.sqrt(2.);s.LDE.GetSurfaceAt(7).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=q/math.sqrt(2.)
                    s.UpdateStatus();R3,o3=h.frame(s,3);R6,o6=h.frame(s,6);R8,o8=h.frame(s,8)
                    a3=ray_trace(Z,s,0,3,input_rays)
                    p3,_,_=ray_global(s,3,a3);starts3=[]
                    for i,v in enumerate(a3):
                        cand=[v[7:10],-v[7:10]];delta=o6-p3[i];dots=[np.dot(R3@c,delta) for c in cand]
                        starts3.append((v[4:7],cand[int(dots[1]>dots[0])],rays[i][2]))
                    a6=ray_trace(Z,s,3,6,starts3);p6,_,_=ray_global(s,6,a6);starts6=[]
                    for i,v in enumerate(a6):
                        cand=[v[7:10],-v[7:10]];delta=o8-p6[i];dots=[np.dot(R6@c,delta) for c in cand]
                        starts6.append((v[4:7],cand[int(dots[1]>dots[0])],rays[i][2]))
                    a8=ray_trace(Z,s,6,8,starts6);p8,_,_=ray_global(s,8,a8)
                    idx=np.arange(len(fields));imglocal=(p8[idx]-o8)@R8
                    mapping=h.affine_map(fields,imglocal[:,:2]);c_img=imglocal[0,:2];pup_img=(p8[len(fields):]-o8)@R8
                    radial=np.linalg.norm(pup_img[:,:2]-c_img,axis=1)*1000
                    statuses=[a3,a6,a8];nvalid=[int(np.sum((a[:,0]==1)&(a[:,2]==0)&(a[:,3]==0))) for a in statuses]
                    centers={f["name"]:imglocal[i,:2] for i,f in enumerate(fields) if f["kind"]=="roi_center"};names=("C","Xm","Xp","Ym","Yp");spac=[float(np.linalg.norm(centers[names[i]]-centers[names[j]])*1000) for i in range(5) for j in range(i+1,5)]
                    case_pass=all(n==len(rays) for n in nvalid)
                    c={"radius_mm":rad,"Y0_mm":rad,"image_distance_mm":q,"valid_by_segment":nvalid,"magnification":mapping["singular_values_magnification"],"central_pupil_rms_radius_um":float(np.sqrt(np.mean(radial**2))),"central_pupil_max_radius_um":float(radial.max()),"boundary_max_residual_um":mapping["boundary_residual_max_um"],"roi_center_spacing_range_um":[min(spac),max(spac)],"roi_center_image_xy_mm":{f["name"]:imglocal[i,:2].tolist() for i,f in enumerate(fields) if f["kind"]=="roi_center"},"image_global_origin_mm":o8.tolist(),"all_requested_rays_valid":case_pass}
                    r["cases"].append(c);wcsv.writerow([rad,rad,q,*nvalid,*mapping["singular_values_magnification"],c["central_pupil_rms_radius_um"],c["central_pupil_max_radius_um"],c["boundary_max_residual_um"],json.dumps(c["roi_center_spacing_range_um"]),int(case_pass)])
                    if len(r["cases"])%10==0:(OUT/"design_sweep_report.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
                    print(json.dumps({"r":rad,"q":q,"m":mapping["singular_values_magnification"],"rmsC_um":c["central_pupil_rms_radius_um"],"valid":nvalid},ensure_ascii=False),flush=True)
        r["model_unchanged"]=sha(BASE)==r["base_model_sha256"]
    except Exception:r["errors"].append(traceback.format_exc())
    finally:
        if app is not None:
            try:app.CloseApplication();r["owned_instance_closed"]=True
            except Exception:r["owned_instance_close_error"]=traceback.format_exc()
        (OUT/"design_sweep_report.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return 0 if not r["errors"] else 1
if __name__=="__main__":raise SystemExit(main())
