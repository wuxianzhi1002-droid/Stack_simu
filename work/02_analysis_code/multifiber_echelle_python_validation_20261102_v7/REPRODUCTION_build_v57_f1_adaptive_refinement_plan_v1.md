# Reproduction: v57 fiber-1 adaptive refinement plan v1

Run from the repository root with the project Python environment:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/build_v57_f1_adaptive_refinement_plan_v1.py
```

Inputs are the frozen candidate schedule and the completed f1 1nm pilot summary, checkpoint, and coverage file. The script checks pilot completion and the summary/coverage hashes before producing a deterministic selection manifest. It selects the 24 f1 handoff brackets with the smallest absolute directly sampled endpoint detector-edge margin, adds the top 15 corrected branch minima and 200/600nm endpoints, and lists direct wavelength/order tasks on a 0.0625nm grid with full37 core nodes and 16 NA directions. The schedule provides bracket/centerline evidence; margin ranking uses millimeters and the 9um pitch, never legacy pixel-margin fields.

Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f1_1nm_adaptive_refinement_plan_v1/selection_manifest.json`. This is a prepared plan, not an executed refinement. It is f1-only and finite-grid geometry; no continuous coverage, obstruction solids, efficiencies, optical LSF, or five-fiber acceptance is established. Environment: existing Python/JSON/standard-library only; no dependencies or random seed.
