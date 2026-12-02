# Reproduction: v57 fiber1 pilot completed-wavelength coverage audit v1

- Script: `audit_v57_f1pilot_completed_wavelength_coverage_v1.py`
- Runtime: project Python 3; standard library only.
- Inputs: v4 pilot checkpoint, append-only order JSONL, frozen task manifest, and v60 source-node area weights.
- Example: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1pilot_completed_wavelength_coverage_v1.py --max-tasks 2000 --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/completed_wavelength_coverage_002000_v1.json`
- Method: group only rows carrying `assigned_schedule_order`; aggregate only a wavelength if all manifest-assigned orders for that wavelength are present. For each of 37 core nodes, union 16 detector-hit direction masks over assigned orders, then area-weight the hit fraction. Also retain minimum detector-array edge margin and state counts. Captured prefix hash is rechecked after reading; checkpoint must confirm the captured task count before and after; manifest bytes must remain unchanged.
- Scope: finite discrete geometry for fiber 1, not continuous-band proof, physical order efficiency, obscuration, diffraction, extraction, or resolution qualification.
