# v57 fixed-aperture calibration response v3: parameterized runner

This separate version preserves the v1/v2 f5/400nm/m56 pilots and allows a calibration manifest row to be run without editing source. It retains the same 37 source nodes, 9um pixel-area quadrature, fixed ROI, smooth pupil fit and direct-RS propagation. The runner is not acceptance-ready until ROI/pupil/source/pixel convergence and independent held-out tests are complete.

Arguments: `NR NPHI PATCH NSUB FIBER WAVELENGTH_NM ORDER`. Example for a 200nm f1 assigned order m111 anchor:

```powershell
python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v3.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v3.py 64 128 201 3 1 200 111
```

Before launching any group, verify `(fiber,wavelength,order)` against the frozen calibration manifest and use distinct stdout/stderr paths. Output is under `v57_fixed_aperture_calibration_response_v3/f{fiber}_{wavelength}nm_m{order}_.../`; per-node checkpoints permit recovery.
