# v57 1 nm full-scan adaptive selection audit v1

## Purpose and limits
Validate the completed 1 nm finite-grid geometry scan against its final checkpoint and frozen task manifest, reconstruct assigned versus candidate-plus-adjacent mask unions from raw rays, and prepare a geometry-risk shortlist for later optical p601/p801 work. This is not a continuous wavelength/NA proof and does not calculate PSF/LSF/FWHM.

## Command
From repository root:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_1nm_fullscan_adaptive_selection_v1.py --scan-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v1 --out work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_1nm_final_adaptive_selection_audit_v1
```

## Inputs
- Final scan directory contains `checkpoint.json`, `task_manifest.json`, `order_samples.jsonl`, `coverage_by_fiber_wavelength.jsonl`, and `summary.json`.
- Runner checkpoint must say `stage=complete` and bind every row; script checks SHA256 of JSONL, coverage and summary against checkpoint.
- Expanded task keys and assigned task keys come from `task_manifest.json`.

## Method
- Stream the full JSONL; compare exact `(fiber, wavelength_nm, order)` keys with expanded manifest, rejecting duplicates, malformed rows, missing/unexpected keys, and invalid 37-node/16-direction mask counts.
- For each fiber/wavelength, OR the raw direction masks separately over assigned orders and all tested orders. Compute equal-solid-angle direction count over 16 and source-node area-weighted union using recorded node weights. Keep adjacent-order sensitivity separate from assigned work orders.
- Candidate follow-ups include band endpoints, every assigned-order set transition and its ±1 nm neighbors, incomplete assigned union, the eight lowest accepted assigned-order detector-margin wavelengths per fiber, and neighbors around ≥0.05 coverage jumps. These are scheduling candidates only; p601/p801 is gated by optical ROI convergence and the fixed extraction operator.

## Environment and output
- Python 3 in the existing STACK_simu environment; standard library only. No package installation or remote connection.
- Output directory holds `result.json` and `gpu_adaptive_plan.json`. Source scan data is read-only.
- Validation status: static Python AST parse passed; runtime audit and scientific interpretation remain pending until output files are produced and reviewed.
