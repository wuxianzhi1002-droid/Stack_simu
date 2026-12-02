# Reproduction and validation boundary

Task: TASK_PAPER_CHEN2013_ECHELLE_200_600_20261105. Final model: design_model_v3.py. Final result folder: results_v3/. Prior v1/v2 are retained audit history and are NOT the delivered material-validated design.

## Environment

Windows, Python 3.12.4 (Anaconda), NumPy 1.26.4, SciPy 1.13.1, Matplotlib 3.8.4, PyMuPDF for source-PDF extraction. No RNG, no seed. No COMSOL/Zemax solver, remote host, GPU or optimizer job is needed. Authoring/plotting and all calculations are local.

## Inputs

- sources/Chen2013_1030001.pdf: supplied article, DOI10.3788/AOS201333.1030001, 7 pages. SHA256424ebde6a036514125c39b7d91143313153ee2d0c49a1524de901b508d470c07.
- sources/Corning_Code9575_CaF2_2014.pdf: Corning-authored July2014 material datasheet, downloaded from distributor-hosted manufacturer document; SHA256ea9206122cae688a5dcd1cc1b4c2f7c38c2e4b013defb0b18a47fc9fba20ed40. Coefficients and relative-N2 convention visually verified on page3.
- material_caf2_2014.json: exact adopted four-term coefficients, reference conditions and13 measured reference points.
- All optical parameters are explicitly saved in PARAM in design_model_v3.py and exported in results_v3/system_parameters_v3.json. Their selection is an initial design, not a fitted real camera.

## Run

From the repository root, run these individually:

```powershell
python work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/material_check_v1.py
python work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/design_model_v3.py
python work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/validate_model_v3.py
python work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/final_checks_v1.py
```

These commands write deterministic outputs under results_v3/. Before a new scientific run, preserve a prior result folder by using new source/output version names. Do not overwrite original evidence. The existing completed runs need not be repeated unless inputs change or independent verification is required.

Optional source readers (already executed): extract_paper_v1.py; inspect_material_pdf_v1.py. They only read saved PDFs and save text/page renders in sources/.

## Outputs

- system_parameters_v3.json: all design parameters, basis vectors, approximate article-baseline comparison and first-order format metrics.
- order_intervals_v3.csv: all88 contiguous assigned wavelength intervals.
- order_traces_v3.csv: 3D-grating/prism chief-ray ideal-camera positions.
- validation_v3.json: 1848 LSF samples,847000 aperture checks, Fourier-grid checks, source linearization, gas sensitivity; full interface positions and axes.
- linewidth_samples_v3.csv: every wavelength/order LSF result with ideal and assumed10um aberration-budget values separate.
- material_check_v1.json: actual13-point material check.
- final_checks_v1.json: actual coarse/fine comparison, Jacobian step check and runtime versions.
- spectral_format_v3.png; resolution_and_sampling_v3.png: visually reviewed scientific plots. Format curves are chief traces, not spots; blur-budget curve is not actual camera performance.
- manifest_v1.json: final source/input/result SHA256 and relative paths.

## Scientific meaning

L1: final saved code executed and produced outputs. L2: local model-specific baseline/material, finite-aperture and numerical checks. No L3 hardware or full-optical-prescription pass is claimed. The article's full Zemax optimization and Hg image are not reproducible from its published information alone.

The final model uses n0=1 for gas as an initial approximation, CaF2 index relative to N2, scalar incoherent circular-pupil LSF and a uniform rectangular slit. Future precision work must unify gas and glass absolute indices. The10um Gaussian is solely an unverified blur budget. No actual optical surface aberration, throughput, detector QE or crosstalk was validated.

## Rejected or superseded versions

- design_model_v1/results_v1: initial60degCaF2, unrotated slit; detector envelope too wide. Geometrical support-width bound is not an LSF FWHM pass/fail result.
- design_model_v2/results_v2, validate_model_v1/v2: initial material coefficients extracted from a2024 source did not reproduce its refractive-index table; do not use these results as final.
- audit_delivery_v1/v2: intentionally failed the material-table assertion and triggered correction. There is no final_audit_v1.json from those failed runs.
- design_model_v3/results_v3, validate_model_v3: final accepted2014 source coefficients, independent material checks and output.
