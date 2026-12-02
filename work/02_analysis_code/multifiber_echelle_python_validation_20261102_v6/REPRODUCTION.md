# Python validation v6 reproduction

Run from the STACK_simu repository root in the existing environment:

```powershell
D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v6/trace_source_to_detector.py
D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v6/fullband_order_branch_scan.py
```

Environment: Python 3.11.15, NumPy 2.4.4, SciPy 1.17.1; no dependency installed. Inputs are the frozen v41 ZMX/config/surface table/native geometry report, v43 dispersion report and three NPZ native bundles, and task book. First command reconstructs all five full-core/angular source arrays exactly, checks 90 selected native rays against per-surface coordinates, and traces 375 exact center/edge/rim probes. Second command traces chief rays for all 75 rounded working-order branches at low/mid/high clipped wavelength and both orders at each of 74 handoffs. Results are JSON under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v6/`. Hashes are in the results `manifest.json`.

No OpticStudio process/API is started or touched. This is finite geometric verification only. It does not calculate diffraction, incoherent full-core PSF, detector-pixel LSF/FWHM, non-working-order efficiency or a continuous coverage/interpolation bound. Read the result `validation_report.md` for PASS/FAIL/INCONCLUSIVE decisions and assumptions. Historical preflight failures are retained as JSON.
