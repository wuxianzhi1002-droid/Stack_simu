# v63 Huygens pupil-sampling comparison

Task: `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`.

This is an independent 400 nm/order-56 full-core run for the same five-fiber fixed optical model and 37 equal-area source nodes per core. It imports the exact hash-pinned v60 calculation engine and changes only `PUPIL_SAMPLE` from 128 to 256. The native model is saved under the v63 model directory, and all PSF outputs are new files under the v63 results directory. Each node retains its own absolute detector coordinates; no per-node recentering, PSF renormalization, or geometric-ray substitution is performed.

## Environment and command

- Windows 11; Ansys Zemax OpticStudio 2024 R1 with existing local ZOS-API licence.
- Python: `D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe`, existing NumPy/SciPy/.NET bridge only; no installs.
- From repository root:

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v63/run_full_core_huygens_400nm.py' 2>&1 | Tee-Object 'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v63_console.log'
```

The console log is intentionally kept outside the result directory so the in-run manifest remains stable.

## Frozen inputs

Identical to v60: fixed v57 prescription, source-node offsets/weights from v43, source pupil gate v55, field/grid audit v57/v59, and physical gate v53. The wrapper verifies SHA256 for the v60 engine and its reproduction note before loading the engine.

## Qualification boundary

This isolates Huygens pupil sample density at 400 nm/order 56 (128 versus 256) for the sampled full core. It does not establish image-plane/window, source-node, wavelength-step or fullband convergence, nor crosstalk or complete instrument resolution qualification.
