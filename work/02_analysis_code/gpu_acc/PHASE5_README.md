# Phase 5 formal V10 GPU local-fit integration

This phase uses the unchanged formal V10 `fit_measurement` workflow for deterministic Latin-hypercube initialization, CPU global differential evolution, evolved-candidate selection, eight local starts, convergence filtering, ranking, final diagnostics, seed handling, and truth isolation.

Only the local `scipy.optimize.least_squares` residual/Jacobian callbacks are adapted to the validated GPU strict response and B=13 center difference. Residual and Jacobian at the exact same solver vector share one B=13 batch through an exact byte-key, one-entry cache. No approximate cache matching is used.

The formal supported `fast_no_ils` global candidate generator is used with production-size settings (`popsize=8`, `maxiter=40`); all local fitting, ranking and final verification remain strict 0.002 nm + Gaussian ILS.

The first run is locked to the sorted first 10 valid NPZ files in one Python process and one GPU backend. Every final GPU solution receives a fresh CPU strict verification at the identical parameter vector. CPU/GPU optimizer endpoint equality is not an acceptance criterion.

```bash
bash phase5_cluster.sh submit
bash phase5_cluster.sh status
bash phase5_cluster.sh result
bash phase5_cluster.sh cancel
```

GPU fallback is disabled inside the numerical runner. Queue fallback from 5090 to 4090 occurs only after a job remains pending for 600 seconds. No 401-NPZ run is launched automatically.

## First deterministic 10-NPZ execution

- Job: `1484628`, RTX 4090, `COMPLETED ExitCode=0`.
- Selection: sorted first 10 valid files (`absolute_accuracy_in_spec_r0000` through `r0009`); no invalid files skipped.
- Optimizer success and same-parameter closure: `10/10` and `10/10`.
- Maximum CPU/GPU closure RMSE / max abs: `1.062e-13` / `3.501e-13`; NaN/Inf: `0`.
- One backend, unchanged resident GPU array pointers, `6123` actual B=13 batches and `5154` exact-key cache hits.
- Total measured runtime: `252.639 s`; GPU local optimizer total: `62.749 s`; throughput: `2.375 NPZ/min`.
- Startup/backend/warmup: `17.109 / 47.598 / 8.126 s`.
- Measured projection for 401 files: `7283.035 s` (`2.023 h`), but the 401-file run was not launched.
- All 10 fits hit the PSS boundary; cases 1, 2 and 7 also hit the Angle upper bound. These are recorded as inversion issues because identical-parameter CPU/GPU closure passes.

Results are frozen in `cluster_runs/1484628/phase5_10npz_results.json`, `phase5_10npz_table.csv`, and `phase5_10npz_summary.md`.
