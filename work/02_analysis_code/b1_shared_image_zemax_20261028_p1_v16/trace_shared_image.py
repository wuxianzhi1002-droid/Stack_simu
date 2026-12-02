"""v16: native three-wavelength ray audit for the v15 two-OAP model.

Uses the frozen API helpers from v13, but corrects mirror-endpoint parity and
reports geometric air-path lengths (DirectUnpol does not return absolute OPL).
"""
from __future__ import annotations
import csv,hashlib,json,sys,subprocess,traceback,importlib.util
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
HELPER=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v13/trace_shared_image.py"
MODEL=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v15/b1_shared_image_nominal_two_oap_v10.zmx"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v16"
WAVES=(200.,400.,600.);MIRRORS=(3,6);TOL=2e-7

spec=importlib.util.spec_from_file_location("b1_v13_native_helpers",HELPER)
h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def ray_global(system,end,raw):
    a=np.asarray(raw,float);R,o=h.frame(system,end)
    pos=a[:,4:7]@R.T+o;rawd=a[:,7:10]@R.T
    count=sum(1 for m in MIRRORS if m<=end)
    d=rawd*((-1.)**count)
    n=a[:,10:13]@R.T
    return pos,d,n,a[:,13]

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()):raise RuntimeError("v16 result folder not empty; preserve and increment")
    report={"task_id":"TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01","phase":"P1","version":"v16",
      "scope":"Native sequential geometrical direct rays; no PSF/POP, full spectrum, inversion, real coating throughput, or fiber internal model",
      "model_path":str(MODEL),"model_sha256_before":sha(MODEL),"wavelengths_nm":list(WAVES),"object_NA":.0125,
      "intensity_and_opl_note":"DirectUnpol ReadNextResult last field is intensity, not OPL. Absolute air OPL is computed as Euclidean distances between the native ray intersections at object/M1/M2/image; no non-air media occur in this relay.",
      "mirror_endpoint_note":"The direct trace at a reflective surface returns post-reflection LMN. Physical direction is recovered by multiplying raw global LMN by (-1)^number_of_reflections_including_endpoint.",
      "preexisting_processes":[],"cases":[],"errors":[]}
    app=None
    try:
        ps=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True).stdout.splitlines()
        report["preexisting_processes"]=[p for p in ps if any(k in p.lower() for k in ("opticstudio","zemax","zosapi"))]
        if report["preexisting_processes"]:raise RuntimeError("Pre-existing OpticStudio process; refusing to start")
        Z,con,app=h.connect();s=app.PrimarySystem
        if not s.LoadFile(str(MODEL),False):raise RuntimeError("Native model load failed")
        report.update({"opticstudio_version":str(app.OpticStudioVersion),"license_status":str(app.LicenseStatus),
            "license_valid":bool(app.IsValidLicenseForAPI),"system_mode":str(s.Mode),"surface_count":int(s.LDE.NumberOfSurfaces)})
        fields=h.make_fields();pupils=h.make_pupils();report["field_count"]=len(fields);report["pupil_count_per_field"]=len(pupils)
        report["fields"]=fields;report["pupil_directions"]=pupils
        csv_path=OUT/"native_direct_ray_segments.csv"
        with csv_path.open("w",newline="",encoding="utf-8") as fp:
            w=csv.writer(fp);w.writerow(["wave_nm","surface","field","field_kind","field_x_mm","field_y_mm","pupil_id","success","ray_number","error","vignette","global_x_mm","global_y_mm","global_z_mm","physical_l","physical_m","physical_n","normal_x","normal_y","normal_z","native_intensity"])
            for wave in WAVES:
                s.SystemData.Wavelengths.GetWavelength(1).Wavelength=wave/1000.;s.UpdateStatus()
                ed={}
                for end in range(1,9):
                    ray_ids,vals=h.trace_to(Z,s,end,fields,pupils)
                    raw=np.asarray(vals,float);pos,d,n,intensity=ray_global(s,end,raw)
                    ed[end]={"raw":raw,"pos":pos,"dir":d,"normal":n,"intensity":intensity,"rays":ray_ids}
                    for i,((f,p),v) in enumerate(zip(ray_ids,vals)):
                        w.writerow([wave,end,f["name"],f["kind"],f["x_mm"],f["y_mm"],p["id"],int(v[0]),v[1],v[2],v[3],*pos[i],*d[i],*n[i],v[13]])
                # Direct ray results at each mirror surface are post-reflection.
                refl=[]
                for mirror,pre in ((3,2),(6,5)):
                    di=ed[pre]["dir"];do=ed[mirror]["dir"];nn=ed[mirror]["normal"]
                    nn=nn/np.linalg.norm(nn,axis=1)[:,None]
                    predicted=di-2*np.sum(di*nn,axis=1)[:,None]*nn
                    err=np.linalg.norm(predicted-do,axis=1)
                    valid=(ed[pre]["raw"][:,0]==1)&(ed[pre]["raw"][:,2]==0)&(ed[mirror]["raw"][:,0]==1)&(ed[mirror]["raw"][:,2]==0)
                    e=err[valid]
                    refl.append({"mirror_surface":mirror,"incoming_endpoint":pre,"outgoing_endpoint":mirror,
                      "valid_ray_count":int(valid.sum()),"max_direction_closure":float(e.max()) if len(e) else None,
                      "rms_direction_closure":float(np.sqrt(np.mean(e**2))) if len(e) else None,
                      "pass":bool(len(e)==len(err) and e.max()<1e-8)})
                segments=[]
                for a,b in zip(range(1,8),range(2,9)):
                    pa=ed[a]["pos"];pb=ed[b]["pos"];delta=pb-pa
                    # Use the direction before a destination mirror; otherwise
                    # the outgoing direction at the segment's first surface.
                    dseg=ed[a]["dir"]
                    projection=np.sum(delta*dseg,axis=1);cross=np.linalg.norm(delta-projection[:,None]*dseg,axis=1)
                    length=np.linalg.norm(delta,axis=1)
                    reference_only=(a,b) in ((4,5),(7,8))
                    valid=(ed[a]["raw"][:,0]==1)&(ed[a]["raw"][:,2]==0)&(ed[b]["raw"][:,0]==1)&(ed[b]["raw"][:,2]==0)
                    ok=valid & (cross<TOL) & ((projection>0) if not reference_only else (length<TOL))
                    segments.append({"from_surface":a,"to_surface":b,"reference_only":reference_only,
                      "valid_ray_count":int(valid.sum()),"min_projected_distance_mm":float(projection[valid].min()) if valid.any() else None,
                      "max_cross_track_mm":float(cross[valid].max()) if valid.any() else None,
                      "max_reference_separation_mm":float(length[valid].max()) if valid.any() else None,
                      "pass":bool(ok.all())})
                # Geometric air OPL from true object start to each native
                # reflecting intersection and then to fixed image intersection.
                start=np.asarray([[f["x_mm"],f["y_mm"],-183.2] for f in fields for p in pupils])
                p0=start;p1=ed[3]["pos"];p2=ed[6]["pos"];p3=ed[8]["pos"]
                lengths=[np.linalg.norm(p1-p0,axis=1),np.linalg.norm(p2-p1,axis=1),np.linalg.norm(p3-p2,axis=1)]
                opl=np.sum(lengths,axis=0)
                image_R,image_o=h.frame(s,8);idx=np.arange(len(fields))*len(pupils)
                image_local=(ed[8]["pos"][idx]-image_o)@image_R
                mapping=h.affine_map(fields,image_local[:,:2])
                centers={f["name"]:image_local[i,:2].tolist() for i,f in enumerate(fields) if f["kind"]=="roi_center"}
                names=("C","Xm","Xp","Ym","Yp");ordered=[np.asarray(centers[n]) for n in names];clear=[]
                for i in range(5):
                    for j in range(i+1,5):
                        d=float(np.linalg.norm(ordered[i]-ordered[j])*1000)
                        clear.append({"roi_a":names[i],"roi_b":names[j],"center_spacing_um":d,"nominal_440um_bare_clearance_um":d-440.})
                validity=[]
                for end in range(1,9):
                    a=ed[end]["raw"];validity.append({"surface":end,"valid":int(np.sum((a[:,0]==1)&(a[:,2]==0)&(a[:,3]==0))),"total":len(a)})
                allvalid=all(x["valid"]==x["total"] for x in validity)
                path_checks=[]
                for i,L in enumerate(lengths):
                    path_checks.append({"segment":("object_to_M1","M1_to_M2","M2_to_image")[i],"min_length_mm":float(L.min()),"max_length_mm":float(L.max()),"positive":bool((L>0).all())})
                case={"wavelength_nm":wave,"fixed_image_surface":8,"fixed_image_global_origin_mm":image_o.tolist(),
                  "fixed_image_global_rotation":image_R.tolist(),"mapping":mapping,"roi_center_image_xy_mm":centers,
                  "nominal_roi_image_axis_lengths_um":(np.asarray(mapping["singular_values_magnification"])*200*1000).tolist(),
                  "center_spacing_clearance":clear,"validity_by_surface":validity,"reflection_checks":refl,
                  "surface_segment_checks":segments,"geometric_air_path_segments":path_checks,
                  "geometric_air_opl_range_mm":[float(opl.min()),float(opl.max())],
                  "geometric_air_opl_span_mm":float(np.ptp(opl)),"native_rays_all_valid":allvalid,
                  "reflection_pass":all(x["pass"] for x in refl),"segments_pass":all(x["pass"] for x in segments),
                  "geometry_pass":bool(allvalid and all(x["pass"] for x in refl) and all(x["pass"] for x in segments) and all(x["positive"] for x in path_checks))}
                report["cases"].append(case)
                (OUT/"native_trace_summary.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
                print(json.dumps({"wave_nm":wave,"geometry_pass":case["geometry_pass"],"validity":validity,
                   "magnification":mapping["singular_values_magnification"],"boundary_max_um":mapping["boundary_residual_max_um"],
                   "reflection":refl,"segments":segments,"opl_span_mm":case["geometric_air_opl_span_mm"]},ensure_ascii=False),flush=True)
        report["model_sha256_after"]=sha(MODEL);report["model_unchanged"]=report["model_sha256_after"]==report["model_sha256_before"]
        report["all_three_wavelength_geometry_pass"]=all(c["geometry_pass"] for c in report["cases"])
    except Exception:
        report["errors"].append(traceback.format_exc());print(report["errors"][-1],flush=True)
    finally:
        if app is not None:
            try:app.CloseApplication();report["owned_instance_closed"]=True
            except Exception:report["owned_instance_close_error"]=traceback.format_exc()
        (OUT/"native_trace_summary.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return 0 if report.get("all_three_wavelength_geometry_pass") and report.get("model_unchanged") else 1

if __name__=="__main__":raise SystemExit(main())
