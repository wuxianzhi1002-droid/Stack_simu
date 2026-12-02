# v57 direct tilted-RS CuPy migration v1

Status: code-only migration prepared; remote host was not reachable during the read-only SSH check, so no GPU smoke, semantic comparison, or production run has been launched. Existing CPU processes and checkpoints were left untouched.

## Frozen inputs

The exact source/model/table/design hashes are recorded in `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1_input_manifest.json`. The original v6 runner remains unchanged. The isolated v7 runner adds only backend dispatch and optional single-node selection; the pupil/source quadrature, geometry, OPD fit, RS summand, wavelength, detector, pixel integration, and extraction are inherited unchanged.

## Planned remote semantic-closure commands

After confirming the current host identity, GPU/driver/CUDA, persistent data disk, and billing/persistence terms, run one node on a small fixed ROI with the identical inputs and grids:

```powershell
python -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v7_backend.py 32 64 21 3 cpu 19
python -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v7_backend.py 32 64 21 3 gpu 19
```

GPU uses up to 256 query points and 8192 pupil points per tile, capped at 524288 query-pupil pairs (CPU baseline remains query tile 16); two-axis tiling changes reduction grouping only, not the direct-RS summand. Compare pixel maps, extracted profiles and FWHM; require float64/complex128 and record max absolute/relative pixel error, normalized profile error, FWHM delta, peak memory, wall time and GPU utilization. A proposed semantic gate is normalized pixel-map max-absolute error <=1e-10, profile max-relative error <=1e-9 above 1e-8 of peak, and FWHM delta <=1e-9 um; if this gate proves unattainable due to independent reduction order, quantify a stricter justified bound before any production expansion.

## Output isolation

CPU and GPU variants write to distinct `_cpu`/`_gpu` directories under `.../v57_fullcore_direct_tilted_RS_extract_v7_backend/`; they cannot overwrite v6 outputs or each other. Production is prohibited until the remote smoke and semantic closure pass and persistent-storage/cost behavior are confirmed.
