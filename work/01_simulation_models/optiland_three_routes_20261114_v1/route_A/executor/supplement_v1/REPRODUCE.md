# Route A supplement reproduction

From repository root, using Python 3.12 with numpy 1.26.4 and scipy 1.13.1:

```powershell
python work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/executor/supplement_v1/build_supplement_v1.py
```

This is post-processing only. It reopens and SHA-256 verifies the 1,496 existing d25 q=+1 raw conditions against `executor/results/routeA_full_summary_v6_d25_q+1_v6.json`. It does not import Optiland or perform ray tracing. It writes the angle-dispersion summary, geometric width CSV and supplement report.

Width method: within each echelle order, compute CCD spot centroid versus existing wavelength nodes using native ray weights. At every fiber/order/wavelength, calculate weighted p95-p5 position width projected on the local spectral-track tangent. Divide by local centroid dispersion for the equivalent geometric wavelength width. This is conditional on rays reaching the CCD and excludes diffraction, wavefront error, PSF, detector pixel integration and extraction.

Input raw hashes and numeric outputs are in `results/route_A_supplement_v1.json`. `results/route_A_supplement_manifest_v1.json` covers the code, report, reproduction notes, JSON and CSV.
