# 60 degree N-BK7, 100 micrometre diameter beam

COMSOL 6.3.0.290 with Ray Optics Module; Python with NumPy and Matplotlib. Input `echelle_prism_60deg_config_v3.mph`; retains the same 60 degree prism geometry, order sweep, ray counts, and wavelengths. `RunPrism60Beam100um.java` sets release grid radius Rc to 50[um], so the collimated beam diameter is 100 um. No randomness. Input file and prior models are preserved. To avoid overwriting outputs, run in a copy or rename output paths in the code.

## Reproduction (PowerShell in this directory)
```powershell
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolcompile.exe' 'RunPrism60Beam100um.java' 'InspectPrism60Beam100um.java' 'EvaluatePrism60Beam100um.java'
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolbatch.exe' -np 4 -inputfile 'RunPrism60Beam100um.class' -batchlog 'run_prism60_beam100um.log' -batchlogout -nosave *> 'run_prism60_beam100um_stdout.log'
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolbatch.exe' -np 4 -inputfile 'InspectPrism60Beam100um.class' -batchlog 'inspect_prism60_beam100um.log' -batchlogout -nosave *> 'inspect_prism60_beam100um_stdout.log'
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolbatch.exe' -np 4 -graphics -3drend sw -inputfile 'EvaluatePrism60Beam100um.class' -batchlog 'evaluate_prism60_beam100um.log' -batchlogout -nosave *> 'evaluate_prism60_beam100um_stdout.log'
python analyze_prism60_beam100um.py
python plot_prism60_beam100um.py
```

Final model `echelle_prism_60deg_beam100um_visual.mph`; raw ray lines in `evaluate_prism60_beam100um_stdout.log`, projected coordinates in `prism60_beam100um_plane_rays.csv`, statistics in `prism60_beam100um_plane_summary.json`, figure `prism60_beam100um_virtual_plane.png`. Three orders 67/68/69 are separate parametric runs, sampled center wavelength and center +/- 1 nm, 91 rays per wavelength. Plane is mathematical, normal to order-68 central chief ray at final stored position, and not a detector. Coordinates use geometrical ray extrapolation. Three center wavelengths have chief cross coordinates +72.5345, 0, -73.5726 um. Corresponding sampled cross spans are 124.64, 124.57 and 124.49 um; projected intervals overlap by 52.07 and 50.96 um, respectively. This is cross-axis overlap, not a calculated intensity crosstalk.

COMSOL completed; 819 ray records were finite. L1 execution only. Diffraction, beam divergence and propagation from a physical source, finite grating footprint, intensity distribution, PSF, spectral resolving power, full-band performance, and convergence have not been established. Do not interpret these geometrical footprints as resolved spectral images. Previous v3 model limitations regarding surface-intersection auditing persist.
