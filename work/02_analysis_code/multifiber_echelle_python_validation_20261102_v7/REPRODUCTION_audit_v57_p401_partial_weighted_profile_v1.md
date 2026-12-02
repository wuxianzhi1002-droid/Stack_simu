# Reproduction — v57 p401 partial weighted-profile audit v1

This post-processing reads a stable snapshot of the existing 365.5 nm, order 61, fiber 5, 401×401 pixel-area response checkpoint. It verifies checkpoint/NPZ profile and core-weight equality, then area-weights only the completed source nodes and computes a corrected right-hand half-height crossing. It never modifies the active simulation checkpoint or NPZ files.

## Command

From the repository root in the project Python environment:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p401_partial_weighted_profile_v1.py `
  --checkpoint work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p401_s3/checkpoint.json `
  --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_p401_partial_weighted_profile_audit_v1/partial_audit.json
```

## Environment and inputs

- Python 3.11 with NumPy; CPU only.
- Checkpoint and matching `node_XX.npz` files from the active v6 runner. The runner metadata binds its source table, runner, wavefront model, and v57 ZMX hashes.
- The output records checkpoint and NPZ SHA256 values and refuses a checkpoint or NPZ that changes while being read.
- The extraction grid, pixel pitch, source area weights, and local dispersion scale are read from the frozen checkpoint/NPZ inputs; no random seed is used.

## Output and evidence level

- Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_p401_partial_weighted_profile_audit_v1/partial_audit.json`.
- This is an L1 post-processing diagnostic only. It does not satisfy full-core completion until 37/37 nodes exist and does not establish a frozen full-detector extraction rule, spatial/pupil convergence, or full-band resolution acceptance.
