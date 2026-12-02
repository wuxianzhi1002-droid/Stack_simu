# Reproduce B3a native pilot

Run from repository root in PowerShell:

```powershell
& "work/06_environment/open_optics_validation_20261001/Scripts/python.exe" -B -X utf8 "work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/b3/run_b3a_native_frozen_v2.py"
```

Environment: project Python 3.12, Optiland 0.6.2, NumPy/SciPy already installed; no install or remote host used. Sequential execution, deterministic geometric inputs.

Frozen inputs: `dispatch/stage_B3_fixed_routing_candidate_v1.json`; `executor/caf2_source_reference.json`; `executor/b2/case_list_v1.json`; nearest existing B2 raw cases `fsr_m90_hi` and `fsr_m55_hi` under `executor/b2/results/`. Their hashes are in `input_manifest_v1.json`. The runner starts from each B2 `positions[:,-1,:]`, `directions[:,-1,:]`, `valid[:,-1]` and does not re-trace upstream.

Outputs: four q=-1/q=0 native bundles in `raw/`, summaries/checkpoint in `results/` and `checkpoints/`, fixed geometry in `models/`. Each bundle stores all 23,445 ray identities, weights, upstream p/d, splitter/grism p/d, validity, local aperture coordinates, reasons and body audit values. No CCD or detector stage.

This run is only B3a: two finite pilot cases and one selected plus q=0 control per arm. Physical splitter efficiency remains unknown. Native phase efficiency 1.0 is only branch bookkeeping. The parent independent audit is in `review/B3a_formal_native_raw_audit_v1.json`; it is separate from the executor and reports passed for the four formal/control raw bundles.
