# Phase 3 Jacobian identifiability diagnostics

This is a diagnostic-only extension of the frozen, formally passed Phase 3 implementation (JOBID 1481958). It does not modify the strict forward/response, ILS, residual, parameter definition, bounds, center-difference step, optimizer, or formal V10.

## Outputs

For the 20 frozen Phase 3 cases and a separate 19-point near-zero angle sweep, the RTX5090 job writes:

- `phase3_identifiability.json`: parameters, column norms, full 6x6 normalized column-correlation matrices, singular values, `cond(J)`, reference `cond(J^T J)`, numerical rank, Air-Angle correlation and CPU/GPU Angle closure metrics;
- `phase3_identifiability_jacobians.npz`: complete CPU and GPU Jacobians for every formal case and sweep point;
- `phase3_identifiability_summary.md`: conclusions separated into GPU consistency, Angle sensitivity, Air-Angle correlation and overall conditioning;
- `phase3_identifiability_figures/`: the five requested PNG figures.

The angle sweep is diagnostic only. Its other five parameters are fixed to the clean center case, and its angles are exactly `0`, `?1e-5`, `?3e-5`, `?1e-4`, `?3e-4`, `?1e-3`, `?3e-3`, `?1e-2`, `?3e-2`, `?1e-1` degrees.

## Cluster use

Run these commands from the `gpu_acc` project directory on the login node:

```bash
bash phase3_identifiability_cluster.sh submit
bash phase3_identifiability_cluster.sh status
bash phase3_identifiability_cluster.sh result
bash phase3_identifiability_cluster.sh cancel
```

Only the submitted Slurm job performs Jacobian calculations or plotting. The login-node scripts only submit, inspect, collect, or cancel.

No `scipy.least_squares`, optimizer integration, JAX, autodiff, or Phase 4 is included.
## Automatic GPU fallback

The default submission targets `gpu_5090`. If it remains pending for 10 minutes, a lightweight login-node monitor queries `sinfo`; when `gpu_4090` has an available card, it cancels only the still-pending job and resubmits it to `gpu_4090`. A running job is never switched. Set `TMM_GPU_FALLBACK_WAIT_SECONDS` to override the 600-second default, or set `TMM_GPU_PARTITION=gpu_4090` to select 4090 immediately. Hardware-specific benchmarks should explicitly lock their required partition.

