# 400–600 nm、K=8 专项复现

## 执行环境

本地 Windows，Python 3.12.4（Anaconda），NumPy 1.26.4，SciPy 1.13.1，Pandas 2.2.2，Matplotlib 3.8.4。正式求解使用 4 个 CPU 进程，每进程 BLAS 线程限制为 1。运行入口使用 `-B`，避免向冻结目录写 Python 字节码。Matplotlib 运行缓存位于专项结果目录的 `plot_runtime/`。

## 命令

在仓库根目录、冻结输入可用且专项结果目录尚未封存观测的环境执行。

```powershell
$visCode = 'work/02_analysis_code/sparse_wavelength_vis400_k8_20261216_v1'
python -B "$visCode/audit_freeze.py" before
python -B "$visCode/design.py"
python -B "$visCode/run_cases.py" generate
python -B "$visCode/run_cases.py" solve --workers 4
python -B "$visCode/m2_checks.py"
python -B "$visCode/score_cases.py"
python -B "$visCode/figures.py"
python -B "$visCode/audit_freeze.py" after
python -B "$visCode/publish.py"
```

本次正式执行在确认冻结上游完整范围后，在 M1 运行前以 `before --refresh-before` 存下 26,364 项最终基线。求解执行 505.42 s，完成 444/444 组。中断后的同一输出目录直接执行 `solve --workers 4` 可复核已封存观测后续算，已保存成功执行记录的案例跳过。评分阶段要求全部案例存在。原始冻结目录保持只读。

## 输入及工况

- 物理基线与端口来自冻结 `_v3 common_baseline.py` 和 `external_fts_high_throughput_optiland_20261208_v3/spectral_transfer_v3.npz`，Diel_5050、Port_1、NA 0.0125。参数顺序为 $L_0,\beta_x,\beta_y$、HSQ、PSS、SOC、TiO₂、$\Delta Z_{\mathrm{arm}}$。几何、材料、名义点、扰动参数和探测链由冻结代码加载。
- M1 使用 400–600 nm、1 nm 步长、K=8、高斯 FWHM 0.05 nm、$\Delta Z_{\mathrm{arm}}=0$。下游统一用等总功率 20 s 贪心加单点交换选波。K10 对照波长取冻结 _v3。
- M2 的无 RF 代数测试用 $\Delta Z_{\mathrm{arm}}=-3.25/2.40\,\mu\mathrm{m}$ 对应 D-opt/E-opt。0.05/0.10 nm C0 使用同一封存真值。积分诊断先用冻结盲解，再用同模积分做受限 WLS 局部复核。
- M3 的 C1 用 EQ-99X 0.05 nm 滤光、透过效率 0.30、20 s。C2 复用 _v2 等总功率 1 s 及关闭探测噪声。C3/C4 复用 _v3 EQ-99X 滤光 0.30、20 s。各工况均以 0.05 nm 光谱积分保留 RF 窗和参考臂偏置、温漂。对照 Opt250 和 FullUV 的 M3 样本同种子、同口径独立补算，_v3 既有 120 个分支逐例另重计。
- M4 原样取冻结 `blind_truth_table.json` 中的 `mid_100um` 10 组，ID 10–19。沿用 _v4 等总功率 1 s、全因子闭环 PZT、冻结先验中心。K10 对照从 _v4 既有逐例表重计 60 个分支。
- 全因子观测使用 3 mm C79-80 平行 RF 窗、AR 0.5%、per_channel_4step、PZT 0.2% 标定与 0.2 nm OPD 抖动、16-bit 同步功率监测、24-bit ADC。盲反演调用冻结 `solve_blind_sparse_8p_v4`，$L_0$ 范围 90–110 µm，$\Delta Z_{\mathrm{arm}}$ 范围 −10 至 +10 µm。四膜搜索范围 20–40、1–20、30–50、30–50 nm。

## 随机种子与封存

- 环境和观测基准 `MC_SEED_BASE=20261211`。C0 取 `SeedSequence([20261211, 8888])` 按温漂、参考臂偏置次序生成五组。M3 种子 0–19，配对偏置、温漂来自 `SeedSequence([20261211, 7777, seed])`，C4 先验扰动使用 `SeedSequence([20261211, 9999, seed])`。
- M4 真值原始种子 2026121401，先验读冻结先验中心，冻结先验原种子 2026121402。观测种子为 `1000 + case_id`。
- 求解器用冻结 DE/LHS 种子 20261011、64 个初始候选、45 代和最多 14 个 WLS 局部起点。四膜 LHS 48 组。起点、最终种群、终止原因和逐起点结果见 `solutions/`。任选 prior 的分支位于无先验分支之后。
- 观测生成从 `score_truth.json` 接收真值。反演只读取封存复谱、统计标准差、波长、公开几何和边界。A11/C4 分支额外接收 `prior_centers.json` 中的先验中心。评分另读真值。24-bit 主链饱和计数直接保留冻结采集代码返回值。

## 结果和验证状态

结果总目录 `work/04_results_and_datasets/sparse_wavelength_vis400_k8_20261216_v1/`。`observations/*.npz` 为逐例的复值观测和解调帧，`solutions/*.json` 为逐例求解与候选审计。完整统计、失败案例、CRLB/相关矩阵、可见度和 3 幅图与报告一并封存。详细输出文件见 `manifest_sha256.json`。

M1 差分步长减半通过。M2 两组无 RF 代数闭合与同模积分复核通过，积分观测直接给冻结近似反演时膜厚与腔长未满足精确闭合门限。M3/M4 已完成实算和同定义重计，完整计数见汇总和报告。26,364 项冻结文件前后路径及 SHA-256 相同，Stage 2 输入历史签名 25,728 项匹配。两份旧 Markdown 已有的历史哈希差异记录于冻结核查。实机 L3 性能待实测。
