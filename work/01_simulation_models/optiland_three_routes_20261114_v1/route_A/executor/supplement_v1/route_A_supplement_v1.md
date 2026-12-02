# Route A supplement v1 - quantitative addendum

Task `TASK_OPTILAND_THREE_ROUTES_20261114_01_A`. Uses only existing d=25 lines/mm q=+1 raw. No new trace was run. The prior report and manifest are unchanged.

## Prism versus prism plus cross-grating dispersion

For each echelle order, Fiber 3 weighted mean directions were taken at prism exit (raw direction surface 3) and after the q=+1 reflective cross grating (surface 4). Two angular coordinates in a tangent plane about the middle FSR node were fitted against wavelength across 17 native nodes. Camera/CCD pose is excluded. The input/echelle wavelength-dependent direction remains in both tracks, so this is not a pure material-only CaF2 dispersion coefficient.

| Native stage | Angular slope mrad/nm, p10 / median / p90 over orders | Angular excursion mrad, p10 / median / p90 | Linear-fit RMS / excursion, p10 / median / p90 |
|---|---:|---:|---:|
| CaF2 prism exit | 4.13581 / 6.86896 / 9.631 | 16.856 / 23.4874 / 38.9918 | 0.00119613 / 0.00152171 / 0.00242125 |
| Prism exit then q=+1 cross grating | 4.13738 / 6.87173 / 9.634 | 16.8613 / 23.497 / 39.0063 | 0.00113215 / 0.00144181 / 0.00225822 |

The median per-order increase in slope magnitude after q=+1 is 0.002313 mrad/nm (p10-p90: 0.001485-0.003294 mrad/nm). This is a difference of scalar slope magnitudes, not vector subtraction. This comparison uses native directions before camera, not spot displacement from the optimized camera pose. Per-order values are in `results/route_A_supplement_v1.json`.

## Simultaneous order sorting and efficiency cost

The q=+1 target branch itself has a same-pixel witness: order44/F2 at 591.181300 nm and order45/F1 at 575.313344 nm, pixel [4911,2519], ray separation 1.905 um. Both are required wavelengths within 200-600 nm. A wavelength-only blocking filter cannot reject one while preserving the other. The current q=+1 geometry must be redesigned to separate these adjacent echelle orders before spectral filters can help.

After that geometry redesign, a simultaneous scheme could route q=+1 to the science camera and q=0, q=+2 (and any other propagating q found in a full audit) to separate baffled ports/detectors using an angular/spatial multiport relay. This is a conditional architecture, not simulated or verified. Alternatively, unwanted-order suppression must be supported by measured/manufacturer efficiency for the actual groove profile, AOI, polarization and full band.

Budget as `eta_total(lambda,q)=eta_entrance*eta_echelle*T_CaF2_entry*T_CaF2_exit*eta_cross_grating(q,lambda,AOI,pol)*eta_port(q,lambda)*R_camera*QE`. Only geometric entrance acceptance is quantified. The actual other factors are unknown; evidence-supported bounds remain 0 to 1. The Semrock FF310-Di01 catalog lists average R>98% only for 255-295 nm and average T>90% for 315-600 nm; it gives no full-band guarantee for 200-255 nm or minimum across 295-315 nm, so this part cannot support a 200-600 nm sorter claim. [IDEX/Semrock catalog](https://www.idex-hs.com/docs/default-source/catalogs/semrock-high-performance-optical-filter-catalog.pdf). Newport notes that grating efficiency is distributed across orders and depends on groove facet/profile; grating theoretical resolving power is not the full instrument response. [Newport grating physics](https://www.newport.com/t/grating-physics/f/plane-holographic-reflection-gratings/), [Newport resolving power](https://www.newport.com/n/resolving-power).

## Geometric source/line-width measure and R proxy

At each q=+1 order/wavelength/fiber condition, all positive-weight rays reaching the CCD from the sampled complete 200 um core and full pupil were projected onto the local tangent of the weighted spot-centroid spectral track. The weighted p95-p5 spatial width gives a 90% geometric containment width. `Delta_lambda_90 = width_90 / |d centroid / d lambda|`; `R90_geom = lambda / Delta_lambda_90`.

- Equivalent geometric 90% wavelength width p10 / median / p90 across finite sampled conditions: **0.23254 / 0.328944 / 0.548249 nm**; maximum 0.688238 nm.
- R90 geometric proxy p10 / median / p90: **864.188 / 927.654 / 954.775**; minimum 846.649.
- Evaluated rows: 7480. Per-condition CSV: `results/route_A_geometric_widths_v1.csv`.

This is conditional on detector-reaching rays; losses remain in the separate power ledger. It is neither FWHM nor instrument resolving power. It omits diffraction, wavefront error, PSF, pixel-area integration and extraction. Therefore A4 remains **FAIL / not verified**. The 17-node spacing was not used as the width. Newport also distinguishes grating theoretical resolving power from actual instrument response, which depends on illuminated grooves, optics and detector/slit width.

## CCD area and package size risk

Candidate active CCD: 10368 x 10368 at 13.5 um = **139.968 x 139.968 mm**, area **19591.041 mm2**. Frozen baseline: 1792 x 3584 = **24.192 x 48.384 mm**, area **1170.506 mm2**. Candidate area is **16.737x** baseline.

Under the 150 mm physical body cap, the active square leaves only 10.032 mm total across each dimension (5.016 mm per side if centered) for all package borders, carrier, seal, cooling and mount. The model establishes active sensor area only; package/blank supply under 150 mm is unverified and a material A5 risk.

## Evidence and validation

This is post-processing of 1,496 existing conditions / 11,489,280 ray-condition histories. All raw hashes were recomputed against the existing summary. This is not a new trace or convergence proof. A1 remains failed, A4 is not passed, and no route PASS is claimed.

Reproduction instructions: `REPRODUCE.md`.
