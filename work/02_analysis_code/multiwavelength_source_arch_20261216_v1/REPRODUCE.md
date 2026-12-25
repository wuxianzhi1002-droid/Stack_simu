# Reproducibility Guide: multiwavelength_source_arch_20261216_v1

## Environment
- Repository root: `D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu`
- Python 3.12.4 (`numpy 1.26.4`, `scipy 1.13.1`, `pandas`, `matplotlib 3.8.4`)
- Single-thread BLAS enforced inside scripts (`OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`)
- Strictly isolated directories (zero modifications to `_v1`-`_v5`, `vis400_k8`, `Stage 2 _v2`, or shared `wiki/` files)

## Execution Order

```powershell
# 1. PMMA baseline self-check, Sultanova dispersion check, Jacobian step-halving, & freeze snapshot
python work/02_analysis_code/multiwavelength_source_arch_20261216_v1/pmma_baseline.py

# 2. Module A1: Common-step PZT GLS matrix scan, zero-noise closures, & PZT tolerance checks
python work/02_analysis_code/multiwavelength_source_arch_20261216_v1/module_a1_common_pzt_demod.py

# 3. Module A2: Spectrometer slit FWHM (0.02-0.50 nm), RF Etalon coupling, wavelength calibration, & pixel sampling
python work/02_analysis_code/multiwavelength_source_arch_20261216_v1/module_a2_spectrometer_resolution_etalon.py --workers 5 --n-seeds 10

# 4. Module A3: Commercial SLD constraints (4a vs 4b), pixel full-well/SNR/Fellgett budget, & Kohler speckle
python work/02_analysis_code/multiwavelength_source_arch_20261216_v1/module_a3_sld_commercial_and_snr.py --workers 5 --n-seeds 20

# 5. Module B1: Three combiner optical topologies (dichroic cascade, fiber switch/combiner, reverse grating) & C24 flux budget
python work/02_analysis_code/multiwavelength_source_arch_20261216_v1/module_b1_combiner_optics.py

# 6. Module B2: SLM Etalon collapse vs 0.05-0.10 nm broadening, Mode 5a vs 5b vs H1 vs H3b MC (n=20), & decision matrix
python work/02_analysis_code/multiwavelength_source_arch_20261216_v1/module_b2_narrowband_mc_and_matrix.py --workers 5 --n-seeds 20

# 7. Generate 4 high-resolution figures, verify frozen inputs unchanged, & write manifest_sha256.json
python work/02_analysis_code/multiwavelength_source_arch_20261216_v1/generate_figures_and_manifest.py
```

## Verification Gates
- Frozen upstream inputs verified against `work/04_results_and_datasets/multiwavelength_source_arch_20261216_v1/frozen_input_hashes.json` (159 files, 0 modifications).
- Jacobian step-halving relative difference `< 1e-6`.
- Quadrature grid refinement (`1x` vs `2x`) visibility difference `< 1e-6`.
- Zero-noise common-step PZT blind closure: demod `< 1e-12`, `|dL0| < 1e-3 nm`, `|ddz_arm| < 1e-3 nm`, `max |dfilm| < 1e-4 nm`.
- All generated code, datasets, figures, and report sealed in `manifest_sha256.json`.
