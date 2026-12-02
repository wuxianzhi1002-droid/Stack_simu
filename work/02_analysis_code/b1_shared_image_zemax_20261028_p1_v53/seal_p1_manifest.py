"""Create the explicit-file SHA256 delivery manifest for B1 P1 v44-v53."""
from __future__ import annotations
import hashlib,json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v53/delivery_manifest.json"
FILES={
"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v36/b1_shared_image_nominal_two_oap_v36.zmx":"Frozen input model to v44 builder",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v36/model_build_report.json":"Frozen input model build record",
"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v13/trace_shared_image.py":"ZOS-API helper imported by P1 scripts",
"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v41/sweep_m2_curvature_sign_native.py":"Preserved first sign-sweep attempt; interpreter failure evidence",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v41/image_distance_sweep.json":"Preserved v41 failure report; no optical calculation",
"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v42/sweep_m2_curvature_sign_native.py":"Native four-sign coarse sweep code",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v42/image_distance_sweep.json":"Native four-sign coarse sweep JSON",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v42/image_distance_sweep.csv":"Native four-sign coarse sweep table",
"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v43/sweep_m2_focus_refine_native.py":"Native negative-curvature focus refinement code",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v43/image_distance_sweep.json":"Native focus refinement JSON",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v43/image_distance_sweep.csv":"Native focus refinement table",
"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v44/build_converging_m2_fixed_image_model.py":"Native v44 model builder",
"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v44/b1_shared_image_nominal_two_oap_v44.zmx":"Final native candidate model",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v44/model_build_report.json":"Native model save/reopen/readback report",
"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v45/trace_v44_three_wavelength_full_field.py":"Native 200/400/600 nm 110-field ray tracing code",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v45/native_segmented_ray_data.csv":"All native endpoint intersections, ray directions, normals and OPL-related outputs",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v45/native_segmented_trace_summary.json":"Native ray validity, reflection, path and map summary; contains one superseded ROI-size convenience field",
"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v46/export_v44_native_layout.py":"OpticStudio-native layout export code",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v46/native_layout_report.json":"Native layout export and model-signature report",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v46/v44_native_layout_YZ.png":"Native OpticStudio YZ layout at 400 nm",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v46/v44_native_layout_Isometric.png":"Native OpticStudio isometric layout at 400 nm",
"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v47/derive_aperture_na_metrics.py":"Preserved failed postprocessor attempt",
"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v48/derive_aperture_na_metrics.py":"Preserved failed postprocessor attempt",
"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v49/derive_aperture_na_metrics.py":"Preserved failed postprocessor attempt",
"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v50/derive_aperture_na_metrics.py":"Preserved superseded postprocessor; wrong intermediate-frame NA and ROI units",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v50/p1_derived_metrics.json":"Preserved but non-authoritative derived report",
"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v51/derive_aperture_na_metrics.py":"Postprocessor reading the saved object pupil directions",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v51/p1_derived_metrics.json":"Superseded derived report; source convenience ROI size still had unit error",
"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v52/derive_aperture_na_metrics.py":"Postprocessor correcting projected ROI units",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v52/p1_derived_metrics.json":"Corrected ROI-unit result; record-count label superseded in v53",
"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v53/derive_aperture_na_metrics.py":"Final read-only postprocessor for NA, aperture, mapping and spacing",
"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v53/seal_p1_manifest.py":"Manifest generation source",
"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v53/REPRODUCTION.md":"Local environment and reproduction instructions",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v53/p1_derived_metrics.json":"Final corrected P1 metrics",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v53/image_side_na_by_field.csv":"Per-field sampled image-side angular cone table",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v53/P1_RESULT_README.md":"P1 results and limits",
"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v53/diagnostic_failures.md":"Retained interface and post-processing failures"}

def sha(path:Path)->str:return hashlib.sha256(path.read_bytes()).hexdigest()

def main()->int:
    entries=[];missing=[]
    for rel,role in FILES.items():
        path=ROOT/Path(rel)
        if not path.is_file():missing.append(rel);continue
        entries.append({"path":rel,"role":role,"size_bytes":path.stat().st_size,"sha256":sha(path)})
    manifest={"task_id":"TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01","phase":"P1","delivery_version":"v53 metrics + v44 model/v45 trace/v46 layout",
        "scope":"Local native sequential geometric-optics verification only; not PSF/POP, full spectrum, inverse modeling, or real assembly qualification",
        "manifest_self_hash":"not included; compute externally after writing if required","file_count":len(entries),"missing_files":missing,"files":entries}
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return 0 if not missing else 1

if __name__=="__main__":raise SystemExit(main())
