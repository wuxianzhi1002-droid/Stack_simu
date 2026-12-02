# C1b post-only failure checkpoint

Task: `TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / C1b_POST_ONLY`. The authorized command was:

```powershell
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/run_C1b_post_shared_v1.py'
```

Runner SHA-256: `f903445435f781d40f8cb671e393145857786ef1934ba77f76d23b05a2a0c23f`; config: `dispatch/stage_C1B_post_only_v1.json`, native index hash bound by that configuration. The serial CPU process stopped with `KeyError: 'native_raw_sha256'` while validating the first reused UV121 camera-mapped NPZ (`C1_blue_m121_n01`). The older mapped schema retains ray/source labels and camera plane data but does not include that later field. No raw, configuration, camera, or physics input was modified.

Partial post index: `results/C1b_post_case_index_v1.json`, 868/1445 targets (714 new mapped, 154 reused). Last indexed target: `C1_blue_m121_n00`. The next target at failure was the existing reuse `C1_blue_m121_n01`; its mapped file is present under `executor/c1a_uv121/raw/`. Resume only from a parent-saved compatibility runner; do not rerun native or overwrite existing mappings.
