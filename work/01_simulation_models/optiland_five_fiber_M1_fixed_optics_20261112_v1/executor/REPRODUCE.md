# REPRODUCE

## Runtime

Windows, PowerShell, repository root `D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu`. Python executable: `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`; package versions are recorded in `environment_versions.json`. Native tracing is sequential with `threadpool_limits(4)`. No remote service or dependency installation was used.

## Frozen inputs

The executor reads only `dispatch/baseline_M1_fixed_v1.json` and `dispatch/frozen_inputs_v1.json`. It checks each frozen source input size and SHA-256 before tracing. Do not substitute the M0.1 or two-prism candidate model. The original optics geometry is unchanged.

## Safe full rerun

Each run writes files under the directory containing the runner. To preserve this delivered result, place a copy of the executor scripts in a **new sibling task output directory at the same directory depth**, leaving its `raw/` empty; then from repository root run:

```powershell
& "work/06_environment/open_optics_validation_20261001/Scripts/python.exe" "<new-task>\executor\run_m1_native_v1.py" --all
& "work/06_environment/open_optics_validation_20261001/Scripts/python.exe" "<new-task>\executor\run_m1_native_v1.py" --all --virtual
& "work/06_environment/open_optics_validation_20261001/Scripts/python.exe" "<new-task>\executor\run_m1_boundary_guards_v1.py"
& "work/06_environment/open_optics_validation_20261001/Scripts/python.exe" "<new-task>\executor\run_m1_local96_v1.py"
& "work/06_environment/open_optics_validation_20261001/Scripts/python.exe" "<new-task>\executor\run_m1_local32_exact_support_v1.py"
```

The runner's first m44 one-node formal/virtual trial was initially written to the same per-order filename later used by the complete sweep. The trial raw was replaced by the complete m44 file. It was re-run and preserved separately as `raw/M1_pilot_m044_node00_{formal,virtual}_v1.npz`; both original and preservation-rerun histories are included in counts. For new runs, `--pilot-node 0` must be directed to an empty isolated output directory.

## Post-processing

After native outputs exist, use these scripts in order: `analyze_m1_results_v4.py`, `summarize_m1_boundary_guards_v1.py`, `summarize_M0p1_all_fiber_union_v1.py`, `summarize_m1_local96_v3.py`, `finalize_m1_report_v1.py`, and `assemble_m1_final_tables_v1.py`. The first three analyzer drafts (v1-v3) and their logs are retained as failed/incomplete analysis attempts; only v4 and later result tables are authoritative.

## Input/output and validation

- Native formal raw: one file/order, 17 wavelengths × 7,680 rays × 6 surfaces. Every ray retains fiber/core/pupil IDs, source, per-surface position/direction/weight, CCD UV/pixel and inside mask.
- Virtual raw: identical source grid and coordinates with finite apertures disabled; it is only an aperture-demand diagnostic.
- All-order boundary guard is zero-power and saved separately. Local 96×96 interiors have per-fiber weights summing to one; joint edge guards are zero-power.
- Main results: `results_size_demand_final_v1.csv`, `results_band_integrated_power_v1.csv`, `results_per_surface_power_v4.csv`, `results_ccd_blocking_v4.csv`, `results_local96_union_v2.csv`, and `FINAL_REPORT.md`.
- No PSF, scientific CCD rendering, spectral extraction, or resolution validation was executed.


## Final archive manifest

The latest integrity list is `manifest_M1_v4.json` with sidecar `manifest_M1_v4.sha256`; it supersedes v3 for archive integrity only. v3 is preserved and its single stale generation-log hash is documented in `DELIVERY_AUDIT_ADDENDUM_v2.md`. To independently check the final archive without rerunning optics, execute `python executor/verify_manifest_v4.py` from the repository root.
