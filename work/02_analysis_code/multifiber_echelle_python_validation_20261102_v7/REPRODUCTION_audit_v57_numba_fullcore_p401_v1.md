# Reproduction: full37 Numba p401 profile audit (prepared, not run)

Run only after `run_v57_numba_fullcore_p401_v3.py` reports the top-level checkpoint status `ALL_NODE_MAPS_COMPLETE_AWAIT_PROFILE_AUDIT`. The audit refuses incomplete or hash-mismatched nodes.

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_numba_fullcore_p401_v1.py
```

Inputs are the full37 per-node NPZ/JSON files, top-level manifest/checkpoint, v60 source table, and `wavefront_huygens_pilot.py` for the same 400nm PCHIP dispersion calibration. It verifies equal fixed sensor pixel coordinates and projection bins, source area weights, per-file checkpoint SHA, and a map-derived profile against the stored node-profile aggregation. Output is written under `v57_numba_fullcore_p401_v3_f5_400nm_m56/aggregate_profile_audit_v1/`. It reports weighted ROI-edge energy and corrected linear half-crossings in detector µm and wavelength-equivalent nm. This single-anchor scalar-RS profile is diagnostic only; it is not fullband acceptance and does not establish W90/ROI or pupil convergence.

Status: syntax checked; no numerical execution because the parent full37 runner has not been launched.
