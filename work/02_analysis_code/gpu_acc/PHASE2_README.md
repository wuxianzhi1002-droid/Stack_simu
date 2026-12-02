# V10 GPU Phase 2: strict ILS / spectrometer response

Phase 1 is frozen by `PHASE1_FREEZE_MANIFEST.json` and verified before every Phase 2 GPU job.

Phase 2 implements only:

- frozen strict TMM;
- nominal source envelope, optical throughput, QE and photon-energy weighting;
- Gaussian ILS with the formal V10 `sigma`, `truncate=4`, and `mode=nearest` contract;
- fixed reported-axis linear sampling;
- sample/reference exposure normalization.

It deliberately does not implement Jacobians, change `scipy.least_squares`, integrate an optimizer, add JAX/autodiff, accelerate global search, or use multiple GPUs.

Cluster commands:

```bash
bash phase2_cluster.sh submit
bash phase2_cluster.sh status
bash phase2_cluster.sh result
bash phase2_cluster.sh cancel
```

All computation is submitted to `gpu_5090`; the login node only manages files, validates imports/syntax, and submits or inspects jobs.
