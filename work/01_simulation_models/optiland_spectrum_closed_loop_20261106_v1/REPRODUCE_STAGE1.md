# Stage 1 reproduction: calibration and synthetic CCD frames

Environment: `work/06_environment/open_optics_validation_20261001/Scripts/python.exe` (Optiland distribution 0.6.2/module 0.6.1; numerical postprocessing uses NumPy/SciPy). Run from repository root.

```powershell
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -m py_compile work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/run_calibration_ccd_v2.py
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/run_calibration_ccd_v2.py --calibration-only
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/run_calibration_ccd_v2.py --continuum-step-nm 0.01 --line-gauss-order 32 --tag phys_v2step001
```

Inputs: frozen `calibration_centroids_raw.csv`, 17 native order anchors/order, and frozen `results_v3/order_intervals_v3.csv`. Fit: scaled total-degree-3 wavelength map, 9 even wavelength nodes × 5 slit heights/order; odd nodes held out. Rendering: synthetic continuum plus 21 prescribed Gaussian lines, 32-point Gauss-Legendre quadrature per line, ideal one-route FSR allocation, eta/QE settings in HANDOFF, continuum midpoint step 0.01 nm. The code accumulates photoelectrons per wavelength using exact `h*c/lambda`; it does not infer counts from summed watts at one reference wavelength.

Outputs: `wavelength_solution.json`, `wavelength_heldout_validation.csv`, `wavelength_fit_summary.json`, `science_ccd_frame_phys_v2step001.npz`, `flat_ccd_frame_phys_v2step001.npz`, `ccd_energy_budget_phys_v2step001.json`, order budget, truth line/spectrum tables and stdout log. Frame and energy budget are synthetic model outputs, not camera captures.

Code SHA256: `92b1341c02292bcee4b4ef4d92cf7691540f86b630c8149f515b020b4012dfc1`. Validation is L1 plus independent scalar radiometric budget comparison; image sampling convergence and blind spectral extraction are not yet complete.
