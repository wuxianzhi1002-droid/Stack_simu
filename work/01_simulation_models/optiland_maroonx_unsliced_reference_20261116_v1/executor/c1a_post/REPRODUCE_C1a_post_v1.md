# C1a post-only reproduction

Task: `TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / C1a_POST`.

Run from repository root in Windows PowerShell:

```powershell
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/run_C1a_post_shared_v1.py'
```

The approved runner SHA-256 is `322fae952395ca07498fcd49d80ff0cd9455b3313ad916c701a0c907b3672233`. It reads `dispatch/stage_C1A_post_only_v1.json`, which binds the C1a native index v3, parent native audit v2, camera frame, and shared plane/pupil/envelope kernel hashes. Python environment is `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`; serial CPU run, no GPU/remote execution.

Output is isolated to `executor/c1a_post/`. This run mapped all 255 frozen coarse native targets (3 wavelengths per arm/order). It produced 255 mapped raw files, no bad camera cases, and passed the native geometry/CCD/pupil checks recorded by the runner. Coarse hull lower gap is 1.1514903 px; one pair remains uncertified because its lower bound is below 2 px while its closest saved native pair is 11.0497825 px. Actual saved native point-pair counterexamples below 2 px: 0. This is a 3-node coarse screen only, not a continuous/full17 or PSF/resolution qualification.

Results: `results/C1a_post_summary_v1.json`, `results/C1a_coarse3_envelope_metrics_v1.json`, `results/C1a_post_case_index_v1.json`, `results/C1a_post_manifest_v1.json`. The manifest contains 260 entries; all listed sizes and SHA-256 hashes were independently checked against files after execution.
