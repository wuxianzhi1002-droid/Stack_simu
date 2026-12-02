# v57 F5/m61 geometry line-profile audit (continuous measures)

## Purpose and limits
This is a geometric point-source ray-density diagnostic at 365.5 nm, order 61, fiber 5 physical center. It is not a diffraction PSF, the full 400 µm fiber response, or the final fixed extracted LSF. The result cannot by itself establish PASS/FAIL against 0.020 nm.

## Reproduction
- Working directory: repository root.
- Environment: existing `D:\Users\wuxianzhi\anaconda3\python.exe`; Python 3.12.4, NumPy 1.26.4, SciPy 1.13.1 (existing environment; no package install).
- Command: `D:\Users\wuxianzhi\anaconda3\python.exe -B work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_geometric_line_profile_v3_continuous.py`
- Script SHA256: `4AE96B9D0BC5A471992C87BFEF4465188600881D6FB0AAE80F44692598DB9C04`
- Inputs: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/wavefront_huygens_pilot.py`; `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json`; v57 surface definitions loaded by the pilot.
- Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_geometric_line_profile_v3_continuous/result.json`
- Result SHA256: `AD1A30ECA742DD28E7D1EFE97090707077B0C1380B63809A866C2F64D308AE08`
- Checkpoint SHA256: `A4230D83A694BA23EA1C32F0AEB6EABAA05FD80BCB151FDB794CDF393227B560`
- Runtime: 141.7 s for the largest 256x512 angular grid; all three levels completed; `stderr.log` empty.

## Unit correction
The previous v2 profile stored positions in µm and dispersion in µm/nm, then computed `(width_um/1000)/dispersion_um_per_nm`. That conversion is wrong by a factor of 1000. The correct conversion is `width_um/dispersion_um_per_nm`. For this anchor, `|d(x,y)/dλ| = 5442.73895 µm/nm`, so 0.020 nm corresponds to 108.8548 µm along dispersion. The v2 FWHM values must be multiplied by 1000; the old artifacts remain unchanged and should be read with this correction.

## Results (geometric diagnostics)
With equal-solid-angle ray samples of equal power, the 90% central quantile span is essentially stable across 64x128, 128x256, and 256x512: sensor plane 0.235832, 0.235904, 0.235844 nm. At a plane translated -5.09946 mm along detector normal (geometric focus diagnostic), it is 0.051819, 0.051870, 0.051871 nm. Gaussian-smoothed ray-density FWHM with fixed 9 µm smoothing is sensor plane 0.233937, 0.242003, 0.244259 nm and shifted plane 0.035008, 0.034988, 0.035004 nm. Train/holdout 90% widths agree within 0.001 nm, but peak location and very narrow smoothing/bin estimates vary. The shifted plane is still not the physical detector and this geometric distribution is not a wave-optical LSF.

## Interpretation
The geometric blur is a strong resolution-risk indicator: even the best-RMS translated plane has a ray-density width above 0.020 nm. It is not a formal failure proof because coherent diffraction, actual pupil amplitude/phase, source spatial incoherence, and the frozen extraction operator have not been evaluated with a converged wave model. Continue with correct tilted-plane wave propagation; do not use this report to declare final FAIL.
