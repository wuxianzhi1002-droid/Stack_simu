# C1b native batch failure checkpoint

Task: `TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / C1b_NATIVE`.

Command used from repository root:

```powershell
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/run_C1b_full17_native_v1.py'
```

Frozen runner SHA-256: `6d0e226ae7c644f5b5d42449a8a5db9012f580baa1759a77c67a3f855b47d35a`; frozen configuration SHA-256: `d7fe438e0337b7275b47d1a1b3b9ca16904c51996122384a024ce6885ac7751b`. Windows Python environment: `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`, serial CPU.

The runner stopped with `PermissionError: [WinError 5]` while replacing `executor/c1b_full17/results/C1b_case_index_v1.json.partial` with the case index. The last completed target was `C1_blue_m113_n05`. The current index/checkpoint contain 737/1445 cases (607 new, 130 reused). The last B2 and B3 raw files exist and their hashes match the final B2/B3 completion records in `logs/C1b_component_execution_history_v1.jsonl`. No runner process remains.

No restart or repair was attempted. Preserve all files and wait for an independently saved runner revision before resuming.
