# Reproduction — v57 exact NA direction-boundary screen v1

## Scope

Direct geometric trace checks exact boundary direction-cosine rays at the NA disk center and at rho=1 for azimuths 0, 45, …, 315 degrees. It covers saved handoff left/mid/right, band-edge points, and top-50 low-margin points, using v60 source nodes and v57 ray tracing. Main taskbook NA is 0.00625; 0.02, 0.10, 0.22 are stress cases on band edges and five lowest-margin cases. Handoffs use five source sentinels; band edges/top50 use the full 37-node source stencil.

The runner writes a resumable group checkpoint and final raw trace/summary to `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_core_na_direction_boundary_screen_v1/`. It tests only modeled clear apertures and active detector edge: mechanical bodies are absent (`BODIES={}`), and the result does not include efficiencies, diffraction, polarization, or fixed extraction. It is a finite boundary screen, not proof of continuous angular/source coverage.

## Run

From repository root with the existing Python environment:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_core_na_direction_boundary_screen_v1.py
```

Do not launch a second instance against the same output directory. The script resumes only when checkpoint runner hash matches. Python syntax compilation passed. Numerical execution started 2026-11-03 as PID 23024 (BelowNormal); stdout/stderr are in the output directory. At launch, the output directory was absent/empty and no matching Python runner was active. Runner SHA256: `2E65DEB864458EA5498C595E9AA9ABB128D5B747CCE7F9F4995156EDBE61FAA5`. This is a running finite-direction screen; do not interpret partial output as a completed coverage result.
