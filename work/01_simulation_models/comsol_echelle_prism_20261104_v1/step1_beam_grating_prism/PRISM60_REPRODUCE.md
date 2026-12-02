# 60-degree N-BK7 prism, three-order comparison (v3)

COMSOL 6.3.0.290, Ray Optics Module, Windows. Input `echelle_prism_three_orders_config_v1.mph`, derived from the original three-order model. The v3 Python/Java scripts in this folder are the actual scripts used; they use no randomness. Work in a copied directory or adjust output names before repeating to avoid overwriting existing results.

## Reproduction (PowerShell, this directory)

```powershell
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolcompile.exe' 'RunPrism60V3.java' 'InspectPrism60V3.java' 'EvaluatePrism60V3.java'
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolbatch.exe' -np 4 -inputfile 'RunPrism60V3.class' -batchlog 'run_prism60_v3.log' -batchlogout -nosave *> 'run_prism60_v3_stdout.log'
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolbatch.exe' -np 4 -inputfile 'InspectPrism60V3.class' -batchlog 'inspect_prism60_v3.log' -batchlogout -nosave *> 'inspect_prism60_v3_stdout.log'
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolbatch.exe' -np 4 -graphics -3drend sw -inputfile 'EvaluatePrism60V3.class' -batchlog 'evaluate_prism60_v3.log' -batchlogout -nosave *> 'evaluate_prism60_v3_stdout.log'
python analyze_prism60_v3.py
python plot_prism60_v3.py
```
Python requires NumPy and Matplotlib. Prism polygon coordinates are in RunPrism60V3.java in mm; slopes approximate a 60 degree apex. Sellmeier N-BK7 coefficients and remaining grating/source settings are inherited from the input. Orders 67,68,69 are separate parametric studies, each with 91 rays for each of three wavelengths: 526*68/m and +/-1 nm. Output `echelle_prism_60deg_visual_v3.mph` includes plot pg_three and dataset ray_three. `prism60_plane_rays_v3.csv`, `prism60_plane_summary_v3.json` and `prism60_virtual_plane_v3.png` are computed from the last and sixth-last stored ray positions on a plane normal to the order 68 chief ray. This virtual plane is not a physical detector and differs in position and orientation from the old comparison plane.

## Result and limits
COMSOL solve finished and all 819 trajectory records are finite. For center wavelengths, chief cross coordinates are +0.0725345, 0, -0.0735726 mm; neighboring gaps 72.53 and 73.57 micrometers. Individual 91-ray sampled beam spans at center are about 1.87 mm, so the sampled beams overlap strongly. The 2-degree model had 1.65 and 1.67 micrometer chief gaps on its own differently oriented reference plane. The change is indicative, not a controlled common-plane magnification factor. A 91-ray grid, three wavelengths/order and no aperture-event or propagation convergence proof do not constitute full coverage, efficiency, resolution or independent scientific validation; no detector or imaging lens is present. Chief-ray plots have exaggerated vertical scale.

Iteration v1 clips/deflects a subset of rays; v2 prism intercepts incoming beam before the grating. They are retained as diagnostic attempts and are not valid comparison models. The v3 beam footprints no longer show the v1 large-coordinate outliers, and central rays follow the intended deflection; exhaustive surface-intersection checks are not yet available.
