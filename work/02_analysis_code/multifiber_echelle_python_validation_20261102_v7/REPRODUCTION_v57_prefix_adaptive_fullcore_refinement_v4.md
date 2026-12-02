# Reproduction: v57 stable-prefix adaptive full-core geometry refinement v4

## Purpose and limits
This is a finite-grid geometry refinement of the immutable stable prefix for fibers 1–3. It imports one completed, validated v3 group to avoid rerunning it, then traces the remaining selected groups. It reports array-mask/edge geometry only. It does not establish continuous wavelength/NA coverage, physical order efficiencies, diffraction, solid-body obstruction, fixed extraction, or FWHM. Fibers 4–5 and the full 200–600 nm band remain outstanding.

## Frozen inputs and lineage
- Stable prefix snapshot: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T150402/attempt_02/`. Snapshot audit SHA256 `E442A67B1046FF258423EEC7448F4F0234102E7C88D40BBF917487889D49A552`; `order_samples.jsonl` SHA256 `7DF8C5E30DAB5DE84D2BE17275479E044F314BC075391E1A375CB7EE361B994B`.
- Selection schedule: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_lsf_candidate_schedule_20261103.json`, SHA256 `C2AC8D7A91204F66690E14E74CAEEF4EAB5F9DDE918F09D6812ECA460E797238`.
- The selected pilot has 78 groups (f1=21, f2=21, f3=36); 37 source-core nodes per group. Child interior, rho=1 boundary, independent interior/boundary holdout, and legacy 16-angle layers are reported separately.
- Imported v3 row key is `[fiber=1, wavelength_nm=215.5, order=101]`. The v4 runner verifies exact selected task key, roles and provenance, equal non-runner scientific input hashes, 37/37 ordered node records, and complete angular counts; it copies the original row bytes and records `imported_group_lineage.json`. Source-row runner SHA256 `D241EB27717ED4B46EBF3345D577F8EDEF25C2A3F3A536B9B7B1D524A4D14320` differs intentionally from v4 execution runner SHA256 `7D58A8F665E307356A181EF632AA8ADDD9E5AF386FF95E8733DF6EEA4FC26D4C`.
- The imported m101 row is a neighboring-order handoff sensitivity, not the schedule's assigned m102 optical-reception result. Its all-outside mask is consistent with the all-order 2 nm screen at f1/216 nm/m101 (37 nodes × 16 angles all `0000`). The legacy `min_edge_margin_px` field is invalid and not used; v4 recomputes margin from detector XY in mm.

## Environment and commands
Use repository Python with NumPy and local `wavefront_huygens_pilot.py`; no dependency installation. From repository root:

```powershell
python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_v4.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_v4.py --prepare-only
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_v4.py --run --max-groups 3
```

The actual shard was launched BelowNormal, PID 16340, output directory `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_f1_f3_v4/`. It has imported one verified parent row and continues from the next missing task. `groups.jsonl` and `checkpoint.json` are persisted after each completed group. Re-run the same command only after verifying the process has exited.

## Verification state at launch
- `py_compile` passed; `--prepare-only` passed and produced a 78-group selection manifest (SHA256 `02B563D75A252415705023D7BB870CBACE473F0A55BD82F88E90438DA0E2B45B`).
- Imported lineage sidecar SHA256 `25769CB6729FE201D75A36D91537D1B0CF2CDAD7C51825295DEB04D1FF2F4868` (verify against the file; source group-row SHA is stored in the sidecar).
- At the first live check, checkpoint showed 1/78 groups (the imported v3 row); PID 16340 was active BelowNormal and was computing the next group. This is L1 execution progress, not a completed numerical-convergence or scientific-validation result.
- Stable-prefix coverage finite screen then covered complete fiber–wavelength pairs f1=201, f2=201, f3=67, with finite sampled all-order union fraction 1.0. This is geometry-only and does not imply optical reception.
