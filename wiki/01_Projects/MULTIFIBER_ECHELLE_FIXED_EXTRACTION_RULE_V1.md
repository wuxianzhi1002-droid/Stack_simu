# Multifiber echelle independent extraction calibration rule — candidate v1

## Status and evidence boundary

The taskbook P3 requires the extraction window and wavelength solution to be obtained from an independent calibration and then frozen before test spectra are evaluated. It does not specify a numeric cross-dispersion aperture width or extraction weighting function. This document proposes a reproducible engineering rule for that missing definition; it is not a claim that the taskbook already prescribes the rule.

Current data are not sufficient to freeze a numeric width. The existing p101/p201 maps cover only a 201×201 local crop. A fixed 101-column dispersion interval with cross-dispersion widths of 31/51/101/151/201 rows (half-width 139.5/229.5/454.5/679.5/904.5 µm) accumulates 7.72/12.74/25.20/37.69/50.17% of the total p201 crop power. The measured half-height intersections remain close to the ±454.5 µm dispersion-window boundary. These cropped maps therefore diagnose window sensitivity; they do not support an instrument extraction width or a stable FWHM. Source: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_roi_profile_projection_audit_v1/result.json` (p101/p201 inputs and audit hashes are embedded there).

## Candidate frozen operator

1. **Calibration-only inputs.** Use dedicated isolated narrow calibration lines, with each fiber illuminated separately. Include a nominal grid no coarser than 5 nm along every continuous order branch, exact branch endpoints, both sides of every branch handoff, and the currently identified low detector-margin wavelengths. Do not fit the calibration to test truth spectra. Save calibration wavelengths, source identity, raw 2D pixel maps, pixel-area integration settings, source/core weights, and input hashes.
2. **Wavelength map and trace.** For each fiber and order branch, fit a monotonic PCHIP map from calibrated detector dispersion coordinate to wavelength and a 2D trace centerline. Freeze its knots and coefficients. Use a separate calibration holdout grid at all 5 nm interval midpoints (2.5 nm from training knots), plus 0.125 nm handoff quarter points and independently selected worst-margin wavelengths. Require monotonicity and report P50/P95/max pixel and wavelength residuals; propagate the wavelength residual into LSF-width uncertainty. If any holdout fails the predeclared width-error budget, add calibration knots only in the calibration stage and reserve a new independent holdout set.
3. **Cross-dispersion aperture selection.** Around each calibrated centerline, evaluate fixed top-hat corridors with candidate half-widths `h = 9, 18, 36, 72, 144, 288, 576, ... µm` (whole-pixel increments where possible). Compute fractional pixel-square overlaps with the corridor; multiply by the measured pixel-area-integrated power. For each fiber/branch choose the *smallest single h, constant over its wavelength branch*, that meets both calibration goals at every training wavelength and calibrated core node: (a) at least 99% of that branch's full-arrival calibration response is retained, and (b) summed leakage into all non-target extraction channels is ≤1e−3 under the taskbook P3/P4 initial cross-talk criterion. The 99% capture goal and the half-width search grid are candidate engineering choices, not existing taskbook thresholds. Do not renormalize away detector, aperture, or order losses.
4. **Overlapping orders.** Where calibrated order corridors overlap, keep per-order aperture outputs separate and apply a predeclared partition-of-unity across the wavelength overlap using the saved branch endpoints; e.g. linear taper from 1→0 for the exiting branch and 0→1 for the entering branch, with weights summing to 1. Record the individual branch power before combination and the combined spectrum after weighting. Never infer physical order efficiency from this geometric weighting.
5. **Freeze and hold out.** Freeze `h`, pixel-overlap weights, PCHIP knots/coefficients, overlap partition and background treatment before reading holdout/test line responses. On holdout lines, report captured fraction, crosstalk, pixel/λ residuals, profile shape and FWHM stability. A holdout failure rejects that frozen operator; do not adjust its window on the same holdout and then reuse it as independent evidence.
6. **LSF.** Apply exactly the frozen 2D pixel-area operator to full finite-core incoherent responses, sum cross-dispersion pixel powers with the frozen corridor weights, bin on the fixed calibrated dispersion grid, then convert the extracted LSF to nm using the frozen local wavelength map. Preserve raw absolute powers and sidelobes; report the taskbook's numerical stability threshold (≤0.0005 nm and ≤3% when stricter) separately from the ≤0.020 nm resolution target.

## Current validation and blockers

- The existing v6 calibration uses 0.125 nm PCHIP training wavelengths with the target wavelength excluded from the fit; that is much finer than the proposed 5 nm starting grid, but its p401 output is still computing and the 2D aperture crop does not cover the full sensor. It is not yet a frozen fullband extraction calibration.
- Existing p101/p201 strip scans show that an arbitrary ±450 µm corridor is not validated; its retained power is only about 25.20% of the p201 crop and the crop itself is not full response.
- No numerical cross-dispersion width can currently be selected from complete calibration flux/crosstalk curves. The rule can be executed once full calibration response maps exist; before that, report the aperture as *candidate/unfrozen*.
- `BODIES={}` and the model lacks physical order efficiency/polarization/coating weighting. Any current aperture calibration would be conditional on clear-aperture unit-response geometry and cannot support physical-throughput PASS.

## References

- `wiki/01_Projects/TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01.md`, P2/P3/P4 and §6: full-core incoherent response, 9 µm 2D pixel-area integration, independently calibrated/frozen window and wavelength solution, cross-talk target and numerical stability thresholds; no numeric cross-dispersion width.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6.py`: 0.125 nm independent PCHIP calibration scaffold and explicitly candidate local square-patch projection extraction.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_roi_profile_projection_v1.py` and output `.../v57_fullcore_roi_profile_projection_audit_v1/result.json`: prior fixed-axis strip sensitivity audit.


## Erratum — 2026-11-03 corrected cross-strip profile intersections

The prior cross-strip audit v1 used a wrong sign for the right half-height interpolation on increasing projected coordinates. The corrected v5 audit preserves v1 and fixes the right intersection. For the f5 / 365.5 nm / order 61 full 37-core-node map, the p101 and p201 maps are bitwise identical over their shared 101×101 crop. With a fixed 101-column dispersion interval and 31/51/101/151/201 cross-dispersion rows, the corrected FWHM diagnostics are 907.997/907.466/906.530/906.124/905.986 µm, equivalent to 0.16683/0.16673/0.16656/0.16649/0.16646 nm at 5442.7586 µm/nm. Half-height intersections remain near the ±454.5 µm edges of the fixed dispersion interval; each corridor retains only 7.72–50.17% of the p201 crop power. These are window-limited diagnostic profiles under different aperture operators, not a frozen instrument LSF or a converged full-detector FWHM. The task target cannot be judged from these widths.

Source: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_roi_profile_projection_audit_v5/result.json` (SHA256 `3140C4729373BF0A25D0631F29BC6E153F7F7080DC4EC20E1910C43A2A9F817B`); audit code SHA256 `663FA29E52CF5B2574E74828ECFDA506888A877F7ED338A13A1EF2ED34314D0A`.


## Addendum — 2026-11-03 partial p401 full-core profile diagnostic

A stable checkpoint snapshot for the 365.5 nm / order 61 / fiber 5 p401 candidate run had 31/37 core nodes. Reweighting those nodes with the source area weights and the corrected right crossing gave 3602.762 µm = 0.661937 nm, against a local dispersion of 5442.7586 µm/nm; the 0.020 nm target corresponds to 108.855 µm. Per-node widths were 3573.83–3591.78 µm and weighted ROI edge power was 0.9947%. The half-height intersections (−1803.45 and +1799.32 µm) lie near the 401×401 crop edges. This is a strong failure signal for the current candidate projection at this anchor, but it is not yet an acceptance result: six source nodes are missing, the aperture is a local candidate square rather than a calibration-frozen full-detector extraction operator, and no spatial/pupil convergence bound is available. Recompute from the eventual 37/37 checkpoint before any pointwise ruling.

Reproducible audit code: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p401_partial_weighted_profile_v1.py`; output SHA256 `56DCB40B457E3EB32CD44D563D2F8CFBE97D6647592A92B50035294C06782EDF`.


## Addendum — 2026-11-03 p401 map nesting and node 32 update

The p401 and completed p201 calibration maps use nested detector pixel indices. Across the 32 currently common core nodes, the central 201×201 area in p401 is bitwise identical to p201 (maximum difference zero). The larger p401 map integrates 3.9798× the p201 power, while p401 border pixels hold 0.9946% of p401 power. This shows the p201 crop omitted substantial local response, but the p401 map is still only a local square and does not prove response outside it is negligible.

An independent node-32 partial weighted-profile recomputation gives 0.6619783 nm versus 0.6619368 nm with 31 nodes (difference 0.0000415 nm). Five core nodes remain missing. This close partial change is not a convergence bound, and the candidate extraction operator remains unfrozen. Preserve the result as a strong local resolution risk signal pending 37/37 nodes and wider-ROI/operator validation.


## Addendum — 2026-11-03 p101/p201 high-sampling partial calibration

A stable read of the active 400 nm, order 56, fiber 5 p101/p201 response checkpoints found 25/37 and 8/37 available core nodes. On their common nodes 1–8 (only 21.62% of source area weight), area-weighted partial profiles gave 27.1705 µm (0.00593884 nm) for p101 and 32.2509 µm (0.00704929 nm) for p201 at 4575.0553 µm/nm. The difference is 0.00111044 nm and 18.70%; weighted ROI edge powers are 3.764% and 1.991%. The difference exceeds the 0.001 nm / 3% stability gate even though both partial widths are under 0.020 nm. This is crop-sensitive partial-core evidence, not a resolution PASS; the profile depends materially on ROI and neither run is complete. Audit output SHA256 `395B7689EF7B37C459E4FFFF8DC0D17B7684E7C79396B1C473ECCD90DFF4E23A`.


### Partial p401 update — 33/37 nodes

At 33/37 source nodes, the corrected candidate 401² projection is 0.66195027 nm (3602.836 µm); ROI edge power is 0.99469%, with 10.81% source area still missing. The 31/32/33-node partial values span 0.00004153 nm, but this is not a convergence bound because four nodes remain, the crossings stay near local ROI edges, and pupil/pixel sampling was not refined. Result SHA256 `821246995E0233F42E3322EF42FA740C063512A154BF540338DD1CBE4CC195FB`.
