# Final reproducibility record

## What this record reproduces

The archived result is a **synthetic** 200–600 nm, 88-order geometric Optiland ray/pixel-integration closure. It is not camera data, does not include a wave PSF, and does not certify 0.04 nm resolution. The authoritative existing outputs are frame `phys_v2step002g64` and extraction tag `phys_v2step002g64_geometryonly_finalv12`. The saved results were independently reviewed; the steps below describe how to rebuild them from the frozen local inputs. Running them again will overwrite same-tag derived files. No rerun was needed for this archival update.

## Environment and inputs

- Python executable: `work/06_environment/open_optics_validation_20261001/Scripts/python.exe` (Python 3.12.4; Optiland 0.6.2 distribution / 0.6.1 module; NumPy 1.26.4; SciPy 1.13.1; Matplotlib 3.8.4; Plotly 5.22.0 at archival check).
- Frozen camera source: `work/01_simulation_models/optiland_paper_camera_20261106_v1/`; upstream SHA256 values are in `native_anchor_summary.json`.
- Order intervals: `work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/order_intervals_v3.csv`.
- Synthetic truth, line list, detector assumptions: `wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106/HANDOFF.md` and `INDEPENDENT_TRUTH_BUDGET_v1.md`.
- Native geometric anchors: `native_anchors/order_044_anchors.npz` through `order_131_anchors.npz`; per-file sizes/hashes in `native_anchor_manifest.json`. `prepare_extraction_calibration_v2.py` also reads baseline `science_ccd_frame_phys_v2step001.npz` and `flat_ccd_frame_phys_v2step001.npz` for post-mask coverage diagnostics. They are hashed as required preparation inputs; they do not define the ownership mask. Recreate them with the first command below, or reuse the preserved baseline files.
- Exact run parameters are captured in `final_config.json`.

## Rebuild sequence

Run from the repository root in PowerShell; all commands use the project Python executable:

```powershell
$py = "work/06_environment/open_optics_validation_20261001/Scripts/python.exe"
$sim = "work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1"
& $py "$sim/run_calibration_ccd_v2.py" --continuum-step-nm 0.01 --line-gauss-order 32 --tag phys_v2step001
& $py "$sim/run_calibration_ccd_v2.py" --continuum-step-nm 0.005 --line-gauss-order 64 --tag phys_v2step002g64
& $py "$sim/prepare_extraction_calibration_v2.py"
& $py "$sim/run_extraction_stage_v12.py"
& $py "$sim/validate_recovered_spectrum.py" --tag phys_v2step002g64_geometryonly_finalv12
& $py "$sim/validate_extractor_linearity_v2.py"
& $py "$sim/make_closed_loop_figures.py"
& $py "$sim/finalize_manifest.py"
```

`run_calibration_ccd_v2.py` fits the wavelength map and renders the synthetic science/flat frames. `prepare_extraction_calibration_v2.py` builds a signal-independent geometric ownership mask; its stored diagnostic frame tag is `phys_v2step001`, while mask membership is derived only from wavelength calibration/native geometry. The production final frame tag used by the extractor is explicitly `phys_v2step002g64`. The truth-aware validator runs only after blind extraction and is not imported by the extractor. The last script writes summary, 88-anchor hash index, and final manifest; the manifest deliberately does not self-hash.

## Saved final artifacts

- `final_config.json`, `final_summary.json`, `native_anchor_manifest.json`, `final_manifest.json`
- `science_ccd_frame_phys_v2step002g64.npz`, `flat_ccd_frame_phys_v2step002g64.npz`, `ccd_energy_budget_phys_v2step002g64.json`
- `recovered_spectrum_phys_v2step002g64_geometryonly_finalv12.csv`, `validation_spectrum_phys_v2step002g64_geometryonly_finalv12.json`, `extraction_summary_phys_v2step002g64_geometryonly_finalv12.json`
- Figures: `ccd_intensity_*_finalv12.png`, `spectrum_fullband_*_finalv12.png`, `spectral_features_*_finalv12.png`, `raw_vs_2d_line_*_finalv12.png`, `ccd_tilted_line_map_*_finalv12.png`, and offline `closed_loop_diagnostics_*_finalv12.html`.

## Verified outcome and limits

The saved final validator reports `PASS_L2_SYNTHETIC_SPECTRAL_CLOSURE`: 40,000/40,000 valid 0.01 nm bins; total recovered input-equivalent power relative error −1.8930e−7; continuum relative RMS 2.4134e−6. It is a numerical closure for the stated synthetic model. It is not a camera measurement, not a measured throughput/QE calibration, not a wave-optics/diffraction PSF result, and not a full-band resolution qualification. The synthetic 0.04 nm doublet remains one detected peak. No slit/pupil quadrature refinement beyond the documented 7x7 by 4x24 ray weighting is claimed.

Continuum statistic mask: the final validator and independent diagnostic exclude any output bin with positive overlap with a feature window (39,234 bins used; 746 excluded). A plotting helper had earlier used bin-center exclusion (39,250 bins); it is not used as the final acceptance statistic.

Detailed file sizes and SHA256 values are in `final_manifest.json`; the manifest itself is intentionally not included in its own hashed file list.
