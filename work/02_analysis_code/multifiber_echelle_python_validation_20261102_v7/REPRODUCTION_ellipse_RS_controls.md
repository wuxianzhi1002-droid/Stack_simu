# Elliptical pupil direct-RS sampling controls (v7)

## Purpose
Diagnose numerical quadrature noise in scalar Rayleigh-Sommerfeld direct summation before using the same propagation path on the real v57 exit pupil. This idealized control is not a v57 optical-performance result.

## Fixed case
- Wavelength: 400 nm; order 56; source/fiber 1, source node 21.
- Propagation distance: 378.6149296825 mm.
- Matched uniform ellipse: semiaxes 37.0644004787 mm and 19.2852767547 mm, area 2245.601698 mm^2.
- Zero OPD, unit uniform pupil amplitude.
- Fixed detector pixel grid: 9 um pixels; 0.5 um subpixel integration; 21 x 21 pixel patch.
- Comparison: discrete direct RS against continuous analytic elliptical Airy intensity integrated on the same detector sample locations.

## Reproduction
Run from repository root in the existing Python environment (no dependency installation):

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/direct_rs_vs_ellipse_airy_control_4096.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/direct_rs_vs_ellipse_airy_control_16384.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/direct_rs_vs_ellipse_airy_control_32768.py
```

Dependencies already present: NumPy and SciPy. Scripts save JSON results under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/`; each JSON contains the complete raw 21 x 21 pixel maps for direct-RS and analytic Airy images.

## Current measured status
- 4096 pupil cells: dispersion/cross-dispersion FWHM 9.47372/13.7999 um (see JSON for exact data); map RMS error and edge-pixel power are recorded in its result.
- 16384 pupil cells: direct-RS vs Airy FWHM 9.41880/13.68205 um vs 9.39746/13.63254 um; normalized pixel-map max/RMS differences 0.0629%/0.0204%. Direct-RS edge-pixel energy remains 1.1221%, above the 1% window criterion; analytic edge energy is 0.0667%. Thus local FWHM has stabilized well, while the discrete RS tail/patch-energy criterion has not passed.
- 32768 pupil cells: dispersion/cross-dispersion FWHM 9.418804736/13.682049842 um; analytic values 9.397457845/13.632535271 um; normalized map max/RMS difference 0.0629%/0.0204%; direct-RS edge fraction 1.12207%. Its 16k-to-32k FWHM change is below 0.001 nm after the same 3571.01 um/nm local calibration, but edge energy remains above the 1% criterion. See `_32768.json` for raw arrays.

These checks only diagnose the propagation quadrature. No PASS/FAIL is inferred for the 200-600 nm instrument, full fiber-core integration, or the 0.020 nm resolution requirement.
