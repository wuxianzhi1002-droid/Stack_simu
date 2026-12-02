# v57 full-core direct tilted-RS pixel-integrated extraction v2

## Purpose and status
Independent Python diagnostic for one F5 / 365.5 nm / m=61 branch. It propagates each of the original 37 equal-area core nodes incoherently, evaluates scalar RS directly on the actual tilted detector plane, integrates the 9 µm square pixels with tensor Gauss-Legendre subpoints, then applies a fixed detector-coordinate projection/bin extraction. It does not establish full-band performance or final acceptance.

## Reproduction
From repository root, with the already available Python/NumPy/SciPy environment and no new package installation:

    python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v2.py
    python -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v2.py 8 32 11 3

Arguments are radial GL pupil order, azimuth count, odd square detector ROI width in pixels, and per-axis pixel subquadrature order. The run checkpoints after each source node. Outputs go to the parameter-specific folder under work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v2/.

## Frozen candidate operator
The six centerline calibration wavelengths are 360, 362.5, 363.5, 367.5, 368.5, and 370 nm; the 365.5 nm location is directly ray-traced as a holdout check. A PCHIP calibration gives center and local dispersion direction. The fixed ROI is centered on the nearest global detector pixel to that interpolated calibration center, not recentered per core node. Each pixel is area-integrated, projected onto the calibrated dispersion direction, binned in 9 µm projected intervals, and summed across the fixed ROI. This is a declared engineering candidate only: the taskbook does not prescribe this ROI size or projection-bin extractor. It is not the requested taskbook-frozen acceptance operator.

## Inputs and limits
- v57 source prescription: work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx.
- v57 ray/pupil implementation: work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/wavefront_huygens_pilot.py.
- 37 core nodes and area weights: work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json.
- Scalar RS, smooth degree-8 OPD and pupil-coordinate fit, square-pixel GL integration. Does not include coatings, polarization, nonzero order efficiencies, or actual mechanical bodies (BODIES={}).
- The 11×11 smoke ROI is deliberately a pipeline diagnostic; FWHM null means the profile has no bracketed pair of half-height crossings in the crop. No FWHM may be inferred from it.
- Convergence remains to be established independently for pupil sampling, pixel subquadrature, ROI/crop, core-area sampling (37/91/181), wavelength mapping and actual fixed extraction. This single branch does not include adjacent orders.

## Failure preservation
v57_fullcore_direct_tilted_RS_extract_v1.py is retained as a failed first implementation. Its right half-height interpolation referenced the left-crossing index and crashed before writing any valid node result. The failed stderr and pre-run empty checkpoint are retained under the v1 parameter-specific result directory; do not use its output.


## Post-run calibration audit (invalidates the v2 profile)
The completed 37-node low-grid smoke run showed the six-point calibration has a 153.278 µm target-center residual at the 365.5 nm direct holdout, and its 11×11 ROI has no left half-height crossing. The output is retained only as a failed calibration/crop diagnostic; do not use its profile or FWHM. The next version uses 0.125 nm calibration nodes and excludes the test wavelength.
