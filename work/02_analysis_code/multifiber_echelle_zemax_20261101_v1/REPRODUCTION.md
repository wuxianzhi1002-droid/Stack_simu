# Multifiber Echelle Zemax P0 reproduction record

Task: `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`; report: `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`.

All assumptions used are in `config_p0.json`. They are design inputs, not an optimized or vendor-verified prescription. The P0 API probe only creates and closes its own blank OpticStudio API application after refusing to run if an existing OpticStudio/Zemax process is present.

Expected local interpreter is the already-installed POP_V2 Python environment with pythonnet; no package installation is part of this task. Before each API run, inspect processes and do not interrupt any existing GUI or API owner.

```powershell
& 'D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v1/p0_api_probe.py'
```

After the no-trace probe, the P0 native grating/prism and five-field relay tests must be separate scripts/configurations, preserved before execution. Compare native ray directions with the vector grating/Snell equations and record exact catalog material identities. A failed or unavailable surface/API feature is a recorded P0 limitation, not permission to replace it by a hand-drawn ray or ideal image model.

No cloud, SSH, GPU, software installation, webpage/ILS changes, or modifications to unrelated processes are in scope. Paths, environment, command output, logs, and input/code hashes are recorded in the result directory.
