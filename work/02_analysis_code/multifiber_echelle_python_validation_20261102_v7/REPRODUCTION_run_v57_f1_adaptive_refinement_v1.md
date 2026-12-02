# Reproduction: v57 f1 adaptive geometry refinement v1

Run from the repository root with the project Python environment:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_f1_adaptive_refinement_v1.py --run
```

The runner reads `v57_f1_1nm_adaptive_refinement_plan_v1/selection_manifest.json`, the v60 37-node source table, and the frozen v57 trace model from `wavefront_huygens_pilot.py`. It uses the same finite primary-NA angular rule as the f1 pilot (`angle_rule(2,8,0.00625)`, 16 directions), traces the selected order and adjacent orders, and writes one JSONL row per fiber/wavelength/order task with node-level masks and loss classifications. It checkpoints every 10 tasks. No new dependencies or random seed.

Output directory: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f1_adaptive_refinement_v1/`. Status: runner saved and syntax checked; execution is separately required with `--run`. Results remain f1-only finite geometry and cannot qualify continuous coverage, physical obstruction, spectral efficiency, extraction, PSF, or FWHM.
