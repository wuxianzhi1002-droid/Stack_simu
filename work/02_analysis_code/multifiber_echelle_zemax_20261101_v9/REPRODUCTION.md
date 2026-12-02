# v9 source-coordinate repair

TASK_ID `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`; REPORT_ID `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`.

Run from repository root with `D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe work/02_analysis_code/multifiber_echelle_zemax_20261101_v9/run_p0_native.py`. All inputs are in local `config_p0.json`. Native program depends on the preserved local v8 `native_common.py` and `run_p0_native.py`; their SHA256 is checked before any launch. This is a deliberate versioned dependency, not a copy of untracked remote code. The new code changes only the GetGlobalMatrix reference normalization; v8 source, results, and its unsuccessful tests remain intact.

`run_p0_native.py`: entry/identity namespace and reference-frame repair; `config_p0.json`: complete test input; this README: reproduction, dependency and validation boundary. Dependencies numpy, pythonnet in existing POP_V2; OpticStudio 2024 R1 native API. Models/results use matching v9 directories. Native report refuses overwrite. Deterministic quadrature, no random seed. Current qualification follows actual report, not process exit status.
