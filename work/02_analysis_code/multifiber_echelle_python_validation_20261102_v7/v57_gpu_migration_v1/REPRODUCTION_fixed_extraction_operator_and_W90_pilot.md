# Fixed extraction operator and calibrated-center W90 pilot reproduction

## Scope and status

This record covers the engineering-rule operator manifest, response registration, independent CPU post-processing of an already-existing calibrated-center p101 response, the resumable branch-stream analyzer, and the right half-height crossing audit. It did not generate a new optical response. It is a local CPU post-processing workflow. The p101 result is **L1 method execution only**; it does not establish ROI convergence, full-band coverage, or the 0.020 nm resolution requirement. p601 remains unsynchronized/unverified and no SSH was attempted in this continuation.

## Environment and inputs

- Repository root: `D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu`
- Python: project Anaconda `D:\Users\wuxianzhi\anaconda3\python.exe`; NumPy required by the analyzer. No random numbers are used.
- Operator manifest: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json`, SHA-256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`.
- Pilot response registration: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/w90_pilot_calibrated_center_v1/registered_response_manifest.jsonl`, SHA-256 `AF35AC3AC44F4D2B909E527051AF205F4676224A76D955C86F7FB69C7A3893DF`.
- Source 2D response: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v1/f5_400nm_m56_nr64_np128_p101_s3/result.json`, SHA-256 `E8984176D33E2B90F5BA17B099BDB8218A375145E8C4CF48CACFB3FE3D927A53`, 37/37 core nodes, ROI 101×101, 9 µm pixels.
- This is one f5/order56/400 nm calibration anchor. Four additional calibration rows for this branch are absent; no `W_branch` is frozen. The following W90/FWHM numbers are a recalculation of this existing crop, not new response data or a branch/full-band validation.

## Code versions

All paths below are repository-relative.

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/build_fixed_extraction_operator_manifest_v1.py` — SHA-256 `7A14A15F9F70B70A66F81BB1B6CC601D684264CFF4A677387067C992C51C5C7C`.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/register_fixed_extraction_response_v1.py` — SHA-256 `AD8A2A3DA627DCECC6775CCD0F9A05C5D92C7843FE9BCDE9FCF61646B2191277`.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/analyze_fixed_extraction_batch_v1.py` — SHA-256 `4D208A600249CC439C5A0C58FBB7F4ED853D0742BAEDC76139AB14193973AD0A`; retained as historical non-streaming version.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/analyze_fixed_extraction_batch_v2_stream.py` — SHA-256 `FC51A57870B2A6674ED6FEF363EB50185F5D2A00CB3430D1C508140E8366016D`; imports the v1 numerical primitives, loads one response map at a time, writes per-(fiber,order) output and hash-bound checkpoint, and supports verified `--resume`.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fwhm_crossing_sign_v1.py` — SHA-256 `B467C9408A2BB3EEA2E565F41AE9129A1A77793DAC61E282BF8DD72003261181`.

## Reproduction commands

Run from the repository root in PowerShell:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/analyze_fixed_extraction_batch_v2_stream.py `
  --operator-manifest work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json `
  --response-manifest work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/w90_pilot_calibrated_center_v1/registered_response_manifest.jsonl `
  --output-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/w90_pilot_calibrated_center_v3_stream
```

For a later interrupted, hash-matching run, add `--resume`. The analyzer refuses an existing branch without that flag and refuses incomplete/tampered branch files or changed manifest hashes. Do not rerun into this completed pilot output directory. Use a new output directory for changed inputs.

The operator manifest and response registration builder are provenance utilities; the saved response registration and operator manifest were the actual inputs used for this pilot. The independent FWHM audit was run with:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fwhm_crossing_sign_v1.py
```

## Recomputed post-processing output and interpretation

- Stream output summary: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/w90_pilot_calibrated_center_v3_stream/summary.json`, SHA-256 `5F3002575C102B588AB43CE8F943FB7C9EF7BF99A4955B1937CB532297CBF7F4`.
- Branch records: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/w90_pilot_calibrated_center_v3_stream/f5_m56/response_records.jsonl`, SHA-256 `E49CB3B332DE0B420F9673990626D5F61DADE65FECC4CA072794969DF34BD44F`.
- Branch checkpoint: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/w90_pilot_calibrated_center_v3_stream/f5_m56/checkpoint.json`, SHA-256 `5515C8927F6DC5E48250048D8FA4173D23DC81BB550F7FCE709E3DF63D19EE33`.
- For the p101 crop, calculated W90 is `811.4871626830443 µm`, and EE90 at that width is `0.9000000000000627` **of the power captured inside the finite 101×101 pixel map**. This is not 90% of the full propagated response. The p101 perimeter-pixel share is `0.037654886658876924`; it does not bound power outside the ROI.
- Pixel-center inclusion gives `819.99222086498 µm`, a `8.505058181935738 µm` difference from fractional-area overlap; this is a pixel-boundary model sensitivity, not an error bound.
- The centerline offset sensitivity at ±`0.26824676263790076 µm` changed W90 to `811.4856748042243` / `811.4879208672573 µm`. The scalar holdout residual is not a certified centerline error bound.
- The fixed-strip candidate FWHM is `0.007133440057169042 nm`, but the branch has only one of five calibration rows, so the output explicitly has `branch_incomplete_no_frozen_W`; this number is not accepted as resolution evidence.
- The output status is `PILOT_ONLY`. A sibling-owned partial common-node pixel audit (nodes 1–30) found p101 exactly equals the central 101² block of p201; p101 contains 25.3068% of finite p201-map power. This shows ROI truncation for the partial-node subset but not full-core W90 convergence. No complete full-core ROI-growth comparison for the same f5/400 nm/m56 anchor is yet available. An independent p201 response is still running at last read-only check (36/37 nodes, 18:07 local on 2026-11-03); there is no matching p401 response locally.

## FWHM crossing correction

The saved CPU v1/v2 and fullcore v6/GPU v7 result generators used an incorrect right-crossing interpolation denominator `(y[r+1]-y[r])`. The correct descending-crossing formula is `x_R=x[r]+(y[r]-h)*(x[r+1]-x[r])/(y[r]-y[r+1])`. The audit output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/fwhm_crossing_sign_audit_v1/result.json` has SHA-256 `98F416066444547A4D4E5E4302FC04616F322E81CD029153845D3A28F52D7B89`. It recomputed original saved 365.5 nm square-ROI profiles: p101 0.1664107877 nm, p201 0.3317128877 nm, p401 CPU/GPU 0.6619364346 nm. These are ROI-projection diagnostics, not fixed-strip acceptance; p401 correction is 0.002590944 nm. Old stored FWHM values must not be used for decisions. The independent analyzer uses the corrected descending crossing, but still only outputs a local linear dispersion conversion pending full-band map validation.

## Nested-ROI comparison tool prepared

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/compare_nested_roi_w90_v1.py` — SHA-256 `4AF0C98FDB0070D53D5E9EB0EE8503F052D7F60174C11E50FC22E1C86F22ED19`; source compiles successfully. It requires identical fiber/order/wavelength and identical model-input hashes, consumes maps with independent PCHIP centerline metadata, and reports each crop's W90 relative to its own captured power, captured power vs largest ROI, perimeter share, and common-pixel map discrepancy. It labels its output `ROI_GROWTH_DIAGNOSTIC_NOT_CONVERGENCE`; it was run on the now-complete p101/p201 maps. No matching p401 exists.

Actual completed comparison command from repository root:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/compare_nested_roi_w90_v1.py `
  --results work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v1/f5_400nm_m56_nr64_np128_p101_s3/result.json `
           work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3/result.json `
  --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/w90_roi_growth_f5_400nm_m56_p101_p201_v1/result.json
```

The comparison result SHA-256 is `BC3655FF3C9C17022DDBFD3D7B58A431ED9C51AE8591FC6C4ECD4B456D18EB1F`. The selected largest finite ROI remains a truncated reference.

## GPU model reuse boundary

- Historical same-host p401 CPU/GPU closure used a different anchor, f5/365.5 nm/m61, propagation pupil 32×64, 401×401 ROI, GL3. CPU/GPU result SHA-256 `9A6CF791461A2855B5B21736B4C488A55DAA8B89252224012E6A06E8C3ECADFB` / `597FCC30D34FFC9E2036E261E81A78E122AA3EF08FD3A5061A92B50109CF6547`; weighted pixel-peak relative error `5.37e-10`, profile error `3.58e-11`. Measured elapsed times were 14,290.87 s CPU and 301.91 s GPU (~47.3×). The stored FWHM closure is excluded because the compared historical runner used the wrong descending right-crossing denominator.
- The GPU direct-RS kernel uses float64/complex128 with query/pupil tiling and a 524,288-pair cap. The backend runner's fit-node code, ray/pupil model, pixel-center/area integration, and GL3 are statically identical to CPU v2; only the propagation summation backend and anchor constants differ. Existing script hardcodes 365.5 nm/m61 and a legacy output path, so it cannot be directly used for 400nm/m56 acceptance. An isolated parameterized f5/400nm/m56/p401 runner and same-anchor comparator are prepared and bound to operator manifest SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`; neither has run. Current remote storage remains unknown because key authentication failed before a remote command.
- p201 retained 37 compressed node maps total 11,387,427 bytes (~307,768 bytes/node), and its JSON checkpoint is 27,394,234 bytes. Linear estimate for 1,519 calibration rows is ~17.3GB in per-node NPZ maps alone, before checkpoint, holdouts, or p401 refinements. Earlier remote free space was 3.9GB, so storage must be confirmed/expanded or a safe streaming archive scheme designed before production.

## Remaining work

1. Obtain p401 or larger same-anchor f5/400nm/m56 full-core maps; the isolated parameterized CPU/GPU runner and comparator are now prepared, but host public-key authentication is blocked. First perform a one-node same-platform CPU/GPU closure, then all 37 nodes if closure and current persistent storage checks pass.
2. Compare nested raw maps, calibrated-center EE90/W90, ROI-edge share and an explicit outside-loss bound across p101/p201/p401+; p101/p201 crop-relative W90 alone cannot certify convergence.
3. Execute the complete 1,519 calibration response rows and 794 holdouts by streamed, hash-bound branch shards; use calibration only to freeze `W_branch=max_i W90_i`, never holdouts.
4. Correct or independently reprocess outputs from any source runner using the wrong FWHM crossing formula; then establish full-band wavelength mapping, extraction, convergence and final coverage/resolution bounds. Until then the overall task remains incomplete.
