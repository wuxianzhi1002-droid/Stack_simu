# Independent Python vector model v4

Task: `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`.

## Purpose and scope

This read-only component checker independently re-computes reflective grating directions and isotropic prism refraction from saved native Zemax evidence. It compares all six v6 grating tests, all three v9 prism wavelengths, and the five channel-center rays for 400 nm/order 56 from v40 through the grating and three prism pairs.

The v40 incidence directions and surface normals come from its saved native ray report and surface table; therefore the five-channel case is a component-level equation check, not an independent source-to-detector ray trace. The v71 source-node table is audited for 181 area weights, but not propagated. Current finite-source NPZ files do not preserve the required per-surface ray states for independent re-tracing.

No OpticStudio connection, launch, stop, or model write occurs. No package is installed. This version does not calculate complete-core PSFs, pixel-integrated LSFs, fullband coverage or the 0.020 nm requirement.

## Environment and dependencies

- Windows, PowerShell
- Existing interpreter: `D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe`
- Python 3.11 environment; NumPy already installed. No Optiland, POPPY, HCIPy or PROPER installation detected.
- Only Python standard library and NumPy are used.

## Reproduction

From the repository root:

```powershell
& 'D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe' 'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v4/independent_vector_model.py'
```

Inputs are frozen by SHA-256 in `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v4/python_vector_validation.json`:

- v6 native grating directions
- v9 native prism checkpoint and local material record
- v40 native center-ray report and physical surface table
- v71 continuation (read-only source area-node audit)

The script writes the result JSON and delivery manifest to the corresponding v4 results directory. No random samples are used.

## Validation status

- Equation comparison: actual values recorded per case; pass threshold is 1e-7 rad for direction comparisons.
- Scientific status: component-level numerical cross-check only. No end-to-end model equivalence or instrument qualification claimed.
- Outstanding: independent pre-grating relay trace for the complete core, physical prism-body/aperture propagation, wavefront generation, PSF propagation, 9 um pixel-area integration and extracted LSF.


The actual v20 chief-ray segment directions are reconstructed from successive saved intersection points, rather than interpreting the stored per-surface direction-cosine fields. This keeps the component comparison independent of that unresolved field convention.
