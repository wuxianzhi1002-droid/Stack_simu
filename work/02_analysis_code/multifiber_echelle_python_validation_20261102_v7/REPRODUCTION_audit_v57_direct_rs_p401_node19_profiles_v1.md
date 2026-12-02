# v57 direct-RS node19 profile audit v1

## Run
`python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_direct_rs_p401_node19_profiles_v1.py`

## Environment and method
Uses the existing Python environment with NumPy. The script reads, but never changes, the two saved `result.json` files for f5 / 365.5 nm / m61 / source node19 at propagation pupil grids 64x128 and 128x256. It recomputes nearest half-height crossings from each saved profile using the correct falling-edge denominator `y[i]-y[i+1]`, reports every crossing, peak location, pixel-map sum, ROI edge fraction, and input SHA256. It writes a compact audit JSON to a new output directory.

## Inputs and result
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_direct_tilted_RS_single_node_convergence_v1/f5_365.5nm_m61_nr64_np128_p401_s3_nodes19/result.json` SHA256 `85842CBBE096E87DEFB94E1F4605E4D87F78A291D7362301B49DCB6DC6B2321C`
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_direct_tilted_RS_single_node_convergence_v1/f5_365.5nm_m61_nr128_np256_p401_s3_nodes19/result.json` SHA256 `7C4FFF20941CB6463AC91DC54AD982830FC3D36F02A464C6B83148116EA2464A`
- Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_direct_rs_p401_node19_profile_audit_v1/result.json`

## Status and limits
Completed as L1 post-processing audit. Both outputs are one selected core node, not full-core results. Corrected widths are about 3601.032 and 3588.880 um, but their half-height crossings are near the +/-1804.5 um ROI boundaries. The peak shifts by -1269 um and integrated pixel-map sum changes by -74.93%. Treat this as ROI-limited/nonconverged diagnostic, not instrument FWHM or pupil convergence. Original results remain unchanged.
