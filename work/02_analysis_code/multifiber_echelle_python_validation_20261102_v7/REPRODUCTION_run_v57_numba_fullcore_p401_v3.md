# Reproduction: full37 Numba p401 direct-RS replay (prepared, not launched)

This runner is gated on the same-key f5/400nm/m56/node01 p401 Numba-vs-direct-RS map/profile comparison passing. It was statically compiled only in this checkpoint; no full37 batch was started.

## Fixed inputs and geometry

- Source nodes: all 37 equal-area fiber-5 nodes from `work/04_results_and_datasets/multifiber_echelle_zemax_20261102_v60/source_node_table.json` (resolved canonical file SHA is bound in the runtime manifest). Use each source row `area_weight`, normalized once at aggregation.
- Optical model: v57 ZMX, `wavefront_huygens_pilot.py`, and the same exact scalar direct-RS kernel wrapped by `accelerate_v57_tilted_rs_numba_v2.py`; 64×128 pupil, 3×3 Gauss-Legendre pixel-area quadrature, 401×401 ROI.
- The detector pixel indices, calibrated 400nm PCHIP center, and unit dispersion projection must be identical for every source node. The runner aborts if ROI clipping or coordinate/bin changes occur. Node images remain in fixed sensor coordinates; no per-node recentering.
- Pixel maps store area-average intensity; extracted profiles sum each 9µm pixel's power into fixed 9µm bins along the calibrated dispersion projection. Full ROI edge energy is retained as a truncation diagnostic.

## Command (after closure gate)

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_numba_fullcore_p401_v3.py --threads 2 --rows-per-chunk 4
```

The runner writes to `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p401_v3_f5_400nm_m56/`. Each source node is saved to its own NPZ plus metadata. `node_##.checkpoint.npz/json` binds the completed row prefix and input SHA for restart. A top-level checkpoint records completed node ids, NPZ hashes, and the shared sensor projection. The runner refuses mismatched manifests, checkpoint prefixes, or per-node pixel axes. It does not erase or overwrite the prior p201/p401 outputs.

## Environment and verification

Use the existing project Python with NumPy, SciPy, and Numba already installed; no dependency installation is needed. Static `py_compile` passed. The current stage is PREPARED_NOT_STARTED pending p401 node01 map/profile closure. Expected work is 37 sequential node maps, each with per-four-row checkpoints; estimated total depends on the measured Numba node rate and should be updated after first full node.

## Aggregation audit (after all nodes finish)

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_numba_fullcore_p401_v1.py
```

The audit requires 37/37 node files, verifies SHA and source weights, recomputes the fixed-coordinate weighted pixel map and profile, tests the profile integral against map power, reports ROI-edge fraction, and extracts half-height crossings with the corrected descending-side interpolation formula. It writes a separate aggregate audit folder. Any FWHM remains an anchor diagnostic until ROI and pupil refinement and the complete calibration/holdout schedule converge.
