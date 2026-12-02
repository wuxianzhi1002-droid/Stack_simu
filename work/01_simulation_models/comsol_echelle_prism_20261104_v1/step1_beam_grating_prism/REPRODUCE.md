# Step 1: beam, echelle grating, prism

## Model
`beam_echelle_prism_step1_zh.mph` is the solved visual model with Chinese labels. Its geometry contains two optical solids: a grating substrate and a separately defined N-BK7 prism. Other work-plane nodes position those solids; there are no collimating/camera lenses or detector. A ReleaseGrid physics node provides the collimated input beam. The echelle uses the ordinary `Grating` feature `grat1`; there is no `CrossGrating` physics node. The earlier parent v6 model retained names from the official cross-grating geometry; the physics feature and geometry label were different things.

## Parameters
Collimated circular beam: 1.5 mm diameter; source at (0,0,150) mm, direction +z; three wavelengths 523, 526, 529 nm; 91 rays per wavelength, 273 total. Reflective grating: 50 lines/mm, order 68, 50 x 25 mm substrate face; nominal blaze 63.43 deg, with geometry angles inherited from the original example. Prism: Schott N-BK7 Sellmeier coefficients, wedge approximately atan(0.21/6)=2.00 deg, 40 mm extrusion. It is an illustrative choice, not an optimized instrument design. The same N-BK7 material is assigned to both prism and grating substrate; grating front face is reflective. Ambient air uses the baseline Edlen model.

## Reproduction
COMSOL 6.3.0.290, Ray Optics Module. From this directory, in a fresh copy or after assigning new filenames in the source to preserve existing files:

```powershell
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolcompile.exe' 'BuildBeamGratingPrismV3.java'
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolbatch.exe' -np 4 -inputfile 'BuildBeamGratingPrismV3.class' -batchlog 'build_v3.log' -batchlogout -nosave
```

The source saves `beam_echelle_prism_v3.mph` and `beam_echelle_prism_v3_solved.mph`. It embeds the geometry construction copied and adapted from the parent's COMSOL 6.3 source export, and needs no other source files. `InspectStep1V3.java` reloads the solved model, adds a geometry surface to the ray plot, exports `beam_echelle_prism_v3.png`, and saves `beam_echelle_prism_v3_visual.mph`. `LabelStep1Chinese.java` creates the delivered Chinese-label MPH. Run with `comsolcompile.exe` then `comsolbatch.exe -graphics -3drend sw` for inspection, and without `-graphics` for labeling. No random seed is used.

## Evidence and limitations
- `build_v3_stdout.log` shows geometry, selected grating edge, mesh, study and save; COMSOL 6.3 solved successfully. `audit_zh_stdout.log` shows geometry/physics tags and nonempty solution after reopening the Chinese-label file. `inspect_v3_stdout.log` confirms 273 ray trajectories for 41 time samples.
- An independent diagnostic changes Sellmeier numerator coefficients to zero (n=1) for the two solid domains, and repeats the solve: `RunControlV3.java`, `CompareControlV3.java`, `compare_control_v3_stdout.log`. Maximum ray-position differences between the glass and n=1 calculations are zero to 9 decimal places through study nominal path length 80 mm and become 1.0657 mm at 85 mm. The traced central ray meets the grating near nominal path 50 mm. These checks support the intended ordering and show that the prism affects the post-grating rays, for the sampled input conditions.
- Earlier step1 V1/V2 geometries let incident rays pass the prism before reaching the grating, shown by `compare_control_v2_stdout.log`; they are retained for audit and are not the final model. The prior parent v6 demonstrated image-plane receipt but did not establish this ordering; its numerical spot results do not validate this step1 configuration.
- This is geometrical ray tracing with three discrete wavelengths in a single diffraction order. It does not determine spectral resolving power, diffraction PSF, continuous bandwidth, adjacent-order separation, throughput or detector capture. No convergence study was performed.
- File sizes and SHA-256 are in `manifest_step1.json`.

## Prism direction diagnostic, 2026-11-05

`AnalyzePrismDirections.java` reads the v3 glass and n=1 control models and evaluates center rays at nominal path steps 60–75 mm (after grating, before prism) and 125–175 mm (after prism). `analyze_prism_directions_stdout.log` retains normalized direction vectors. Compile with COMSOL 6.3 `comsolcompile.exe AnalyzePrismDirections.java` and run `comsolbatch.exe -inputfile AnalyzePrismDirections.class -batchlogout -nosave` in this directory; input models are the v3 solved model and v3 n=1 control. Results show global y direction unchanged by the prism to printed precision, while the global x/z direction changes. The prism deflection angle is about 1.04 degrees and wavelength-dependent differences across 523–529 nm are small; the total deflection is not itself cross-dispersion. The global y axis is predominantly the echelle main dispersion direction in this setup. This check does not validate adjacent order separation.
