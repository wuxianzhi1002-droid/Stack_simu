# v57 branch-stream p201 full-patch CPU/GPU closure v1

## Purpose and scope

This run checked the branch-stream producer at its production 201×201 detector patch, then completed a 37-source-node GPU full-core response for f5/order56/400. It is one branch calibration response and one ROI level only. The response-specific W90 is not a frozen branch width; no holdout was used to tune it. No full-band acceptance follows from this run.

## Input and code bindings

- Producer: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_fullcore_response_producer_v1.py`, SHA-256 `1239DF8B909BD8A5C48B70F022D48654EAA1FB7A3E83E4D7A6C3F37B7509F336`.
- Reducer: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_fixed_extraction_v1.py`, SHA-256 `80FCE24C084503BC1733ECCB280E6F26F36C484883741F8463586D1033EAA1F1`.
- Independent node comparator: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/compare_branch_stream_fullpatch_backend_node_v1.py`, SHA-256 `07F71016A4CEFB0A662FCB7021089E6F0C952F955E4B73B5BC0E437FC6AC1E0D`.
- Full-response integrity/reference audit: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_branch_stream_p201_fullcore_v1.py`, SHA-256 `EDC5635F85B1058014C567C8E5077E456CA0067BBD1583DF367A43E856B61EEC`.
- Operator context: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_branchctx_f5m56_v2/f5_m56_row0003.json`, SHA-256 `FEEE59A7014C737EA4F76C62B45D2947D41445B038C269F3E8828FB92D40C209`.
- Operator manifest: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json`, SHA-256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`.
- Source nodes: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json`, SHA-256 `D5361BD4C55CE2196FE7C1D7AD1BE982CA6A0E6817215D4DABC3542D7DC0980B`.
- Wavefront model: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/wavefront_huygens_pilot.py`, SHA-256 `86185C05D663A81310759ADC57128D90531C92DD63DD706AE038784810EAE915`.
- Direct-RS backend: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_direct_rs_backend_v1.py`, SHA-256 `D96C92804DECB87CADD71570ECD8E2495AA86A7184B9FD4107E55268BC716B2C`.
- ZMX: `work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx`, SHA-256 `DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB`.

The remote allowlist sync verified all corresponding hashes. Host `cvm-para-ubuntu-20261020195904`, RTX4090, Python 3.10.12, NumPy 1.26.4, SciPy 1.13.1, CuPy 13.5.1. Persistent filesystem `/dev/vdb` was 50 GiB with approximately 25.0 GB free before/after this run.

## Commands

Run from the remote project root `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project`; the exact runtime environment uses `PYTHONPATH=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs` and `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/venv/bin/python`.

```bash
export V57_OPERATOR_CONTEXT_JSON=work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_p201_semantic_closure_v1/inputs/context_f5_m56_400nm.json
export V57_RESPONSE_ROLE=nominal_calibration
export V57_STREAM_OUT_DIR=work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_p201_semantic_closure_v1/cpu_node19_p201
/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/venv/bin/python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_fullcore_response_producer_v1.py 64 128 201 3 cpu 19 400.0 56 5
```

The same arguments were run for backend `gpu`, output directory `gpu_node19_p201`. The complete GPU response used backend `gpu all`, output directory `gpu_full37_p201`, and additionally `V57_KEEP_RESPONSE_MAP=1`. Each run had its own log under `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/`. No prior output path was overwritten.

## Results and integrity

Node19 CPU took 261.9 s; node19 GPU took 12.7 s. Decoded 201×201 weighted maps (divided by the same source-node area weight) agreed with max absolute error `3.64e-12`, max relative error to CPU peak `1.22e-16`, and RMS `2.37e-14`. With the same context and reducer, profile max absolute error was `7.28e-12` (relative `1.72e-16`); W90, EE90, edge fraction, and FWHM agreed exactly at reported precision. The old CPU p201 source-node map has x pixel indices 2793–2993 while the branch-context crop is 2792–2992; comparison therefore used the 201×200 common global-pixel area. Against the old map, CPU/GPU producer node19 maximum relative error was `3.04e-10` and total-power relative error `3.28e-12`.

The 37-node GPU response completed in `236.3 s`. Remote output:
`/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_p201_semantic_closure_v1/gpu_full37_p201/`.

- `response.json` SHA-256 `890D245F09FCE277B86493C009C2C3166E0A1B9D1CC819103A0BD0FC1C2AE419`.
- `profile.npz` SHA-256 `79C93B79E8672FE0F07B4B08BBB50AAC339057412A7A0CEFCD32AC178908FE8F`.
- `response_map_scratch.npz` SHA-256 `011F72663E95B34E39AD0F26977A50D73D52D0C6DF1E5370463BCE5F5F0664AA`.
- `checkpoint.json` SHA-256 `C11F17C3B18C2009D163A9DF6673CE7DF7A631E4D88B2F86D4BA09E792888B5F`.
- All 37 nodes were present exactly once; the recomputed node-hash-set matched the response/checkpoint binding. Checkpoint bindings to response, profile and map hashes passed.
- Independent audit output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_p201_semantic_closure_v1/gpu_full37_artifacts/independent_audit.json`, SHA-256 `D48F0F41B43DAEC162640986A215800E63DAE29C205A4C090E4E19CA0A7B91D0`.
- Against the prior CPU v2 full-core response, the common global-pixel overlap (201×200) had max absolute map difference `5.69e-7`, relative-to-reference-peak `1.654e-10`, RMS `1.11e-8`, and summed-power relative difference `2.73e-13`.

Independent consumer recomputation matched the saved response/profile. For this single response, W90 is `1629.610 µm`, EE90 `0.9000`, ROI perimeter fraction `0.01991`, and branch-PCHIP pilot FWHM `0.01171893 nm`. Reapplying the same context and width to the existing CPU reference map gives W90 delta `0.006382 µm`, EE90 delta `2.22e-16`, FWHM delta `1.71e-13 nm`, and captured-fraction delta `3.72e-6`.

## Reproduction and interpretation

Audit command:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_branch_stream_p201_fullcore_v1.py --artifacts work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_p201_semantic_closure_v1/gpu_full37_artifacts --reference-result work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3/result.json --context work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_branchctx_f5m56_v2/f5_m56_row0003.json --consumer work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_fixed_extraction_v1.py --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_p201_semantic_closure_v1/gpu_full37_artifacts/independent_audit.json
```

This closes the production-patch CPU/GPU backend and one f5/m56 37-core response against an existing CPU reference to tight numerical tolerance. It is only one of five calibration rows for this branch (391.5, 391.75, 400, 406.25, 406.5 nm); branch W must be `max_i W90_i` only after all five calibration responses. The two handoff midpoint holdouts (391.625 and 406.375 nm) must then be evaluated with frozen W, without tuning. The present response-specific width is a pilot, not a frozen branch width. ROI, pupil/subpixel convergence, edge truncation, other branches, handoff/coverage completeness, and the 200–600 nm worst-FWHM bound remain open.
