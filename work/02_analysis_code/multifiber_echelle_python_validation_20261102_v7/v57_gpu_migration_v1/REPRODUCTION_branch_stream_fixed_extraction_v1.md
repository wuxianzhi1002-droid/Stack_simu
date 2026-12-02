# v57 branch-streaming fixed-extraction consumer v1

## Scope and status

This version is a branch-serial post-processing consumer plus an in-memory map reduction API. It consumes the existing one-response full-core JSON map, reduces it to EE90/W90 and a compact 1D fixed-aperture profile, then releases that response before moving to the next row. It does **not** change or run the optical propagation model. `FullCoreMapAccumulator.add()` accepts one node map at a time and accumulates weighted noncoherent intensity in RAM; `finish()` returns the 37-node map plus deterministic per-node hashes. `reduce_pixel_map()` reduces that response map directly. These APIs are ready for producer integration, but the existing GPU/CPU propagation runner is not yet wired to them and still writes its original maps/checkpoints.

The CPU closure below is one calibration record for f5/order 56/400 nm at p201. The operator manifest expects five calibration records for this branch, so this is explicitly `PILOT_ONLY`; it does not freeze `W_branch`, evaluate holdouts, close ROI loss, or establish full-band FWHM/resolution acceptance.

## Files and hash bindings

- Consumer code: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_fixed_extraction_v1.py`
  - SHA-256: `7E2AAE7F616EB86EB2E8936C763BC2DC22B3621E7818A643603F9EC447254477`
- This reproduction note: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_branch_stream_fixed_extraction_v1.md`
- Operator manifest: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json`
  - SHA-256: `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`
- Response manifest: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_branch_streaming_cpu_reference_v1/response_manifest.jsonl`
  - SHA-256: `098829A185A3C4CBB7A8DB478BF32CF0CB8FD961A9C9145139B90A6DF17BBD8A`
- Input CPU response: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3/result.json`
  - SHA-256: `CD19DDE08BD17CD6324AF5D493CE1567ACF68D06C58861E250520638FBF2FCE1`
  - 37 sibling `node_*.npz` files are individually hashed into the output record; ordered node-hash-set SHA-256: `A79189BC26A3F6310395A052A982AF90355A50AD6FA3DD34E4ACDC105A7708BC`.
- Validated compact output directory: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_branch_streaming_cpu_reference_v1/consumer_v5/`
  - `summary.json` SHA-256: `4991E8D92997DFDB7E1190C140CB77A474A755EAFA3C7FAC5F79C65A1DDDB525`
  - `checkpoint.json` SHA-256: `E52AC467AF234491D719C9A0979F4280D1B5D3F6AC4EB8D927D69F482B79AC35`
  - Response record JSON SHA-256: `07F0CFDE90A7E3F4F2191C42B89FA1820E2E26E0CEF86DDB8242FC3301CB7CE3`
  - Compact profile NPZ SHA-256: `088A0225F0087B91CC1374C8F526D3AD31CEAABCFF046D2916B86A77564A95AE`
  - Total output size: 10,582 bytes. Input response JSON: 745,107 bytes. This compares compact post-processing output against one already materialized response file; it does not include the 37 source node files or prove full end-to-end storage savings.

## Environment and exact commands

- Local Windows PowerShell, Python 3.12.4, NumPy 1.26.4.
- No GPU computation was run for this closure.
- First run (fresh isolated output):

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_fixed_extraction_v1.py `
  --operator-manifest work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json `
  --response-manifest work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_branch_streaming_cpu_reference_v1/response_manifest.jsonl `
  --output-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_branch_streaming_cpu_reference_v1/consumer_v5 `
  --allow-incomplete-branch-pilot
```

- Resume verification (same bound inputs and code): repeat the command with `--resume` added. Both invocations completed with `PILOT_ONLY`, one processed response, and the same runner hash. Resume rechecks the result JSON SHA, all 37 source-node SHA values, compact profile SHA, and response-summary SHA before skipping work.
- Syntax check: `python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_fixed_extraction_v1.py`.

## CPU reference closure

The consumer's W90, EE90, profile bins, and profile values were compared with the pre-existing v1 extraction functions on the same response:

- W90 difference: `0.0 um`; W90 = `1629.994070430802 um`.
- EE90 difference: `0.0`; captured fraction = `0.9000000000002865`.
- Profile-bin maximum absolute difference: `0.0 um`.
- 1D profile maximum absolute difference: `0.0`.
- Corrected descending half-maximum crossing FWHM: `0.010508212562808997 nm`; independent recomputation from the saved profile gives the same value (difference `0.0 nm`).

Incremental full-core aggregation was also checked from the same 37 saved source-node maps via `FullCoreMapAccumulator`, one map at a time in RAM. Its weighted map differed from the old producer's map by maximum absolute `9.094947017729282e-13` (relative to peak `2.6463330327545665e-16`); W90 delta `0.0 um`, EE90 delta `1.1102230246251565e-16`, and fixed-profile maximum absolute delta `7.275957614183426e-12`. This is a CPU aggregation/API closure only: it read existing node NPZ inputs and did not rerun propagation. The complete audit is `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_branch_streaming_cpu_reference_v1/producer_cpu_aggregation_closure_v1/closure.json`, SHA-256 `3E579F0D02C95A9A79D28F220FEB3ED7AD51F50344BC8B1BB578040C2D1EF598`.

The old v1 analyzer's line 76 uses the right-crossing denominator `(y[r+1]-y[r])`, although the right crossing has `y[r] >= half_max > y[r+1]`; this reverses the sign and places the interpolated crossing at `10.8817528 um` in this profile. The corrected formula in the new consumer (line 48) uses `(y[r]-y[r+1])`, giving the crossing at `25.1182472 um`. For the same profile, old analyzer FWHM was `0.0073964481537288854 nm`, while the sign-corrected value is `0.010508212562808997 nm`. Do not use the old value for resolution decisions. The pixel profile itself is unchanged.

## Resume and streaming boundary

The checkpoint is keyed to the operator manifest SHA, response-manifest SHA, runner SHA, row identity, result SHA, and output hashes. The individual profile is stored as compressed 1D arrays and the JSON record retains the 37 node file hashes and scalar diagnostics. Calibration rows are processed before holdouts; `W_branch=max(W90_i)` is applied to holdouts only when all expected calibration rows are present. A pilot branch cannot process holdouts or claim frozen W.

The current CLI still requires a persisted `result.json` containing `weighted_fullcore_pixel_map` and 37 sibling node NPZ files. To implement true streaming production, a separate versioned producer adapter must (1) obtain the frozen branch PCHIP center/tangent and wavelength map from the operator calibration, (2) call `reduce_pixel_map()` directly on the in-memory integrated map, (3) hash each source-node result canonically without serializing a full NPZ, (4) preserve restart state and deterministic output bindings, and (5) stop writing duplicated 2D maps into response JSON/checkpoints. None of those producer changes are included or executed here. Existing files and earlier pilot outputs were preserved; no old output was overwritten or deleted.

## Validation classification

- L1: syntax and CLI runs passed; fresh processing and hash-bound resume passed.
- L2: single-response post-processing closure passed exactly against the existing profile/W90 extraction arithmetic, with FWHM independently recalculated using the corrected crossing formula.
- L3/full-band scientific validity: not established. This single p201 response is ROI-truncated, one of five expected calibration rows, and no branch W or holdout result is frozen.
