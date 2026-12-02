# V10 GPU Phase 3: six-parameter center-difference batch Jacobian

Phase 1 and Phase 2 are frozen and verified before every Phase 3 job.

For one six-parameter vector, Phase 3 constructs exactly one `(13, 6)` batch:

1. base;
2. six positive perturbations;
3. six negative perturbations.

It reuses the formal V10 step and boundary contract and the frozen Phase 2 strict response. Validation uses 20 deterministic parameter sets and reports every Jacobian column's relative L2 error, cosine similarity and maximum absolute difference, plus total CPU/GPU runtime and speedup.

```bash
bash phase3_cluster.sh submit
bash phase3_cluster.sh status
bash phase3_cluster.sh result
bash phase3_cluster.sh cancel
```

No `scipy.least_squares` integration or modification, optimizer wiring, JAX, autodiff, or Phase 4 is included.
