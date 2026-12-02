"""Finalize the already-computed synthetic closure archive without rerunning it."""
import csv, datetime, hashlib, importlib.metadata, json, platform, sys
from pathlib import Path
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
TAG="phys_v2step002g64"
XTAG=TAG+"_geometryonly_finalv12"
WIKI=ROOT/"wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106"

def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()
def record(path, root=ROOT):
    p=Path(path)
    return {"path":p.resolve().relative_to(root.resolve()).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)}
def readj(name): return json.loads((OUT/name).read_text(encoding="utf-8"))
def main():
    # Check frozen inputs against the hashes captured by the native anchor generation.
    anchor=readj("native_anchor_summary.json")
    upstream=anchor["input_camera_hashes"]
    camera=ROOT/"work/01_simulation_models/optiland_paper_camera_20261106_v1"
    for name,digest in upstream.items():
        actual=sha(camera/name)
        if actual!=digest: raise RuntimeError(f"Frozen camera input hash mismatch: {name}")
    anchor_files=[]
    for order in range(44,132):
        q=OUT/"native_anchors"/f"order_{order:03d}_anchors.npz"
        anchor_files.append(record(q))
    if len(anchor_files)!=88: raise RuntimeError("Expected 88 native order-anchor files")
    anchor_manifest={"task_id":"TASK_OPTILAND_SPECTRUM_CLOSED_LOOP_20261106_01","status":"ANCHOR_FILE_HASHES_RECORDED","count":len(anchor_files),"files":anchor_files}
    (OUT/"native_anchor_manifest.json").write_text(json.dumps(anchor_manifest,indent=2),encoding="utf-8")

    val=readj(f"validation_spectrum_{XTAG}.json")
    ext=readj(f"extraction_summary_{XTAG}.json")
    energy=readj(f"ccd_energy_budget_{TAG}.json")
    fit=readj("wavelength_fit_summary.json")
    owner=readj("extraction_ownership_phys_v2step001_geometryonly.json")
    linear=readj("extractor_linearity_final.json")
    if val["status"]!="PASS_L2_SYNTHETIC_SPECTRAL_CLOSURE" or val["valid_bins"]!=40000:
        raise RuntimeError("Final stored validator is not the expected PASS artifact")
    if val["continuum_bins"]!=39234 or val["feature_bins_excluded"]!=746:
        raise RuntimeError("Continuum feature-overlap mask differs from independently reviewed final convention")
    features=val["feature_metrics"]
    isolated=[q for q in features if q["kind"]=="isolated"]
    boundary=[q for q in features if q["kind"]=="FSR_boundary"]
    doublets=[q for q in features if q["kind"]=="doublet"]
    conv=[]
    for tag,step,gauss in [("phys_v2step001_geometryonly_finalv4",.01,32),("phys_v2step002_geometryonly_finalv4",.005,32),(XTAG,.005,64)]:
        q=readj(f"validation_spectrum_{tag}.json")
        iso=[x for x in q["feature_metrics"] if x["kind"]=="isolated"]
        conv.append({"tag":tag,"continuum_step_nm":step,"line_gauss_order":gauss,"valid_bins":q["valid_bins"],"relative_total_power_error":q["relative_total_power_error"],"continuum_relative_error_rms":q["continuum_relative_error_rms"],"max_isolated_line_area_error_fraction":max(abs(x["relative_area_error"]) for x in iso)})
    conv.append({"tag":"phys_v2step005_geometryonly_v5_coarse_rejected","continuum_step_nm":.05,"line_gauss_order":32,"valid_bins":35243,"invalid_bins":4757,"status":"REJECTED_FLAT_RESPONSE_HOLES","evidence":"flat-response coverage audit saved in extraction_summary_phys_v2step005_geometryonly_v5.json; no final validator JSON was emitted for this rejected coarse diagnostic."})
    summary={
      "task_id":"TASK_OPTILAND_SPECTRUM_CLOSED_LOOP_20261106_01","status":val["status"],
      "validation_level":"L2 synthetic radiometric/spectral closure; not hardware or wave-optics qualification",
      "final_frame_tag":TAG,"final_extraction_tag":XTAG,
      "coverage":{"lambda_nm":[200.0,600.0],"bin_width_nm":.01,"total_bins":40000,"valid_bins":val["valid_bins"],"invalid_bins":40000-val["valid_bins"]},
      "input_truth":{"total_power_W":energy["input_W"],"line_count":energy["line_count"],"assigned_orders":"44–131, exactly once using half-open FSR routing"},
      "ccd":{"pixels":2048*2048,"nonzero_pixels":int((__import__('numpy').load(OUT/f"science_ccd_frame_{TAG}.npz")["pixel_power_W"]>0).sum()),"science_power_W":energy["science_deposited_W"],"science_expected_electrons":energy["expected_science_electrons_total"],"flat_expected_electrons":energy["expected_flat_electrons_total"],"relative_energy_residual_W":energy["relative_energy_residual_W"],"flat_relative_energy_residual_W":energy["flat_relative_energy_residual_W"]},
      "calibration":{"orders":fit["orders"],"polynomial_degree":fit["degree"],"heldout_worst_lambda_rms_nm":fit["worst_lambda_rms_nm"],"heldout_worst_abs_lambda_error_nm":fit["worst_lambda_max_abs_nm"],"native_interpolation_max_error_px":anchor["max_final_interpolation_validation_error_px"]},
      "ownership":{"geometry_owned_pixels":owner["geometry_owned_pixels"],"active_signal_pixels_without_owner":owner["active_signal_pixels_without_owner"],"geometry_ambiguous_margin_pixels":owner["ambiguous_pixel_count"],"unique_order_owner_per_pixel":True},
      "extraction":{"unique_pixel_bin_entries":ext["transfer"]["transfer_nonzeros"],"max_local_bin_span":ext["transfer"]["max_local_bin_span"],"science_rebinned_e":ext["science_rebinned_inrange_e"],"underflow_e":ext["science_underflow_e"],"overflow_e":ext["science_overflow_e"],"recovered_input_equivalent_total_power_W":val["recovered_input_equivalent_total_power_W"],"relative_total_power_error":val["relative_total_power_error"],"continuum_relative_error_rms":val["continuum_relative_error_rms"],"continuum_bins":val["continuum_bins"],"feature_bins_excluded":val["feature_bins_excluded"],"feature_mask":"Exclude a bin if it has positive overlap with a feature window; same conservative rule as independent diagnostic review.","max_isolated_line_area_error_fraction":max(abs(x["relative_area_error"]) for x in isolated),"max_boundary_line_area_error_fraction":max(abs(x["relative_area_error"]) for x in boundary),"max_isolated_centroid_abs_error_nm":max(abs(x["centroid_error_nm"]) for x in isolated),"doublet_feature_metrics":doublets,"gates":val["gates"]},
      "uncertainty":{"method":ext["uncertainty_method"],"noisy_frame_generated":False,"adjacent_bin_covariance_tracked":False},
      "spectral_sampling_refinement":conv,
      "scope_limits":["Synthetic smooth eta and QE; not measured calibration data.","Geometric sequential ray footprint with documented slit/pupil quadrature and pixel integration; no Huygens/FFT wave PSF.","Ideal single-route FSR allocation; physical order leakage, efficiency and inter-order crosstalk were not qualified.","The 0.04 nm synthetic doublet appears as one peak; no 0.04 nm resolution pass is claimed.","Synthetic output is not a camera measurement.","No slit/pupil quadrature convergence claim beyond the saved 7x7 slit by 4x24 pupil sampling."],
      "linearity_check":linear,
      "continuum_mask_reconciliation":{"final_validator_bins":39234,"independent_diagnostic_bins":39234,"feature_bins_excluded":746,"earlier_plot_helper_bin_center_count":39250,"authoritative_rule":"positive bin/window overlap excludes bin","difference_explained":"Earlier plot-helper count used bin-center masking; it is not the final statistic."}
    }
    (OUT/"final_summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    code_names=["generate_native_anchors.py","pixel_area_rectification.py","run_calibration_ccd_v2.py","prepare_extraction_calibration_v2.py","extract_spectrum_v7.py","run_extraction_stage_v12.py","validate_recovered_spectrum.py","validate_extractor_linearity_v2.py","make_closed_loop_figures.py","finalize_manifest.py"]
    local_input_names=[
      "calibration_centroids_raw.csv","interpolation_heldout.csv","input_spectrum_phys_v2step002g64.csv","truth_lines_phys_v2step002g64.csv","wavelength_fit_summary.json","native_anchor_summary.json",
      "science_ccd_frame_phys_v2step001.npz","flat_ccd_frame_phys_v2step001.npz"]
    input_names=[
      "work/01_simulation_models/optiland_paper_camera_20261106_v1/manifest.json","work/01_simulation_models/optiland_paper_camera_20261106_v1/build_camera_model.py","work/01_simulation_models/optiland_paper_camera_20261106_v1/optical_geometry.json","work/01_simulation_models/optiland_paper_camera_20261106_v1/raw_native_face_traces_v2.npz","work/01_simulation_models/optiland_paper_camera_20261106_v1/line_profile_dense_44_588nm.npz",
      "work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/order_intervals_v3.csv",
      "wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106/HANDOFF.md","wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106/INDEPENDENT_TRUTH_BUDGET_v1.md","wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106/INDEPENDENT_DIAGNOSTICS_REVIEW_v1.md","wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106/INDEPENDENT_SPECTRUM_REVIEW_v3.md",
      "wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106/INDEPENDENT_SPECTRAL_REFINEMENT_v1.md"]
    output_names=[
      f"science_ccd_frame_{TAG}.npz",f"flat_ccd_frame_{TAG}.npz",f"ccd_energy_budget_{TAG}.json",f"ccd_order_budget_{TAG}.csv",
      "wavelength_solution.json","wavelength_heldout_validation.csv","wavelength_fit_summary.json",
      "validation_spectrum_phys_v2step001_geometryonly_finalv4.json","validation_spectrum_phys_v2step002_geometryonly_finalv4.json","extraction_summary_phys_v2step005_geometryonly_v5.json",
      "extraction_calibration_phys_v2step001_geometryonly.npz","extraction_ownership_phys_v2step001_geometryonly.json",
      f"pixel_bin_transfer_{XTAG}.npz",f"flat_response_{XTAG}.csv",f"recovered_spectrum_{XTAG}.csv",f"recovered_order_contributions_{XTAG}.npz",f"extraction_summary_{XTAG}.json",f"feature_metrics_{XTAG}.csv",f"validation_spectrum_{XTAG}.json","extractor_linearity_final.json",
      f"ccd_intensity_{XTAG}.png",f"spectrum_fullband_{XTAG}.png",f"spectral_features_{XTAG}.png",f"raw_vs_2d_line_{XTAG}.png",f"ccd_tilted_line_map_{XTAG}.png",f"closed_loop_diagnostics_{XTAG}.html",
      f"raw_axis_vs_2d_metrics_{XTAG}.json",f"raw_axis_vs_2d_profile_{XTAG}.csv",f"continuum_metrics_by_order_{XTAG}.csv",f"continuum_metrics_by_order_{XTAG}.json",f"doublet_peak_valley_{XTAG}.csv",
      "render_phys_v2step002g64_stdout.log","extraction_final_v12_stdout.log","validation_final_v12_stdout.log","extractor_linearity_final_stdout.log",
      "final_config.json","REPRODUCE_FINAL.md","native_anchor_manifest.json","final_summary.json"]
    codes=[record(OUT/n) for n in code_names]
    inputs=[record(OUT/n) for n in local_input_names]+[record(ROOT/n) for n in input_names]
    outputs=[record(OUT/n) for n in output_names]
    manifest={"task_id":summary["task_id"],"status":summary["status"],"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"manifest_note":"This manifest intentionally does not hash itself; anchor file hashes are enumerated in native_anchor_manifest.json.","environment":{"python":platform.python_version(),"optiland_distribution":importlib.metadata.version("optiland"),"numpy":importlib.metadata.version("numpy"),"scipy":importlib.metadata.version("scipy"),"matplotlib":importlib.metadata.version("matplotlib"),"plotly":importlib.metadata.version("plotly")},"code":codes,"inputs":inputs,"outputs":outputs,"anchor_manifest_path":"work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/native_anchor_manifest.json","summary_path":"work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/final_summary.json"}
    (OUT/"final_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    # Re-read every recorded entry for a close-out integrity check.
    for section in ("code","inputs","outputs"):
        for ent in manifest[section]:
            p=ROOT/Path(ent["path"])
            if p.stat().st_size!=ent["bytes"] or sha(p)!=ent["sha256"]: raise RuntimeError(f"Manifest verification failed: {ent['path']}")
    print(json.dumps({"status":summary["status"],"code_files":len(codes),"input_files":len(inputs),"output_files":len(outputs),"native_anchor_files":len(anchor_files),"continuum_bins":val["continuum_bins"],"manifest_sha256":sha(OUT/"final_manifest.json")},indent=2))
if __name__=="__main__": main()
