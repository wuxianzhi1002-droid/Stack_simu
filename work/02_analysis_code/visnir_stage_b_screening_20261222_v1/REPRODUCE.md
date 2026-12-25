# Stage B Engineering Screening (`visnir_stage_b_screening_20261222_v1`) Reproduction Guide

## 1. Environment & Isolation Rules

- **Workspace root:** `D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu`
- **Python runtime:** `D:\Users\wuxianzhi\anaconda3\python.exe` (Python 3.12, NumPy 1.26.4, SciPy 1.13.1, Matplotlib 3.8.4)
- **Mandatory flags & BLAS threading:** Always invoke `python -B` (zero `__pycache__` / `.pyc`). All scripts force single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `BLIS_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`, `VECLIB_MAXIMUM_THREADS=1`) for deterministic 8-shard parallel execution.
- **Hard isolation:** Zero writes to any historical frozen directory (`visnir_prior_commercial_laser_20261221_v1` [942], `visnir_zero_uv_tier0_remediation_20261221_v1` [473], `visnir_zero_uv_tier0_v2_20261222` [396], `sparse_wavelength_phase_shift_20261214_v4`, etc.) or shared Wiki registries (`wiki/log.md`, `wiki/sources.md`, `wiki/05_CodeNotes/Analysis_Code_Function_Index.md`).

## 2. Independent Master Seeds & Protocol Inputs

- **Process 1 (`gen_truth_vault.py`):** `TRUTH_SEED = 2026122201` (4-layer PMMA Caliber II, no BARC, `n=48` stratified `[16, 12, 10, 10]` + blind external prior `P2p0` $\sigma=2.0\,\mathrm{nm}$ + pre-run Tier-0 `n=8`).
- **Process 2 (`observe_stage_b.py`):** `OBS_MASTER_SEED = 2026122202` (15 named independent RNG substreams).
- **Process 3 (`solve_stage_b.py`):** `SOLVER_MASTER_SEED = 2026122203` (deny-by-default `sys.addaudithook`, 14 active isolation probes, strictly CSV-table-driven `csv_response_kernel.py`).
- **Process 4 (`score_stage_b.py`):** Stratified bootstrap `B = 10,000`, `bootstrap_seed = 2026122299` (+ deterministic per-comparison offsets); Holm-Bonferroni FWER $\alpha = 0.05$ over the 2-endpoint primary confirmatory family (`M1_Track1_Tier1_A01`, `M2_Track1_Tier2_A01`).
- **Pre-registered sample sizes:** `M1`, `M2`, `M3`, `M6`: full `n = 48`; `M3 same8` control & `M4`/`M5` exploratory sweeps: pre-registered proportional subset `n = 24` (`[8, 6, 5, 5]`) locked in `protocol_stage_b_exec_v2.json` prior to Stage B observation generation.

## 3. Exact Step-by-Step Execution Commands (PowerShell 5.1)

Run from repository root `D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu`:

```powershell
# Step 1 (P1 & P3): Snapshot frozen inputs ('before'), build inputs/*.csv|json, verify 405nm/OD5 UV & 4D speckle PSD, emit protocol_stage_b_exec_v2.json
python -B work/02_analysis_code/visnir_stage_b_screening_20261222_v1/build_inputs_and_protocol.py 24

# Step 2 (P2 Process 1): Generate private_truth_vault/ and pre-observation commitment BEFORE any observations
python -B work/02_analysis_code/visnir_stage_b_screening_20261222_v1/gen_truth_vault.py

# Step 3 (P1 Pre-Run Tier-0 Gate): Observe, blind-fit (8 shards), seal, and tamper-score Tier-0 (n=8 x 6 cells = 48)
$p = 0..7 | ForEach-Object { Start-Process python -ArgumentList "-B","work/02_analysis_code/visnir_stage_b_screening_20261222_v1/observe_stage_b.py","--batch","tier0","--shard","$_/8" -NoNewWindow -PassThru }; $p | Wait-Process
python -B work/02_analysis_code/visnir_stage_b_screening_20261222_v1/observe_stage_b.py --batch tier0 --seal
$p = 0..7 | ForEach-Object { Start-Process python -ArgumentList "-B","work/02_analysis_code/visnir_stage_b_screening_20261222_v1/solve_stage_b.py","--batch","tier0","--shard","$_/8" -NoNewWindow -PassThru }; $p | Wait-Process
python -B work/02_analysis_code/visnir_stage_b_screening_20261222_v1/solve_stage_b.py --batch tier0 --seal
python -B work/02_analysis_code/visnir_stage_b_screening_20261222_v1/score_stage_b.py --batch tier0

# Step 4 (P2 Process 2): Generate all 1,296 Stage B M1-M6 observations (8 shards) and seal
$p = 0..7 | ForEach-Object { Start-Process python -ArgumentList "-B","work/02_analysis_code/visnir_stage_b_screening_20261222_v1/observe_stage_b.py","--batch","stageb","--shard","$_/8" -NoNewWindow -PassThru }; $p | Wait-Process
python -B work/02_analysis_code/visnir_stage_b_screening_20261222_v1/observe_stage_b.py --batch stageb --seal

# Step 5 (P2 Process 3): Run 8-shard blind Stage B fits (atomic checkpoints) and seal
$p = 0..7 | ForEach-Object { Start-Process python -ArgumentList "-B","work/02_analysis_code/visnir_stage_b_screening_20261222_v1/solve_stage_b.py","--batch","stageb","--shard","$_/8" -NoNewWindow -PassThru }; $p | Wait-Process
python -B work/02_analysis_code/visnir_stage_b_screening_20261222_v1/solve_stage_b.py --batch stageb --seal

# Step 6 (P2 Process 4): Verify seals, UTC chain, 14 probes, 5 in-memory single-byte tamper checks, then open vault and score
python -B work/02_analysis_code/visnir_stage_b_screening_20261222_v1/score_stage_b.py --batch stageb

# Step 7: Render 5 figures (300 dpi), verify 'after' frozen snapshot, 0 __pycache__, and seal manifest_sha256.json
python -B work/02_analysis_code/visnir_stage_b_screening_20261222_v1/render_figures_and_manifest.py
```

## 4. Outputs & Verification Level

- **Output directory:** `work/04_results_and_datasets/visnir_stage_b_screening_20261222_v1/`
- **Chinese L2 Report:** `wiki/04_Experiments/VisNIR_vs_5aK8_StageB_Screening_20261222_v1.md`
- **Validation Level:** **L2** (numerical benchmark, zero-noise table closure, and dual-route physical engineering screening under Caliber II materials and 13-path scalar TMM; does NOT claim L3 hardware certification or $\le 5\%$ critical-failure upper bound at $n=48$).
