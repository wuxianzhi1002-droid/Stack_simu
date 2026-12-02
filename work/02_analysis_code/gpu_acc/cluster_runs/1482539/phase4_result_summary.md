# Phase 4 single-NPZ CPU/GPU local optimizer result

- Overall: **FAIL**
- Input: `static_spectrum_clean_r0000_seed20260825.npz`
- Seed: `20260825`
- CPU optimizer runtime: `67.608797 s`
- GPU optimizer runtime: `4.087254 s`
- Speedup: `16.54x`
- Final effective-response CPU/GPU RMSE: `3.542e-04`
- Same parameters: `False`
- Numerically equivalent response: `False`

## Optimizer results

| backend | success | status | cost | optimality | exact RMSE | nfev | njev | rank |
|---|:---:|---:|---:|---:|---:|---:|---:|---:|
| CPU | True | 2 | 3.567392e+03 | 1.136e+01 | 3.661e-01 | 216 | 214 | 6 |
| GPU | True | 2 | 3.567392e+03 | 1.427e+01 | 3.661e-01 | 222 | 220 | 6 |

- CPU termination message: ``ftol` termination condition is satisfied.`
- GPU termination message: ``ftol` termination condition is satisfied.`

## Parameter consistency

| parameter | CPU | GPU | abs difference | relative difference | span fraction |
|---|---:|---:|---:|---:|---:|
| Air | 103.69148429 | 103.691442901 | 4.139e-05 | 3.992e-07 | 4.139e-06 |
| HSQ | 40 | 40 | 0.000e+00 | 0.000e+00 | 0.000e+00 |
| PSS | 20 | 20 | 0.000e+00 | 0.000e+00 | 0.000e+00 |
| SOC | 30 | 30 | 0.000e+00 | 0.000e+00 | 0.000e+00 |
| TiO2 | 30 | 30 | 0.000e+00 | 0.000e+00 | 0.000e+00 |
| Angle | 0.000578961295951 | 0.000557540466007 | 2.142e-05 | 3.700e-02 | 1.071e-04 |

## Errors and boundaries

- CPU Air error: `3691.48 nm`; film MAE: `10 nm`; Angle error: `0.000578961 deg`; boundary hits: `['HSQ', 'PSS', 'SOC', 'TiO2']`
- GPU Air error: `3691.44 nm`; film MAE: `10 nm`; Angle error: `0.00055754 deg`; boundary hits: `['HSQ', 'PSS', 'SOC', 'TiO2']`

## Timing decomposition

- CPU residual callbacks: `66.082183 s`; CPU internal finite-difference Jacobian time is included and not safely separable.
- GPU residual: `1.342437 s`; GPU Jacobian: `1.902287 s`; optimizer overhead: `0.842530 s`.
- GPU resident constant-array pointers unchanged: `True`

## Numerical-path interpretation

- Initial residual closure RMSE/max abs: `8.244e-16` / `3.553e-15`.
- Initial Jacobian closure: `PASS`.
- First-step and termination trajectories are stored in JSON; callback supported CPU/GPU: `True/True`.
- Final responses are not numerically equivalent; inspect the stored first residual, first Jacobian, first step and termination trajectories before attribution.

## Scope

Single NPZ strict local fitting only. No formal V10 edits, global GPU search, dataset batch, JAX, autodiff, multi-GPU, parameter, bound, residual, loss, x_scale, tolerance, convergence, rank or truth-isolation changes.

## Phase 4 audit interpretation

- Strict acceptance remains: **FAIL**; no threshold was relaxed.
- First-step solver relative L2 difference: `3.384e-04`; physical relative L2 difference: `3.307e-04`.
- Same termination status/message: `True/True`; cost relative difference: `1.126e-07`; exact RMSE relative difference: `1.315e-07`.
- Final CPU/GPU spectrum RMSE is `9.674e-04` of the CPU fit RMSE; it does not meet the frozen strict `1e-8` response-equivalence gate.
- CPU/GPU trajectory records: `213/219`; both cross zero Angle: `True`.
- Phase 3 max |rho_Air_Angle|: `0.999999974061`; Cases A/B/C: `True/True/True`.
- Warm optimizer-only speedup: `16.54x`.
- Cold single-NPZ runtime CPU/GPU: `67.655 s` / `63.166 s`; cold speedup: `1.07x`.
- GPU setup/warmup: `49.808 s` / `9.271 s`; resident constants are reused during optimization.
- Attribution: Initial residual/Jacobian closure passed and first steps are close. Both trajectories cross zero Angle and terminate with the same ftol status while Phase 3 shows near-unit Air-Angle correlation. The endpoint difference is therefore consistent with optimizer sensitivity along the documented flat valley, not evidence of a GPU residual/Jacobian defect. Strict final-response equivalence still fails and acceptance remains FAIL.

No optimizer, parameter, bound, residual, finite-difference step, strict response, ILS, or formal V10 code was changed by this audit.
