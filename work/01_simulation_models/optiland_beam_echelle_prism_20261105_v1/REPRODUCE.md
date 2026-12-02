# Optiland step 1: beam, reflective echelle, cross-dispersing prism

## Scope

This is a compact first-stage model: collimated ray bundle -> reflective echelle grating -> dispersive prism. It contains no collimator, imaging lenses, or detector. It is not a full spectrometer qualification.

## Local environment

- Python executable: `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`
- Installed Optiland distribution metadata: 0.6.2
- `optiland.__version__` at runtime: 0.6.1. The installed distribution metadata and module version disagree; both are recorded in `ray_summary.json`.
- Prism material data: bundled Optiland Schott N-BK7 file `work/06_environment/open_optics_validation_20261001/Lib/site-packages/optiland/database/data-nk/glass/schott/N-BK7.yml`.

## Reproduce

From the repository root, run:

```powershell
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' 'work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/run_model.py'
```

The model script uses no random sampling or random seed. It traces a deterministic circular 7-point pupil at 523, 526, and 529 nm (21 rays total), serializes the Optiland `Optic.to_dict()` representation, exports the ray path table and static 3D figure, and raises an error if the defined path-order, finite-ray, prism-clearance, or glass-dispersion checks fail.

To generate the standalone interactive page from the saved ray results, run:

```powershell
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' 'work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/make_interactive_html.py'
```

The HTML embeds Plotly JavaScript and works offline. It supports 3D drag rotation, scroll zoom, wavelength filtering, and hover readouts for wavelength, ray ID, propagation stage, and XYZ coordinates. It displays the same saved trace data and does not rerun the optical model.

## Parameter provenance

The preceding COMSOL step 1 model is read-only background: `work/01_simulation_models/comsol_echelle_prism_20261104_v1/step1_beam_grating_prism/BuildBeamGratingPrismV3.java` and `REPRODUCE.md`.

- Beam diameter 1.5 mm; wavelengths 523/526/529 nm; echelle order 68; period 20 um (50 lines/mm); blaze-plus-offset magnitude 63.43+1.50=64.93 degrees; N-BK7; approximately 2 degree prism wedge; 6 mm cross-section width; and about 5 mm base thickness were carried from that COMSOL step.
- Coordinate signs and groove orientation were adapted to Optiland's local coordinate and grating conventions: grating tilt -64.93 degrees and groove orientation 80 degrees. These are a compatible illustrative coordinate mapping, not a validated exact transformation of the COMSOL work-plane frames.
- Prism thickness is represented as 5 mm along the refracted chief ray. Two native sequential refracting surfaces with rectangular 6 x 6 mm apertures stand for the prism's optical interfaces.
- This Optiland model does not define a volume solid for the prism or simulate its side faces. The prism body drawn in the PNG is a display-only polygon; ray refraction occurs at Optiland's two native interfaces.
- The entrance beam is constructed as `RealRays` with parallel +z directions; the reflective grating is Optiland's native `surface_type='grating'` and `material='mirror'`; the N-BK7 is read from Optiland's Schott catalog file.

## Outputs

- `run_model.py`: complete model and trace generation source.
- `optiland_native_model.json`: native Optiland dictionary serialization.
- `ray_paths.csv`: all input and stage positions/directions, one row per ray and stage.
- `ray_summary.json`: runtime versions, parameters, glass indices, centroids, and explicit checks.
- `make_interactive_html.py`: generates an offline standalone Plotly viewer from the saved CSV and JSON.
- `optiland_beam_grating_prism_interactive.html`: interactive 3D page.
- `make_interactive_html.log`: HTML generation log.
- `optiland_beam_grating_prism_3d.png`: 3D layout and traced paths.
- `run_stdout.log`: captured successful run output.
- `manifest.json`: sizes and SHA-256 values for delivered code and outputs.

## Validation boundary

L1 execution and readback checks passed: 21/21 rays reached the prism exit; no non-finite rays; ray-stage order was grating then prism entrance then exit; input beam clears the prism before the grating; N-BK7 index decreases from 523 to 529 nm; and the prism adds a small orthogonal y separation. The result is a geometrical sequential ray trace, not a wave-optics model. No diffraction efficiency, staircase facet blaze efficiency, continuous spectrum, resolving power, PSF/FWHM, order overlap, or full-band acceptance has been calculated. Optiland's modeled grating is an ideal diffractive surface rather than a detailed physical staircase-facet solid.
