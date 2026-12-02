# Phase 5 formal V10 GPU local-fit integration: first 10 NPZ

- Overall: **PASS**
- Effective backend: `gpu`
- Selected/completed: `10/10`
- GPU optimization successes: `10/10`
- Same-parameter CPU/GPU closure passes: `10/10`
- One GPU backend initialization: `1`
- Total measured 10-NPZ runtime: `252.639 s`
- Mean/median optimizer runtime per NPZ: `6.275` / `5.645 s`
- Total GPU optimizer runtime: `62.749 s`
- Effective throughput: `2.375 NPZ/min`
- Measured projection for 401 NPZ: `7283.035 s` (`2.023 h`)
- Process/CUDA startup: `17.109 s`; backend init: `47.598 s`; first warmup: `8.126 s`
- Existing CPU baseline local optimizer: `67.609 s`; startup-amortized Phase 5 GPU mean per local attempt: `1.695 s`; reference speedup: `39.89x`

## Per-NPZ results

| # | filename | success | exact RMSE | closure RMSE | max abs | batches | hits/misses | optimizer s | Air error nm | film MAE nm | angle error deg |
|---:|---|:---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | `static_spectrum_absolute_accuracy_in_spec_r0000_seed46260825.npz` | True | 1.490e-02 | 2.618e-16 | 8.882e-16 | 368 | 349/368 | 9.775 | -4.368 | 5.026 | 0.1 |
| 2 | `static_spectrum_absolute_accuracy_in_spec_r0001_seed46260826.npz` | True | 1.193e-02 | 2.155e-16 | 8.882e-16 | 891 | 822/891 | 10.039 | -1.898 | 5.058 | 0.1 |
| 3 | `static_spectrum_absolute_accuracy_in_spec_r0002_seed46260827.npz` | True | 1.477e-02 | 2.300e-16 | 1.110e-15 | 333 | 258/333 | 3.357 | 6.440 | 4.410 | 0.000209692 |
| 4 | `static_spectrum_absolute_accuracy_in_spec_r0003_seed46260828.npz` | True | 1.715e-02 | 2.257e-16 | 1.110e-15 | 620 | 512/620 | 5.400 | 15.410 | 7.456 | 5.93595e-05 |
| 5 | `static_spectrum_absolute_accuracy_in_spec_r0004_seed46260829.npz` | True | 1.351e-02 | 1.062e-13 | 3.501e-13 | 469 | 395/469 | 4.072 | 11.845 | 6.826 | -6.3418e-05 |
| 6 | `static_spectrum_absolute_accuracy_in_spec_r0005_seed46260830.npz` | True | 9.750e-03 | 2.177e-16 | 8.882e-16 | 1027 | 804/1027 | 8.904 | 7.164 | 5.903 | -0.000202391 |
| 7 | `static_spectrum_absolute_accuracy_in_spec_r0006_seed46260831.npz` | True | 1.359e-02 | 2.798e-16 | 8.882e-16 | 527 | 483/527 | 4.689 | -2.395 | 5.022 | 0.1 |
| 8 | `static_spectrum_absolute_accuracy_in_spec_r0007_seed46260832.npz` | True | 8.461e-03 | 2.492e-16 | 9.992e-16 | 667 | 542/667 | 5.890 | 2.791 | 4.511 | -0.000349311 |
| 9 | `static_spectrum_absolute_accuracy_in_spec_r0008_seed46260833.npz` | True | 1.450e-02 | 2.174e-16 | 8.882e-16 | 355 | 295/355 | 3.109 | 8.688 | 5.528 | 7.4969e-05 |
| 10 | `static_spectrum_absolute_accuracy_in_spec_r0009_seed46260834.npz` | True | 1.215e-02 | 2.249e-16 | 9.992e-16 | 866 | 694/866 | 7.514 | 5.448 | 5.440 | -0.000172313 |

## Scientific abnormal cases

- Boundary-hit cases: `10/10`. Same-parameter CPU/GPU closure still passes for these cases, so they are inversion/optimization issues rather than GPU-kernel failures.
- Case 1 `static_spectrum_absolute_accuracy_in_spec_r0000_seed46260825.npz`: boundary hits `['PSS', 'Angle']`; Air error `-4.368 nm`; film MAE `5.026 nm`; angle error `0.1 deg`.
- Case 2 `static_spectrum_absolute_accuracy_in_spec_r0001_seed46260826.npz`: boundary hits `['PSS', 'Angle']`; Air error `-1.898 nm`; film MAE `5.058 nm`; angle error `0.1 deg`.
- Case 3 `static_spectrum_absolute_accuracy_in_spec_r0002_seed46260827.npz`: boundary hits `['PSS']`; Air error `6.440 nm`; film MAE `4.410 nm`; angle error `0.000209692 deg`.
- Case 4 `static_spectrum_absolute_accuracy_in_spec_r0003_seed46260828.npz`: boundary hits `['PSS', 'SOC']`; Air error `15.410 nm`; film MAE `7.456 nm`; angle error `5.93595e-05 deg`.
- Case 5 `static_spectrum_absolute_accuracy_in_spec_r0004_seed46260829.npz`: boundary hits `['PSS', 'SOC']`; Air error `11.845 nm`; film MAE `6.826 nm`; angle error `-6.3418e-05 deg`.
- Case 6 `static_spectrum_absolute_accuracy_in_spec_r0005_seed46260830.npz`: boundary hits `['PSS']`; Air error `7.164 nm`; film MAE `5.903 nm`; angle error `-0.000202391 deg`.
- Case 7 `static_spectrum_absolute_accuracy_in_spec_r0006_seed46260831.npz`: boundary hits `['PSS', 'Angle']`; Air error `-2.395 nm`; film MAE `5.022 nm`; angle error `0.1 deg`.
- Case 8 `static_spectrum_absolute_accuracy_in_spec_r0007_seed46260832.npz`: boundary hits `['PSS']`; Air error `2.791 nm`; film MAE `4.511 nm`; angle error `-0.000349311 deg`.
- Case 9 `static_spectrum_absolute_accuracy_in_spec_r0008_seed46260833.npz`: boundary hits `['PSS']`; Air error `8.688 nm`; film MAE `5.528 nm`; angle error `7.4969e-05 deg`.
- Case 10 `static_spectrum_absolute_accuracy_in_spec_r0009_seed46260834.npz`: boundary hits `['PSS']`; Air error `5.448 nm`; film MAE `5.440 nm`; angle error `-0.000172313 deg`.

## Acceptance

- A, all optimizations complete without GPU/runtime failure: `True`
- B, all same-parameter strict closures pass: `True`
- C, formal semantics/freeze guards pass: `True`
- D/E, backend reused and initialized once: `True/True`
- F, final CPU strict verification recorded for every case: `True`
- G, materially faster than existing CPU local baseline after amortization: `True`

CPU/GPU optimizer endpoint equality is not an acceptance criterion. Scientifically poor fits are reported as inversion issues when same-parameter strict closure passes.

## Scope

Exactly the first 10 valid sorted NPZ files were processed in one Python process. No 401-NPZ run, JAX, autodiff, multi-GPU, parameter change, physics change, or formal V10 source edit was performed.
