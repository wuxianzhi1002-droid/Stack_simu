# C1b post-only reproduction (resumed run)

Task: `TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / C1b_POST_ONLY`.

Run from repository root in Windows PowerShell:

```powershell
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/run_C1b_post_shared_v2.py'
```

Environment: project Python runtime at `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`, serial CPU. Runner SHA-256: `cdb662163bb6453c35d9d1b7ea280786d16351973267df408240f63cb90cfec5`. Config `dispatch/stage_C1B_post_only_v2.json` SHA-256: `c8d1fb1cb14a62f4a4444b5cfd049f67e1e9108902dda0ff9370be984025b16d`. The config binds the completed native index, parent closure review, camera frame, pupil/body/envelope kernels, validated native350 catalog, and UV121 scalar review by hash.

The runner resumed from the saved 868-case index, did not repeat native calculations or already registered maps, and completed 1445 unique mappings: 1106 newly mapped, 339 validated reused. Summary reports `native_geometry_CCD_pupil_passed=true` and no bad camera cases. Manifest v2 lists 1449 files; every listed path, size, and SHA-256 was checked after completion.

Outputs: `results/C1b_post_case_index_v1.json`, `results/C1b_post_summary_v1.json`, `results/C1b_post_manifest_v2.json`; new mapped raw files are under `raw/`. This is fixed-camera finite geometry/pupil/body postprocessing only; no spectrum-gap, PSF, linewidth, or resolution calculation was run in this stage.
