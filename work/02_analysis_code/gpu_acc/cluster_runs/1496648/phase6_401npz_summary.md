# Phase 6 formal V10 GPU local-fit integration: full 401 NPZ

- Overall: **PASS**
- Effective backend: `gpu`
- Selected/completed: `401/401`
- Formal optimizer non-convergence outcomes: 21/401
- GPU optimization successes (formal non-convergence is recorded, not fatal): `380/401`
- Same-parameter CPU/GPU closure passes: `380/401`
- One GPU backend initialization: `1`
- Total measured 401-NPZ runtime: `8571.062 s`
- Mean/median optimizer runtime per NPZ: `16.405` / `14.395 s`
- Total GPU optimizer runtime: `6578.316 s`
- Effective throughput: `2.807 NPZ/min`
- Measured projection for 401 NPZ: `8571.062 s` (`2.381 h`)
- Process/CUDA startup: `3.414 s`; backend init: `41.597 s`; first warmup: `6.717 s`
- Existing CPU baseline local optimizer: `67.609 s`; startup-amortized Phase 5 GPU mean per local attempt: `2.067 s`; reference speedup: `32.71x`

## Per-NPZ results

| # | filename | success | exact RMSE | closure RMSE | max abs | batches | hits/misses | optimizer s | Air error nm | film MAE nm | angle error deg |
|---:|---|:---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | `static_spectrum_absolute_accuracy_in_spec_r0000_seed46260825.npz` | True | 1.490e-02 | 2.399e-16 | 9.992e-16 | 359 | 344/359 | 2.677 | -4.368 | 5.026 | 0.1 |
| 2 | `static_spectrum_absolute_accuracy_in_spec_r0001_seed46260826.npz` | True | 1.193e-02 | 2.130e-16 | 9.992e-16 | 1122 | 1052/1122 | 8.323 | -1.898 | 5.058 | 0.1 |
| 3 | `static_spectrum_absolute_accuracy_in_spec_r0002_seed46260827.npz` | True | 1.477e-02 | 2.292e-16 | 8.882e-16 | 334 | 258/334 | 2.420 | 6.440 | 4.410 | -0.000282735 |
| 4 | `static_spectrum_absolute_accuracy_in_spec_r0003_seed46260828.npz` | True | 1.715e-02 | 2.210e-16 | 8.882e-16 | 624 | 517/624 | 4.572 | 15.410 | 7.456 | 3.89265e-05 |
| 5 | `static_spectrum_absolute_accuracy_in_spec_r0004_seed46260829.npz` | True | 1.351e-02 | 2.146e-16 | 8.882e-16 | 471 | 396/471 | 5.029 | 11.845 | 6.826 | 1.26436e-06 |
| 6 | `static_spectrum_absolute_accuracy_in_spec_r0005_seed46260830.npz` | True | 9.750e-03 | 1.064e-13 | 3.693e-13 | 1027 | 804/1027 | 11.643 | 7.164 | 5.903 | -0.000182401 |
| 7 | `static_spectrum_absolute_accuracy_in_spec_r0006_seed46260831.npz` | True | 1.359e-02 | 2.567e-16 | 9.992e-16 | 536 | 487/536 | 6.114 | -2.395 | 5.022 | 0.1 |
| 8 | `static_spectrum_absolute_accuracy_in_spec_r0007_seed46260832.npz` | True | 8.461e-03 | 1.059e-13 | 3.467e-13 | 701 | 556/701 | 5.052 | 2.791 | 4.511 | -0.000348221 |
| 9 | `static_spectrum_absolute_accuracy_in_spec_r0008_seed46260833.npz` | True | 1.450e-02 | 2.132e-16 | 8.882e-16 | 357 | 297/357 | 2.626 | 8.688 | 5.528 | 3.39354e-05 |
| 10 | `static_spectrum_absolute_accuracy_in_spec_r0009_seed46260834.npz` | True | 1.215e-02 | 1.071e-13 | 3.564e-13 | 861 | 694/861 | 6.276 | 5.448 | 5.440 | -0.000131492 |
| 11 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0000_seed48260825.npz` | True | 6.141e-02 | 1.055e-13 | 3.469e-13 | 265 | 210/265 | 1.899 | -24.475 | 5.710 | -0.000153851 |
| 12 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0001_seed48260826.npz` | True | 5.300e-02 | 2.105e-16 | 9.992e-16 | 329 | 277/329 | 2.420 | 27.356 | 6.941 | 0.000295482 |
| 13 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0002_seed48260827.npz` | True | 5.561e-02 | 1.049e-13 | 3.023e-13 | 272 | 228/272 | 1.967 | -22.726 | 6.539 | -3.62166e-05 |
| 14 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0003_seed48260828.npz` | True | 3.204e-02 | 2.902e-16 | 9.992e-16 | 371 | 301/371 | 2.664 | -5.234 | 4.890 | 0.0118474 |
| 15 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0004_seed48260829.npz` | True | 6.185e-02 | 2.206e-16 | 8.882e-16 | 395 | 353/395 | 2.960 | 22.936 | 8.695 | 0.000364629 |
| 16 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0005_seed48260830.npz` | True | 4.903e-02 | 1.113e-13 | 3.653e-13 | 437 | 366/437 | 4.113 | 25.747 | 7.541 | -1.46512e-05 |
| 17 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0006_seed48260831.npz` | True | 4.104e-02 | 2.122e-16 | 8.882e-16 | 133 | 114/133 | 0.979 | -18.783 | 7.670 | 7.40522e-05 |
| 18 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0007_seed48260832.npz` | True | 5.048e-02 | 2.166e-16 | 1.110e-15 | 472 | 412/472 | 3.504 | 22.330 | 8.617 | 6.42972e-05 |
| 19 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0008_seed48260833.npz` | True | 5.818e-02 | 1.063e-13 | 3.532e-13 | 288 | 247/288 | 2.125 | 26.653 | 7.438 | -0.000273156 |
| 20 | `static_spectrum_absolute_accuracy_out_of_spec_stress_r0009_seed48260834.npz` | True | 6.432e-02 | 2.254e-16 | 8.882e-16 | 145 | 128/145 | 1.072 | 28.289 | 6.950 | -2.42701e-05 |
| 21 | `static_spectrum_absolute_accuracy_spec_limit_r0000_seed47260825.npz` | True | 3.543e-02 | 3.036e-16 | 1.055e-15 | 404 | 325/404 | 2.916 | 0.400 | 2.953 | -5.61164e-05 |
| 22 | `static_spectrum_absolute_accuracy_spec_limit_r0001_seed47260826.npz` | True | 3.400e-02 | 2.167e-16 | 9.992e-16 | 360 | 304/360 | 2.659 | 22.181 | 8.202 | 3.21617e-05 |
| 23 | `static_spectrum_absolute_accuracy_spec_limit_r0002_seed47260827.npz` | True | 3.663e-02 | 2.151e-16 | 8.882e-16 | 389 | 335/389 | 2.881 | 23.342 | 7.919 | 0.00024627 |
| 24 | `static_spectrum_absolute_accuracy_spec_limit_r0003_seed47260828.npz` | True | 2.320e-02 | 1.060e-13 | 3.467e-13 | 845 | 709/845 | 8.115 | 18.028 | 7.930 | -0.000520681 |
| 25 | `static_spectrum_absolute_accuracy_spec_limit_r0004_seed47260829.npz` | True | 3.076e-02 | 1.053e-13 | 3.232e-13 | 233 | 193/233 | 1.728 | 20.771 | 8.457 | -2.71955e-05 |
| 26 | `static_spectrum_absolute_accuracy_spec_limit_r0005_seed47260830.npz` | True | 2.081e-02 | 2.147e-16 | 9.992e-16 | 165 | 122/165 | 1.700 | 4.713 | 5.652 | 0.00084046 |
| 27 | `static_spectrum_absolute_accuracy_spec_limit_r0006_seed47260831.npz` | True | 2.405e-02 | 2.205e-16 | 1.110e-15 | 231 | 184/231 | 2.633 | -2.182 | 4.937 | 0.00134249 |
| 28 | `static_spectrum_absolute_accuracy_spec_limit_r0007_seed47260832.npz` | True | 2.447e-02 | 2.255e-16 | 1.110e-15 | 566 | 520/566 | 7.312 | -3.293 | 6.202 | 0.1 |
| 29 | `static_spectrum_absolute_accuracy_spec_limit_r0008_seed47260833.npz` | True | 3.347e-02 | 2.306e-16 | 1.110e-15 | 477 | 440/477 | 5.610 | -12.120 | 6.352 | -0.0935124 |
| 30 | `static_spectrum_absolute_accuracy_spec_limit_r0009_seed47260834.npz` | True | 2.440e-02 | 2.179e-16 | 9.992e-16 | 302 | 256/302 | 2.223 | 17.728 | 7.886 | 0.000325103 |
| 31 | `static_spectrum_absolute_accuracy_typical_r0000_seed45260825.npz` | True | 6.144e-03 | 2.204e-16 | 8.882e-16 | 520 | 424/520 | 5.950 | 6.068 | 4.727 | 6.39077e-06 |
| 32 | `static_spectrum_absolute_accuracy_typical_r0001_seed45260826.npz` | True | 4.937e-03 | 2.099e-16 | 9.992e-16 | 1282 | 1139/1282 | 14.943 | 2.886 | 5.097 | 0.1 |
| 33 | `static_spectrum_absolute_accuracy_typical_r0002_seed45260827.npz` | True | 6.503e-03 | 2.110e-16 | 8.882e-16 | 1229 | 1127/1229 | 13.600 | -0.228 | 5.089 | 0.1 |
| 34 | `static_spectrum_absolute_accuracy_typical_r0003_seed45260828.npz` | True | 7.128e-03 | 1.226e-13 | 3.703e-13 | 803 | 626/803 | 9.383 | 7.090 | 5.276 | -2.23912e-06 |
| 35 | `static_spectrum_absolute_accuracy_typical_r0004_seed45260829.npz` | True | 6.892e-03 | 2.306e-16 | 8.882e-16 | 1106 | 881/1106 | 14.408 | 1.955 | 4.471 | 0.00279907 |
| 36 | `static_spectrum_absolute_accuracy_typical_r0005_seed45260830.npz` | True | 7.215e-03 | 2.348e-16 | 1.110e-15 | 1154 | 1061/1154 | 7.798 | 1.904 | 5.086 | 0.1 |
| 37 | `static_spectrum_absolute_accuracy_typical_r0006_seed45260831.npz` | True | 6.273e-03 | 2.415e-16 | 9.992e-16 | 1411 | 1343/1411 | 9.622 | 0.114 | 5.100 | 0.1 |
| 38 | `static_spectrum_absolute_accuracy_typical_r0007_seed45260832.npz` | True | 7.464e-03 | 2.139e-16 | 8.882e-16 | 887 | 725/887 | 5.966 | 7.416 | 5.426 | 0.00039279 |
| 39 | `static_spectrum_absolute_accuracy_typical_r0008_seed45260833.npz` | True | 5.636e-03 | 2.116e-16 | 8.882e-16 | 418 | 332/418 | 2.805 | 5.525 | 4.589 | 0.00020511 |
| 40 | `static_spectrum_absolute_accuracy_typical_r0009_seed45260834.npz` | True | 4.391e-03 | 2.188e-16 | 1.110e-15 | 823 | 729/823 | 5.466 | 1.482 | 5.097 | 0.1 |
| 41 | `static_spectrum_angle_in_spec_r0000_seed22260825.npz` | True | 1.164e-05 | 2.153e-16 | 1.110e-15 | 3461 | 2843/3461 | 23.072 | 0.255 | 0.001 | -0.0343423 |
| 42 | `static_spectrum_angle_in_spec_r0001_seed22260826.npz` | True | 1.171e-05 | 1.056e-13 | 3.109e-13 | 4220 | 3232/4220 | 27.658 | -0.045 | 0.007 | -0.00928484 |
| 43 | `static_spectrum_angle_in_spec_r0002_seed22260827.npz` | True | 1.184e-05 | 2.518e-16 | 9.992e-16 | 4188 | 3285/4188 | 27.702 | 0.349 | 0.001 | -0.0360454 |
| 44 | `static_spectrum_angle_in_spec_r0003_seed22260828.npz` | True | 1.205e-05 | 2.211e-16 | 8.882e-16 | 4215 | 3120/4215 | 27.721 | -0.009 | 0.003 | -0.000942229 |
| 45 | `static_spectrum_angle_in_spec_r0004_seed22260829.npz` | True | 1.174e-05 | 2.148e-16 | 9.992e-16 | 4028 | 3357/4028 | 26.938 | -0.050 | 0.004 | -0.0115431 |
| 46 | `static_spectrum_angle_in_spec_r0005_seed22260830.npz` | False | 1.180e-05 | nan | nan | 4800 | 3924/4800 | 31.562 | nan | nan | nan |
| 47 | `static_spectrum_angle_in_spec_r0006_seed22260831.npz` | True | 1.181e-05 | 2.146e-16 | 9.992e-16 | 3909 | 3069/3909 | 25.580 | 0.122 | 0.003 | 0.00869402 |
| 48 | `static_spectrum_angle_in_spec_r0007_seed22260832.npz` | True | 1.186e-05 | 2.114e-16 | 9.992e-16 | 4130 | 3320/4130 | 27.344 | -0.044 | 0.007 | -0.0112337 |
| 49 | `static_spectrum_angle_in_spec_r0008_seed22260833.npz` | True | 1.187e-05 | 1.067e-13 | 3.392e-13 | 4216 | 3284/4216 | 27.727 | 0.054 | 0.001 | -0.0214022 |
| 50 | `static_spectrum_angle_in_spec_r0009_seed22260834.npz` | False | 1.185e-05 | nan | nan | 4800 | 3756/4800 | 31.798 | nan | nan | nan |
| 51 | `static_spectrum_angle_out_of_spec_stress_r0000_seed24260825.npz` | True | 1.189e-05 | 1.071e-13 | 3.405e-13 | 4490 | 4266/4490 | 30.511 | 0.159 | 0.002 | -0.188088 |
| 52 | `static_spectrum_angle_out_of_spec_stress_r0001_seed24260826.npz` | False | 1.197e-05 | nan | nan | 4800 | 4727/4800 | 32.817 | nan | nan | nan |
| 53 | `static_spectrum_angle_out_of_spec_stress_r0002_seed24260827.npz` | True | 1.181e-05 | 2.156e-16 | 1.110e-15 | 4593 | 4352/4593 | 31.092 | -0.123 | 0.008 | -0.00127616 |
| 54 | `static_spectrum_angle_out_of_spec_stress_r0003_seed24260828.npz` | False | 1.176e-05 | nan | nan | 4800 | 3921/4800 | 31.654 | nan | nan | nan |
| 55 | `static_spectrum_angle_out_of_spec_stress_r0004_seed24260829.npz` | True | 1.190e-05 | 2.108e-16 | 1.110e-15 | 4607 | 4114/4607 | 30.826 | -0.584 | 0.005 | -0.00636761 |
| 56 | `static_spectrum_angle_out_of_spec_stress_r0005_seed24260830.npz` | True | 1.185e-05 | 2.376e-16 | 9.992e-16 | 2957 | 2640/2957 | 19.661 | 0.261 | 0.006 | 0.00257009 |
| 57 | `static_spectrum_angle_out_of_spec_stress_r0006_seed24260831.npz` | False | 1.203e-05 | nan | nan | 4800 | 4149/4800 | 32.082 | nan | nan | nan |
| 58 | `static_spectrum_angle_out_of_spec_stress_r0007_seed24260832.npz` | True | 1.176e-05 | 2.448e-16 | 9.992e-16 | 3498 | 2920/3498 | 23.080 | -0.102 | 0.005 | -0.00106777 |
| 59 | `static_spectrum_angle_out_of_spec_stress_r0008_seed24260833.npz` | False | 1.187e-05 | nan | nan | 4800 | 3964/4800 | 31.829 | nan | nan | nan |
| 60 | `static_spectrum_angle_out_of_spec_stress_r0009_seed24260834.npz` | True | 1.186e-05 | 2.182e-16 | 8.882e-16 | 3268 | 2833/3268 | 21.639 | -0.461 | 0.004 | -0.00498457 |
| 61 | `static_spectrum_angle_spec_limit_r0000_seed23260825.npz` | True | 1.182e-05 | 2.348e-16 | 8.882e-16 | 4300 | 3847/4300 | 29.052 | -0.424 | 0.003 | -0.0816249 |
| 62 | `static_spectrum_angle_spec_limit_r0001_seed23260826.npz` | True | 1.177e-05 | 2.151e-16 | 1.332e-15 | 3791 | 3081/3791 | 25.020 | 0.074 | 0.004 | 0.00145003 |
| 63 | `static_spectrum_angle_spec_limit_r0002_seed23260827.npz` | True | 1.188e-05 | 2.213e-16 | 9.992e-16 | 3918 | 3233/3918 | 25.789 | 0.152 | 0.005 | 0.00302403 |
| 64 | `static_spectrum_angle_spec_limit_r0003_seed23260828.npz` | True | 1.179e-05 | 2.136e-16 | 9.992e-16 | 3696 | 2992/3696 | 24.290 | 0.288 | 0.003 | 0.0053986 |
| 65 | `static_spectrum_angle_spec_limit_r0004_seed23260829.npz` | True | 1.200e-05 | 2.200e-16 | 8.882e-16 | 3201 | 2652/3201 | 21.362 | -0.023 | 0.001 | -0.0949381 |
| 66 | `static_spectrum_angle_spec_limit_r0005_seed23260830.npz` | True | 1.183e-05 | 2.189e-16 | 9.992e-16 | 4247 | 3277/4247 | 28.153 | -0.624 | 0.008 | -0.0163892 |
| 67 | `static_spectrum_angle_spec_limit_r0006_seed23260831.npz` | True | 1.187e-05 | 2.179e-16 | 9.992e-16 | 3537 | 3047/3537 | 23.764 | -0.178 | 0.002 | -0.0942203 |
| 68 | `static_spectrum_angle_spec_limit_r0007_seed23260832.npz` | True | 1.181e-05 | 2.159e-16 | 1.110e-15 | 4708 | 3859/4708 | 31.481 | 0.159 | 0.002 | 0.00299542 |
| 69 | `static_spectrum_angle_spec_limit_r0008_seed23260833.npz` | True | 1.180e-05 | 2.125e-16 | 1.110e-15 | 3405 | 2864/3405 | 22.924 | 0.003 | 0.003 | -0.0917576 |
| 70 | `static_spectrum_angle_spec_limit_r0009_seed23260834.npz` | True | 1.175e-05 | 1.069e-13 | 3.466e-13 | 4337 | 3694/4337 | 31.659 | 0.348 | 0.000 | -0.0974058 |
| 71 | `static_spectrum_angle_typical_r0000_seed21260825.npz` | True | 1.172e-05 | 2.517e-16 | 9.992e-16 | 3404 | 3043/3404 | 25.093 | -0.002 | 0.007 | -0.00169068 |
| 72 | `static_spectrum_angle_typical_r0001_seed21260826.npz` | True | 1.172e-05 | 2.166e-16 | 8.882e-16 | 3701 | 3044/3701 | 26.849 | -0.002 | 0.008 | -0.00195924 |
| 73 | `static_spectrum_angle_typical_r0002_seed21260827.npz` | True | 1.176e-05 | 2.475e-16 | 8.882e-16 | 4345 | 3692/4345 | 51.289 | -0.002 | 0.005 | -0.00204201 |
| 74 | `static_spectrum_angle_typical_r0003_seed21260828.npz` | False | 1.171e-05 | nan | nan | 4800 | 4149/4800 | 52.579 | nan | nan | nan |
| 75 | `static_spectrum_angle_typical_r0004_seed21260829.npz` | False | 1.173e-05 | nan | nan | 4800 | 3974/4800 | 55.364 | nan | nan | nan |
| 76 | `static_spectrum_angle_typical_r0005_seed21260830.npz` | False | 1.171e-05 | nan | nan | 4800 | 3839/4800 | 32.233 | nan | nan | nan |
| 77 | `static_spectrum_angle_typical_r0006_seed21260831.npz` | True | 1.180e-05 | 2.299e-16 | 8.882e-16 | 3066 | 2466/3066 | 20.395 | -0.001 | 0.007 | -0.000112681 |
| 78 | `static_spectrum_angle_typical_r0007_seed21260832.npz` | False | 1.180e-05 | nan | nan | 4800 | 3607/4800 | 31.688 | nan | nan | nan |
| 79 | `static_spectrum_angle_typical_r0008_seed21260833.npz` | True | 1.181e-05 | 1.064e-13 | 3.620e-13 | 3417 | 2568/3417 | 22.788 | -0.001 | 0.007 | -0.00301922 |
| 80 | `static_spectrum_angle_typical_r0009_seed21260834.npz` | True | 1.172e-05 | 2.131e-16 | 9.992e-16 | 4458 | 3636/4458 | 29.693 | -0.003 | 0.010 | -0.000785357 |
| 81 | `static_spectrum_axis_offset_in_spec_r0000_seed34260825.npz` | False | 6.872e-05 | nan | nan | 4800 | 4578/4800 | 33.074 | nan | nan | nan |
| 82 | `static_spectrum_axis_offset_in_spec_r0001_seed34260826.npz` | True | 6.108e-05 | 2.162e-16 | 9.992e-16 | 2526 | 2305/2526 | 30.951 | 5.214 | 0.586 | 0.1 |
| 83 | `static_spectrum_axis_offset_in_spec_r0002_seed34260827.npz` | True | 6.937e-05 | 2.170e-16 | 8.882e-16 | 3884 | 3541/3884 | 48.409 | 5.221 | 0.672 | 0.1 |
| 84 | `static_spectrum_axis_offset_in_spec_r0003_seed34260828.npz` | True | 7.224e-05 | 2.438e-16 | 8.882e-16 | 2152 | 2039/2152 | 22.899 | 5.226 | 0.698 | 0.1 |
| 85 | `static_spectrum_axis_offset_in_spec_r0004_seed34260829.npz` | True | 6.650e-05 | 1.220e-13 | 3.737e-13 | 2196 | 1869/2196 | 30.512 | -0.027 | 0.663 | -1.43159e-06 |
| 86 | `static_spectrum_axis_offset_in_spec_r0005_seed34260830.npz` | True | 6.828e-05 | 2.175e-16 | 9.992e-16 | 4133 | 3964/4133 | 30.866 | 5.221 | 0.660 | 0.1 |
| 87 | `static_spectrum_axis_offset_in_spec_r0006_seed34260831.npz` | True | 7.178e-05 | 2.212e-16 | 8.882e-16 | 3740 | 3319/3740 | 42.474 | 5.226 | 0.693 | 0.1 |
| 88 | `static_spectrum_axis_offset_in_spec_r0007_seed34260832.npz` | True | 7.330e-05 | 2.146e-16 | 8.882e-16 | 4292 | 3903/4292 | 31.469 | 5.226 | 0.711 | 0.1 |
| 89 | `static_spectrum_axis_offset_in_spec_r0008_seed34260833.npz` | True | 6.023e-05 | 2.727e-16 | 9.992e-16 | 2860 | 2428/2860 | 20.603 | -0.027 | 0.593 | -1.82333e-06 |
| 90 | `static_spectrum_axis_offset_in_spec_r0009_seed34260834.npz` | True | 6.769e-05 | 2.729e-16 | 9.992e-16 | 3400 | 2914/3400 | 42.352 | -0.028 | 0.672 | -4.23812e-06 |
| 91 | `static_spectrum_axis_offset_out_of_spec_stress_r0000_seed36260825.npz` | True | 4.480e-04 | 2.222e-16 | 1.110e-15 | 1457 | 1166/1457 | 15.564 | 0.121 | 5.035 | 1.10026e-05 |
| 92 | `static_spectrum_axis_offset_out_of_spec_stress_r0001_seed36260826.npz` | True | 4.542e-04 | 2.184e-16 | 1.110e-15 | 1216 | 995/1216 | 12.629 | 0.098 | 5.036 | 3.15314e-06 |
| 93 | `static_spectrum_axis_offset_out_of_spec_stress_r0002_seed36260827.npz` | True | 4.790e-04 | 2.142e-16 | 8.882e-16 | 926 | 857/926 | 6.845 | 6.341 | 4.882 | 0.1 |
| 94 | `static_spectrum_axis_offset_out_of_spec_stress_r0003_seed36260828.npz` | True | 4.790e-04 | 2.282e-16 | 9.992e-16 | 1525 | 1368/1525 | 11.423 | 6.337 | 4.871 | 0.1 |
| 95 | `static_spectrum_axis_offset_out_of_spec_stress_r0004_seed36260829.npz` | True | 4.502e-04 | 2.141e-16 | 9.992e-16 | 1411 | 1149/1411 | 14.273 | 0.111 | 5.035 | 2.29247e-06 |
| 96 | `static_spectrum_axis_offset_out_of_spec_stress_r0005_seed36260830.npz` | True | 4.972e-04 | 2.278e-16 | 1.110e-15 | 2445 | 2152/2445 | 17.955 | 6.549 | 5.595 | 0.1 |
| 97 | `static_spectrum_axis_offset_out_of_spec_stress_r0006_seed36260831.npz` | True | 4.151e-04 | 2.109e-16 | 8.882e-16 | 1406 | 1163/1406 | 10.173 | 0.181 | 4.860 | 7.74471e-07 |
| 98 | `static_spectrum_axis_offset_out_of_spec_stress_r0007_seed36260832.npz` | True | 4.173e-04 | 1.222e-13 | 3.706e-13 | 1496 | 1228/1496 | 10.755 | 0.188 | 4.896 | -2.56098e-06 |
| 99 | `static_spectrum_axis_offset_out_of_spec_stress_r0008_seed36260833.npz` | True | 4.713e-04 | 2.242e-16 | 8.882e-16 | 2175 | 1954/2175 | 14.736 | 6.277 | 4.661 | 0.1 |
| 100 | `static_spectrum_axis_offset_out_of_spec_stress_r0009_seed36260834.npz` | True | 4.895e-04 | 2.265e-16 | 1.110e-15 | 1776 | 1613/1776 | 12.973 | 6.439 | 5.218 | 0.1 |
| 101 | `static_spectrum_axis_offset_spec_limit_r0000_seed35260825.npz` | True | 1.478e-04 | 2.108e-16 | 9.992e-16 | 1851 | 1627/1851 | 13.342 | 5.310 | 1.412 | 0.1 |
| 102 | `static_spectrum_axis_offset_spec_limit_r0001_seed35260826.npz` | True | 1.347e-04 | 2.154e-16 | 9.992e-16 | 1623 | 1463/1623 | 11.867 | 5.298 | 1.290 | 0.1 |
| 103 | `static_spectrum_axis_offset_spec_limit_r0002_seed35260827.npz` | True | 1.446e-04 | 2.221e-16 | 1.110e-15 | 3662 | 3345/3662 | 26.849 | 5.308 | 1.386 | 0.1 |
| 104 | `static_spectrum_axis_offset_spec_limit_r0003_seed35260828.npz` | True | 1.475e-04 | 2.456e-16 | 9.992e-16 | 2651 | 2403/2651 | 19.381 | 5.310 | 1.409 | 0.1 |
| 105 | `static_spectrum_axis_offset_spec_limit_r0004_seed35260829.npz` | True | 1.452e-04 | 2.100e-16 | 8.882e-16 | 2973 | 2567/2973 | 21.654 | 5.306 | 1.394 | 0.1 |
| 106 | `static_spectrum_axis_offset_spec_limit_r0005_seed35260830.npz` | True | 1.359e-04 | 2.147e-16 | 9.992e-16 | 1919 | 1731/1919 | 13.888 | 5.297 | 1.296 | 0.1 |
| 107 | `static_spectrum_axis_offset_spec_limit_r0006_seed35260831.npz` | True | 1.390e-04 | 2.264e-16 | 9.992e-16 | 3649 | 3496/3649 | 26.925 | 5.300 | 1.327 | 0.1 |
| 108 | `static_spectrum_axis_offset_spec_limit_r0007_seed35260832.npz` | True | 1.445e-04 | 2.466e-16 | 8.882e-16 | 4128 | 3930/4128 | 30.395 | 5.303 | 1.388 | -0.0999699 |
| 109 | `static_spectrum_axis_offset_spec_limit_r0008_seed35260833.npz` | True | 1.424e-04 | 2.162e-16 | 9.992e-16 | 3878 | 3064/3878 | 27.589 | -0.042 | 1.479 | 8.48309e-08 |
| 110 | `static_spectrum_axis_offset_spec_limit_r0009_seed35260834.npz` | True | 1.349e-04 | 3.364e-16 | 1.110e-15 | 2170 | 1819/2170 | 15.655 | -0.042 | 1.395 | -5.21856e-06 |
| 111 | `static_spectrum_axis_offset_typical_r0000_seed33260825.npz` | True | 2.432e-05 | 1.169e-13 | 3.723e-13 | 2316 | 1931/2316 | 16.650 | -0.010 | 0.197 | -3.16032e-07 |
| 112 | `static_spectrum_axis_offset_typical_r0001_seed33260826.npz` | True | 2.310e-05 | 1.071e-13 | 3.552e-13 | 4207 | 3366/4207 | 30.335 | 0.014 | 0.189 | -0.000165974 |
| 113 | `static_spectrum_axis_offset_typical_r0002_seed33260827.npz` | True | 2.271e-05 | 2.130e-16 | 1.110e-15 | 4412 | 3465/4412 | 31.597 | -0.007 | 0.176 | 5.11445e-06 |
| 114 | `static_spectrum_axis_offset_typical_r0003_seed33260828.npz` | True | 2.343e-05 | 1.232e-13 | 3.721e-13 | 2055 | 1697/2055 | 14.792 | -0.008 | 0.189 | -1.13915e-06 |
| 115 | `static_spectrum_axis_offset_typical_r0004_seed33260829.npz` | True | 2.646e-05 | 2.453e-16 | 9.992e-16 | 2548 | 2068/2548 | 18.378 | -0.010 | 0.224 | -2.18812e-06 |
| 116 | `static_spectrum_axis_offset_typical_r0005_seed33260830.npz` | True | 2.639e-05 | 2.419e-16 | 1.110e-15 | 2920 | 2559/2920 | 21.114 | -0.009 | 0.223 | 3.44683e-06 |
| 117 | `static_spectrum_axis_offset_typical_r0006_seed33260831.npz` | True | 2.203e-05 | 1.067e-13 | 3.485e-13 | 4602 | 3751/4602 | 33.210 | 0.012 | 0.180 | -0.000230432 |
| 118 | `static_spectrum_axis_offset_typical_r0007_seed33260832.npz` | True | 2.577e-05 | 1.224e-13 | 3.693e-13 | 3629 | 3005/3629 | 25.971 | -0.010 | 0.211 | -2.75777e-06 |
| 119 | `static_spectrum_axis_offset_typical_r0008_seed33260833.npz` | True | 2.561e-05 | 2.132e-16 | 9.992e-16 | 1833 | 1542/1833 | 13.265 | 0.016 | 0.221 | 0.000284181 |
| 120 | `static_spectrum_axis_offset_typical_r0009_seed33260834.npz` | True | 2.507e-05 | 2.133e-16 | 8.882e-16 | 3253 | 2508/3253 | 23.241 | 0.016 | 0.211 | 0.00021682 |
| 121 | `static_spectrum_axis_scale_in_spec_r0000_seed38260825.npz` | True | 1.213e-04 | 1.124e-13 | 3.693e-13 | 3000 | 2433/3000 | 21.443 | -1.015 | 1.239 | -1.44157e-05 |
| 122 | `static_spectrum_axis_scale_in_spec_r0001_seed38260826.npz` | True | 1.132e-04 | 2.238e-16 | 1.221e-15 | 3757 | 3364/3757 | 27.378 | 6.165 | 1.102 | 0.1 |
| 123 | `static_spectrum_axis_scale_in_spec_r0002_seed38260827.npz` | True | 1.073e-04 | 2.269e-16 | 9.992e-16 | 1692 | 1335/1692 | 12.054 | -0.900 | 1.086 | 3.31965e-05 |
| 124 | `static_spectrum_axis_scale_in_spec_r0003_seed38260828.npz` | True | 1.174e-04 | 2.242e-16 | 9.992e-16 | 3288 | 2607/3288 | 23.542 | -0.985 | 1.190 | 2.90728e-05 |
| 125 | `static_spectrum_axis_scale_in_spec_r0004_seed38260829.npz` | True | 1.240e-04 | 2.171e-16 | 9.992e-16 | 1523 | 1215/1523 | 10.935 | -1.038 | 1.265 | 6.71987e-06 |
| 126 | `static_spectrum_axis_scale_in_spec_r0005_seed38260830.npz` | True | 1.156e-04 | 2.213e-16 | 8.882e-16 | 3825 | 3508/3825 | 27.803 | 6.185 | 1.120 | 0.1 |
| 127 | `static_spectrum_axis_scale_in_spec_r0006_seed38260831.npz` | True | 1.239e-04 | 2.108e-16 | 8.882e-16 | 2404 | 1925/2404 | 17.234 | -1.038 | 1.263 | 1.33763e-06 |
| 128 | `static_spectrum_axis_scale_in_spec_r0007_seed38260832.npz` | True | 1.220e-04 | 2.124e-16 | 8.882e-16 | 4047 | 3744/4047 | 29.709 | 6.243 | 1.188 | 0.1 |
| 129 | `static_spectrum_axis_scale_in_spec_r0008_seed38260833.npz` | True | 1.048e-04 | 2.129e-16 | 8.882e-16 | 2375 | 1909/2375 | 16.970 | -0.879 | 1.061 | 5.57586e-06 |
| 130 | `static_spectrum_axis_scale_in_spec_r0009_seed38260834.npz` | True | 1.049e-04 | 2.159e-16 | 1.110e-15 | 4026 | 3923/4026 | 29.792 | 6.091 | 1.022 | 0.1 |
| 131 | `static_spectrum_axis_scale_out_of_spec_stress_r0000_seed40260825.npz` | True | 9.345e-04 | 2.234e-16 | 8.882e-16 | 2367 | 2265/2367 | 17.533 | 11.702 | 5.994 | -0.0999935 |
| 132 | `static_spectrum_axis_scale_out_of_spec_stress_r0001_seed40260826.npz` | True | 7.558e-04 | 1.064e-13 | 3.121e-13 | 244 | 206/244 | 1.797 | -6.534 | 5.903 | -2.46728e-05 |
| 133 | `static_spectrum_axis_scale_out_of_spec_stress_r0002_seed40260827.npz` | True | 9.859e-04 | 2.184e-16 | 8.882e-16 | 1595 | 1539/1595 | 11.893 | 11.764 | 6.005 | 0.1 |
| 134 | `static_spectrum_axis_scale_out_of_spec_stress_r0003_seed40260828.npz` | True | 9.966e-04 | 2.229e-16 | 9.992e-16 | 1580 | 1500/1580 | 11.678 | 11.777 | 6.007 | 0.1 |
| 135 | `static_spectrum_axis_scale_out_of_spec_stress_r0004_seed40260829.npz` | True | 8.918e-04 | 2.333e-16 | 8.882e-16 | 2089 | 2059/2089 | 15.589 | 11.647 | 5.984 | -0.0999907 |
| 136 | `static_spectrum_axis_scale_out_of_spec_stress_r0005_seed40260830.npz` | True | 7.030e-04 | 2.510e-16 | 8.882e-16 | 1639 | 1315/1639 | 11.756 | -6.187 | 5.569 | 6.67716e-06 |
| 137 | `static_spectrum_axis_scale_out_of_spec_stress_r0006_seed40260831.npz` | True | 1.106e-03 | 2.139e-16 | 9.992e-16 | 1847 | 1725/1847 | 13.749 | 11.904 | 6.030 | 0.1 |
| 138 | `static_spectrum_axis_scale_out_of_spec_stress_r0007_seed40260832.npz` | True | 6.996e-04 | 2.267e-16 | 9.992e-16 | 1461 | 1173/1461 | 10.448 | -6.156 | 5.525 | 2.66457e-06 |
| 139 | `static_spectrum_axis_scale_out_of_spec_stress_r0008_seed40260833.npz` | True | 6.806e-04 | 2.128e-16 | 8.882e-16 | 1346 | 1087/1346 | 11.733 | -5.995 | 5.304 | 1.12352e-05 |
| 140 | `static_spectrum_axis_scale_out_of_spec_stress_r0009_seed40260834.npz` | True | 7.121e-04 | 3.598e-16 | 1.332e-15 | 2832 | 2196/2832 | 20.195 | -6.266 | 5.677 | -2.45121e-05 |
| 141 | `static_spectrum_axis_scale_spec_limit_r0000_seed39260825.npz` | True | 3.480e-04 | 2.547e-16 | 1.221e-15 | 535 | 439/535 | 3.855 | -2.842 | 3.939 | 1.73419e-05 |
| 142 | `static_spectrum_axis_scale_spec_limit_r0001_seed39260826.npz` | True | 3.232e-04 | 2.248e-16 | 9.992e-16 | 1761 | 1445/1761 | 12.711 | -2.649 | 3.612 | 1.74114e-06 |
| 143 | `static_spectrum_axis_scale_spec_limit_r0002_seed39260827.npz` | True | 3.277e-04 | 2.136e-16 | 1.110e-15 | 1151 | 941/1151 | 8.258 | -2.683 | 3.672 | 1.53119e-05 |
| 144 | `static_spectrum_axis_scale_spec_limit_r0003_seed39260828.npz` | True | 3.635e-04 | 2.244e-16 | 9.992e-16 | 1413 | 1244/1413 | 10.276 | 8.586 | 3.239 | 0.1 |
| 145 | `static_spectrum_axis_scale_spec_limit_r0004_seed39260829.npz` | True | 3.523e-04 | 1.190e-13 | 3.705e-13 | 690 | 582/690 | 5.000 | -2.874 | 3.995 | -9.09071e-06 |
| 146 | `static_spectrum_axis_scale_spec_limit_r0005_seed39260830.npz` | True | 3.409e-04 | 2.929e-16 | 1.055e-15 | 2051 | 1655/2051 | 14.715 | -2.785 | 3.845 | -2.22616e-06 |
| 147 | `static_spectrum_axis_scale_spec_limit_r0006_seed39260831.npz` | True | 3.632e-04 | 2.293e-16 | 9.992e-16 | 1701 | 1536/1701 | 12.461 | 8.584 | 3.235 | 0.1 |
| 148 | `static_spectrum_axis_scale_spec_limit_r0007_seed39260832.npz` | True | 3.632e-04 | 2.336e-16 | 9.992e-16 | 1641 | 1407/1641 | 11.918 | 8.585 | 3.236 | 0.1 |
| 149 | `static_spectrum_axis_scale_spec_limit_r0008_seed39260833.npz` | True | 3.772e-04 | 2.197e-16 | 9.992e-16 | 2125 | 1888/2125 | 15.508 | 8.738 | 3.338 | 0.1 |
| 150 | `static_spectrum_axis_scale_spec_limit_r0009_seed39260834.npz` | True | 3.566e-04 | 2.135e-16 | 8.882e-16 | 1228 | 1099/1228 | 8.951 | -2.902 | 4.055 | 1.43517e-07 |
| 151 | `static_spectrum_axis_scale_typical_r0000_seed37260825.npz` | True | 5.877e-05 | 2.196e-16 | 1.110e-15 | 4178 | 3908/4178 | 30.640 | 5.672 | 0.572 | 0.1 |
| 152 | `static_spectrum_axis_scale_typical_r0001_seed37260826.npz` | True | 5.434e-05 | 2.162e-16 | 1.110e-15 | 2260 | 2079/2260 | 16.621 | 5.630 | 0.525 | 0.1 |
| 153 | `static_spectrum_axis_scale_typical_r0002_seed37260827.npz` | True | 5.462e-05 | 2.244e-16 | 1.110e-15 | 2856 | 2320/2856 | 20.617 | -0.453 | 0.539 | 2.94993e-06 |
| 154 | `static_spectrum_axis_scale_typical_r0003_seed37260828.npz` | True | 5.922e-05 | 2.522e-16 | 8.882e-16 | 2123 | 1872/2123 | 15.446 | -0.496 | 0.584 | 5.05888e-06 |
| 155 | `static_spectrum_axis_scale_typical_r0004_seed37260829.npz` | True | 5.906e-05 | 2.832e-16 | 8.882e-16 | 3325 | 2640/3325 | 23.951 | -0.492 | 0.579 | -4.97371e-06 |
| 156 | `static_spectrum_axis_scale_typical_r0005_seed37260830.npz` | True | 5.490e-05 | 2.243e-16 | 9.992e-16 | 3967 | 3686/3967 | 28.967 | 5.637 | 0.532 | 0.1 |
| 157 | `static_spectrum_axis_scale_typical_r0006_seed37260831.npz` | True | 4.564e-05 | 2.157e-16 | 1.110e-15 | 2962 | 2400/2962 | 21.309 | -0.373 | 0.446 | 2.28766e-05 |
| 158 | `static_spectrum_axis_scale_typical_r0007_seed37260832.npz` | True | 5.816e-05 | 3.056e-16 | 1.110e-15 | 4018 | 3240/4018 | 28.760 | -0.481 | 0.574 | -1.56909e-05 |
| 159 | `static_spectrum_axis_scale_typical_r0008_seed37260833.npz` | True | 5.011e-05 | 1.130e-13 | 3.579e-13 | 1976 | 1735/1976 | 14.427 | -0.416 | 0.489 | -1.40308e-05 |
| 160 | `static_spectrum_axis_scale_typical_r0009_seed37260834.npz` | True | 5.352e-05 | 2.124e-16 | 1.110e-15 | 4764 | 4648/4764 | 35.306 | 5.625 | 0.520 | 0.1 |
| 161 | `static_spectrum_clean_r0000_seed20260825.npz` | True | 1.399e-04 | 2.255e-16 | 1.110e-15 | 4301 | 3440/4301 | 30.822 | 5.851 | 3.290 | -0.1 |
| 162 | `static_spectrum_combined_in_spec_r0000_seed58260825.npz` | True | 1.311e-02 | 3.358e-16 | 1.055e-15 | 122 | 95/122 | 0.868 | -5.482 | 5.039 | -0.0129194 |
| 163 | `static_spectrum_combined_in_spec_r0001_seed58260826.npz` | True | 1.870e-02 | 2.157e-16 | 9.992e-16 | 544 | 485/544 | 6.345 | 14.437 | 7.258 | -0.00972303 |
| 164 | `static_spectrum_combined_in_spec_r0002_seed58260827.npz` | True | 1.615e-02 | 2.149e-16 | 7.772e-16 | 606 | 499/606 | 4.372 | 5.027 | 5.817 | -0.0286894 |
| 165 | `static_spectrum_combined_in_spec_r0003_seed58260828.npz` | True | 1.550e-02 | 2.181e-16 | 8.882e-16 | 846 | 802/846 | 6.213 | 0.285 | 5.058 | 0.0909756 |
| 166 | `static_spectrum_combined_in_spec_r0004_seed58260829.npz` | True | 1.856e-02 | 2.118e-16 | 8.882e-16 | 605 | 546/605 | 4.519 | -5.162 | 6.465 | 0.0911363 |
| 167 | `static_spectrum_combined_in_spec_r0005_seed58260830.npz` | True | 2.088e-02 | 2.249e-16 | 1.110e-15 | 548 | 448/548 | 3.960 | -5.716 | 5.990 | 0.0917708 |
| 168 | `static_spectrum_combined_in_spec_r0006_seed58260831.npz` | True | 2.046e-02 | 2.210e-16 | 1.110e-15 | 1011 | 921/1011 | 7.396 | -5.933 | 5.041 | 0.0914602 |
| 169 | `static_spectrum_combined_in_spec_r0007_seed58260832.npz` | True | 1.462e-02 | 2.456e-16 | 8.882e-16 | 737 | 671/737 | 5.375 | -4.094 | 5.309 | 0.0902721 |
| 170 | `static_spectrum_combined_in_spec_r0008_seed58260833.npz` | True | 1.692e-02 | 2.147e-16 | 1.110e-15 | 781 | 677/781 | 5.776 | -5.970 | 6.702 | 0.0914686 |
| 171 | `static_spectrum_combined_in_spec_r0009_seed58260834.npz` | True | 1.489e-02 | 2.752e-16 | 8.882e-16 | 590 | 483/590 | 4.327 | 10.202 | 4.827 | -0.00931496 |
| 172 | `static_spectrum_combined_out_of_spec_stress_r0000_seed60260825.npz` | True | 4.866e-02 | 2.151e-16 | 8.882e-16 | 384 | 313/384 | 2.799 | -19.555 | 7.794 | -0.0974314 |
| 173 | `static_spectrum_combined_out_of_spec_stress_r0001_seed60260826.npz` | True | 5.678e-02 | 1.059e-13 | 3.561e-13 | 131 | 119/131 | 1.682 | -23.919 | 7.439 | -0.120978 |
| 174 | `static_spectrum_combined_out_of_spec_stress_r0002_seed60260827.npz` | True | 6.827e-02 | 2.123e-16 | 9.992e-16 | 248 | 204/248 | 1.831 | -35.386 | 8.970 | -0.0927265 |
| 175 | `static_spectrum_combined_out_of_spec_stress_r0003_seed60260828.npz` | True | 6.867e-02 | 2.185e-16 | 8.882e-16 | 259 | 222/259 | 1.892 | -31.614 | 8.580 | -0.0974675 |
| 176 | `static_spectrum_combined_out_of_spec_stress_r0004_seed60260829.npz` | True | 4.389e-02 | 1.071e-13 | 3.618e-13 | 897 | 717/897 | 6.005 | 27.688 | 6.622 | -0.10289 |
| 177 | `static_spectrum_combined_out_of_spec_stress_r0005_seed60260830.npz` | True | 5.907e-02 | 2.166e-16 | 9.992e-16 | 592 | 479/592 | 7.036 | 31.457 | 6.120 | -0.0995883 |
| 178 | `static_spectrum_combined_out_of_spec_stress_r0006_seed60260831.npz` | True | 5.142e-02 | 1.063e-13 | 3.803e-13 | 254 | 208/254 | 1.858 | -17.915 | 6.772 | -0.0928578 |
| 179 | `static_spectrum_combined_out_of_spec_stress_r0007_seed60260832.npz` | True | 5.033e-02 | 2.221e-16 | 9.992e-16 | 285 | 247/285 | 2.094 | -13.734 | 6.327 | -0.103514 |
| 180 | `static_spectrum_combined_out_of_spec_stress_r0008_seed60260833.npz` | True | 5.414e-02 | 2.152e-16 | 8.882e-16 | 361 | 295/361 | 2.901 | -25.835 | 5.025 | -0.0930077 |
| 181 | `static_spectrum_combined_out_of_spec_stress_r0009_seed60260834.npz` | True | 6.453e-02 | 2.154e-16 | 8.882e-16 | 609 | 520/609 | 4.474 | 41.909 | 8.252 | -0.097643 |
| 182 | `static_spectrum_combined_spec_limit_r0000_seed59260825.npz` | True | 3.562e-02 | 2.192e-16 | 8.882e-16 | 221 | 173/221 | 1.601 | 16.615 | 8.426 | -0.04813 |
| 183 | `static_spectrum_combined_spec_limit_r0001_seed59260826.npz` | True | 3.869e-02 | 2.237e-16 | 9.992e-16 | 396 | 341/396 | 4.612 | 24.472 | 7.714 | -0.0460606 |
| 184 | `static_spectrum_combined_spec_limit_r0002_seed59260827.npz` | True | 3.335e-02 | 2.198e-16 | 9.992e-16 | 376 | 314/376 | 4.378 | 20.738 | 8.489 | -0.04623 |
| 185 | `static_spectrum_combined_spec_limit_r0003_seed59260828.npz` | True | 3.677e-02 | 2.690e-16 | 9.992e-16 | 362 | 285/362 | 4.051 | -17.030 | 7.323 | -0.0587837 |
| 186 | `static_spectrum_combined_spec_limit_r0004_seed59260829.npz` | True | 3.574e-02 | 2.527e-16 | 8.882e-16 | 324 | 275/324 | 2.876 | 21.796 | 8.064 | -0.0483741 |
| 187 | `static_spectrum_combined_spec_limit_r0005_seed59260830.npz` | True | 3.166e-02 | 2.138e-16 | 9.992e-16 | 375 | 313/375 | 2.757 | 24.177 | 7.884 | -0.0460148 |
| 188 | `static_spectrum_combined_spec_limit_r0006_seed59260831.npz` | True | 2.781e-02 | 1.054e-13 | 3.336e-13 | 186 | 156/186 | 1.374 | 22.723 | 8.372 | -0.046309 |
| 189 | `static_spectrum_combined_spec_limit_r0007_seed59260832.npz` | True | 4.072e-02 | 2.172e-16 | 9.992e-16 | 540 | 441/540 | 5.933 | 23.639 | 8.610 | -0.0466186 |
| 190 | `static_spectrum_combined_spec_limit_r0008_seed59260833.npz` | True | 4.005e-02 | 2.519e-16 | 8.882e-16 | 261 | 195/261 | 1.861 | -22.491 | 6.176 | -0.0752502 |
| 191 | `static_spectrum_combined_spec_limit_r0009_seed59260834.npz` | True | 4.037e-02 | 2.496e-16 | 8.882e-16 | 623 | 505/623 | 4.525 | 25.258 | 7.447 | -0.0471466 |
| 192 | `static_spectrum_combined_typical_r0000_seed57260825.npz` | True | 7.640e-03 | 2.481e-16 | 9.992e-16 | 672 | 595/672 | 4.920 | 1.114 | 5.094 | 0.0983192 |
| 193 | `static_spectrum_combined_typical_r0001_seed57260826.npz` | True | 7.501e-03 | 2.339e-16 | 8.882e-16 | 707 | 643/707 | 5.229 | 1.951 | 5.083 | 0.0984638 |
| 194 | `static_spectrum_combined_typical_r0002_seed57260827.npz` | True | 8.855e-03 | 2.136e-16 | 1.221e-15 | 883 | 801/883 | 6.496 | 0.272 | 5.070 | 0.0984047 |
| 195 | `static_spectrum_combined_typical_r0003_seed57260828.npz` | True | 7.426e-03 | 2.200e-16 | 8.882e-16 | 544 | 471/544 | 3.984 | 2.121 | 5.071 | 0.0982418 |
| 196 | `static_spectrum_combined_typical_r0004_seed57260829.npz` | True | 7.937e-03 | 1.061e-13 | 3.664e-13 | 250 | 224/250 | 1.861 | 4.056 | 4.419 | -0.00190468 |
| 197 | `static_spectrum_combined_typical_r0005_seed57260830.npz` | True | 6.910e-03 | 2.259e-16 | 8.882e-16 | 1451 | 1361/1451 | 10.807 | 2.290 | 5.063 | 0.098015 |
| 198 | `static_spectrum_combined_typical_r0006_seed57260831.npz` | True | 7.775e-03 | 2.413e-16 | 9.992e-16 | 872 | 807/872 | 6.420 | 0.912 | 5.128 | 0.0984618 |
| 199 | `static_spectrum_combined_typical_r0007_seed57260832.npz` | True | 8.368e-03 | 2.347e-16 | 9.992e-16 | 616 | 523/616 | 4.566 | 6.125 | 5.491 | -0.00181873 |
| 200 | `static_spectrum_combined_typical_r0008_seed57260833.npz` | True | 8.465e-03 | 2.143e-16 | 8.882e-16 | 1977 | 1570/1977 | 14.375 | 2.616 | 4.454 | -0.000688946 |
| 201 | `static_spectrum_combined_typical_r0009_seed57260834.npz` | True | 6.844e-03 | 2.290e-16 | 9.992e-16 | 1565 | 1441/1565 | 11.527 | 2.515 | 5.057 | 0.0981593 |
| 202 | `static_spectrum_detector_in_spec_r0000_seed54260825.npz` | True | 7.755e-03 | 2.378e-16 | 9.992e-16 | 603 | 513/603 | 4.386 | 4.041 | 3.180 | -0.0813369 |
| 203 | `static_spectrum_detector_in_spec_r0001_seed54260826.npz` | True | 7.568e-03 | 2.292e-16 | 8.882e-16 | 935 | 834/935 | 6.852 | 4.533 | 0.483 | -0.0927431 |
| 204 | `static_spectrum_detector_in_spec_r0002_seed54260827.npz` | True | 6.619e-03 | 2.320e-16 | 9.992e-16 | 594 | 529/594 | 4.334 | 4.848 | 1.596 | 0.1 |
| 205 | `static_spectrum_detector_in_spec_r0003_seed54260828.npz` | True | 7.076e-03 | 2.125e-16 | 8.882e-16 | 611 | 515/611 | 4.437 | 4.925 | 3.186 | 0.0901461 |
| 206 | `static_spectrum_detector_in_spec_r0004_seed54260829.npz` | True | 7.168e-03 | 2.128e-16 | 9.992e-16 | 157 | 120/157 | 1.116 | 2.618 | 1.488 | -0.0678304 |
| 207 | `static_spectrum_detector_in_spec_r0005_seed54260830.npz` | True | 6.542e-03 | 2.224e-16 | 9.992e-16 | 228 | 189/228 | 1.649 | 3.674 | 1.276 | 0.0858455 |
| 208 | `static_spectrum_detector_in_spec_r0006_seed54260831.npz` | True | 7.409e-03 | 2.284e-16 | 1.110e-15 | 288 | 244/288 | 2.086 | 5.471 | 1.838 | 0.0999998 |
| 209 | `static_spectrum_detector_in_spec_r0007_seed54260832.npz` | True | 7.053e-03 | 2.505e-16 | 8.882e-16 | 297 | 257/297 | 2.163 | 4.773 | 0.857 | 0.0999997 |
| 210 | `static_spectrum_detector_in_spec_r0008_seed54260833.npz` | True | 7.959e-03 | 2.256e-16 | 8.882e-16 | 1164 | 1043/1164 | 8.527 | 5.538 | 0.750 | 0.0999999 |
| 211 | `static_spectrum_detector_in_spec_r0009_seed54260834.npz` | True | 7.789e-03 | 2.302e-16 | 8.882e-16 | 209 | 165/209 | 1.496 | -0.294 | 2.471 | -0.00311089 |
| 212 | `static_spectrum_detector_out_of_spec_stress_r0000_seed56260825.npz` | True | 1.643e-02 | 2.218e-16 | 8.882e-16 | 441 | 398/441 | 3.223 | 5.055 | 2.448 | 0.1 |
| 213 | `static_spectrum_detector_out_of_spec_stress_r0001_seed56260826.npz` | True | 1.636e-02 | 2.149e-16 | 8.882e-16 | 919 | 850/919 | 6.764 | 5.198 | 1.288 | 0.1 |
| 214 | `static_spectrum_detector_out_of_spec_stress_r0002_seed56260827.npz` | True | 1.560e-02 | 2.364e-16 | 9.992e-16 | 1332 | 1175/1332 | 9.790 | 5.783 | 1.871 | 0.1 |
| 215 | `static_spectrum_detector_out_of_spec_stress_r0003_seed56260828.npz` | True | 1.567e-02 | 2.354e-16 | 8.882e-16 | 711 | 648/711 | 5.242 | 4.245 | 4.444 | -0.0735507 |
| 216 | `static_spectrum_detector_out_of_spec_stress_r0004_seed56260829.npz` | True | 1.687e-02 | 2.883e-16 | 9.992e-16 | 1181 | 1036/1181 | 8.607 | 5.193 | 2.860 | 0.1 |
| 217 | `static_spectrum_detector_out_of_spec_stress_r0005_seed56260830.npz` | True | 1.542e-02 | 2.168e-16 | 9.992e-16 | 740 | 649/740 | 5.527 | 4.725 | 5.055 | 0.0999999 |
| 218 | `static_spectrum_detector_out_of_spec_stress_r0006_seed56260831.npz` | True | 1.531e-02 | 2.207e-16 | 9.992e-16 | 416 | 363/416 | 3.050 | 5.421 | 1.457 | 0.1 |
| 219 | `static_spectrum_detector_out_of_spec_stress_r0007_seed56260832.npz` | True | 1.565e-02 | 2.102e-16 | 9.992e-16 | 1039 | 940/1039 | 7.634 | 4.986 | 0.354 | 0.1 |
| 220 | `static_spectrum_detector_out_of_spec_stress_r0008_seed56260833.npz` | True | 1.689e-02 | 2.542e-16 | 8.882e-16 | 834 | 717/834 | 6.114 | 4.826 | 5.051 | 0.1 |
| 221 | `static_spectrum_detector_out_of_spec_stress_r0009_seed56260834.npz` | True | 1.549e-02 | 2.328e-16 | 9.992e-16 | 449 | 386/449 | 3.284 | 4.995 | 0.606 | 0.0999997 |
| 222 | `static_spectrum_detector_spec_limit_r0000_seed55260825.npz` | True | 1.095e-02 | 2.129e-16 | 8.882e-16 | 756 | 642/756 | 5.487 | 3.344 | 1.375 | -0.0813535 |
| 223 | `static_spectrum_detector_spec_limit_r0001_seed55260826.npz` | True | 1.046e-02 | 2.312e-16 | 8.882e-16 | 417 | 336/417 | 2.998 | 3.206 | 2.129 | -0.06946 |
| 224 | `static_spectrum_detector_spec_limit_r0002_seed55260827.npz` | True | 1.001e-02 | 2.315e-16 | 8.882e-16 | 1215 | 1120/1215 | 8.982 | 4.907 | 2.567 | -0.0930879 |
| 225 | `static_spectrum_detector_spec_limit_r0003_seed55260828.npz` | True | 1.038e-02 | 2.183e-16 | 9.992e-16 | 739 | 680/739 | 5.414 | 4.891 | 1.562 | 0.1 |
| 226 | `static_spectrum_detector_spec_limit_r0004_seed55260829.npz` | True | 1.042e-02 | 2.238e-16 | 9.992e-16 | 977 | 871/977 | 7.177 | 5.051 | 2.487 | -0.0963674 |
| 227 | `static_spectrum_detector_spec_limit_r0005_seed55260830.npz` | True | 1.089e-02 | 2.454e-16 | 1.110e-15 | 1087 | 969/1087 | 7.958 | 5.588 | 2.711 | 0.1 |
| 228 | `static_spectrum_detector_spec_limit_r0006_seed55260831.npz` | True | 1.037e-02 | 2.239e-16 | 8.882e-16 | 1637 | 1499/1637 | 12.120 | 5.142 | 2.850 | -0.0964506 |
| 229 | `static_spectrum_detector_spec_limit_r0007_seed55260832.npz` | True | 9.978e-03 | 2.094e-16 | 8.882e-16 | 903 | 811/903 | 6.645 | 5.256 | 0.292 | 0.0999997 |
| 230 | `static_spectrum_detector_spec_limit_r0008_seed55260833.npz` | True | 1.092e-02 | 2.295e-16 | 1.110e-15 | 246 | 228/246 | 1.819 | 5.405 | 0.711 | 0.1 |
| 231 | `static_spectrum_detector_spec_limit_r0009_seed55260834.npz` | True | 9.870e-03 | 2.166e-16 | 1.110e-15 | 1180 | 1061/1180 | 8.661 | 5.809 | 1.872 | 0.1 |
| 232 | `static_spectrum_detector_typical_r0000_seed53260825.npz` | True | 5.374e-03 | 2.659e-16 | 8.882e-16 | 289 | 229/289 | 3.423 | 0.738 | 0.757 | -0.0388905 |
| 233 | `static_spectrum_detector_typical_r0001_seed53260826.npz` | True | 5.578e-03 | 2.263e-16 | 1.110e-15 | 790 | 724/790 | 5.864 | 5.654 | 2.839 | 0.0999999 |
| 234 | `static_spectrum_detector_typical_r0002_seed53260827.npz` | True | 5.427e-03 | 2.162e-16 | 9.992e-16 | 671 | 613/671 | 4.936 | 5.177 | 0.970 | 0.1 |
| 235 | `static_spectrum_detector_typical_r0003_seed53260828.npz` | True | 5.486e-03 | 2.592e-16 | 9.992e-16 | 209 | 165/209 | 1.486 | -0.264 | 1.814 | 0.000361031 |
| 236 | `static_spectrum_detector_typical_r0004_seed53260829.npz` | True | 5.501e-03 | 2.249e-16 | 1.110e-15 | 105 | 92/105 | 0.760 | 0.394 | 1.588 | -0.00292935 |
| 237 | `static_spectrum_detector_typical_r0005_seed53260830.npz` | True | 5.394e-03 | 2.287e-16 | 9.992e-16 | 1892 | 1730/1892 | 13.953 | 5.780 | 2.340 | 0.1 |
| 238 | `static_spectrum_detector_typical_r0006_seed53260831.npz` | True | 5.345e-03 | 2.182e-16 | 8.882e-16 | 854 | 761/854 | 6.284 | 5.596 | 1.221 | 0.1 |
| 239 | `static_spectrum_detector_typical_r0007_seed53260832.npz` | True | 5.362e-03 | 2.105e-16 | 7.772e-16 | 323 | 271/323 | 2.357 | 1.576 | 0.751 | -0.0546193 |
| 240 | `static_spectrum_detector_typical_r0008_seed53260833.npz` | True | 5.437e-03 | 2.320e-16 | 9.992e-16 | 252 | 213/252 | 1.825 | 5.471 | 0.533 | 0.0999999 |
| 241 | `static_spectrum_detector_typical_r0009_seed53260834.npz` | True | 5.482e-03 | 2.165e-16 | 9.992e-16 | 394 | 328/394 | 2.866 | 2.236 | 2.132 | -0.0595393 |
| 242 | `static_spectrum_material_in_spec_r0000_seed50260825.npz` | False | 1.423e-05 | nan | nan | 4800 | 3810/4800 | 34.571 | nan | nan | nan |
| 243 | `static_spectrum_material_in_spec_r0001_seed50260826.npz` | False | 1.218e-05 | nan | nan | 4800 | 3794/4800 | 34.604 | nan | nan | nan |
| 244 | `static_spectrum_material_in_spec_r0002_seed50260827.npz` | True | 1.196e-05 | 2.198e-16 | 9.992e-16 | 4457 | 3289/4457 | 31.671 | 0.573 | 0.151 | 0.0317032 |
| 245 | `static_spectrum_material_in_spec_r0003_seed50260828.npz` | True | 1.375e-05 | 1.060e-13 | 3.425e-13 | 4616 | 4503/4616 | 34.500 | 3.499 | 0.139 | -0.0820127 |
| 246 | `static_spectrum_material_in_spec_r0004_seed50260829.npz` | True | 1.259e-05 | 2.404e-16 | 1.110e-15 | 4678 | 3784/4678 | 33.824 | 0.008 | 0.132 | -8.2734e-05 |
| 247 | `static_spectrum_material_in_spec_r0005_seed50260830.npz` | True | 1.240e-05 | 2.113e-16 | 7.772e-16 | 3685 | 2969/3685 | 26.690 | -0.049 | 0.076 | 7.96841e-05 |
| 248 | `static_spectrum_material_in_spec_r0006_seed50260831.npz` | True | 1.293e-05 | 2.127e-16 | 9.992e-16 | 3838 | 2957/3838 | 27.478 | 0.018 | 0.045 | 0.000113872 |
| 249 | `static_spectrum_material_in_spec_r0007_seed50260832.npz` | True | 1.196e-05 | 2.304e-16 | 1.110e-15 | 4202 | 3059/4202 | 30.111 | 1.068 | 0.106 | 0.0444512 |
| 250 | `static_spectrum_material_in_spec_r0008_seed50260833.npz` | True | 1.294e-05 | 2.216e-16 | 9.992e-16 | 4305 | 3734/4305 | 31.423 | 2.269 | 0.112 | -0.0649768 |
| 251 | `static_spectrum_material_in_spec_r0009_seed50260834.npz` | True | 1.226e-05 | 2.149e-16 | 9.992e-16 | 4318 | 3461/4318 | 31.105 | -0.048 | 0.074 | 0.000110089 |
| 252 | `static_spectrum_material_out_of_spec_stress_r0000_seed52260825.npz` | True | 6.495e-05 | 1.151e-13 | 3.680e-13 | 1488 | 1200/1488 | 10.740 | -0.882 | 0.582 | -1.11707e-05 |
| 253 | `static_spectrum_material_out_of_spec_stress_r0001_seed52260826.npz` | True | 5.173e-05 | 2.187e-16 | 9.992e-16 | 4712 | 4637/4712 | 35.429 | 6.056 | 0.202 | -0.099971 |
| 254 | `static_spectrum_material_out_of_spec_stress_r0002_seed52260827.npz` | True | 5.248e-05 | 2.128e-16 | 1.110e-15 | 4175 | 4081/4175 | 31.223 | 6.046 | 0.199 | -0.0999699 |
| 255 | `static_spectrum_material_out_of_spec_stress_r0003_seed52260828.npz` | True | 7.901e-05 | 1.212e-13 | 3.696e-13 | 2727 | 2268/2727 | 19.736 | -0.225 | 1.687 | -5.18055e-06 |
| 256 | `static_spectrum_material_out_of_spec_stress_r0004_seed52260829.npz` | True | 4.852e-05 | 2.418e-16 | 8.882e-16 | 4106 | 3995/4106 | 30.632 | 6.143 | 1.123 | 0.1 |
| 257 | `static_spectrum_material_out_of_spec_stress_r0005_seed52260830.npz` | True | 3.480e-05 | 1.217e-13 | 3.760e-13 | 1895 | 1481/1895 | 13.588 | -0.509 | 0.711 | -5.64423e-06 |
| 258 | `static_spectrum_material_out_of_spec_stress_r0006_seed52260831.npz` | True | 2.263e-05 | 2.133e-16 | 8.882e-16 | 3643 | 3284/3643 | 26.655 | 5.686 | 1.074 | 0.1 |
| 259 | `static_spectrum_material_out_of_spec_stress_r0007_seed52260832.npz` | True | 2.805e-05 | 2.311e-16 | 9.992e-16 | 3452 | 2756/3452 | 24.773 | -0.519 | 1.055 | -7.15822e-06 |
| 260 | `static_spectrum_material_out_of_spec_stress_r0008_seed52260833.npz` | True | 8.820e-05 | 2.381e-16 | 8.882e-16 | 2226 | 2017/2226 | 16.312 | 5.598 | 1.141 | -0.0999658 |
| 261 | `static_spectrum_material_out_of_spec_stress_r0009_seed52260834.npz` | True | 7.312e-05 | 2.112e-16 | 1.110e-15 | 4309 | 3978/4309 | 31.838 | 5.461 | 1.225 | 0.1 |
| 262 | `static_spectrum_material_spec_limit_r0000_seed51260825.npz` | True | 1.757e-05 | 2.216e-16 | 9.992e-16 | 4007 | 3726/4007 | 29.530 | 5.367 | 0.284 | 0.1 |
| 263 | `static_spectrum_material_spec_limit_r0001_seed51260826.npz` | True | 2.672e-05 | 1.223e-13 | 3.716e-13 | 3176 | 2630/3176 | 23.064 | -0.375 | 0.576 | -2.78083e-06 |
| 264 | `static_spectrum_material_spec_limit_r0002_seed51260827.npz` | True | 2.618e-05 | 2.167e-16 | 9.992e-16 | 2377 | 2046/2377 | 17.357 | -0.365 | 0.549 | 2.75342e-07 |
| 265 | `static_spectrum_material_spec_limit_r0003_seed51260828.npz` | True | 2.938e-05 | 1.162e-13 | 3.696e-13 | 1628 | 1330/1628 | 11.783 | -0.350 | 0.203 | -3.1683e-07 |
| 266 | `static_spectrum_material_spec_limit_r0004_seed51260829.npz` | True | 2.148e-05 | 2.193e-16 | 9.992e-16 | 4584 | 4267/4584 | 33.882 | 5.547 | 0.495 | 0.1 |
| 267 | `static_spectrum_material_spec_limit_r0005_seed51260830.npz` | False | 2.013e-05 | nan | nan | 4800 | 3824/4800 | 34.677 | nan | nan | nan |
| 268 | `static_spectrum_material_spec_limit_r0006_seed51260831.npz` | True | 2.440e-05 | 1.223e-13 | 3.730e-13 | 4241 | 3309/4241 | 30.416 | -0.347 | 0.074 | -5.50973e-06 |
| 269 | `static_spectrum_material_spec_limit_r0007_seed51260832.npz` | True | 2.369e-05 | 2.379e-16 | 8.882e-16 | 4639 | 3584/4639 | 33.297 | 0.047 | 0.618 | 7.43884e-06 |
| 270 | `static_spectrum_material_spec_limit_r0008_seed51260833.npz` | True | 1.845e-05 | 2.224e-16 | 8.882e-16 | 4313 | 3247/4313 | 30.836 | -0.208 | 0.272 | 1.13868e-05 |
| 271 | `static_spectrum_material_spec_limit_r0009_seed51260834.npz` | True | 1.307e-05 | 2.184e-16 | 1.110e-15 | 4360 | 3685/4360 | 31.742 | 2.438 | 0.650 | -0.0653572 |
| 272 | `static_spectrum_material_typical_r0000_seed49260825.npz` | True | 1.216e-05 | 2.283e-16 | 9.992e-16 | 4221 | 3242/4221 | 30.300 | 0.802 | 0.068 | -0.0395264 |
| 273 | `static_spectrum_material_typical_r0001_seed49260826.npz` | True | 1.211e-05 | 2.305e-16 | 1.110e-15 | 3987 | 3242/3987 | 28.831 | -0.035 | 0.020 | 0.000125538 |
| 274 | `static_spectrum_material_typical_r0002_seed49260827.npz` | False | 1.229e-05 | nan | nan | 4800 | 3853/4800 | 34.626 | nan | nan | nan |
| 275 | `static_spectrum_material_typical_r0003_seed49260828.npz` | True | 1.216e-05 | 2.180e-16 | 9.992e-16 | 4655 | 3668/4655 | 33.364 | 0.510 | 0.019 | 0.0308417 |
| 276 | `static_spectrum_material_typical_r0004_seed49260829.npz` | False | 1.219e-05 | nan | nan | 4800 | 3922/4800 | 34.671 | nan | nan | nan |
| 277 | `static_spectrum_material_typical_r0005_seed49260830.npz` | False | 1.222e-05 | nan | nan | 4800 | 4106/4800 | 34.928 | nan | nan | nan |
| 278 | `static_spectrum_material_typical_r0006_seed49260831.npz` | True | 1.196e-05 | 2.134e-16 | 8.882e-16 | 4663 | 3709/4663 | 33.595 | 0.003 | 0.027 | 0.000124466 |
| 279 | `static_spectrum_material_typical_r0007_seed49260832.npz` | True | 1.223e-05 | 2.165e-16 | 8.882e-16 | 4373 | 3636/4373 | 31.650 | 1.106 | 0.066 | 0.0463562 |
| 280 | `static_spectrum_material_typical_r0008_seed49260833.npz` | False | 1.198e-05 | nan | nan | 4800 | 3522/4800 | 34.216 | nan | nan | nan |
| 281 | `static_spectrum_material_typical_r0009_seed49260834.npz` | True | 1.245e-05 | 2.198e-16 | 1.110e-15 | 3722 | 2866/3722 | 26.807 | -0.009 | 0.040 | 8.06584e-05 |
| 282 | `static_spectrum_source_center_drift_in_spec_r0000_seed26260825.npz` | True | 5.632e-05 | 2.439e-16 | 9.992e-16 | 1506 | 1371/1506 | 11.118 | 0.338 | 0.821 | -0.0196212 |
| 283 | `static_spectrum_source_center_drift_in_spec_r0001_seed26260826.npz` | True | 5.659e-05 | 2.193e-16 | 9.992e-16 | 4497 | 3390/4497 | 32.175 | -0.136 | 0.827 | 0.00120799 |
| 284 | `static_spectrum_source_center_drift_in_spec_r0002_seed26260827.npz` | True | 5.897e-05 | 2.186e-16 | 9.992e-16 | 4080 | 3738/4080 | 30.301 | 0.339 | 0.862 | -0.0192982 |
| 285 | `static_spectrum_source_center_drift_in_spec_r0003_seed26260828.npz` | True | 5.223e-05 | 2.342e-16 | 8.882e-16 | 852 | 607/852 | 6.053 | 0.390 | 0.760 | -0.0225002 |
| 286 | `static_spectrum_source_center_drift_in_spec_r0004_seed26260829.npz` | True | 5.120e-05 | 2.227e-16 | 9.992e-16 | 330 | 294/330 | 2.433 | 0.436 | 0.744 | -0.0244915 |
| 287 | `static_spectrum_source_center_drift_in_spec_r0005_seed26260830.npz` | True | 5.905e-05 | 2.265e-16 | 1.110e-15 | 3749 | 2828/3749 | 26.951 | -0.142 | 0.861 | -0.000420299 |
| 288 | `static_spectrum_source_center_drift_in_spec_r0006_seed26260831.npz` | True | 5.542e-05 | 2.254e-16 | 8.882e-16 | 2524 | 1993/2524 | 18.218 | -0.132 | 0.806 | 0.0014495 |
| 289 | `static_spectrum_source_center_drift_in_spec_r0007_seed26260832.npz` | True | 5.976e-05 | 2.116e-16 | 9.992e-16 | 4677 | 3790/4677 | 33.889 | 0.313 | 0.873 | -0.0178531 |
| 290 | `static_spectrum_source_center_drift_in_spec_r0008_seed26260833.npz` | True | 5.666e-05 | 2.240e-16 | 9.992e-16 | 3466 | 2896/3466 | 25.325 | -0.135 | 0.827 | 0.00135191 |
| 291 | `static_spectrum_source_center_drift_in_spec_r0009_seed26260834.npz` | False | 6.080e-05 | nan | nan | 4800 | 3841/4800 | 34.679 | nan | nan | nan |
| 292 | `static_spectrum_source_center_drift_out_of_spec_stress_r0000_seed28260825.npz` | True | 6.017e-04 | 2.483e-16 | 1.110e-15 | 339 | 289/339 | 2.475 | 1.229 | 5.073 | -0.0258989 |
| 293 | `static_spectrum_source_center_drift_out_of_spec_stress_r0001_seed28260826.npz` | True | 6.306e-04 | 2.360e-16 | 9.992e-16 | 2889 | 2414/2889 | 20.992 | 0.857 | 5.090 | -0.000747124 |
| 294 | `static_spectrum_source_center_drift_out_of_spec_stress_r0002_seed28260827.npz` | True | 5.765e-04 | 1.056e-13 | 3.250e-13 | 422 | 320/422 | 3.033 | -0.844 | 5.171 | -3.82081e-05 |
| 295 | `static_spectrum_source_center_drift_out_of_spec_stress_r0003_seed28260828.npz` | True | 5.672e-04 | 2.201e-16 | 8.882e-16 | 204 | 181/204 | 1.499 | -0.555 | 5.210 | 0.0239414 |
| 296 | `static_spectrum_source_center_drift_out_of_spec_stress_r0004_seed28260829.npz` | True | 5.798e-04 | 2.155e-16 | 9.992e-16 | 700 | 601/700 | 5.210 | -0.839 | 5.158 | 0.00183598 |
| 297 | `static_spectrum_source_center_drift_out_of_spec_stress_r0005_seed28260830.npz` | True | 6.286e-04 | 1.068e-13 | 3.492e-13 | 1287 | 1044/1287 | 9.370 | 0.859 | 5.090 | -0.000649314 |
| 298 | `static_spectrum_source_center_drift_out_of_spec_stress_r0006_seed28260831.npz` | True | 6.346e-04 | 2.145e-16 | 9.992e-16 | 3073 | 2497/3073 | 22.248 | 0.854 | 5.089 | 0.000847326 |
| 299 | `static_spectrum_source_center_drift_out_of_spec_stress_r0007_seed28260832.npz` | True | 5.968e-04 | 2.121e-16 | 8.882e-16 | 304 | 258/304 | 2.230 | 1.162 | 5.056 | -0.0232852 |
| 300 | `static_spectrum_source_center_drift_out_of_spec_stress_r0008_seed28260833.npz` | True | 6.356e-04 | 1.060e-13 | 3.526e-13 | 4030 | 3159/4030 | 28.966 | 0.853 | 5.089 | -0.000901604 |
| 301 | `static_spectrum_source_center_drift_out_of_spec_stress_r0009_seed28260834.npz` | True | 6.187e-04 | 2.419e-16 | 8.882e-16 | 190 | 164/190 | 1.392 | 0.873 | 5.092 | 0.0029586 |
| 302 | `static_spectrum_source_center_drift_spec_limit_r0000_seed27260825.npz` | True | 2.774e-04 | 2.172e-16 | 8.882e-16 | 4110 | 3219/4110 | 29.595 | 0.770 | 4.156 | 0.00123389 |
| 303 | `static_spectrum_source_center_drift_spec_limit_r0001_seed27260826.npz` | True | 2.767e-04 | 2.664e-16 | 9.992e-16 | 2497 | 2097/2497 | 18.234 | -0.635 | 3.899 | -7.39006e-05 |
| 304 | `static_spectrum_source_center_drift_spec_limit_r0002_seed27260827.npz` | True | 2.957e-04 | 2.129e-16 | 8.882e-16 | 1289 | 1032/1289 | 9.297 | 0.825 | 4.407 | 0.000431719 |
| 305 | `static_spectrum_source_center_drift_spec_limit_r0003_seed27260828.npz` | True | 2.767e-04 | 2.141e-16 | 8.882e-16 | 4281 | 3401/4281 | 30.859 | 0.769 | 4.151 | 0.00125224 |
| 306 | `static_spectrum_source_center_drift_spec_limit_r0004_seed27260829.npz` | True | 2.861e-04 | 2.145e-16 | 9.992e-16 | 1618 | 1423/1618 | 11.826 | 0.796 | 4.274 | -0.00112667 |
| 307 | `static_spectrum_source_center_drift_spec_limit_r0005_seed27260830.npz` | True | 2.866e-04 | 2.142e-16 | 9.992e-16 | 2826 | 2287/2826 | 20.445 | 0.798 | 4.283 | 0.0011534 |
| 308 | `static_spectrum_source_center_drift_spec_limit_r0006_seed27260831.npz` | True | 2.841e-04 | 2.365e-16 | 8.882e-16 | 2512 | 1946/2512 | 18.079 | -0.652 | 4.005 | 0.00106387 |
| 309 | `static_spectrum_source_center_drift_spec_limit_r0007_seed27260832.npz` | True | 2.757e-04 | 3.008e-16 | 1.277e-15 | 1280 | 1152/1280 | 9.425 | -0.634 | 3.891 | -5.47466e-05 |
| 310 | `static_spectrum_source_center_drift_spec_limit_r0008_seed27260833.npz` | True | 2.770e-04 | 2.151e-16 | 1.110e-15 | 3810 | 3026/3810 | 27.501 | 0.769 | 4.152 | 0.00112579 |
| 311 | `static_spectrum_source_center_drift_spec_limit_r0009_seed27260834.npz` | True | 2.771e-04 | 2.198e-16 | 8.882e-16 | 3251 | 2720/3251 | 23.623 | 0.770 | 4.154 | -0.00119493 |
| 312 | `static_spectrum_source_center_drift_typical_r0000_seed25260825.npz` | True | 1.610e-05 | 2.190e-16 | 8.882e-16 | 4790 | 3790/4790 | 34.604 | 0.142 | 0.154 | 0.0150033 |
| 313 | `static_spectrum_source_center_drift_typical_r0001_seed25260826.npz` | True | 1.779e-05 | 2.185e-16 | 1.110e-15 | 4484 | 3700/4484 | 32.490 | -0.034 | 0.207 | 0.000847869 |
| 314 | `static_spectrum_source_center_drift_typical_r0002_seed25260827.npz` | True | 1.700e-05 | 2.185e-16 | 8.882e-16 | 4611 | 3769/4611 | 33.388 | -0.032 | 0.195 | -0.000716201 |
| 315 | `static_spectrum_source_center_drift_typical_r0003_seed25260828.npz` | True | 1.617e-05 | 2.227e-16 | 9.992e-16 | 3680 | 3004/3680 | 26.680 | -0.030 | 0.180 | -0.000659446 |
| 316 | `static_spectrum_source_center_drift_typical_r0004_seed25260829.npz` | True | 1.606e-05 | 2.327e-16 | 9.992e-16 | 4703 | 4024/4703 | 34.412 | -0.029 | 0.176 | -0.00116944 |
| 317 | `static_spectrum_source_center_drift_typical_r0005_seed25260830.npz` | True | 1.584e-05 | 2.261e-16 | 8.882e-16 | 3793 | 3134/3793 | 27.568 | -0.029 | 0.172 | 0.000642347 |
| 318 | `static_spectrum_source_center_drift_typical_r0006_seed25260831.npz` | True | 1.876e-05 | 2.429e-16 | 9.992e-16 | 4054 | 3027/4054 | 29.013 | 0.052 | 0.211 | 0.00555645 |
| 319 | `static_spectrum_source_center_drift_typical_r0007_seed25260832.npz` | True | 1.736e-05 | 2.216e-16 | 8.882e-16 | 2972 | 2466/2972 | 21.464 | 0.159 | 0.187 | -0.0157101 |
| 320 | `static_spectrum_source_center_drift_typical_r0008_seed25260833.npz` | True | 1.654e-05 | 2.451e-16 | 9.992e-16 | 4587 | 3656/4587 | 33.089 | 0.214 | 0.169 | -0.0189616 |
| 321 | `static_spectrum_source_center_drift_typical_r0009_seed25260834.npz` | True | 1.804e-05 | 2.277e-16 | 9.992e-16 | 3618 | 2757/3618 | 25.888 | -0.035 | 0.214 | -0.000680619 |
| 322 | `static_spectrum_source_power_in_spec_r0000_seed30260825.npz` | True | 9.820e-04 | 2.321e-16 | 1.110e-15 | 182 | 153/182 | 1.323 | 3.676 | 4.529 | 0.0740654 |
| 323 | `static_spectrum_source_power_in_spec_r0001_seed30260826.npz` | True | 1.063e-03 | 2.280e-16 | 9.992e-16 | 1973 | 1702/1973 | 14.395 | 5.500 | 1.890 | 0.1 |
| 324 | `static_spectrum_source_power_in_spec_r0002_seed30260827.npz` | True | 1.033e-03 | 2.490e-16 | 1.221e-15 | 1890 | 1496/1890 | 13.639 | -0.484 | 3.127 | 0.000480379 |
| 325 | `static_spectrum_source_power_in_spec_r0003_seed30260828.npz` | True | 8.240e-04 | 2.325e-16 | 1.110e-15 | 828 | 682/828 | 6.009 | -0.617 | 5.093 | -0.000124802 |
| 326 | `static_spectrum_source_power_in_spec_r0004_seed30260829.npz` | True | 7.845e-04 | 2.650e-16 | 9.992e-16 | 2501 | 1876/2501 | 17.901 | -0.789 | 5.164 | 1.31627e-05 |
| 327 | `static_spectrum_source_power_in_spec_r0005_seed30260830.npz` | True | 1.000e-03 | 2.345e-16 | 8.882e-16 | 1205 | 965/1205 | 8.703 | -0.663 | 5.161 | -3.15896e-05 |
| 328 | `static_spectrum_source_power_in_spec_r0006_seed30260831.npz` | True | 8.163e-04 | 2.120e-16 | 8.882e-16 | 2223 | 1706/2223 | 15.957 | 0.427 | 2.393 | -0.00282973 |
| 329 | `static_spectrum_source_power_in_spec_r0007_seed30260832.npz` | True | 7.537e-04 | 2.660e-16 | 7.772e-16 | 2318 | 2081/2318 | 17.053 | 4.998 | 1.495 | 0.1 |
| 330 | `static_spectrum_source_power_in_spec_r0008_seed30260833.npz` | True | 6.456e-04 | 2.850e-16 | 1.332e-15 | 1339 | 1077/1339 | 9.681 | -0.712 | 5.116 | -6.8487e-06 |
| 331 | `static_spectrum_source_power_in_spec_r0009_seed30260834.npz` | True | 7.251e-04 | 2.153e-16 | 8.882e-16 | 635 | 537/635 | 4.620 | 5.171 | 4.494 | -0.0923245 |
| 332 | `static_spectrum_source_power_out_of_spec_stress_r0000_seed32260825.npz` | True | 1.030e-02 | 2.265e-16 | 8.882e-16 | 630 | 485/630 | 4.594 | -0.690 | 5.127 | -0.00164895 |
| 333 | `static_spectrum_source_power_out_of_spec_stress_r0001_seed32260826.npz` | True | 1.686e-02 | 2.315e-16 | 9.992e-16 | 1039 | 983/1039 | 7.753 | 2.612 | 5.320 | -0.0956674 |
| 334 | `static_spectrum_source_power_out_of_spec_stress_r0002_seed32260827.npz` | True | 1.196e-02 | 2.159e-16 | 9.992e-16 | 308 | 275/308 | 2.303 | 16.338 | 7.625 | 0.000111542 |
| 335 | `static_spectrum_source_power_out_of_spec_stress_r0003_seed32260828.npz` | True | 1.527e-02 | 2.119e-16 | 1.110e-15 | 297 | 240/297 | 2.185 | 8.487 | 6.602 | 0.000169266 |
| 336 | `static_spectrum_source_power_out_of_spec_stress_r0004_seed32260829.npz` | True | 9.381e-03 | 2.106e-16 | 8.882e-16 | 562 | 476/562 | 4.167 | -4.440 | 5.643 | 0.000274467 |
| 337 | `static_spectrum_source_power_out_of_spec_stress_r0005_seed32260830.npz` | True | 1.576e-02 | 2.519e-16 | 8.882e-16 | 215 | 184/215 | 1.594 | 10.995 | 7.056 | -5.23952e-05 |
| 338 | `static_spectrum_source_power_out_of_spec_stress_r0006_seed32260831.npz` | True | 1.042e-02 | 2.514e-16 | 9.992e-16 | 219 | 188/219 | 1.623 | -0.775 | 5.141 | -0.000555091 |
| 339 | `static_spectrum_source_power_out_of_spec_stress_r0007_seed32260832.npz` | True | 1.651e-02 | 2.449e-16 | 8.882e-16 | 701 | 644/701 | 5.215 | 7.430 | 5.550 | 0.1 |
| 340 | `static_spectrum_source_power_out_of_spec_stress_r0008_seed32260833.npz` | True | 1.439e-02 | 2.116e-16 | 1.110e-15 | 558 | 451/558 | 4.106 | -6.798 | 5.958 | 0.000109216 |
| 341 | `static_spectrum_source_power_out_of_spec_stress_r0009_seed32260834.npz` | True | 1.231e-02 | 2.221e-16 | 8.882e-16 | 473 | 401/473 | 3.482 | -1.205 | 5.205 | -0.000524683 |
| 342 | `static_spectrum_source_power_spec_limit_r0000_seed31260825.npz` | True | 2.811e-03 | 2.096e-16 | 9.992e-16 | 626 | 540/626 | 4.643 | 5.778 | 4.897 | 0.1 |
| 343 | `static_spectrum_source_power_spec_limit_r0001_seed31260826.npz` | True | 2.753e-03 | 2.202e-16 | 8.882e-16 | 536 | 432/536 | 3.869 | -0.350 | 5.090 | 0.000188447 |
| 344 | `static_spectrum_source_power_spec_limit_r0002_seed31260827.npz` | True | 3.422e-03 | 2.157e-16 | 8.882e-16 | 1316 | 1126/1316 | 9.768 | 5.498 | 5.013 | 0.1 |
| 345 | `static_spectrum_source_power_spec_limit_r0003_seed31260828.npz` | True | 3.066e-03 | 2.235e-16 | 8.882e-16 | 1452 | 1109/1452 | 10.394 | -0.445 | 5.246 | 0.000908042 |
| 346 | `static_spectrum_source_power_spec_limit_r0004_seed31260829.npz` | True | 3.330e-03 | 2.271e-16 | 8.882e-16 | 592 | 508/592 | 4.384 | 2.937 | 4.481 | -0.0662458 |
| 347 | `static_spectrum_source_power_spec_limit_r0005_seed31260830.npz` | True | 3.009e-03 | 2.223e-16 | 9.992e-16 | 1200 | 1135/1200 | 8.931 | 5.401 | 4.999 | -0.0997063 |
| 348 | `static_spectrum_source_power_spec_limit_r0006_seed31260831.npz` | True | 2.956e-03 | 2.226e-16 | 9.992e-16 | 324 | 254/324 | 2.347 | 1.817 | 4.950 | -0.0667265 |
| 349 | `static_spectrum_source_power_spec_limit_r0007_seed31260832.npz` | True | 2.095e-03 | 2.146e-16 | 8.882e-16 | 588 | 513/588 | 4.351 | 4.962 | 4.420 | 0.0919148 |
| 350 | `static_spectrum_source_power_spec_limit_r0008_seed31260833.npz` | True | 4.096e-03 | 2.128e-16 | 8.882e-16 | 1439 | 1242/1439 | 10.717 | 5.544 | 4.433 | 0.1 |
| 351 | `static_spectrum_source_power_spec_limit_r0009_seed31260834.npz` | True | 2.790e-03 | 2.280e-16 | 8.882e-16 | 1223 | 978/1223 | 8.947 | 0.516 | 4.778 | 0.00148327 |
| 352 | `static_spectrum_source_power_typical_r0000_seed29260825.npz` | True | 1.276e-04 | 2.268e-16 | 8.882e-16 | 3056 | 2723/3056 | 22.477 | 5.062 | 0.678 | 0.1 |
| 353 | `static_spectrum_source_power_typical_r0001_seed29260826.npz` | True | 1.636e-04 | 2.089e-16 | 9.992e-16 | 2440 | 1958/2440 | 17.601 | -0.026 | 0.537 | 4.12852e-05 |
| 354 | `static_spectrum_source_power_typical_r0002_seed29260827.npz` | True | 2.824e-04 | 2.676e-16 | 8.882e-16 | 232 | 178/232 | 1.655 | 0.370 | 0.735 | 0.0308223 |
| 355 | `static_spectrum_source_power_typical_r0003_seed29260828.npz` | True | 2.611e-04 | 2.188e-16 | 8.882e-16 | 1872 | 1504/1872 | 13.504 | -0.278 | 1.773 | 0.000611386 |
| 356 | `static_spectrum_source_power_typical_r0004_seed29260829.npz` | True | 1.593e-04 | 2.338e-16 | 1.110e-15 | 2541 | 2383/2541 | 18.877 | 5.402 | 1.439 | 0.1 |
| 357 | `static_spectrum_source_power_typical_r0005_seed29260830.npz` | True | 2.763e-04 | 2.161e-16 | 9.992e-16 | 3174 | 2933/3174 | 23.425 | 5.719 | 3.168 | 0.1 |
| 358 | `static_spectrum_source_power_typical_r0006_seed29260831.npz` | True | 2.604e-04 | 2.866e-16 | 9.992e-16 | 2467 | 2145/2467 | 18.074 | -0.171 | 1.116 | -0.000328536 |
| 359 | `static_spectrum_source_power_typical_r0007_seed29260832.npz` | True | 1.935e-04 | 2.146e-16 | 9.992e-16 | 2873 | 2663/2873 | 21.132 | 5.895 | 4.039 | 0.1 |
| 360 | `static_spectrum_source_power_typical_r0008_seed29260833.npz` | True | 1.498e-04 | 2.133e-16 | 8.882e-16 | 4248 | 3836/4248 | 31.323 | 5.239 | 0.491 | 0.1 |
| 361 | `static_spectrum_source_power_typical_r0009_seed29260834.npz` | True | 3.934e-04 | 2.364e-16 | 8.882e-16 | 3287 | 3077/3287 | 24.270 | 5.357 | 1.185 | 0.1 |
| 362 | `static_spectrum_thermal_drift_in_spec_r0000_seed42260825.npz` | True | 7.022e-05 | 2.573e-16 | 8.882e-16 | 4054 | 3173/4054 | 29.255 | -0.030 | 0.701 | 4.81648e-06 |
| 363 | `static_spectrum_thermal_drift_in_spec_r0001_seed42260826.npz` | True | 6.750e-05 | 2.374e-16 | 9.992e-16 | 4662 | 4465/4662 | 34.677 | 5.221 | 0.651 | 0.1 |
| 364 | `static_spectrum_thermal_drift_in_spec_r0002_seed42260827.npz` | True | 6.433e-05 | 2.132e-16 | 9.992e-16 | 1549 | 1244/1549 | 11.171 | -0.028 | 0.630 | 3.73854e-06 |
| 365 | `static_spectrum_thermal_drift_in_spec_r0003_seed42260828.npz` | True | 6.225e-05 | 2.158e-16 | 1.110e-15 | 4705 | 4465/4705 | 34.951 | 5.216 | 0.597 | 0.1 |
| 366 | `static_spectrum_thermal_drift_in_spec_r0004_seed42260829.npz` | True | 6.875e-05 | 8.763e-14 | 3.706e-13 | 2209 | 1797/2209 | 15.967 | -0.029 | 0.683 | -1.87867e-07 |
| 367 | `static_spectrum_thermal_drift_in_spec_r0005_seed42260830.npz` | True | 7.107e-05 | 2.276e-16 | 8.882e-16 | 2138 | 1869/2138 | 15.688 | 5.225 | 0.687 | 0.1 |
| 368 | `static_spectrum_thermal_drift_in_spec_r0006_seed42260831.npz` | True | 6.672e-05 | 2.247e-16 | 1.110e-15 | 2078 | 1911/2078 | 15.385 | 5.220 | 0.641 | 0.1 |
| 369 | `static_spectrum_thermal_drift_in_spec_r0007_seed42260832.npz` | True | 7.114e-05 | 2.414e-16 | 1.110e-15 | 2290 | 1884/2290 | 16.603 | -0.030 | 0.708 | 3.61103e-06 |
| 370 | `static_spectrum_thermal_drift_in_spec_r0008_seed42260833.npz` | True | 6.383e-05 | 2.277e-16 | 1.110e-15 | 4414 | 4079/4414 | 32.692 | 5.218 | 0.613 | 0.1 |
| 371 | `static_spectrum_thermal_drift_in_spec_r0009_seed42260834.npz` | True | 6.454e-05 | 2.168e-16 | 1.110e-15 | 2317 | 2028/2317 | 16.916 | 5.218 | 0.624 | 0.1 |
| 372 | `static_spectrum_thermal_drift_out_of_spec_stress_r0000_seed44260825.npz` | True | 4.711e-04 | 2.176e-16 | 9.992e-16 | 3285 | 3098/3285 | 24.292 | 6.281 | 4.679 | -0.0999884 |
| 373 | `static_spectrum_thermal_drift_out_of_spec_stress_r0001_seed44260826.npz` | True | 4.366e-04 | 2.238e-16 | 8.882e-16 | 2044 | 1575/2044 | 14.652 | 0.165 | 5.033 | 4.70341e-06 |
| 374 | `static_spectrum_thermal_drift_out_of_spec_stress_r0002_seed44260827.npz` | True | 5.024e-04 | 2.411e-16 | 8.882e-16 | 1864 | 1737/1864 | 13.782 | 6.366 | 4.957 | -0.0999873 |
| 375 | `static_spectrum_thermal_drift_out_of_spec_stress_r0003_seed44260828.npz` | True | 4.572e-04 | 2.188e-16 | 9.992e-16 | 2470 | 2231/2470 | 18.174 | 6.173 | 4.303 | 0.1 |
| 376 | `static_spectrum_thermal_drift_out_of_spec_stress_r0004_seed44260829.npz` | True | 4.692e-04 | 2.270e-16 | 9.992e-16 | 934 | 833/934 | 6.852 | 6.259 | 4.600 | 0.1 |
| 377 | `static_spectrum_thermal_drift_out_of_spec_stress_r0005_seed44260830.npz` | True | 4.572e-04 | 2.186e-16 | 8.882e-16 | 2281 | 2112/2281 | 16.874 | 6.173 | 4.301 | 0.1 |
| 378 | `static_spectrum_thermal_drift_out_of_spec_stress_r0006_seed44260831.npz` | True | 4.668e-04 | 2.292e-16 | 9.992e-16 | 2421 | 2277/2421 | 18.010 | 6.241 | 4.536 | 0.1 |
| 379 | `static_spectrum_thermal_drift_out_of_spec_stress_r0007_seed44260832.npz` | True | 4.162e-04 | 2.985e-16 | 1.166e-15 | 1076 | 872/1076 | 7.782 | 0.187 | 4.883 | -1.25175e-05 |
| 380 | `static_spectrum_thermal_drift_out_of_spec_stress_r0008_seed44260833.npz` | True | 4.783e-04 | 2.273e-16 | 1.110e-15 | 1796 | 1675/1796 | 13.330 | 6.332 | 4.851 | 0.1 |
| 381 | `static_spectrum_thermal_drift_out_of_spec_stress_r0009_seed44260834.npz` | True | 4.922e-04 | 2.240e-16 | 8.882e-16 | 1100 | 1028/1100 | 8.119 | 6.478 | 5.352 | 0.1 |
| 382 | `static_spectrum_thermal_drift_spec_limit_r0000_seed43260825.npz` | True | 1.340e-04 | 2.133e-16 | 8.882e-16 | 1267 | 1006/1267 | 9.194 | -0.042 | 1.388 | 2.78096e-05 |
| 383 | `static_spectrum_thermal_drift_spec_limit_r0001_seed43260826.npz` | True | 1.372e-04 | 2.394e-16 | 9.992e-16 | 3930 | 3817/3930 | 29.266 | 5.295 | 1.318 | -0.0999783 |
| 384 | `static_spectrum_thermal_drift_spec_limit_r0002_seed43260827.npz` | True | 1.454e-04 | 2.186e-16 | 9.992e-16 | 3506 | 3341/3506 | 25.990 | 5.308 | 1.391 | 0.1 |
| 385 | `static_spectrum_thermal_drift_spec_limit_r0003_seed43260828.npz` | True | 1.447e-04 | 2.300e-16 | 1.110e-15 | 3075 | 2829/3075 | 22.715 | 5.308 | 1.386 | 0.1 |
| 386 | `static_spectrum_thermal_drift_spec_limit_r0004_seed43260829.npz` | True | 1.347e-04 | 1.197e-13 | 3.702e-13 | 896 | 785/896 | 6.545 | -0.042 | 1.396 | -1.20256e-06 |
| 387 | `static_spectrum_thermal_drift_spec_limit_r0005_seed43260830.npz` | True | 1.472e-04 | 2.246e-16 | 9.992e-16 | 3324 | 2806/3324 | 24.241 | 5.309 | 1.410 | 0.1 |
| 388 | `static_spectrum_thermal_drift_spec_limit_r0006_seed43260831.npz` | True | 1.431e-04 | 3.422e-16 | 1.110e-15 | 1698 | 1352/1698 | 12.270 | -0.042 | 1.485 | -5.32376e-07 |
| 389 | `static_spectrum_thermal_drift_spec_limit_r0007_seed43260832.npz` | True | 1.446e-04 | 2.614e-16 | 9.992e-16 | 2642 | 2404/2642 | 19.615 | 5.308 | 1.386 | 0.1 |
| 390 | `static_spectrum_thermal_drift_spec_limit_r0008_seed43260833.npz` | True | 1.356e-04 | 2.127e-16 | 8.882e-16 | 2058 | 1619/2058 | 14.945 | -0.042 | 1.408 | 2.87105e-05 |
| 391 | `static_spectrum_thermal_drift_spec_limit_r0009_seed43260834.npz` | True | 1.383e-04 | 2.148e-16 | 9.992e-16 | 2520 | 2306/2520 | 18.574 | 5.300 | 1.325 | 0.1 |
| 392 | `static_spectrum_thermal_drift_typical_r0000_seed41260825.npz` | False | 2.749e-05 | nan | nan | 4800 | 3802/4800 | 34.556 | nan | nan | nan |
| 393 | `static_spectrum_thermal_drift_typical_r0001_seed41260826.npz` | True | 2.295e-05 | 2.167e-16 | 9.992e-16 | 1178 | 1084/1178 | 8.668 | -0.008 | 0.177 | 2.35188e-06 |
| 394 | `static_spectrum_thermal_drift_typical_r0002_seed41260827.npz` | True | 2.486e-05 | 2.199e-16 | 8.882e-16 | 3082 | 2430/3082 | 22.362 | -0.010 | 0.200 | 2.52054e-06 |
| 395 | `static_spectrum_thermal_drift_typical_r0003_seed41260828.npz` | True | 2.679e-05 | 3.527e-16 | 1.110e-15 | 4156 | 3658/4156 | 30.575 | 0.018 | 0.232 | -0.000316123 |
| 396 | `static_spectrum_thermal_drift_typical_r0004_seed41260829.npz` | True | 2.186e-05 | 2.422e-16 | 9.992e-16 | 3612 | 2934/3612 | 31.936 | 0.013 | 0.178 | 0.000137707 |
| 397 | `static_spectrum_thermal_drift_typical_r0005_seed41260830.npz` | True | 2.455e-05 | 1.069e-13 | 3.511e-13 | 4340 | 3425/4340 | 31.328 | 0.017 | 0.199 | -0.000158877 |
| 398 | `static_spectrum_thermal_drift_typical_r0006_seed41260831.npz` | False | 2.778e-05 | nan | nan | 4800 | 3699/4800 | 34.491 | nan | nan | nan |
| 399 | `static_spectrum_thermal_drift_typical_r0007_seed41260832.npz` | True | 2.323e-05 | 2.357e-16 | 9.992e-16 | 2681 | 2269/2681 | 19.504 | -0.008 | 0.186 | -3.84763e-06 |
| 400 | `static_spectrum_thermal_drift_typical_r0008_seed41260833.npz` | True | 2.503e-05 | 2.175e-16 | 8.882e-16 | 3840 | 3124/3840 | 27.726 | 0.016 | 0.208 | 0.000324209 |
| 401 | `static_spectrum_thermal_drift_typical_r0009_seed41260834.npz` | True | 2.223e-05 | 2.121e-16 | 9.992e-16 | 3484 | 2888/3484 | 25.275 | 0.014 | 0.178 | 0.00010196 |

## Scientific abnormal cases

- Boundary-hit cases: `215/401`. Same-parameter CPU/GPU closure still passes for these cases, so they are inversion/optimization issues rather than GPU-kernel failures.
- Case 1 `static_spectrum_absolute_accuracy_in_spec_r0000_seed46260825.npz`: boundary hits `['PSS', 'Angle']`; Air error `-4.368 nm`; film MAE `5.026 nm`; angle error `0.1 deg`.
- Case 2 `static_spectrum_absolute_accuracy_in_spec_r0001_seed46260826.npz`: boundary hits `['PSS', 'Angle']`; Air error `-1.898 nm`; film MAE `5.058 nm`; angle error `0.1 deg`.
- Case 3 `static_spectrum_absolute_accuracy_in_spec_r0002_seed46260827.npz`: boundary hits `['PSS']`; Air error `6.440 nm`; film MAE `4.410 nm`; angle error `-0.000282735 deg`.
- Case 4 `static_spectrum_absolute_accuracy_in_spec_r0003_seed46260828.npz`: boundary hits `['PSS', 'SOC']`; Air error `15.410 nm`; film MAE `7.456 nm`; angle error `3.89265e-05 deg`.
- Case 5 `static_spectrum_absolute_accuracy_in_spec_r0004_seed46260829.npz`: boundary hits `['PSS', 'SOC']`; Air error `11.845 nm`; film MAE `6.826 nm`; angle error `1.26436e-06 deg`.
- Case 6 `static_spectrum_absolute_accuracy_in_spec_r0005_seed46260830.npz`: boundary hits `['PSS']`; Air error `7.164 nm`; film MAE `5.903 nm`; angle error `-0.000182401 deg`.
- Case 7 `static_spectrum_absolute_accuracy_in_spec_r0006_seed46260831.npz`: boundary hits `['PSS', 'Angle']`; Air error `-2.395 nm`; film MAE `5.022 nm`; angle error `0.1 deg`.
- Case 8 `static_spectrum_absolute_accuracy_in_spec_r0007_seed46260832.npz`: boundary hits `['PSS']`; Air error `2.791 nm`; film MAE `4.511 nm`; angle error `-0.000348221 deg`.
- Case 9 `static_spectrum_absolute_accuracy_in_spec_r0008_seed46260833.npz`: boundary hits `['PSS']`; Air error `8.688 nm`; film MAE `5.528 nm`; angle error `3.39354e-05 deg`.
- Case 10 `static_spectrum_absolute_accuracy_in_spec_r0009_seed46260834.npz`: boundary hits `['PSS']`; Air error `5.448 nm`; film MAE `5.440 nm`; angle error `-0.000131492 deg`.
- Case 11 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0000_seed48260825.npz`: boundary hits `['SOC']`; Air error `-24.475 nm`; film MAE `5.710 nm`; angle error `-0.000153851 deg`.
- Case 12 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0001_seed48260826.npz`: boundary hits `['HSQ', 'PSS']`; Air error `27.356 nm`; film MAE `6.941 nm`; angle error `0.000295482 deg`.
- Case 13 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0002_seed48260827.npz`: boundary hits `['SOC']`; Air error `-22.726 nm`; film MAE `6.539 nm`; angle error `-3.62166e-05 deg`.
- Case 14 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0003_seed48260828.npz`: boundary hits `['PSS']`; Air error `-5.234 nm`; film MAE `4.890 nm`; angle error `0.0118474 deg`.
- Case 15 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0004_seed48260829.npz`: boundary hits `['HSQ', 'PSS', 'SOC']`; Air error `22.936 nm`; film MAE `8.695 nm`; angle error `0.000364629 deg`.
- Case 16 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0005_seed48260830.npz`: boundary hits `['HSQ', 'PSS']`; Air error `25.747 nm`; film MAE `7.541 nm`; angle error `-1.46512e-05 deg`.
- Case 17 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0006_seed48260831.npz`: boundary hits `['PSS', 'SOC']`; Air error `-18.783 nm`; film MAE `7.670 nm`; angle error `7.40522e-05 deg`.
- Case 18 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0007_seed48260832.npz`: boundary hits `['HSQ', 'PSS', 'SOC']`; Air error `22.330 nm`; film MAE `8.617 nm`; angle error `6.42972e-05 deg`.
- Case 19 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0008_seed48260833.npz`: boundary hits `['HSQ', 'PSS']`; Air error `26.653 nm`; film MAE `7.438 nm`; angle error `-0.000273156 deg`.
- Case 20 `static_spectrum_absolute_accuracy_out_of_spec_stress_r0009_seed48260834.npz`: boundary hits `['HSQ', 'PSS']`; Air error `28.289 nm`; film MAE `6.950 nm`; angle error `-2.42701e-05 deg`.
- Case 22 `static_spectrum_absolute_accuracy_spec_limit_r0001_seed47260826.npz`: boundary hits `['HSQ', 'PSS']`; Air error `22.181 nm`; film MAE `8.202 nm`; angle error `3.21617e-05 deg`.
- Case 23 `static_spectrum_absolute_accuracy_spec_limit_r0002_seed47260827.npz`: boundary hits `['HSQ', 'PSS']`; Air error `23.342 nm`; film MAE `7.919 nm`; angle error `0.00024627 deg`.
- Case 24 `static_spectrum_absolute_accuracy_spec_limit_r0003_seed47260828.npz`: boundary hits `['PSS', 'SOC']`; Air error `18.028 nm`; film MAE `7.930 nm`; angle error `-0.000520681 deg`.
- Case 25 `static_spectrum_absolute_accuracy_spec_limit_r0004_seed47260829.npz`: boundary hits `['HSQ', 'PSS', 'SOC']`; Air error `20.771 nm`; film MAE `8.457 nm`; angle error `-2.71955e-05 deg`.
- Case 26 `static_spectrum_absolute_accuracy_spec_limit_r0005_seed47260830.npz`: boundary hits `['PSS', 'SOC']`; Air error `4.713 nm`; film MAE `5.652 nm`; angle error `0.00084046 deg`.
- Case 27 `static_spectrum_absolute_accuracy_spec_limit_r0006_seed47260831.npz`: boundary hits `['PSS']`; Air error `-2.182 nm`; film MAE `4.937 nm`; angle error `0.00134249 deg`.
- Case 28 `static_spectrum_absolute_accuracy_spec_limit_r0007_seed47260832.npz`: boundary hits `['PSS', 'SOC', 'Angle']`; Air error `-3.293 nm`; film MAE `6.202 nm`; angle error `0.1 deg`.
- Case 29 `static_spectrum_absolute_accuracy_spec_limit_r0008_seed47260833.npz`: boundary hits `['SOC']`; Air error `-12.120 nm`; film MAE `6.352 nm`; angle error `-0.0935124 deg`.
- Case 30 `static_spectrum_absolute_accuracy_spec_limit_r0009_seed47260834.npz`: boundary hits `['PSS', 'SOC']`; Air error `17.728 nm`; film MAE `7.886 nm`; angle error `0.000325103 deg`.
- Case 31 `static_spectrum_absolute_accuracy_typical_r0000_seed45260825.npz`: boundary hits `['PSS']`; Air error `6.068 nm`; film MAE `4.727 nm`; angle error `6.39077e-06 deg`.
- Case 32 `static_spectrum_absolute_accuracy_typical_r0001_seed45260826.npz`: boundary hits `['PSS', 'Angle']`; Air error `2.886 nm`; film MAE `5.097 nm`; angle error `0.1 deg`.
- Case 33 `static_spectrum_absolute_accuracy_typical_r0002_seed45260827.npz`: boundary hits `['PSS', 'Angle']`; Air error `-0.228 nm`; film MAE `5.089 nm`; angle error `0.1 deg`.
- Case 34 `static_spectrum_absolute_accuracy_typical_r0003_seed45260828.npz`: boundary hits `['PSS']`; Air error `7.090 nm`; film MAE `5.276 nm`; angle error `-2.23912e-06 deg`.
- Case 35 `static_spectrum_absolute_accuracy_typical_r0004_seed45260829.npz`: boundary hits `['PSS']`; Air error `1.955 nm`; film MAE `4.471 nm`; angle error `0.00279907 deg`.
- Case 36 `static_spectrum_absolute_accuracy_typical_r0005_seed45260830.npz`: boundary hits `['PSS', 'Angle']`; Air error `1.904 nm`; film MAE `5.086 nm`; angle error `0.1 deg`.
- Case 37 `static_spectrum_absolute_accuracy_typical_r0006_seed45260831.npz`: boundary hits `['PSS', 'Angle']`; Air error `0.114 nm`; film MAE `5.100 nm`; angle error `0.1 deg`.
- Case 38 `static_spectrum_absolute_accuracy_typical_r0007_seed45260832.npz`: boundary hits `['PSS']`; Air error `7.416 nm`; film MAE `5.426 nm`; angle error `0.00039279 deg`.
- Case 39 `static_spectrum_absolute_accuracy_typical_r0008_seed45260833.npz`: boundary hits `['PSS']`; Air error `5.525 nm`; film MAE `4.589 nm`; angle error `0.00020511 deg`.
- Case 40 `static_spectrum_absolute_accuracy_typical_r0009_seed45260834.npz`: boundary hits `['PSS', 'Angle']`; Air error `1.482 nm`; film MAE `5.097 nm`; angle error `0.1 deg`.
- Case 56 `static_spectrum_angle_out_of_spec_stress_r0005_seed24260830.npz`: boundary hits `['Angle']`; Air error `0.261 nm`; film MAE `0.006 nm`; angle error `0.00257009 deg`.
- Case 82 `static_spectrum_axis_offset_in_spec_r0001_seed34260826.npz`: boundary hits `['Angle']`; Air error `5.214 nm`; film MAE `0.586 nm`; angle error `0.1 deg`.
- Case 83 `static_spectrum_axis_offset_in_spec_r0002_seed34260827.npz`: boundary hits `['Angle']`; Air error `5.221 nm`; film MAE `0.672 nm`; angle error `0.1 deg`.
- Case 84 `static_spectrum_axis_offset_in_spec_r0003_seed34260828.npz`: boundary hits `['Angle']`; Air error `5.226 nm`; film MAE `0.698 nm`; angle error `0.1 deg`.
- Case 86 `static_spectrum_axis_offset_in_spec_r0005_seed34260830.npz`: boundary hits `['Angle']`; Air error `5.221 nm`; film MAE `0.660 nm`; angle error `0.1 deg`.
- Case 87 `static_spectrum_axis_offset_in_spec_r0006_seed34260831.npz`: boundary hits `['Angle']`; Air error `5.226 nm`; film MAE `0.693 nm`; angle error `0.1 deg`.
- Case 88 `static_spectrum_axis_offset_in_spec_r0007_seed34260832.npz`: boundary hits `['Angle']`; Air error `5.226 nm`; film MAE `0.711 nm`; angle error `0.1 deg`.
- Case 91 `static_spectrum_axis_offset_out_of_spec_stress_r0000_seed36260825.npz`: boundary hits `['HSQ']`; Air error `0.121 nm`; film MAE `5.035 nm`; angle error `1.10026e-05 deg`.
- Case 92 `static_spectrum_axis_offset_out_of_spec_stress_r0001_seed36260826.npz`: boundary hits `['HSQ']`; Air error `0.098 nm`; film MAE `5.036 nm`; angle error `3.15314e-06 deg`.
- Case 93 `static_spectrum_axis_offset_out_of_spec_stress_r0002_seed36260827.npz`: boundary hits `['Angle']`; Air error `6.341 nm`; film MAE `4.882 nm`; angle error `0.1 deg`.
- Case 94 `static_spectrum_axis_offset_out_of_spec_stress_r0003_seed36260828.npz`: boundary hits `['Angle']`; Air error `6.337 nm`; film MAE `4.871 nm`; angle error `0.1 deg`.
- Case 95 `static_spectrum_axis_offset_out_of_spec_stress_r0004_seed36260829.npz`: boundary hits `['HSQ']`; Air error `0.111 nm`; film MAE `5.035 nm`; angle error `2.29247e-06 deg`.
- Case 96 `static_spectrum_axis_offset_out_of_spec_stress_r0005_seed36260830.npz`: boundary hits `['Angle']`; Air error `6.549 nm`; film MAE `5.595 nm`; angle error `0.1 deg`.
- Case 99 `static_spectrum_axis_offset_out_of_spec_stress_r0008_seed36260833.npz`: boundary hits `['Angle']`; Air error `6.277 nm`; film MAE `4.661 nm`; angle error `0.1 deg`.
- Case 100 `static_spectrum_axis_offset_out_of_spec_stress_r0009_seed36260834.npz`: boundary hits `['Angle']`; Air error `6.439 nm`; film MAE `5.218 nm`; angle error `0.1 deg`.
- Case 101 `static_spectrum_axis_offset_spec_limit_r0000_seed35260825.npz`: boundary hits `['Angle']`; Air error `5.310 nm`; film MAE `1.412 nm`; angle error `0.1 deg`.
- Case 102 `static_spectrum_axis_offset_spec_limit_r0001_seed35260826.npz`: boundary hits `['Angle']`; Air error `5.298 nm`; film MAE `1.290 nm`; angle error `0.1 deg`.
- Case 103 `static_spectrum_axis_offset_spec_limit_r0002_seed35260827.npz`: boundary hits `['Angle']`; Air error `5.308 nm`; film MAE `1.386 nm`; angle error `0.1 deg`.
- Case 104 `static_spectrum_axis_offset_spec_limit_r0003_seed35260828.npz`: boundary hits `['Angle']`; Air error `5.310 nm`; film MAE `1.409 nm`; angle error `0.1 deg`.
- Case 105 `static_spectrum_axis_offset_spec_limit_r0004_seed35260829.npz`: boundary hits `['Angle']`; Air error `5.306 nm`; film MAE `1.394 nm`; angle error `0.1 deg`.
- Case 106 `static_spectrum_axis_offset_spec_limit_r0005_seed35260830.npz`: boundary hits `['Angle']`; Air error `5.297 nm`; film MAE `1.296 nm`; angle error `0.1 deg`.
- Case 107 `static_spectrum_axis_offset_spec_limit_r0006_seed35260831.npz`: boundary hits `['Angle']`; Air error `5.300 nm`; film MAE `1.327 nm`; angle error `0.1 deg`.
- Case 122 `static_spectrum_axis_scale_in_spec_r0001_seed38260826.npz`: boundary hits `['Angle']`; Air error `6.165 nm`; film MAE `1.102 nm`; angle error `0.1 deg`.
- Case 126 `static_spectrum_axis_scale_in_spec_r0005_seed38260830.npz`: boundary hits `['Angle']`; Air error `6.185 nm`; film MAE `1.120 nm`; angle error `0.1 deg`.
- Case 128 `static_spectrum_axis_scale_in_spec_r0007_seed38260832.npz`: boundary hits `['Angle']`; Air error `6.243 nm`; film MAE `1.188 nm`; angle error `0.1 deg`.
- Case 130 `static_spectrum_axis_scale_in_spec_r0009_seed38260834.npz`: boundary hits `['Angle']`; Air error `6.091 nm`; film MAE `1.022 nm`; angle error `0.1 deg`.
- Case 131 `static_spectrum_axis_scale_out_of_spec_stress_r0000_seed40260825.npz`: boundary hits `['HSQ', 'SOC']`; Air error `11.702 nm`; film MAE `5.994 nm`; angle error `-0.0999935 deg`.
- Case 132 `static_spectrum_axis_scale_out_of_spec_stress_r0001_seed40260826.npz`: boundary hits `['HSQ', 'SOC']`; Air error `-6.534 nm`; film MAE `5.903 nm`; angle error `-2.46728e-05 deg`.
- Case 133 `static_spectrum_axis_scale_out_of_spec_stress_r0002_seed40260827.npz`: boundary hits `['HSQ', 'SOC', 'Angle']`; Air error `11.764 nm`; film MAE `6.005 nm`; angle error `0.1 deg`.
- Case 134 `static_spectrum_axis_scale_out_of_spec_stress_r0003_seed40260828.npz`: boundary hits `['HSQ', 'SOC', 'Angle']`; Air error `11.777 nm`; film MAE `6.007 nm`; angle error `0.1 deg`.
- Case 135 `static_spectrum_axis_scale_out_of_spec_stress_r0004_seed40260829.npz`: boundary hits `['HSQ', 'SOC']`; Air error `11.647 nm`; film MAE `5.984 nm`; angle error `-0.0999907 deg`.
- Case 136 `static_spectrum_axis_scale_out_of_spec_stress_r0005_seed40260830.npz`: boundary hits `['HSQ']`; Air error `-6.187 nm`; film MAE `5.569 nm`; angle error `6.67716e-06 deg`.
- Case 137 `static_spectrum_axis_scale_out_of_spec_stress_r0006_seed40260831.npz`: boundary hits `['HSQ', 'SOC', 'Angle']`; Air error `11.904 nm`; film MAE `6.030 nm`; angle error `0.1 deg`.
- Case 138 `static_spectrum_axis_scale_out_of_spec_stress_r0007_seed40260832.npz`: boundary hits `['HSQ']`; Air error `-6.156 nm`; film MAE `5.525 nm`; angle error `2.66457e-06 deg`.
- Case 139 `static_spectrum_axis_scale_out_of_spec_stress_r0008_seed40260833.npz`: boundary hits `['HSQ']`; Air error `-5.995 nm`; film MAE `5.304 nm`; angle error `1.12352e-05 deg`.
- Case 140 `static_spectrum_axis_scale_out_of_spec_stress_r0009_seed40260834.npz`: boundary hits `['HSQ']`; Air error `-6.266 nm`; film MAE `5.677 nm`; angle error `-2.45121e-05 deg`.
- Case 144 `static_spectrum_axis_scale_spec_limit_r0003_seed39260828.npz`: boundary hits `['Angle']`; Air error `8.586 nm`; film MAE `3.239 nm`; angle error `0.1 deg`.
- Case 147 `static_spectrum_axis_scale_spec_limit_r0006_seed39260831.npz`: boundary hits `['Angle']`; Air error `8.584 nm`; film MAE `3.235 nm`; angle error `0.1 deg`.
- Case 148 `static_spectrum_axis_scale_spec_limit_r0007_seed39260832.npz`: boundary hits `['Angle']`; Air error `8.585 nm`; film MAE `3.236 nm`; angle error `0.1 deg`.
- Case 149 `static_spectrum_axis_scale_spec_limit_r0008_seed39260833.npz`: boundary hits `['Angle']`; Air error `8.738 nm`; film MAE `3.338 nm`; angle error `0.1 deg`.
- Case 151 `static_spectrum_axis_scale_typical_r0000_seed37260825.npz`: boundary hits `['Angle']`; Air error `5.672 nm`; film MAE `0.572 nm`; angle error `0.1 deg`.
- Case 152 `static_spectrum_axis_scale_typical_r0001_seed37260826.npz`: boundary hits `['Angle']`; Air error `5.630 nm`; film MAE `0.525 nm`; angle error `0.1 deg`.
- Case 156 `static_spectrum_axis_scale_typical_r0005_seed37260830.npz`: boundary hits `['Angle']`; Air error `5.637 nm`; film MAE `0.532 nm`; angle error `0.1 deg`.
- Case 160 `static_spectrum_axis_scale_typical_r0009_seed37260834.npz`: boundary hits `['Angle']`; Air error `5.625 nm`; film MAE `0.520 nm`; angle error `0.1 deg`.
- Case 161 `static_spectrum_clean_r0000_seed20260825.npz`: boundary hits `['Angle']`; Air error `5.851 nm`; film MAE `3.290 nm`; angle error `-0.1 deg`.
- Case 162 `static_spectrum_combined_in_spec_r0000_seed58260825.npz`: boundary hits `['PSS']`; Air error `-5.482 nm`; film MAE `5.039 nm`; angle error `-0.0129194 deg`.
- Case 163 `static_spectrum_combined_in_spec_r0001_seed58260826.npz`: boundary hits `['HSQ', 'SOC']`; Air error `14.437 nm`; film MAE `7.258 nm`; angle error `-0.00972303 deg`.
- Case 164 `static_spectrum_combined_in_spec_r0002_seed58260827.npz`: boundary hits `['PSS']`; Air error `5.027 nm`; film MAE `5.817 nm`; angle error `-0.0286894 deg`.
- Case 165 `static_spectrum_combined_in_spec_r0003_seed58260828.npz`: boundary hits `['PSS', 'Angle']`; Air error `0.285 nm`; film MAE `5.058 nm`; angle error `0.0909756 deg`.
- Case 166 `static_spectrum_combined_in_spec_r0004_seed58260829.npz`: boundary hits `['PSS', 'SOC', 'Angle']`; Air error `-5.162 nm`; film MAE `6.465 nm`; angle error `0.0911363 deg`.
- Case 167 `static_spectrum_combined_in_spec_r0005_seed58260830.npz`: boundary hits `['PSS', 'Angle']`; Air error `-5.716 nm`; film MAE `5.990 nm`; angle error `0.0917708 deg`.
- Case 168 `static_spectrum_combined_in_spec_r0006_seed58260831.npz`: boundary hits `['PSS', 'Angle']`; Air error `-5.933 nm`; film MAE `5.041 nm`; angle error `0.0914602 deg`.
- Case 169 `static_spectrum_combined_in_spec_r0007_seed58260832.npz`: boundary hits `['PSS', 'Angle']`; Air error `-4.094 nm`; film MAE `5.309 nm`; angle error `0.0902721 deg`.
- Case 170 `static_spectrum_combined_in_spec_r0008_seed58260833.npz`: boundary hits `['PSS', 'SOC', 'Angle']`; Air error `-5.970 nm`; film MAE `6.702 nm`; angle error `0.0914686 deg`.
- Case 171 `static_spectrum_combined_in_spec_r0009_seed58260834.npz`: boundary hits `['PSS']`; Air error `10.202 nm`; film MAE `4.827 nm`; angle error `-0.00931496 deg`.
- Case 172 `static_spectrum_combined_out_of_spec_stress_r0000_seed60260825.npz`: boundary hits `['PSS', 'SOC']`; Air error `-19.555 nm`; film MAE `7.794 nm`; angle error `-0.0974314 deg`.
- Case 173 `static_spectrum_combined_out_of_spec_stress_r0001_seed60260826.npz`: boundary hits `['PSS', 'SOC']`; Air error `-23.919 nm`; film MAE `7.439 nm`; angle error `-0.120978 deg`.
- Case 174 `static_spectrum_combined_out_of_spec_stress_r0002_seed60260827.npz`: boundary hits `['HSQ', 'SOC']`; Air error `-35.386 nm`; film MAE `8.970 nm`; angle error `-0.0927265 deg`.
- Case 175 `static_spectrum_combined_out_of_spec_stress_r0003_seed60260828.npz`: boundary hits `['HSQ', 'SOC']`; Air error `-31.614 nm`; film MAE `8.580 nm`; angle error `-0.0974675 deg`.
- Case 176 `static_spectrum_combined_out_of_spec_stress_r0004_seed60260829.npz`: boundary hits `['HSQ', 'PSS']`; Air error `27.688 nm`; film MAE `6.622 nm`; angle error `-0.10289 deg`.
- Case 177 `static_spectrum_combined_out_of_spec_stress_r0005_seed60260830.npz`: boundary hits `['HSQ', 'PSS']`; Air error `31.457 nm`; film MAE `6.120 nm`; angle error `-0.0995883 deg`.
- Case 178 `static_spectrum_combined_out_of_spec_stress_r0006_seed60260831.npz`: boundary hits `['HSQ', 'SOC']`; Air error `-17.915 nm`; film MAE `6.772 nm`; angle error `-0.0928578 deg`.
- Case 179 `static_spectrum_combined_out_of_spec_stress_r0007_seed60260832.npz`: boundary hits `['HSQ', 'SOC']`; Air error `-13.734 nm`; film MAE `6.327 nm`; angle error `-0.103514 deg`.
- Case 180 `static_spectrum_combined_out_of_spec_stress_r0008_seed60260833.npz`: boundary hits `['SOC']`; Air error `-25.835 nm`; film MAE `5.025 nm`; angle error `-0.0930077 deg`.
- Case 181 `static_spectrum_combined_out_of_spec_stress_r0009_seed60260834.npz`: boundary hits `['HSQ', 'PSS', 'SOC']`; Air error `41.909 nm`; film MAE `8.252 nm`; angle error `-0.097643 deg`.
- Case 182 `static_spectrum_combined_spec_limit_r0000_seed59260825.npz`: boundary hits `['HSQ', 'PSS', 'SOC']`; Air error `16.615 nm`; film MAE `8.426 nm`; angle error `-0.04813 deg`.
- Case 183 `static_spectrum_combined_spec_limit_r0001_seed59260826.npz`: boundary hits `['HSQ', 'PSS']`; Air error `24.472 nm`; film MAE `7.714 nm`; angle error `-0.0460606 deg`.
- Case 184 `static_spectrum_combined_spec_limit_r0002_seed59260827.npz`: boundary hits `['HSQ', 'PSS']`; Air error `20.738 nm`; film MAE `8.489 nm`; angle error `-0.04623 deg`.
- Case 185 `static_spectrum_combined_spec_limit_r0003_seed59260828.npz`: boundary hits `['PSS', 'SOC']`; Air error `-17.030 nm`; film MAE `7.323 nm`; angle error `-0.0587837 deg`.
- Case 186 `static_spectrum_combined_spec_limit_r0004_seed59260829.npz`: boundary hits `['HSQ', 'PSS']`; Air error `21.796 nm`; film MAE `8.064 nm`; angle error `-0.0483741 deg`.
- Case 187 `static_spectrum_combined_spec_limit_r0005_seed59260830.npz`: boundary hits `['HSQ', 'PSS']`; Air error `24.177 nm`; film MAE `7.884 nm`; angle error `-0.0460148 deg`.
- Case 188 `static_spectrum_combined_spec_limit_r0006_seed59260831.npz`: boundary hits `['HSQ', 'PSS']`; Air error `22.723 nm`; film MAE `8.372 nm`; angle error `-0.046309 deg`.
- Case 189 `static_spectrum_combined_spec_limit_r0007_seed59260832.npz`: boundary hits `['HSQ', 'PSS', 'SOC']`; Air error `23.639 nm`; film MAE `8.610 nm`; angle error `-0.0466186 deg`.
- Case 190 `static_spectrum_combined_spec_limit_r0008_seed59260833.npz`: boundary hits `['SOC']`; Air error `-22.491 nm`; film MAE `6.176 nm`; angle error `-0.0752502 deg`.
- Case 191 `static_spectrum_combined_spec_limit_r0009_seed59260834.npz`: boundary hits `['HSQ', 'PSS']`; Air error `25.258 nm`; film MAE `7.447 nm`; angle error `-0.0471466 deg`.
- Case 192 `static_spectrum_combined_typical_r0000_seed57260825.npz`: boundary hits `['PSS', 'Angle']`; Air error `1.114 nm`; film MAE `5.094 nm`; angle error `0.0983192 deg`.
- Case 193 `static_spectrum_combined_typical_r0001_seed57260826.npz`: boundary hits `['PSS', 'Angle']`; Air error `1.951 nm`; film MAE `5.083 nm`; angle error `0.0984638 deg`.
- Case 194 `static_spectrum_combined_typical_r0002_seed57260827.npz`: boundary hits `['PSS', 'Angle']`; Air error `0.272 nm`; film MAE `5.070 nm`; angle error `0.0984047 deg`.
- Case 195 `static_spectrum_combined_typical_r0003_seed57260828.npz`: boundary hits `['PSS', 'Angle']`; Air error `2.121 nm`; film MAE `5.071 nm`; angle error `0.0982418 deg`.
- Case 196 `static_spectrum_combined_typical_r0004_seed57260829.npz`: boundary hits `['PSS']`; Air error `4.056 nm`; film MAE `4.419 nm`; angle error `-0.00190468 deg`.
- Case 197 `static_spectrum_combined_typical_r0005_seed57260830.npz`: boundary hits `['PSS', 'Angle']`; Air error `2.290 nm`; film MAE `5.063 nm`; angle error `0.098015 deg`.
- Case 198 `static_spectrum_combined_typical_r0006_seed57260831.npz`: boundary hits `['PSS', 'Angle']`; Air error `0.912 nm`; film MAE `5.128 nm`; angle error `0.0984618 deg`.
- Case 199 `static_spectrum_combined_typical_r0007_seed57260832.npz`: boundary hits `['PSS']`; Air error `6.125 nm`; film MAE `5.491 nm`; angle error `-0.00181873 deg`.
- Case 200 `static_spectrum_combined_typical_r0008_seed57260833.npz`: boundary hits `['PSS']`; Air error `2.616 nm`; film MAE `4.454 nm`; angle error `-0.000688946 deg`.
- Case 201 `static_spectrum_combined_typical_r0009_seed57260834.npz`: boundary hits `['PSS', 'Angle']`; Air error `2.515 nm`; film MAE `5.057 nm`; angle error `0.0981593 deg`.
- Case 204 `static_spectrum_detector_in_spec_r0002_seed54260827.npz`: boundary hits `['Angle']`; Air error `4.848 nm`; film MAE `1.596 nm`; angle error `0.1 deg`.
- Case 208 `static_spectrum_detector_in_spec_r0006_seed54260831.npz`: boundary hits `['Angle']`; Air error `5.471 nm`; film MAE `1.838 nm`; angle error `0.0999998 deg`.
- Case 209 `static_spectrum_detector_in_spec_r0007_seed54260832.npz`: boundary hits `['Angle']`; Air error `4.773 nm`; film MAE `0.857 nm`; angle error `0.0999997 deg`.
- Case 210 `static_spectrum_detector_in_spec_r0008_seed54260833.npz`: boundary hits `['Angle']`; Air error `5.538 nm`; film MAE `0.750 nm`; angle error `0.0999999 deg`.
- Case 212 `static_spectrum_detector_out_of_spec_stress_r0000_seed56260825.npz`: boundary hits `['Angle']`; Air error `5.055 nm`; film MAE `2.448 nm`; angle error `0.1 deg`.
- Case 213 `static_spectrum_detector_out_of_spec_stress_r0001_seed56260826.npz`: boundary hits `['Angle']`; Air error `5.198 nm`; film MAE `1.288 nm`; angle error `0.1 deg`.
- Case 214 `static_spectrum_detector_out_of_spec_stress_r0002_seed56260827.npz`: boundary hits `['Angle']`; Air error `5.783 nm`; film MAE `1.871 nm`; angle error `0.1 deg`.
- Case 215 `static_spectrum_detector_out_of_spec_stress_r0003_seed56260828.npz`: boundary hits `['PSS']`; Air error `4.245 nm`; film MAE `4.444 nm`; angle error `-0.0735507 deg`.
- Case 216 `static_spectrum_detector_out_of_spec_stress_r0004_seed56260829.npz`: boundary hits `['Angle']`; Air error `5.193 nm`; film MAE `2.860 nm`; angle error `0.1 deg`.
- Case 217 `static_spectrum_detector_out_of_spec_stress_r0005_seed56260830.npz`: boundary hits `['PSS', 'Angle']`; Air error `4.725 nm`; film MAE `5.055 nm`; angle error `0.0999999 deg`.
- Case 218 `static_spectrum_detector_out_of_spec_stress_r0006_seed56260831.npz`: boundary hits `['Angle']`; Air error `5.421 nm`; film MAE `1.457 nm`; angle error `0.1 deg`.
- Case 219 `static_spectrum_detector_out_of_spec_stress_r0007_seed56260832.npz`: boundary hits `['Angle']`; Air error `4.986 nm`; film MAE `0.354 nm`; angle error `0.1 deg`.
- Case 220 `static_spectrum_detector_out_of_spec_stress_r0008_seed56260833.npz`: boundary hits `['PSS', 'Angle']`; Air error `4.826 nm`; film MAE `5.051 nm`; angle error `0.1 deg`.
- Case 221 `static_spectrum_detector_out_of_spec_stress_r0009_seed56260834.npz`: boundary hits `['Angle']`; Air error `4.995 nm`; film MAE `0.606 nm`; angle error `0.0999997 deg`.
- Case 225 `static_spectrum_detector_spec_limit_r0003_seed55260828.npz`: boundary hits `['Angle']`; Air error `4.891 nm`; film MAE `1.562 nm`; angle error `0.1 deg`.
- Case 227 `static_spectrum_detector_spec_limit_r0005_seed55260830.npz`: boundary hits `['Angle']`; Air error `5.588 nm`; film MAE `2.711 nm`; angle error `0.1 deg`.
- Case 229 `static_spectrum_detector_spec_limit_r0007_seed55260832.npz`: boundary hits `['Angle']`; Air error `5.256 nm`; film MAE `0.292 nm`; angle error `0.0999997 deg`.
- Case 230 `static_spectrum_detector_spec_limit_r0008_seed55260833.npz`: boundary hits `['Angle']`; Air error `5.405 nm`; film MAE `0.711 nm`; angle error `0.1 deg`.
- Case 231 `static_spectrum_detector_spec_limit_r0009_seed55260834.npz`: boundary hits `['Angle']`; Air error `5.809 nm`; film MAE `1.872 nm`; angle error `0.1 deg`.
- Case 233 `static_spectrum_detector_typical_r0001_seed53260826.npz`: boundary hits `['Angle']`; Air error `5.654 nm`; film MAE `2.839 nm`; angle error `0.0999999 deg`.
- Case 234 `static_spectrum_detector_typical_r0002_seed53260827.npz`: boundary hits `['Angle']`; Air error `5.177 nm`; film MAE `0.970 nm`; angle error `0.1 deg`.
- Case 237 `static_spectrum_detector_typical_r0005_seed53260830.npz`: boundary hits `['Angle']`; Air error `5.780 nm`; film MAE `2.340 nm`; angle error `0.1 deg`.
- Case 238 `static_spectrum_detector_typical_r0006_seed53260831.npz`: boundary hits `['Angle']`; Air error `5.596 nm`; film MAE `1.221 nm`; angle error `0.1 deg`.
- Case 240 `static_spectrum_detector_typical_r0008_seed53260833.npz`: boundary hits `['Angle']`; Air error `5.471 nm`; film MAE `0.533 nm`; angle error `0.0999999 deg`.
- Case 256 `static_spectrum_material_out_of_spec_stress_r0004_seed52260829.npz`: boundary hits `['Angle']`; Air error `6.143 nm`; film MAE `1.123 nm`; angle error `0.1 deg`.
- Case 258 `static_spectrum_material_out_of_spec_stress_r0006_seed52260831.npz`: boundary hits `['Angle']`; Air error `5.686 nm`; film MAE `1.074 nm`; angle error `0.1 deg`.
- Case 261 `static_spectrum_material_out_of_spec_stress_r0009_seed52260834.npz`: boundary hits `['Angle']`; Air error `5.461 nm`; film MAE `1.225 nm`; angle error `0.1 deg`.
- Case 262 `static_spectrum_material_spec_limit_r0000_seed51260825.npz`: boundary hits `['Angle']`; Air error `5.367 nm`; film MAE `0.284 nm`; angle error `0.1 deg`.
- Case 266 `static_spectrum_material_spec_limit_r0004_seed51260829.npz`: boundary hits `['Angle']`; Air error `5.547 nm`; film MAE `0.495 nm`; angle error `0.1 deg`.
- Case 292 `static_spectrum_source_center_drift_out_of_spec_stress_r0000_seed28260825.npz`: boundary hits `['PSS']`; Air error `1.229 nm`; film MAE `5.073 nm`; angle error `-0.0258989 deg`.
- Case 293 `static_spectrum_source_center_drift_out_of_spec_stress_r0001_seed28260826.npz`: boundary hits `['SOC']`; Air error `0.857 nm`; film MAE `5.090 nm`; angle error `-0.000747124 deg`.
- Case 294 `static_spectrum_source_center_drift_out_of_spec_stress_r0002_seed28260827.npz`: boundary hits `['SOC']`; Air error `-0.844 nm`; film MAE `5.171 nm`; angle error `-3.82081e-05 deg`.
- Case 295 `static_spectrum_source_center_drift_out_of_spec_stress_r0003_seed28260828.npz`: boundary hits `['SOC']`; Air error `-0.555 nm`; film MAE `5.210 nm`; angle error `0.0239414 deg`.
- Case 296 `static_spectrum_source_center_drift_out_of_spec_stress_r0004_seed28260829.npz`: boundary hits `['SOC']`; Air error `-0.839 nm`; film MAE `5.158 nm`; angle error `0.00183598 deg`.
- Case 297 `static_spectrum_source_center_drift_out_of_spec_stress_r0005_seed28260830.npz`: boundary hits `['SOC']`; Air error `0.859 nm`; film MAE `5.090 nm`; angle error `-0.000649314 deg`.
- Case 298 `static_spectrum_source_center_drift_out_of_spec_stress_r0006_seed28260831.npz`: boundary hits `['SOC']`; Air error `0.854 nm`; film MAE `5.089 nm`; angle error `0.000847326 deg`.
- Case 299 `static_spectrum_source_center_drift_out_of_spec_stress_r0007_seed28260832.npz`: boundary hits `['PSS']`; Air error `1.162 nm`; film MAE `5.056 nm`; angle error `-0.0232852 deg`.
- Case 300 `static_spectrum_source_center_drift_out_of_spec_stress_r0008_seed28260833.npz`: boundary hits `['SOC']`; Air error `0.853 nm`; film MAE `5.089 nm`; angle error `-0.000901604 deg`.
- Case 301 `static_spectrum_source_center_drift_out_of_spec_stress_r0009_seed28260834.npz`: boundary hits `['PSS', 'SOC']`; Air error `0.873 nm`; film MAE `5.092 nm`; angle error `0.0029586 deg`.
- Case 322 `static_spectrum_source_power_in_spec_r0000_seed30260825.npz`: boundary hits `['PSS']`; Air error `3.676 nm`; film MAE `4.529 nm`; angle error `0.0740654 deg`.
- Case 323 `static_spectrum_source_power_in_spec_r0001_seed30260826.npz`: boundary hits `['Angle']`; Air error `5.500 nm`; film MAE `1.890 nm`; angle error `0.1 deg`.
- Case 325 `static_spectrum_source_power_in_spec_r0003_seed30260828.npz`: boundary hits `['PSS']`; Air error `-0.617 nm`; film MAE `5.093 nm`; angle error `-0.000124802 deg`.
- Case 326 `static_spectrum_source_power_in_spec_r0004_seed30260829.npz`: boundary hits `['PSS']`; Air error `-0.789 nm`; film MAE `5.164 nm`; angle error `1.31627e-05 deg`.
- Case 327 `static_spectrum_source_power_in_spec_r0005_seed30260830.npz`: boundary hits `['PSS']`; Air error `-0.663 nm`; film MAE `5.161 nm`; angle error `-3.15896e-05 deg`.
- Case 329 `static_spectrum_source_power_in_spec_r0007_seed30260832.npz`: boundary hits `['Angle']`; Air error `4.998 nm`; film MAE `1.495 nm`; angle error `0.1 deg`.
- Case 330 `static_spectrum_source_power_in_spec_r0008_seed30260833.npz`: boundary hits `['PSS']`; Air error `-0.712 nm`; film MAE `5.116 nm`; angle error `-6.8487e-06 deg`.
- Case 331 `static_spectrum_source_power_in_spec_r0009_seed30260834.npz`: boundary hits `['PSS']`; Air error `5.171 nm`; film MAE `4.494 nm`; angle error `-0.0923245 deg`.
- Case 332 `static_spectrum_source_power_out_of_spec_stress_r0000_seed32260825.npz`: boundary hits `['HSQ', 'SOC']`; Air error `-0.690 nm`; film MAE `5.127 nm`; angle error `-0.00164895 deg`.
- Case 333 `static_spectrum_source_power_out_of_spec_stress_r0001_seed32260826.npz`: boundary hits `['HSQ', 'SOC']`; Air error `2.612 nm`; film MAE `5.320 nm`; angle error `-0.0956674 deg`.
- Case 334 `static_spectrum_source_power_out_of_spec_stress_r0002_seed32260827.npz`: boundary hits `['PSS', 'SOC']`; Air error `16.338 nm`; film MAE `7.625 nm`; angle error `0.000111542 deg`.
- Case 335 `static_spectrum_source_power_out_of_spec_stress_r0003_seed32260828.npz`: boundary hits `['HSQ', 'SOC']`; Air error `8.487 nm`; film MAE `6.602 nm`; angle error `0.000169266 deg`.
- Case 336 `static_spectrum_source_power_out_of_spec_stress_r0004_seed32260829.npz`: boundary hits `['HSQ', 'SOC']`; Air error `-4.440 nm`; film MAE `5.643 nm`; angle error `0.000274467 deg`.
- Case 337 `static_spectrum_source_power_out_of_spec_stress_r0005_seed32260830.npz`: boundary hits `['HSQ', 'SOC']`; Air error `10.995 nm`; film MAE `7.056 nm`; angle error `-5.23952e-05 deg`.
- Case 338 `static_spectrum_source_power_out_of_spec_stress_r0006_seed32260831.npz`: boundary hits `['HSQ', 'SOC']`; Air error `-0.775 nm`; film MAE `5.141 nm`; angle error `-0.000555091 deg`.
- Case 339 `static_spectrum_source_power_out_of_spec_stress_r0007_seed32260832.npz`: boundary hits `['HSQ', 'SOC', 'Angle']`; Air error `7.430 nm`; film MAE `5.550 nm`; angle error `0.1 deg`.
- Case 340 `static_spectrum_source_power_out_of_spec_stress_r0008_seed32260833.npz`: boundary hits `['HSQ', 'SOC']`; Air error `-6.798 nm`; film MAE `5.958 nm`; angle error `0.000109216 deg`.
- Case 341 `static_spectrum_source_power_out_of_spec_stress_r0009_seed32260834.npz`: boundary hits `['HSQ']`; Air error `-1.205 nm`; film MAE `5.205 nm`; angle error `-0.000524683 deg`.
- Case 342 `static_spectrum_source_power_spec_limit_r0000_seed31260825.npz`: boundary hits `['PSS', 'Angle']`; Air error `5.778 nm`; film MAE `4.897 nm`; angle error `0.1 deg`.
- Case 343 `static_spectrum_source_power_spec_limit_r0001_seed31260826.npz`: boundary hits `['PSS']`; Air error `-0.350 nm`; film MAE `5.090 nm`; angle error `0.000188447 deg`.
- Case 344 `static_spectrum_source_power_spec_limit_r0002_seed31260827.npz`: boundary hits `['PSS', 'SOC', 'Angle']`; Air error `5.498 nm`; film MAE `5.013 nm`; angle error `0.1 deg`.
- Case 345 `static_spectrum_source_power_spec_limit_r0003_seed31260828.npz`: boundary hits `['PSS']`; Air error `-0.445 nm`; film MAE `5.246 nm`; angle error `0.000908042 deg`.
- Case 346 `static_spectrum_source_power_spec_limit_r0004_seed31260829.npz`: boundary hits `['PSS']`; Air error `2.937 nm`; film MAE `4.481 nm`; angle error `-0.0662458 deg`.
- Case 347 `static_spectrum_source_power_spec_limit_r0005_seed31260830.npz`: boundary hits `['SOC']`; Air error `5.401 nm`; film MAE `4.999 nm`; angle error `-0.0997063 deg`.
- Case 348 `static_spectrum_source_power_spec_limit_r0006_seed31260831.npz`: boundary hits `['SOC']`; Air error `1.817 nm`; film MAE `4.950 nm`; angle error `-0.0667265 deg`.
- Case 349 `static_spectrum_source_power_spec_limit_r0007_seed31260832.npz`: boundary hits `['PSS']`; Air error `4.962 nm`; film MAE `4.420 nm`; angle error `0.0919148 deg`.
- Case 350 `static_spectrum_source_power_spec_limit_r0008_seed31260833.npz`: boundary hits `['PSS', 'Angle']`; Air error `5.544 nm`; film MAE `4.433 nm`; angle error `0.1 deg`.
- Case 351 `static_spectrum_source_power_spec_limit_r0009_seed31260834.npz`: boundary hits `['SOC']`; Air error `0.516 nm`; film MAE `4.778 nm`; angle error `0.00148327 deg`.
- Case 352 `static_spectrum_source_power_typical_r0000_seed29260825.npz`: boundary hits `['Angle']`; Air error `5.062 nm`; film MAE `0.678 nm`; angle error `0.1 deg`.
- Case 356 `static_spectrum_source_power_typical_r0004_seed29260829.npz`: boundary hits `['Angle']`; Air error `5.402 nm`; film MAE `1.439 nm`; angle error `0.1 deg`.
- Case 357 `static_spectrum_source_power_typical_r0005_seed29260830.npz`: boundary hits `['Angle']`; Air error `5.719 nm`; film MAE `3.168 nm`; angle error `0.1 deg`.
- Case 359 `static_spectrum_source_power_typical_r0007_seed29260832.npz`: boundary hits `['Angle']`; Air error `5.895 nm`; film MAE `4.039 nm`; angle error `0.1 deg`.
- Case 360 `static_spectrum_source_power_typical_r0008_seed29260833.npz`: boundary hits `['Angle']`; Air error `5.239 nm`; film MAE `0.491 nm`; angle error `0.1 deg`.
- Case 361 `static_spectrum_source_power_typical_r0009_seed29260834.npz`: boundary hits `['Angle']`; Air error `5.357 nm`; film MAE `1.185 nm`; angle error `0.1 deg`.
- Case 363 `static_spectrum_thermal_drift_in_spec_r0001_seed42260826.npz`: boundary hits `['Angle']`; Air error `5.221 nm`; film MAE `0.651 nm`; angle error `0.1 deg`.
- Case 365 `static_spectrum_thermal_drift_in_spec_r0003_seed42260828.npz`: boundary hits `['Angle']`; Air error `5.216 nm`; film MAE `0.597 nm`; angle error `0.1 deg`.
- Case 367 `static_spectrum_thermal_drift_in_spec_r0005_seed42260830.npz`: boundary hits `['Angle']`; Air error `5.225 nm`; film MAE `0.687 nm`; angle error `0.1 deg`.
- Case 368 `static_spectrum_thermal_drift_in_spec_r0006_seed42260831.npz`: boundary hits `['Angle']`; Air error `5.220 nm`; film MAE `0.641 nm`; angle error `0.1 deg`.
- Case 370 `static_spectrum_thermal_drift_in_spec_r0008_seed42260833.npz`: boundary hits `['Angle']`; Air error `5.218 nm`; film MAE `0.613 nm`; angle error `0.1 deg`.
- Case 371 `static_spectrum_thermal_drift_in_spec_r0009_seed42260834.npz`: boundary hits `['Angle']`; Air error `5.218 nm`; film MAE `0.624 nm`; angle error `0.1 deg`.
- Case 373 `static_spectrum_thermal_drift_out_of_spec_stress_r0001_seed44260826.npz`: boundary hits `['HSQ']`; Air error `0.165 nm`; film MAE `5.033 nm`; angle error `4.70341e-06 deg`.
- Case 375 `static_spectrum_thermal_drift_out_of_spec_stress_r0003_seed44260828.npz`: boundary hits `['Angle']`; Air error `6.173 nm`; film MAE `4.303 nm`; angle error `0.1 deg`.
- Case 376 `static_spectrum_thermal_drift_out_of_spec_stress_r0004_seed44260829.npz`: boundary hits `['Angle']`; Air error `6.259 nm`; film MAE `4.600 nm`; angle error `0.1 deg`.
- Case 377 `static_spectrum_thermal_drift_out_of_spec_stress_r0005_seed44260830.npz`: boundary hits `['Angle']`; Air error `6.173 nm`; film MAE `4.301 nm`; angle error `0.1 deg`.
- Case 378 `static_spectrum_thermal_drift_out_of_spec_stress_r0006_seed44260831.npz`: boundary hits `['Angle']`; Air error `6.241 nm`; film MAE `4.536 nm`; angle error `0.1 deg`.
- Case 380 `static_spectrum_thermal_drift_out_of_spec_stress_r0008_seed44260833.npz`: boundary hits `['Angle']`; Air error `6.332 nm`; film MAE `4.851 nm`; angle error `0.1 deg`.
- Case 381 `static_spectrum_thermal_drift_out_of_spec_stress_r0009_seed44260834.npz`: boundary hits `['Angle']`; Air error `6.478 nm`; film MAE `5.352 nm`; angle error `0.1 deg`.
- Case 384 `static_spectrum_thermal_drift_spec_limit_r0002_seed43260827.npz`: boundary hits `['Angle']`; Air error `5.308 nm`; film MAE `1.391 nm`; angle error `0.1 deg`.
- Case 385 `static_spectrum_thermal_drift_spec_limit_r0003_seed43260828.npz`: boundary hits `['Angle']`; Air error `5.308 nm`; film MAE `1.386 nm`; angle error `0.1 deg`.
- Case 387 `static_spectrum_thermal_drift_spec_limit_r0005_seed43260830.npz`: boundary hits `['Angle']`; Air error `5.309 nm`; film MAE `1.410 nm`; angle error `0.1 deg`.
- Case 389 `static_spectrum_thermal_drift_spec_limit_r0007_seed43260832.npz`: boundary hits `['Angle']`; Air error `5.308 nm`; film MAE `1.386 nm`; angle error `0.1 deg`.
- Case 391 `static_spectrum_thermal_drift_spec_limit_r0009_seed43260834.npz`: boundary hits `['Angle']`; Air error `5.300 nm`; film MAE `1.325 nm`; angle error `0.1 deg`.

## Acceptance

- A, all 401 files processed without GPU/runtime failure: `True`
- B, all successful-fit same-parameter strict closures pass: `True`
- C, formal semantics/freeze guards pass: `True`
- D/E, backend reused and initialized once: `True/True`
- F, final CPU strict verification recorded for every successful fit: `True`
- G, materially faster than existing CPU local baseline after amortization: `True`

CPU/GPU optimizer endpoint equality is not an acceptance criterion. Scientifically poor fits are reported as inversion issues when same-parameter strict closure passes.

## Scope

Exactly 401 valid sorted NPZ files were processed in one Python process and one initialized GPU backend. No JAX, autodiff, multi-GPU, parameter change, physics change, or formal V10 source edit was performed.
