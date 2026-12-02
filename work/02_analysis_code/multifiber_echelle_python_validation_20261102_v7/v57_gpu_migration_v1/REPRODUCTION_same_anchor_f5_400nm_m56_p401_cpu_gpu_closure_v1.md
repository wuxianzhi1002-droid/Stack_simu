# Reproduction: same-anchor CPU/GPU full-core direct-RS closure

## Purpose and status

This isolated runner is parameterized from the historical full-core direct-RS backend runner to target the current same-anchor response: fiber 5, 400 nm, order 56, 401×401 ROI, 9 µm pixels, GL3 pixel-area integration, 32×64 propagation pupil grid and the original 37 equal-area source-core nodes. It changes the direct-RS summation backend only between CPU and GPU. The pre-existing CPU formal response model and the historical wrong-anchor GPU output are not overwritten. The copied runner also fixes the descending half-maximum interpolation denominator; its projection FWHM remains diagnostic only and is not the frozen fixed-aperture acceptance metric.

The operator manifest is bound by SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4` and remains `engineering_rule_pending_numeric_freeze`. The runner was executed remotely for node 19 on both CPU and GPU after host-key, driver, disk, and existing-job checks. Same-node pixel/profile/ROI-energy semantic closure passed under the thresholds below (L2 backend closure only); this is not optical acceptance. The isolated GPU full37 batch resumed from the hash-verified node19 GPU checkpoint and completed (PID 175725, 307.4 s). Scientific full-band qualification remains pending.

## Files and hashes

- Runner: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_same_anchor_fullcore_gpu_closure_v1.py`
  - SHA256 `EC65364ECB566B3EBA83D3BAF6DF6C70C9E24AA818401F3780164E57D4608C11`
- Comparison: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/compare_same_anchor_fullcore_cpu_gpu_v1.py`
  - SHA256 `EFAF0B8D6001E107776128B31AA206802B56A95144F368E8CD2934D2A9B7687F`
- Existing direct-RS backend dependency: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_direct_rs_backend_v1.py`
  - This remains the existing float64/complex128 tiled backend.
- Optical model: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/wavefront_huygens_pilot.py`
- Source-node table: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json`

## Environment and parameters

Run from the repository root with Python, NumPy and SciPy; GPU mode additionally requires the configured compatible CuPy/CUDA runtime and RTX4090. Exact parameters for the first semantic-closure node are NR=32, NPHI=64, ROI=401, subpixel Gauss order=3, node=19, fiber=5, wavelength=400.0 nm, order=56. The runner defaults to 400 nm/order 56 and accepts the existing six positional options followed by wavelength and order:

`NR NPHI PATCH NSUB BACKEND NODE_ONLY LAMBDA_NM ORDER`

## Execution record and next sequence

Host identity and GPU were verified read-only on 2026-11-03. The mounted persistent data volume remains 20GB with about 2.81GiB available; no resize or cleanup was attempted. Runner and dependencies were synchronized by explicit file allowlist. CPU node19 completed in 298.0s (PID 168551) and GPU node19 completed in 7.7s (PID 171377); logs and raw node outputs are in the local snapshot listed below. The original node19 commands were:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_same_anchor_fullcore_gpu_closure_v1.py 32 64 401 3 cpu 19 400 56
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_same_anchor_fullcore_gpu_closure_v1.py 32 64 401 3 gpu 19 400 56
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/compare_same_anchor_fullcore_cpu_gpu_v1.py --cpu-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_closure_v1/f5_400nm_m56_nr32_np64_p401_s3_cpu --gpu-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_closure_v1/f5_400nm_m56_nr32_np64_p401_s3_gpu --expected-node 19 --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_closure_v1/node19_cpu_gpu_comparison.json
```

For all 37 nodes, run the same command with node selector `none`, e.g. `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_same_anchor_fullcore_gpu_closure_v1.py 32 64 401 3 gpu none 400 56`.

Node19 closure passed: pixel relative-to-peak error 1.53e-17 (gate 1e-10), profile max masked relative error 2.13e-13 (gate 1e-9), and ROI pixel-energy relative delta 0. The measured speed ratio is 38.7x for this node only. The corrected profile FWHM difference is diagnostic and does not qualify resolution. A 37-node GPU run is authorized and will reuse the verified node19 checkpoint; the CPU formal model remains unchanged. The comparator requires matching source/model/grid/operator metadata and complete matching node sets, reports per-node pixel/profile discrepancies, and uses corrected crossing interpolation only as a diagnostic. Its `acceptance` field is always false because backend closure does not establish instrument resolution.

## Outputs, storage, and limits

The node19 evidence snapshot is saved at `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_p401_node19_closure_snapshot_v1/`; `job_manifest.json` binds per-file SHA256 values. The planned/actual full37 run manifest is `.../same_anchor_p401_node19_closure_snapshot_v1/full37_run_manifest.json`. Each backend writes only under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_closure_v1/`. It preserves a checkpoint, result summary and one NPZ per computed node (pixel map, candidate profile, profile axis and pixel indices). It binds the runner, source table, optical model and ZMX hashes in metadata. Do not reuse `v57_fullcore_direct_tilted_RS_extract_v6` outputs.

The p201 37-node NPZ set was about 11.4 MB and its JSON checkpoint about 27.4 MB. A p401 2D map has roughly four times as many pixels; the historical p401 checkpoint was about 110 MB for one anchor. These are planning observations, not a current remote disk measurement. A 1,519-row p401 campaign cannot safely be stored as monolithic JSON on a 3.9 GB disk; the host's current persistent capacity is unknown because the single authorized SSH probe was rejected at public-key authentication before any remote command ran. Before production, redesign the campaign to stream compact per-response EE90/edge/centerline diagnostics and preserve raw maps for selected worst/edge/handoff convergence points, or verify adequate persistent storage.

The node19 closure and full-core GPU run are computational milestones only. They do not establish W90 freeze, 200–600 nm coverage, converged fixed-extraction FWHM, or PASS/FAIL. The 401×401 ROI may still truncate the full response.
