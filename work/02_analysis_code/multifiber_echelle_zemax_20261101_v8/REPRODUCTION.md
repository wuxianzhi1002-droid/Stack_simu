# v8 native P0 reproducibility

TASK_ID=TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01; REPORT_ID=REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01.

Working directory: repository root. Interpreter: `D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe` (existing Python 3.11; numpy/pythonnet). No installation/network/remote work. Native API helpers derive from preserved v6 signatures; the actual catalog file and all source hashes are recorded by the run. No random seed: deterministic disk quadrature.

Run `& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v8/run_p0_native.py'`. Inspect existing processes before launch. The entry refuses any preexisting OpticStudio process and closes only its own application. Any existing report prevents reexecution into v8. New repairs must use a separate version. Results/models share the v8 namespace under `work/04_results_and_datasets` and `work/01_simulation_models`.

Native finite prism uses HERAEUS SUPRASIL_1_2A, catalog validity checked at each wavelength; no CaF2/F_SILICA extrapolation at 200nm. The 30deg small wedge is a P0 interface test, not the final spectrometer. Two native parabolic reflections form a relay seed; every ray retains original full 400um disk and directional samples. Apparent geometric acceptance is explicitly not PSF/FWHM/spectrometer qualification. This version may expose prescription or coordinate failures; failure artifacts are retained.
