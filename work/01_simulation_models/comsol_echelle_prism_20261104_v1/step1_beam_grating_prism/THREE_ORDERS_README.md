# Three adjacent orders — beam, echelle, prism

## Model and scope
`echelle_prism_three_orders_visual_v1.mph` derives directly from `beam_echelle_prism_step1_zh.mph`. It retains the same 1.5 mm collimated input beam, one regular echelle grating, one N-BK7 prism and no lens or detector. Only order and source wavelength settings and an additional plot/data set were added. Three separate parametric calculations represent orders 67, 68 and 69, not simultaneous diffraction-order branching. The model result plot is `Three echelle orders after prism` and contains three ray-trajectory features.

Nominal center wavelength is `526[nm]*68/echelle_order`: 533.850746, 526.000000 and 518.376812 nm, respectively; each order also includes nominal center minus and plus 1 nm. Each wavelength has 91 primary geometrical rays. No random seed. The three wavelength points per order are not a full free spectral range.

## Reproduction
COMSOL 6.3.0.290 with Ray Optics Module; run each command from this directory. Work in a new copied directory or change output filenames in the source to avoid overwriting existing artifacts.

```powershell
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolcompile.exe' 'RunThreeOrdersV1.java'
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolbatch.exe' -np 4 -inputfile 'RunThreeOrdersV1.class' -batchlog 'run_three_orders_v1.log' -batchlogout -nosave
```

`InspectThreeOrdersV2.java` adds ray dataset `ray_three` for parametric solution `sol2`; `EvaluateThreeOrdersV1.java` extracts coordinates and saves the final visual model and COMSOL 3D plot. Capture standard output to `evaluate_three_orders_v1_stdout.log` using PowerShell Tee-Object. Run `python analyze_three_orders_v1.py`, then `python plot_three_orders_v1.py` (NumPy and Matplotlib 3.8.4); the first produces ray CSV and JSON summary and the second the virtual-plane figure. `RunThreeOrdersControl.java`, `EvaluateThreeOrdersControl.java`, and `compare_three_orders_control.py` perform an n=1 material diagnostic; this control changes both solid material selections, including the grating substrate, whose active face remains a reflective grating. It is only a diagnostic, not the delivered optical design.

## Verification and results
`run_three_orders_v1.log` records all three order values, and the separately reloaded final visual model records nonempty solution `sol2` and plot features r1/r2/r3 for outer sweep indices 1/2/3; see `audit_three_orders_final_v2_stdout.log`. 819 finite rays are projected onto a common mathematical plane normal to the m=68 central chief ray at the final stored time. This is a postprocessing plane, not a physical detector. The projection uses each ray's final direction from the last two output positions; CSV/JSON retain all coordinates and plane basis.

For the three center wavelengths, center-ray cross coordinates are approximately +1.65145, 0, and -1.67397 micrometers for m=67,68,69. Neighbor separations are about 1.65 and 1.67 micrometers. The geometrical beam cross-coordinate standard deviation is about 0.5084 mm per center wavelength and the full sampled span about 1.87 mm, so the three complete unfocused beams strongly overlap at that plane. The n=1 control gives center-ray neighbor differences of approximately 0.000152 and 0.000155 micrometers on the same plane; the test supports a material-dispersion origin for the glass-case differences under these settings.

The right panel of `three_orders_virtual_plane_v1.png` shows only chief rays and expands the vertical scale from mm to micrometers; lines connect three discrete samples. The left panel displays all traced rays on an equal-scale plane. This is not a measured or simulated focused spectral image. Adjacent-order extraction, PSF, finite fiber, detector, spectral resolution, throughput, full spectral range and numerical convergence remain unvalidated.

File hashes: `three_orders_manifest_v1.json`.
