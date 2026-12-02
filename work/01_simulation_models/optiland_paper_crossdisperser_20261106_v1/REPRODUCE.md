# Step 2: CaF2 cross-disperser model

## Scope

Native Optiland geometric sequence: a 25 mm collimated circular beam, an ideal reflective plane echelle, and two planar CaF2 prism faces. There is no slit/fiber, camera, or detector. A common plane 100 mm after the nominal prism exit is an analysis plane only. The 35 mm extensions in figures indicate ray direction and are not an optical surface.

## Inputs and model

The V3 system parameters, assigned order intervals, and Corning Code9575 2014 CaF2 coefficients are frozen inputs. `manifest.json` records paths and SHA-256 values, including the accepted Step 1 ray interaction and coordinate frame. The CaF2 model uses the four-term Sellmeier equation with wavelength in micrometers at Optiland's material interface. The source coefficients are relative to nitrogen at 20 C; ambient n=1 is the boundary approximation.

Prism apex 55 deg; reference 400 nm incidence 41.7416851104 deg; entrance center 80 mm from the echelle along its nominal output; internal reference path 45 mm. Both prism faces have 50 x 40 mm clear aperture. Their native Optiland positions, rotations, normals, and material sequence are listed in `optical_geometry.json` and each model JSON. No input pupil divergence is included.

Three conditions are traced: no prism, identical prism geometry with constant n(400 nm), and dispersive CaF2. For each of 88 assigned orders, wavelength samples include the assigned low edge, center (clipped to the band if needed), high edge, plus five matched q=m*lambda samples for every one of the 87 adjacent-order pairs. Each bundle has 25 pupil points. Planar surfaces map the pupil affinely; exact circular-pupil bounds are calculated from the fitted affine map and checked at 25 and 73 pupil points.

## Reproduce

From the repository root, use the project's frozen environment:

    & work\06_environment\open_optics_validation_20261001\Scripts\python.exe work\01_simulation_models\optiland_paper_crossdisperser_20261106_v1\build_prism_model.py *> work\01_simulation_models\optiland_paper_crossdisperser_20261106_v1\build_stdout.log

No random sampling or seed is used. Dependencies are the existing environment: Optiland distribution 0.6.2 (module reports 0.6.1), NumPy, SciPy, Matplotlib, and Plotly 5.22.0. The script imports the project-local Step 1 interaction at its existing path; it does not edit installed Optiland files or the Step 1 project.

## Outputs

- `ray_traces_all_conditions.csv`: 85,050 native pupil-ray records with source, grating, both prism-face coordinates/directions, indices and observation-plane coordinates.
- `matched_adjacent_order_separation.csv`: 1,305 pair/condition records; each condition has 87 pairs x 5 matched-q samples.
- `order_band_footprints.csv`, `pupil_convergence.csv`, `material_benchmark.json`, `optical_geometry.json`, three serialized native models, `step2_prism_validation_summary.json`, `step2_prism_model.png`, and offline `step2_prism_interactive.html`.
- `manifest.json` records frozen input hashes and output hashes. `build_stdout.log` is captured by the parent shell and is listed separately in the manifest.

## Actual validation and limits

The script completed successfully in the frozen environment. The summary's checks include native grating-vector agreement, independent vector Snell position/direction residuals, CaF2 reference points, exact full circular pupil aperture bounds, same-q controls, and 25-to-73 pupil refinement. The ideal geometric result is L2. It does not certify continuous-band interpolation, grating efficiency/polarization, PSF/FWHM, throughput, detector resolution, or instrument-level acceptance.

The HTML contains Plotly's embedded JavaScript and no external script source. Static inspection found the 3D scene and Plotly traces; the PNG was visually inspected. The current browser surface blocked opening a `file:` URL, so browser runtime/UI inspection was not performed.
