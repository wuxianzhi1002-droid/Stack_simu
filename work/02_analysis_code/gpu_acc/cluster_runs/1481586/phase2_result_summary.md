# V10 Phase 2 RTX5090 strict spectrometer-response result

- Overall: **PASS**
- GPU: NVIDIA GeForce RTX 5090
- Visible GPU count: 1
- NVIDIA driver: 580.82.07
- CUDA runtime: 12.9
- CuPy: 13.6.0
- Peak CuPy memory pool: 2.738 GiB

| B | GPU response (s) | End-to-end (s) | Throughput (candidate/s) | Speedup vs CPU | RMSE | Max abs | NaN/Inf |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.003620 | 0.003772 | 265.092 | 79.70x | 2.137e-16 | 8.882e-16 | 0 |
| 7 | 0.003628 | 0.003803 | 1840.686 | 557.66x | 2.189e-16 | 9.992e-16 | 0 |
| 13 | 0.004552 | 0.004721 | 2753.405 | 784.82x | 2.261e-16 | 1.110e-15 | 0 |
| 32 | 0.011524 | 0.011791 | 2713.845 | 807.57x | 3.617e-14 | 3.420e-13 | 0 |
| 64 | 0.025693 | 0.026080 | 2454.032 | 819.10x | 2.869e-14 | 3.420e-13 | 0 |

## Timing

Every interval ends with explicit synchronize; total_s is contiguous H2D + strict response + D2H.

## Acceptance

- RMSE <= 1.0e-10
- max abs <= 1.0e-08
- NaN/Inf = 0
- Exactly one GPU visible
- Partition = gpu_5090

## Scope

Strict TMM plus nominal source, throughput, QE, photon weighting, Gaussian ILS, fixed reported-axis sampling and sample/reference exposure normalization only. No Jacobian, scipy least_squares changes, optimizer integration, JAX, autodiff, global search or multi-GPU.
