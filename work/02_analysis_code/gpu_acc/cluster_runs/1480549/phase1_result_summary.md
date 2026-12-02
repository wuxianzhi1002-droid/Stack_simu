# V10 Phase 1 RTX5090 strict TMM result

- Overall: **PASS**
- GPU: NVIDIA GeForce RTX 5090
- Visible GPU count: 1
- NVIDIA driver: 580.82.07
- CUDA runtime: 12.9
- CuPy: 13.6.0
- Python: 3.11.16 | packaged by conda-forge | (main, Aug 21 2026, 22:44:51) [GCC 14.4.0]
- Peak CuPy memory pool: 2.772 GiB

| B | GPU kernel (s) | GPU total (s) | Throughput (candidate/s) | Speedup vs existing CPU | RMSE | Max abs | NaN/Inf |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.003307 | 0.003413 | 292.992 | 102.40x | 2.689e-16 | 1.443e-15 | 0 |
| 7 | 0.003310 | 0.003636 | 1925.216 | 611.23x | 2.839e-16 | 1.610e-15 | 0 |
| 13 | 0.004472 | 0.004954 | 2624.241 | 836.54x | 2.930e-16 | 1.665e-15 | 0 |
| 32 | 0.011367 | 0.012471 | 2565.991 | 834.63x | 4.611e-14 | 3.861e-13 | 0 |
| 64 | 0.025506 | 0.027831 | 2299.633 | 772.19x | 3.658e-14 | 3.861e-13 | 0 |

## Acceptance

- RMSE <= 1.0e-10
- max abs <= 1.0e-08
- NaN/Inf = 0
- Exactly one GPU visible to CuPy
- Partition = gpu_5090

## Scope

No ILS, Jacobian, optimizer, global search, JAX, autodiff or multi-GPU work is included.
