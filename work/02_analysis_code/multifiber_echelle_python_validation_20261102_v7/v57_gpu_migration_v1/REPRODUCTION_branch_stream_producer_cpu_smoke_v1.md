# v57 streaming producer CPU full-core smoke v1

## Scope and status

This run exercises the new in-memory response producer end to end for one f5/order-56/400 nm response using all 37 noncoherent source nodes, then applies the same W90/fixed-profile reducer and saves a compact response record. It is a pipeline closure only: the detector crop was 21×21 pixels, the fixed width was a pilot value from the earlier p201 response, only one calibration response was run, no branch width was frozen, no holdouts were processed, and it does not establish ROI, pupil sampling, or full-band convergence.

The producer keeps the weighted noncoherent map and the current source-node map in RAM while advancing nodes. It checkpoints the weighted accumulator plus source-node hashes after each node; it does not write per-node 2D NPZs. At completion this smoke intentionally retained one small 21×21 response map for the audit.

## Code and input bindings

- Producer: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_fullcore_response_producer_v1.py`
  - SHA-256 `1239DF8B909BD8A5C48B70F022D48654EAA1FB7A3E83E4D7A6C3F37B7509F336`
- Fixed-extraction reducer: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_fixed_extraction_v1.py`
  - SHA-256 `80FCE24C084503BC1733ECCB280E6F26F36C484883741F8463586D1033EAA1F1`
- Branch context builder v2: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/build_branch_stream_contexts_v2.py`
  - SHA-256 `67FCA1A181B35B88B06FFB74D3A16CAC51AC7B5269BFAA5D28925268AA9C0B46`
- Context response row: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_branchctx_f5m56_v2/f5_m56_row0003.json`
  - f5/m56, 400 nm nominal calibration; its branch PCHIP uses five calibration chief-ray wavelengths. This geometry context is not a full-core response calibration.
- Operator manifest: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json`
  - SHA-256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`
- Source nodes: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json` (the producer records its SHA in response metadata).
- Wavefront model: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/wavefront_huygens_pilot.py` (the producer records its SHA).
- Independent reference response: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3/result.json`, plus its 37 `node_*.npz` source-node maps.

## Environment and exact command

- Windows PowerShell, Python 3.12.4, NumPy 1.26.4, SciPy 1.13.1.
- Backend `cpu`; no GPU work was used for this closure.
- Parameters: fit pupil 32×64 (fixed in runner), propagation pupil NR64×Nphi128, 21×21 detector patch, 3×3 Gauss-Legendre subpixel area quadrature, f5/order56/400 nm, all 37 source nodes.
- Pilot fixed width: 1629.994070430802 µm, copied from one earlier p201 response. Because the 21×21 crop is only 189 µm wide, this width covers the whole crop; captured fraction is crop-relative and must not be interpreted as sensor/branch throughput.
- Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_branch_streaming_cpu_reference_v1/producer_fullcore_smoke_p21_v1/`.

```powershell
$env:V57_STREAM_OUT_DIR='work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_branch_streaming_cpu_reference_v1/producer_fullcore_smoke_p21_v1'
$env:V57_OPERATOR_CONTEXT_JSON='work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_branchctx_f5m56_v2/f5_m56_row0003.json'
$env:V57_RESPONSE_ROLE='nominal_calibration'
$env:V57_FIXED_WIDTH_UM='1629.994070430802'
$env:V57_KEEP_RESPONSE_MAP='1'
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_fullcore_response_producer_v1.py 64 128 21 3 cpu all 400.0 56 5
```

The same command was repeated after completion. It returned `ALREADY_COMPLETE_HASH_VERIFIED`; no propagation was repeated and no output was overwritten.

## Audit and results

Audit code: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_branch_stream_producer_cpu_smoke_v1.py`, SHA-256 `89489131A8EFE5202277A67E0683BD714410DD16E3530E37EC2C4D0D17AD24E3`.

Audit result: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_branch_streaming_cpu_reference_v1/producer_fullcore_smoke_p21_v1_audit/closure.json`, SHA-256 `28290558577C3A0E05D0FF5477F09D1DC3ABD29AC437A801166DF17FA30E8782`.

- Producer completed nodes 1–37. Node-hash-set SHA-256: `9239EF94DC8C1E315BEE96017F20BB9140F178A4C55E7474346E3A7541F815EF`.
- All 37 independently recomputed hashes from the matching global-pixel crops of the prior p201 source-node maps matched the in-memory producer hashes.
- New 21×21 aggregate versus corresponding old p201 map crop: maximum absolute pixel difference `9.094947017729282e-13`; relative to the crop peak `2.6463330327545665e-16`; total power relative difference `1.515159388425161e-16`.
- W90 from producer and independent reduction both `63.474665451347406 µm`, absolute difference 0; EE90 `0.8999999999999999` both; fixed profile per-bin maximum difference 0.
- Corrected FWHM in the branch PCHIP λ map: `0.0075145089249986086 nm`; this is a small-crop pilot metric, not an acceptance resolution.
- Profile captured fraction was `1.0` only because the supplied pilot fixed width exceeded the 21-pixel crop. ROI edge perimeter fraction was `0.04038676997239264`.
- Compact files: response JSON 11,366 B (`A58B9DE5D69B5FD59296345C7146F66EB7F83EAB9CF1194BD9383534980F52CC`); profile NPZ 647 B (`708A4DB59F4FCB18E82541DBE04C85B0F86827419709992CAED5BFC70143F7B1`); checkpoint JSON 1,944 B (`059F415C5CB30EDC03511D62FD0593532F881DBC4807AF2B93DBA1250F0F3C26`); retained response map NPZ 3,679 B (`70734B89B9489A8F97707A13D05C6A92DE42E1F2D0B6AAA55F69FE8365F82E42`).
- No 37 individual producer node maps were written. The raw comparison read the existing p201 node NPZs without modifying them.

## Validation level and remaining work

- L1 producer/consumer syntax, execution, hash-bound checkpoint, and resume checks: passed.
- L2 small-patch CPU producer→37-node aggregate→reducer closure against the saved p201 maps: passed to floating-point roundoff.
- Full-core branch calibration, `W_branch=max_i(W90_i)`, holdout-only evaluation, larger-ROI closure, GPU producer closure, all-band coverage, and worst-case resolution: not done. This pilot cannot support PASS/FAIL for the 200–600 nm requirement.
