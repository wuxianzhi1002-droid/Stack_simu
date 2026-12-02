# Phase 4 single-NPZ GPU local optimizer integration

Runs exactly one fixed clean NPZ. CPU uses the formal V10 strict local least-squares path with SciPy internal 2-point Jacobian. GPU uses the frozen strict response and validated B=13 physical center difference transformed into the exact formal solver coordinates. SciPy least_squares remains on CPU.

Default submission targets `gpu_5090`; a pending job falls back to `gpu_4090` after 600 seconds when `sinfo` reports availability. Hardware constants remain resident on GPU.

```bash
bash phase4_cluster.sh submit
bash phase4_cluster.sh status
bash phase4_cluster.sh result
bash phase4_cluster.sh cancel
```

No global GPU search, dataset batch, JAX, autodiff, multi-GPU, formal V10 edit, or later phase is included.

## First single-NPZ execution

- Completed job: `1482539` on RTX 4090 after the 5090 600-second fallback policy.
- Initial residual and B=13 Jacobian numerical closure: PASS.
- Both CPU and GPU optimizers converged with the same `ftol` status.
- Strict endpoint equivalence: FAIL; the declared final-response RMSE gate was not relaxed.
- Warm optimizer speedup: 16.54x; cold single-NPZ speedup including GPU setup/warmup: 1.07x.
- Full trajectory audit is in `cluster_runs/1482539/phase4_result.json` and `phase4_result_summary.md`.

The endpoint separation is consistent with the previously measured Air-Angle flat valley, but Phase 4 is not marked PASS because strict final-response equivalence was not met. No dataset batch or later phase was started.
