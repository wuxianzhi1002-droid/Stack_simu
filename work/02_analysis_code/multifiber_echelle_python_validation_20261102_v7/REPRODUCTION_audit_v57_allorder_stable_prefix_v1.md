# Reproduction — stable all-order prefix snapshot audit v1

This utility copies the current append-only all-order JSONL and its checkpoint into a new immutable snapshot directory. It accepts a snapshot only when source sizes and modification timestamps remain unchanged throughout both copies and the checkpoint bytes remain identical. It then aggregates only complete fiber/wavelength cells containing all 75 orders, unions accepted-direction masks across orders, and computes the area-weighted sampled direction fraction.

## Command

From the repository root using the project Python environment:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_stable_prefix_v1.py
```

The script creates `stable_prefix_snapshot_<timestamp>/attempt_XX/` under the all-order result directory with immutable JSONL/checkpoint copies, a manifest, and coverage audit. It retries up to ten times; unstable copies remain preserved and are never treated as evidence.

## Environment and limits

- Python 3.11; standard library and NumPy.
- Source nodes are loaded from the v60 `source_node_table.json`; all source weights are checked to sum to one for each fiber.
- No random seed. The snapshot hashes its copied checkpoint and data file and reports whether the checkpoint's rolling row hash matches the frozen rows.
- Stable snapshot status only means no source changes were observed during copying. It does not mean the parent scan is complete, nor provide continuous wavelength/angle bounds, physical solids, order efficiency, diffraction, or resolution evidence.
