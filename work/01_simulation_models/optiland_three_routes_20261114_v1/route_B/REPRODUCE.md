# Route B reproduction

Task `TASK_OPTILAND_THREE_ROUTES_20261114_01_B`. Use `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`; keep numerical thread pools at one.

The native full sweep already exists at `checkpoints/full_run_wide_v2.json`: 88 orders, 17 nodes/order, 12,503,040 histories, 381.86 s. It used `run_routeB_native_v3.py` and frozen mother source scene/hash. Do not rerun unless inputs change.

Corrected obstruction audit: `global_path_audit_v2.py`; readback checker: `verify_global_path_audit_v3.py`. Their completed outputs are `results/global_path_audit_summary_v2.json`, `results/global_path_audit_verification_v3.json`, and `results/surface_power_global_audit_v2.csv`.

Fold pilots executed with `run_routeB_fold_screen_v2.py` using `--fold-axis ai`, `ci`, `minus_ci`, and fixed `--fold-distance 100 --red-shift 100 --roll-red 0`; each is a 12-condition native pilot, not full acceptance. Final table/figures/report are deterministic postprocessing of saved raw/audit data.

Read `results/ROUTE_B_FINAL_REPORT_v1.md`. This is L1 execution plus bounded geometric L2 checks; no L3 pass. Coatings, PSF/resolution, complete mechanical dimensions and viable full-band alternate layout remain unverified.
