# v57 p201/p601 nested ROI audit, nodes 1–2 (2026-11-03)

## Purpose and limits
Read-only comparison of two completed 37-source-node runs at f5 / 365.5 nm / m61. The audit checks source/input binding, NPZ integrity, exact global-pixel overlap, edge energy, and stored projected-profile half-height crossings. It is a two-node ROI diagnostic, not a full-core result, not a frozen signal extraction, and not an instrument FWHM qualification.

## Reproduction
Run from repository root with project Python:

```powershell
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -m py_compile 'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p201_p601_nested_roi_v2_nodes01_02.py'
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B 'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p201_p601_nested_roi_v2_nodes01_02.py'
```

Dependencies: NumPy and Python standard library. The script refuses to overwrite an existing result folder; it reads existing maps/checkpoints only.

## Inputs and integrity
- p201: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p201_nr64_np128_v1_f5_365p5nm_m61/` (201×201 per node).
- p601: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p601_v4_f5_365p5nm_m61/` (601×601 per node).
- Node 1 and node 2 NPZ SHA values must match both node metadata and each run's top-level `completed_nodes` checkpoint entries. Common physical hashes (source table, wavefront, ZMX, Numba kernel, same-key p201 reference), exact source coordinates, area weights, detector center, and dispersion direction are compared.
- Result: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_p201_p601_nested_roi_audit_v2_nodes01_02/result.json`, SHA256 `FD85E042E005EE9DEC8B3E8D85B8DC2F882BBE7D301DCB7519596244D0342618`.

## Results
For both nodes, the p201 map equals the p601 map over the same global pixel indices bitwise. p201/p601 total-map energy ratios are 0.111997 and 0.111892. Perimeter fractions are p201 1.9657% / 1.9481% and p601 0.6714% / 0.6618%.

The script reports all crossings of half the global profile peak and the nearest left/right crossings around that peak, using linear interpolation in the saved profile coordinate measured in µm. Apparent main-peak spans are p201 1800.99/1796.23 µm and p601 5396.50/5394.87 µm. Crossings are near the ends of both stored profile domains: p201 is within about 4 bins of the boundary; p601 is about 12 bins away while the span remains ~96% of the profile domain. The widths grow roughly with ROI size, so neither window establishes a converged line width.

Validation: syntax and execution passed (L1); exact same-index pixel map equality is a numerical closure check for these two nodes only. No full37 or continuous wavelength/NA conclusion.
