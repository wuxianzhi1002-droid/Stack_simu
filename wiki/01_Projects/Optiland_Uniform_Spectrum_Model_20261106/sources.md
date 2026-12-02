# Sources — Uniform spectrum follow-up

- `wiki/01_Projects/Optiland_Uniform_Spectrum_20261106/HANDOFF.md` — binding user-authorized task definition, constant spectral power-density value, two render grids, acceptance gates and output limits.
- `wiki/01_Projects/Optiland_Uniform_Spectrum_20261106/INDEPENDENT_BUDGET_v1.md` — independent input power and photon/electron expectation.
- `wiki/01_Projects/Optiland_Uniform_Spectrum_20261106/INDEPENDENT_UNIFORM_REVIEW_v2.md` — independent audit of the new CCD arrays, calibrated spectra, units, budgets, flatness, blind extraction, linearity and fine/coarse comparison.
- `work/01_simulation_models/optiland_uniform_spectrum_20261106_v1/final_manifest.json` — hashes and sizes for this stage's code, inputs, outputs and reused anchors.
- `work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/final_manifest.json` — frozen preceding-stage manifest; hash is pinned in the new configuration and checked by the finalizer.
- Reused old-stage sources, all hashed in the new final manifest: `native_anchors/order_044..131_anchors.npz`, `native_anchor_manifest.json`, `wavelength_solution.json`, `extraction_calibration_phys_v2step001_geometryonly.npz`, `pixel_bin_transfer_phys_v2step002g64_geometryonly_finalv12.npz`, `flat_ccd_frame_phys_v2step002g64.npz`, and `extract_spectrum_v7.py`. They remain in the old folder and were not copied or changed.
- `work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/order_intervals_v3.csv` — order intervals and FSR edges used for spectral routing.
