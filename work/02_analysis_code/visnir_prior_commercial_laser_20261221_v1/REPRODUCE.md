# REPRODUCE — Verification B L2 Re-check: Wide-Slit Vis-NIR/Pure-NIR, Prior-Width Sweep & Commercial CW Laser Grid (`visnir_prior_commercial_laser_20261221_v1`)

## 1. Environment & Dependencies

- **OS / Hardware**: Windows (8 logical CPUs), executed with single-thread BLAS (`OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`, `BLIS_NUM_THREADS=1`) and `sys.dont_write_bytecode = True`.
- **Python**: `3.12.4`
- **Packages**: `numpy==1.26.4`, `scipy==1.13.1`, `matplotlib==3.8.4`, `pandas` (standard Anaconda environment).
- **Working Directory**: `D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu`

## 2. Read-Only Frozen Inputs

All upstream physics modules and datasets are imported/read strictly in read-only mode and fingerprinted before and after execution in `work/04_results_and_datasets/visnir_prior_commercial_laser_20261221_v1/frozen_input_hashes.json` (118 files, 0 changes verified):

- `work/02_analysis_code/pmma_wavelength_transfer_and_nir_20261216_v1/pmma_baseline.py` (PMMA Sultanova 2009 Sellmeier, Caliber II Corning 7980 4-term Sellmeier, Johnson–Christy Cu, Siefke ALD $\mathrm{TiO_2}$, Hamamatsu Si/InGaAs 1000 nm switch)
- `work/02_analysis_code/pmma_barc_9p_compare_20261216_v1/physics.py` (5-oscillator K–K Lorentz BARC optical model)
- `work/02_analysis_code/sparse_wavelength_phase_shift_20261214_v4/{common_baseline_v4.py,blind_solver_v4.py}` and `sparse_wavelength_phase_shift_20261211_v3/{common_baseline.py,lineshape_and_forward_v3.py}` (frozen 13-path TMM, PZT simulator, Tier-1 perturbations, blind solver scaffold)
- `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/blind_truth_table.json` (`mid_100um` 10 blind cases, `case_id = 10..19`)
- `work/04_results_and_datasets/pmma_wavelength_transfer_and_nir_20261216_v1/references/{cu_johnson.yml,tio2_siefke.yml,tio2_devore_o.yml,tio2_devore_e.yml}`

## 3. Fixed Parameters & Random Seeds

- **Air Cavity Baseline**: $L_0 = 100\ \mu\mathrm{m}$, 3 mm parallel C79-80 RF window (`r_top_mode="diel_ar_0p5pct"`), $t_{\mathrm{total}} = 1.0\ \mathrm{s}$, `budget_mode="equal_total_power"`.
- **Full Tier-1 + Closed-Loop PZT Perturbations**: `b1b_tier=1`, `e2_tier=1`, `b3_tier=1`, `d1_tier=1`, `b2_tier=1`, `pzt_scale_err=0.002`, `pzt_jitter_nm=0.2`, `pzt_hyst_rel=0.002`, `pzt_creep_nm=0.2`, `use_monitor=True` (16-bit), `lamp_fluct_rms=0.0015`, 24-bit ADC.
- **6-Recipe Minimax Robust E-opt (`A2_worst_E`)**:
  - 4-layer PMMA (`RECIPES_4`, nm): `[30,10,40,40], [15,5,25,25], [60,18,65,65], [80,10,40,20], [20,15,30,70], [35,3,55,45]`.
  - 5-layer BARC (`RECIPES_5`, nm): `[30,50,10,40,40], [24,42,6,34,34], [36,58,15,46,46], [38,45,10,40,33], [25,55,14,35,47], [32,48,7,45,42]`.
- **Random Seeds**:
  - 4-layer 24-sample wide LHS truth: `TRUTH_SEED_4L = 2026121601` (PMMA 13–88, PSS 4–21, SOC 21–75, $\mathrm{TiO_2}$ 18–78 nm, $\beta_{x,y}\in\pm 0.015^\circ$, $\Delta Z_{\mathrm{arm}}\in\pm 6\ \mu\mathrm{m}$, $\Delta T\in\pm 0.5\ \mathrm{K}$).
  - 4-layer standardized prior direction $z_{i,j}\sim\mathcal{N}(0,1)$: `PRIOR_Z_SEED_4L = 2026121602`.
  - 4-layer acquisition noise: `NOISE_SEED_4L + sample_id + 1` (`NOISE_SEED_4L = 2026121603`).
  - 5-layer BARC thickness `[40, 60] nm`: `BARC_TRUTH_SEED = 2026121604`; BARC prior direction: `BARC_PRIOR_Z_SEED = 2026121605`; noise seed `1000 + case_id`.
  - Blind solver DE & LHS seeding: `DE_SEED = 20261011`, `DE_POP = 64`, `DE_GEN = 45`, `LOCAL_LIMIT = 14`, exact GH-20 local polish (`order = 20`).

## 4. Exact Execution Commands

```powershell
# 0. Snapshot frozen inputs & verify model consistency (< 1e-13 vs upstream)
python work/02_analysis_code/visnir_prior_commercial_laser_20261221_v1/common_unified.py

# 1. Run M1/M3 6-recipe Minimax robust E-opt wavelength designs, M3 exhaustive global-opt audit,
#    dichroic combiner modeling, and L2 Gate G1 (2x refinement) & Gate G2 (zero-noise closure)
python work/02_analysis_code/visnir_prior_commercial_laser_20261221_v1/m1_design_and_gates.py

# 2. Run M1 (5x24 4-layer + 2x10 5-layer BARC) & M3 (6x24 commercial laser) sealed blind
#    observations, inversions, and post-seal scoring (284 cases total)
python work/02_analysis_code/visnir_prior_commercial_laser_20261221_v1/run_m1_m3_blind.py all --workers 6

# 3. Run M2 paired prior-width sweep (sigma_prior in {0.5, 1.0, 2.0, 3.0, 5.0, inf} nm)
#    on sealed M1 observations (68 cases x 5 finite sigmas = 340 MAP local solves + inf)
python work/02_analysis_code/visnir_prior_commercial_laser_20261221_v1/run_m2_prior_sweep.py --workers 6

# 4. Render all 4 300-dpi figures, verify zero frozen-input drift, and seal manifest_sha256.json
python work/02_analysis_code/visnir_prior_commercial_laser_20261221_v1/generate_figures_and_audit.py --seal
```

## 5. Output Paths & Verification Status

- **Code directory**: `work/02_analysis_code/visnir_prior_commercial_laser_20261221_v1/`
- **Results & figures directory**: `work/04_results_and_datasets/visnir_prior_commercial_laser_20261221_v1/`
  - `m1_m3_designs.json`, `m1_m3_design_summary.csv`
  - `l2_numerical_gates.json`, `l2_gate1_refinement.csv`, `l2_gate1_visibility.csv`, `l2_gate2_closure.csv`
  - `m1_m3_4layer_cases.csv`, `m1_m3_4layer_summary.csv`, `m1_barc_5layer_cases.csv`, `m1_barc_5layer_summary.csv`, `m1_m3_summary.json`
  - `m2_prior_sweep_4layer_cases.csv`, `m2_prior_sweep_4layer_summary.csv`, `m2_prior_sweep_5layer_cases.csv`, `m2_prior_sweep_5layer_summary.csv`, `m2_prior_sweep_summary.json`
  - `figures/{fig1_wideslit_visnir_purenir_comparison.png,fig2_prior_width_sweep.png,fig3_commercial_laser_grid.png,fig4_architecture_decision_summary.png}`
  - `frozen_input_hashes.json`, `manifest_sha256.json`
- **Formal report**: `wiki/04_Experiments/VisNIR_WideSlit_PriorSweep_CommercialLaser_20261221_v1.md`
- **Actual Verification Status**: **L2 数值验证通过**（上游模型一致性 $\le 2.23\times 10^{-16}$；Gate G1 `2×` 积分加密误差 $\le 3.68\times 10^{-13}$；Gate G2 无 RF 窗零噪声全盲闭合 $\lvert \Delta L_0 \rvert \le 4.99\times 10^{-9}\ \mathrm{nm}$、最大膜厚误差 $\le 2.01\times 10^{-8}\ \mathrm{nm}$；284 例 M1/M3 盲评与 340 例 M2 MAP 扫描全部 0 失败、0 饱和；M2 $\sigma=0.5\ \mathrm{nm}$ 与 M1 `A11` 逐参差为 `0.000e+00`；118 项冻结输入 0 变更；全部新产物 SHA-256 校验通过）。
