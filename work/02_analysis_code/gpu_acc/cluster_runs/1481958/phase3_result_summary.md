# V10 Phase 3 RTX5090 center-difference batch Jacobian result

- Overall: **PASS**
- GPU: NVIDIA GeForce RTX 5090
- Cases: 20
- Perturbation batch: B=13 (base + six positive perturbations + six negative perturbations)
- CPU Jacobian total: 11.425525 s
- GPU Jacobian total: 0.102193 s
- CPU/GPU speedup: 111.80x
- CPU mean per Jacobian: 0.571276 s
- GPU mean per Jacobian: 5.110 ms
- Peak CuPy memory pool: 0.315 GiB

| Column | Max relative L2 error | Min cosine similarity | Max abs difference | Undefined zero-reference cases |
|---|---:|---:|---:|---:|
| Air | 1.180e-10 | 1.000000000000 | 2.672e-08 | 0 |
| HSQ | 1.251e-09 | 1.000000000000 | 1.904e-10 | 0 |
| PSS | 1.219e-09 | 1.000000000000 | 2.167e-10 | 0 |
| SOC | 1.132e-09 | 1.000000000000 | 1.652e-10 | 0 |
| TiO2 | 4.442e-10 | 1.000000000000 | 2.064e-10 | 0 |
| Angle | 1.689e-06 | 1.000000000000 | 3.435e-06 | 1 |

## Timing contract

GPU total includes host batch construction, one B=13 H2D+strict response+D2H call, host Jacobian assembly, and ends with explicit synchronize.

## Scope

No strict response, ILS, parameter, residual or scipy least_squares changes. No optimizer integration, JAX, autodiff or Phase 4.
