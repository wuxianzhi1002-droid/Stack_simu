# Reproduce the metadata-only review repair

Run from the repository root on a clean copy of the preserved original stage-1 archive. These commands do not run optical surfaces.

```powershell
$py = 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe'
& $py 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/create_source_index_v2.py' *> 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/source_index_v2_creation.log'
& $py 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/create_source_index_v3.py' *> 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/source_index_v3_creation.log'
& $py 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/finalize_review_docs.py'
& $py 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/finalize_source_index_v3_manifest.py'
```

The v2 script validates the recorded original-manifest and parent-NPZ hashes. V3 reads the v2 index and reconstructs the exact central wavelength table from frozen float64 order intervals; direct-file wavelengths are copied from their preserved float64 scalar. V3 records `fiber_id_local=1` and `array_fiber_id=3` for the central core. Each parent NPZ remains unchanged.

The source check rebuilds only the direction-cosine initializer and compares it row-by-row to preserved `source_lmn`. It does not call any optical surface trace. Do not run stage-1 or downstream simulation scripts for this correction.
