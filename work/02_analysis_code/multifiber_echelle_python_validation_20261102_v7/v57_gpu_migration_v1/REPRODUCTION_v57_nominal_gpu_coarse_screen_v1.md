# v57 nominal GPU coarse screen — reproduction

## Scope

Sequential full-core (37 equal-area nodes) pixel-integrated GPU screening at all five nominal wavelengths for fiber 5 and its active orders, plus f1–f4 at 400 nm/order 56. It does not establish W90 closure, fixed-extraction FWHM, handoff coverage, or full-band acceptance. The 201×201 ROI is known to truncate the f5/400nm/m56 response, so every row is screening evidence only.

## Code and frozen inputs

- Fiber-parametric runner: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_fiber_batch_v1.py` (SHA256 `36D7DD603781221140A167C2C8BBC81EA94F9608B4E301AE2FF78B4ED40BBF1C`). It is derived from the same-anchor v1 runner by only adding fiber selection to source-node filtering, metadata, and output naming; direct-RS, pupil, pixel, and extraction formulas are unchanged.
- Batch orchestrator: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/run_v57_nominal_gpu_coarse_screen_v1.py`; generates rows from the calibration-plan nominal schedule and checks pre-existing output directories and a 2,000,000,000-byte disk reserve before/after each row.
- Calibration plan: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_extraction_calibration_plan_v1/manifest.json`; schedule SHA is read and recorded by the runner. Operator-manifest SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1F7D2940B87AEBE95B4`.

## Batch and execution

The 13 rows are f5 at (200,110),(200,111),(300,74),(300,75),(400,55),(400,56),(500,44),(500,45),(600,37) nm/order, and f1–f4 at (400,56). All use 37 nodes, NR64×Nphi128, 201×201 ROI, 9 µm square pixels with GL3×GL3 area integration. The first GPU command is the f5/400nm/m56 row to compare against the existing CPU v2 full-core calibration response; remaining rows follow sequentially.

Remote working directory: `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project`. Environment: `/usr/bin/python3`, isolated `PYTHONPATH=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs`, CuPy GPU backend, `CUPY_CACHE_DIR=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/cupy_cache`. The batch command is recorded in the remote job manifest and logs. Outputs are distinct `f{fiber}_{wavelength}nm_m{order}_nr64_np128_p201_s3_gpu` directories; the runner refuses if one exists.

## Throughput, storage and limits

The completed p401 NR32×64 f5/400nm/m56 GPU full-core run took 307.4 s for 37 nodes and occupied 158,831,568 bytes. The existing CPU p201 NR64×128 response occupies 39,526,768 bytes. Query-pixel×pupil-point work is of similar order for p201/NR64×128, so the 13-row batch is budgeted at 307 s/row and 47.4 MB/row including 20% storage margin: about 66.6 minutes and 616 MB. Pre-run free space and every row's remaining estimate are checked, requiring at least 2.0 GB free.

The measured f5/400nm/m56 W90 proxy grows from 811.49 µm at p101 to 1629.99 µm at p201 and 3248.27 µm at p401; p401 perimeter power is about 0.997%, while p101 and p201 contain only 1.60% and 6.33% of p401's finite-map power. Pupil sampling differs for p401, so this is not an ROI-convergence proof. It is strong evidence that p201 cannot freeze W90. Follow-up must compare identical pixel grids at p201/p401/p601 (and increase ROI if needed), bound outside-window energy, adaptively refine coverage minima/order handoffs and worst FWHM, and require worst FWHM change ≤0.001 nm under refinement with independent holdouts.

## Validation status

The fiber-generalized runner passes Python syntax compilation. Full37 p401 GPU run and local hash/schema/aggregate reconstruction passed separately; node19 CPU/GPU same-anchor closure passed. The 13-row coarse screen is separately monitored and is not an acceptance run.
