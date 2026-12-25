# Reproduction · PMMA wavelength transfer and near-infrared feasibility

Run from the repository root in PowerShell with Python 3.12.4, NumPy 1.26.4, SciPy 1.13.1 and Matplotlib 3.8.4. The optional manufacturer PDF vector extraction uses PyMuPDF 1.28.2. The Windows host used the Anaconda Python installation. Upstream imports use the existing Stage 2 and Verification B environment and frozen paths. No packages are installed by the commands. Each process fixes BLAS/OpenMP/NumExpr to one thread. Use one or two worker processes for blind stages according to the local shared load.

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$p = 'work/02_analysis_code/pmma_wavelength_transfer_and_nir_20261216_v1'
python -B "$p/freeze.py" before
python -B "$p/audit_vis400_report.py" before
python -B "$p/fetch_references.py"
python -B "$p/designs.py" a
python -B "$p/blind.py" m0 observe --workers 1
python -B "$p/blind.py" m0 fit --workers 1
python -B "$p/blind.py" m0 score
python -B "$p/blind.py" a2 observe --workers 1
python -B "$p/blind.py" a2 fit --workers 2
python -B "$p/blind.py" a2 score
python -B "$p/designs.py" b
python -B "$p/detector_audit.py"
python -B "$p/material_projection.py"
python -B "$p/blind.py" b observe --workers 1
python -B "$p/blind.py" b fit --workers 2
python -B "$p/blind.py" b score
python -B "$p/etalon_figures.py" etalon
python -B "$p/rf_spacing.py"
python -B "$p/audit_delivery.py" numerical
python -B "$p/etalon_figures.py" figures
python -B "$p/audit_delivery.py"
python -B "$p/freeze.py" after
python -B "$p/audit_vis400_report.py" after
python -B "$p/report.py"
python -B "$p/freeze.py" seal
python -B "$p/freeze.py" verify
```

The output root is `work/04_results_and_datasets/pmma_wavelength_transfer_and_nir_20261216_v1/`. The commands are ordered by dependencies. The A2 blind stages and B design/observation stages may overlap within the host compute budget. The initial freeze refuses to overwrite an existing before record. After observation sealing, restart a fit stage using its original observation seal. Each successfully written solution is reused by its observation digest. The scoring stage requires the complete fit seal. Candidate optimizer wall time and platform-level floating point differences can change output bytes across independent reruns. The checked-in source and the already produced results are verified by the delivered manifest.

## Inputs and units

- The corresponding repository-relative paths for Verification B v1–v5, vis400 K8, the OAP corrected fullband inverse bundle, Stage 2 v2, radiometry and other ancestors appear in the freeze inventory. The sealed use of the Stage 2 ancestor manifest and instrument calibration is verified by the inventory signature.
- The fitting order is $[L_0,\beta_x,\beta_y,t_{\mathrm{PMMA}},t_{\mathrm{PSS}},t_{\mathrm{SOC}},t_{\mathrm{TiO_2}},\Delta Z_{\mathrm{arm}}]$. Native search units are µm, degrees, degrees, nm, nm, nm, nm and µm. Report units convert the first and last axes to nm. The archived HSQ comparison retains the original fourth-axis material.
- A1/A2 keep Verification B Port 1 Diel_5050 and the fixed-power 1 s sequential four-step work point. The Fisher design uses nominal Gaussian spectral convolution before the RF window. The detector noise uses the frozen nominal DC expression and 25 ms per phase. B uses separate silicon and InGaAs gain chains and assumes constant boundary optical transfer outside the frozen 200–600 nm spectrum. The broader band needs hardware measurements to replace the optical proxy.
- Seeds are 2026121601 for the 24-case LHS, 2026121602 for independent Gaussian film calibration centered at each synthetic film thickness, and 2026121603 plus case index plus one for the acquisition seed passed to v4. The frozen upstream adds 20261211 in its random stream. v4 uses seed 20261011 for profile film hypotheses and differential evolution.
- Bounds are 90–110 µm cavity, ±0.0155° per axis, film intervals 10–95, 1–25, 15–80 and 12–85 nm, and ±10 µm arm displacement. The truths use 100 µm cavity and paired/deterministic film LHS over 13–88, 4–21, 21–75 and 18–78 nm, ±0.015° per tilt axis, ±6 µm arm displacement and ±0.5 K RF thermal offset. M0 uses segregated zero-noise algebraic phasors to test the blind search. B includes one nominal full Tier‑1 synthetic observation per combination.
- Saved candidates include the frozen 48-film LHS, 64-population initialization, profile candidates, 45-generation DE terminal population and energies, and bounded least-squares start/final records. The fit-stage inputs are wavelength, sealed observation and the public plan. Only A11 receives the 0.5 nm simulated calibration term. A01 and A11 both use the 0.01 quadrature model floor. Truth is scored after fit sealing. The plotted score includes every scheduled case, including unsuccessful fits and saturated output.

## Numerical checks and data rights

The local report records achieved validation per module, frozen inventory comparisons and scope limits. The source is in this directory. The code and synthetic outputs follow the workspace’s existing access terms. The tabulated optical constants and formula records copied from the [refractiveindex.info database](https://github.com/polyanskiy/refractiveindex.info-database) carry the source repository’s CC0 1.0 declaration. Each reference file preserves its original metadata and original paper link. Manufacturer and journal text and plots remain at their source URLs. The small numeric detector arrays are approximate engineering readings from typical manufacturer response plots, with datasheet electrical parameters. The detector audit extracts the visible numeric vector curves directly from the PDF in memory and compares the fixed-K10 CRLB. No vendor PDFs are redistributed.

