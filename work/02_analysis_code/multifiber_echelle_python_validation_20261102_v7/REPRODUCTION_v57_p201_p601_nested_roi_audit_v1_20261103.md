# Reproduction: v57 p201/p601 nested ROI audit v1

Purpose: verify whether the 201×201 pixel intensity map is the exact shared-index subarray of the 601×601 map for the same v57 source key, and quantify the fraction of the larger map outside the smaller ROI. This is a single source-node numerical diagnostic, not an instrument LSF/FWHM acceptance.

## Run

From repository root:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p201_p601_nested_roi_v1.py
```

Environment: project Python with NumPy; no new packages installed. The script uses float64 stored pixel maps and exact integer global pixel indices; it does not rerun ray tracing or mutate input data.

## Inputs

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p201_nr64_np128_v1_f5_365p5nm_m61/node_01.npz`, SHA256 `939009231FF80BDD8364EA663E8E8EDD8F9F7D72D82E968E1EAE7ABB40CBB726`.
- Matching metadata `.../node_01.json`, SHA256 `7367C95E66021FA464B070C05836ADA73D6AF826786DEEE85A91D27DAFB82C29`.
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p601_v4_f5_365p5nm_m61/node_01.npz`, SHA256 `075EA90B7D10983B1157B1D55970E493334BF463384A5D46A895E2C02F5531E8`.
- Matching metadata `.../node_01.json`, SHA256 `F8A56CC2BC8DBB55626CA4E1507C69864100A2AA0BBE2EFFD29821AEED524E5C`.

Physical input hashes match for source table, wavefront model, ZMX, and Numba kernel. Orchestrator hashes differ; this audit compares the saved same-key maps and does not claim byte-identical orchestration.

## Output and result

Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_p201_p601_nested_roi_audit_v1/result.json`, SHA256 `E596FDAA2BFEF26F3AB5F6EFAA916F8DF53C2D2118F84CC413CD8F04ADD3C438`.

The p201 map is bitwise identical to the shared-index 201×201 crop of p601 (max absolute/relative difference 0). The p201 total map sum is 0.11199698599566006 of the p601 601×601 sum; thus about 88.8003% of the p601 map energy lies outside the p201 subarray. Perimeter fractions are 1.96569% for p201 and 0.67143% for p601.

## Interpretation limits

This verifies nested ROI bookkeeping and confirms that p201 is severely truncated relative to p601 for this one source node. The p601 perimeter fraction is below 1% for this node only; p601 still has nonzero perimeter energy. It does not establish full 37-node convergence, a frozen W90 extraction width, pixel/pupil convergence, or instrument FWHM. Continue to inspect complete-node and full-core ROI/pupil convergence before any acceptance claim.
