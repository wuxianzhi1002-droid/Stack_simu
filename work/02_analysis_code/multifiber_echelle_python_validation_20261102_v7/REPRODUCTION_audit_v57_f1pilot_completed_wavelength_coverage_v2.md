# Reproduction: v57 fiber1 pilot assigned-order coverage audit v2

- Script: `audit_v57_f1pilot_completed_wavelength_coverage_v2.py`
- Runtime: project Python 3; standard library only.
- Inputs: v4 pilot checkpoint, append-only order JSONL, frozen task manifest, and v60 source-node area weights.
- Example: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1pilot_completed_wavelength_coverage_v2.py --max-tasks 2000 --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/completed_wavelength_coverage_002000_v2.json`
- Method: only aggregate wavelength groups with every manifest-assigned schedule order present. Report both the union over assigned orders and each assigned order's own 37-node area-weighted hit fraction over 16 NA directions. Report minimum active-array edge margin per order and in the union group. Prefix and manifest integrity are checked before and after.
- Interpretation: the union indicates whether each sampled source/NA direction can reach at least one assigned order. Per-order coverage is separately retained because union coverage can hide an assigned order falling partly outside the array. Neither metric models order efficiency, mechanical obstruction, coherent/diffractive response, continuous domain bounds, extraction, or FWHM.
- Scope: fiber 1, finite 1 nm samples and discrete source/NA grid only.
