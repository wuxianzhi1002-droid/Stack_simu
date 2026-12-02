# Virtual patch p401 closure: f5/m56/391.5 nm

Status: in progress. Legacy common-crop CPU node19 completed; virtual CPU and GPU node19 are running in distinct output directories. This is an edge/virtual-array pilot, not acceptance.

## Purpose and frozen physics

The new producer retains all requested global pixel indices in a 401×401 virtual patch. It uses the same propagation, 37-node area weights, 9 µm pixel area integration, subpixel quadrature, and noncoherent accumulator as `branch_stream_fullcore_response_producer_v1.py`. Only the detector-grid bounds handling changes: after integrating each pixel, global indices 0–8191 classify active pixels; other pixels are retained as off-detector virtual flux. No propagation inputs or optical formulas are changed.

## Input and code binding

See `virtual_patch_f5m56_391p5_p401_node19_closure_manifest_v1.json` for source SHA-256 values and the exact parameter set. The operator context is the branch-PCHIP context whose mapping domain was extended with direct chief-ray samples; centerline/tangent remain bound to the original branch calibration.

## Ordered validation

1. Run the legacy producer on the same input at 401×401 requested pixels and node 19 only. It clips the requested grid to the active detector.
2. Run this virtual producer on CPU for the same node. Compare the active-index crop to the legacy pixel map, including the canonical node digest.
3. Run this virtual producer on GPU for node 19. Compare CPU/GPU full virtual maps and recomputed active/off-detector power.
4. Only if gates 1–3 pass, run all 37 nodes with this producer in a new output directory. Preserve every prior run.

Comparator: `compare_virtual_patch_node_closure_v1.py` (SHA256 `6ED5186E15E4FEEF97F36B46156F8D99EBED7CCFDE699B2B7A6D24A1D5A3D4CD`). The active common crop uses the same global indices and canonical digest metadata as the legacy clipped map.

The producer invocation pattern is:

```powershell
$env:V57_STREAM_OUT_DIR='<new isolated output directory>'
$env:V57_OPERATOR_CONTEXT_JSON='<bound f5_m56_row0001_mapped.json>'
$env:V57_RESPONSE_ROLE='nominal_calibration_pilot'
$env:V57_KEEP_RESPONSE_MAP='1'
$env:PYTHONPATH='/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs'
/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/venv/bin/python \
  work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_virtual_patch_response_producer_v1.py \
  64 128 401 3 cpu 19 391.5 56 5
```

For GPU, change only `cpu` to `gpu`. Keep each stage in a distinct output directory and log.

## Outputs and recovery

Each node checkpoint binds the run ID, runner/input SHA, completed node IDs, accumulator SHA, full-map node digest and active-crop node digest. A node-only run is expected to stop at a partial checkpoint and does not produce a 37-core response. The 37-node run writes a virtual response map with full global x/y indices and active mask, compact virtual/active profiles, active and off-detector power, and a final checkpoint. Resume only in the same output path after verifying its current checkpoint/input/code hashes; never overwrite a completed output.

## Acceptance boundary

The node-19 closure only validates implementation semantics. The 37-node pilot remains unqualified until ROI growth, optical-energy coverage, fixed extraction and full-band adaptive convergence are established.
