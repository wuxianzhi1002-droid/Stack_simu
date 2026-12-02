# Reproduce B4a nominal camera evaluation

## Scope

This delivery reuses the frozen camera configuration, the existing 39 B4a main v2 raw arrays, and parent independent audits. It does not rerun Optiland optical tracing. The corrected summary-generation source is `finalize_b4a_v3.py`; the saved final ray arrays are `raw/*_v2.npz`. The independent q reachability input is `review/B4a_independent_q_reachability_v1.json`.

## Environment

Windows PowerShell, Python from the project environment; dependencies used by the postprocessor: NumPy, SciPy, Matplotlib. No install performed.

## Reproduce summaries

From repository root run:

```powershell
python work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/b4a/finalize_b4a_v3.py
```

This verifies all 39 v2 raw hashes against the accepted geometry audit and writes corrected per-arm summaries, sparse geometry plots, metadata, and q/order summary files. The final q/order source records are parent-audit products; no branch tracing or wavelength addition is needed.

## Verification state

Parent independent review: 39/39 main mapped raw arrays pass; 173 q branches inspected; q != -1 CCD hit count 0 on the finite pilot. Final numerical conclusions and limitations are in `B4A_NEEDS_REPAIR.md`. Values are finite-sample geometrical diagnostics, not L2 full-band convergence or L3 physical-system validation.
