# COMSOL 6.3 cross grating echelle: reproduction

## Source and environment
- Official Application ID 76151: https://cn.comsol.com/model/cross-grating-%C3%89chelle-spectrograph-76151
- Original case and ancillary geometry, parameter files, and PDF are preserved in `original/`. `source_manifest.json` records source paths, sizes and SHA-256. The MPH fileversion is `COMSOL 6.3.0.285`; the local case PDF states it was created in 6.3.
- Local executable: `D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolbatch.exe`, version 6.3.0.290. License requirement: COMSOL and RAYOPTICS. Running the case successfully confirms these features were available for this execution.
- This is the official cross-grating example, with a single grating periodic in two directions and a Petzval camera. It is not a conversion of the Zemax prescription.

## Calculation
Run from this directory in PowerShell; use fresh output names to avoid overwriting existing results:

```powershell
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolbatch.exe' -np 4 -inputfile 'original\cross_grating_echelle_spectrograph.mph' -outputfile 'cross_grating_echelle_solved_v2.mph' -batchlog 'comsol_batch_v2.log' -batchlogout -study std1
```

Actual v1 execution used the same options and input with output names `cross_grating_echelle_solved_v1.mph` and `comsol_batch_v1.log`. The official model supplies parameters and study; no random seed was supplied or changed. Nominal wavelength sweep reported by the solver: 475, 525, 575 nm. `N_lam=5` wavelengths per order, `N_hex=10` hexagonal rings, as defined in the supplied parameter file. Each nominal wavelength is not a single spectral line: five actual wavelengths are defined around that order's blaze wavelength.

## Inspect and export
The inspection code versions are retained. The initial `InspectEchelle.java` failed because COMSOL security blocked reading `user.dir`; the successful `InspectEchelleV2.java` uses relative paths. It loads the v1 result and exports three images. To avoid overwriting the delivered PNG files, run it from a fresh copy of this task directory with the v1 MPH file present:

```powershell
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolcompile.exe' 'InspectEchelleV2.java'
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolbatch.exe' -np 4 -graphics -3drend sw -inputfile 'InspectEchelleV2.class' -batchlog 'inspect_echelle_v2.log' -batchlogout -nosave
```

`AuditEchelle.java` independently reloads the saved MPH and prints study, nonempty solution, time-value and plot tags; it does not rerun the study. `audit_echelle_stdout_v1.log` contains the captured output. `result_pg1.png`, `result_pg2.png`, and `result_pg3.png` are the ray, echelle and spot plot groups exported from the solved model. The default image exports omit plot axes and legends.

## Actual checks and limits
- Batch study exited 0, completed mesh and three nominal wavelength cases, and saved the model; see `comsol_batch_v1.log`. Mesh had 6087 elements and minimum element quality 0.1423.
- A separate COMSOL process reloaded the result. Study `std1`, five nonempty stored solution objects, and plot groups `pg1` through `pg3` were observed. All three plot groups were rendered/exported. This is execution and model-readback evidence (L1), not a numerical convergence or scientific qualification (L2/L3).
- The example's 475/525/575 nm nominal cases and rays do not establish continuous 200–600 nm coverage, detector capture, diffraction PSF, 0.020 nm FWHM, or physical throughput. No mesh/refinement convergence or quantitative comparison against official plots was performed.
- Native solved MPH SHA-256: EF71A80A2B024A42AC27865496C7366E1CC65EC9B07FD3D3CC4ED034868A993A.
