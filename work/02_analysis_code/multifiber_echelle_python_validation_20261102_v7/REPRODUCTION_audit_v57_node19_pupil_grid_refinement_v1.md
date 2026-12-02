# Reproduction: node19 pupil-grid paired refinement audit

Run from the repository root with the project Python environment:

```powershell
python -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_node19_pupil_grid_refinement_v1.py
```

The audit compares node19 at 365.5 nm / fiber5 / order61 from pupil grids 32×64 and 64×128. Both use the same 401×401 ROI and GL3 pixel-area integration. It checks matching pixel coordinates and source area weight, recalculates half-height crossings, and reports normalized pixel-map/profile differences and ROI-edge power. Input hashes are embedded in the JSON.

Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_node19_pupil_grid_comparison.json`.

Scope: one source node, one wavelength/order/fiber, a local square ROI and a candidate extraction rule. This is pupil-grid convergence evidence only, not full-core or full-band validation.
