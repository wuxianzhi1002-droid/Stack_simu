# Step 1 reproduction and validation

## Scope
Only a 25 mm collimated parallel beam and reflective echelle plane grating are modeled. Optiland owns the object plane, coordinate transforms, ray-plane intersection, aperture clipping, propagation and surface records. A project-local interaction extension computes the reflected grating direction because the installed default interaction failed an oblique m=0 mirror control. No prism, fibers/slit, lenses, camera or detector are instantiated. The 30 mm outgoing lines in figures are visualization only.

## Frozen inputs
Parameter source: work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json. Order boundaries: results_v3/order_intervals_v3.csv. Vector reference: design_model_v3.py. SHA-256 values are in frozen_parameters_used.json and checked by the build script.

Used: 200–600 nm; 54.49 grooves/mm; d=1000/54.49 μm; α=46°; γ=7.5°; 25 mm beam; 50×40 mm clear aperture; selected work orders 44–131. K=26176.757152777336 nm; clipped intervals tile the band with zero gap. The V3 nominal m=131 center (199.8226 nm) falls below its clipped interval [200, 200.5882] nm. Sampling uses the in-band midpoint 200.2941 nm and preserves both center values.

The later-stage prism, slit/fiber, camera, detector and resolution fields are excluded and were not instantiated.

## Reproduce
From repository root, run:

    & work\06_environment\open_optics_validation_20261001\Scripts\python.exe work\01_simulation_models\optiland_beam_echelle_prism_20261105_v2_paperparams_step1\build_step1.py *> work\01_simulation_models\optiland_beam_echelle_prism_20261105_v2_paperparams_step1\build_stdout.log

No random numbers are used. Import project_grating_interaction.py and rebuild through build_step1.py. The serialized model identifies the custom interaction but does not promise automatic JSON deserialization without that extension.

## Actual validation
Optiland distribution metadata 0.6.2; module version field 0.6.1; Plotly 5.22.0. Both Python files pass py_compile and the build executes successfully.

- 88 orders × 3 in-band wavelengths (edges and center) × 25 pupil points = 6,600 native rays.
- All rays pass the native 50×40 mm aperture. Footprint x=[−17.8323,17.8323] mm and y=[−12.7225,12.7225] mm; minimum margins 7.1677 and 7.2775 mm.
- Project m=0 mirror-control residual 7.13e−16. Untouched default m=0 residual 2.0; built-in +65 was non-finite and −65 did not match the positive design order. Evidence is in builtin_interaction_control.json.
- Maximum native-versus-vector-equation direction residual 7.58e−16; scalar grating-equation residual 1.46e−11 nm. Directions are finite, unit normalized and on the reflected side.
- Separate analytical positive-order grid: m=1–156, 1 nm wavelength spacing, 62,556 cells; 34,271 propagate. This is separate from the 88 selected work bands.
- Plotly HTML embeds its JS, contains 3D traces, and static inspection found no remote script source. PNG was visually inspected; browser automation was not used.

Validation is L2 for sampled ideal plane-grating direction and aperture checks, not system L3. No blaze efficiency, polarization, pupil convergence, throughput, prism separation, PSF/FWHM or instrument resolution was evaluated. Installed Optiland files were not changed.
