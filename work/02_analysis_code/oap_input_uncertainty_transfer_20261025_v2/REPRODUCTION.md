# Delivered-result audit reproduction

This is post-processing only. It reads the locally collected v1 outputs and frozen v1 generator configuration; it does not import or execute the optical forward model, connect to the cloud host, or edit any collected result.

- Repository working directory: `D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu`
- Run: `python work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v2/audit_delivered_results.py`
- Inputs: `work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v1/collection_01/inverse/{F0_GH5,FQ_GH7}/seed_{2026102501,2026102502}/{summary.json,manifest.json,global.json,qualification.json,local_candidates.json,joint_spectra.npz}` and `work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v1/code/config.json`.
- Output: `work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v1/analysis_01/inverse_audit.json`.
- Runtime used for verification: local Python 3 with NumPy and Matplotlib; exact versions are printed by `python --version` and `python -c "import numpy, matplotlib; print(numpy.__version__, matplotlib.__version__)"`.
- The script reports per-parameter difference from the generating values only after both observations and candidates were already sealed; it also reports residual summaries by ROI and whether all spectral arrays are finite.
- Outputs are `inverse_audit.json` and `inverse_residuals.png` in `analysis_01/`. The plot shows all five ROI residuals for each case/seed (seed 1 uses a tight ±0.001 vertical range to make its small residual structure visible).
- The audit JSON and plot are derived summaries, not replacements for the original NPZ, candidates, logs, manifests, or qualification records. No result files are overwritten.
