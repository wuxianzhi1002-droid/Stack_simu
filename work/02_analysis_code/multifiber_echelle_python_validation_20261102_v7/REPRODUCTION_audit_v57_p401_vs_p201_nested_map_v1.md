# Reproduction — p401 versus p201 nested-map audit v1

From the repository root in the project Python environment:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p401_vs_p201_nested_map_v1.py
```

The script verifies the current p401 checkpoint is stable during the audit, checks p201 is complete at 37/37 nodes, matches detector pixel indices and source weights, compares the nested 201×201 pixel-area maps node by node, and reports integrated-power and p401 border fractions for common completed nodes. It writes `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_p401_vs_p201_nested_map_audit_v1/nested_map_audit.json` with checkpoint, result, and NPZ SHA256 values.

Environment: Python 3.11 with NumPy; CPU only; no random seed. This is a local map consistency and crop-sensitivity diagnostic. It cannot prove full-detector capture, frozen extraction, source-core completion in p401, wavelength/NA convergence, or full-band acceptance.
