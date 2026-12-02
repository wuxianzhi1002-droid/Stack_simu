# Reproduction: v57 primary-NA true nested handoff refinement v3

## Scope
Re-evaluate the 722 handoff-midpoint groups frozen in the completed v2 JSONL. The runner traces an explicit nested direction set containing both v1 and v2 parent samples, adds deterministic independent holdout directions, and recomputes detector-edge margins from detector coordinates. This is finite-grid geometry evidence only; it does not prove continuous wavelength/NA coverage and excludes physical bodies, diffraction efficiency, and order efficiency.

## Inputs and binding
- Working directory: repository root `D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu`.
- Code: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_true_nested_v3.py`.
- Trace kernel: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/wavefront_huygens_pilot.py`.
- v1 JSONL: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_angular_refine_v1/groups.jsonl`.
- v2 JSONL: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_midpoints_angular_refine_v2/groups.jsonl`.
- Schedule: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_lsf_candidate_schedule_20261103.json`.
- Source-node table: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json`.
- Code records input SHA256 values in the output metadata at runtime.

## Sampling
- Interior NA disk: union of all v1 (4 equal-area radial layers ×16 azimuths) and v2 (8 layers ×32 azimuths) radii, plus midpoint radii between adjacent unique parent radii; 64 azimuths at 5.625-degree increments. All v1/v2 interior parent rays are exact members. Nonuniform child radii use Voronoi widths in s=rho² as area weights; the runner asserts each parent coordinate maps exactly and weights sum to one.
- Boundary: rho=1 with 128 azimuths, containing both prior 32- and 64-point boundary grids. Boundary directions are reported separately and not area-weighted into the disk.
- Independent holdout: 128 deterministic Halton equal-area disk directions and 64 phase-offset rho=1 directions.
- Pixel edge margin uses `(36.864 - max(abs(x_mm),abs(y_mm))) / 0.009`; legacy `edge_margin_px` input values are ignored and recomputed from `detector_xy_mm`. Missing detector intersections are counted separately and never treated as accepted.

## Environment and execution
Python 3.12.4, NumPy from the existing environment, plus the repository module `wavefront_huygens_pilot.py`; no dependencies are installed. From repository root run:

```powershell
python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_true_nested_v3.py
python -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_true_nested_v3.py --validate-only
python -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_true_nested_v3.py
```

`--validate-only` checks hashes, 722-group keys, exact parent-coordinate index membership and area-weight normalization without tracing. The runner writes only to `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_true_nested_v3/`, appends one JSONL record per completed group, fsyncs each record, and checkpoints every five groups. A rerun skips keys already present in complete JSONL lines. Final summary aggregation streams the JSONL rather than loading the entire file.

## Validation level
L1: syntax/import and input-binding checks. L2: nested sample membership, saved-parent replay, detector-margin unit audit, and independent finite holdout comparisons. L3 continuous-band or hardware acceptance is not established by this run.
