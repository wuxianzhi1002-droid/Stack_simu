# Reproduction: v57 1 nm full-core candidate-order envelope (v1)

## Preparation command (does not trace rays)
From repository root:

```powershell
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v1.py --prepare-only
```

This command reads the frozen schedule and input bindings and writes a task manifest only. It does not run ray tracing. Execution is explicit and would use `--run`; no such run has been started.

## Inputs and method
- Frozen branch schedule: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_lsf_candidate_schedule_20261103.json`.
- Full 37-node source table: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json`; primary NA 0.00625 and `angle_rule(2,8)` gives 16 finite direction samples per node.
- Adds each assigned schedule order and its immediate neighboring orders m−1/m+1 (clipped to m37–111), retaining separate role labels. Per-ray output stores detector XY, array margin in mm and px, first loss, and clear-aperture margin in mm; the old mixed-unit edge field is not reused.
- Candidate-order and candidate-plus-neighbor unions are reported separately. This is a finite 1 nm / finite-NA geometry screen only. It does not establish continuous-band/NA coverage, order efficiency, physical prism obstruction, PSF or extraction FWHM.

## Prepared set and current state
- Code SHA256: `A6A2A80CC9DCDA44B2DB0493837EE300F27F0852710B07CB0FC3D54DDACB62BE`
- Task manifest: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v1/task_manifest.json`, SHA256 `2E7F8D49A60E9A9FC4A95DFA5905A529479869ED060E8D918CD31C9FA58FF706`
- Frozen λ grid: 401 points, 200–600 nm at 1 nm. 4,481 assigned schedule keys; including adjacent-order sensitivity gives 8,421 unique (fiber, λ, order) keys = 4,985,232 ray traces. All five fibers have at least one assigned schedule order at every grid wavelength.
- Status: code imported and prepare-only manifest generated; no geometry tracing started. Runtime dependencies are the existing NumPy and project-local `wavefront_huygens_pilot.py`; nothing installed.
