"""Derive bounded geometric P1 metrics from saved native OpticStudio traces."""
from __future__ import annotations
import csv,hashlib,json,math
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
MODEL=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v44/b1_shared_image_nominal_two_oap_v44.zmx"
BUILD=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v44/model_build_report.json"
TRACE_DIR=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v45"
TRACE=TRACE_DIR/"native_segmented_trace_summary.json"
RAYS=TRACE_DIR/"native_segmented_ray_data.csv"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v53"

def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()

def main()->int:
    OUT.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()):raise RuntimeError("v47 output exists; preserve and increment")
    for p in (MODEL,BUILD,TRACE,RAYS):
        if not p.is_file():raise FileNotFoundError(p)
    build=json.loads(BUILD.read_text(encoding="utf-8"));trace=json.loads(TRACE.read_text(encoding="utf-8"))
    expected=build["model_sha256"]
    if sha(MODEL)!=expected or trace.get("base_model_sha256")!=expected:
        raise RuntimeError("Model identity does not match both native build and trace records")
    rows=[]
    with RAYS.open(encoding="utf-8",newline="") as f:rows=list(csv.DictReader(f))
    surfaces={int(x["surface_index"]):x for x in build["surface_readback"]}
    cases=[];field_metrics=[]
    with RAYS.open(encoding="utf-8",newline="") as f:
        ray_rows=list(csv.DictReader(f))
    for case in trace["cases"]:
        wave=float(case["wavelength_nm"]);wave_rows=[r for r in ray_rows if float(r["wave_nm"])==wave]
        field_angles=[];mirror_rows=[]
        for surf,label in ((3,"M1"),(6,"M2")):
            sr=surfaces[surf];R=np.asarray(sr["global_rotation"],float);o=np.asarray(sr["global_vertex_mm"],float)
            rr=[r for r in wave_rows if int(r["segment_end"])==surf]
            xyz=np.asarray([[float(r[k]) for k in ("global_x_mm","global_y_mm","global_z_mm")] for r in rr])
            local=(xyz-o)@R
            radial=np.linalg.norm(local[:,:2],axis=1)
            semi=float(sr["semi_diameter_mm"])
            vig=np.asarray([float(r["vignette"]) for r in rr],float)
            mirror_rows.append({"mirror":label,"semi_diameter_mm":semi,"ray_count":len(rr),
                "max_hit_radius_mm":float(radial.max()),"max_hit_radius_um":float(radial.max()*1000),
                "minimum_radial_margin_mm":float(semi-radial.max()),"all_hits_inside_nominal_clear_aperture":bool(radial.max()<=semi+1e-9),
                "vignetted_count":int(np.count_nonzero(vig))})
        Rimg=np.asarray(case["fixed_image_rotation"],float)
        ir=[r for r in wave_rows if int(r["segment_end"])==8]
        dloc=np.asarray([[float(r[k]) for k in ("raw_l","raw_m","raw_n")] for r in ir])
        dglobal=dloc@Rimg.T;dglobal/=np.linalg.norm(dglobal,axis=1)[:,None]
        by_field={}
        for r,d in zip(ir,dglobal):by_field.setdefault(r["field"],{})[int(r["pupil_id"])]=d
        for name,pupilmap in by_field.items():
            if 0 not in pupilmap or len(pupilmap)!=9:continue
            chief=pupilmap[0];angles=[]
            for k in range(1,9):angles.append(float(np.arccos(np.clip(np.dot(chief,pupilmap[k]),-1,1))))
            metric={"wavelength_nm":wave,"field":name,"pupil_ray_count":9,"chief_global_direction":chief.tolist(),
                "max_sampled_half_angle_deg":float(np.degrees(max(angles))),"max_sampled_sin_angle_na":float(np.sin(max(angles))),
                "rms_sampled_angle_deg":float(np.degrees(np.sqrt(np.mean(np.square(angles)))))}
            field_angles.append(metric);field_metrics.append(metric)
        chief_na=max(x["max_sampled_sin_angle_na"] for x in field_angles)
        # Use the saved object-plane pupil directions; intermediate surfaces may be rotated by coordinate breaks.
        pupil=np.asarray([[float(p["l"]),float(p["m"]) ] for p in trace["pupil_directions"]],float)
        input_na=float(np.max(np.linalg.norm(pupil,axis=1)))
        pairs=case["five_center_spacing_and_nominal_bare_clearance"]
        min_pair=min(pairs,key=lambda x:x["spacing_um"])
        M=np.asarray(case["singular_value_magnification"],float)
        all_valid=all(x["valid"]==x["total"] for x in case["endpoint_validity"])
        cases.append({"wavelength_nm":wave,"native_geometry_pass":case["geometry_pass"],
            "all_surface_rays_valid":all_valid,"reflection_checks":case["reflection_checks"],
            "forward_segments":case["segment_checks"],"magnification_singular_values":M.tolist(),
            "projected_200um_roi_axes_um_corrected":(M*200.0).tolist(),
            "projected_roi_units_note":"Dimensionless magnification multiplied by 200 um. The v45 trace-summary convenience field roi_200um_projected_axis_lengths_um used an erroneous x1000 conversion; all results here are recalculated from the native affine Jacobian.",
            "mapping_boundary_residual_max_um":case["mapping"]["boundary_residual_max_um"],
            "center_pair_distances_and_bare_clearances":pairs,"minimum_center_pair":min_pair,
            "mirror_clear_aperture_use":mirror_rows,"object_na_sampled_max":input_na,
            "image_side_sampled_na_max_across_fields":chief_na,
            "paraxial_na_obj_over_absM":float(input_na/np.mean(M)),
            "center_and_roi_center_spot_radii":[x for x in case["fixed_image_geometric_spot_radii"] if x["kind"]=="roi_center"],
            "geometric_air_opl_span_mm":case["geometric_air_opl_span_mm"],"field_angle_checks":field_angles})
    summary={"task_id":"TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01","phase":"P1","version":"v47",
        "purpose":"Post-process native ray arrays only; quantify mirror aperture footprint, sampled image-side angle/NA, ROI map and spacing without changing ray/model definitions",
        "model_path":str(MODEL),"model_sha256":sha(MODEL),"build_report_sha256":sha(BUILD),
        "native_trace_json_sha256":sha(TRACE),"native_ray_csv_sha256":sha(RAYS),"native_trace_version":trace["version"],
        "input_scope":{"native_endpoint_records":len(ray_rows),"unique_field_pupil_wavelength_ray_cases":trace["field_count"]*trace["pupil_count_per_field"]*len(trace["cases"]),
            "rays_per_wavelength":trace["field_count"]*trace["pupil_count_per_field"],"endpoints_per_ray":5,"wavelengths_nm":[c["wavelength_nm"] for c in trace["cases"]],
            "object_NA_nominal":0.0125,"pupil_samples_per_field":9,"field_samples":trace["field_count"],
            "model_type":"nominal ideal conic OAP sequential model; no vendor coating/mechanical data"},
        "global_geometry_pass":bool(trace.get("all_three_wavelength_geometry_pass")),"cases":cases,
        "interpretation_limits":["Geometric finite pupil sampling is not a PSF/POP or fiber-coupling result.",
            "Paraxial NA_obj/|M| is a first-order comparison; the sampled angular cone is finite-ray evidence.",
            "Nominal semi-diameters do not establish commercial mirror clear apertures or real mounting clearance.",
            "440-um cladding clearance is bare-fiber center-spacing geometry only; coating, ferrule, adhesive, holder and fanout remain unknown."]}
    (OUT/"p1_derived_metrics.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    with (OUT/"image_side_na_by_field.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(field_metrics[0]));w.writeheader();w.writerows(field_metrics)
    return 0 if summary["global_geometry_pass"] and all(all(m["all_hits_inside_nominal_clear_aperture"] and m["vignetted_count"]==0 for m in c["mirror_clear_aperture_use"]) for c in cases) else 1

if __name__=="__main__":raise SystemExit(main())
