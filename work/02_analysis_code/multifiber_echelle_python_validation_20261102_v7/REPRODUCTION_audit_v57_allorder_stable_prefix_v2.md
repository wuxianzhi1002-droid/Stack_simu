# Reproduction — immutable all-order prefix snapshot audit v2

V1 required the entire live JSONL file size to remain unchanged during a slow full-file copy. The append-only scan can advance during that copy, so v2 instead captures a fixed byte prefix, drops only an incomplete final JSONL record if the captured boundary landed during an append, and verifies the same prefix hash against the source after copying. It also requires a byte-stable checkpoint snapshot. Later appends beyond the captured prefix do not invalidate the frozen copy.

## Command

From repository root in the project Python environment:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_stable_prefix_v2.py
```

The script writes `stable_prefix_snapshot_v2_<timestamp>/attempt_XX/` under the all-order result directory, containing JSONL, checkpoint, snapshot manifest, and coverage audit. It retries up to ten times and preserves unstable attempts.

## Scope and environment

Python 3.11; standard library and NumPy; no random seed. Coverage summaries include only complete fiber/wavelength pairs with all m37–m111 rows, using the V60 source weights and 16 direction masks. A stable prefix is not a completed scan or a continuous wavelength/NA guarantee, and does not include physical solids, efficiency, diffraction, or extracted LSF.
