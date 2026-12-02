# v57 actual pupil FFT full-window reproduction (v7)

## Scope and fixed case

This is a local scalar diffraction cross-check for one point-source node only: v57, fiber 1 / node 21, 400 nm, order 56. It uses the frozen v57 chief-ray/pupil data, the existing Python ray/pupil construction and a projected pupil FFT. Zero-OPD and actual OPD are both computed on the same pupil raster and detector pixel origin. This is not a full-core, five-fiber, full-band or hardware certification.

## Reproduction

From the repository root, using the existing Python 3.12.4 environment (NumPy 1.26.4, SciPy 1.13.1; no packages installed):

```powershell
python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_pupil_fft_fullwindow.py
python -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_pupil_fft_fullwindow.py 21
```

The run used wavelength 400 nm, m=56, f1/n21; 128×128 source-angle quadrature (16,384 accepted pupil rays as recorded in JSON); 512×512 projected-pupil field raster at 0.15 mm spacing; 2048×2048 zero-padded FFT; detector output step computed as λz/(NΔpupil), recorded in JSON; detector pixel width 9 µm, fixed global pixel origin, 0.5 µm subpixel integration through 51×51 and 1 µm subpixels at 61×61, 81×81, 101×101. Detector pixel integration includes the local projection cosine. A separate 21×21, 1 µm-subpixel direct Rayleigh-Sommerfeld sum is retained as a sparse numerical cross-check.

## Outputs and hashes

- Script SHA256: `4659897200BFEA5661D02A5D89E455C7060A7B4795CECDD23EF5D1FD562CD423`
- JSON with full window maps and metadata SHA256: `672F90925298847EFE048EB765674DB33ECC9D20747F3D5C56377A8241408A0F`
- NPZ containing full 2048×2048 complex FFT fields/intensity arrays plus selected pixel maps SHA256: `ABCBBC9BD84265A142EA224DC64BF5928958A1C3EB4CAE852CD744C5BBC96576`
- Input wavefront/pupil code `wavefront_huygens_pilot.py` SHA256: `86185C05D663A81310759ADC57128D90531C92DD63DD706AE038784810EAE915`
- Source-node table v60 SHA256: `D5361BD4C55CE2196FE7C1D7AD1BE982CA6A0E6817215D4DABC3542D7DC0980B`
- Frozen v57 ZMX SHA256: `DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB` (see `input_binding.json`); v53 surface table SHA256: `66A10D25B4E2BFB9087C9F9C5E86A0F0724CD7A2DD57FB1413787C96CC8ED6E5`.

## Results

FWHM values below are detector-plane pixel-integrated LSF widths converted using the same local v57 dispersion calibration. Capture fraction is relative to the discrete FFT raster Parseval total, not absolute instrument throughput. Edge fraction is the outermost pixel ring divided by captured patch power.

### Zero OPD

| Window | Captured / raster total | Outer-ring fraction | Dispersion FWHM (nm) | Cross-dispersion FWHM (nm) |
|---|---:|---:|---:|---:|
| 9×9 | 98.34213% | 0.46229% | 0.002052311 | 0.002970664 |
| 15×15 | 98.98443% | 0.15249% | 0.002052929 | 0.002972029 |
| 21×21 | 99.27044% | 0.07613% | 0.002053101 | 0.002972453 |
| 31×31 | 99.50204% | 0.03311% | 0.002053197 | 0.002972694 |
| 41×41 | 99.61624% | 0.01802% | 0.002053234 | 0.002972800 |
| 51×51 | 99.68683% | 0.01204% | 0.002053249 | 0.002972846 |
| 61×61 | 99.85538% | 0.00912% | 0.002048544 | 0.002971423 |
| 81×81 | 99.92994% | 0.00645% | 0.002048555 | 0.002971455 |
| 101×101 | 99.98979% | 0.00586% | 0.002048562 | 0.002971475 |

### Actual OPD

| Window | Captured / raster total | Outer-ring fraction | Dispersion FWHM (nm) | Cross-dispersion FWHM (nm) |
|---|---:|---:|---:|---:|
| 9×9 | 98.34016% | 0.47338% | 0.002208476 | 0.002904905 |
| 15×15 | 98.98925% | 0.15327% | 0.002209213 | 0.002906229 |
| 21×21 | 99.27640% | 0.07614% | 0.002209421 | 0.002906629 |
| 31×31 | 99.50837% | 0.03319% | 0.002209536 | 0.002906863 |
| 41×41 | 99.62272% | 0.01805% | 0.002209581 | 0.002906963 |
| 51×51 | 99.69333% | 0.01208% | 0.002209599 | 0.002907008 |
| 61×61 | 99.83805% | 0.00911% | 0.002204496 | 0.002903649 |
| 81×81 | 99.91264% | 0.00648% | 0.002204509 | 0.002903678 |
| 101×101 | 99.97248% | 0.00587% | 0.002204518 | 0.002903698 |

At 101×101, actual-OPD capture is 99.97248% and the edge ring is 0.00587%; 81→101 capture grows by 0.05984% of the raster Parseval total. At 41→51→61 window sizes, actual dispersion FWHM is 0.002209581, 0.002209599, 0.002204496 nm; the 51→61 step is affected by the profile's discrete 9 µm pixel-bin/Fourier-sample placement and is retained rather than smoothed.

For the dedicated 21×21 direct-RS comparison, FFT-vs-RS normalized pixel-map max/RMS errors are 2.640% / 0.187%. Actual-OPD FFT widths are 0.002209421/0.002906629 nm at 21×21, while direct RS gives 0.002224196/0.002832690 nm. This residual difference means the FFT/direct-RS pair is a cross-check, not yet a validated equivalence.

## Validation boundary and next stage

Local numerical status: the 101×101 window captures >99.9% of the raster-normalized power with a small outer ring, and local FWHM is about 0.0022 nm in the dispersion direction, below the 0.020 nm target at this single point. This does **not** prove full 400 µm core, five fibers, wavelength/order coverage, a fixed calibration/extraction pipeline, or that the independent pupil amplitude model is physically complete. The 0.9606 raster Parseval sum is a discretized-grid normalization and must not be interpreted as physical throughput.

Next: retain this center-node result as the baseline; compute an off-axis core holdout using the same grid, pixel origin and metric; compare pupil interpolation/FFT against higher-density direct RS or a refined pupil raster; only after this local field model is numerically qualified should area-integrated core nodes, additional fibers, wavelength/order-boundary coverage be scheduled.
