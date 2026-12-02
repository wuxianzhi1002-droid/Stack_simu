# Reproduction: sampled direct NumPy RS / Numba pixel closure

Status: executed for diagnostic pixel-kernel closure; not a full-map or acceptance result.

Run from repository root with project Anaconda Python:
`D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f5m61_p201_node01_direct_numba_pixels_v1.py`

The script checks 16 representative pixels (peak, edge, center, intensity quantiles) for the exact f5/365.5nm/m61/node01 p201 maps. It evaluates GL3 9µm pixel-area quadrature and independent NumPy complex RS sums against Numba queries and saved maps at NR64×128 and NR32×64. Inputs are SHA-bound in `result.json`. The direct-vs-Numba maximum relative difference was 5.48e-15; sampled-only closure, no full image convergence inference. Dependencies: NumPy, SciPy, Numba.
