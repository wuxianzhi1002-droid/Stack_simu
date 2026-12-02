# COMSOL echelle and prism spectrometer: v6

## Purpose and provenance
A runnable ray-optics prototype derived from COMSOL 6.3 Application ID 76151, using a conventional one-direction echelle grating and a separate dispersive wedge prism. Original input `base_official_6p3.mph` is a hash-verified copy of the official installation's example; the unchanged solved baseline is in `../comsol_cross_grating_echelle_20261104_v1/`. COMSOL 6.3.0.290 and the Ray Optics Module were used. Source case: https://cn.comsol.com/model/cross-grating-%C3%89chelle-spectrograph-76151

## Model
`prism_candidate_v6_solved.mph` is the solved candidate, and `prism_candidate_v6.mph` is the saved model before solving. `BuildPrismV6.java` is the actual model construction and solve source. It loads the original; replaces the CrossGrating feature with a Grating feature on the original grating boundary (50 lines/mm, order `m`); sets `theta_xdp=0` to realign the baseline geometry; adds an N-BK7 Sellmeier prism from a transformed work plane and extrusion; and enables stored ray statuses. The prism section uses polygon x=[-35,-40,-41.4,-35], y=[-20,-20,20,20] mm in its work plane and 40 mm extrusion; nominal wedge is atan(1.4/40) about 2.0 degrees. The prism and camera remain part of the model geometry; the original Petzval camera and 25 mm detector remain in use. D=1.5 mm and f_col=100 mm produce the input parameter NA=0.0075. This small collimated beam is a prototype choice. Point-source, geometric ray optics, and omitted internal camera aperture stop follow the baseline example.

## Reproduction
Run from this directory; use a clean separate copy of the directory or rename the existing v6 outputs first. The Java source is fixed to save `prism_candidate_v6.mph` and `prism_candidate_v6_solved.mph`, so it will overwrite those names if executed in the current directory. Do not delete the original file.

```powershell
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolcompile.exe' 'BuildPrismV6.java'
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolbatch.exe' -np 4 -inputfile 'BuildPrismV6.class' -batchlog 'build_prism_v6.log' -batchlogout -nosave
```

No random seed is used. The study sweeps nominal wavelengths 475, 525, 575 nm, giving orders 75, 68 and 62. Each order has five wavelengths and 331 rays per wavelength. `InspectPrismV6.java` reloads the solved file and exports three plots. `MeasureSpotV6.java` reloads the solved model and evaluates the final ray status, wavelength and detector position. `plot_detector_centroids.py` reads `measure_spot_v6_stdout.log` and produces `prism_v6_centroids.png` (Python with matplotlib 3.8.4). `RunAirControlV6.java` creates a separate diagnostic model with the prism Sellmeier numerator coefficients set to zero (n=1); `CountAirV6.java` evaluates its rays. The control is not the deliverable design.

## Evidence and limits
- The v6 study log records successful geometry, mesh, all three nominal cases, and `SOLVE_SAVED`; separate readback in `inspect_prism_v6_stdout.log` found nonempty solutions and exported three plots.
- `measure_spot_v6_stdout.log` reports 331 frozen rays for each of the 15 wavelengths and zero remaining active, stuck, or lost rays. In this model the image plane is the only boundary using Freeze; this is ray-count evidence for the sampled points, not optical throughput.
- For the three central sampled wavelengths 477.007, 526.111 and 577.025 nm, frozen-ray mean global x is 61.752304, 61.766995 and 61.776336 mm, respectively. In the n=1 control these are 64.195377, 64.195170 and 64.194577 mm. Thus the glass model changes ray positions and gives a wavelength-dependent cross-direction displacement for these sampled nonadjacent orders. See `measure_spot_v6_stdout.log` and `count_air_v6_stdout.log`. The plotted line segments connect sampled points only.
- The three selected orders are not adjacent. This is not a test of separation of all adjacent orders or of continuous spectral coverage. The n=1 model is an indicative material control; it does not establish an experimental efficiency.
- No diffraction PSF, finite fiber source, pixel integration, full-band coverage, 0.020 nm FWHM, or convergence study has been validated. The spot standard deviations are geometrical ray statistics and are not spectral resolution. Do not interpret this example as the user's Zemax prescription or a manufacturable design.
- SHA-256 values for the model, code and figure are recorded in `manifest_v6.json`; all interim versions and their failure logs remain in this directory.
