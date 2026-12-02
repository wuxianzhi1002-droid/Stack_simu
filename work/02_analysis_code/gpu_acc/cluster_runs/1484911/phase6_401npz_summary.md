# Phase 6 formal V10 GPU local-fit integration: full 401 NPZ

- Overall: **FAIL**
- Effective backend: `gpu`
- Selected/completed: `401/46`
- GPU optimization successes: `45/401`
- Same-parameter CPU/GPU closure passes: `45/401`
- One GPU backend initialization: `1`
- Total measured 401-NPZ runtime: `952.439 s`
- Mean/median optimizer runtime per NPZ: `10.574` / `5.562 s`
- Total GPU optimizer runtime: `475.817 s`
- Effective throughput: `2.898 NPZ/min`
- Measured projection for 401 NPZ: `7843.688 s` (`2.179 h`)
- Process/CUDA startup: `17.451 s`; backend init: `34.196 s`; first warmup: `7.841 s`
- Existing CPU baseline local optimizer: `67.609 s`; startup-amortized Phase 5 GPU mean per local attempt: `1.487 s`; reference speedup: `45.47x`

## Per-NPZ results

| # | filename | success | exact RMSE | closure RMSE | max abs | batches | hits/misses | optimizer s | Air error nm | film MAE nm | angle error deg |
|---:|---|:---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | `static_spectrum_absolute_accuracy_in_spec_r0000_seed46260825.npz` | True | 1.490e-02 | 2.618e-16 | 8.882e-16 | 368 | 349/368 | 3.411 | -4.368 | 5.026 | 0.1 |
| 2 | `static_spectrum_absolute_accuracy_in_spec_r0001_seed46260826.npz` | True | 1.193e-02 | 2.155e-16 | 8.882e-16 | 891 | 822/891 | 10.190 | -1.898 | 5.058 | 0.1 |
| 3 | `static_spectrum_absolute_accuracy_in_spec_r0002_seed46260827.npz` | True | 1.477e-02 | 2.300e-16 | 1.110e-15 | 333 | 258/333 | 3.400 | 6.440 | 4.410 | 0.000209692 |
| 4 | `static_spectrum_absolute_accuracy_in_spec_r0003_seed46260828.npz` | True | 1.715e-02 | 2.257e-16 | 1.110e-15 | 620 | 512/620 | 6.675 | 15.410 | 7.456 | 5.93595e-05 |
| 5 | `static_spectrum_absolute_accuracy_in_spec_r0004_seed46260829.npz` | True | 1.351e-02 | 1.062e-13 | 3.501e-13 | 469 | 395/469 | 5.015 | 11.845 | 6.826 | -6.3418e-05 |
| 6 | `static_spectrum_absolute_accuracy_in_spec_r0005_seed46260830.npz` | True | 9.750e-03 | 2.177e-16 | 8.882e-16 | 1027 | 804/1027 | 11.651 | 7.164 | 5.903 | -0.000202391 |
| 7 | `static_spectrum_absolute_accuracy_in_spec_r0006_seed46260831.npz` | True | 1.359e-02 | 2.798e-16 | 8.882e-16 | 527 | 483/527 | 6.160 | -2.395 | 5.022 | 0.1 |
| 8 | `static_spectrum_absolute_accuracy_in_spec_r0007_seed46260832.npz` | True | 8.461e-03 | 2.492e-16 | 9.992e-16 | 667 | 542/667 | 6.985 | 2.791 | 4.511 | -0.000349311 |
| 9 | `static_spectrum_absolute_accuracy_in_spec_r0008_seed46260833.npz` | True | 1.450e-02 | 2.174e-16 | 8.882e-16 | 355 | 295/355 | 3.674 | 8.688 | 5.528 | 7.4969e-05 |
| 10 | `static_spectrum_absolute_accuracy_in_spec_r0009_seed46260834.npz` | True | 1.215e-02 | 2.249e-16 | 9.992e-16 | 866 | 694/866 | 9.837 | 5.448 | 5.440 | -0.000172313 |
| 11 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0000_seed48260825.npz` | True | 6.141e-02 | 2.275e-16 | 9.992e-16 | 264 | 210/264 | 3.023 | -24.475 | 5.710 | -0.000171776 |
| 12 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0001_seed48260826.npz` | True | 5.300e-02 | 2.160e-16 | 8.882e-16 | 327 | 277/327 | 3.886 | 27.356 | 6.941 | 0.00026089 |
| 13 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0002_seed48260827.npz` | True | 5.561e-02 | 2.290e-16 | 9.992e-16 | 274 | 229/274 | 3.474 | -22.726 | 6.539 | 0.000190653 |
| 14 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0003_seed48260828.npz` | True | 3.204e-02 | 2.407e-16 | 9.992e-16 | 352 | 286/352 | 3.981 | -5.215 | 4.890 | 0.0133116 |
| 15 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0004_seed48260829.npz` | True | 6.185e-02 | 2.276e-16 | 9.992e-16 | 397 | 359/397 | 4.400 | 22.937 | 8.695 | 0.0011414 |
| 16 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0005_seed48260830.npz` | True | 4.903e-02 | 2.161e-16 | 9.992e-16 | 436 | 359/436 | 4.674 | 25.747 | 7.541 | 5.07522e-06 |
| 17 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0006_seed48260831.npz` | True | 4.104e-02 | 1.088e-13 | 3.650e-13 | 136 | 117/136 | 1.716 | -18.783 | 7.670 | -8.4004e-05 |
| 18 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0007_seed48260832.npz` | True | 5.048e-02 | 2.300e-16 | 1.110e-15 | 487 | 425/487 | 5.327 | 22.330 | 8.617 | -8.60886e-05 |
| 19 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0008_seed48260833.npz` | True | 5.818e-02 | 2.372e-16 | 8.882e-16 | 275 | 239/275 | 3.317 | 26.653 | 7.438 | -0.000112934 |
| 20 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0009_seed48260834.npz` | True | 6.432e-02 | 1.198e-13 | 3.778e-13 | 146 | 128/146 | 1.672 | 28.289 | 6.950 | -5.84752e-06 |
| 21 | `static_spectrum_absolute_accuracy_spec_limit_r0000_seed47260825.npz` | True | 3.543e-02 | 2.352e-16 | 8.882e-16 | 407 | 321/407 | 4.314 | 0.399 | 2.946 | 2.40521e-06 |
| 22 | `static_spectrum_absolute_accuracy_spec_limit_r0001_seed47260826.npz` | True | 3.400e-02 | 1.078e-13 | 3.513e-13 | 346 | 292/346 | 3.106 | 22.181 | 8.202 | -9.45037e-05 |
| 23 | `static_spectrum_absolute_accuracy_spec_limit_r0002_seed47260827.npz` | True | 3.663e-02 | 2.105e-16 | 8.882e-16 | 369 | 313/369 | 3.568 | 23.342 | 7.919 | 0.000306309 |
| 24 | `static_spectrum_absolute_accuracy_spec_limit_r0003_seed47260828.npz` | True | 2.320e-02 | 2.363e-16 | 9.992e-16 | 848 | 713/848 | 9.956 | 18.028 | 7.930 | 1.20984e-05 |
| 25 | `static_spectrum_absolute_accuracy_spec_limit_r0004_seed47260829.npz` | True | 3.076e-02 | 2.341e-16 | 1.110e-15 | 235 | 196/235 | 2.486 | 20.771 | 8.457 | 6.12976e-05 |
| 26 | `static_spectrum_absolute_accuracy_spec_limit_r0005_seed47260830.npz` | True | 2.081e-02 | 2.270e-16 | 9.992e-16 | 146 | 110/146 | 1.492 | 4.713 | 5.652 | 8.69451e-06 |
| 27 | `static_spectrum_absolute_accuracy_spec_limit_r0006_seed47260831.npz` | True | 2.405e-02 | 2.136e-16 | 9.992e-16 | 239 | 183/239 | 2.168 | -2.182 | 4.937 | -0.00160478 |
| 28 | `static_spectrum_absolute_accuracy_spec_limit_r0007_seed47260832.npz` | True | 2.447e-02 | 2.811e-16 | 8.882e-16 | 700 | 660/700 | 7.991 | -3.293 | 6.202 | 0.1 |
| 29 | `static_spectrum_absolute_accuracy_spec_limit_r0008_seed47260833.npz` | True | 3.347e-02 | 2.290e-16 | 8.882e-16 | 563 | 526/563 | 6.478 | -12.120 | 6.352 | -0.0935156 |
| 30 | `static_spectrum_absolute_accuracy_spec_limit_r0009_seed47260834.npz` | True | 2.440e-02 | 2.388e-16 | 9.992e-16 | 301 | 255/301 | 2.870 | 17.728 | 7.886 | -0.000237223 |
| 31 | `static_spectrum_absolute_accuracy_typical_r0000_seed45260825.npz` | True | 6.144e-03 | 1.216e-13 | 3.696e-13 | 524 | 427/524 | 5.562 | 6.068 | 4.727 | -2.81283e-06 |
| 32 | `static_spectrum_absolute_accuracy_typical_r0001_seed45260826.npz` | True | 4.937e-03 | 2.257e-16 | 9.992e-16 | 1260 | 1129/1260 | 13.501 | 2.886 | 5.097 | 0.1 |
| 33 | `static_spectrum_absolute_accuracy_typical_r0002_seed45260827.npz` | True | 6.503e-03 | 2.523e-16 | 9.992e-16 | 1203 | 1118/1203 | 13.347 | -0.228 | 5.089 | 0.1 |
| 34 | `static_spectrum_absolute_accuracy_typical_r0003_seed45260828.npz` | True | 7.128e-03 | 2.140e-16 | 9.992e-16 | 799 | 623/799 | 8.370 | 7.090 | 5.276 | 2.5189e-05 |
| 35 | `static_spectrum_absolute_accuracy_typical_r0004_seed45260829.npz` | True | 6.892e-03 | 2.243e-16 | 8.882e-16 | 1137 | 901/1137 | 12.314 | 1.955 | 4.471 | 0.00281702 |
| 36 | `static_spectrum_absolute_accuracy_typical_r0005_seed45260830.npz` | True | 7.215e-03 | 2.477e-16 | 9.992e-16 | 1144 | 1066/1144 | 12.277 | 1.904 | 5.086 | 0.1 |
| 37 | `static_spectrum_absolute_accuracy_typical_r0006_seed45260831.npz` | True | 6.273e-03 | 2.306e-16 | 8.882e-16 | 1462 | 1378/1462 | 17.087 | 0.114 | 5.100 | 0.1 |
| 38 | `static_spectrum_absolute_accuracy_typical_r0007_seed45260832.npz` | True | 7.464e-03 | 2.226e-16 | 9.992e-16 | 902 | 729/902 | 10.606 | 7.416 | 5.426 | 0.00024923 |
| 39 | `static_spectrum_absolute_accuracy_typical_r0008_seed45260833.npz` | True | 5.636e-03 | 1.055e-13 | 3.245e-13 | 431 | 342/431 | 4.510 | 5.525 | 4.589 | -3.91053e-05 |
| 40 | `static_spectrum_absolute_accuracy_typical_r0009_seed45260834.npz` | True | 4.391e-03 | 2.216e-16 | 8.882e-16 | 833 | 739/833 | 8.631 | 1.482 | 5.097 | 0.1 |
| 41 | `static_spectrum_angle_in_spec_r0000_seed22260825.npz` | True | 1.164e-05 | 2.234e-16 | 7.772e-16 | 3463 | 2846/3463 | 40.079 | 0.256 | 0.001 | -0.0343829 |
| 42 | `static_spectrum_angle_in_spec_r0001_seed22260826.npz` | True | 1.171e-05 | 2.155e-16 | 8.882e-16 | 4217 | 3234/4217 | 47.906 | -0.045 | 0.007 | -0.0091403 |
| 43 | `static_spectrum_angle_in_spec_r0002_seed22260827.npz` | True | 1.184e-05 | 2.674e-16 | 8.882e-16 | 4097 | 3305/4097 | 44.504 | 0.350 | 0.001 | -0.0360681 |
| 44 | `static_spectrum_angle_in_spec_r0003_seed22260828.npz` | True | 1.205e-05 | 2.143e-16 | 8.882e-16 | 4210 | 3120/4210 | 45.823 | -0.009 | 0.003 | -0.000922532 |
| 45 | `static_spectrum_angle_in_spec_r0004_seed22260829.npz` | True | 1.174e-05 | 2.170e-16 | 9.992e-16 | 4016 | 3375/4016 | 44.403 | -0.050 | 0.004 | -0.0114415 |
| 46 | `static_spectrum_angle_in_spec_r0005_seed22260830.npz` | None | nan | nan | nan | None | None/None | nan | nan | nan | nan |

## Scientific abnormal cases

- Boundary-hit cases: `39/46`. Same-parameter CPU/GPU closure still passes for these cases, so they are inversion/optimization issues rather than GPU-kernel failures.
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
- Case 11 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0000_seed48260825.npz`: boundary hits `['SOC']`; Air error `-24.475 nm`; film MAE `5.710 nm`; angle error `-0.000171776 deg`.
- Case 12 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0001_seed48260826.npz`: boundary hits `['HSQ', 'PSS']`; Air error `27.356 nm`; film MAE `6.941 nm`; angle error `0.00026089 deg`.
- Case 13 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0002_seed48260827.npz`: boundary hits `['SOC']`; Air error `-22.726 nm`; film MAE `6.539 nm`; angle error `0.000190653 deg`.
- Case 14 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0003_seed48260828.npz`: boundary hits `['PSS']`; Air error `-5.215 nm`; film MAE `4.890 nm`; angle error `0.0133116 deg`.
- Case 15 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0004_seed48260829.npz`: boundary hits `['HSQ', 'PSS', 'SOC']`; Air error `22.937 nm`; film MAE `8.695 nm`; angle error `0.0011414 deg`.
- Case 16 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0005_seed48260830.npz`: boundary hits `['HSQ', 'PSS']`; Air error `25.747 nm`; film MAE `7.541 nm`; angle error `5.07522e-06 deg`.
- Case 17 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0006_seed48260831.npz`: boundary hits `['PSS', 'SOC']`; Air error `-18.783 nm`; film MAE `7.670 nm`; angle error `-8.4004e-05 deg`.
- Case 18 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0007_seed48260832.npz`: boundary hits `['HSQ', 'PSS', 'SOC']`; Air error `22.330 nm`; film MAE `8.617 nm`; angle error `-8.60886e-05 deg`.
- Case 19 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0008_seed48260833.npz`: boundary hits `['HSQ', 'PSS']`; Air error `26.653 nm`; film MAE `7.438 nm`; angle error `-0.000112934 deg`.
- Case 20 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0009_seed48260834.npz`: boundary hits `['HSQ', 'PSS']`; Air error `28.289 nm`; film MAE `6.950 nm`; angle error `-5.84752e-06 deg`.
- Case 22 `static_spectrum_absolute_accuracy_spec_limit_r0001_seed47260826.npz`: boundary hits `['HSQ', 'PSS']`; Air error `22.181 nm`; film MAE `8.202 nm`; angle error `-9.45037e-05 deg`.
- Case 23 `static_spectrum_absolute_accuracy_spec_limit_r0002_seed47260827.npz`: boundary hits `['HSQ', 'PSS']`; Air error `23.342 nm`; film MAE `7.919 nm`; angle error `0.000306309 deg`.
- Case 24 `static_spectrum_absolute_accuracy_spec_limit_r0003_seed47260828.npz`: boundary hits `['PSS', 'SOC']`; Air error `18.028 nm`; film MAE `7.930 nm`; angle error `1.20984e-05 deg`.
- Case 25 `static_spectrum_absolute_accuracy_spec_limit_r0004_seed47260829.npz`: boundary hits `['HSQ', 'PSS', 'SOC']`; Air error `20.771 nm`; film MAE `8.457 nm`; angle error `6.12976e-05 deg`.
- Case 26 `static_spectrum_absolute_accuracy_spec_limit_r0005_seed47260830.npz`: boundary hits `['PSS', 'SOC']`; Air error `4.713 nm`; film MAE `5.652 nm`; angle error `8.69451e-06 deg`.
- Case 27 `static_spectrum_absolute_accuracy_spec_limit_r0006_seed47260831.npz`: boundary hits `['PSS']`; Air error `-2.182 nm`; film MAE `4.937 nm`; angle error `-0.00160478 deg`.
- Case 28 `static_spectrum_absolute_accuracy_spec_limit_r0007_seed47260832.npz`: boundary hits `['PSS', 'SOC', 'Angle']`; Air error `-3.293 nm`; film MAE `6.202 nm`; angle error `0.1 deg`.
- Case 29 `static_spectrum_absolute_accuracy_spec_limit_r0008_seed47260833.npz`: boundary hits `['SOC']`; Air error `-12.120 nm`; film MAE `6.352 nm`; angle error `-0.0935156 deg`.
- Case 30 `static_spectrum_absolute_accuracy_spec_limit_r0009_seed47260834.npz`: boundary hits `['PSS', 'SOC']`; Air error `17.728 nm`; film MAE `7.886 nm`; angle error `-0.000237223 deg`.
- Case 31 `static_spectrum_absolute_accuracy_typical_r0000_seed45260825.npz`: boundary hits `['PSS']`; Air error `6.068 nm`; film MAE `4.727 nm`; angle error `-2.81283e-06 deg`.
- Case 32 `static_spectrum_absolute_accuracy_typical_r0001_seed45260826.npz`: boundary hits `['PSS', 'Angle']`; Air error `2.886 nm`; film MAE `5.097 nm`; angle error `0.1 deg`.
- Case 33 `static_spectrum_absolute_accuracy_typical_r0002_seed45260827.npz`: boundary hits `['PSS', 'Angle']`; Air error `-0.228 nm`; film MAE `5.089 nm`; angle error `0.1 deg`.
- Case 34 `static_spectrum_absolute_accuracy_typical_r0003_seed45260828.npz`: boundary hits `['PSS']`; Air error `7.090 nm`; film MAE `5.276 nm`; angle error `2.5189e-05 deg`.
- Case 35 `static_spectrum_absolute_accuracy_typical_r0004_seed45260829.npz`: boundary hits `['PSS']`; Air error `1.955 nm`; film MAE `4.471 nm`; angle error `0.00281702 deg`.
- Case 36 `static_spectrum_absolute_accuracy_typical_r0005_seed45260830.npz`: boundary hits `['PSS', 'Angle']`; Air error `1.904 nm`; film MAE `5.086 nm`; angle error `0.1 deg`.
- Case 37 `static_spectrum_absolute_accuracy_typical_r0006_seed45260831.npz`: boundary hits `['PSS', 'Angle']`; Air error `0.114 nm`; film MAE `5.100 nm`; angle error `0.1 deg`.
- Case 38 `static_spectrum_absolute_accuracy_typical_r0007_seed45260832.npz`: boundary hits `['PSS']`; Air error `7.416 nm`; film MAE `5.426 nm`; angle error `0.00024923 deg`.
- Case 39 `static_spectrum_absolute_accuracy_typical_r0008_seed45260833.npz`: boundary hits `['PSS']`; Air error `5.525 nm`; film MAE `4.589 nm`; angle error `-3.91053e-05 deg`.
- Case 40 `static_spectrum_absolute_accuracy_typical_r0009_seed45260834.npz`: boundary hits `['PSS', 'Angle']`; Air error `1.482 nm`; film MAE `5.097 nm`; angle error `0.1 deg`.

## Acceptance

- A, all optimizations complete without GPU/runtime failure: `False`
- B, all same-parameter strict closures pass: `False`
- C, formal semantics/freeze guards pass: `True`
- D/E, backend reused and initialized once: `True/True`
- F, final CPU strict verification recorded for every case: `False`
- G, materially faster than existing CPU local baseline after amortization: `True`

CPU/GPU optimizer endpoint equality is not an acceptance criterion. Scientifically poor fits are reported as inversion issues when same-parameter strict closure passes.

## Scope

Exactly 401 valid sorted NPZ files were processed in one Python process and one initialized GPU backend. No JAX, autodiff, multi-GPU, parameter change, physics change, or formal V10 source edit was performed.

## Fatal error

`static_spectrum_angle_in_spec_r0005_seed22260830.npz: RuntimeError: No converged formal V10 local result`
