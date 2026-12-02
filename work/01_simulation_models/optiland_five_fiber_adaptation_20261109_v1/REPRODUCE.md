# Stage 1 reproduction

Run from repository root with `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`. The native camera, prism, grating, material and 88-order inputs are read-only. Hashes and package versions are recorded in `input_hashes_and_environment.json`.

PowerShell commands:

```powershell
$py = 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe'
& $py 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/run_stage1.py' *> 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/central_trace_stdout.log'
& $py 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/refine_critical_overlap.py' *> 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/refine_critical_overlap_stdout.log'
& $py 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/additional_local_refinement.py' *> 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/additional_local_refinement_stdout.log'
& $py 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/independent_8x64_refinement.py' *> 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/independent_8x64_refinement_stdout.log'
& $py 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/check_8x64_pixels.py' *> 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/check_8x64_pixels_stdout.log'
& $py 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/run_five_fiber_preview.py' *> 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/five_fiber_preview_stdout.log'
& $py 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/postprocess_five_fiber.py' *> 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/postprocess_five_fiber_stdout.log'
& $py 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/make_overlap_zoom.py'
& $py 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/make_central_overlap_zoom.py'
```

No random numbers are used. Central scan: 88 x 9 bundles, 96 core x 96 pupil rays per bundle, 7,299,072 rays. Five-fiber p=400 um scan: 36,495,360 rays. The postprocessor reads stored ray arrays and does not retrace optics.

Validation: direct same-pixel overlap for orders 45/46; sampled rays stay on the fixed CCD; separate ideal NA budget is approximately 3.58%. This is geometric L2 only. It is not a continuous spectral coverage, PSF, resolution or experimental crosstalk result.
