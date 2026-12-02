# Reproduction: v57 400 nm full-core PSF/LSF prototype

## Purpose

For one candidate order and wavelength, calculate a separate pupil wavefront/PSF for each source point in a 400 µm core, sample it on a common detector pixel grid, and add intensities incoherently. The current completed run is a first numerical prototype; it is not a full-band qualification.

## Reproduction

Environment: existing Python 3.12.4, NumPy 1.26.4, SciPy 1.13.1; no dependencies installed. From repository root run:

```powershell
python -X utf8 work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_psf_fft_convergence_400nm_v2_checkpointed.py 37 1 0.5 32 64
```

The arguments are source nodes, fiber, detector subpixel spacing in µm, pupil radial samples, pupil azimuth samples. Run was at BelowNormal priority, PID 17256. Each source node is saved to an NPZ checkpoint before moving on.

## Fixed inputs

- Frozen v57 model SHA-256: `DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB`.
- v53 surface table SHA-256: `66A10D25B4E2BFB9087C9F9C5E86A0F0724CD7A2DD57FB1413787C96CC8ED6E5`.
- v60 source-node table SHA-256: `D5361BD4C55CE2196FE7C1D7AD1BE982CA6A0E6817215D4DABC3542D7DC0980B`.
- Core runner: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_psf_fft_convergence_400nm_v2_checkpointed.py`, SHA-256 `5AF7D26DFD9D061BAB1B8C6150DC74AC73CA193934AA077656A2D3E16CD2AF8A`. FFT helper SHA-256 `4659897200BFEA5661D02A5D89E455C7060A7B4795CECDD23EF5D1FD562CD423`; wavefront trace helper SHA-256 `86185C05D663A81310759ADC57128D90531C92DD63DD706AE038784810EAE915`.
- Result JSON: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_psf_fft_400nm_f01_m56_N37_nr32x64_sub0.5.json`, SHA-256 `050450DEE7149A772DA2ECFBB1EF15217E6EF5F1231104D6A2534AA719F289BB`. Result NPZ: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_psf_fft_400nm_f01_m56_N37_nr32x64_sub0.5.npz`, SHA-256 `0813B94F5B7AE3A9243E7B274E52C4D1D23CAC37BAD26CE6C7CC3D889EEDAAD2`. The 37 per-node hashes are in `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/manifest_v57_fullcore_f01_400nm_m56_N37_nr32x64.json` (manifest SHA-256 `E626B9CF059E3335B53D2713140A14BDDAEF63C9E056CF7D442B683536938A0C`).

## Method and result

Fiber 1, 400 nm, m=56. The 37 source positions and equal area weights come from the v60 source table. Each point uses a 32×64 equal-solid-angle direction grid, v57 sequential ray/pupil construction, 512² pupil raster, 2048² zero-padded FFT, 0.5 µm image subpixels, and a fixed global 51×51 9 µm detector-pixel window centered at the fiber-center chief ray. The source PSFs are summed as weighted intensities, not complex amplitudes. The per-order dispersion scale is independently differentiated from direct chief rays at 399.995 and 400.005 nm.

The fixed-window dispersion LSF FWHM is `0.00791712 nm` for this local prototype. Captured Parseval power for 21²/31²/41²/51² windows is 99.1703/99.4480/99.5938/99.6847%; edge-ring fractions are 0.0907/0.0409/0.0235/0.0154%. The 41→51 FWHM change is 0.000162 nm. The 51² window misses 0.3153% of modeled power, meeting the current <1% capture criterion for this point.

## Validation boundary

This is L1 execution and an initial L2 local window check only. Spatial source quadrature is not converged (only 37 points so far); pupil sampling is not converged (32×64 only); pixel subintegration is not compared against 1 µm or a finer setting; unknown coatings/polarization/physical opaque bodies are not modeled. A separate 128×128 attempt did not finish one node within 137 CPU seconds and was checkpointed as a resource failure, not scientific evidence. The result cannot establish an all-band `≤0.020 nm` condition. Next checks: 91/181 core nodes, second pupil sampling level, pixel subintegration level, all five fibers, then the worst full-band/transition cases and uncertainty propagation.


## Separated local sampling and recovery audit (2026-11-03)

Only one anchor was used: fiber 1, 400 nm, m=56, 37 source points. Holding all other settings fixed, 32×64→64×64 pupil changed the measured dispersion FWHM from 0.0079171195 to 0.0079141842 nm (−2.935e−6 nm). Holding the pupil fixed, detector subpixel integration 0.5→1.0 µm changed it to 0.0079137427 nm (−3.377e−6 nm). Separate manifests are `manifest_f01m56_N37_nr64x64_sub0p5.json` (SHA `6D6E583B780AC5DA3775509341CFCD289894BEB1B8292310A2EF0C47C135B28D`) and `manifest_f01m56_N37_nr32x64_sub1.json` (SHA `5F1D5C089173A56CD6EC99C0D6A1455A4B322D08DD12C0FFD497AC63C5F14FB0`).

Changing source quadrature 37 actual nodes→91→181 sunflower nodes gave 0.0079171195→0.0079690612→0.0079497996 nm. The nonnested 37→181 difference is +3.268e−5 nm. It is a local sensitivity sequence, not a rigorous integration bound. The pupil and subpixel checks are separate dimensions; the 51×51 window comparison remains a separate extraction-window sensitivity.

A v2 checkpoint filename omitted the subpixel setting and caused a collision between the 0.5 and 1.0 µm attempts. The partial 1.0 µm run was preserved under `aborted_subpixel1_collision_20261103/` and stopped at 22/37. The baseline 0.5 µm node arrays were restored from aggregate JSON/NPZ; `restore_audit_v57_corepsf_N37_sub0p5.json` reports exact arrays/metadata equality for 37/37 but not original ZIP byte hashes (ZIP bytes differ after reconstruction). Corrected v3 isolates checkpoints by run-parameter subdirectory. Keep the failed collision and audit; do not delete either.

Full-band candidates are enumerated in result `v57_fullband_lsf_candidate_schedule_20261103.json` (SHA `C2AC8D7A91204F66690E14E74CAEEF4EAB5F9DDE918F09D6812ECA460E797238`): 739 transition brackets, 722 fiber/wavelength windows and 50 lowest centerline margins. It is only a schedule. Finite-core chief-ray screen script `v57_finite_core_handoff_screen_v1.py` (SHA `F363C983780FEABEA437BAD51EFF9448111E18E1C3B230EE25F03F12ACE97EA7`) compiles and runs separately; at the last checkpoint PID 9832 was BelowNormal, 4,750/6,606 cases complete. It uses five spatial sentinels on transition probes and all 37 v60 nodes at the 50 minimum-margin λs, for changing orders and neighbors. No NA, diffraction, order efficiency, or mechanical solids are included.

Re-run local separated checks from repository root with existing Python 3.12.4, NumPy 1.26.4, SciPy 1.13.1; no installs required. v3 invocation syntax is documented in its argument parser; for the verified subpixel run: `python -X utf8 work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_psf_fft_convergence_400nm_v3_isolated.py 37 1 1.0 32 64`. For handoff screen: `python -X utf8 work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_finite_core_handoff_screen_v1.py`. Use unique run-output directories; do not use v2 for multiple subpixel settings.
