# Virtual patch p401 closure: f5/m56/391.5 nm

Status: in progress. Legacy common-crop CPU node19 completed; virtual GPU node19 has a partial checkpoint; virtual CPU node19 remains active. This is an edge/virtual-array pilot, not acceptance.

## Purpose and frozen physics

The new producer retains all requested global pixel indices in a 401×401 virtual patch. It uses the same propagation, 37-node area weights, 9 µm pixel area integration, subpixel quadrature, and noncoherent accumulator as `branch_stream_fullcore_response_producer_v1.py`. Only the detector-grid bounds handling changes: after integrating each pixel, global indices 0–8191 classify active pixels; other pixels are retained as off-detector virtual flux. No propagation inputs or optical formulas are changed.

## Input and code binding

See `virtual_patch_f5m56_391p5_p401_node19_closure_manifest_v1.json` for source SHA-256 values and the exact parameter set. The operator context is the branch-PCHIP context whose mapping domain was extended with direct chief-ray samples; centerline/tangent remain bound to the original branch calibration.

## Ordered validation

1. Run the legacy producer on the same input at 401×401 requested pixels and node 19 only. It clips the requested grid to the active detector.
2. Run this virtual producer on CPU for the same node. Compare the active-index crop to the legacy pixel map, including the canonical node digest.
3. Run this virtual producer on GPU for node 19. Compare CPU/GPU full virtual maps and recomputed active/off-detector power.
4. Only if gates 1–3 pass, run all 37 nodes with this producer in a new output directory. Preserve every prior run.

Comparator: `compare_virtual_patch_node_closure_v2.py` (SHA256 `D98F112F8FD8EAC123F06D883EB38C7A5939EA2EC9C3B477BE0A5A3F805C9627`). The active common crop uses the same global indices and canonical digest metadata as the legacy clipped map.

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

## Current remote checkpoint (2026-11-04)

Legacy clipped CPU node19 completed in 338.4 s: node digest `06B20325C56F106839EA21FCC45F222075DBA7EB1F642C4E3D5C9B223263F499`, checkpoint SHA `744897CB7C52CA973A626D13939511233F38A76BA58A4E9E96675EFB448454FE`, accumulator SHA `ABB70E35E62E1AA1F575B1ACCEE6B8B8536DDD9E17C297A0FB8E1CB98025DFCC`. Virtual GPU node19 completed in 20.6 s: node digest `90A8C2B2322CF0B44254CE4D2C8E0752C0335C8E85F6CE6D6FCBCBEC9E114161`, checkpoint SHA `D893C4B0ED8CDAA21472B305F4DCFB8641DA19F0825BE832F8A8ECB3B0CA3C3D`, accumulator SHA `F074CF7AFB1537C6F3E76070218150A79F4A3A12521638B187358AC5ED7223D8`. Virtual CPU node19 is still running; PID389490. These are partial node checkpoints only.

## Outputs and recovery

Each node checkpoint binds the run ID, runner/input SHA, completed node IDs, accumulator SHA, full-map node digest and active-crop node digest. A node-only run is expected to stop at a partial checkpoint and does not produce a 37-core response. The 37-node run writes a virtual response map with full global x/y indices and active mask, compact virtual/active profiles, active and off-detector power, and a final checkpoint. Resume only in the same output path after verifying its current checkpoint/input/code hashes; never overwrite a completed output.

## Acceptance boundary

The node-19 closure only validates implementation semantics. The 37-node pilot remains unqualified until ROI growth, optical-energy coverage, fixed extraction and full-band adaptive convergence are established.
