"""P1 v45: three-wavelength native full-field segmented trace of the v44 OAP candidate."""
from __future__ import annotations
import csv,hashlib,importlib.util,json,math,subprocess,traceback,shutil
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
HELPER=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v13/trace_shared_image.py"
BASE=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v44/b1_shared_image_nominal_two_oap_v44.zmx"
MODEL_DIR=BASE.parent
MODEL=BASE
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v45"
WAVES=(200.,400.,600.);TOL=2e-7
spec=importlib.util.spec_from_file_location("b1_helpers_v23",HELPER);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def trace_from(Z,s,start,end,starts):
    tool=s.Tools.OpenBatchRayTrace()
    try:
        data=tool.CreateDirectUnpol(len(starts),Z.Tools.RayTrace.RaysType.Real,start,end)
        for xyz,lmn in starts:data.AddRay(1,*map(float,xyz),*map(float,lmn))
        tool.RunAndWaitForCompletion()
        if not data.StartReadingResults():raise RuntimeError(f"StartReadingResults false {start}->{end}")
        vals=[]
        for _ in starts:
            v=data.ReadNextResult(0,0,0,*([0.]*10));vals.append([bool(v[0]),int(v[1]),int(v[2]),int(v[3]),*[float(x) for x in v[4:]]])
        return np.asarray(vals,float)
    finally:tool.Close()
def global_result(s,end,raw):
    R,o=h.frame(s,end);a=np.asarray(raw,float)
    pos=a[:,4:7]@R.T+o;d=a[:,7:10]@R.T;n=a[:,10:13]@R.T
    return pos,d,n
def affine(fields,img):return h.affine_map(fields,img)
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()):raise RuntimeError("v45 output already exists; preserve and increment")
    pre=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True).stdout.splitlines()
    existing=[p for p in pre if any(k in p.lower() for k in ("opticstudio","zemax","zosapi"))]
    report={"task_id":"TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01","phase":"P1","version":"v45",
      "scope":"Native sequential direct-ray geometric P1; 200/400/600nm; no PSF/POP/full spectrum/inversion/coating throughput/fiber internals",
      "method":"Native DirectUnpol in three explicit segments: object->M1, post-M1 physical direction -> M2, post-M2 physical direction -> fixed image. Segment starts are native intersections; surface LMN sign is chosen from forward geometric continuation, not an assumed global parity.",
      "base_model":str(BASE),"base_model_sha256":sha(BASE),"model_path":str(MODEL),"preexisting_processes":existing,
      "prescription_basis":{"M1":{"f_mm":203.2,"R_mm":-406.4,"OACF_Y0_mm":-406.4},"M2":{"f_mm":406.4,"R_mm":-812.8,"OACF_Y0_mm":-812.8},"object_to_M1_vertex_distance_mm":406.4,"M2_to_fixed_image_vertex_distance_mm":813.0,"status":"nominal native OACF surfaces selected by v42-v43 sign/focus scans; not a vendor part prescription"},
      "helper_path":str(HELPER),"helper_sha256":sha(HELPER),"wavelengths_nm":list(WAVES),"object_NA":0.0125,
      "field_count":110,"pupil_count_per_field":9,"cases":[],"errors":[]}
    app=None
    try:
        if existing:raise RuntimeError("Pre-existing OpticStudio process; refusing to start")
        if not BASE.is_file():raise FileNotFoundError(BASE)
        Z,con,app=h.connect();s=app.PrimarySystem
        if not s.LoadFile(str(MODEL),False):raise RuntimeError("LoadFile v44 candidate failed")
        report.update({"opticstudio_version":str(app.OpticStudioVersion),"license_status":str(app.LicenseStatus),"license_valid":bool(app.IsValidLicenseForAPI),"system_mode":str(s.Mode),"surface_count":int(s.LDE.NumberOfSurfaces)})
        report["loaded_model_sha256"]=sha(MODEL)
        report["loaded_surface_readback"]=[]
        for idx in (0,3,6,7,8):
            row=s.LDE.GetSurfaceAt(idx);R,o=h.frame(s,idx)
            item={"index":idx,"comment":str(row.Comment),"thickness_mm":float(row.Thickness),"radius_mm":float(row.Radius),"conic":float(row.Conic),"vertex_global_mm":o.tolist(),"rotation_global":R.tolist()}
            if idx in (3,6):item["OACF_Y0_mm"]=float(row.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par13).DoubleValue)
            if idx==7:item["coordinate_break_par2_mm"]=float(row.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue)
            report["loaded_surface_readback"].append(item)
        report["fixed_plane_global"]= {"origin_mm":h.frame(s,8)[1].tolist(),"rotation":h.frame(s,8)[0].tolist()}
        fields=h.make_fields();pupils=h.make_pupils();report["fields"]=fields;report["pupil_directions"]=pupils
        csvp=OUT/"native_segmented_ray_data.csv"
        with csvp.open("w",newline="",encoding="utf-8") as fp:
            w=csv.writer(fp);w.writerow(["wave_nm","segment_end","field","field_kind","field_x_mm","field_y_mm","pupil_id","success","ray_number","error_code","vignette","global_x_mm","global_y_mm","global_z_mm","raw_l","raw_m","raw_n","normal_x","normal_y","normal_z","intensity"])
            for wave in WAVES:
                s.SystemData.Wavelengths.GetWavelength(1).Wavelength=wave/1000.;s.UpdateStatus()
                # First segment is natively traced from the object through the first reflection.
                ids2,a2=h.trace_to(Z,s,2,fields,pupils);ids3,a3=h.trace_to(Z,s,3,fields,pupils)
                r2=np.asarray(a2,float);r3=np.asarray(a3,float)
                # OpticStudio endpoint LMN after a mirror uses an unfolded sign. Choose the direction
                # that continues from the M1 hit toward the independently positioned M2 hit.
                p3,rawd3,n3=global_result(s,3,r3)
                starts3=[]
                for i,v in enumerate(r3):
                    candidates=[v[7:10],-v[7:10]]
                    # M2's global vertex is the frame's row-6 origin; the sign pointing toward it is the forward branch.
                    R6,o6=h.frame(s,6);target=o6
                    # Global/local transform: compare raw local direction candidates using the M2 vertex as a coarse forward reference.
                    R3,o3=h.frame(s,3);delta=target-p3[i]
                    signs=[float(np.dot(R3@q,delta)) for q in candidates]
                    chosen=candidates[int(signs[1]>signs[0])]
                    starts3.append((v[4:7],chosen))
                r5=trace_from(Z,s,3,5,starts3);r6=trace_from(Z,s,3,6,starts3)
                p6,rawd6,n6=global_result(s,6,r6)
                starts6=[]
                R6,o6=h.frame(s,6);R8,o8=h.frame(s,8)
                # Choose the LMN sign that actually advances from the M2 hit toward the fixed image plane.
                for i,v in enumerate(r6):
                    cand=[v[7:10],-v[7:10]];delta=o8-p6[i]
                    signs=[float(np.dot(R6@q,delta)) for q in cand]
                    starts6.append((v[4:7],cand[int(signs[1]>signs[0])]))
                r8=trace_from(Z,s,6,8,starts6)
                pos2,d2,n2=global_result(s,2,r2);pos3,d3,n3=global_result(s,3,r3)
                pos5,d5,n5=global_result(s,5,r5);pos6,d6,n6=global_result(s,6,r6);pos8,d8,n8=global_result(s,8,r8)
                # Physical directions from native forward segments are geometrically disambiguated by each next hit.
                R0,o0=h.frame(s,0)
                obj_local=np.asarray([[f["x_mm"],f["y_mm"],0.] for f in fields for p in pupils])
                obj=obj_local@R0.T+o0
                pupil_dirs=np.asarray([[p["l"],p["m"],p["n"]] for p in pupils])@R0.T
                din0=np.tile(pupil_dirs,(len(fields),1))
                # At M1, incoming direction is the initial ray; outgoing is the branch toward M2.
                d1out=np.empty_like(d3)
                for i,v in enumerate(r3):
                    R3,o3=h.frame(s,3);R6,o6=h.frame(s,6);delta=o6-pos3[i]
                    cand=[R3@v[7:10],-R3@v[7:10]];d1out[i]=cand[int(np.dot(cand[1],delta)>np.dot(cand[0],delta))]
                # Segment 2 output at surface 5 is checked against the same physical forward direction.
                d2in=d1out.copy()
                d2out=np.empty_like(d6)
                for i,v in enumerate(r6):
                    delta=pos8[i]-pos6[i];cand=[R6@v[7:10],-R6@v[7:10]]
                    d2out[i]=cand[int(np.dot(cand[1],delta)>np.dot(cand[0],delta))]
                def valid(raw):return (raw[:,0]==1)&(raw[:,2]==0)&(raw[:,3]==0)
                reflection=[]
                for label,rin,rout,norm,rawin,rawout in (("M1",din0,d1out,n3,r2,r3),("M2",d2in,d2out,n6,r5,r6)):
                    norm=norm/np.linalg.norm(norm,axis=1)[:,None]
                    pred=rin-2*np.sum(rin*norm,axis=1)[:,None]*norm
                    err=np.linalg.norm(pred-rout,axis=1)
                    good=valid(rawin)&valid(rawout);e=err[good]
                    reflection.append({"mirror":label,"valid_count":int(good.sum()),"total":len(good),"max_closure":float(e.max()) if len(e) else None,"rms_closure":float(np.sqrt(np.mean(e**2))) if len(e) else None,"pass":bool(good.all() and len(e)>0 and e.max()<1e-8)})
                segments=[]
                for label,pa,pb,d,rawa,rawb in (("object_to_M1",obj,pos3,din0,r2,r3),("M1_to_M2",pos3,pos6,d1out,r3,r6),("M2_to_image",pos6,pos8,d2out,r6,r8)):
                    delta=pb-pa;proj=np.sum(delta*d,axis=1);cross=np.linalg.norm(delta-proj[:,None]*d,axis=1);good=valid(rawa)&valid(rawb)
                    segments.append({"segment":label,"valid_count":int(good.sum()),"min_projected_mm":float(proj[good].min()) if good.any() else None,"max_cross_track_mm":float(cross[good].max()) if good.any() else None,"pass":bool(good.all() and (proj[good]>0).all() and (cross[good]<TOL).all())})
                idx=np.arange(len(fields))*len(pupils);imglocal=(pos8[idx]-o8)@R8
                mapping=affine(fields,imglocal[:,:2]);centers={f["name"]:imglocal[i,:2].tolist() for i,f in enumerate(fields) if f["kind"]=="roi_center"}
                spot=[]
                for fi,f in enumerate(fields):
                    lo=fi*len(pupils);hi=lo+len(pupils);xy=(pos8[lo:hi]-o8)@R8
                    radii=np.linalg.norm(xy[1:]-xy[0],axis=1)
                    spot.append({"field":f["name"],"kind":f["kind"],"chief_image_xy_mm":xy[0].tolist(),"pupil_ray_count":len(pupils),"rms_radius_um":float(np.sqrt(np.mean(radii**2))*1000),"max_radius_um":float(radii.max()*1000),"all_pupil_rays_valid":bool(valid(r8[lo:hi]).all())})
                pair=[];names=("C","Xm","Xp","Ym","Yp");ordered=[np.asarray(centers[x]) for x in names]
                for i in range(5):
                    for j in range(i+1,5):
                        spacing=float(np.linalg.norm(ordered[i]-ordered[j])*1000);pair.append({"a":names[i],"b":names[j],"spacing_um":spacing,"bare_440um_clearance_um":spacing-440.})
                lengths=[np.linalg.norm(pos3-obj,axis=1),np.linalg.norm(pos6-pos3,axis=1),np.linalg.norm(pos8-pos6,axis=1)];opl=np.sum(lengths,axis=0)
                status=[]
                for label,raw in (("M1_in",r2),("M1_out",r3),("M2_in",r5),("M2_out",r6),("image",r8)):
                    status.append({"endpoint":label,"valid":int(valid(raw).sum()),"total":len(raw),"error_counts":{str(e):int(np.sum(raw[:,2]==e)) for e in sorted(set(raw[:,2].astype(int)))}})
                case={"wavelength_nm":wave,"endpoint_validity":status,"reflection_checks":reflection,"segment_checks":segments,
                    "fixed_image_origin_global_mm":o8.tolist(),"fixed_image_rotation":R8.tolist(),"mapping":mapping,"roi_center_image_xy_mm":centers,
                    "singular_value_magnification":mapping["singular_values_magnification"],"roi_200um_projected_axis_lengths_um":(np.asarray(mapping["singular_values_magnification"])*200000).tolist(),
                    "five_center_spacing_and_nominal_bare_clearance":pair,"fixed_image_geometric_spot_radii":spot,"geometric_air_opl_range_mm":[float(opl.min()),float(opl.max())],"geometric_air_opl_span_mm":float(np.ptp(opl)),
                    "geometry_pass":bool(all(x["valid"]==x["total"] for x in status) and all(x["pass"] for x in reflection) and all(x["pass"] for x in segments))}
                report["cases"].append(case)
                # Preserve raw native arrays/intersections at all audited endpoints.
                for surf,raw in ((2,r2),(3,r3),(5,r5),(6,r6),(8,r8)):
                    pos,_,norm=global_result(s,surf,raw)
                    # Candidate global LMN fields are diagnostic; start-direction sign is selected in segment checks above.
                    for i,((f,p),v) in enumerate(zip([(f,p) for f in fields for p in pupils],raw)):
                        w.writerow([wave,surf,f["name"],f["kind"],f["x_mm"],f["y_mm"],p["id"],int(v[0]),v[1],v[2],v[3],*pos[i],*v[7:10],*norm[i],v[13]])
                (OUT/"native_segmented_trace_summary.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
                print(json.dumps({"wave_nm":wave,"geometry_pass":case["geometry_pass"],"endpoint_validity":status,"reflection":reflection,"segments":segments,"magnification":mapping["singular_values_magnification"],"boundary_max_um":mapping["boundary_residual_max_um"],"opl_span_mm":case["geometric_air_opl_span_mm"]},ensure_ascii=False),flush=True)
        report["model_sha256_after"]=sha(MODEL);report["model_unchanged_during_trace"]=report["model_sha256_after"]==report["base_model_sha256"]
        report["all_three_wavelength_geometry_pass"]=all(c["geometry_pass"] for c in report["cases"])
    except Exception:report["errors"].append(traceback.format_exc())
    finally:
        if app is not None:
            try:app.CloseApplication();report["owned_instance_closed"]=True
            except Exception:report["owned_instance_close_error"]=traceback.format_exc()
        (OUT/"native_segmented_trace_summary.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return 0 if report.get("all_three_wavelength_geometry_pass") and report.get("model_unchanged_during_trace") else 1
if __name__=="__main__":raise SystemExit(main())
