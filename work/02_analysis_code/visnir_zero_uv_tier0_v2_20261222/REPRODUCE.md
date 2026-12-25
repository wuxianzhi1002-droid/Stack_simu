# 验证 B 阶段 A-v2 独立复现说明（`visnir_zero_uv_tier0_v2_20261222`）

## 1. 运行环境与依赖

在仓库根目录 `D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu` 以 Windows PowerShell 5.1 执行。实际验证环境如下：

- **操作系统：** `Windows-11-10.0.26100-SP0`（8 逻辑核心）
- **Python：** `3.12.4 | packaged by Anaconda, Inc.`（强制使用 `-B` 禁止生成 `__pycache__` / `.pyc`）
- **核心科学依赖：** `NumPy 1.26.4`、`SciPy 1.13.1`、`Matplotlib 3.8.4`、`Pillow`
- **线程隔离环境变量：** 所有入口进程均在导入数值库前（及 Shell 中显式）设置：
  - `OPENBLAS_NUM_THREADS=1`
  - `OMP_NUM_THREADS=1`
  - `MKL_NUM_THREADS=1`
  - `BLIS_NUM_THREADS=1`
  - `NUMEXPR_NUM_THREADS=1`
  - `VECLIB_MAXIMUM_THREADS=1`

## 2. 冻结输入、随机种子与隔离约定

- **历史冻结输入（只读、严禁修改）：**
  - 旧交付清单 `work/04_results_and_datasets/visnir_prior_commercial_laser_20261221_v1/manifest_sha256.json`（942 项，SHA-256: `1a3077a3e74e054fcacccb0807405c1dee0b624ec9d3dc88b501a937fb62f5f1`）
  - A-v1 交付清单 `work/04_results_and_datasets/visnir_zero_uv_tier0_remediation_20261221_v1/manifest_sha256.json`（473 项，SHA-256: `89e6bf80daebfa14c7a93ea9587e61cb1ca277ec4588f7556ade4c29bf61d1ba`）
  - 独立复审条目 39 附件：环境变量 `VISNIR_STAGE_A_REVIEW`（默认指向本机 `visnir_stage_a_independent_review_5b858d3e343a.md`，SHA-256: `d358de3d8e8ea78808f1e2d9d7500ddf4263860d6114f0169cdc72688bc4ea29`）
  - 三份共享 Wiki 登记文件（本轮严禁修改，前后哈希一致）：`wiki/log.md`、`wiki/sources.md`、`wiki/05_CodeNotes/Analysis_Code_Function_Index.md`
- **光学与几何冻结参数：**
  - 口径 II（Sultanova PMMA［$\sim 437\,\mathrm{nm}$ 以下外推］、3 mm Corning 7980 代理 C79-80 窗、Johnson–Christy Cu、Siefke ALD TiO2、冻结 PSS/SOC 代理、Hamamatsu S1337-16BQ），4 层无 BARC（8 参）。
  - 公开搜索箱：$L_0 \in [90, 110]\,\mu\mathrm{m}$、$\beta_x,\beta_y \in [-0.0155^\circ, +0.0155^\circ]$、PMMA `10–95 nm`、PSS `1–25 nm`、SOC `15–80 nm`、TiO2 `12–85 nm`、$\Delta Z_{\mathrm{arm}} \in [-10, +10]\,\mu\mathrm{m}$。
- **三角色独立随机种子：**
  - 观测者主种子：`OBS_MASTER_SEED = 473569108`（仅位于 `observer.py`，`solver.py` 禁止导入）
  - 求解器主种子：`SOLVER_MASTER_SEED = 28662059`（位于 `public.py`，按样本键 SHA-256 派生独立子种子；公开残差触发增强重搜使用确定性异或掩码 `0x7218` 与 `0xA5C3`）

## 3. 完整复现命令

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:BLIS_NUM_THREADS='1'
$env:NUMEXPR_NUM_THREADS='1'
$env:VECLIB_MAXIMUM_THREADS='1'

$code = 'work/02_analysis_code/visnir_zero_uv_tier0_v2_20261222'

# 1. 冻结上游输入前快照（校验 942 + 473 历史项与条目 39 附件）
python -B "$code/seal.py" before

# 2. 模块 V1：样品面 200-1100 nm 亚 400 nm 预算与剔除 RLT850-50MGS 后商用 CW 选波复核
python -B "$code/v1_spectral.py"

# 3. 观测者角色：生成全部 116 例（232 份文件）原始帧与白名单 NPZ，锁定真值承诺哈希
# （若已有完整封存观测，该命令自动执行哈希核验而不覆盖）
python -B "$code/observer.py"

# 4. 盲求解器角色：8 进程分片并行执行全部 116 例盲拟合（每进程均启用 sys.addaudithook 隔离门禁），再执行封存
$procs = 0..7 | ForEach-Object {
    Start-Process -FilePath 'python' -ArgumentList @('-B', "$code/solver.py", '--shard', "$_/8") -NoNewWindow -PassThru
}
$procs | Wait-Process
python -B "$code/solver.py" --seal

# 5. 独立评分角色：先校验全部封存、隔离探针与 4 项内存单字节篡改，再开封 scoring_only/truth_private.json 评分
python -B "$code/scorer.py"

# 6. 生成并自检阶段 B 冻结签字协议（protocol_stage_b_frozen.json）
python -B "$code/build_protocol_stage_b.py"

# 7. 生成 4 幅 300 dpi 科研图件、执行冻结输入后快照校验并封存自检 manifest_sha256.json
python -B "$code/publish_v2.py"
```

> **修复与历史留痕说明：** 本轮接手断点审计时发现并修复了 `calibrated.py`（`span <= 1 nm` 缺少 Chebyshev 子区间划分导致 $q_{\mathrm{diff}} = 2.66\times 10^{-4}$）与 `solver.py`（常规预算、16 混合膜厚边界角点、公开残差触发增强重搜及 `fit_seal.json` DE/TRF 终态分列）。修复前版本完整保留为 `calibrated_pre_fix.py`、`solver_pre_fix.py`、`scores_summary_pre_fix.json`、`scores_cases_pre_fix.csv`；观测者原始胶囊与封存无损保留为 `capsule_public_observer.json` 与 `observation_seal_observer.json`，由 `revise_capsule_v2.py` 授权绑定修复后的求解核与求解器胶囊，无需重跑 `observer.py`。若从空白新目录完全重跑第 1–7 步，则不再需要运行 `revise_capsule*.py`。

## 4. 输出路径与实际验证状态

- **结果根目录：** `work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/`
  - V1 输出：`uv_budget_summary.json`、`uv_budget_200_1100.csv`、`sample_plane_spectra.csv`、`cw_sku_evidence.csv`、`cw_reoptimized.json`、`shared_correction_evidence.json`
  - V2/V3/V4 封存与评分：`observations/`（232 份）、`scoring_only/truth_private.json`、`fits/`（116 份拟合 + `isolation_probe.json` + `fit_seal.json`）、`scores_cases.csv`、`scores_channels.csv`、`scores_summary.csv`、`scores_summary.json`、`role_isolation_and_tamper.json`
  - 阶段 B 冻结协议：`protocol_stage_b_frozen.json`
  - 图件：`figures/fig1_v1_uv_budget_and_sku.png`、`figures/fig2_v2_c1_ablation_and_c2_c3_closure.png`、`figures/fig3_v2_fix_and_v3_same8_diagnostic.png`、`figures/fig4_v4_isolation_and_stage_b_power.png`（全部 300 dpi）
  - 冻结与全量校验：`scientific_frozen_inputs.json`、`manifest_sha256.json`
- **正式报告：** `wiki/04_Experiments/VisNIR_ZeroUV_Tier0_V2_Signoff_20261222.md`
- **实际验证等级与结果：**
  - **L1 静态与执行验证通过：** 全部 16 份 `.py` 脚本编译通过，0 `__pycache__`，全部步骤退出码为 0，`manifest_sha256.json` 逐项回读 0 偏差。
  - **L2 数值与隔离验证通过：** 全 116 例最大积分加密差 $3.51\times 10^{-13}$；`T0-B`（`4b` 8/8、`5a` 8/8）、`T0-C2` 校准核（`4b` 8/8、`5a` 8/8）、V3 `same8` ID 02（4/4）均满足 `< 0.001 nm / RMS < 1e-8` 严格闭合；`T0-C3` 有界不完美校准 32/32 通过几何容差（0 跳级）；三角色运行期探针 6/6 与单字节篡改 4/4 全部通过；旧 942 项、A-v1 473 项及 3 份共享 Wiki 前后 0 变更。
  - **L3 未验证项：** 真实器件实测线型、滤光片实测过渡带与亚 400 nm 实测检出限、真实镀膜与硬件采集链未测；阶段 B Tier-1/2 蒙特卡洛尚未执行。
