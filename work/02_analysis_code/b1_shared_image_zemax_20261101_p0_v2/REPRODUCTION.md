# B1 P0 recheck v2

Task: `TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01`, phase P0 only. This dated version preserves the 2026-10-28 v1 package and records the user-confirmed G1/G0 geometry plus a current local installation/API-license check.

## Scope and stop point

- Local-only. No cloud, GPU, ray trace, optical model, PSF/POP, full spectrum, inversion, installation, deletion, or webpage change.
- Geometry is nominal scale-only arithmetic. It is not an OpticStudio optical result or an assembly-fit certification.
- G1: 400 μm core / 440 μm assumed bare-cladding OD / |M|≈2, primary by user decision. G0: 50 μm core retained as backup; its 125 μm OD and |M|=0.25 are prior-note assumptions, not a confirmed product.
- Unknown coating, seat/groove/holder, adhesive, stripped length, fanout and bend radius remain explicitly unverified.
- The API probe checks for existing OpticStudio-like processes immediately before launch and refuses to launch if any are present. It creates one owned standalone application, reads API license and empty system mode only, then closes only that owned application. It performs no model load, save, analysis, or ray trace.

## Reproduction

Working directory: `D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu`.

```powershell
D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe work/02_analysis_code/b1_shared_image_zemax_20261101_p0_v2/p0_recheck.py
```

Expected outputs are written only to `work/04_results_and_datasets/b1_shared_image_zemax_20261101_p0_v2/`. The script aborts rather than overwrite an existing output directory. Python version and the exact executable/command are recorded in `p0_environment.json` and `execution.log`; the script uses Python standard library plus the already installed `POP_V2` environment's pythonnet for the no-trace API check. No dependency installation is performed.

## Evidence level

Arithmetic geometry and file provenance are locally reproducible. API-license status is only a dated point-in-time observation. Neither proves product availability, mechanical fit, optical imaging, throughput, or scientific qualification. P0 ends at Research review; do not continue to P1 automatically.
