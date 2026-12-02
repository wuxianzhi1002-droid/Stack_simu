# Return grating interaction erratum v1

Task `TASK_OPTILAND_THREE_ROUTES_20261114_01_A`. This is a versioned correction package. It leaves the original Route A report, geometry power ledger, supplement_v1 and their manifests unchanged. It does not rerun Optiland or claim absolute non-sequential throughput.

## Finding

The d25 q=+1 v6 candidate traces one intended interaction with the reflective cross grating at surface index 4. The formal runner checks the grating as an upstream obstruction only for `si < 3`; it does not check the camera-OAP-to-CCD segment (surface indices 5 to 6) against the same grating plane. Using the actual frozen model plane (`normal_design`, `basis_design`, `cross_grating_position_design_mm`) and its 140 x 140 mm clear aperture, every sampled camera-to-CCD segment intersects the grating plane in the five representative conditions below.

| Native condition | Rays with positive counterfactual CCD weight | Positive CCD rays crossing the grating clear aperture | Fraction |
|---|---:|---:|---:|
| m44, 588.241734 nm | 5,855 | 5,855 | 100% |
| m44, 594.120867 nm | 5,841 | 5,841 | 100% |
| m65, 402.743172 nm | 6,187 | 6,187 | 100% |
| m87, 300.892204 nm | 6,699 | 6,699 | 100% |
| m131, 200.000000 nm | 6,318 | 3,304 | 52.30% |

For m44 and m65, all positive-CCD rays in these samples hit within the reflective grating's clear aperture before the modeled CCD. In m131, 3,304 positive-CCD rays hit within that aperture; the other 3,014 miss the clear aperture but may encounter the substrate edge, mount or housing, which is not modeled. Intersection parameters and local grating coordinates are in `results/route_A_return_grating_sample_audit_v1.json`; per-ray boolean masks are in `results/route_A_return_grating_sample_masks_v1.npz`.

## Interpretation and required model correction

The existing v6 path proceeds from the camera OAP through the reflective grating plane and then to the CCD without a second surface interaction. Those saved CCD hits and their weights are therefore **single-pass sequential-model counterfactuals**, not established physical CCD receipt for this layout. The model must either prevent this return path geometrically or explicitly trace the second grating interaction (including the actual reflective side, diffraction-order rule, efficiency and finite substrate/aperture). The existing raw coordinates cannot be repaired into such a model by applying a coordinate mask alone.

The return-intersection mask here diagnoses failure of the intended single-pass optical path. It does not mean the grating absorbs the rays or that the full non-sequential instrument has zero optical power; a second diffraction/reflection could direct some energy elsewhere, and that requires a new complete Optiland model and retrace.

Accordingly, the previous q=+1 adjacent-order same-pixel witness and geometric 90% line-width/R90 statistics should be interpreted as **sequential-model counterfactual geometry**. They remain valid calculations on their saved paths, but they are not physical acceptance/resolution evidence for the current candidate. The current physical single-pass candidate is not established. A1 remains a geometric alias counterexample on the counterfactual intended branch, while actual sensor throughput and A4 resolution require the corrected physical interaction model.

## Validation scope

This package independently checked five representative existing d25 q=+1 raw conditions (7,680 rays each), matching each raw SHA and recomputing its camera-to-CCD segment intersection against the actual model plane and clear aperture. It is a bounded witness audit only. The coordinator's full 5,984-condition return-interaction audit remains the source for any full-population counts; this package does not claim that full audit has completed.
