# Post-run output audit (v1)

This independent helper reads the completed `oap_tilt_default_20261026_v2` result package and writes only small audit summaries under `work/04_results_and_datasets/oap_tilt_default_20261026_v2/run_20261026_01/analysis_01/`. It does not run the optical model, GPU kernels, or optimizer. It does not edit the frozen v2 package.

## Environment and command

- Local Python with NumPy; the original cloud production environment was Python 3.11.17, NumPy 1.26.4, SciPy 1.17.1, CuPy 13.6.0, FINUFFT 2.5.1, CUFINUFFT 2.5.1.
- From the repository root: `python work/02_analysis_code/oap_tilt_default_20261026_postprocess_v1/audit_completed_run.py --verify-remote`
- `--verify-remote` uses read-only SSH through `GPU-cloud4090` and compares SHA256 for every file under remote `output/` and `block_01/` against the collected local copy. Omit it for a local-only audit.

## Inputs and outputs

- Frozen v2 configuration/package: `work/02_analysis_code/oap_tilt_default_20261026_v2/`.
- Collected run: `work/04_results_and_datasets/oap_tilt_default_20261026_v2/run_20261026_01/cloud_run_20261026_01/`.
- Audit outputs: the next unused `analysis_NN/verification_summary.json` and `analysis_NN/roi_residual_metrics.csv` (the first run wrote `analysis_01/`).
- The known generation values are read only after the optimizer outputs are complete, for posterior scoring; they are not fed into either inverse run.

The report distinguishes transfer/file integrity and array closure from the failed scientific gates. A successful audit is not evidence of global inverse convergence, uniqueness, experimental accuracy, or actual apparatus qualification.
