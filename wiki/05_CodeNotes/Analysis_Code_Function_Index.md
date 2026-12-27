---
type: code_note
status: reviewed
created: 2026-10-14
updated: 2026-12-27
sources:
  - ../../work/02_analysis_code/
  - ../组会汇报/notes.md
tags: [code-index, simulation, inverse, GPU, maintenance]
---

# analysis_code 完整代码功能索引

## 2026-12-27 · 405–905 nm 多波长相移干涉 Optiland 0.6.1 三维光机、公差与第二层接口套件 `v2`（独立 L2 终审附条件通过：`visnir_405_905_optiland_3d_20261225_v2`）

代码路径相对 `work/02_analysis_code/visnir_405_905_optiland_3d_20261225_v2/`，输出路径相对 `work/04_results_and_datasets/visnir_405_905_optiland_3d_20261225_v2/`，正式 L2 评估报告见 `wiki/04_Experiments/VisNIR_405_905_Optiland_3D_Optomechanical_20261227_Report.md`。本套件在归档 Optiland `0.6.1`（`external_fts_high_throughput_optiland_20261208_v2/runtime/site-packages`）单线程 CPU 环境下闭环条目 51 四项阻断项，含首轮 136 项清单（`ca2e90e1...`）与二阶段取证补遗 `provenance_followup/` 140 项清单（`74238709...`），经条目 53 独立只读终审**附条件通过 L2**（注：统一只读验真入口为 `provenance_followup/seal_followup.py verify`；原 `runtime_lock.py` 首轮重建存在未定义 `began` 缺陷已记入报告附录；登记本索引前原代 `wiki/` 快照已通过只读验真，原 `v1` 目录只读保留未动）。

| 文件 | 功能与调用入口 | 输入、依赖与输出 | 验证与边界备注 |
|---|---|---|---|
| `runtime_lock.py` / `dependency_probe.py` | 锁定归档 Optiland `0.6.1`、单线程 BLAS、`NUMBA_CACHE_DIR` 隔离、冻结基线快照与依赖探针 | 冻结目录与运行库 → `runtime_environment_lock.json`、`runtime_dependencies_{optics,stage}.json`、`execution_logs/` | `0.6.1` 源码树 SHA `0b2b8efc...`；注 `snapshot_before` 重建缺 `began` 定义 |
| `config_and_base.py` / `host_optiland_3d.py` | 18+1 波长（400–905 nm）、HPFS 7980 色散与改折返光胶立方体三维展开/物理坐标双模型（含 `405 nm/OD5` 与 `B2 0.5 mm` 窗） | 冻结基线与材料参数 → 追迹核心对象与矢量偏振接口 | 展开 vs 物理坐标最大光程差 `1.99e-13 mm`（至 BS 出射面） |
| `spectrometer_3d.py` / `spectral_audit.py` | 1200 线/mm 原生 `PlaneGrating` + 环面镜三维光谱仪、4,096 共样中心差分色散、统一二维像窗二阶衍射与焦面前 1 mm 分段 `LP550` 核验 | 光源/滤片表与五芯几何 → `spectrometer_response.npz`、`m2_spectrometer_{channels,second_order}.csv` | 898 nm 色散 `0.14458 mm/nm`（步长差 `1.19e-9`），同窗二阶 `13.3%–21.0% → ~2e-6` |
| `laser_combiner_3d.py` | 八线激光合束前端 `FS`（7 级二向色镜）与 `F1`（双支路光纤 + 单片二向色镜）共同 OAP2 入面配准与 200 组三档公差 | 共同 OAP2 参考面与 6-DoF 扰动 → `laser_oap2_alignment.json`、`m2_laser_combiner_*` | F1 名义跨度 `0.377 µm`、中档 `5.83 µm`；FS 需最高 `4.46 mm` 逐线补偿 |
| `run_m1_m2_m3.py` / `run_m4_m5_m6.py` | 执行 M1（成像/收敛/AOI）、M2（偏振/通量账本）、M3（凸包净空）、M4（100 组公差 + 1024² 衍射含跨四波长固定姿态）、M5（鬼像/PZT 6·4·32 步/旧 HSQ 对照） | 主机与后端模型 → `m1–m5` 全部 CSV/JSON | 实体净空 `2.874 mm`、四主类 `2.447 mm`、TO-18 `0.600 mm` 单列 |
| `build_contract.py` / `check_contract.py` | 组装并自检标准化 55 键第一层传递契约（含两臂独立复传递、显式 `roi_to_core_map`、全 5 芯 LSF、M4 固定姿态与步级算子） | M1–M5 实算结果 → `optical_transfer_contract_405_905_v2.{npz,json}`、`contract_selfcheck.json` | 55 键逐项对账通过；绝对幅值与鬼像数组尚未接入完整第二层 |
| `stage_models.py` / `layer2_contract_adapter.py` / `run_layer2_gate.py` / `score_film_redline.py` / `retry_thermal_fit.py` | 对接现行 4L PMMA（口径 II）Stage B 模型，执行单位退化、双路线无噪闭合、4 试样正负双窗差温三机制双门槛扫描及隔离注入 | v2 契约 + Stage B 冻结标定与材料 → `layer2_gate_*.json`、`layer2_injections_*.csv`、`pmma_thermal_*` | 退化 `<6e-15`、闭合 `<5e-12 nm`；4b 纯空间串扰 `5.96 nm`；`5a` 两重试点已留档 |
| `make_figures.py` / `write_results.py` / `seal_manifest.py` / `verify_readonly.py` / `REPRODUCE.md` | 生成 5 幅 300 dpi 图件（含防遮挡检测）、数据摘要 `RESULTS.md` 与首轮 136 项封存 | 全套结果 → `figures/fig1–fig5.png`、`RESULTS.md`、`audit_summary.json`、`manifest_sha256.json` | 注：新增 `provenance_followup/` 后根目录 `verify_readonly.py` 由下条统一入口替代 |
| `provenance_followup/{replay,run_production,compare_replay,gate_tables,seal_followup}.py` | 二阶段生产前全依赖快照（37,222 + 3,389 项）、24 阶段隔离复现、74 项逐文件比对及**双代统一禁写只读验真入口**（`seal_followup.py verify`） | 首轮封存与冻结依赖 → `provenance_followup/{PROVENANCE_REPORT.md,BLOCKER_CHECKS.md,replay_after.json,followup_manifest_sha256.json}` | 24/24 退出 `0`，65 字节一致/2 计时差/6 末位差/1 文本差，双代只读验真退出 `0` |

## 2026-12-25 · 多波长相移干涉联合压力（Tier-2）10 因素双向消融归因套件（`visnir_tier2_noise_ablation_20261225_v1`）

代码路径相对 `work/02_analysis_code/visnir_tier2_noise_ablation_20261225_v1/`，输出路径相对 `work/04_results_and_datasets/visnir_tier2_noise_ablation_20261225_v1/`，归因结论已整合写入正式报告 `wiki/04_Experiments/VisNIR_Grating_vs_Eight_Laser_Screening_20261223_Report.md`（§2.2、§3.5、§4、§5）。本套件只读复用 `visnir_stage_b_screening_20261223_v2` 的观测核、求解核、48 真值、校准 CSV 与冻结 Cholesky 散斑因子，完成 2,496 份公开观测 / 4,992 套盲拟合与 7,640 项全量封存（`manifest_sha256.json` 自身 SHA-256 `2fa73a27...`，上游 5,946 项文件 0 改动），已通过主控独立 L2 内审（尚未送外部审稿）。

| 文件 | 功能与调用入口 | 输入、依赖与输出 | 验证与边界备注 |
|---|---|---|---|
| `design.py` | 事前登记 10 项消融因子 + 3 ppm 共模对照、排序/并列与前三项选择规则 | 上游协议与常量 → `registered_design.json`、`plan_{anchor,singles,top3}.json` | 先于观测冻结排序与门槛规则 |
| `worker.py` | 单分片观测生成与角色隔离盲求解子进程（复用 `20261223_v2` 观测/求解核） | 排程 JSON、真值库、校准 CSV、Cholesky 因子 → `observations/*.npz`、`fits/*.json` | 继承白名单审计钩子与单线程 BLAS 校验 |
| `grading.py` | 现行统一达标标准（`<1 nm / <0.002° / ≤2.5 nm / <5 nm`）与唯一主导失效分类 | 拟合与真值 → 逐例评分字典 | 全分母保留；旧触边仅单列诊断 |
| `audit.py` | 上游前后快照、`G_anchor` 位级锚点对齐、`G_replay` 8 例逆序重放、封存与清单复验 | 观测/拟合封存与上游目录 → `G_anchor_*.json`、`G_replay.json`、`frozen_input_audit.json`、`manifest_sha256.json` | 锚点与重放最大差均 `0.0`，7,640/7,640 零偏差 |
| `summarize.py` | 4,992 条评分汇总、Wilson CI、精确 McNemar 检验、10,000 次分层配对自举与空气折射率拆解 | `fits/*.json` 与真值 → `case_scores.csv`、`combination_summary.csv`、`factor_rankings.csv`、`top5_failure_decomposition.csv`、`interaction_and_top3.json`、`air_split_paired.csv` | 主控独立重算 104 组 / 4,992 行 0 偏差 |
| `figures.py` | 绘制 3 幅 300 dpi 直白中文科研图件并执行自动化文字/图例防遮挡审计 | 汇总 CSV/JSON → `figures/fig1–fig3.png`、`figure_layout_audit.json` | 3 幅图均 0 碰撞、0 出界、0 图例遮挡 |
| `ablation_report.py` | 生成工程结果摘要表 `RESULTS.md` | 汇总 CSV/JSON → `RESULTS.md` | 数据事实层汇总；决策型正式报告由主控独立撰写 |
| `run.py` / `REPRODUCE.md` | 分阶段与全量驱动入口（`anchor / ablation / report / all / manifest-check`）与复现文档 | 命令行参数（`--shards 8`）→ `invocation.json`、`execution_logs/` 与全量封存 | `sys.dont_write_bytecode=True`，0 `__pycache__` |

## 2026-12-23 · 多波长相移干涉 阶段 B v2（正式 L2 验收通过，附局部舍入补验例外）：确定性 Cholesky 散斑、M3 协方差配平与全链路封存套件（`visnir_stage_b_screening_20261223_v2`）

代码路径相对 `work/02_analysis_code/visnir_stage_b_screening_20261223_v2/`，输出路径相对 `work/04_results_and_datasets/visnir_stage_b_screening_20261223_v2/`，正式报告（按新版 `report_guidelines.md` 重构整合版，含事项 45 四项勘误）见 `wiki/04_Experiments/VisNIR_Grating_vs_Eight_Laser_Screening_20261223_Report.md`（原 `VisNIR_vs_5aK8_StageB_Screening_20261223_v2.md` 与 `VisNIR_vs_5aK8_StageB_Screening_20261223_v2_L2_Acceptance_And_Errata.md` 已于 2026-12-23 按事项 46 e290 由新版报告替代并逐文件删除；原 5,946 项发布清单中仅该旧报告路径被替代，`work/` 下全部代码/数据/图件零改动）。本版 5,946/5,946 清单（自身 SHA-256 `9b7bcd30...`）与 6,013 项科学/历史基线零偏差，经 `光学仿真审核专家` 条目 45 独立终审**通过正式 L2 验收（限冻结模型内 `n=48` 工程筛选，签认末端协方差矩阵尺度舍入补验为本版局部例外）**；原冻结清洁入口 `run_clean.py` 登记为退出码 `1`，事后恢复脚本 `verify_roundoff_recovery.ps1` 经独立仓外复验登记为退出码 `0`。

| 文件 | 功能与调用入口 | 输入、依赖与输出 | 验证与边界备注 |
|---|---|---|---|
| `stage_b_config.py` | 四版历史清单冻结校验、共用协议常量与 SHA-256/Wilson 工具 | 历史 `942/473/396/4,079` 清单与共享登记 → `pre_snapshot.json` / `post_snapshot.json` / `scientific_frozen_inputs.json` | 6,013 项前后及磁盘 0 变更 |
| `build_inputs_and_protocol.py` | 生成 405 nm/OD5 UV 预算、5 份名义函数采样校准 CSV、6 组冻结下三角 Cholesky 散斑因子与可执行协议并前置冻结 | 冻结源谱与材料常数 → `inputs/*`（含 `speckle_4d_factors.npz`）、`protocol_stage_b_exec_v3.json`、`code_and_inputs_freeze.json` | 注：L347–349 历史 `16/1` 注释已过时，正式封存为 `40/10/2` 子帧 |
| `gen_truth_vault.py` | 进程 1：生成 48 底层独立真值与合成 `P2p0` 先验，并在全部观测前输出全绑定承诺 | 种子与冻结代码/协议/输入 → `private_truth_vault/`、`truth_commitment_pre_obs.json` | 绑定全部 11 份 `.py` 源码、协议、输入包、种子与前快照 |
| `observe_stage_b.py` | 进程 2：Simpson 原始帧观测、实际线性协方差传播、M3 双轨 `brentq` 精确协方差配平与私库逐例扰动归档（支持 `--batch/--shard/--overwrite/--seal`） | 真值库、冻结 Cholesky 因子、硬件参数 → 1,344 份 6 字段白名单 `observations/*.npz`、`private_truth_vault/realized_perturbations/`、`observation_seal*.json` | 0 跳过；`same8` 24/24 ≤ `3.96e-13`，异网格 48/48 ≤ `2.66e-15` |
| `G_replay.py` | 独立逆序/乱序跨调用顺序复算门禁 | 封存观测、真值与冻结因子 → `replay_tier0_verification.json`、`replay_verification.json` | T0 4 例 + B 14 例共 36 次重放，6 字段最大绝对差 `0.0` |
| `csv_response_kernel.py` | 纯 CSV 表格 `CubicSpline` + GL/Chebyshev 复 RF 解算核 | 5 份封存校准 CSV → 复预测 | T0-C2 8/8 闭合，B 抽检 138 例积分加密差 ≤ `6.05e-12` |
| `solve_stage_b.py` | 进程 3：分片盲解、运行期 `sys.addaudithook` 独立探针（12 拒绝 + 2 公开读放行）、DE/TRF 与 Top-3 候选记录 | 白名单 `observations/*.npz` → `fits/*.json`、`fits/isolation_probe_{tier0,stage_b}.json`、`fits/fit_seal*.json` | 缓存与拟合绑定源码 SHA-256，双探针磁盘分离不覆写 |
| `score_stage_b.py` | 进程 4：磁盘双探针核验、每批 5/5 单字节内存篡改拒收、全分母联立评分、M3 协方差审计与分层配对推断 | 两批封存与真值库 → `scores_*`、`paired_inference_stage_b.json`、`role_isolation_and_tamper.json` | 1,680 条评分 / 54 组汇总双向独立复算 0 偏差 |
| `render_figures_and_manifest.py` | 渲染 5 幅 300 dpi 科研图件与 5,946 项 SHA-256 全量封存 | 评分汇总与全目录产物 → `figures/fig1–fig5.png`、`manifest_sha256.json` | 图 1 图例移至横轴外无遮挡，图 2b 准确标注 `max-5ROI` |
| `verify_and_report.py` / `run_clean.py` / `REPRODUCE.md` | 清洁单次顺序总控入口、末端全量自检与报告生成 | 全链路子进程 → `execution_logs/*.json`（44 步成功、末端 1 步在 QTH ID 06 旧逐元素判据失败，退出码 `1`） | 原始失败日志完整保留，0 跳过 |
| `verify_roundoff_recovery.ps1` | **事后隔离舍入补验恢复入口**：`powershell -NoProfile -ExecutionPolicy Bypass -File work/02_analysis_code/visnir_stage_b_screening_20261223_v2/verify_roundoff_recovery.ps1` | 保持全部冻结 `.py`/观测/拟合/评分原字节不变，改按矩阵最大绝对元素归一复核 1,296 例协方差并补跑后续断言 → **写入目标：** `selfcheck_verification.json`、`wiki/04_Experiments/VisNIR_vs_5aK8_StageB_Screening_20261223_v2.md`、`verification_recovery_invocation.json` | 条目 45 独立仓外复验确认**退出码 `0`**，最大矩阵归一差 `6.24709e-16 < 8ε`，获签认为本版正式 L2 局部例外 |

## 2026-12-23 · 多波长相移干涉 阶段 B（降级登记，含独立终审勘误）：4L PMMA 零紫外双路线 `n=48` 工程筛选套件（`visnir_stage_b_screening_20261222_v1`）

代码路径相对 `work/02_analysis_code/visnir_stage_b_screening_20261222_v1/`，输出路径相对 `work/04_results_and_datasets/visnir_stage_b_screening_20261222_v1/`，重构整合版历史评估（含事项 43 终审驳回与全部勘误）见 `wiki/04_Experiments/VisNIR_Grating_vs_Eight_Laser_Screening_20261222_Historical_Assessment.md`（原 `VisNIR_vs_5aK8_StageB_Screening_20261222_v1.md` 与 `VisNIR_vs_5aK8_StageB_Screening_20261222_v1_Audit_Errata_20261223.md` 已于 2026-12-23 按事项 46 e290 由新版评估替代并逐文件删除，`work/` 下全部代码/数据/图件零改动）。本版 4,079/4,079 清单与 1,929 项科学基线零偏差，但经条目 43 独立终审驳回正式 L2 验收（已知代码/流程边界：`observe_stage_b.py` M3 仅配平名义 $N_{\mathrm{mod}}$ 未配平协方差、`4b` 散斑 `eigh` 存在数值重本征值复算基漂移且缺 `--overwrite` 全量重跑留痕、T0 与 B 共用 `isolation_probe.json` 致文件覆写、校准 CSV 由观察端同名义解析函数采样生成）；经 sasage 拍板保留原封存降级登记为限定模型内 `n=48` 工程筛选参考并转入台架 L3 实测。

| 文件 | 功能 | 接口或输入 | 输出 |
|---|---|---|---|
| `stage_b_config.py` | 4L PMMA 口径 II 常量、严格零紫外波长/硬件配置、冻结输入快照校验与清单工具 | 历史 942/473/396 清单及 1,929 项基线 | `scientific_frozen_inputs.json` |
| `build_inputs_and_protocol.py` | 生成 405 nm/OD5 UV 预算、5 份名义函数采样校准 CSV、4D 散斑核 PSD 校验、可执行协议与排程 | 冻结材料/器件参数与 A-v2 设计 | `protocol_stage_b_exec_v2.json`、`inputs/*`（含 5 CSV） |
| `csv_response_kernel.py` | 基于 5 份校准 CSV 的 CubicSpline + GL/Chebyshev 复 RF 解算核（ROI 共享批量化） | `inputs/*.csv`、公开观测网格 | 复预测（T0 加密差 $\le 6.08\times 10^{-12}$） |
| `gen_truth_vault.py` | 进程 1：生成 48 底层独立真值库、合成 `P2p0` 先验并输出前置真值承诺（未绑最终代码/输入） | 种子 `2026122201` 与冻结真值域 | `private_truth_vault/`、`truth_commitment_pre_obs.json` |
| `observe_stage_b.py` | 进程 2：Simpson 原始帧观测器（含 40/10/2 聚合分帧、`LEVELS[tier-1]` 扰动、15 子流与 4D 散斑；注意 `eigh` 基漂移与 M3 仅配平名义 $N_{\mathrm{mod}}$） | 真值库、输入包、协议 | `observations/*.npz`（6 字段白名单）、`observation_seal*.json` |
| `solve_stage_b.py` | 进程 3：运行期 `sys.addaudithook` 拒绝默认探针、DE+TRF 盲拟合（`A01` 与复用观测 `P2p0`；注意 T0/B 共写 `isolation_probe.json`） | 白名单 `observations/*.npz`、5 份校准 CSV | `fits/*.json`、`fit_seal*.json`、`isolation_probe.json` |
| `score_stage_b.py` | 进程 4：封存与 5 项内存单字节篡改拒收校验、全分母联立评分与 10,000 次分层配对 bootstrap / McNemar / Holm | 封存链与真值库 | `scores_*.{csv,json}`、`paired_inference_stage_b.json`、`role_isolation_and_tamper.json` |
| `render_figures_and_manifest.py` / `REPRODUCE.md` | 渲染 5 幅 300 dpi 图件（注：图 1 末组图例遮挡、图 2b 为 `roi5_max`）、4,079 项 SHA-256 封存与复现说明 | 全量汇总与结果文件 | `figures/fig1–fig5.png`、`manifest_sha256.json` |

## 2026-12-22 · 多波长相移干涉 阶段 A-v2：零紫外样品面预算、校准核闭合、三角色隔离与阶段 B 协议（`visnir_zero_uv_tier0_v2_20261222`）

代码路径相对 `work/02_analysis_code/visnir_zero_uv_tier0_v2_20261222/`，输出路径相对 `work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/`，正式报告见 `wiki/04_Experiments/VisNIR_ZeroUV_Tier0_V2_Signoff_20261222.md`。L2 阶段 A-v2 产物（396/396 清单、1,532 项科学基线经主控与审核专家条目 41 独立复核零偏差；sasage 特批带 3 项精准补丁直接并入阶段 B 执行）。

| 文件 | 功能 | 接口或输入 | 输出 |
|---|---|---|---|
| `public.py` / `seal.py` | 公开光学核、标定模型、角色胶囊与 1,532 项历史冻结快照校验 | 上游 A-v1 `common.py`、旧 942/473 清单 | `scientific_frozen_inputs.json`、`capsule_public.json` |
| `v1_spectral.py` | V1 200–1100 nm 亚 400 nm 预算、剔除 `RLT850` 后严格目录区间穷举选波 | A-v1 设计库与商用 SKU 规格 | `uv_budget_*`、`cw_sku_evidence.csv`、`cw_reoptimized.json` |
| `observer.py` | 独立观测进程：Simpson 原始帧（116 例）、6 字段白名单 NPZ 与真值承诺封存 | 独立 `OBS_MASTER_SEED` | `observations/`、`scoring_only/truth_private.json`、`observation_seal.json` |
| `calibrated.py` | 独立 Gauss-Legendre + Chebyshev 子区间（中心 $\pm 1.05\ \mathrm{nm}$ 内 $\le 0.32\ \mathrm{nm}$）复 RF 响应核 | 公开标定参数与观测网格 | 复预测（全 116 例加密差 $\le 3.51\times 10^{-13}$） |
| `solver.py` | 盲求解进程：运行期 `sys.addaudithook` 拒绝默认探针、DE+TRF 多起点与公开残差重搜、支持 `--shard` | 仅白名单只读 `observations/*.npz` | `fits/*.json`、`isolation_probe.json`、`fit_seal.json` |
| `scorer.py` | 独立评分进程：先验封存与 4 项内存单字节篡改拒收，再开封真值评分 | `observation_seal.json`、`fit_seal.json`、`truth_private.json` | `scores_*.{csv,json}`、`role_isolation_and_tamper.json` |
| `revise_capsule.py` / `revise_capsule_v2.py` | 保留观测者原始封存并绑定修复后核/求解器胶囊 | 观测者原始封存 | 更新后的 `capsule_public.json` / `observation_seal.json` |
| `build_protocol_stage_b.py` / `publish_v2.py` / `REPRODUCE.md` | 生成阶段 B 冻结协议、4 幅 300 dpi 图件、396 项 SHA-256 清单与复现说明（另含 `*_initial.py` / `*_pre_fix.py` 留痕） | V1–V4 全量结果 | `protocol_stage_b_frozen.json`、`figures/fig1–fig4.png`、`manifest_sha256.json` |

## 2026-12-21 · 多波长相移干涉 阶段 A：严格零紫外（`≥405/413 nm`）整改、统一子集重选与 4L PMMA 双路线 Tier-0 验证（`visnir_zero_uv_tier0_remediation_20261221_v1`）

代码路径相对 `work/02_analysis_code/visnir_zero_uv_tier0_remediation_20261221_v1/`，输出路径相对 `work/04_results_and_datasets/visnir_zero_uv_tier0_remediation_20261221_v1/`，正式报告与旧版勘误见 `wiki/04_Experiments/VisNIR_ZeroUV_Tier0_Remediation_20261221_v1.md`。L2 阶段 A 产物（473/473 清单与 123 项科学输入经主控及审核专家复核零偏差；条目 39 裁决条件 1 附条件通过、条件 2 Tier-0 整体待阶段 A-v2 校准核补验）。

| 文件 | 功能 | 接口或输入 | 输出 |
|---|---|---|---|
| `common.py` | 科学冻结输入与共享 Wiki 登记分列快照（`before`/`after`） | 历史源码、材料、审稿附件与共享登记 | `scientific_frozen_inputs.json` |
| `kernel.py` | `Nominal.eval` 独立 Gauss-Legendre 谱积分与预收缩线性解调核 | 公开光谱、PZT、参数、冻结 TMM | 复观测（80/112 与 1152/1536 节点加密复核） |
| `design.py` / `physical_power.py` | 严格零紫外（≥405/413 nm）子集专用功率/电路归一化重选、二向色镜加权效率及亚 400 nm 谱翼敏感性 | 旧 C1 库（删 375 nm）、6 配方、S1337 响应 | `designs.json`、`designs_summary.csv`、`shortwave_center_sensitivity.csv`、`physical_power_sensitivity.json` |
| `adjust_design.py` | R1 四项配对反事实误差传播、898/905 nm 等 FWHM RF Etalon 相干线型与旧 942 项清单回读复核 | 旧 G1/波长/清单 | `r1_error_propagation.csv`、`r1_channel_counterfactual.csv`、`etalon_coherence.csv`、`old_manifest_recheck.json` |
| `observe.py` / `verify_numerics.py` | 独立 Simpson 原始帧生成（4b 公共 6 步 PZT + 非对称像素 LSF；5a 逐线 4 步 PZT + 多纵模/Lorentzian 翼/有限消光）、白名单 NPZ（移除 `opd_true_nm`）及波长/波数域积分自检 | `designs.json`、种子 | `observations/*.npz`、`observation_seal.json`、`scoring_only/`、`numerical_audit.json` |
| `solve.py` / `score.py` / `diagnose.py` | DE+TRF 盲拟合（分列 DE 预算与 TRF 接受终态）、封存后评分及同模未闭合真值点诊断 | 封存观测与拟合 | `fits/*.json`、`fit_seal.json`、`t0_review_*.csv/json`、`nominal_kernel_truth_*.csv/json` |
| `publish.py` / `REPRODUCE.md` | 生成 4 幅 300 dpi 图件、封存校验 473 项 SHA-256 清单与复现说明 | 全模块输出 | `figures/fig1–fig4.png`、`manifest_sha256.json` |

## 2026-12-21 · 多波长相移干涉 定向 L2 复核：宽狭缝 Vis-NIR/Pure-NIR、先验宽度扫描与商用 CW 激光网格（`visnir_prior_commercial_laser_20261221_v1`）

代码路径相对 `work/02_analysis_code/visnir_prior_commercial_laser_20261221_v1/`，输出路径相对 `work/04_results_and_datasets/visnir_prior_commercial_laser_20261221_v1/`，正式报告见 `wiki/04_Experiments/VisNIR_WideSlit_PriorSweep_CommercialLaser_20261221_v1.md`。L2 数值验证，942/942 产物指纹原样保留不变（注：旧 G1 中 `GH-20` 相对精细积分最坏实测差为 `4.42e-10`；旧 M3 穷举全局最优限固定池权重；旧 C1 含 `375 nm` UVA；完整勘误见上条 `visnir_zero_uv_tier0_remediation_20261221_v1`）。

| 文件 | 功能 | 接口或输入 | 输出 |
|---|---|---|---|
| `common_unified.py` | 统一 4L PMMA（8P）与 5L BARC（9P）口径 I/II 光学模型、`IntegratedCavityGH`（20 节点 GH 精确四步解调）、全 Tier-1 闭环 PZT 采集器、盲求解器与 `v4_geom_nobhit` 评分 | 只读复用冻结 `pmma_baseline` / `barc_phys` / `v4` | 物理前向、求解与 118 项冻结审计 |
| `m1_design_and_gates.py` | 6 配方 Minimax 鲁棒 E-opt 选波、离散商用库 C1/C2 穷举全局最优核验、2% 边/97%T/99%R 级联二向色镜效率及 Gate G1/G2 | `common_unified.py` | `m1_m3_designs.json`、`m1_m3_design_summary.csv`、`l2_gate1/2_*.csv` |
| `run_m1_m3_blind.py` | M1（140 例）与 M3（144 例）三阶段防泄漏盲评（`observe`/`solve`/`score`），支持并行与原子断点续跑 | `m1_m3_designs.json` | `m1_m3_4layer_*.csv`、`m1_barc_5layer_*.csv`、`m1_m3_summary.json` |
| `run_m2_prior_sweep.py` | 复用 M1 封存观测执行 $\sigma_{\mathrm{prior}}\in\{0.5,1,2,3,5,\infty\}\ \mathrm{nm}$ 同方向配对 MAP 扫描 | M1 封存观测 | `m2_prior_sweep_4layer/5layer_*.csv`、`m2_prior_sweep_summary.json` |
| `generate_figures_and_audit.py` / `REPRODUCE.md` | 生成 4 幅 300 dpi 图件、执行冻结输入终检与 942 项 SHA-256 封存及复现说明 | M1–M3 全模块结果 | `figures/fig1–fig4.png`、`frozen_input_hashes.json`、`manifest_sha256.json` |

## 2026-12-16 · 多波长相移干涉 并行 A 线：PMMA 跨配方迁移与近红外可行性（`pmma_wavelength_transfer_and_nir_20261216_v1`）

代码路径相对 `work/02_analysis_code/pmma_wavelength_transfer_and_nir_20261216_v1/`，输出路径相对 `work/04_results_and_datasets/pmma_wavelength_transfer_and_nir_20261216_v1/`，正式报告见 `wiki/04_Experiments/PMMA_Wavelength_Transfer_And_NIR_Feasibility_20261216_v1.md`。L2 数值验证，主控独立复核 980/980 产物指纹与 27,283 项冻结输入零改动。

| 文件 | 功能 | 接口或输入 | 输出 |
|---|---|---|---|
| `pmma_baseline.py` | PMMA Sultanova 2009、口径 I/II 材料（Cu/TiO₂/C79-80）、Si/InGaAs 探测代理及有序层接口 | 冻结 v2–v4、references/ | 物理模型与辐射前向 |
| `designs.py` | M0 闭合、A1 六配方选波与 72 组有向迁移、A2 鲁棒选波及 B 四窗口 16 套设计 | `pmma_baseline.py` | `m0.json`、`a1_*.csv`、`a2_design_metrics.csv`、`b_designs.csv`、`b_proxy_sensitivity.csv` |
| `blind.py` | 分离式采集/盲反演/开封评分流水线（M0、A2 24 组配对、B 400 观测 800 分支） | `design_a.json`、`design_b.json` | `blind_m0/`、`blind_a2/`、`blind_b/` 逐例 CSV 与汇总 |
| `etalon_figures.py` | 3 mm RF 窗 96 组 Etalon 加密积分及 4 幅 320 dpi 对比图 | M0/A1/A2/B 数据 | `b_etalon.csv`、`fig1`–`fig4` PNG |
| `rf_spacing.py` / `detector_audit.py` / `material_projection.py` / `fetch_references.py` | 精确相位 FSR 核查、PDF 矢量探测器响应复核、材料代理一阶投影及外部数据表拉取 | 厂商数据表与设计集 | `b_rf_spacing.csv`、`b_detector_*.csv`、`b_proxy_local_projection.csv` |
| `freeze.py` / `audit_delivery.py` / `audit_vis400_report.py` / `report.py` / `REPRODUCE.md` | 27,283 项冻结前后快照、980 项 SHA-256 封存自检、报告生成与复现说明 | 全模块产物 | `frozen_input_hashes.json`、`manifest_sha256.json`、`delivery_selfcheck.json` |

## 2026-12-16 · 多波长相移干涉 专项：PMMA+BARC 5 层膜 9 参数对比版（`pmma_barc_9p_compare_20261216_v1`）

代码路径相对 `work/02_analysis_code/pmma_barc_9p_compare_20261216_v1/`，输出路径相对 `work/04_results_and_datasets/pmma_barc_9p_compare_20261216_v1/`，正式报告见 `wiki/04_Experiments/PMMA_BARC_9Param_Comparison_20261216_v1.md`。L2 数值验证，主控独立复核 574/574 产物指纹与 115/115 冻结输入零改动。

| 文件 | 功能 | 接口或输入 | 输出 |
|---|---|---|---|
| `fit_barc.py` | 拟合 248–606 nm 典型有机 BARC 五振子正阻尼 K-K Lorentz 色散 | SciPy | 五振子参数 |
| `physics.py` / `audit.py` | 适配冻结 v4 13 路径 TMM 至 5 层 9 参、零厚度 BARC 全链退化与 HSQ 重放核验 | 冻结 v3/v4 | `Cavity` 与退化审计 |
| `design.py` | M1 12 套选波、BARC 遮挡反事实灵敏度、九参步长减半与 CRLB | `physics.py` | M1 设计与可辨识性数据 |
| `solver.py` / `run_cases.py` / `score.py` | 观测与拟合分进程封存（264 观测/断点）、464 条独立评分（含 `pass_geometry_v4` 与 `pass_geometry_roi_1nm`） | 封存 NPZ 与公开边界 | `m2/m3/m4_cases.csv`、`group_summary.json`、`wilson_summary.csv` |
| `figures.py` / `report.py` / `publish.py` / `REPRODUCE.md` | 3 幅 300 dpi 图件、中文报告渲染、115 输入与 574 产物 SHA-256 封存及复现说明 | M1–M4 结果 | `figures/01–03.png`、`frozen_input_hashes.json`、`manifest_sha256.json` |

## 2026-12-16 · 多波长相移干涉 并行 B 线：SLD+光谱仪+PZT 与多路窄带合束设计（`multiwavelength_source_arch_20261216_v1`）

代码路径相对 `work/02_analysis_code/multiwavelength_source_arch_20261216_v1/`，输出路径相对 `work/04_results_and_datasets/multiwavelength_source_arch_20261216_v1/`，正式报告见 `wiki/04_Experiments/MultiWavelength_SLD_Spectrometer_vs_Combiner_20261216_v1.md`。L2 数值验证，主控独立复核 35/35 产物指纹与 159/159 冻结输入零改动。

| 文件 | 功能 | 接口或输入 | 输出 |
|---|---|---|---|
| `pmma_baseline.py` | Sultanova PMMA 色散、`ComplexCavityModel8P_PMMA`、含光谱仪多子帧防饱和的 `simulate_acquisition_pmma` 与 8 参盲求解封装 | 冻结 v2–v4 | 共享 PMMA 物理/求解基线 |
| `module_a1_common_pzt_demod.py` | Opt250/Vis-NIR/NIR 三波段公共步进 PZT GLS 条件数、12 组零噪声闭合与闭环 PZT 盲反演 | `pmma_baseline.py` | A1 解调与闭合 CSV/JSON |
| `module_a2_spectrometer_resolution_etalon.py` | 光谱仪狭缝 0.02–0.50 nm 双向窗口、±1–±5 pm 波长标定与像元亚像素采样红线验证 | `pmma_baseline.py` | A2 分辨率与标定容差 CSV/JSON |
| `module_a3_sld_commercial_and_snr.py` | 商用 SLD 路线 4a vs 宽带 EQ-99X 光谱仪 4b SNR/满阱/散斑与全耦合盲反演对比 | `pmma_baseline.py` | A3 路线对比 CSV/JSON |
| `module_b1_combiner_optics.py` / `module_b2_narrowband_mc_and_matrix.py` | 等间距 `Opt250_Spaced15nm_K10`、二向色镜/反向光栅/光纤合束预算与模式 5a/5b 盲反演决策矩阵 | `pmma_baseline.py` | B1/B2 拓扑与决策矩阵 CSV/JSON |
| `generate_figures_and_manifest.py` / `REPRODUCE.md` | 绘制 4 幅 300 dpi 图、核验 159 冻结输入并封存 35 项 SHA-256 及复现说明 | A1–B2 产物 | `figures/fig1–fig4.png`、`frozen_input_hashes.json`、`manifest_sha256.json` |

## 2026-12-15 · 多波长相移干涉 v5 补算代码

代码路径相对 `work/02_analysis_code/sparse_wavelength_twoarm_optiland_20261215_v5/`，输出路径相对 `work/04_results_and_datasets/sparse_wavelength_twoarm_optiland_20261215_v5/`。版本 v5 补算，Python 3.12.4、Optiland 0.6.1、NumPy、SciPy、pandas、Matplotlib。除注明禁用的调试版外，已通过脚本执行或入口导入，分项 L2 边界见报告。多波长相移干涉 Opt250 双臂 v5 补充复核。改折返立方体 24 倍通过名义外包络及单管净空检查，16 倍单管干涉。平板旋转不变性反例最大 64.73 µm。600 nm 收紧 P95 下 24 倍最差接收 84.221%，邻道最大 0.258%。保留初版失败，整机未通过全部门禁。

| 文件 | 功能 | 接口或输入 | 输出 |
|---|---|---|---|
| `supp_guard.py` | 预检和封存|before、seal|supp_before.json、manifest_sha256.json |
| `supp_points.py` | 立方体独立点物|20000 或 60000|cube_points_*.csv |
| `supp_optics.py` | 三维双模电场和介质面|Beam、光线、界面|状态与界面账本 |
| `ray_power.py` | 端镜分芯逐射线通量|0 或 1、v3 谱|final_flux、final_rotation、final_bounds、final_interfaces 系列表 |
| `supp_flux.py` | 通量调试版|0 或 1|仅留历史，窗面分芯错误 |
| `supp_flux_valid.py` | 调试版存活掩码|0 或 1|supp_flux 系列表，分芯错误，禁用 |
| `supp_balance.py` | 逐面能量与群延迟|正式通量和分支表|supp_balance.csv、supp_temporal.csv |
| `supp_ghost.py` | 前后面与探测器四臂组合|0 或 1|supp_ghost、supp_ledger 系列表 |
| `supp_return.py` | 芯片、保护窗后面与 BS 输出面回返|两构型、三波长|supp_return.csv、supp_return_ledger.csv |
| `supp_mech.py` | 装配与单管复核|三维几何、封装|supp_mechanical.json |
| `supp_diff.py` | 真实组合排序和角谱衍射|poses.json|supp_mc.csv、supp_p95.json、supp_diff.csv |
| `supp_step.py` | 压电偏摆时序解调|14 波长、双 NA|supp_step.csv、supp_demod.csv |
| `supp_pair.py` | 物理坐标与展开法交叉比较|双臂点物|supp_pair.csv |
| `supp_figures.py` | 结果校验、最紧配对和补图|正式补算表|supp_top10.csv、图 5 和图 6 |

## 2026-12-15 · Opt250 双臂 v5

各文件均在 `work/02_analysis_code/sparse_wavelength_twoarm_optiland_20261215_v5/`，结果均在 `work/04_results_and_datasets/sparse_wavelength_twoarm_optiland_20261215_v5/`。表内文件名相对上述目录。版本 v5，Windows Python 3.12.4、Optiland 0.6.1、NumPy、SciPy、pandas、Matplotlib，参数与调用见同目录 REPRODUCE.md。各文件均已执行或经入口导入。多波长相移干涉 Opt250 双臂 v5。初始平板与立方体装配均未通过。改折返立方体 B2 24 倍在 20k 条件面源下最低联合接收率 96.73%，实体最小净空 0.980 mm。原布局完成 20k 与 60k 对照、100 组装配抽样、热漂局部反演及衍射和显式鬼像分支检查。整机未达全部 L2 门禁，未做 L3。

| 文件 | 功能 | 参数或输入 | 输出 |
|---|---|---|---|
| `base.py` | 依赖、输入审计与 K10|冻结 JSON、材料和源码|inputs_*.json |
| `trace.py` | 两臂与中继追迹|波长、NA、几何|RayBundle、二维坐标 |
| `nominal.py` | 初次名义追迹|0 或 1|nominal0.csv、nominal1.csv |
| `fast.py` | 名义复核与初算比对|0 或 1|nominal0.csv、nominal1.csv |
| `illum.py` | 照明旋转对照|柯勒参数与光源|illum.csv、geometry.json |
| `mechanics.py` | 球形初筛|照明、布局|clearance.json |
| `precise.py` | 抛物镜及方位扫描|照明和镜座|exact.json、azimuth.csv |
| `envelopes.py` | 节点包络检查|初版凸包|coverage.csv、end_to_end.csv |
| `tolerance.py` | 六自由度和偏摆|Sobol 射线及姿态|poses.json、tolerance.csv、visibility.csv |
| `control.py` | 立方体分支和主光线|姿态表|chief.csv、cube_ghost.csv、cube_fine.csv |
| `dispersion.py` | 八参局部映射|冻结模型、温度与板厚|dispersion.csv、jacobian.json |
| `diffraction.py` | 有限瞳卷积|公差表、姿态|diffraction.csv |
| `ghost.py` | 显式反射分支|倾角与反射率|ghost.csv |
| `wedge.py` | 楔板折射和内部反射|楔角、倾角|wedge.csv |
| `flux.py` | 主光线偏振和通量|v3 谱、名义结果|flux.csv |
| `fold.py` | 改折返三维追迹|波长、NA、几何|RayBundle、二维坐标 |
| `candidate.py` | 重新布局审计|改折返几何|candidate.json |
| `fold_check.py` | 改折返 20k 验证|改折返几何|candidate.csv、candidate_hits.csv |
| `geometry_model.py` | 候选凸包函数|倍率、构型|距离界与投影 |
| `hit_model.py` | 记录命中|面坐标和束|节点半径记录 |
| `source_check.py` | 照明重调焦复核|源、候选布局|refocused.json、source_check.csv、source_hits.csv |
| `new_control.py` | 改折返收紧公差|姿态表|new_chief.csv、new_ghost.csv、new_fine.csv |
| `review.py` | 汇总核验|各计算表|控制台指标 |
| `plots.py` | 初版制图|初筛及性能表|四图初稿 |
| `plots_final.py` | 交付制图|复核几何与性能表|fig1 至 fig4 PNG |
| `certify.py` | 依赖发现与封存|discover 或 seal|preflight.json、冻结及产物指纹 |
| `validate.py` | 正式复算|prepare、0、1、tools、final|预检表、verified_*.json |

## 2026-12-15 多波长相移干涉（`_v1–_v4`）与外置 FTS（`_v2`）全工况误差矩阵优化模板 Excel 导出（`_20261215_v1`）

仅属科研数据汇总与多 Sheet Excel 导出及一致性核验任务（`_20261215_v1`，全部上游冻结目录与参考模板保持零改动）。路径前缀为 `work/02_analysis_code/`；结果目录为 `work/04_results_and_datasets/sparse_wavelength_error_matrix_export_20261215_v1/`。运行环境为本机 Anaconda Python `3.12.4`（`openpyxl==3.1.2`、`pandas==2.2.2`），当前数据工程汇总与一致性验证为 **L1/L2**（自动化回读 `.xlsx` 零 `NaN`/`Inf`/错误、`2,010` 项数值与原始 summary JSON 最大绝对差 $9.095\times 10^{-13} < 10^{-9}$、`30` 项只读冻结输入运行前后 SHA-256 一致；底层物理结论保持原仿真 L2 数值验证边界）。

| 文件 | 功能、输入输出、哈希与验证状态 |
| --- | --- |
| `sparse_wavelength_error_matrix_export_20261215_v1/export_error_matrix_workbook.py` | 源码 SHA-256 为 `e9fc7624a7dc3a084b8d48a52d99181100d012e04eaa6ffa9bc11b562c33e6c8`。只读汇总外置 FTS `_v2` 与多波长相移干涉 `_v1–_v4` 共 `30` 项冻结输入（按 `2026-12-09` 严苛限值重算 FTS 联合接受率，统一输出中位数、$Q_{95}$、四膜层 $\mathrm{MAE}$、双轴倾角 $\max(\lvert\Delta\beta_x\rvert,\lvert\Delta\beta_y\rvert)$、$\lvert\Delta(\Delta Z_{\mathrm{arm}})\rvert$、跳纹率、触边率、仅几何/严苛七参通过率及 Wilson $95\%$ CI），使用 `openpyxl` 排版并导出 7-Sheet 工作簿 `VerificationB_and_FTS_Noise_Error_Matrix_20261215_v1.xlsx`（SHA-256 `3fb5dc99d1a8e37b005d727ca22b142fb7bab9c6f78df952ba69c891085d133d`），同时完成回读零错误与 `< 10^{-9}` 断言核验并生成 `frozen_input_hashes.json` 与 `manifest_sha256.json`；L1/L2 校验通过。 |
| `sparse_wavelength_error_matrix_export_20261215_v1/REPRODUCE.md` | SHA-256 为 `da971a479c3f88eefd412cdba5a069346aa633a69f5cad0919af94a0e67782b2`。记录运行环境、执行命令、只读输入、双口径统计定义、输出路径与 L1/L2 验证状态。 |

## 2026-12-11 多波长相移干涉 `_v3`：`0.05 nm` 黄金线宽离散光源硬件可行性与波长/线型容差全耦合核算（`_20261211_v3`）

仅属多波长相移干涉 硬件可行性与容差 L2 数值核算任务（`_20261211_v3`，`_v1`/`_v2` 及全部上游冻结基线零改动）。路径前缀为 `work/02_analysis_code/`；结果目录为 `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/`；正式报告见 `wiki/04_Experiments/Sparse_Wavelength_Hardware_Feasibility_20261211_v3.md`。运行环境为本机 Anaconda Python `3.12.4`（单线程 BLAS、`--workers 5`），当前验证等级为 **L2**（8 参 Jacobian 步长减半、`2×` 光谱积分网格加密收敛、洛伦兹截断窗口审计、零倾角/DC 闭合及 `60` 项冻结输入与 `25` 项本版产物指纹封存均通过；尚未开展实机光源线型定标与 Tier-2 全波场样本测试）。

| 文件 | 功能、输入输出、哈希与验证状态 |
| --- | --- |
| `sparse_wavelength_phase_shift_20261211_v3/common_baseline.py` | 源码 SHA-256 为 `b3e0fe6da61a88c19962b93c1b040a8b960b18f608983b7eea5f3703d6984b80`。提供 60 项冻结输入快照与一致性核验、8 参复模型 `ComplexCavityModel8P`、多线型解析/数值相干包络 `coherence_envelope`（含 `Gaussian`、`Triangular`、`Lorentzian`、`Lorentzian_win25`、`SuperGaussian_n4`）、`rf_slab_effective_reflection`、含 `eta_mono` 的 `Port1Radiometry`、双口径 `score_params` 与 `wilson_ci_95`；L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v3/lineshape_and_forward_v3.py` | 源码 SHA-256 为 `58c4f5a237cfd8fb74dc5a0778dea8134fb841790c01d4798db0c88fbddc916c`。实现 5 线型归一化积分网格 `lineshape_quadrature_grid`（支持 `grid_refine=2`）、`measure_fwhm_nm`、全物理前向 `simulate_pzt_acquisition_v3`（支持 $\eta_{\mathrm{mono}}$、真实波长偏移 `wl_offset_nm`、非高斯线型、脉冲 `RIN` + 监测与光纤复散斑）及 8 参盲求解器 `solve_blind_sparse_8p_v3`（严格收敛筛选、`success/status/fallback` 记录及 `include_floor_reweight_control`）；L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v3/m1_h1_eq99x_pareto.py` | 源码 SHA-256 为 `f3f6ba516e49a116abade462b64a92f44a0a95228b0d2654d6efa0e7db08d887`。完成路线 H1 $\eta_{\mathrm{mono}}\times T_{\mathrm{tot}}$ 线性 8 参 CRLB 扫描与读出噪声拐点定位，以及 160 组全耦合 8 参盲反演（含 `C3_floor001` 重加权拆解与 FTS 口径分歧统计），输出 `m1_h1_pareto_summary.json`、`m1_h1_crlb_grid.csv` 与 `m1_h1_mc_cases.csv`；L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v3/m2_tolerance_and_lineshape.py` | 源码 SHA-256 为 `0263ccef3ce02b9447259fd957f352d71e9fa15307f1b46c90bf8895720d06dd`。执行 `2×` 光谱积分网格加密检验（$\le 7.315\times 10^{-7}$）、洛伦兹截断窗审计、476 组波长系统/随机偏差与线宽失配容差扫描及 4 种 `0.05 nm` 线型 RF Etalon 泄漏与包络适配反演，输出 `m2_tolerance_summary.json`、`m2_tolerance_all_cases.csv` 与 `m2_rf_etalon_suppression.csv`；L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v3/m3_h2_rin_speckle.py` | 源码 SHA-256 为 `0246333968353d5fd708ce17498c4b3e5bec2e48da8d66fa5e1d51159b4fb508`。计算 `Ø200 µm, NA=0.0125` 多模光纤模数 $M_1/M_2$ 与散斑对比度，并执行 400 组 H2 脉冲 `RIN`（无监测 vs 16-bit 监测）与多模光纤散斑 vs 自由空间方案 B 全耦合 MC，输出 `m3_h2_rin_speckle_summary.json`、`m3_h2_mc_cases.csv` 与 `m3_mmf_speckle_modes.csv`；L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v3/m4_hardware_matrix.py` | 源码 SHA-256 为 `aa7c569588dad9578cd59eaf5e0f8a0ec34dfdf5eb1b343c8db6f135a78af5e0`。补充 `NUV300_Dopt_K10` 40 组 8 参全耦合基准并汇总 H1/H2/H3 `7` 条工程路线总决策矩阵，输出 `m4_hardware_decision_matrix.json`、`m4_hardware_decision_matrix.csv` 与 `m4_nuv300_cases.csv`；L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v3/generate_figures_and_manifest_v3.py` | 源码 SHA-256 为 `093f9d28a1e8eecec32129c2b0696094bb42d455a7efe50e65da79c5d2a5ea44`。绘制 `4` 幅硬件对比图，复核 `60` 项冻结输入并封存 `8` 项代码与 `17` 项产出 SHA-256 至 `manifest_sha256.json`；L1/L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v3/REPRODUCE.md` | SHA-256 为 `3557cd91ca57d3643f325118e50cc90afbcfbbc89b8e3d6ff2416e7e5342d6b6`。记录运行环境、执行命令、物理口径、随机种子与审稿门禁落实细节。 |

## 2026-12-11 多波长相移干涉 `_v2`：未知参考臂零位 8 参数与 `0.05 nm` 有限线宽 RF 窗全耦合压力测试（`_20261211_v2`）

仅属多波长相移干涉 8 参数全耦合 L2 压力测试任务（`_20261211_v2`，`_v1` 及全部上游冻结基线零改动）。路径前缀为 `work/02_analysis_code/`；结果目录为 `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2/`；正式报告见 `wiki/04_Experiments/Sparse_Wavelength_PhaseShift_8Param_Coupled_20261211_v2.md`。运行环境为本机 Anaconda Python `3.12.4`（单线程 BLAS、`--workers 5`），当前验证等级为 **L2**（8 参 Jacobian 步长减半、零倾角/DC 闭合、无 RF 窗光谱积分一致性、`B3` 正负号审计、8 参零噪声宽窗全局闭合、`35` 项冻结输入与 `21` 项本版产物指纹封存均通过；尚未开展实机光源/PZT 标定与 Tier-2 全波场样本测试）。

| 文件 | 功能、输入输出、哈希与验证状态 |
| --- | --- |
| `sparse_wavelength_phase_shift_20261211_v2/common_baseline.py` | 源码 SHA-256 为 `6f76e3b8c73da86a16806febc5a41b83acee599077725653096e522fc1e3f133`。提供 35 项冻结输入快照与一致性核验、8 参数精确 13 路径模型 `ComplexCavityModel8P`（$j=0\dots 12$ 均计入 $\mathrm{OPD}_{c,j}=2jL_c\cos\theta_c-2\Delta Z_{\mathrm{arm}}$ 相位与高斯包络，零倾角闭合差 $6.66\times 10^{-16}$）、`rf_slab_effective_reflection`、`Port1Radiometry`、三口径评分 `score_params`（含 `strict`/`geom`/`legacy`）与 `wilson_ci_95`；L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v2/inversion_8p.py` | 源码 SHA-256 为 `082e6f8961b96a99c3dbb5dbad17840ab3d7cec69ab3f8e228b2ea537ff54a84`。实现第一性原理高斯光谱积分物理前向 `simulate_pzt_acquisition_8p`（耦合 `0.05 nm` 线宽、3 mm 平行 RF 窗温漂、未知 $\Delta Z_{\mathrm{arm}}$ 与 S1–S4 扰动/噪声链）、`7` 参硬拟合对照 `solve_7p_rigid` 与 8 参物理降维 2D 粗搜+`DE`+多起点最小二乘盲求解器 `solve_blind_sparse_8p`（`24` 组 LHS 原始+去直流中心化 $\lvert r \rvert^2$ 轮廓极小化与 `30 nm` 分箱去重）；L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v2/m1_8p_crlb_band_selection.py` | 源码 SHA-256 为 `1492b813948d4ced852b4b0b349b8752e357b3b9988096954fd858efa9a29f4a`。执行 4 组 $(\Delta\lambda, \Delta Z_{\mathrm{arm}})$ 下 8 参 Jacobian 步长减半自检（最大列相对差 $\le 3.397\times 10^{-8}$），评估 `_v1` 四配置升级为 8 参的条件数与 CRLB 退化倍率，重选 `200–600 nm`/`250–600 nm` 8 参最优波段（`FullUV_8P_Eopt_K15` 等），输出 `m1_8p_band_selection.json` 与 `m1_8p_crlb_comparison.csv`；L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v2/m2_dz_arm_ablation_and_check.py` | 源码 SHA-256 为 `08a0b3f201beb36ad88441407d19a620319f3e38ef9a15f061f48bbf08be0d56`。执行无 RF 窗光谱积分一致性自检、`B3` 共空气正负号校验、8 参零噪声宽窗全局盲闭合（$\le 2.84\times 10^{-11}\ \mathrm{nm}$）、`7P_rigid_zero` vs `8P_blind` 在 $0$ 至 $\pm 5\ \mu\mathrm{m}$ 消融对比与 `C0_zero_coupled` 残差量化，输出 `m2_consistency_and_ablation.json` 与 `m2_dz_arm_ablation.csv`；L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v2/m3_8p_coupled_mc.py` | 源码 SHA-256 为 `525427b18c5bfeab0771d9c5ef42b34fb182bf4a769b3e97c3ba8e0a5a4624af`。对 3 组配置 $\times$ 8 档全耦合工况（含对齐 `0.05 nm` 的 `C1_E1_filt20s` 与 `stdPZT`/`closedPZT` 对照）$\times$ `n=20` 独立种子执行 480 项 8 参全盲压力测试并统计 Wilson $95\%$ CI，输出 `m3_8p_mc_summary.json` 与 `m3_8p_mc_all_cases.csv`；L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v2/m4_8p_multicavity.py` | 源码 SHA-256 为 `f70d2f7d83644d1581baab461189efc37cee659ea68a40a995409116dd4d1fb2`。在 `0.05 nm` + 3 mm RF 窗随机温漂 + 未知 $\Delta Z_{\mathrm{arm}}$ 下对 $L_0 \in \{50, 100, 500\}\ \mu\mathrm{m}$ 执行 66 组 `C0_zero_coupled` 与 `C2_S3_B1bE2_T1` 盲反演检验，输出 `m4_8p_multicavity_summary.json` 与 `m4_8p_multicavity_cases.csv`；L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v2/generate_figures_and_manifest.py` | 源码 SHA-256 为 `5458bbc20e8ab547c0b7bb468a3a6574057783842992be0c9699568a3e0db423`。绘制 4 幅科研对比图（`fig1`–`fig4`），复核 35 项冻结输入并封存全部 8 项代码与 13 项产出 SHA-256 至 `manifest_sha256.json`；L1/L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v2/REPRODUCE.md` | SHA-256 为 `47c5590c54e0fcc1913610391039964331edd94df3585e683d0387707f053310`。记录运行环境、执行命令、物理口径、随机种子、带宽对齐口径与 L2 验证边界。 |

## 2026-12-11 多波长相移干涉：最优稀疏离散波段 + 四步压电相移含失配非线性盲反演预研（`_20261211_v1`）

仅属多波长相移干涉 离散波长步进相移路线 L2 预研任务（`_20261211_v1`，全部历史冻结基线零改动）。路径前缀为 `work/02_analysis_code/`；结果目录为 `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v1/`；正式报告见 `wiki/04_Experiments/Sparse_Wavelength_PhaseShift_Feasibility_20261211_v1.md`。运行环境为本机 Anaconda Python `3.12.4`（单线程 BLAS、`--workers 5`），当前验证等级为 **L2**（Jacobian 步长减半、光谱积分与解析可见度核验、零噪声四步/八步解调与 $\pm 50\ \mu\mathrm{m}$ 宽窗闭合、24 项冻结输入与 21 项产物指纹封存均通过；尚未开展实机光源/PZT 标定与 Tier-2 全波场样本测试）。

| 文件 | 功能、输入输出、哈希与验证状态 |
| --- | --- |
| `sparse_wavelength_phase_shift_20261211_v1/common_baseline.py` | 源码 SHA-256 为 `d590064a897acd2d4c3233371ac52975ed64667cf2025103e10b0e1b9adc8ff8`。提供冻结输入快照与一致性核验（`snapshot_frozen_inputs`、`verify_frozen_inputs`）、精确 13 路径复反射振幅与功率反射率模型 `ComplexCavityModel`（零倾角闭合差 $6.66\times 10^{-16}$）、`_v3` `Port_1` 辐射封装 `Port1Radiometry` 与双口径评分 `score_seven_params`；L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v1/m1_band_selection_crlb.py` | 源码 SHA-256 为 `ca6d60076b56a884a54a1b099b53e2e16a87fc2c126d8370e2c677fd561fe9fb`。计算 `200–600 nm`（1 nm 步进，401 候选）7 参数中心差分 Jacobian（步长减半最大相对差 $3.397\times 10^{-8}$）、核查 `206–207 nm` 连续性、执行 `D-opt`/`E-opt`/`A-opt` 贪心加单交换波段选择并输出 `m1_band_selection_results.json` 与 `m1_crlb_comparison.csv`；L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v1/m2_rf_etalon_coherence.py` | 源码 SHA-256 为 `248849b8a5c55ebcb164d722e79d4a054d163b941bd6084ae2657c8d86dff00a`。实现 `0°` 平行 `3 mm` C79-80 RF 窗严格 1D 膜片传输 + 13 路径空气腔光谱相干积分（与解析高斯可见度交叉核验误差 $7.397\times 10^{-10}$），量化 9 档线宽可见度及 $\Delta T \in [0, 0.5]\ \mathrm{K}$ 下的四步解调相位失真与腔长偏差，输出 `m2_coherence_sweep.csv` 与 `m2_thermal_drift_bias.json`；L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v1/m3_phase_shift_inversion.py` | 源码 SHA-256 为 `9f56a7120303f84cfa7f8f3b72764f6f5585cc32379af1a4c2745193c4134f85`。实现四步与共用八步 GLS 相移前向与解调（`demodulate_mstep_gls`）、全盲 DE + 多起点有界最小二乘求解器 `solve_blind_sparse`，完成 $\pm 10/50\ \mu\mathrm{m}$ 零噪声闭合（$\le 6.28\times 10^{-16}$）及 480 组 S1–S4 MC 压力测试，输出 `m3_zero_noise_closure.json`、`m3_mc_summary.json` 与 `m3_mc_all_cases.csv`；L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v1/m4_multi_cavity_adaptivity.py` | 源码 SHA-256 为 `f4a3307fd2a084884cf4363906c2a5da2a23dbeaa504ebe457d6ce5f1e330a5e`。对 $L_0 \in \{50, 100, 500\}\ \mu\mathrm{m}$ 与 $\Delta\lambda \in \{0, 0.05, 0.10\}\ \mathrm{nm}$ 执行 162 组零噪声与 `S3_B1b_E2_T1` 盲反演快检，输出 `m4_multi_cavity_summary.json` 与 `m4_multi_cavity_cases.csv`；L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v1/generate_figures_and_manifest.py` | 源码 SHA-256 为 `eafabd42cb0df97797d016636648328ae4c2c9fdeb1a20bb83ccf93859216895`。绘制 4 幅科研对比图（`fig1`–`fig4`），复核 24 项冻结输入并封存全部代码与产出 SHA-256 至 `manifest_sha256.json`；L1/L2 校验通过。 |
| `sparse_wavelength_phase_shift_20261211_v1/REPRODUCE.md` | SHA-256 为 `db97285b0b06830c4c518b740674762c186821bdd82531b0a90e6a7116b030b9`。记录运行环境、执行命令、物理口径、随机种子与 L2 验证边界。 |

## 2026-12-09 外置五路 FTS 第二阶段非线性盲反演重算（`_v2`，接入 `_v2` 无碰撞光路与 `_v3` 谱域契约）

仅属第二批第二阶段盲反演重算任务（`_20261208_v2`，`_v1`、光路 `_v2` 与辐射 `_v3` 均零改动）。路径前缀为 `work/02_analysis_code/`；结果目录为 `work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2/`；正式报告见 `wiki/01_Projects/External_FTS_FullChain_Noise_Plan_20261203/第二阶段非线性盲反演报告_v2.md`。运行环境为本机 Python `3.12.4`（单线程 BLAS、`--workers 6 --resume`），当前验证等级为 **L2**（零噪声闭合、318 项断点/审计封存、1,020 次求解终值精确复核、12 组 `8×` 有限窗口同条件收敛；尚未接入实机标定与 Tier-2 全波场样本，未建立 L3 科学有效性）。

| 文件 | 功能、输入输出、哈希与验证状态 |
| --- | --- |
| `external_fts_stage2_mc_20261208_v2/instrument_calibration.py` | 源码 SHA-256 为 `381bb30a90282b3237a127bbf3b554c888f15ce53e011ec9604e1c9526370d81`。仅读取 `_v3` 空机 PEC 单位复交叉项的 `9` 个扫描 OPD 节点相位斜率，反演各芯独立有效波数偏移（中心芯 $+0.1075\ \mathrm{ppm}$、离轴四芯 $+1.4534	ext{–}+1.4654\ \mathrm{ppm}$）；输出 `instrument_frequency_calibration.npz`（SHA-256 `59280878876a55d12f1086e304968a05b0d006513dce9612aba7562453893560`）；L2 校验通过。 |
| `external_fts_stage2_mc_20261208_v2/spectral_acquisition.py` | 源码 SHA-256 为 `23bbd3a8a9cef69299b84062fb6b4b7e0fc7e91d4d5a5236dd4492f88d4ac155`。强校验 `_v3` `spectral_transfer_v3.npz`（SHA-256 `6c45b86e4904c374c9b25f76c91e6346bb2e3a0f4d62c9c9b47f206200f41e8e`），通过半扫描 `5` 节点 Chebyshev–Lobatto 插值与 rFFT 构建逐芯逐臂功率与条纹模型（插值误差 $< 3.55	imes 10^{-8}$，FFT 闭合 $< 1.96	imes 10^{-12}$）；L2 校验通过。 |
| `external_fts_stage2_mc_20261208_v2/monitor.py` | 源码 SHA-256 为 `8d3f7388daaed67360442034f62abe433e96231e3b9f10e9b540cacf0d4802f6`。提供 `tap_fraction`、`colored_lamp`、`acquire_monitor`，建模 `0.25%` 抽样、$12\%$ 色倾、$350\ \mathrm{Hz}$ 带宽、$150\ \mu\mathrm{s}$ 时延、`16-bit` ADC 与 `0.2%` 增益误差的独立物理监测通道（实测监测相对灰度 RMS 中位数 $0.0015712$）；L2 校验通过。 |
| `external_fts_stage2_mc_20261208_v2/stage2_noise_generator.py` | 源码 SHA-256 为 `0e69ba777a7d96f5abf448d6ed021f85971b41d1dc1dd83ba251060e8d11c8d0`。定义 `310` 个正式工况（`MC-1` `120`、`MC-2` `60` 含 `C4a/C4b` 消融、`MC-3` `30`、`MC-4` `100` 双向 ZPD）与 `smoke`/`finite_audit` 各 `4` 工况，生成 `53,334` 有效频点盲观测比与参考 SNR；L2 校验通过。 |
| `external_fts_stage2_mc_20261208_v2/stage2_blind_solver.py` | 源码 SHA-256 为 `731db9cd08b3877aed42376f974a6a4a9fa1d3eda347606e3f7e773c89e625f5`。实现 `CalibratedPointModel`、`HybridPointModel`（`1D` 膜系 + 逐芯校准相位）、`fit_weights`（`51` 点平滑）、`compare_residuals` 与 `solve`（终值全部经精确模型复核，最大混合/精确加权 RMS 差 $2.798	imes 10^{-6}$）；L2 校验通过。 |
| `external_fts_stage2_mc_20261208_v2/stage2_runner.py` | 源码 SHA-256 为 `56c324899e91c0bab9c30113ee2c9f5d76b4f06367c074a322aa007ac62664dd`。调度 `zero`、`benchmark`、`smoke`、`mc1`–`mc4` 与 `finite_audit`，执行指纹一致性校验与原子 JSON 断点 `--resume`；全部批次正常完成。 |
| `external_fts_stage2_mc_20261208_v2/finite_audit.py` | 源码 SHA-256 为 `58fcb2e3ba2e3bcf4c5d34489207bb2a8540c86d7cfeb4910df1b74dc813bf06`。在同观测同权重下对比点模型与 `8×` `PecFilon` 有限口径局部重拟合，并输出旧点雅可比试步诊断与有限差分精确收敛结果（`12/12` 收敛，最大腔长差 $0.00939\ \mathrm{nm}$）；L2 校验通过。 |
| `external_fts_stage2_mc_20261208_v2/stage2_score_and_report.py` | 源码 SHA-256 为 `1f717237eba7fb843095dfd001c001eb61a763b0235d6a28800d3131b5b82ef1`。封存 `318` 项检查点/审计哈希至 `pre_score_sealed_hashes.json`，生成 `2,040` 行 `stage2_all_cases.csv`、含 Wilson $95\%$ 区间的 `stage2_summary.json`、`stage2_manifest.json` 及 `4` 幅 PNG 图件；L2 校验通过。 |
| `external_fts_stage2_mc_20261208_v2/verify_inputs.py` | 源码 SHA-256 为 `18a95f73f8f760b1262bed98ea66318e092ab93c130506e5b6600e357c35b693`。执行 `25,728` 项跨阶段冻结文件（含 `_v1`、光路 `_v2` 与辐射 `_v3`）快照与前后一致校验。 |
| `external_fts_stage2_mc_20261208_v2/REPRODUCE.md` | SHA-256 为 `7e870e6de29fa84c9b519243292d760ada3f538a4f3269e81726a86dab322669`。记录环境、执行命令、参数/监测口径、前序未标定/基准记录、实际壁钟耗时与 L2 边界。 |
| `external_fts_stage2_mc_20261208_v2/plot_figures_ols_by_tier.py` | 源码 SHA-256 为 `8cd52b47a77055c2690a40bbc214d912a97fd0cd47eb55841f253819e3c6d57f`（Python 3.12.4、NumPy 1.26.4、Matplotlib 3.8.4）。只读读取 `stage2_summary.json`，筛选 `reference == "theta_opt"` 且 `solver == "ols"`，按批次与扰动档位（`tier`）完全拆分重绘至 `work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2/figures/ols_by_tier/` 下 `7` 幅独立 PNG（不覆盖原封存图件与 `stage2_score_and_report.py`）；L1 执行与图像核验通过。 |
| `external_fts_stage2_mc_20261208_v2/REPRODUCE_ols_by_tier.md` | 记录 `plot_figures_ols_by_tier.py` 的环境依赖、筛选/分档口径、执行命令、`7` 幅输出图像 SHA-256 及 L1 验证状态。 |

## 2026-12-08 高通量外置 FTS 辐射桥偏振/界面口径修正与分端口谱域接口（v3）

仅属第一批高通量光路辐射口径勘误与 Stage 2 逐芯/逐臂/逐端口谱域传递契约导出任务（`_v3`，`_v1`/`_v2` 保持零改动）。路径前缀为 `work/02_analysis_code/`；结果目录为 `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v3/`；勘误同步见 `wiki/01_Projects/External_FTS_HighThroughput_Design_20261204/高通量外置FTS光路设计验证报告_v2.md`。在默认 Python `3.12.4` + 隔离 `optiland==0.6.1` 运行；当前验证等级为 **L2**（偏振正交转换、裸石英三步核对、27 工况计数矩阵重放、无源性与调制上界闭合均通过；尚待 Stage 2 接入重算与实测镀膜相位）。

| 文件 | 功能、输入输出、哈希与验证状态 |
| --- | --- |
| `external_fts_high_throughput_optiland_20261208_v3/polarized_paths.py` | 源码 SHA-256 为 `fb1abc42bcec2df7cb74ea7be2583e031b5d8b2fcdf8650c6d0ba72848488247`。实现 `polarization_transfer`（校验 `BS1` 至 `BS2` 经 `OAP4` 正交 $s\leftrightarrow p$ 转换）、`fresnel`、`solve_paths`（按 `Port_1`/`Port_2` 与 `A_fixed`/`B_scan` 真实界面序列输出 `interface_field`、`bs2_launch_field`、`system_arm_field`）与 `historical_uncoated`（复现 $0.180690 \to 0.038766 \to 0.035388\ \mu\mathrm{W}$ 三步审计闭合）；L2 校验通过。 |
| `external_fts_high_throughput_optiland_20261208_v3/relay_transfer.py` | 源码 SHA-256 为 `6229e0c5d2513aee7afa2746d7a35e145a308d669a096ecd95c11d4a7e6bf5d9`。实现 `trace_port2`（追踪 `BS2` 互补方向 $50\ \mathrm{mm}$ 参考面）、`captures`（严格区分 `A_fixed`/`B_scan`/`joint`/`midpoint`）、`residual_statistics`、`geometry_transfer`（精确重放 `_v2` 全部 27 工况计数矩阵与 135 项中点可见度）与 `wavelength_interp`；L2 校验通过。 |
| `external_fts_high_throughput_optiland_20261208_v3/spectral_contract.py` | 源码 SHA-256 为 `385adbce505bbe2f98e6db7f9ce4066b58034ec073bcf1ab0d88ff4270b8c651`。提供 `spectrum_grid`（构造 `53,410` 点升序网格并精确对齐 Stage 1 `53,334` 频点）、`port_geometry`、`spectral_powers`、`assemble` 与 `field_contract`（定义 `spectral_transfer_v3.npz` 全部字段轴序、单位与符号约定）；L2 校验通过。 |
| `external_fts_high_throughput_optiland_20261208_v3/radiometric_noise_bridge_v3.py` | 源码 SHA-256 为 `9b772e6238e0aca18818006a98fed40532df3af5a4ff6a214fa494dc20bf4ae7`。统筹生成 `spectral_transfer_v3.npz`（SHA-256 `6c45b86e4904c374c9b25f76c91e6346bb2e3a0f4d62c9c9b47f206200f41e8e`）、`radiometric_stage2_workpoint_v3.json`、`radiometric_stage2_workpoint_v3.csv`（40 行 `Port 1` 重标定 Stage 1 伴随 DFT 对照）及 `figures/` 下 2 幅 `_v3` 图件；L2 校验通过。 |
| `external_fts_high_throughput_optiland_20261208_v3/verify_v3.py` | 源码 SHA-256 为 `48018d3d580d651f28933a9f5ef509489c2b34361f1140ab3c55d40a4bcc5111`。提供 `snapshot`、`seal`、`verify` 三模式，核验 25,715 个冻结目录文件前后零变化、`_v2` 已公布 30 项文件、11 个 `_v3` 文件 SHA-256 及 NPZ 契约与调制上界；L2 校验通过。 |
| `external_fts_high_throughput_optiland_20261208_v3/REPRODUCE.md` | SHA-256 为 `4aa174e93c31511c6a1bafda6131cf578d0eb42cc886645c7ea15a66d4d3e3d6`。记录 `_v3` 环境、执行顺序、物理口径与 L2 验证边界。 |

## 2026-12-08 高通量外置 FTS 无碰撞三维光路重构与实体审计（v2）

仅属高通量外置五路 FTS 无碰撞三维光路重构与实体审计任务（`_v2`，保留 `_v1` 零改动）。路径前缀为 `work/02_analysis_code/`；结果目录为 `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/`；报告见 `wiki/01_Projects/External_FTS_HighThroughput_Design_20261204/高通量外置FTS光路设计验证报告_v2.md`。Optiland 追迹通过 `run_optics.py` 将本地缓存 `optiland==0.6.1` wheel 隔离解包至产物目录 `runtime/` 运行（基于 `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`，不修改共享环境），辐射衔接与最终清单核验在默认 Anaconda Python `3.12.4` 运行。当前验证等级为 **L2**（局部几何追迹、凸包实体分离审计与标量辐射情景；尚未执行 POP 矢量衍射及逐臂逐端口谱域接口下的第二阶段盲反演，亦未建立 L3 科学有效性）。

| 文件 | 功能、输入输出、哈希与验证状态 |
| --- | --- |
| `external_fts_high_throughput_optiland_20261208_v2/audit_v1.py` | 源码 SHA-256 为 `61e338550a1604a30c8958e67ad612c7e9fcc0b0d3ca4f09e6e431cef07afad8`。不导入 `_v1` 代码，直接读取 `_v1` 冻结 JSON 并独立重建抛物面方程与线段距离；提供 `unit`、`segment_closest`、`calculate`；输出 `v1_read_only_audit.json`（证实 `OAP2` 有效口径 $Z_{\max}=+7.486\ \mathrm{mm}$、外径 $+9.964\ \mathrm{mm}$ 及探测腿与 `OAP4`→`BS2` 光束 $0.000\ \mathrm{mm}$ 交叉）；L2 校验通过。 |
| `external_fts_high_throughput_optiland_20261208_v2/optiland_primitives.py` | 源码 SHA-256 为 `b895abd3749c78e2d812b717be5e07f6c75750cf8b93594aa0ba661b335ed09e`。封装基于 Optiland `0.6.1` 的三维 $45^\circ$ OAP、平面镜、色散平板与光阑刚体追迹基元，加载冻结 C79-80 折射率与 EQ-99X 谱；内置双向闭合（方向误差 $9.49\times 10^{-16}$、焦斑误差 $2.04\times 10^{-14}\ \mathrm{mm}$）、U/Z 对比与平板解析自测，输出 `optiland_primitives_verification.json`；L2 校验通过。 |
| `external_fts_high_throughput_optiland_20261208_v2/kohler_illuminator_optiland.py` | 源码 SHA-256 为 `7554358c2ad55c4cfe296f643330a0ea261e2740ac767ba07198d71f97a2567e`。实现照明链折叠重构：将 `M_illum`（统一 1-inch，$R_{\mathrm{outer}}=12.70\ \mathrm{mm}$、$R_{\mathrm{CA}}=11.43\ \mathrm{mm}$）移至 `AS` 后 $41.6\ \mathrm{mm}$、`OAP3` 前 $60.0\ \mathrm{mm}$（保持折叠光程 $101.6\ \mathrm{mm}$），将 `OAP2` 下沉至 $Z=-61.494\ \mathrm{mm}$；输出 `kohler_verification.json` 与 `kohler_sample_rays_400nm.npz`；L2 校验通过（$400\ \mathrm{nm}$ $\mathrm{NA}=0.0125$ 单芯功率 $82.010\ \mu\mathrm{W}$、均匀性 $0.9325$、200k vs 600k 最大差 $1.9063\%$）。 |
| `external_fts_high_throughput_optiland_20261208_v2/return_fts_relay_optiland.py` | 源码 SHA-256 为 `fdf251d1f7cd7696615f5bd292c265817bcb1e8679259ebb10e4a88b4a72a90c`。实现返回中继与 FTS 重构：`OAP4`→`BS2` 增至 $282\ \mathrm{mm}$、`BS2`→`OAP5` 增至 $175\ \mathrm{mm}$、双臂各 $112\ \mathrm{mm}$、补偿板距 `BS2` $56\ \mathrm{mm}$，U 型探测腿全程位于 `-X` 侧；覆盖 27 工况（135 芯）与每芯 $20{,}000$ 射线，输出 `return_fts_verification.json` 与 `return_spot_data.npz`；L2 校验通过（U 型最大 RMS $0.04195\ \mu\mathrm{m}$、$200\ \mathrm{nm}$ $+8\ \mathrm{mm}$ OPD 可见度 $0.990702$、双臂自接收 $98.575\%\text{–}99.845\%$、零非对角几何计数）。 |
| `external_fts_high_throughput_optiland_20261208_v2/geometry_solids.py` | 源码 SHA-256 为 `0b27b5521a794f6355ed2bae0bbaa9560ace1b568ddc28ffd0b4dee0e19bd4c6`。实现有限凸包与原对偶支撑函数间隙求解库，含 `Cylinder`、`Box`、`OAP`（真实负矢高抛物面支撑与边缘采样）、`Capsule`、`closest_simplex` 与 `clearance`（$2\times 10^{-6}\ \mathrm{mm}$ 容差）；被 `mechanical_audit.py` 与 `plot_layout.py` 调用；L2 校验通过。 |
| `external_fts_high_throughput_optiland_20261208_v2/mechanical_audit.py` | 源码 SHA-256 为 `4ba4213c0c1a0d72196401f96caaf9750a739308d0a5286f9cfb4f9e9168051d`。构建全系统 16 组件真实光学面、镜坯与保守商用镜座（含 `M_scan` $\pm 4\ \mathrm{mm}$ 扫掠及位移台、探测器 $40\ \mathrm{mm}$ 架、$\mathrm{NA}=0.015$ 最宽光束包络）并执行空气侧与四类零碰撞检查；输出 `mechanical_clearance_audit.json`（全部 7 项几何门禁 `true`）；L2 校验通过。 |
| `external_fts_high_throughput_optiland_20261208_v2/verify_beam_envelopes.py` | 源码 SHA-256 为 `fa35e6031ebea8bb603e357b4280f9c986d59e56ebf6cdc58923594404f9c439`。提供 `bounds_check`，以照明 $600{,}000$ 射线/波长与返回 $\mathrm{NA}=0.015$ 九个扫描位置每芯 $20{,}000$ 射线的 Optiland 命中极值独立复核全部解析光束胶囊包络；输出 `beam_envelope_trace_hits.json`；L2 校验通过。 |
| `external_fts_high_throughput_optiland_20261208_v2/plot_layout.py` | 源码 SHA-256 为 `2ec8d33b55aa7139917dae4719d29139440c91fd661ef75492bbf53528b58121`。读取几何与实体包络，绘制含 `X–Y` 俯视、`Y–Z` 侧视、3D 视图及晶圆近景侧视放大的 `figures/optical_layout_3d_2d.png`；L1/L2 校验通过。 |
| `external_fts_high_throughput_optiland_20261208_v2/run_optics.py` | 源码 SHA-256 为 `f098e70d6d4a0d148fa2ec24dadd171974732ee01325e1a0c4d6e391647eb345`。统一追迹入口，将缓存 `optiland==0.6.1` wheel 解包至产物 `runtime/` 并严格校验版本，依次调度 `primitives`、`kohler`、`return`、`beam`、`audit`、`layout` 六阶段执行。 |
| `external_fts_high_throughput_optiland_20261208_v2/radiometric_noise_bridge.py` | 源码 SHA-256 为 `1e5e5f5edf3e2fc883ca663b4b75e98d56fff06310d6a58ba225030ff37bb3d6`。计算 `_v2` 标量膜系单芯功率（`Metal_5050` $1.536\ \mu\mathrm{W}$、双端口代理 $3.073\ \mu\mathrm{W}$、`Diel_5050` $3.743\ \mu\mathrm{W}$），并调用冻结第一阶段伴随 DFT 算子评估线性 OLS/Fisher $1\sigma_L$；输出 `radiometric_stage2_workpoint.json/csv` 与其余 3 幅验证图；L2 标量口径校验通过。 |
| `external_fts_high_throughput_optiland_20261208_v2/finalize_verification.py` | 源码 SHA-256 为 `04dcfe92a2be16cc9bd83ba3d2663a2337c32d169484845fd446693c5642cd7b`。汇总 7 项几何门禁与 11 项数值门禁生成 `verification_summary.json`，封存 30 个本版文件与 115 个冻结输入至 `design_verification_manifest.json`，并支持 `--verify` 独立重算校验。 |
| `external_fts_high_throughput_optiland_20261208_v2/REPRODUCE.md` | SHA-256 为 `8e0bf2fee4ed55ffecf20bf7c954746778ffc4ff1fd533d3e6c1efe7975f2ffd`。记录隔离 `optiland==0.6.1` 运行方式、逐阶段执行命令、参数约定、产物清单与 L2 边界。 |
| `external_fts_high_throughput_optiland_20261208_v2/TASK_STATE.md` | SHA-256 为 `7bcdf42aeead60bd2f2c601922fc2cc6f3ee0a9ab34e3ba8e487969fb5896d45`。记录 `_v2` 阶段执行状态、关键指标与验证边界。 |

## 2026-12-05 外置五路 FTS 全链路含噪误差预算第二阶段非线性盲反演

仅属外置五路 FTS 全链路含噪误差分析任务第二阶段非线性蒙特卡洛盲反演。路径前缀为 `work/02_analysis_code/`；结果目录为 `work/04_results_and_datasets/external_fts_stage2_mc_20261204_v1/`；报告见 `wiki/01_Projects/External_FTS_FullChain_Noise_Plan_20261203/第二阶段非线性盲反演报告.md`。运行环境为 Windows 11 本机 CPU（Python 3.12.4、NumPy 1.26.4、SciPy 1.13.1、Matplotlib 3.8.4，`OPENBLAS_NUM_THREADS=1`、`OMP_NUM_THREADS=1`、`MKL_NUM_THREADS=1`），锚定高通量工作点 `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261204_v1/radiometric_stage2_workpoint.json`（$3.745 / 3.074 / 1.537\ \mu\mathrm{W}$）与冻结基线 `work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_de_03/fit.json`、`score.json`。当前验证等级为 L2（尚未包含 Tier-2 三维精细波场采样重仿真、POP 衍射及实机硬件标定）。

| 文件 | 功能、输入输出、哈希与验证状态 |
| --- | --- |
| `external_fts_stage2_mc_20261204_v1/stage2_noise_generator.py` | 源码 SHA-256 为 `eabba5ee5718c5b2098f6193ce1fafabd27f4953b795ff754bd10c7bf7ccf2fb`。按工况随机种子合成全链路时域干涉读数与参考谱：含 24-bit ADC 量化、$10\ \mathrm{Hz}$ $1/f$ 转角光源起伏 $A_1$、$C_{4a}/C_{4b}$ 扫描间漂移 $0.01\times$ 缩尺、$B_{1b}$ 消光系数非负截断及 4 阶多项式去直流；按 `real_proj`、`mag_ratio`、`phase_corr_cal`（扣除每通道固有斜率）生成盲观测字典；L2 零噪声与 smoke 校验通过。 |
| `external_fts_stage2_mc_20261204_v1/stage2_blind_solver.py` | 源码 SHA-256 为 `8f4e72f231126e53ad78c4d7c0242c78aa3a4e935f24c6bea862ccf247446975`。实现无真值盲反演求解器：遵循 `fit_seven_de_v3` 超参（种群 56、40 代、24 倍降采样、500 格剖面、12 路局部候选），先做全谱 $53{,}334$ 频点有界等权最小二乘 `OLS`，再以每路 51 频点均匀平滑参考 SNR（$\mathrm{SNR}\ge 2.0$ 掩膜）构造加权目标 `WLS` 并择优精细求解；51 频点平滑消除了原始单频点 SNR 权重与分母共噪引起的约 $-0.25\ \mathrm{nm}$ 腔长偏差；L2 校验通过。 |
| `external_fts_stage2_mc_20261204_v1/stage2_runner.py` | 源码 SHA-256 为 `bbd6c0f437268c8667a3fe3bdbbbda5bcdb10b8e79068e4fbfa4136188267b65`。基于 `ProcessPoolExecutor` 执行 `zero`、`benchmark`、`smoke`、`mc1`（120 工况）、`mc2`（100 工况）、`mc3`（40 工况）、`mc4`（30 工况）与 `finite_audit`（4 个 $8\times 8$ 高保真复核工况），支持源码与输入指纹校验及原子检查点 `--resume`；全部生产批次已以退出码 `0` 完成。 |
| `external_fts_stage2_mc_20261204_v1/stage2_score_and_report.py` | 源码 SHA-256 为 `6deaab1793e6d9d74eb279760e91fddca1a6b3370843eef029c66ae13e8d3f7a`。先将 294 个普通检查点（290 正式 MC 加 4 smoke）与 4 个 `finite_audit` 文件 SHA-256 封存至 `pre_score_sealed_hashes.json`，再读取双评分基准（$\theta_{\mathrm{opt}}$ 与 $\theta_{\mathrm{true}}$）计算 1,424 条评分记录、跳纹率与触边率；输出 `stage2_all_cases.csv`、`stage2_summary.json`、`stage2_manifest.json` 及 `figures/` 下 4 幅汇总图；L2 校验通过。 |
| `external_fts_stage2_mc_20261204_v1/REPRODUCE.md` | SHA-256 为 `05a90b7ef0b6d8dc01eb9f42d4338a98cf80bd22daeac98a49ca217a80dba239`。记录各批次执行命令、单线程 BLAS 环境变量、依赖版本、输入基准路径、全部清单 SHA-256 及 L2 校验范围。 |

## 2026-12-04 高通量外置 FTS 柯勒照明与共轭迈克尔逊光路设计验证

仅属高通量外置五路 FTS 光路设计验证任务。路径前缀为 `work/02_analysis_code/`；结果目录为 `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261204_v1/`；报告见 `wiki/01_Projects/External_FTS_HighThroughput_Design_20261204/高通量外置FTS光路设计验证报告.md`。Optiland 追迹在本地 `open_optics_validation_20261001` 环境（Optiland `0.6.1`、NumPy `1.26.4`、SciPy `1.13.1`、Matplotlib `3.8.4`）运行，辐射与噪声衔接在默认 Anaconda Python `3.12.4` 运行；只读复用 EQ-99X 辐亮度表、C79-80 节点折射率与第一阶段伴随 DFT 模块。当前验证等级为 L2（尚未包含 POP 矢量衍射传播及第二阶段非线性盲反演）。

| 文件 | 功能、输入输出、哈希与验证状态 |
| --- | --- |
| `external_fts_high_throughput_optiland_20261204_v1/optiland_primitives.py` | 源码 SHA-256 为 `62f32f755086f6b200392ad461fdc29d8f3ade971483e41e1ef5b8201e831f72`。封装基于原生 Optiland `0.6.1` 的三维 $45^\circ$ OAP、平面反射镜、色散介质平板与圆孔光阑全局刚体追迹基元，并加载 C79-80 折射率与 EQ-99X 谱；内置 L2 自测（OAP45 双向方向差 $9.49\times 10^{-16}$、焦斑差 $2.04\times 10^{-14}\ \mathrm{mm}$、U/Z 慧差对比与 $45^\circ$ 平板解析差 $1.78\times 10^{-15}\ \mathrm{mm}$）全部通过。 |
| `external_fts_high_throughput_optiland_20261204_v1/kohler_illuminator_optiland.py` | 源码 SHA-256 为 `6e20d56ab75b62e2a5273f3e06be1b4cf4197c87f6e1fe6f0ad4850d009f9980`。追迹全反射 $45^\circ$ OAP 柯勒照明链（$\mathrm{EFL}_1/\mathrm{EFL}_2/\mathrm{EFL}_3=25.4/406.4/101.6\ \mathrm{mm}$、$D_{\mathrm{FS}}=4.0\ \mathrm{mm}$、三档 `AS`），固定种子 `20261204`；输出 `kohler_verification.json` 与 `kohler_sample_rays_400nm.npz`；L2 检验通过（200k vs 600k 射线收敛最大相对差 $1.91\%$、五芯均匀性 $0.933\text{–}0.969$、空气远心度 $< 0.13\ \mathrm{mrad}$）。 |
| `external_fts_high_throughput_optiland_20261204_v1/return_fts_relay_optiland.py` | 源码 SHA-256 为 `3210ffc50fc7f08aedd93c0a84929bb85e5019cbdd35538f134ebdbb4fbca8f3`。追迹样品返回光束经 BS1 空气侧表面反射、OAP4 准直、补偿板匹配外置迈克尔逊及共侧 U 型 OAP5 五芯 `1:1` 成像；输出 `return_fts_verification.json` 与 `return_spot_data.npz`；L2 核验通过（U 型最大 RMS 像斑 $0.0386\ \mu\mathrm{m}$、自接收 $\ge 98.7\%$、相邻串扰严格 $0.000$、$200\ \mathrm{nm}$ $+8\ \mathrm{mm}$ OPD 最低可见度 $0.9907$、全系统 16 组件最小边缘净空 $+10.7\ \mathrm{mm}$）。 |
| `external_fts_high_throughput_optiland_20261204_v1/radiometric_noise_bridge.py` | 源码 SHA-256 为 `e62af029cede04184c3959620faeabbb3f68ded6af268eb2a71b70de169db275`。综合 7 面 DUV-Al 反射与 `Metal_5050` / `Diel_5050` / 裸石英对照，计算端到端 $200\text{–}600\ \mathrm{nm}$ 单芯接收功率（$1.54\text{–}4.52\ \mu\mathrm{W}$），并调用第一阶段伴随 DFT 算子计算精确工作点腔长精度；输出 `radiometric_stage2_workpoint.json/csv`、4 幅汇总图及 `design_verification_manifest.json`；L2 校验通过。 |
| `external_fts_high_throughput_optiland_20261204_v1/REPRODUCE.md` | SHA-256 为 `a063cc78a489c85ebfa948f5494626738ea10e98244cbb2ae3ab1797760f340a`。记录双 Python 环境执行顺序、只读输入、种子 `20261204`、产物清单与 L2 边界。 |

## 2026-12-04 外置五路 FTS 全链路含噪误差预算第一阶段

仅属外置五路 FTS 全链路含噪误差分析任务第一阶段。路径前缀为 `work/02_analysis_code/`；结果目录为 `work/04_results_and_datasets/external_fts_noise_budget_20261203_v1/`；报告见 `wiki/01_Projects/External_FTS_FullChain_Noise_Plan_20261203/第一阶段误差预算报告.md`。运行环境为 Windows 11 本机 CPU（Python 3.12.4、NumPy 1.26.4、SciPy 1.13.1、Pandas 2.2.2、Matplotlib 3.8.4），只读复用冻结输入 `work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/collected_01/output/guard_filon_correction_01/data.npz` 与 `wiki/02_Literature/Materials/EQ-99X_datasheet_digitized_220_580nm_5nm.csv`。当前验证等级为 L2（第二阶段非线性盲反演尚未执行）。

| 文件 | 功能、输入输出、哈希与验证状态 |
| --- | --- |
| `external_fts_noise_budget_20261203_v1/physics_chain.py` | 源码 SHA-256 为 `602183b21d460c9595ebca56e8828c2531030dc43946c403d1c9bf3a696a8263`。读取并校验冻结 `data.npz`，剥离名义 `electron_weight`，构建 EQ-99X 与 UV-Si PD + TIA + ADC 自洽探测电路模型（最小寄生反馈电容 $C_{f,\min} = 0.2\ \mathrm{pF}$，暗电流 $I_{\mathrm{dark}} = 10\ \mathrm{pA}$），计算七参数中心差分 Jacobian（步长减半列范数最大相对差 $4.16\times 10^{-8}$，缩放条件数 $39.18$）；L2 数值校验通过。 |
| `external_fts_noise_budget_20261203_v1/stage1_bias_sweep.py` | 源码 SHA-256 为 `61b390b3bbb0f3805cc4fbf723a6044dac4e33574100ff1b283cc102e8b2fa99`。执行 Step 0 零注入去直流对照（0/2/4/8 阶多项式；4 阶残差 RMS 为 $7.19\times 10^{-10}$）与 Step 1 全部 24 项系统误差单因素扫描（低/中/高三档、单位灵敏度、共因温压场景 `ENV_COMMON` 与 ZPD 三类估计量扫描）；输出 `stage1_zero_injection.json`、`stage1_bias_sweep.csv`、`stage1_bias_sweep.json`、`stage1_unit_sensitivity.csv` 与 `stage1_zpd_estimators.csv`；L2 数值校验通过。 |
| `external_fts_noise_budget_20261203_v1/stage1_random_covariance.py` | 源码 SHA-256 为 `36098668e45a4b1e496477074f066c0fdddfc1f0194b92be8ba45a53abd24436`。实现精确 $O(N\log N)$ 伴随 DFT 隐式 OLS 三明治协方差与加权 Fisher 下界（固定随机种子 `20261203`），计算连续扫描与停稳采样探测链网格、A1/C2a/D3 随机噪声排名及 $50{,}000\ \mathrm{e}^-$ 同口径横向对照；输出 `stage1_covariance_audit.json`、`stage1_detector_grid.csv`、`stage1_cross_scheme_50ke.json` 与 `stage1_random_ranking.csv`；L2 校验通过（伴随恒等式误差 $3.01\times 10^{-14}$，200 次线性 MC 最大相对差 $3.45\%$）。 |
| `external_fts_noise_budget_20261203_v1/generate_stage1_report.py` | 源码 SHA-256 为 `1649b98d9d8e902dff118cf44d4e8e64b9da3d9418dd0801320afc397eadb159`。汇总第一阶段 CSV/JSON 产物，生成 `figures/` 下 4 幅汇总图（`zero_injection_dc_control.png`、`pareto_error_budget.png`、`zpd_three_estimators.png`、`detector_throughput_scan.png`）与含环境版本及全部源码/输出 SHA-256 的 `stage1_manifest.json`；L1/L2 校验通过。 |
| `external_fts_noise_budget_20261203_v1/REPRODUCE.md` | 记录第一阶段独立复现命令、环境依赖、只读冻结输入、随机种子 `20261203`、输出目录及 L2 验证边界。 |
| `external_fts_noise_budget_20261203_v1/plot_pareto_vertical.py` | 源码 SHA-256 为 `a6b2776fbfad95dd781bb7fa2ebfca08698c17d49dee391d23ea1d5ece8e6262`（Python 3.12.4、NumPy 1.26.4、Pandas 2.2.2、Matplotlib 3.8.4）。只读读取 `stage1_bias_sweep.csv`、`stage1_random_ranking.csv` 与 `stage1_detector_grid.csv`，输出 `2×1` 竖版对数帕累托图 `work/04_results_and_datasets/external_fts_noise_budget_20261203_v1/figures/pareto_error_budget_vertical.png`（SHA-256 `ec2424d184d93ec834ff3ac041b1e23b7c140f50ff54ef5fcc7343c33c44cab6`），横轴仅标短编号（去除 `| ...` 解释后缀），保留原图 `pareto_error_budget.png` 未覆盖；L1 执行与出图核验通过。 |
| `external_fts_noise_budget_20261203_v1/REPRODUCE_pareto_vertical.md` | 记录 `plot_pareto_vertical.py` 的环境依赖、只读输入、短标签映射口径、执行命令、输出哈希及 L1 验证状态。 |

## 2026-11-02 Echelle恢复：已有v41逐文件补登

仅属 `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。路径前缀为`work/02_analysis_code/`；原生结果/模型为同名04/01目录。依赖本机既有POP_V2 Python、NumPy、pythonnet及OpticStudio2024R1，复用本地已保存v20及v40辅助/输入。以下执行为2026-11-01已有事实，本轮仅复核身份及SHA，没有重复启动。

| 文件 | 功能、输入输出与实际验证 |
|---|---|
| `multifiber_echelle_zemax_20261101_v41/replay_native_biconic.py` | `main()`身份检查、构建固定上游+三面原生Biconic+共同面阵、模型保存重开、9代表波长×5完整芯37/91节点×61瞳几何追迹；输出native_biconic_replay.json、surface_table.json、NPZ及continuation。报告errors=[]、reopen_unchanged=true；源码SHA本轮匹配。未含完整实体首阻挡/PSF/9µm像元LSF资格。 |
| `multifiber_echelle_zemax_20261101_v41/config_p1.json` | task/report/P1/v41固定身份，v20上游/v40camera引用、400µm/NA.00625/5位置/9波长/面阵输入；配置SHA与实际执行报告匹配。 |
| `multifiber_echelle_zemax_20261101_v41/REPRODUCTION.md` | 本地执行入口/环境/本地依赖/输入输出和完整芯LSF尚未完成的边界；已有文档本轮读取。 |

v41输入链的历史补登（本轮只读脚本/复现说明和结果，不重新运行）：

| 文件 | 功能、输入输出与验证边界 |
|---|---|
| `multifiber_echelle_zemax_20261101_v39/optimize_biconic_tma.py` | 本机NumPy/SciPy候选优化，使用v33有限面种子与v26原生camera入射数组，新增同3面允许的XRadius/XConic；要求v38 sag/反射小门。代表几何搜索不等于完整芯原生LSF或全带通过。 |
| `multifiber_echelle_zemax_20261101_v39/REPRODUCTION.md` | 保存v39种子、依赖/门槛、命令和候选性质；不宣称完整谱仪资格。 |
| `multifiber_echelle_zemax_20261101_v40/fit_biconic_correction.py` | 固定v36物理姿态/Y曲率，对6个Biconic横向参数以显式差分优化；输出biconic_correction.json为v41实际输入。原生重放证据来自v41，不凭几何残差授线宽。 |
| `multifiber_echelle_zemax_20261101_v40/REPRODUCTION.md` | 保存本地CPU命令、输入依赖与差分步长/候选约束，不安装/远程。 |

## 2026-11-01 Echelle P0恢复：v1–v7历史文件登记

### 同日独立接续v8–v10

下表路径仍以`work/02_analysis_code/`为前缀，依赖为本机POP_V2/NumPy/pythonnet/OpticStudio2024R1；输出与原生模型在同版本04/01目录。v9/v10显式依赖本地封存v8/v9辅助实现并核/记录SHA，不是未保存的远程依赖。未安装/联网/用GPU。

| 文件 | 功能/输入输出与实际验证 |
|---|---|
| `multifiber_echelle_zemax_20261101_v8/config_p0.json` | 正确task/report与有限棱镜/中继输入 |
| `multifiber_echelle_zemax_20261101_v8/native_common.py` | API连接、DirectUnpol、坐标/原生面/目录Sellmeier/折射/积分辅助；局部源基准坐标问题留存，v9修复 |
| `multifiber_echelle_zemax_20261101_v8/run_p0_native.py` | v6全源码/模型SHA审计、材料有效范围、原生棱镜与完整芯面中继；实际运行返回但数值诊断未过，不授资格 |
| `multifiber_echelle_zemax_20261101_v8/test_identity.py` | 实际入口无追迹正负ID测试；正确/旧B1拒绝两项通过 |
| `multifiber_echelle_zemax_20261101_v8/REPRODUCTION.md` | 命令、输入/输出/环境和小验证边界 |
| `multifiber_echelle_zemax_20261101_v9/config_p0.json` | v9独立输入，命名空间正确 |
| `multifiber_echelle_zemax_20261101_v9/run_p0_native.py` | SHA锁定v8依赖，将原生全局矩阵统一到surface0；三波长棱镜与Snell≤1e-7rad局部通过；中继源锥/边界待v10补严谨 |
| `multifiber_echelle_zemax_20261101_v9/REPRODUCTION.md` | 依赖SHA、命令和坐标修复边界 |
| `multifiber_echelle_zemax_20261101_v10/config_p0.json` | 完整400μm芯面、正交旋转NA锥、37/91面积及61角度节点、实体孔径输入 |
| `multifiber_echelle_zemax_20261101_v10/inspect_interfaces.py` | 本机.NET原生孔径/分析属性元数据审计；输出api_metadata.json，不追迹 |
| `multifiber_echelle_zemax_20261101_v10/run_relay_p0.py` | 真正局部源面/方向旋转、有限原生圆孔、真实抛物面入射遮挡、五路边界/接受；执行终态无errors，37/91两网格名义采样接受均1，完整边界像宽约40.00–40.21μm；高NA61方向欠采样，零计数不当零接受。程序95%布尔不是任务新增验收标准 |
| `multifiber_echelle_zemax_20261101_v10/test_identity.py` | 无追迹正负ID测试绑定实际入口/配置/本地依赖SHA；pass=true、既有科学输出哈希不变 |
| `multifiber_echelle_zemax_20261101_v10/REPRODUCTION.md` | 精确命令、冻结本地依赖、JSON非有限语义和有限采样边界；后续全谱/PSF仍未通过 |

| 后续方向搜索文件（同路径前缀） | 功能/验证边界 |
|---|---|
| `multifiber_echelle_zemax_20261101_v11/format_seed_search.py` | 本地NumPy/SciPy DE方向候选，固定三棱镜法向；seed20261101；同波长邻级间隔代理有误，不用于格式验收，结果保留 |
| `multifiber_echelle_zemax_20261101_v11/REPRODUCTION.md` | 搜索命令/依赖/非原生候选性质 |
| `multifiber_echelle_zemax_20261101_v12/format_seed_search.py` | 复用已保存v11/v8实现，比较相同光栅角的邻级不同波长，DE seed20261101/popsize12/maxiter140；输出format_seed_search/checkpoint与依赖SHA；候选不是全带原生最近距/像差/PSF资格 |
| `multifiber_echelle_zemax_20261101_v12/REPRODUCTION.md` | 候选搜索精确命令、冻结依赖与启发边界；后续须原生固定实体光路验证 |
| `multifiber_echelle_zemax_20261101_v13/config_p1.json` | 固定全谱结构种子、v12方向结果引用、9波长与5芯中心输入 |
| `multifiber_echelle_zemax_20261101_v13/run_native_p1.py` | 构建固定真实中继/准直/Echelle/三有限棱镜/OAP camera/面阵，CB姿态读回和实体几何SHA逐配置一致性；9波长×5候选级次×5芯中心逐面追迹成功、无errors，45配置几何SHA一致；有真实裁光与实体遮挡风险，不授格式/PSF资格 |
| `multifiber_echelle_zemax_20261101_v13/REPRODUCTION.md` | 本地命令/依赖和固定结构边界，明确棱镜面长400mm/棱长200mm是放大的有限实体而非原160mm种子 |
| `multifiber_echelle_zemax_20261101_v14/analyze_seed.py` | 只读v13追迹，转换到同一探测局部坐标，输出chief坐标CSV及一次共同面阵平移/口径诊断；不启动Zemax，无完整芯/瞳/PSF资格 |
| `multifiber_echelle_zemax_20261101_v14/REPRODUCTION.md` | 后处理命令/输入报告SHA及主光线适用边界 |
| `multifiber_echelle_zemax_20261101_v15/config_p1.json` | 固定C离轴与camera后移几何修正输入，保留原源/目标 |
| `multifiber_echelle_zemax_20261101_v15/run_native_p1.py` | 版本化封装v13构建器，调整固定几何；因wrapper positional参数签名错误退出，失败保存，不授光学资格 |
| `multifiber_echelle_zemax_20261101_v15/REPRODUCTION.md` | 独立几何修复命令、输入/依赖和原案保留说明 |
| `multifiber_echelle_zemax_20261101_v16/config_p1.json` | v16独立冻结输入 |
| `multifiber_echelle_zemax_20261101_v16/run_native_p1.py` | 独立修复v15 wrapper签名，原生小批运行成功、同实体配置哈希一致；后续v17查出实体/负传播，不能授P1通过 |
| `multifiber_echelle_zemax_20261101_v16/REPRODUCTION.md` | 本地封存依赖/命令与有限口径、共同实体约束 |
| `multifiber_echelle_zemax_20261101_v17/diagnose_native_geometry.py` | 只读v16逐面原生数组，导出surface_table.csv、逐段反射/Snell/光栅/光程、有限曲面和三角棱镜相交、布局图与geometry_audit；检出工作级117条碰撞记录及负传播，当前候选不合格。非工作级已截光后的虚延续需与真实可达段区分，不把本审计极值当连续穷尽证明 |
| `multifiber_echelle_zemax_20261101_v17/REPRODUCTION.md` | 审计输入SHA、执行命令、几何有限采样及非实物边界 |
| `multifiber_echelle_zemax_20261101_v18/layout_geometry.py` | 固定布局向量折射、实体相交/正传播预筛；复用冻结光学种子，不是Zemax资格 |
| `multifiber_echelle_zemax_20261101_v18/optimize_layout.py` | 本地布局厚度/间距搜索；正传播修复但仍有工作级碰撞，保存失败候选 |
| `multifiber_echelle_zemax_20261101_v18/REPRODUCTION.md` | 预筛命令/输入/依赖与非原生资格边界 |
| `multifiber_echelle_zemax_20261101_v19/optimize_conical_layout.py` | 引入光栅槽向离面入射10°固定候选，真实k_t决定参考m56，有限体/正传播预筛；得到0碰撞启发候选，须v20原生重放 |
| `multifiber_echelle_zemax_20261101_v19/REPRODUCTION.md` | 本地搜索参数/种子/输入与几何角定义 |
| `multifiber_echelle_zemax_20261101_v20/config_p1.json` | 固定v19布局引用、源/面阵/波长/光栅配置 |
| `multifiber_echelle_zemax_20261101_v20/run_native_candidate.py` | 同一真实实体conical光栅/棱镜/镜组原生重放；27配置几何SHA一致，45条工作主光线经v21确认真实到达；非完整芯/瞳/全带/PSF资格 |
| `multifiber_echelle_zemax_20261101_v20/REPRODUCTION.md` | 预筛拒绝条件、独立原生模型/结果/命令及局部验证边界 |
| `multifiber_echelle_zemax_20261101_v21/audit_candidate.py` | 只读v20原生数组，首阻挡终止、实体/定律/OPL、探测坐标CSV；1445段首失光前最大角差2.12e-12rad，工作45/45到达；主光线有限采样证据 |
| `multifiber_echelle_zemax_20261101_v21/test_conical_grating.py` | 独立conical单光栅fixture；负初始厚度输入基准错误导致失败，all_pass=false保留，不给此版资格 |
| `multifiber_echelle_zemax_20261101_v21/REPRODUCTION.md` | 物理审计命令/局部适用条件；独立fixture失败与全机审计分列 |
| `multifiber_echelle_zemax_20261101_v22/inspect_psf_interfaces.py` | 本机程序集元数据检查ObjectSpaceNA/视场/real ray aiming/Huygens接口，不执行PSF或授瞳资格 |
| `multifiber_echelle_zemax_20261101_v23/test_conical_grating.py` | 正初段、真实端点求din的fixture修正；实际原生执行后numpy.bool序列化失败，模型保留，未将未落盘结果当通过 |
| `multifiber_echelle_zemax_20261101_v23/REPRODUCTION.md` | 坐标修正与冻结版本命令/边界 |
| `multifiber_echelle_zemax_20261101_v24/test_conical_grating.py` | 复用本地冻结v23并修标准JSON序列化/命名空间，m0/±1/-55/-56/-57六例原生方向门全部通过，模型/JSON保存；不是谱仪全带线宽资格 |
| `multifiber_echelle_zemax_20261101_v24/REPRODUCTION.md` | 实际命令、冻结fixture依赖及序列化修复范围 |
| `multifiber_echelle_zemax_20261101_v25/config_p1.json` | 固定v20模型/几何SHA、全400μm源/NA0.00625、代表37/91芯面积分/角度节点、1nm主网格及保守级次筛选参数 |
| `multifiber_echelle_zemax_20261101_v25/run_finite_source_format.py` | 重开封存原生模型，代表完整芯/瞳射线NPZ与五路接受/范围，固定面阵1nm、多可达级次及被筛级次原生留出检查、逐配置几何hash/分块保存；15:45扫描390nm运行中。代表UV/mm级像斑暴露单镜像质失败，不把中心或geometric_power=1当LSF通过 |
| `multifiber_echelle_zemax_20261101_v25/REPRODUCTION.md` | 本地精确命令/冻结输入/分块结果和几何筛选不等于PSF/连续全带资格的边界 |
| `multifiber_echelle_zemax_20261101_v26/reconstruct_camera_input.py` | 由原生末面/相应真实镜面逆推Camera联合输入，再与v20原生P3/Camera端点核对；命中点约2e-10mm、方向约2.34e-12闭合，输出原生输入联合NPZ及方向/瞳诊断，不是PSF或几何云卷积 |
| `multifiber_echelle_zemax_20261101_v26/REPRODUCTION.md` | 冻结v20/v25输入SHA、本地NumPy后处理命令、验证与PSF边界 |
| `multifiber_echelle_zemax_20261101_v27/optimize_three_mirror_camera.py` | 真实conic几何交反射三镜种子最小二乘，九代表波长/部分芯点/有限瞳、共同面阵/场映射约束；独立候选未原生重放。Research发现完整quadric可能选择非STANDARD sag sheet，须后续约束，不能以optimizer.success授资格 |
| `multifiber_echelle_zemax_20261101_v27/REPRODUCTION.md` | 命令/优化输入/有限几何种子性质，不代表完整400μm原生PSF |
| `multifiber_echelle_zemax_20261101_v28/optimize_folded_tma.py` | 基于本机原厂三Standard球镜样例作折叠三镜搜索；来源SHA保留，原±1deg不授本任务约7deg资格，不暗引freeform |
| `multifiber_echelle_zemax_20261101_v28/REPRODUCTION.md` | 原厂样例只读来源/命令/搜索边界 |
| `multifiber_echelle_zemax_20261101_v29/freeze_stage_manifest.py` | 封存v8–v28代码/原生模型/结果194件SHA/大小及报告快照SHA；实际生成p0_p1_stage_manifest.json，明确task_complete=false及五/三路/线宽资格false，不是最终delivery manifest |
| `multifiber_echelle_zemax_20261101_v29/REPRODUCTION.md` | 阶段封存精确命令与不覆盖、未完成边界 |
| `multifiber_echelle_zemax_20261101_v30/optimize_native_branch_tma.py` | 修正v28候选求交为STANDARD原生sag分支和场映射奇偶；27代表点几何RMS最差约1.195μm，success=false为局部nfev预算耗尽，仍待原生/完整芯/瞳/PSF验证；不停止整个任务 |
| `multifiber_echelle_zemax_20261101_v30/REPRODUCTION.md` | 分支约束、冻结本地输入与种子优化命令/边界 |
| `multifiber_echelle_zemax_20261101_v31/probe_native_huygens_pupil.py` | 原生ObjectSpaceNA/Real aiming/ObjectHeight/光瞳与DirectUnpol边界探针；实际发现设置.00625但chief指母面顶点产生NA~.09975，瞳门失败，PSF未执行，不拿错误光瞳授资格 |
| `multifiber_echelle_zemax_20261101_v31/REPRODUCTION.md` | 本地原生探针命令与Huygens设置/真实源瞳复核要求 |
| `multifiber_echelle_zemax_20261101_v32/audit_three_mirror_seed.py` | v30真实有限镜面首阻挡预筛，检出M2挡输入及重穿，拒绝原生重放；有限抽样，不作全域证明 |
| `multifiber_echelle_zemax_20261101_v32/probe_pupil_settings.py` | 原生TelecentricObjectSpace与Off/Paraxial/Real aiming设置扫描；定位原主光线偏移，中心NA/方向在telecentric时正确 |
| `multifiber_echelle_zemax_20261101_v32/REPRODUCTION.md` | 两个诊断的命令/输入/独立边界 |
| `multifiber_echelle_zemax_20261101_v33/optimize_clear_tma.py` | 实际矩形工作足迹+12mm余量、首阻挡/正传播/连续安全裕度进入三镜几何目标；得到无挡候选但几何RMS约125μm，未过像质 |
| `multifiber_echelle_zemax_20261101_v33/REPRODUCTION.md` | 固定实体形状/余量/局部搜索边界与命令 |
| `multifiber_echelle_zemax_20261101_v34/probe_telecentric_huygens.py` | 原生正确远心源瞳25field×7边界/主光线门全部通过；保存少量Huygens NPZ/CFG/text，仅接口诊断，200nm严重欠采样失败不授LSF |
| `multifiber_echelle_zemax_20261101_v34/REPRODUCTION.md` | 原生物方NA/场点/stop/物像面与采样设置、失败保存及复现命令 |
| `multifiber_echelle_zemax_20261101_v35/optimize_decentered_tma.py` | 在固定三镜内新增偏心/姿态参数，保存无明显改善搜索，不把数值提前停止当科学结论 |
| `multifiber_echelle_zemax_20261101_v35/REPRODUCTION.md` | 扩展固定姿态变量范围及命令/未验证边界 |
| `multifiber_echelle_zemax_20261101_v36/optimize_scaled_pose_tma.py` | 显式物理差分步长、参数尺度/边界及进度检查点，继续带有限面遮挡约束的三镜优化；运行中，尚无原生/全芯/PSF资格 |
| `multifiber_echelle_zemax_20261101_v36/REPRODUCTION.md` | 差分、尺度、冻结起点、命令和局部搜索未完成边界 |
| `multifiber_echelle_zemax_20261101_v37/inspect_biconic_api.py` | 本机原生Biconic参数/接口程序集审计，无性能资格 |
| `multifiber_echelle_zemax_20261101_v37/REPRODUCTION.md` | 本机接口审计命令与无科学执行边界 |
| `multifiber_echelle_zemax_20261101_v38/biconic_native_gate.py` | 原生双曲率面sag/反射门：6点sag差0、4条实际方向最大差约3.93e-17rad；保存原生面参数读回与模型，非整机像质通过 |
| `multifiber_echelle_zemax_20261101_v38/REPRODUCTION.md` | 原生局部面型测试的输入/命令/冻结模型及限定意义 |

v10 `continuation.json`实际标记“relay geometry diagnostics complete”，下一步为P1固定实体谱仪几何。它不表示P0所有格式项或整个任务完成。P1前已补实际v10入口冻结SHA的无追迹ID测试回执，未重跑科学结果。

本节只属`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。下表路径均以`work/02_analysis_code/`为前缀；结果位于同版本`work/04_results_and_datasets/`，原生模型位于同版本`work/01_simulation_models/`。环境为既有POP_V2 Python3.11.15、NumPy/pythonnet及OpticStudio2024R1，本机执行，不使用GPU。主入口读取同目录配置，先验任务/版本，再创建自有API实例，输出光栅追迹JSON/模型；身份测试启动同入口`--identity-check-only`，不追迹。历史v1–v7表只授v6单光栅局部闭合；后续版本验证状态见上表，不等于完整谱仪资格。v7复制件仍指向v6，禁止直接运行。

| 相对代码路径 | 功能、接口及验证状态 |
|---|---|
| `multifiber_echelle_zemax_20261101_v1/config_p0.json` | 冻结名义源/光栅/面阵与task/report；已读回，非优化结果 |
| `multifiber_echelle_zemax_20261101_v1/p0_api_probe.py` | 进程检查、自有空API许可探针；有成功JSON，非追迹 |
| `multifiber_echelle_zemax_20261101_v1/inspect_native_surface_catalog.py` | 原生表面类型目录；有本地审计结果 |
| `multifiber_echelle_zemax_20261101_v1/inspect_native_opticstudio_samples.py` | 原厂光栅/棱镜样例只读审计；有本地结果 |
| `multifiber_echelle_zemax_20261101_v1/run_native_grating_p0.py` | 初版单光栅入口；未见本版科学结果，不称运行成功 |
| `multifiber_echelle_zemax_20261101_v1/REPRODUCTION.md` | 本地解释器/命令和探针边界；文档 |
| `multifiber_echelle_zemax_20261101_v2/config_p0.json` | v2输入配置；SHA已核 |
| `multifiber_echelle_zemax_20261101_v2/task_identity.py` | task/report/phase/路径/continuation检查；静态检查及组合正负例 |
| `multifiber_echelle_zemax_20261101_v2/test_task_identity_guard.py` | 无追迹正负配置测试；2例通过仅对应登记SHA，之后入口变化不沿用旧测试 |
| `multifiber_echelle_zemax_20261101_v2/run_native_grating_p0.py` | 接入身份门控；原生运行因Double参数误设Integer失败，保留 |
| `multifiber_echelle_zemax_20261101_v3/config_p0.json` | v3独立冻结配置 |
| `multifiber_echelle_zemax_20261101_v3/task_identity.py` | v3身份门控保存副本 |
| `multifiber_echelle_zemax_20261101_v3/test_task_identity_guard.py` | 测试绑定本版入口SHA；执行通过，非科学资格 |
| `multifiber_echelle_zemax_20261101_v3/run_native_grating_p0.py` | 修正级次参数类型；追迹字段/终止面异常，未通过 |
| `multifiber_echelle_zemax_20261101_v4/config_p0.json` | v4独立配置 |
| `multifiber_echelle_zemax_20261101_v4/task_identity.py` | v4门控保存副本 |
| `multifiber_echelle_zemax_20261101_v4/test_task_identity_guard.py` | v4无追迹身份测试入口 |
| `multifiber_echelle_zemax_20261101_v4/inspect_batch_raytrace_signature.py` | 本机程序集反射读取DirectUnpol方法签名；不启动API应用/追迹 |
| `multifiber_echelle_zemax_20261101_v4/run_native_grating_p0.py` | 修正追迹字段、反射材料及后续面；缺frame函数退出，保留失败 |
| `multifiber_echelle_zemax_20261101_v5/config_p0.json` | v5独立配置 |
| `multifiber_echelle_zemax_20261101_v5/task_identity.py` | v5门控保存副本 |
| `multifiber_echelle_zemax_20261101_v5/test_task_identity_guard.py` | v5身份测试；结果按本版登记，不转授后版 |
| `multifiber_echelle_zemax_20261101_v5/inspect_batch_raytrace_signature.py` | 本机DirectUnpol签名审计保存副本 |
| `multifiber_echelle_zemax_20261101_v5/run_native_grating_p0.py` | 补全frame全局坐标辅助；后续实际通过版为v6，本节不授予v5通过 |
| `multifiber_echelle_zemax_20261101_v6/config_p0.json` | 实际执行配置SHA=02476539…e5db6，与JSON/身份测试一致 |
| `multifiber_echelle_zemax_20261101_v6/task_identity.py` | task/report/phase/v6命名空间校验；仅限该入口，不能自动防止纯文本串线 |
| `multifiber_echelle_zemax_20261101_v6/test_task_identity_guard.py` | 实际入口SHA绑定正负例2/2通过；正确ID返回0、旧B1组合返回2、无科研输出 |
| `multifiber_echelle_zemax_20261101_v6/inspect_batch_raytrace_signature.py` | DirectUnpol参数/结果签名审计入口；科学追迹由主入口完成 |
| `multifiber_echelle_zemax_20261101_v6/run_native_grating_p0.py` | 6组原生反射光栅验证；14:47:46–14:47:54成功，方向与独立矢量式局部闭合；SHA=cf7f98ee…6203ecc |
| `multifiber_echelle_zemax_20261101_v7/config_p0.json` | 未运行复制件，output_version仍v6，不可使用覆盖 |
| `multifiber_echelle_zemax_20261101_v7/task_identity.py` | 未运行复制件，仍绑定v6 |
| `multifiber_echelle_zemax_20261101_v7/test_task_identity_guard.py` | 未运行复制件，路径仍绑定v6；不称v7测试通过 |
| `multifiber_echelle_zemax_20261101_v7/inspect_batch_raytrace_signature.py` | 未运行复制件，输出仍指v6 |
| `multifiber_echelle_zemax_20261101_v7/run_native_grating_p0.py` | 未运行复制件，科学输出/模型仍指v6；保留禁止执行 |

初始版本历史状态来源为实际Executor记录/结果；本次Research独立复核重点是v6源码/配置/结果/模型SHA。未对v1–v7重新执行，不将源码存在或签名审计当整体光学通过。

## 2026-10-28 B1共用像面P0

目录：`../../work/02_analysis_code/b1_shared_image_zemax_20261028_v1/`；输出：`../../work/04_results_and_datasets/b1_shared_image_zemax_20261028_v1/`。

| 文件 | 功能与接口 | 输入/输出、依赖与执行位置 | 版本/验证状态 |
|---|---|---|---|
| `p0_geometry.py` | 计算G1/G0按倍率映射后的五端全部10对中心距离、芯径与名义裸包层有符号间隙、ROI包络和近轴像方NA | 读取脚本内冻结的用户批准几何；输出`p0_inputs.json`、`dimension_sources.csv`、`geometry_and_clearance.csv`、`p0_summary.json`；Python标准库、本机 | v1；本地执行成功，输出20行；仅名义几何，不是光学/装配验证 |
| `p0_environment.py` | 读取OpticStudio注册安装、已知路径/进程、环境变量与本地license端口；并引用API探针回执 | 输出`p0_environment.json`；Python标准库、本机Windows | v1；实际环境清单生成；端口开放不单独证明许可 |
| `p0_api_probe.py` | 先确认没有已运行OpticStudio，再创建自有standalone应用、读取API许可状态/空系统模式并关闭自身实例 | 安装目录`D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00`；输出`p0_api_probe.json`；现有POP_V2 Python 3.11.15/pythonnet | v1；API initializer成功、PremiumEdition许可有效、自有应用成功关闭；无模型、分析或追迹 |
| `verify_p0_outputs.py` | 只读检查20行几何表的间隙算术、候选行数及API许可/关闭回执 | 输入本版本CSV/JSON；输出`p0_validation.json`；Python标准库 | v1；实际执行通过；只核结构/算术与API记录，不验证光学或实物 |
| `seal_manifest.py` | 对P0代码、输出及任务输入/知识交付文件计算SHA256并写manifest | 输入：本地任务书/状态/来源文件；输出`delivery_manifest.json`；Python标准库 | v1；实际执行生成清单；manifest不自包含哈希 |
| `REPRODUCTION.md` | 记录解释器、运行命令、依赖和验证/未验证边界 | 同目录文档；无运行依赖 | v1；随P0交付 |

本版本存在并保留一次几何脚本未定义变量、一次错误解释器缺pythonnet、一次环境报告打印键名错误；修复后重跑通过，无安装依赖或触碰现有OpticStudio实例。详见P0结果目录的`attempt_01_failure.log`、`api_probe_attempt_01_failure.log`、`environment_report_attempt_01_failure.log`及总运行日志。

## 2026-11-01 B1 P0当前条件复核 v2

代码：`../../work/02_analysis_code/b1_shared_image_zemax_20261101_p0_v2/`；结果：`../../work/04_results_and_datasets/b1_shared_image_zemax_20261101_p0_v2/`。

| 文件 | 功能与接口 | 输入/输出、依赖与执行位置 | 版本/验证状态 |
|---|---|---|---|
| `p0_recheck.py` | 生成当前用户批准的G1/G0输入来源、五端全部10对中心距/有符号间隙，并采集本机OpticStudio状态；创建自有空白Standalone API实例读取许可后关闭，不加载模型、不追迹 | 输入为脚本内冻结的批准几何与5份本地来源文件哈希；输出P0 JSON/CSV、执行日志和SHA manifest；现有POP_V2 Python 3.11.15/pythonnet，本机Windows | v2；本机执行约9.4秒，几何20行；API许可探针有效且自有应用关闭；独立算术复核0失败。未知机械尺寸和真实装配未通过 |
| `REPRODUCTION.md` | 记录v2执行命令、环境、输出目录、覆盖范围与资格边界 | 同目录说明；无运行依赖 | v2；随结果交付 |

manifest：`work/04_results_and_datasets/b1_shared_image_zemax_20261101_p0_v2/delivery_manifest.json`，封存时14项全部匹配，manifest自身SHA256=`49a468d33227aecbc5c375f49c02307c1599d7ce961c7d3218fe4a392bd3e768`。后续状态页更新导致该一项当前SHA与封存输入快照不同，并已在任务状态和报告明确记录；其余清单项保持封存值。本轮没有云/GPU/光学追迹/PSF/POP/全谱/反演，也没有启动P1。

## 2026-10-28 B1共用像面P1：原生OAP光路与共同像面

最终名义模型为`work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v44/b1_shared_image_nominal_two_oap_v44.zmx`；三波长完整几何追迹由v45执行，原生布局由v46导出，最终校正后处理由v53读取v44–v46文件。P1到此交Research审查，不进入P2。

| 文件 | 功能与接口 | 输入/输出、依赖与执行位置 | 版本/验证状态 |
|---|---|---|---|
| `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v13/trace_shared_image.py` | P1工具实际导入的ZOS-API连接、字段/瞳采样、坐标系与映射辅助函数。 | 本机OpticStudio安装与POP_V2 Python/pythonnet；被v42–v46引用。 | 前置已验证的工具代码；无新增安装。 |
| `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v41/sweep_m2_curvature_sign_native.py` | M2符号粗扫第一尝试。 | v36基准模型；v41第一次误用缺pythonnet的解释器，未进入OpticStudio；失败保留。 | 失败，不代表光学失败。 |
| `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v42/sweep_m2_curvature_sign_native.py` | 在四种M2曲率/OACF偏轴符号下扫描像面距离。 | v36原生模型副本在内存中改动；输出v42 JSON/CSV；POP_V2 Python，本机。 | 原生ZOS-API运行52组；负曲率支路显示焦点趋势。仅诊断，不保存模型更改。 |
| `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v43/sweep_m2_focus_refine_native.py` | 对负曲率M2两种OACF偏轴符号在800–830 mm以0.5 mm间距细扫。 | v36原生模型内存副本；输出v43 JSON/CSV；本机OpticStudio。 | 实际执行122组；识别`R<0,Y0<0,q≈813 mm`焦点支路。 |
| `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v44/build_converging_m2_fixed_image_model.py` | 从冻结v36模型创建独立v44，设置M2负曲率/负`Y0`、共用固定像面813 mm；保存并在新API实例重开回读。 | v36 `.zmx`→v44 `.zmx`与`model_build_report.json`；POP_V2 Python 3.11.15/pythonnet、本机OpticStudio。 | 保存/重开、许可证与参数回读通过；模型SHA=`e39dbf1a…4c937d88`。 |
| `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v45/trace_v44_three_wavelength_full_field.py` | 对110个物方场点、9条瞳光线、200/400/600 nm逐段原生DirectUnpol追迹；输出实际交点/方向、反射、路径、固定面映射、10对端距。 | v44原生`.zmx` + v13 API helper→`native_segmented_ray_data.csv`和JSON；本机OpticStudio。 | 2,970个场—瞳—波长组合/14,850端点记录；每波长/端点990条有效；几何闭合通过。摘要中的ROI尺寸方便字段有单位错，必须用v53更正值。 |
| `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v46/export_v44_native_layout.py` | 调用原生`Tools.Layouts.Open3DViewerExport`导出YZ/等轴测布局图，检查光学签名及模型SHA未变。 | v44 `.zmx`→两个PNG与`native_layout_report.json`；ZOS-API本机。 | 两张原生图导出成功；布局用81条显示射线，不替代v45完整场追迹。 |
| `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v47/derive_aperture_na_metrics.py` | 首次后处理；vignette文本类型假设错误。 | 读v44–v45文件；失败被v48替代。 | 失败保留，未写结果。 |
| `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v48/derive_aperture_na_metrics.py` | 修正vignette浮点读取；仍引用错误旋转矩阵键。 | 读v44–v45文件；失败被v49替代。 | 失败保留，未写结果。 |
| `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v49/derive_aperture_na_metrics.py` | 修正旋转矩阵键；仍假设追迹JSON含平面化valid字段。 | 读v44–v45文件；失败被v50替代。 | 失败保留，未写结果。 |
| `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v50/derive_aperture_na_metrics.py` | 首个完整镜面足迹/NA派生版本。 | 读v45原生射线；结果在v50目录。 | 结果保留但不权威：输入NA误从旋转后局部方向取值，ROI尺寸沿用v45 ×1000单位字段。 |
| `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v51/derive_aperture_na_metrics.py` | 改从保存的物面pupil方向计算输入NA。 | v45对象瞳方向和原生数据→v51 JSON。 | 输入NA修正；ROI尺寸字段尚待v52/v53改正。 |
| `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v52/derive_aperture_na_metrics.py` | 按原生倍率×200 μm重算ROI像面尺寸。 | v45 Jacobian和v44口径→v52 JSON。 | ROI单位更正；记录数标签由v53进一步明确。 |
| `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v53/derive_aperture_na_metrics.py` | 只读后处理镜面足迹/渐晕、像方采样NA、映射、五端spot/间距与有符号裸包层间隙。 | 输入v44 build report、v45原生CSV/JSON；输出`p1_derived_metrics.json`及`image_side_na_by_field.csv`；本地Python/NumPy。 | 实际执行成功；物方NA 0.0125，像方采样NA≈0.006277、近轴≈0.006249；非PSF/耦合验证。 |
| `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v53/seal_p1_manifest.py` | 对明确列出的37项代码/模型/报告/数组/PNG逐文件写SHA256 manifest。 | 输出v53结果目录`delivery_manifest.json`；Python标准库。 | 执行成功、缺项0；manifest SHA=`cabc014debcb303201f6fea9d0dac674951449437e73040b96cc14b91b16535b`。 |
| `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v53/REPRODUCTION.md` | 记录本地环境、冻结模型与代码路径、运行命令、验证边界和复跑新版本要求。 | Markdown；无运行依赖。 | 与交付一同保存。 |
| `work/02_analysis_code/b1_shared_image_zemax_20261102_p1_v54/correct_metadata.py` | 读取封存v53派生指标JSON，另存版本标签更正副本，并逐字段检查除元数据外内容一致。 | 输入v53 `p1_derived_metrics.json`；输出v54指标JSON和元数据校正回执；本机Python标准库。 | 已执行，退出码0；未启动OpticStudio、未重算光线；数值字段一致。 |
| `work/02_analysis_code/b1_shared_image_zemax_20261102_p1_v54/REPRODUCTION.md` | 记录v54输入/输出哈希、环境、命令和纯元数据修正边界。 | Markdown；无运行依赖。 | 已交付。 |

注意：native geometric ray optics只支持P1几何，不含波动衍射或真实硬件。光纤涂层、夹持/胶层/支架、弯曲和厂商OAP机械参数未核实。

## 2026-10-28 A_Yp block_35节点审计

| 文件 | 功能与接口 | 输入/输出、依赖与执行位置 | 版本/验证状态 |
|---|---|---|---|
| `../../work/02_analysis_code/receiver_roi_integration_20261028_accel_v4_postrun_audit/verify_A_Yp_block35.py` | 只读审计A_Yp的540组回收节点与continuation身份、签名、SHA、NPZ数据类型/形状/有限值 | 输入`.../block_35/recovered_nodes_A_Yp/`；写出块内审计JSON；本地Python/NumPy | 实际执行通过540/540；只说明检查点完整性 |

## 2026-10-28 A_Yp block_34节点审计

| 文件 | 功能与接口 | 输入/输出、依赖与执行位置 | 版本/验证状态 |
|---|---|---|---|
| `../../work/02_analysis_code/receiver_roi_integration_20261028_accel_v4_postrun_audit/verify_A_Yp_block34.py` | 只读检查回收的A_Yp continuation、284组NPZ/JSON节点身份、签名、SHA、Gram/reference形状类型及有限值；输出审计JSON | 输入`.../block_34/recovered_nodes_A_Yp/`；输出`.../block_34/block_34_integrity_report.json`；本地Python/NumPy | 实际执行通过284/284；仅节点完整性，不代表全谱科学资格 |


## 2026-10-28 接收端积分加速独立版本 v4r18_accel_v1 / v2

目录：`../../work/02_analysis_code/receiver_roi_integration_20261028_accel_v1/`（冻结比较失败v1）与`..._accel_v2/`（修正加载接口后的比较包）；对应输出分别在`../../work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v1/`、`..._accel_v2/`。两者由实际运行基线v4r17独立复制，保留其P2指标展平修复及P1/P2 r12前驱，不覆盖r17。

| 文件 | 功能与接口 | 输入/输出、依赖与执行位置 | 版本/验证状态 |
|---|---|---|---|
| `code/receiver_fourf.py` | `channel_jones_are_common`严格逐元素相等判断；`receiver_path_gram_polar(...,_force_general_transform=False)`对相同五路Jones一次形成13路径×4分量系数并变换全部5 ROI；260→52行；非相同Jones走原通用分支 | CUDA/CuPy + cuFINUFFT；输入13路径双偏振场、腔体上下文、5 Jones矩阵；输出`complex128`五ROI Gram；数值物理定义/1e-12 NUFFT不变 | v1/v2代码同源；CPU直接求和NUFFT替身的200/400/600 nm、共Jones与不同Jones回退对照测试通过；GPU等价尚待block_27 |
| `code/run_stage34.py` | P3/holdout/fullband延续；增加GPU通用/优化对照、已完成r17 A_D47节点核验、节点边界STOP_AFTER_NODE、生成gap从合并`cfg['case']`读取、旧节点导入时按新签名只读续行 | GH5/25源×2偏振、512²/1.6mm、0.625nm共644节点、严格ILS/五ROI/20001输出；CuPy/cuFINUFFT云端、结果保存block/continuation/NPZ/JSON | v1 block_26因接口误解包在模式比较前exit1，失败已收；v2增加4值返回回归测试，比较block_27正在执行/未确认终态。未宣称加速通过 |
| `code/prepare_accel_resume.py` | 只读核验r17包/输入/P3已完成节点、SHA与continuation；复制单个selection JSON到新输出，并写新版本的旧缓存只读索引 | 云端v4及r17输出/manifest→`accel_cache_import_index.json`；标准Python+NumPy，不运行光学/GPU模型 | v4执行退出0，索引到117个A_D47节点；完整证据和哈希见v4结果目录。仅为缓存身份/完整性验证，不代表光学科学资格 |
| `code/launch_stage34.sh` | 继承r17身份、持久盘/GPU UUID、包SHA、环境、共享锁、3300s软/3495s硬限；增加`compare`阶段 | 云端GPU-cloud4090直接启动，固定环境路径和单卡；block目录保存环境/身份/stdout/stderr/退出回执 | v1/v2 shell语法通过，v2远端package SHA通过；实际比较待完成 |
| `code/cloud_runtime.py` | P1/P2/P3统一CuPy/变换/探测器运行环境初始化 | 冻结环境`system_realism_stage2_cloud_20261020_v1`；远端执行 | 从r17原样继承，未修改 |
| `code/model.py` | 腔体基场、模式场与13条回返路径生成 | 固定native envelope、源元数据、配置；云端CuPy | 从r17原样继承，未修改 |
| `code/receiver_eval.py` | 五ROI、GH源点、偏振、case与接收算子汇总 | native字段/selection/config→mode rows与Gram汇总；云端 | 从r17原样继承，未修改 |
| `code/power_contract.py` | 固定接收器功率与兼容性契约 | 冻结接收设置/双偏振场；云端 | 从r17原样继承，未修改 |
| `code/receiver_port.py` | 旧接收器诊断端口 | frozen receiver snapshot→P1/P2兼容性对照 | 从r17原样继承，未修改 |
| `code/run_p1_p2.py` | P1/P2前驱身份与资格门禁；v1/v2的P3入口调用前验证r12 P1/P2 | r12 predecessor reports/nodes及新包manifest；云端/本地单测 | 从r17原样继承，不在v1/v2重跑P1/P2 |
| `tests/test_package_identity.py` | 版本/清单、接收器角谱、偏振、几何与真实返回场合同测试 | 本地固定Python unittest；无GPU | v1/v2继承，均通过 |
| `tests/test_stage34_contract.py` | P3输入/ILS/holdout/selection/边界停止/gap来源与加速数值替身测试 | 本地NumPy unittest；v2另测`load_native`四值解包，未启动科学模型 | v1 24/24通过；v2 25/25通过 |
| `REPRODUCTION.md`、`receiver_package_identity.json`、`receiver_package_manifest.json`、`receiver_package.sha256`、`static_review.json` | 版本身份、35逐文件manifest、36项校验、运行命令和验证边界 | 本地保存；云端运行脚本只校验读取 | v2当前固定`v4r18_accel_v2`，manifest SHA `22eecea18656fa3cf0b9a1cf9bc11183fe4c1014a84290e39d8c58f3f64ea2b8`；GPU科学验证待完成 |

明确未做：阶段B第二步跨case返回场共享；没有更新8769网页，不改变输入模型、候选范围、物理门槛或反演目标。v1失败不作为优化结果；GPU直接比较、完整光谱和P4盲反演仍未通过/完成。


## 2026-10-21 10:16 原阶段2终态导出新增1文件（cloud目录共34文件）

- `../../work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/summarize_collection.py`：纯本地数据后处理；`--snapshot`读取既有migration_readback/mode_readback/cloud_finished及已通过的groups原始数组，拒绝未验收快照，以独占目录写physical_summary/actual_sample_reference_ratio.csv和summary.json，含样品/参考通量、比值、匹配点源差、逐阶数量/已完成9阶门槛及来源SHA；不调用前向/反演/SSH，无隐式GPU或CPU物理回退。本次003快照实际输出610行CSV且读回计数及两组9阶中心值一致；7项目录静态测试通过，34源hash在static_tests_20261021T021541Z/report.json。非新的科学门槛判定，依赖原完整数组验算。
- 验证状态更新：原`collect_resume_v3.py`由仅AST变为003首次实际终态全回收/原安全解包/verify_migration+verify_modes通过122组5232cache；原源码未改。完整包/读回/原始输出在同名results/collection_20261020172611_20261021T021312Z/。没有新GPU提交或独立NA矩阵结果。

## 2026-10-21 OAP看似透射：只读诊断新增3文件，撤回物理光路通过解释

统一前缀 `../../work/02_analysis_code/zemax_native_layout_20261021_v1/`，详见[诊断](../06_Issues/OAP_Virtual_Propagation_Diagnosis_20261021.md)。原生图/数组文件读回通过不等于真实传播通过；此前遗漏反射奇偶与虚传播，现明确原模型和观察副本的 `forward_real_propagation_pass=false`。没有改模、图像翻转或重算全谱/反演。

| 文件 | 功能/输入输出/执行位置 | 实际验证状态 |
|---|---|---|
| `diagnose_reflection.py` | 两ZMX只读，原生CreateNormUnpol逐面1/2/3/4/5追迹49条→全局矩阵/位置/方向/法线/光程NPZ；本地现有ZOSAPI/NumPy | 第1组NPZ实际保存；NumPy bool JSON序列化失败，未改模型，原失败保留 |
| `diagnose_reflection_v2.py` | 独立机械序列化修复：仅bool转换/新02目录，同一诊断 | 两组实际退出0、逐面数组和JSON完整；最初未修正反射奇偶的向量检查为中间结果，不冒称Zemax不反射 |
| `audit_physical_propagation.py` | 仅读回02原生数组+ZMX MIRROR次数，反射奇偶修正物理方向，反射定律/真实有向距离/光程交叉检查→physical_propagation_audit.json | 实际通过诊断：2×49条反射误差≤7.351e-16，但镜后路径全部负，主光线−50mm，与原生光程变化一致；无新光学前向/无修模 |

## 2026-10-21 实际 Zemax OAP 光路原生可视化（新增5文件）

统一前缀 `../../work/02_analysis_code/zemax_native_layout_20261021_v1/`，结果在同名04_results目录，见[模型/原生图/复现说明](Zemax_Native_OAP_Visualization_20261021.md)。直接打开原native_initial_01/400.000000nm_x/nominal.zmx，不重建外部三维网格/不拟合光线；全部原生API在本地独占standalone实例执行，结束只关闭自己实例，原文件SHA未变。

| 文件 | 功能/关键接口 | 输入输出、依赖/执行位置 | 实际验证状态 |
|---|---|---|---|
| `inspect_api.py` | 反射已安装DLL的原生layout/tool/app接口 | 原ZOSAPI DLL→installed_layout_api.json；本地Pythonnet/netfx/现有connect_probe | 实际连接和接口清单通过，不凭较新版网上文档假设本机能力 |
| `export_native.py` | LoadFile实际原模型、原生3D/CrossSection导出、保存字节副本 | 原400nm ZMX→native_export_01/2张PNG/精确ZMX/报告；OpticStudio2024R1 | 两张3D成功，二维原生拒绝无轴系统，整体false与错误保留 |
| `export_native_v2.py` | 仅隐藏参考轮廓、原入瞳与22.86mm观察副本、YZ/Isometric原生导出、49光线追迹/光学签名比较 | 原模型→native_export_02/模型/原生图/报告；NumPy及ZOSAPI | 原入瞳两图和49射线实际成功；扩入瞳触发自动参考面半口径严格guard，失败保留 |
| `export_native_v3.py` | 独立机械修复v2：只排除0/1/5/16自动参考轮廓半口径、关原生箭头、新03目录 | 已存v2完整代码→native_export_03/4张原生图/3ZMX/2原生射线NPZ | 实际退出0、4个工具succeeded、两组49/49有效、实体光学定义/原始SHA未变；观察副本EPD确改1→22.86mm，不冒充原算例 |
| `audit_delivery.py` | 无新Zemax计算的ZMX光学字段/SHA/PNG尺寸非空/射线有限性和单位方向读回 | 原始/副本及03结果→delivery_audit.json、5文件SHA；本地NumPy/Pillow/标准库 | 实际passed：17面定义/实体孔径一致、精确副本一致、4图1800×1200、2×49有效；仅点源几何非有限源/实验精度 |

复用来源 `zemax_pop_validation_20261019_v1/connect_probe.py`（连接自己的新实例，未修改），无新第三方源码或环境复制。原生OAP为此前原厂参数定义的OffAxisConicFreeform，不是本次新建CAD或拟合面；单ZMX只显示有效轴上子源，不包含EQ99X灯泡内部或完整非相干源ensemble。

## 2026-10-21 01:27 原阶段2云续算v3独立运维新增4文件（共33文件）

统一前缀`../../work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/`，输出同名04_results；所有旧源/科学入口不改。4项新安全测试、7项原目录静态测试实际通过；source hash见static_tests_20261020T172622Z/report.json。

| 文件 | 功能/关键接口 | 输入输出、依赖/执行位置 | 版本/验证状态 |
| --- | --- | --- | --- |
| `resume_cloud_v3.py` | prepare/launch/status，显式sequence/snapshot/wait-anchor；前驱两原读回报告→完整精确文件hash、唯一intent/receipt | 117组4666cache已验收快照/原cloud manifest→resume_003_manifest(14308项)/cloud_run_003.receipt；本地Python+固定SSH alias | v3实际prepare/launch/status成功，云run20261020172611；不改科学模型 |
| `resume_guard_v3.sh` | 同inode共享flock/UUID/空卡/前驱退出/全部hash/pip freeze/无失败门禁，调用冻结run_cloud.sh | 云端原持久盘/环境/显式manifest→guard.exit/compute_started，3550+10s硬上限 | v3实际前置通过并进入GPU；锁持有至结束，不影响他人运行 |
| `test_resume_v3.py` | 4项语法/sequence安全/共享锁时限/前驱验收与不重复提交静态测试 | 本地保存代码→resume_003_static_tests.txt，无网络无物理模型调用 | 4/4实际通过；非科学资格 |
| `collect_resume_v3.py` | --sequence选择当前回执；终态回收当前manifest/guard+全部output，原长路径解包/verify_migration/verify_modes | 云run/guard退出→完整归档/collection/原数组读回，本地Python依赖原保存验算器 | v3 AST通过；003尚运行，本轮未执行终态收回，不冒称科学通过 |

复现命令、输入/环境/源hash/回执/日志/等待锚点见[[Stage2_Cloud_Reproduction_20261020]]；三波长理想RF/名义材料豁免/9阶未齐边界不变。

## 2026-10-21 商用全谱首次七参数近似反演（15个本地文件）

统一前缀 `../../work/02_analysis_code/commercial_spectrum_inverse_20261021_v1/`；输入/冻结源/环境/回执/数值结果在同名 `04_results_and_datasets/`，详见[实验报告](../04_Experiments/Commercial_Spectrum_Inverse_20261021.md)。不改原商业前向或原七参数方法；只部署下列v2接口。新数值资格通过不等于完整空间模型匹配，源积分收敛仍false，有限搜索非唯一性。

| 文件 | 功能与关键接口 | 输入输出、依赖与执行位置 | 实际版本和验证状态 |
|---|---|---|---|
| `common.py` | HERE/ROOT/OUT、sha/save；拒绝覆盖JSON | 本地路径/文件→SHA/UTF8 JSON；标准库 | 实际用于准备/回收/验收，不执行光学 |
| `prepare.py` | 分离观测/已知参考、冻结依赖、机械端口生成 | 原GH5/原仪器→新data与runner；本地NumPy/AST | 初版GBK读UTF8 JSON失败，两个NPZ保留；未用于部署，禁止原样重跑覆盖 |
| `prepare_v2.py` | 精确核对前驱NPZ，UTF8独立恢复，生成v2序列适配与资格入口 | 原失败代码+原始资料→data/frozen/runner_v2/audit；本地NumPy/标准库 | 实际成功，无CPU光学重放；原优化器调用AST一致，未知参数不进入known |
| `inverse_backend.py` | 初版已知玻璃/主光线/参考加权响应，继承原TMM候选方法 | data/frozen→候选谱/能量/Jacobian；CuPy或显式NumPy诊断 | 静态草案保留，未运行GPU；不作为已通过版本 |
| `inverse_backend_v2.py` | 同上，AST加载原ArrayNamespace修复device数组列表兼容；predict/energies/evaluate_local原方法不改 | B×7→严格ILS5×20001谱、能量及FD15；云GPU float64/complex128、chunk2 | 实际run01通过CPU/GPU谱max1.255e-14、标量TMM4.441e-16、Jac4.413e-11；近似模型非完整空间前向 |
| `source_bridge.py` | verify_sources/gpu_source_hashes/availability，不执行原生成入口 | 冻结文件/设备→SHA/实际驱动与runtime | 实际用于manifest，单4090确认；不是旧含默认参数的build_equations |
| `qualification.py` | 三个独立点/标量TMM/能量排序/Jacobian/有限性门禁初版 | 后端→qualification JSON；原NumPy/CuPy | 未执行初版，保留；实际用v2 |
| `qualification_v2.py` | 同一门禁指向v2后端 | 已隔离观测+独立参数→CPU/GPU与FD比较；仅云端执行 | 实际passed=true；门槛未变，非物理模型真实性资格 |
| `run_inverse.py` | 原优化流程机械端口与计时初版 | 五ROI观测+known→DE/局部结果；SciPy调度 | AST调用一致，未部署；实际v2 |
| `run_inverse_v2.py` | --instrument/--observations/--output/--seed；56总体DE40代+8局部候选 | 云端同一驻留GPU严格目标/FD，CPU SciPy→manifest/初值/候选/完整谱 | run01退出0/115秒；DE预算结束，5/8局部停止，最优xtol停止；单seed非唯一性 |
| `launch.sh` | 冻结SHA/环境/盘UUID检查、共享flock、空GPU、UTF8/单卡、3000秒上限 | 原只读venv→tmux内run01/完整console/起止/退出码 | 实际执行01:18:12–01:20:09退出0，未触硬限；不改装环境或中断他人任务 |
| `cloud_ops.py` | deploy/status/collect；有界SSH/显式allowlist/独立root/intent、UNKNOWN不重提 | 本地代码数据→manifest/tar/回执→终态完整collection；标准库/SSH | 部署SHA全部过；真实tmux已完成、2,177,190B回收成功、安全解包，未删远端资料 |
| `readback_and_plot.py` | --collection；先封存反演SHA，后读生成值评分 | 完整NPZ/summary→readback JSON/全谱CSV/PNG；本地NumPy/Matplotlib，无光学前向 | 实际形状/有限性/原观测/残差精确闭合及CSV全值精确读回过，图已查看；科学资格false |
| `static_audit.py` | 不导入模型的AST/继承接口/优化器调用/部署SHA/known隔离检查 | 本地源码+manifest→local_static_audit_01.json；标准库 | 实际passed，静态检查不代替科学资格；一次性输出不覆盖 |
| `collect_environment.py` | 只读回收原环境freeze/校验文件并核SHA | SSH读取既有环境→environment/和runtime_paths；无安装 | 实际回收SHA599454de…f764匹配；本地Python3.12.4/NumPy1.26.4/Matplotlib3.8.4仅后处理 |

冻结原始来源复制在结果目录 `frozen/`：`seven_backend.py`、`invert_blind.py`、`interfaces.py`、`commercial_model.py`、`cloud_runtime.py`、`array_namespace.py`，均标记为原项目来源保存副本，逐项SHA见部署manifest。运行时仅AST选取需要的方程/类，不执行旧全局生成参数或main；cloud_runtime只作为响应来源参照，不调用其旧项目初始化。非新增第三方环境源码，未重复运行旧资格全集。

- 2026-10-21 01:12验证状态更新（无源码改动）：原`../../work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/collect_resume_v2.py`由“仅AST”变为首次实际终态回收通过；41,357,953 B包及原安全解包/verify_migration/verify_modes通过117组4666cache，结果为同名results/collection_20261020144402_20261020T171047Z/unpacked/。原始输入/环境/源码/hash不变，本次没有新科学提交；仍非9阶齐/全谱/OAP验证。

## 2026-10-20 22:46 原阶段2云端续算002独立运维层（新增4文件，原25不改）

统一前缀`../../work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/`，输出同名04_results目录；非商用工程模型。3项新安全测试和原目录7项静态测试实际通过，终态112组4098cache原读回通过，002已GPU运行但未终态。

| 文件 | 功能与关键接口 | 输入/输出、依赖/执行位置 | 版本与实际验证状态 |
| --- | --- | --- | --- |
| `resume_cloud_v2.py` | prepare/launch/status；先验证112组前驱，原analyze导出560ROI行；生成12,590项hash、唯一intent/持久回执，拒绝重复launch | 本地快照/冻结manifest/原分析代码→resume_002_manifest、cloud_run_002.receipt与SSH原始日志；本地Python调云SSH | v2已prepare/launch/status，云run20261020144402；仅运维/分析不改变科学输入 |
| `resume_guard_v2.sh` | 同inode共享GPU flock，磁盘/GPU UUID/空卡/hash/pip freeze/无失败门禁，调用原run_cloud.sh | 云端已冻结数据/环境→guard.exit/compute_started；3550s+10s上限 | v2已实际通过12,590项前置及进入GPU；共享锁一直持有，不改他人任务 |
| `test_resume_v2.py` | 3项AST/共享锁与时限/前驱读回与重复提交保护静态测试 | 保存源码→resume_002_static_tests.txt；本地unittest，无网络无光学前向 | 3/3实际通过；不是科学验证 |
| `collect_resume_v2.py` | 002终态专用全输出回收、安全长路径解包、原verify_migration/verify_modes再验CPU/GPU及finished | 当前002回执/exit/guard.exit→完整归档/collection/数组读回；原长路径解包器与原验算器 | 仅AST检查通过；002尚运行，本轮未执行，不称已读回 |

运行输入/配置/种子/依赖均沿用原冻结manifest，不新造随机种子；源hash在`static_tests_20261020T144544Z/report.json`，复现及实际数值见[[Stage2_Cloud_Reproduction_20261020]]。

- 2026-10-20 21:20新增`../../work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/estimate_remaining.py`（该目录现25文件）：只读原模式元数据目录/精确cache_key集合和本运行计时，不执行光学前向、不提交或改配置；实际枚举9660总唯一模式/3915已有/5745剩余，385新模式实测速率5.484s/个，剩余8.752纯GPU小时，当前块约989s。同名results/eta_20261020T132032Z.json留证；q9尚无实测，±25%仅粗略规划区间，不含其他任务/排队/重试或额外收敛。110/150为远端进度，本地107验收未擅自增加。

## 2026-10-20 20:46 原阶段2新云实际运行：24文件

目录`../../work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/`，下表为新增18文件；此前6个probe/cloud_ops/inspect文件继续保留，下文有逐文件历史。实际源派生副本在同名results/derived_sources；4文件仅3根路径/云执行ID替换，反向AST等同，原配置/hash/缓存键不变。[实际控制与复现](Stage2_Cloud_Reproduction_20261020.md)。

| 文件 | 功能/输入输出/接口 | 执行位置与验证状态 |
|---|---|---|
| initialize_data_disk.py | 用户许可后精确20GB /dev/vdb/无签名/非系统盘→ext4/mount/单项fstab备份UUID | 云实际一次成功，不许无授权重跑，不动vda |
| build_cloud_bundle.py | 原10863文件/106组3530cache核SHA；4源路径和云ID归一AST | 本地实际新包/hash通过；不是GPU资格 |
| prepare_environment.py | 五CUDA12.0轮/micromamba官方元数据SHA；原科学版本外环境依赖 | 本地下载/核验通过，无模型执行 |
| stage_core_files.py | 精确3种子/环境大档案白名单传输/原hash | 实际远端SHA通过，无删除/镜像 |
| deploy_cloud.py | 明确文件清单/完整SHA、已传3档仅核验、原Python离线显式表、唯一环境nohup | 实际18文件/附加hash与bootstrap退出0 |
| bootstrap_cloud.sh | 独立盘/身份/独占标志，原Python和23科学库/5 CUDA轮安装/check | 云实际ENVIRONMENT_READY/pip check/import通过；系统CUDA/驱动未改 |
| verify_and_unpack.py | 正则文件安全路径、10863逐项SHA/原config/106组3530cache核验 | 云文件管理实际seed_verified通过 |
| configure_cuda_layout.py | 私有CUDA12头文件/ptxas链接与库目录记录 | 云环境实际通过，不覆盖系统CUDA11.8 |
| cpu_gpu_control.py | 云内同冻结CPU方程n128/12返回，NumPy-FINUFFT对CuPy-cuFINUFFT paths/Gram | 真正云数值通过3.1873e-13/2.0323e-13≤1e-9，非生产积分收敛 |
| cloud_entry.py | 云host/PID/无Slurm元数据→CPU/GPU门禁→原driver和mode.main；异常/终态留存 | 真正云运行已过原尺寸控制并生成新模式；终态待验 |
| run_cloud.sh | 独立盘/READY、GPU0/私有CUDA12/2线程/云ID、退出留存 | 实际SHA/bash语法/执行通过，非sbatch |
| launch_cloud.py | 本地意图先写/远端独占意图/空GPU、nohup3550+10s、持久回执 | 仅一次启动20261020124417/父16771；已有意图不盲重试 |
| status_cloud.py | 云环境/PID/实际输出/错误/GPU只读快照 | 已多次实际执行；旧种子progress不当新进度 |
| test_cloud_static.py | 7项AST/配置/hash/单GPU/时限/精确磁盘范围元数据测试 | 本地实际7/7通过，零网络零模型，不当GPU资格 |
| run_static_tests.py | 本地测试原始流/环境/全部源SHA保存 | 实际124323Z、124900Z结果通过 |
| wait_cloud.py | 原UTC12:32:04起点3600s、30s前台只读；终态collector；UNKNOWN不重启 | 实际前台运行，UTC13:32:04止，不创建自动化或取消GPU |
| collect_cloud.py | 仅终态稳定完整output/环境/日志包/SHA/安全解包/原verify_migration及verify_modes | 已保存/AST；尚未终态执行，失败亦保留 |
| checkpoint_cloud.py | 运行中仅不可变闭合组精确cache/控制/云manifest；原audit/analyze导出实际CSV/图 | 20:55实际通过107组/3612闭合依赖cache/535行CSV，Gram重建1.053e-15；非终态。旧formal manifest明确本地参考，不当云部署同字节声明 |

实际GPU控制与远端进度分别保留原始流；新整组须完整本地数组读回后计数。三波长理想RF设计、材料名义豁免/9阶尚未完成，不称全谱或实验精度。另一commercial工作流等待本运行，不能擅自关机/干涉其代码。

## 2026-10-20 商用全谱直连云主机 v5

目录`../../work/02_analysis_code/commercial_optical_train_cloud_20261020_v5/`，只处理商用全谱，不混入原阶段2。实际状态见[云复现记录](Commercial_Fullband_Cloud_Reproduction_20261020.md)，不能以文件存在当数值通过。

| 文件 | 功能、关键接口、输入输出 | 依赖/执行位置、版本与验证状态 |
|---|---|---|
| collect_nodes.py | 按原输入计算189精确key；显式回收不可变NPZ/完成JSON/元数据 | 本地标准库；初次WinError206，未进入SSH，失败保留 |
| collect_nodes_v2.py | stdin传478路径，安全解包，不假定旧job终态 | 本地SSH/tar；实际回收11.6MB，478成员通过 |
| verify_nodes.py | 逐189NPZ/93metadata核SHA/schema/dtype/有限性/功率/Gram闭合 | 本地NumPy后处理；nodes_readback pass=true，不是光谱/有限源资格 |
| prepare_wheels.py | 同科学版本cp310离线wheels与SHA | 本地pip；9 wheels实际取得 |
| prepare_cuda12_wheels.py | 新525驱动所需用户态CUDA12.0/FFT四个精确wheel | 本地pip；实际取得，不修改驱动，运行资格未由下载建立 |
| cloud_ops.py | 稳定SSH别名、有界真实返回码/原始流/时间记录 | 本地标准库；失败与20:33成功探针均保留 |
| network_probe.py | 只读比较直连与现有HTTP CONNECT，不传凭据 | 本地socket；实际两路径未得SSH banner，后续连接已恢复 |
| prepare_current_disk.py | 用户授权后一次性主机/盘尺寸/签名检查再初始化 | 本地+已保存06配置脚本；实际退出2：已挂载而拒绝重复格式化 |
| adopt_mounted_disk.py | 复核当前挂载UUID/ext4/20GiB并建立本项目可写父目录 | 本地SSH；实际通过，无格式化 |
| build_cloud.py | 原v4机械迁移runtime/smoke/finalize并做AST等价 | 本地标准库；实际通过；原科学参数未改 |
| cloud_runtime.py | 云上下文检查、单GPU初始化与严格Detector | 云CuPy/cuFINUFFT；仅guard相对v4变更，AST审计通过，运行状态见新回执 |
| cloud_smoke.py | 400nm GH3与既有CPU控制比值/Gram及仪器闭合 | 云单GPU；数学AST与v4相同，需实际读回 |
| cloud_finalize.py | 189缓存原forward指纹读取，GPU连续谱与ILS/holdout/GH比较 | 云单GPU；仅导入、上下文、指纹清单位置变化，未改数学/门槛 |
| model.py | 名义有限源逐模式载波、非相干原始功率与Gram累加 | 原v4逐字身份副本；SHA0841f6ad…，非本轮新物理定义 |
| config.json | 固定光路、源、ROI、薄膜、门槛与近似边界 | 原v4逐字副本；SHAa468d2d9… |
| initial_plan.json | 5nm响应节点、锚点与独立holdout计划 | 原v4逐字副本；93λ/189组，不等于GH7全谱 |
| requirements_runtime.txt | 六个原科学库精确版本 | 原v4逐字副本；用于新cp310环境 |
| build_bundle.py | 517显式成员本地归档/SHA/逐字节读回 | 本地标准库；503MB归档实际通过 |
| install_cloud.py | 持久盘独立venv、离线pip安装与pip check/freeze | 云Python3.10；环境准备，不执行物理模型 |
| finish_environment.py | 核实际venv与pip freeze，另存环境SHA | 云venv；补充入口，不改科学包版本 |
| device_probe_cloud.py | 实际hostname/driver/runtime/GPU/运行号 | 云CuPy；恰好一个设备门禁，不冒充Slurm |
| run_cloud.sh | 初稿严格清单检查、单项目锁与smoke/finalize | 云bash；保留未用，实际选择v2共享锁入口 |
| run_wrapper.sh | 初稿时间/PID/完整流/退出码 | 云bash；保留未用，不热改 |
| run_cloud_v2.sh | 独立运维SHA、共享GPU锁、原科学smoke/全谱执行 | 云bash/tmux/单GPU/3600s；不替换科学函数 |
| run_wrapper_v2.sh | 唯一运行号started/stdout/stderr/exit持久记录 | 云bash；实际启动入口 |
| deploy_and_launch.py | 显式deploy/install/smoke/finalize/status/collect；回执UNKNOWN保护 | 本地SSH/归档；部署已开始，具体运行状态见逐回执 |
| prepare_linalg_wheels.py | 原GPU spline的cuBLAS/cuSOLVER/cuSPARSE12.0离线依赖 | 本地pip；实际下载；无约束传递nvJitLink最新轮保留但不部署 |
| prepare_nvjitlink.py | 传递依赖明确固定12.0.140，避免隐式最新运行库 | 本地pip；实际取得并hash，版本冻结 |
| install_cloud_env_v2.py | 独立.venv_gpu_v2安装完整GPU库/检查/新环境hash | 云Python3.10；保留第一环境，不热改运行代码/科学版本 |
| build_linalg_overlay.py | 四个精确补充wheel与运维v2显式归档 | 本地标准库；初次先于下载完成而缺manifest，未连远端；随后依赖齐全才构建 |
| run_cloud_v3.sh | 独立env_v2、完整CUDA路径、共享锁与原科学入口 | 云bash；v2入口保留，使用新冻结运维版 |
| run_wrapper_v3.sh | v3启动的实际时间/PID/stdout/stderr/退出码 | 云bash/tmux；不覆盖旧日志 |
| linalg_ops.py | 新补充包安装及v3启动/状态，唯一回执 | 本地SSH；与科学包分离，不自动重复UNKNOWN动作 |
| prepare_shared_lock.py | 原子创建共享GPU锁，不替换既有inode | 本地SSH；实际创建/权限检查通过，不干预其他会话 |
| qualify_smoke.py | 调用原v4完整数组门禁，成功后才上传资格JSON及核SHA | 本地NumPy/SSH；新云实际资格以回执为准，不以smoke文件存在代替 |
| verify_fullband.py | 全部全谱数组shape/dtype/有限性、功率比闭合、CSV、holdout与GH标志复核 | 本地NumPy后处理；不进行CPU光学前向，不降低科学门槛 |
| prepare_queue.py | 机械迁移完整CPU数组门禁，冻结云顺序工作流 | 本地标准库；CPU gate数学AST等价与归档hash实际通过 |
| remote_verify_smoke.py | 原v4门禁只改导入/CPU参考位置，校验所有返回数组 | 云CPU读回；原CPU参考SHA不变；非CPU物理前向，实际结果待运行 |
| run_cloud_v4.sh | 继承工作流共享锁，核原code/运维/工作流/输入/环境hash | 云bash；科学入口不改，v3版保留，实际队列采用本版 |
| run_wrapper_v4.sh | v4子阶段独立时间/进程/流/退出码 | 云bash；不会覆盖原日志 |
| compute_pipeline.sh | 串行smoke→完整数组gate→全谱，失败即停 | 云tmux；整段GPU时间上限3600秒；不是反演/全局优化 |
| wait_and_compute.sh | 等既有监督进程退出及GPU无占用后持共享锁计算 | 云bash；等待上限3600秒，compute另限3600秒，当前已启动WAITING，不取消既有进程 |
| launch_workflow.py | 唯一工作流source包/回执/会话创建与实际状态确认 | 本地SSH；20261020_2048会话已真实创建并复核，非GPU已开算 |
| save_local_inventory.py | 本地所有实际源SHA/AST/逐文件索引及本轮等待边界 | 本地标准库；静态交付检查，不冒称科学通过 |
| run_utf8_v1.sh | 独立UTF-8启动层，原科学/输入/环境版本不改 | 云bash；原全谱ASCII读取失败后新回执实际退出0；非热改 |
| resume_utf8.py | 原smoke本地重验、原失败回收、编码修复唯一启动回执 | 本地NumPy/SSH；新fullband_20261020_2158_utf8实际完成；初次资格字节SHA因CRLF不同而失败保留 |
| reconcile_qualification.py | 原远端资格与本地读回JSON/换行规范化比较 | 本地标准库/SSH；结构与全部值精确相等、仅CRLF/LF差；未覆盖任一资格文件 |
| plot_fullband.py | 已验证GH5保存数组全带与399–401nm图，无光学重算 | 本地Anaconda NumPy1.26.4/Matplotlib3.8.4；实际PNG/manifest与目视检查通过；bundled Python缺matplotlib失败保留 |
| audit_handoff.py | 全部源SHA/AST/索引/原归档不变/新smoke与全谱读回最终核对 | 本地标准库；不把有限源收敛false改成true，保留原44文件库存 |

冻结依赖身份副本：同名results/`frozen_dependencies_cloud_01/`内`code/receiver_port.py`、`code/power_contract.py`及7个`frozen_snapshot/.../*.py`来自已核v4清单，均按原SHA保留；属于原科学源码运行副本，不是新实现，不凭副本存在认定新云GPU通过。环境06目录`rented_gpu_host_20261020_v1/`的7个早前探针/初始化脚本及ssh_config是运维配置，不列为分析代码；实际命令/证据在本页云复现入口与sources/log登记。

## 2026-10-20 原阶段2直连云GPU迁移：公钥前置

目录 `../../work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/`，只处理原150组有限源任务，不混入商用全谱分支。用户指定新云目标覆盖旧集群策略；原科学源/门槛/106组缓存不改。

| 文件 | 功能、接口、输入输出 | 依赖、位置与实际验证状态 |
|---|---|---|
| probe.py | 固定ubuntu@111.14.140.117:22的公钥SSH只读探针；输入同目录shell；独立时间戳目录保存命令/时间/SHA/真实SSH退出码/原始流 | 本地Python标准库；实际执行，SSH255认证拒绝；非GPU验证 |
| probe_host.sh | 身份、nvidia-smi、磁盘/挂载、Python与本用户进程；不安装、不Slurm、不运行模型 | 拟在云主机bash；本轮认证失败未进入远端，内容未实际执行 |
| probe_with_shared_key.py | 导入原探针，仅显式加入用户给定私钥本地路径和IdentitiesOnly=yes；不读取密钥内容 | 本地标准库+probe；实际返回0，原probe_host.sh已远端只读执行，4090/数据盘/无GPU进程证据成立，非科学闭合 |
| probe_alias_v3.py | 解析最新GPU-cloud4090别名，固定核HOST/User/Port后原只读探针 | 本地标准库；严格别名HostKeyAlias未登记失败保留，不绕过密钥验证；后由cloud_ops的既有IP键核验接续 |
| cloud_ops.py | 每次核用户SSH别名、严格既有IP主机键、公钥/有界query原始流和源SHA；明确新文件独占upload后远端SHA门禁 | 本地标准库；fresh_cloud_inventory返回0，新4090/旧驱动实查；后3次metadata连接超时；upload尚未调用、未生成科学任务 |
| inspect_cloud_storage.py | 只读lsblk容量/blkid/wipefs -n签名/findmnt/CUDA路径/网络表头；无格式化/安装/模型 | 经cloud_ops远端bash；三次SSH255端口timeout，脚本尚未执行，不称存储/CUDA已通过 |

初次失败证据同名results/probe_20261020T090718Z保留；指定密钥成功探针为probe_20261020T091421Z，更新上表shell“尚未执行”的初次历史状态。[复现与失败原因](Stage2_Cloud_Reproduction_20261020.md)。尚无云GPU任务/新增科学结果，不以文件存在当通过。

20:22新目标为36.103.199.179，新实例证据fresh_cloud_inventory_20261020T122008361779Z；上方17:14的111.14.140.117驱动/数据盘仅历史。后3次storage_runtime_readonly SSH超时、无远端写入/科学运行，已请用户恢复连接；无自动化/等待器。

## 2026-10-20 原阶段2 scxm685接续：最新106组实际结果

目录`../../work/02_analysis_code/system_realism_stage2_scxm685_migration_20261020_v1/`，与商用光路另一分支分离。用户更新技能并明确批准gpu_5090（技能原gpu名称实际无效）；不降科学门槛，不把部署/本地测试当GPU通过。

| 文件 | 功能/接口/输入输出 | 依赖、执行位置与验证状态 |
|---|---|---|
| probe.py | 新别名SSH执行probe_new.sh，保存原始流/环境/hash | 本地标准库；身份/配额成功，首profile探针失败保留，无真实提交 |
| probe_new.sh | 身份/调度/存储/module元数据 | 新登录节点；set -u/profile冲突失败，未数值计算 |
| probe_partition.py | 独立精确分区探针及原始流/hash | 本地标准库；实际运行成功，非真实sbatch |
| probe_partition.sh | scontrol分区/gpu test-only/module/配额/queue | 实查gpu不存在，run300GB/home约1GB；用户后批准5090 |
| recover_previous.py | 旧277286成功终态→原完整collector/verify/analyze | 本地+旧账号只读；106组/3530cache/530行CSV实际验收通过 |
| config.json | 明确scxm685/5090/8CPU/1h/新run根/106种子/3530缓存 | 用户授权运维配置，不改物理config |
| ops.py | 有界SSH/环境bootstrap/23原轮+80.9工具离线安装/hash | 新登录节点只做环境与import；真实就绪以ENVIRONMENT_READY日志为准 |
| build.py | frozen allowlist+最新精确cache，三路径归一AST核查，10863文件包 | 本地实际执行通过，源配置/driver字节不变；不代表新GPU通过 |
| remote_batch.sbatch | 实际Slurm根/1GPU5090/8CPU/1h/hash/设备/原driver入口 | 新GPU节点；正式运行以回执/设备闭合为准，未凭静态断言通过 |
| continue_run.py | deploy/submit/status/wait/collect，持久UNKNOWN/独占提交与≤1h等候 | 本地标准库+原collector/WaitBudget；已有回执不重复提交；科学失败停止 |
| test_preflight.py | 15个本地源/输入/cache/阈值/回执/状态测试，保存环境/hash | 实际15/15通过，无联网/提交/新GPU科学证明 |
| offline_python.py | 按旧conda-meta 26个URL/SHA准备46MB精确Python3.11.17离线包；失败门禁后显式离线创建并复用科学wheel安装 | 本地下载/hash实际通过；新登录节点仅安装/import，非模型数值；原online失败保留 |
| recover_environment_v2.py | 核680秒UNKNOWN/不存在前缀与PID2744964准确命令，仅结束本项目卡住安装器并离线接续 | 已实际核实/停止准确PID，未停止GPU或其他项目安装器；环境是否成功以实际READY/原始流为准 |
| node_environment_v3.py | 官方conda-pack wheel核SHA/23科学轮复用/临时盘环境构建与可迁移归档 | 本地+新登录节点仅环境；实际pip check/import/环境归档hash通过，非数值模型 |
| build_node_environment_v3.sh | 核实第二卡住安装器3045680仅结束该进程；在新mktemp本地盘建原3.11.17+科学库/打包 | 实际执行成功，原失败/共享盘cache均保留；无批量删除/模型计算 |
| remote_batch_node_v3.sbatch | 环境/科学双hash、GPU节点tmp解包/conda-unpack、原driver、实际batch+环境hash入output | 新单GPU5090/8CPU/1h入口，不用旧固定environment前缀；真实科学状态看回执/控制/数组 |
| run_node_v3.py | 独立node_runtime manifest、唯一submission_node_v3_001回执/远端锁、防同模式副本、≤1h等待 | 不干涉另一commercial分支；原submit入口留存不再运行，未知先协调 |
| test_node_v3.py | 8个新入口资源/双hash/原driver/回执/本地AST门禁 | 实际8/8通过，无网络/提交；与原15项分开，不当GPU科学通过 |
| finish_deployment_v4.py | 原tar只读协调/原16:34起点≤1h、终态全hash修复 | 未完成后明确停止/替代，原始记录保留；无GPU提交 |
| repair_archive_v5.py | 只做archive白名单文件/哈希/路径管理，最多保留一个在途半文件后补齐 | 新登录节点文件管理，未完成门禁后停止，不当科学通过 |
| finish_deployment_fast_v5.py | 只停止准确旧本地协调器/原tar3428191，上传逐字节复制元数据助手 | 原记录/部分部署保留；后被v6替代，无模型数值/批量删除 |
| node_prepare_v6.py | 计算节点10864种子文件哈希→3依赖根位置替换/归一AST→实际源码/根证明 | 已保存/静态检查，因控制器故障尚未计算节点执行，非实际GPU通过 |
| remote_batch_node_v6.sbatch | 单GPU5090/8CPU/1h、5扁平hash、节点临时环境/全数据包、原driver、退出整包持久化 | 实际新冻结入口/hash/bash语法已核；尚无真实job，不用旧v1/v3入口 |
| run_node_v6.py | 新入口部署、前驱验收/终态、防同模式副本、持久UNKNOWN回执/锁唯一sbatch | 部署通过；两次前置mgt01 DOWN在sbatch前停止，无新回执或GPU数值 |
| submit_guarded_v7.py | 首次资源前置16:50到17:50的固定1h预算，单次安全前置适配 | 实际仍DOWN，未到sbatch；有回执绝不再提交，不重置等待 |
| finalize_attempt.py | 汇总实际106/3530/530行、环境成功、控制器失败/无回执与全部26源hash | 本地实际保存attempt_outcome_20261020_v1.json；非新GPU资格 |

包内`code/driver.py`是原account_migration_v1已执行driver逐字节保存副本；dependencies/modes第三方与原冻结代码来源逐文件在bundle_manifest.origins，不混同本次新科学开发。[复现与实际结果](Stage2_Scxm685_Reproduction_20261020.md)。

## 2026-10-20 商用全谱v4迁移scxm685与旧277248回收

目录`../../work/02_analysis_code/commercial_optical_train_fullband_20261020_v4_scxm685/`。用户确认使用实际集群资源；公共5090/4090 test-only通过，HP拒绝，选择gpu_5090。原共享盘venv客户端600s超时保留、远端终态未知且不使用；独立fastenv_v2已安装/搬移导入/hash通过。真实1718308已COMPLETED0:0，排队3s/运行104s，完整NPZ本地门槛通过。全谱首块1718321已真实提交（16:27:19、最新PENDING Priority），189输入hash全过、1GPU8CPU1h，不把单点当全谱通过。32个本地代码/配置/入口，输入源、原始失败/哈希证据与复现见[本地复现](Commercial_Fullband_Scxm685_Reproduction_20261020.md)。

| 文件 | 功能/关键接口、输入输出 | 依赖/位置、版本与实际状态 |
|---|---|---|
| preflight.py | query(command,label,limit)；新身份/存储/控制器/模块→有界原始stdout/stderr/JSON | 本地标准库/SSH；实查scxm685、run01显示300GB、四实际分区，连接超时UNKNOWN保留 |
| check_partition.py | 原技能字面gpu的test-only，绝不创建作业 | 本地SSH；本轮两次SSH255，不推断为GPU满；未用于真实提交 |
| available_resources.py | 新用户授权实际分区后四候选dryrun/CPU规则/模块 | 本地SSH；公共两者rc0、HP两者rc1，模块Python3.12.12/CUDA12.8实查；试提交编号非实际job |
| verify_previous_smoke.py | 固定旧277248完整NPZ/设备/功率比/CPU-GPU差读回 | 本地NumPy，不运行前向；实际通过，queue2350s/runtime142s，非全谱/新环境资格 |
| build.py | v3显式白名单/hash、科学8文件逐字保存、依赖/离线轮→初稿tar/manifest | 本地标准库；实跑40文件初稿，不使用为最终包，源/原guard保留 |
| repack.py | 保留初稿，固定本轮原等待起点/截止，生成最终41文件包/code_02 | 本地标准库；实跑，允许的初稿改动仅ops等待/归档定位，不改变科学8文件 |
| audit.py | AST、41文件本地hash/44tar成员完整读回、保存初稿清单后提升最终checksum | 部署后本地标准库；实跑通过，不改远端冻结包，不跑物理 |
| ops.py | deploy/install/submit/status/collect；显式独立根、环境ready/hash、精确dryrun、唯一UNKNOWN/真实回执、终态安全回收 | 本地标准库/SSH/scp；上传hash通过、安装中，最终code清单由audit.py提升；回执以实际新JSON为准 |
| install_env.sh | 当前模块+全轮hash、独立venv离线安装/pip check/import/环境freeze/ready | 新账号登录节点仅环境操作；正在实际执行，不运行物理，不借用旧环境 |
| remote_batch.sbatch | gpu_5090/scxm685/1GPU8CPU1h；启动诊断/hash/device、smoke或受控batch入口 | 计算节点Bash/CUDA/独立venv；本地保存并远端hash通过，实际运行另验；不使用dirname美元零 |
| verify_smoke.py | --collection/--job/--output；终态NPZ所有数组形状/dtype/有限性、正功率、代数/比值/严格仪器与CPU-GPU原门槛 | 部署后本地NumPy辅助；已对277248实际控制通过，新作业待用；不修改冻结源 |
| environment_status.py | 显式独立目录的ready/venv/pip存在与mtime、进程comm/elapsed及个人空间只读核查 | 部署后本地SSH辅助；实际确认installer在运行，无重复安装/提交或物理计算 |
| environment_detail.py | 只读核本轮已知installer进程链/ensurepip参数/元数据mtime | 部署后本地SSH；实际定位等待在venv/ensurepip文件安装，非GPU作业，不擅停安装 |
| test_submission.py | 六项纯本地fake-query：真实提交前dryrun/UNKNOWN先写盘/已有回执和其他任务阻断/资源合同 | 本地标准库/mock；6/6实际通过，网络0/真实job0，模拟123456/987非实际回执，全部测试材料保留 |
| install_fastenv_v2.sh | 独立临时盘安装固定八轮、pip check/freeze/import、单tar保存、另目录搬移对照及ready/hash | 登录节点只做环境；实际完成rc0及搬移导入通过，不覆盖原venv，不跑物理 |
| remote_batch_fastenv_v2.sbatch | 同1GPU8CPU1h，核原code/新增script/envhash，计算节点临时盘展开同环境后运行原smoke/batch | Bash/CUDA；实际1718308设备/环境/数值通过，GPU代码未变，原fingerprint保留 |
| fastenv_ops_v2.py | deploy/install/submit/status/collect；三新增脚本独立清单/包、唯一回执与终态回收 | 本地SSH/标准库；环境实际rc0、ready单次查询SSH255保留，后续完整hash通过；唯一1718308已回收通过 |
| test_fastenv_v2.py | 最终fast入口六项纯mock：UNKNOWN落盘/已有回执与活动任务阻断/精确dryrun/资源 | 本地标准库；6/6实过、0网络0真实job，模拟654321/987非实际job |
| final_status.py | 一连接核真实回执、sacct/squeue、实际环境版本/单tar大小/hash、原环境ready状态 | 本地只读SSH；实查1718308运行中与环境622202880B，后续终态见完整回收 |
| full_inputs.py | build/deploy；v2已审计93λ/186场文件→显式189文件/1.512GB单tar、输入清单/hash、独立data根 | 本地标准库/SSH；逐项原hash核对、实际构包并上传，无新光场计算；远端完整hash是batch前置 |
| batch_ops.py | submit/status；本地smoke完整数组hash与实际终态、队列/原code+新entry+完整输入hash、精确batch dryrun后唯一001回执 | 本地SSH/标准库；1GPU8CPU1h/3180s软预算，93λ/189组、FINALIZE=0；实际作业看batch_submission_001，不盲重提 |
| test_batch.py | 实际本地smoke gate及六项纯mock：旧终态/活动任务/UNKNOWN/重复回执/批次合同 | 本地标准库；7项全部通过，0网络0真实job，模拟123987/456非实际job |
| delivery_audit.py | 全部本地Python AST、逐文件索引、最终冻结/附加bootstrap hash和真实smoke/批次回执→时间戳交付审计JSON | 本地标准库；实际对32文件/冻结原包与附加入口hash执行通过，最新含1718321回执，不执行物理/不清理 |
| input_recovery.py | inspect/verify/recover；输入解包进程及明确文件mtime只读检查，原tar仍活跃时拒绝重叠恢复 | 本地SSH；两次实际inspect确认原tar先活跃后自然完成，未重叠/未取消；verify/recover分支未执行，最终189项hash由batch前置实际全核通过 |
| config.json | v3工程名义光路/有限源/采样/门槛逐字保存 | hash完全相同；不是新科学模型或生产放行 |
| initial_plan.json | v3的85响应+8谱留出计划逐字保存 | hash完全相同；93λ全场仍本地，未因此重算 |
| model.py | v3模式自身载波、原始功率非相干累加与Gram保存副本 | NumPy/CuPy；逐字相同，新环境资格待跑 |
| gpu_smoke.py | v3 400nm/GH3与原CPU参考/严格仪器闭合保存副本 | GPU/CuPy/cuFINUFFT；逐字相同，新作业未验，不把部署当通过 |
| gpu_batch.py | v3精确输入缓存、逐job NPZ/continuation及3180s软块保存副本 | GPU；逐字相同，未启动全谱 |
| gpu_finalize.py | v3原Gram→完整仪器/谱留出/GH检查保存副本 | GPU；逐字相同，未执行全谱重建 |
| gpu_runtime.py | v3相对snapshot定位、Slurm单GPU约束和严格Detector保存副本 | 逐字相同，新目录保留冻结模型guard，没有新物理更改 |
| requirements_runtime.txt | v3六个最小依赖固定版本保存副本 | 配套8个Python3.12 Linux轮已完整上传/hash通过；环境安装状态另验 |

7份frozen_snapshot依赖、receiver_port.py/power_contract.py/device_probe.py为既有hash固定运行保存副本，其来源、相对路径和逐文件hash由deployment_02.json记录，冻结依赖保存在results而非复制大环境；原来源在v3索引，不赋予额外科学资格。

## 2026-10-20 原阶段2等待控制改为最多1小时

目录`../../work/02_analysis_code/system_realism_stage2_account_migration_20261020_v1/`。新本地控制不热改远端科学包/原workflow；旧12小时等待器PID23308已核实停止，14:05:12.572618原起点保留、15:05:12.572618截止，非GPU取消。与其他商用光路代码不混同。

| 文件 | 功能、关键接口及输入输出 | 依赖/位置与实际验证 |
|---|---|---|
| foreground_wait_1h.py | WaitBudget/bounded_query/wait_for_job；原起点记录或既有回执→最长3600秒等待/截止回执；查询和重试不重置，禁止超时自动重启/取消 | 本地标准库+原ops/workflow；15项mock门禁，新进程实际队列查询成功；不是新GPU科学通过 |
| test_wait_1h.py | 15个模拟时钟/查询/回执测试；--report独占保存stdout/环境/hash/计数 | 本地无SSH/提交/取消；实际通过见同名results/wait_policy_tests_20261020_v1 |
| retire_waiter_12h.ps1 | 只针对PID23308核完整命令/无子进程/无本轮回执，保存UTC原起点后停本地旧进程 | Windows PowerShell；已实际执行，不得重复；没有GPU取消或批量进程操作 |

## 2026-10-20 新账号默认与商用全谱独立v3

实际更新13:57：offline_environment.py已实际完成，固定八包安装/pip check/导入和环境hash通过；ops_offline_v2.py唯一真实提交277248（1GPU/8CPU/1h），13:57:08 PENDING Priority。未运行GPU对照、无全谱结果。后加precheck/离线wheel/ops辅助均本地保存，不改变原已部署code.sha256；原在线环境会话未有最终返回，不能先称成功或失败。

用户确定以后仅`Paratera-scvk030/gpu`。原冻结科学包不变，新运行目录`work/02_analysis_code/commercial_optical_train_fullband_20261020_v3_scvk030/`；复制件来源身份明确、不是重新推导的物理。新真实GPU资格仍取决于作业回执/终态/完整数组，试提交标识不是真实job。

| 文件 | 功能/关键接口、输入输出 | 依赖/位置、版本与实际状态 |
|---|---|---|
| build.py | 显式7依赖旧账号只读回收、路径AST核查、初始bundle | 本地标准库/SSH；首轮网络超时失败，payload与原始stderr保留，未上传 |
| build_v2.py | 本地77文件ZIP按科学hash恢复7依赖、v2逐字复制、路径AST比较、bundle/hash | 本地标准库；实跑29文件约24.6MB包、原guard5核全等、仅路径AST差，上传hash全部通过 |
| gpu_runtime.py | 项目相对SNAPSHOT的Slurm GPU/Detector适配 | v2仅路径变化，AST比较通过；GPU对照未实际完成 |
| config.json | v2参数/源近似/门槛冻结保存副本 | 逐字相同，旧科学结论不覆盖，production_release=false |
| initial_plan.json | v2的85响应+8独立留出初始计划保存副本 | 未改，不代表全谱收敛 |
| model.py | v2有限源自身载波、非相干原始功率/Gram数学保存副本 | NumPy/CuPy；hash不变，本次尚未GPU对照 |
| gpu_smoke.py | v2 400nm/GH3对CPU与仪器闭合保存副本 | CuPy/cuFINUFFT；待计算节点执行，不当部署成功即通过 |
| gpu_batch.py | v2精确cache、每job数组/continuation、软预算保存副本 | GPU一小时块，未全谱运行 |
| gpu_finalize.py | v2缓存→完整谱/ILS/独立留出/GH检查保存副本 | GPU，未执行，不声称全谱完成 |
| requirements_runtime.txt | 独立Python3.12最小运行依赖固定版本 | 实际用于Linux wheel下载/环境准备，非沿用旧账号conda路径 |
| install_env.sh | 原在线独立venv/版本/导入/ready入口 | 新账号登录节点仅环境设置，无数值；下载慢/状态按日志，不热改原版 |
| remote_batch.sbatch | 原在线环境一GPU/8CPU/1h、hash、设备、smoke或batch | 原冻结入口，test-only通过，未据试提交标识冒认真实job |
| ops.py | deploy/install/submit/status/collect；有界SSH、hash、唯一回执 | 本地标准库/SSH；部署hash实际通过，在线环境日志保留，非科学完成 |
| precheck_submission.py | 资源与实际一小时脚本test-only | 只读实际通过，当前gpu0可调度；异常远期调度估计不作可靠ETA |
| prepare_offline_wheels.py | 下载指定Python3.12/Linux二进制依赖并保存wheel/hash | 本地pip子进程，8包实际下载成功；未改本地科学环境 |
| install_env_offline_v2.sh | 另建venv_offline_v2、仅本地wheel安装/导入/ready/hash | 新账号登录节点环境操作；不覆盖在线venv，不运行物理模型 |
| remote_batch_offline_v2.sbatch | 独立离线入口，原code+新增脚本+环境hash门禁 | 一GPU/8CPU/1h；smoke通过后才batch，无CPU回退 |
| offline_environment.py | 显式8wheel+3辅助的增量包/scp/hash/环境日志 | 本地标准库/SSH；实际上传校验通过，安装状态以environment_02_install.json为准 |
| ops_offline_v2.py | submit/status/collect；离线ready、精确试提交、唯一本地/远端回执、终态安全回收 | 本地标准库/SSH；实际作业以smoke_submission.json为准，不能用试提交/模拟job号替代 |

`frozen_snapshot/...`7份源码与receiver_port/power_contract/device_probe均是hash固定的历史运行依赖，实际原路径及hash登记deployment.json，不重新赋予科学资格。本次新增本地运维辅助未热改已部署code.sha256。

`work/02_analysis_code/commercial_fullband_remote_resume_20261020_v1/`新增3文件：

| 文件 | 功能/接口、输入输出 | 实际验证 |
|---|---|---|
| preserve_policy.py | 显式8个公开策略/模板/代码文件→更新前ZIP/hash | 实跑，不读取/保存私钥/密码 |
| test_current_policy.py | 8个无网络语义测试：新账号gpu、零空卡保留、旧别名/旧候选拒绝、实际脚本dryrun先于submit | 8/8通过，回执123456是mock，无真实job/网络请求 |
| audit_policy.py | 旧策略ZIP完整性、新9文件ZIP/hash | 实跑完整；技能quick_validate须-X utf8避免GBK读入错误，不把编码问题归为技能逻辑失败 |

外部技能实际修改/保存于更新后9文件ZIP：SKILL.md、运维参考、默认TOML、Slurm模板、命令示例、gpu_sim.py、新partition_policy_scvk030.py及根AGENTS；原partition_policy.py未改，仅被快照。新helper默认只允许gpu、account n50r5、8CPU、精确脚本test-only；旧账号配置直接拒绝。配置/技能格式校验通过，尚不代替计算节点检查。

## 2026-10-20 原阶段2迁移到scvk030：独立接续版本

以下前缀`work/02_analysis_code/system_realism_stage2_account_migration_20261020_v1/`。用户明确授权新账号继续原150组；原95组/2519cache、原源码/配置/失败保持。与商用光路研究是不同任务。冻结派生源只改三个运行文件的账号路径，规范化后AST相等，具体副本身份/原新hash见同名results/bundle_manifest.json，不作新物理实现资格。实际复现见[新账号接续](Stage2_New_Account_Reproduction_20261020.md)。

| 文件 | 功能/接口、输入输出 | 依赖/执行位置及版本、验证状态 |
|---|---|---|
| ops.py | 新账号有界query及原始脚本/命令/环境/hash保存，独立environment/upload，持久提交/status接口 | 本地标准库/OpenSSH；环境安装已实际开始，24MB包上传/7815文件hash通过；本次正式接续使用workflow的更完整提交守卫，不能调用旧submit当作多块入口 |
| install_env.sh | 显式新run目录/conda缓存和Python3.11环境，原核心库固定版本，独占STARTED/READY标记 | 新账号登录节点只做环境创建/导入；实际Python3.11.17/pip可用，完整安装仍在进行，不是GPU门禁 |
| build.py | 白名单原冻结源/hash、旧模式报告/NPZ核查，三路径字面重定位及AST等同，精确95组/2519cache种子包 | 本地构建；第一payload因WinError206失败，原代码/部分payload保留 |
| build_v2.py | 独立扩展路径/新payload_attempt002修复，仅本地构建输出位置适配 | 本地已实际完成7815文件/24,212,854B冻结gzip包；不覆盖第一失败/不改科学输入，完整原新来源hash保存 |
| driver.py | Slurm单可见GPU，原+σ双偏振200nm与原400/600nm精确cache重算，≤1e-9后才执行原runner | 新计算节点专用；源码已冻结部署，GPU控制尚未执行；不使用复制来的旧control冒充新设备验证 |
| remote_batch.sbatch | SLURM_SUBMIT_DIR根、单GPU/8CPU/1h、cuda12.8、独立TMP/cache、原始日志/环境/nvidia记录 | 新gpu分区；已冻结部署，无真实job回执前不称运行 |
| test_migration.py | 6项位置AST、精确原配置、旧验收计数、语法与原manifest/先门禁后接续测试 | 本地实际6/6通过；静态/结构通过不是GPU科学资格 |
| verify_migration.py | --snapshot/--job要求当前新设备gate，通过原verify_modes重建功率/cache/组，再保存新迁移验收 | 本地终态读回专用；已保存/部署，未对新GPU结果实际运行 |
| workflow.py | setup/独占chunk提交/持久未知回执/前台30秒查询/完整gzip回收/安全长路径解包/原验算与物理CSV、分块至原150组 | 本地新增运维入口、不改已部署runtime；旧终态/无副本/四旧候选及实际gpu/新设备与数值失败守卫；无定时器，待环境READY后执行 |
| test_workflow.py | 5项mock控制：READY双标记、成功/失败终态解析、连续3次UNKNOWN停止且不提交 | 本地实际5/5通过，无SSH/提交/删除；与前6项结构测试合计11项本地门禁，不当GPU资格 |
| offline_env_v2.py | 从官方PyPI JSON/SHA下载固定Linux cp311/通用wheel，计划旧prysm轮补齐后离线安装 | 本地实际22轮390,729,575B官方hash通过；旧账号SFTP补取超时，未安装v2，下载/失败保留 |
| offline_env_v3.py | 复用22轮，改SSH二进制exec补取旧prysm并核原hash | 本地实际旧账号SSH255，未取得wheel/未安装v3；源码/零字节目标/失败保留 |
| offline_env_v4.py | 官方SHA固定prysm0.21.1 sdist、本机仅构建纯Python通用wheel，23轮白名单归档/上传 | 实际390,932,480B上传及整包hash通过；Windows CRLF清单导致sha256sum把CR当文件名，安装未开始，旧清单不覆盖 |
| offline_env_finish_v5.py | 新LF字节清单独立修复，复用已上传23轮，无网络离线安装和pip check | 实际23轮hash/安装/依赖检查通过；导入prysm因新setuptools无pkg_resources而失败，原始日志/源码保留 |
| finish_legacy_import_v6.py | 官方SHA固定setuptools80.9.0，仅新独立环境修复遗留导入；不改prysm或科学源 | 实际安装、pip check和全部科学库导入通过，ENVIRONMENT_READY写回；只是登录节点环境就绪，非GPU数值通过 |
| start_foreground_v2.py | 原workflow前台入口，只对旧账号只读终态/队列检查的传输失败最多3次有界重试 | 当前实际前台执行；每次成功必须原COMPLETED0:0/无旧realism副本，非传输/未知真实提交不得重试，原数值门槛不变 |
| cross_account_transition_v2.py | 本地归档终态证书研究原型、旧前台进程核对 | 实际在归档后缀定位失败，未产出通过证书，未用于真实提交；保留失败版本，不是正式恢复入口 |
| cross_account_transition_v3.py | 独立修复证书原型.tar.json→.tar.gz定位 | 实际遇request侧JSON不含status而失败，未用于提交/未绕过原守卫；已恢复原实时旧账号检查，正式入口是start_foreground_v2 |
| deferred_foreground.py | 新账号已有其他作业时只读前台等待，不取消/改优先级、不建第二等待job；队列空后调用完整原守卫入口，若已有真实/UNKNOWN本轮回执则停止盲重启 | 实际前台运行，观察另一任务277248/commercial-v3-smoke/PENDING(Priority)；原95组续提在sbatch前停止无回执。30秒有界轮询、最多12小时等待，不是定时任务；未获得新GPU数值资格 |

## 2026-10-20 13:31 商用全谱恢复：账户/集群只读核对

以下均在`work/02_analysis_code/commercial_fullband_remote_resume_20261020_v1/`，独立本地运维版本，不修改v2冻结源码/输入。原账户四分区仍拒绝；新账户是另一集群，需用户明确选用其`gpu`分区，当前无真实新作业。原始命令/时间/退出码/stdout/stderr保存于同名results；登录和元数据不代替计算节点资格。

| 文件 | 功能/关键接口、输入输出 | 依赖/执行位置、版本与实际状态 |
|---|---|---|
| connection_probe.py | run(label,args,limit)、配置公开字段解析与有界SSH身份/控制器/队列核对；失败才只读对照历史路线 | 本地标准库/SSH；当前路线重试成功，历史对照分支未执行，不写SSH配置、不上传、不提交 |
| preflight.py | 原账户关联/旧终态/路径/已部署hash/模块及四行容量缓存 | 本地调用有界SSH，read_capacity.py是既有本地辅助的远端只读执行；实跑15文件hash一致、MaxSubmit=0、299GB；复合命令各子项状态按原始输出解读，不拿末尾rc0掩盖子项失败 |
| new_account_probe.py | 新别名身份/关联/主目录/模块/容量原始事实 | 标准库/SSH；实跑scvk030/ln07/mgt05 UP、MaxSubmit16、仅gpu；/vast/scvk030不存在stderr保留，未借用旧路径 |
| account_resources.py | 新集群partition/node/存储原始状态、旧账户四个实际文件test-only | 标准库/SSH；公共仍提交上限0、HP仍拒绝，无job；新run300GB、gpu0可调度，quota命令不存在导致rc127，保留，不声称个人ssd配额已核实 |

## 2026-10-20 工程参考全谱输入与有限源新版本

实际验收更新09:47：93λ/186偏振导出与打包完成；audit_preparation.py实际退出0，全部输入检查通过，24个Python语法通过；freeze_preparation.py实际77文件ZIP读回通过，reproduce_preparation.ps1仅语法通过，未二次组合执行。全谱/GPU/有限源资格仍false；无真实新job。

以下前缀均为`work/02_analysis_code/commercial_optical_train_fullband_20261020_v2/`。用户批准名义近似且不再等待真实参数；连续全谱尚未计算。实际账户阻塞、输入完成状态和复现见[工程参考页](../04_Experiments/Commercial_Engineering_Fullband_20261020.md)。不改旧科学核、不删除、不静默CPU生产回退。

| 文件 | 功能/接口与输入输出 | 依赖/位置、版本与实际状态 |
|---|---|---|
| common.py | config/固定400nm装调、路径/hash/独占与原子JSON | 本地NumPy/标准库；实际用于原生/打包/参考 |
| config.json | 空间/腔/源/GH3/5/7与原门槛 | 实际用于准备和400nm参考；production_release=false，离轴POP未验证 |
| initial_plan.json | 初始5nm响应/199–601nm/锚点 | 实际93λ计划，目标2.5nm未执行，不插值复场 |
| native_export.py | --output/--waves；两段POP/单次D1孔→ZBF/ZMX/CFG/case/series | 本机pythonnet/Zemax；实际执行，截光功率不归一化 |
| native_initial.py | 85响应+8留出λ的双偏振原生入口 | 本机Zemax，实际运行93λ/186偏振；非五ROI全谱 |
| geometry.py | 名义反射/折射/Jones、GH源表 | 本地NumPy，中心逐λ对实际API检查，非每离轴点POP |
| pack_fields.py | --native/--output/--watch；RF映射/公共载波分离→2×2×512×512复场和模式表/hash | 本机NumPy/finufft/v1 rf_map实际执行，无波长复场插值 |
| model.py | evaluate/base_cavity/mode_cavity/source_field/center_carrier；自身相位/非相干原始功率与Gram | NumPy/CuPy float64/complex128；400nm CPU及新建/共享路径检查执行，GPU未验证；离轴衍射为近似 |
| cpu_smoke.py | --packed/--output/--wave/--order；单λ18模式→Gram/功率/比值NPZ | 本地finufft/原核，400nm GH3约140.60秒，非CPU全谱生产 |
| prepare_instrument.py | --output；原源/QE/完整ILS、合成对照→NPZ/JSON | 原web helper本地实际执行，5×20001轴/200147内部点 |
| gpu_runtime.py | Slurm一GPU/旧snapshot初始化、Detector.apply | CuPy/cufinufft/CUDA；已冻结部署/hash核验，未GPU运行，无CPU回退 |
| gpu_smoke.py | --data/--output；新400nm GH3与CPU Gram/比值/仪器闭合 | 已部署未运行，账户前置拒绝，非资格通过 |
| gpu_batch.py | --data/--inputs/--output/--budget-seconds；精确cache/每job独立数组和continuation | GPU草案，静态检查，未部署/运行；不对比值积分 |
| gpu_finalize.py | --data/--inputs/--output；缓存Gram重建完整谱/留出/ILS/GH | GPU草案，静态检查，未部署/运行，非全谱完成 |
| remote_batch_smoke.sbatch | 一GPU一小时/离线环境/设备日志 | 已冻结部署，未真实提交 |
| remote_batch_production.sbatch | 一GPU一小时/输入和code hash/日志/可选重建 | Bash/module/CuPy草案，未部署/运行 |
| remote_status.py | query；有界SSH/原始stdout/stderr/命令保存 | 标准库/SSH只读实跑，超时UNKNOWN不重提 |
| remote_status_v2.py | profile/原生命令/旧job诊断 | 只读实跑，1716673终态/无活动job，非数值 |
| deploy_smoke.py | prepare/submit/status/collect；allowlist/hash包/唯一回执/安全回收 | prepare实跑部署核验；初版资源表来源错误拒绝，未提交 |
| deploy_smoke_v2.py | 运维恢复尝试parajobs资源表 | 实跑拒绝（parajobs是作业表），未提交，原科学包不改 |
| resource_policy.py | 四分区资源/test-only选择初版 | 实跑wrapper其余分区超时拒绝，未真实提交，保留失败 |
| deploy_smoke_v3.py | 使用初版site sinfo运维辅助 | 实跑查询超时拒绝，无真实job |
| resource_policy_v2.py | 单site sinfo全表/各候选有界test-only | 实跑缓存刷新/查询超时拒绝，不冒称GPU忙 |
| deploy_smoke_v4.py | 旧终态/冻结hash/唯一回执的恢复入口 | 容量查询前置拒绝，无回执/job，冻结科学包未改 |
| account_diagnostic.py | 四分区以实际sbatch文件test-only/关联/队列→原始证据 | 本地SSH实跑，公共MaxSubmit=0/HP无权限，不改账户不真实提交 |
| read_capacity.py | 读site wrapper实际缓存，四行/新鲜度/刷新重试 | 远端只读标准库草案，静态检查，未执行，非数值 |
| audit_preparation.py | --output；全部输入hash/复场/模式/轴/原冻结包核对和中心光场图 | 本地NumPy/Matplotlib，实际状态看preparation_audit_01；不授GPU/全谱/有限源资格 |
| freeze_preparation.py | --output；当前源码+旧光路/仪器小依赖ZIP/hash/逐字节读回/版本 | 本地标准库，实际状态看source_freeze_01；不复制大数据/环境 |
| reproduce_preparation.ps1 | -OutputRoot；新目录原生/打包/仪器/单点CPU及阶段日志 | 本机两Python/Zemax，PowerShell静态检查，未第二次组合重跑，不生成全谱 |

## 2026-10-20 阶段2旧模式资格计算恢复（仅回收运维，不改科学核）

实际结果更新（09:20）：新完整包已安全解包`modes_run_v1/unpacked_20261020_091822_447384`，原verify_modes实际通过95完整组/2519精确cache，原分析入口已实际生成475行物理CSV/JSON。五组GH7相对GH5最大4.08042906696604e-6，小于2e-5；GH9未计算，完整模式收敛仍false。chunk005_attempt001完整前置已确认PRECHECK_FAILED、未到科学sbatch：两公共试提交AssocMaxSubmitJobLimit，两HP无权限；后续只读sacctmgr和scontrol一致显示本账户MaxSubmitJobs=0，squeue为空。新前台已按门禁停止，不能称恢复GPU运行；必须由账户/平台管理员恢复提交上限后使用明确新尝试，不重用失败尝试或重算已验收cache。源码、归档、原始失败与quota查询均保留。

用户明确继续验算。范围仍为原两几何×五f/D方案×200/400/600nm×GH0/3/5/7/9；不把此旧理想端口模式比较混同新商用实际光路或全谱资格。原7文件manifest `2b7dca79e84dae407dc03944410471ab036f7a5acbaa591aef7ba4219314bad6`、门槛与全部历史失败不变。下列代码前缀均为`work/02_analysis_code/system_realism_stage2_recovery_20261020_v1/`。

| 文件 | 功能/接口、输入输出与位置 | 实际状态 |
|---|---|---|
| collect.py | --receipt；远端仅终态/无活跃realism/源码hash及前后continuation签名核查、完整gzip tar流；900秒传输/1010秒外限，局部包保留，完整后单文件重命名与sha/命令/环境/日志；不在远端写文件、不运行物理模型 | 8项本地运维测试/远端代码AST通过；1716673实际完整21533850字节包已回收，SHA256 95cbaffa81ce434993a185c03bd25e04e88eb9eeba02b3abcbf7f7626db602c0；不是数值验收替代 |
| resume.py | --receipt --max-hours；验证原foreground源码hash，继承原wait/submit/验收，仅重载collect使用新完整回收；原guard测试仍执行；前台进程无定时器，网络仅只读重试，未知提交只协调 | 8新+10原安全测试通过，已从chunk004恢复，正在原verify_modes验算；未实际确认的新块不称已运行。原foreground_v1/旧失败保留 |
| test_recovery.py | 完整/残缺签名、错误job/manifest/变动拒绝，原源码/submit/wait继承、传输时限与科学7hash | 8/8实际通过，仅运维元数据测试，无光学前向 |

实际入口：`python work/02_analysis_code/system_realism_stage2_recovery_20261020_v1/resume.py --receipt work/04_results_and_datasets/system_realism_stage2_modes_run_20261019_v1/submission_chunk_004.json --max-hours 12`。新测试hash在同名04结果preflight；原foreground结果下`foreground_20261020_091640_273620`保存恢复入口hash/环境/每阶段stdout/stderr/执行命令。科学结果仍在modes_run_v1，先完整验算再唯一续块；不恢复阶段0暂停项，不改其他新商用光路工作。

## 2026-10-20 新商用照明光路实际表面连接（26文件）

以下文件均位于`work/02_analysis_code/commercial_optical_train_fullband_20261020_v1/`。新名义光路，不恢复实机，不改原web/CPU/GPU核；只有三波长中心模式控制，全谱/有限源未完成。原始失败逐版保留；[结果、边界与复现](../04_Experiments/Commercial_Optical_Train_20261020.md)。

| 文件 | 功能/关键接口、输入→输出 | 依赖/执行位置与实际状态 |
|---|---|---|
| `api_geometry_probe.py` | --output；OAP输出面135/-45°与全局矩阵、接口探测→JSON/ZMX | 本机pythonnet/ZOS独立实例；实际确认正向坐标，不是全谱 |
| `api_optics_probe.py` | 材料/PhysicalOpticsData/POP/视场接口枚举→JSON | 本机ZOS；实际执行，首次F_SILICA接受不代表200nm覆盖 |
| `api_sampling_probe.py` | 输出路径；实际XYSampling和FieldType枚举→JSON | 本机ZOS；实际执行，修复枚举类型不兼容 |
| `nominal_train.py` | build/cb/circular/rays/matrix；厂家名义几何、间距→17面独立系统/光线 | 本机ZOS/NumPy；初版F_SILICA在200nm失败，resample枚举也失败；元数据OAP URL误写不参与下载，审计更正 |
| `nominal_train_v2.py` | build/align/index；CORNING C79-80、400nm一次性机械对准→新光路 | 本机ZOS；199–601nm指定五点追迹通过；无IT体吸收，非旧石英数值同义 |
| `nominal_train_v3.py` | build；继承v2并修复XYSampling枚举 | 本机ZOS；smoke实际使用，之后split实际禁用自动缩窗 |
| `trace_train.py` | --output；初版逐λ直接光线→ZMX/NPZ/JSON | 本机ZOS；200nm失败保留，不当CUDA错误 |
| `trace_train_v2.py` | --output；C79五波长正向/介质/坐标审计 | 本机ZOS；ray_audit_02实际通过，非波动/全谱资格 |
| `pop_train.py` | --alignment/--output/--waves-nm/--grid；整链POP导出 | 本机ZOS；初版枚举异常pop_smoke_01保留 |
| `pop_train_v2.py` | 同上，注入独立v3 builder修复枚举 | 本机ZOS；实际400nm导出；缩窗保总功率导致绝对光量错误，仅诊断 |
| `zbf_stop.py` | resample_stop；光滑空气ZBF→样本面积换算、细网格亚像素D1mm孔→ZBF | NumPy/SciPy/旧严格reader；实际执行，不对截掉功率重新归一化 |
| `pop_split_v1.py` | export/main；OAP实际POP→显式光阑文件→实际玻璃POP | 本机ZOS/NumPy/SciPy；split_smoke_01暴露读取头效率造成输入光量错误，保留 |
| `pop_split_v2.py` | export；显式设置独立积分后的输入W | 本机ZOS；三波长双偏振实际执行，但重复裁边，不放行最终场 |
| `pop_split_v3.py` | export；起始孔径已入文件，取消第二次计算裁边并保存实际下游ZMX | 本机ZOS；x偏振三波长两级窗口通过，输入面功率读回相对≤1.27e-14；非整机认证 |
| `c79_cavity.py` | cavity_class；克隆构造函数命名空间，显式RF介质索引→独立Cavity类 | 本地NumPy/原科学核；实际检查原indices对象未变，新材料非旧模型恒等 |
| `rf_map.py` | register/controls；实际主光线/阵列中心/近束腰ZBF→波矢旋转与矢量NUFFT RF场 | NumPy/finufft；实际中心子午面；解析平面波1.29e-11，拒绝非子午面，未签原生三维轴资格 |
| `evaluate_smoke.py` | --series/--output/--grid；实际RF场→C79腔13路径/固定五ROI→NPZ/JSON | 原科学Python，本地明确有限控制不是GPU回退；实际24份结果，非连续谱/ILS |
| `test_nominal.py` | --output；保留解析ZBF夹具/平面波/材料隔离测试 | 本地NumPy/finufft；analytic_tests_01实际通过，不删除夹具 |
| `collect_catalog.py` | --output；实际厂家/官方HTML、安装材料记录→哈希化本地来源 | 本地标准库网络；5页/材料记录实际归档，无厂家联系/采购 |
| `audit_delivery.py` | --results/--output；逐NPZ重算闭合、同条件差、源码hash/环境/图 | 本地NumPy/Matplotlib；audit_01实际通过局部控制，fullband_generated=false |
| `audit_delivery_v2.py` | 同上，加入实际独立组合入口的6份NPZ、x数组全等比较 | 本地NumPy；audit_02实际执行，x三波长RF逐值同一/比值差0；未签全谱 |
| `audit_delivery_v3.py` | 同上，将重复裁边效应限定为相同coarse/fine/RF网格单因素比较 | 本地NumPy；audit_03实际执行，7.05881e-5；明确旧7.06018e-5混合网格变化，不作纯归因 |
| `freeze_environment.py` | --output；25/26本地文件+19引用源/模型的小型副本与软件/目录hash | 标准库/本地；首版长路径复制失败，source_freeze_01保留，不是完整快照 |
| `freeze_environment_v2.py` | 同上；修复Windows扩展路径复制 | 标准库/本地；source_freeze_02的深路径hash读回仍失败，保留freeze_failure.txt |
| `freeze_environment_v3.py` | 同上；复制和hash读回均使用扩展路径 | 标准库/本地；source_freeze_05实际45文件副本/hash通过，四个外部文件仅hash；非环境安装包 |
| `reproduce_controls.ps1` | -OutputRoot；新独立目录整合三波长ray/POP/analytic/cavity并保存日志 | 本地双Python环境/ZOS；reproduction_01完整实际执行成功，三点x数组全等/比值差0；非全谱入口 |

## 2026-10-20 外部低NA复场文件接入8769光谱核（17文件）

路径均相对于`work/02_analysis_code/`。新代码独立保存于`external_beam_spectrum_bridge_20261020_v1/`，原网页/科学核/运行中GPU不改；Zemax实际导出、CPU本地文件输入和严格响应分别记录，非自动CPU回退。完整输入合同、显式控制耦合及科学边界见[实际结果与复现](../04_Experiments/External_Beam_File_To_Web_Spectrum_20261020.md)。reproduction_02完整原生导出→转换→文件复算→九项审计实际通过；仅400–402nm/单模式/N256接口控制，不是全谱/真实源/空间生产资格。

| 相对文件路径 | 功能与关键接口 | 输入→输出、依赖/执行位置 | 版本/实际状态 |
|---|---|---|---|
| `external_beam_spectrum_bridge_20261020_v1/config.json` | 固定短波段/网格/源身份/耦合与门槛 | 400–402nm、9节点+6留出、N256/W1.6mm、pupil128×512/ROI24×96、1mm孔径、单x模式 | 实际运行配置；2e-5谱门槛未放宽，非正式生产配置 |
| `external_beam_spectrum_bridge_20261020_v1/local_runtime.py` | `runtime/sha/wavelengths`；原source_bridge guard | 只读实际8769科学文件，不导入Flask app、不SSH | 首轮正确检测旧GPU冻结hash与现web validator不同并拒绝，失败local_run_01保留 |
| `external_beam_spectrum_bridge_20261020_v1/local_runtime_v2.py` | 独立固定当前hash+9科学/校验定义AST对旧snapshot逐项核对 | 原冻结snapshot/当前web/Cavity/receiver/incident→本地命名空间及provenance | 已实际通过；仅review到beta校验和探索警告差异，未修改/关闭GPU旧guard |
| `external_beam_spectrum_bridge_20261020_v1/rf_field_file.py` | `validate/write_field/read_field/attach_file` | 单波长complex128 Ex/Ey、float64坐标、SI/帧/符号/介质/载波metadata→严格NPZ及新Cavity | 写读与实际前向通过；拒绝裸光线/未知权重/错网格等，不隐式归一化 |
| `external_beam_spectrum_bridge_20261020_v1/convert_zbf.py` | `convert/transmit/spectral_flux` | 近束腰空气ZBF→显式复插值、理想对齐中继/相位坡度、目标孔径和空气→石英Fresnel控制→RF NPZ | 实际15例转换/界面能量控制通过；真实OAP→RF标定/空间收敛=false |
| `external_beam_spectrum_bridge_20261020_v1/export_series.py` | `--output`；单独Zemax实例实际逐波长POP | 旧名义OAP builder/显式I.0/配置→native_series_01的15 ZBF、ZMX/CFG/hash | 实际15例导出通过；不代表真实镀膜/EQ99X模式，原生前缀仅目录名 |
| `external_beam_spectrum_bridge_20261020_v1/export_series_v2.py` | 同接口，原生前缀加入完整输出路径hash | 同光学参数→reproduction_02/native | 独立完整重跑通过，修同名子目录重放时前缀冲突；物理不变 |
| `external_beam_spectrum_bridge_20261020_v1/run_local.py` | `--native --output`；文件→13路径/固定五ROI/严格响应 | 原始ZBF→拟定本地运行输出 | 实际在冻结guard前置拒绝，没进入科学计算；local_run_01保留 |
| `external_beam_spectrum_bridge_20261020_v1/run_local_v2.py` | 独立runtime_v2/正确原始receiver参数 | native_series_01→local_run_02 RF输入文件、节点Gram/参考、5×101光谱/CSV/PNG | 实际接口通过；6谱留出max7.24193e-12，旧场Gram误差0；图已目视检查 |
| `external_beam_spectrum_bridge_20261020_v1/run_local_v3.py` | `--native`或`--bundle`二选一，`main(native,output,bundle)` | ZBF转换或已登记RF文件直接读取→五ROI原始功率、完整ILS/result | 两分支实际通过；文件复算最大差0；只接受单个单位权重相干模式，多模式明确拒绝 |
| `external_beam_spectrum_bridge_20261020_v1/test_bridge.py` | 8项格式/矢量界面合成控制 | 小合成场/固定seed20261020→unittest输出；本地CPU | 实际8项通过；首版临时夹具自动清理，后续不再使用此入口 |
| `external_beam_spectrum_bridge_20261020_v1/test_bridge_v2.py` | `--output`；相同8项控制，所有夹具永久保留 | tests_01及reproduction_*/tests下明确单文件夹具/tests.json | 实际多次8项通过；不删除/清理测试目录 |
| `external_beam_spectrum_bridge_20261020_v1/verify_delivery.py` | `--run --replay --output`；计划读回和相位/幅值控制 | local_run_02/file_replay_01→audit_01 | 系统GBK读UTF-8失败，未开始敏感性计算；failure.json及原代码保留 |
| `external_beam_spectrum_bridge_20261020_v1/verify_delivery_v2.py` | 显式UTF-8；实际数组读回、再次前向、幅值/相位诊断 | 两次本地运行/真实RF文件→audit_02或reproduction_*/audit字段/AST/hash | 九项审计实际通过；幅值半→功率1/4，纯相位谱变2.38994e-4，重算差0；不当实验精度 |
| `external_beam_spectrum_bridge_20261020_v1/reproduce.ps1` | `-OutputRoot [-UseRetainedNative]` 初始流程 | tests/原生导出/转换/直接文件重算/首版审计 | 版本保留，首版审计有GBK问题，非交付入口 |
| `external_beam_spectrum_bridge_20261020_v1/reproduce_v2.ps1` | 改用verify_delivery_v2 | 保留原始ZBF→reproduction_01全日志/输出/审计 | `-UseRetainedNative`分支实际全程通过；原生前缀仍旧版 |
| `external_beam_spectrum_bridge_20261020_v1/reproduce_v3.ps1` | 最新入口，调用export_series_v2 | 全新原生ZBF→reproduction_02转换/直接文件复算/审计/stdout/stderr | **不加复用开关完整实际跑通**，最终audit pass=true；本地两现成环境，无安装/远端作业 |

共享依赖：既有商业OAP builder、connect_probe/zbf_reader、原Cavity/continuous_receiver/web仪器核、先前RF incident/raw_receiver合同均只读，hash在原生series_manifest、integration_report和delivery_audit；不是重新保存一份来源不明的核。新增物理耦合为有标签的假设，未混入原正式科学模型。

## 2026-10-19 商用OAP模型与EQ-99X局部验证（26文件）

本节路径均相对于`work/02_analysis_code/`；共同依赖本机OpticStudio2024 R1/Premium、Python3.12.4/NumPy1.26.4/pythonnet3.1.0，下载脚本只需标准库；源码hash/逐证据清单在同名results的`audit_02/delivery_audit.json`。没有GPU作业/旧ZMX/原厂文件覆写。失败版本保留，后续正确版本不抹去历史。详见[商用OAP实际结果与复现](../04_Experiments/Commercial_OAP_EQ99X_Validation_20261019.md)。

| 相对文件路径 | 功能/关键接口 | 输入→输出/执行位置 | 版本与实际验证状态 |
|---|---|---|---|
| `commercial_oap_validation_20261019_v1/collect_vendor_assets.py` | `--output`；有界抓取原厂页/hash与下载端点 | 公开EO/Energetiq网页→reference/collection_01 HTML、manifest；本地网络 | 实际下载成功；不是光学资格 |
| `commercial_oap_validation_20261019_v1/download_models.py` | `--collection --output`；按实际Documents链接下载 | collection_01→models_01三型号ZMX/ZAR/hash；本地 | 实际下载并验证真实文件；250–700nm型号不作全带候选 |
| `commercial_oap_validation_20261019_v1/collect_support.py` | `--models --output`；按已观察文档链接 | models_01→support_01两型号图纸/理论反射率PDF/hash | 实际下载成功；理论曲线不是复Jones/实测 |
| `commercial_oap_validation_20261019_v1/render_support.ps1` | pdftoppm渲染两主候选PDF | support_01→pdf_review_01/drawing.png、reflectance_curve.png；本地Poppler | 实际渲染并目视检查；不修改PDF |
| `commercial_oap_validation_20261019_v1/import_vendor.py` | `--models --output`；`ray_grid`/connect/sha | 未改官方ZMX副本→import_01两型号三波长49光线NPZ/报告/模型；本机API | 实际6/6导入/名义聚焦控制通过；非制造/真实镀膜资格 |
| `commercial_oap_validation_20261019_v1/reverse_probe.py` | 自动`RunTool_ReverseElements`探测 | 官方模型→reverse_probe_01；本机API | 实际执行；未得到有效反向模型，资格false |
| `commercial_oap_validation_20261019_v1/collimator_geometry.py` | 父曲面/坐标断点重建，直接光线 | 固定名义参数→geometry_01；本机API | 49光线被遮挡，失败保留 |
| `commercial_oap_validation_20261019_v1/collimator_geometry_v2.py` | 坐标旋转符号独立变体 | 同名义参数→geometry_02 | 实际未通过；不冒充最终模型 |
| `commercial_oap_validation_20261019_v1/collimator_geometry_v3.py` | 源坐标参考面诊断变体 | 同名义参数→geometry_03 | 实际未通过；错误参考面假设保留 |
| `commercial_oap_validation_20261019_v1/collimator_geometry_v4.py` | 近90°数值诊断保护试验 | 同名义参数→geometry_04 | 实际未通过；近90°保护未进入验收模型 |
| `commercial_oap_validation_20261019_v1/collimator_geometry_v5.py` | 负偏轴段/平移诊断变体 | 同名义参数→geometry_05 | 实际未通过；全部失败保留 |
| `commercial_oap_validation_20261019_v1/diagnose_rays.py` | `--folder`；原始ray错误/遮挡摘要 | geometry_01/03/05 NPZ→ray_diagnostics.json；只读后处理 | 实际执行；诊断不新增科学资格 |
| `commercial_oap_validation_20261019_v1/trace_surfaces_probe.py` | 逐面主光线/全局矩阵 | 失败模型→geometry_01/02/surfaces.json；API | 实际诊断；未签几何通过 |
| `commercial_oap_validation_20261019_v1/native_reverse_trace.py` | 从末面到前面API行为探测 | 反向surface索引→native_reverse_01 | 返回error0但坐标未传播；实际拒绝，不据接口成功签资格 |
| `commercial_oap_validation_20261019_v1/collimator_freeform.py` | 名义OAP切平面OffAxisConicFreeform表达 | 固定R/conic/offset→freeform_01 | 光线有效但观察方向角计算绕π；报告未通过 |
| `commercial_oap_validation_20261019_v1/collimator_freeform_v2.py` | 显式右手行进坐标基与全局方向检查 | 两焦距×三源偏移→freeform_02 | 方向控制通过但观察面在上游，整体拒绝 |
| `commercial_oap_validation_20261019_v1/collimator_freeform_v3.py` | `build/trace --output`；下游观察面、全局点积 | 两焦距×三源偏移各49光线→freeform_03 NPZ/ZMX/JSON | 实际6/6内部几何通过且独立重跑；真实边界未验证。报告ideal coating措辞已在总报告更正为空镀膜默认Al |
| `commercial_oap_validation_20261019_v1/pop_collimator_smoke.py` | 首次偏轴POP接口试验 | 派生模型→pop_oap_01 | StopSurface只读属性报错，未POP；失败保留 |
| `commercial_oap_validation_20261019_v1/pop_collimator_smoke_v2.py` | 改IsStop/512²/初始8w0 | 派生f203.2/600nm/x→pop_oap_02 ZBF/NPZ/CFG/文本 | 实际导出；输出像素>3mm不足，不能签空间资格 |
| `commercial_oap_validation_20261019_v1/pop_collimator_smoke_v3.py` | 初始窗口改0.6mm | 同f/λ/偏振→pop_oap_03 | 实际导出约0.2032mm像素；0.961724W由默认Al偏振路径产生，不是厂商效率。旧ideal措辞更正 |
| `commercial_oap_validation_20261019_v1/pop_collimator_scalar.py` | 仅关闭偏振的独立诊断 | 同v3→pop_scalar_01 | 实际约1W；定位偏振材料路径，不作为真实偏振计算替代 |
| `commercial_oap_validation_20261019_v1/pop_lossless_control.py` | 显式I.0/独立三波长偏振功率控制首版 | 本机catalog→pop_lossless_01 | UTF-16按ASCII读导致前置失败，保留 |
| `commercial_oap_validation_20261019_v1/pop_lossless_control_v2.py` | `--output --grid --width-mm --waves-nm --polarizations`；正确UTF-16/I.0 | f203.2/Gaussian点模式→pop_lossless_02六例、03两例及replay_01；API | 八例ZBF功率/有限性实际通过，非真实镀膜/边界/复场收敛/RF资格；源及catalog hash登记 |
| `commercial_oap_validation_20261019_v1/matching_and_aperture.py` | `--output`；尺寸/f角宽、圆孔FFT↔Airy | 厂商平均FWHM/名义尺寸→matching_01 JSON/NPZ/PNG；NumPy/SciPy/Matplotlib CPU后处理 | 固定阈值圆孔控制通过，图已目视检查；只是独立理想孔，非实际OAP光路/绝对通量 |
| `commercial_oap_validation_20261019_v1/reproduce.ps1` | `-OutputRoot`新目录；依次几何/六例POP/圆孔 | 本地保留源码→replay_01及各进程stdout/stderr | 入口已实际跑通；24对ZBF复数组全等，非跨版本/实机同一性保证 |
| `commercial_oap_validation_20261019_v1/finalize_audit.py` | `--output [--replay]`；AST/hash/原始NPZ和ZBF复核 | models_01/import/freeform/POP/matching/replay→audit_01/02 JSON清单 | 两次实际审计通过；8局部功率/6几何/6官方聚焦/24对重跑；complete_optical_path=false |

共享辅助源码`zemax_pop_validation_20261019_v1/connect_probe.py`及`zbf_reader.py`为此前本地保存版本，非本轮第三方下载代码，原样依赖并登记hash；厂家ZMX/ZAR/PDF/HTML属于第三方原件，保持在reference，不冒充自产源码。不热改其他任务的已冻结GPU文件。

## 2026-10-19 运行中已闭合物理组独立读回

- 新增 `system_realism_stage2_foreground_20261019_v1/continue_run.py` / `test_continue.py`：一次性前台链，`--receipt --existing-watch-log --max-hours 12`；沿用当前只读等待，终态完整collect/hash/安全解包/实际verify_modes与物理CSV后才调用原四候选/持久回执入口唯一续块。UNKNOWN只协调同请求，不猜成功；执行失败/求积不收敛/读回失败停止新提交，保留明确失败。无定时器/无周期任务/不取消或修改科学job。10本地元数据门禁测试实际通过，已运行并等待1715988；续块尚未实际发生，不称链全程已验证。实际环境/命令/源码hash在同名results/foreground_*，当前科学7文件不变。
- 第二闭合检查点 `modes_analysis_v2/checkpoint_20261019_204228_705641` 实际38组/188精确mode通过；8个GH3扩展源物理值已生成CSV/JSON。v2从扩展脚本路径运行触发旧unpacker重复添加长路径前缀，原失败保留；普通目标路径安全解包后v3实际读回通过，不是GPU失败，未热改任何冻结核。

- 新增 `system_realism_stage2_modes_analysis_20261019_v3/replay_readback.py`：`--snapshot`只用Windows扩展路径调用v2原审计/物理分析，不访问远端/不重算/不提交，保存修复入口及原读回器hash/Python/NumPy/命令。实际修复v2解包后普通路径超过260字符造成的FileNotFoundError，原归档/失败/源保留；checkpoint_20261019_203505_398161实际32闭合组/92精确mode读回通过，控制4.212761381624653e-16、Gram重建7.374262030091443e-16；两组200nm GH3有物理数值但尚未模式收敛，不是科学执行失败。

| 路径（相对work/02_analysis_code） | 接口/功能、输入输出、依赖与执行位置 | 验证状态 |
| --- | --- | --- |
| system_realism_stage2_modes_analysis_20261019_v2/collect_and_analyze.py | --receipt [--max-order]；单次只读SSH回收已写完的不可变group及其全部精确cache/配置/环境/manifest，安全长路径解包；按原输入/源点/权重/字段类型重算cache键与Gram/原始功率和，输出checkpoint_readback、逐ROI物理CSV/JSON/三波长实际散点图；不读取正在写入的部分cache，不提交或调度，不替代终态完整collect | AST通过；1715988运行中首次实际执行，读回状态以同名results/checkpoint_*为准；GH3中间结果不称模式收敛/全谱/绝对源通量/实验精度。原科学7文件未改 |

本地入口：`python work/02_analysis_code/system_realism_stage2_modes_analysis_20261019_v2/collect_and_analyze.py --receipt work/04_results_and_datasets/system_realism_stage2_modes_run_20261019_v1/submission_chunk_001.json`。输出同名04_results目录下独占checkpoint时间戳目录，归档/source/receipt/hash/原始stderr及失败保留，旧结果不覆盖；终态仍必须完整回收/verify_modes。

## 2026-10-19 Zemax POP本机接口控制与重复性

以下路径前缀 `work/02_analysis_code/zemax_pop_validation_20261019_v1/`。Windows/Python3.12.4、NumPy1.26.4；API脚本另需pythonnet3.1.0/clr_loader0.3.1和本机OpticStudio2024R1许可。六例及独立重跑通过，非EQ-99X/OAP/完整腔资格，未改运行/冻结GPU代码。参数、命令、环境、失败与结果见[验证复现页](../04_Experiments/Zemax_POP_Interface_Validation_20261019.md)。11源码最终hash见同名04结果目录final_audit.json。

| 文件 | 功能/关键接口、输入→输出 | 版本与实际验证状态 |
|---|---|---|
| connect_probe.py | connect()/--output；netfx加载DLL，新建并只关闭自身实例→许可/反射JSON | 实际Premium/API连接通过，不凭DLL存在判断 |
| run_pop.py | --output；全空气高斯/六例计划→ZMX及运行报告 | 首版首例未取得ZBF，pop_01失败保留，不当六例通过 |
| run_pop_v2.py | --output；无穷远物面、诊断/设置保存→ZMX/CFG/文本/错误 | POP已算，父目录漏BEAMFILES且中文束腰未正确设置，pop_02保留 |
| run_pop_v3.py | --output；实际目录、参数索引+中英文schema，三波长×双偏振→模型/CFG/文本/18ZBF/NPZ/hash | 独立两次成功，仅零偏心全空气控制 |
| zbf_reader.py | read_zbf(path)；version1二进制→Ex/Ey、SI坐标/波长/pilot、点功率和 | NumPy/struct；18+18实文件与非方形格式/截断拒绝通过，不静默重采样；非通用生产适配认证 |
| verify_outputs.py | --run/--output；hash/NPZ、文本强度、高斯/FFT符号控制→报告 | 首版NumPy bool JSON序列化失败，readback_01保留，未产生有效通过报告 |
| verify_outputs_v2.py | 同接口，修正内置bool，不变物理/门槛 | 两次六例通过；保留双时间符号，仅去整体piston，不拟合二次相位 |
| finalize_delivery.py | --run/--readback/--output；先验收/hash，再共轭与点功率→横向SI空气NPZ/JSON、环境/快照 | 两次转换功率/传播控制通过；强制n=1/近束腰，CONTROL_ONLY_NOT_RF_INPUT/绝对piston未登记 |
| reproduce.ps1 | -RunName；v3→verify_v2→finalize，逐步日志/失败停止 | 实际用于replay_20261019_01全流程；不覆盖，依赖本机路径/许可 |
| compare_replay.py | --first/--second/--output；独立run引用ZBF→逐文件hash/复数差 | 18对ZBF逐字节/复数数组完全一致，仅本机同控制 |
| audit_delivery.py | main()；11源码AST/hash、两快照/manifest、重复结果、stderr及159证据→final_audit.json | 实际通过；不连接API/提交GPU，原输出拒绝覆盖 |

## 2026-10-19 20:21 用户要求继续：扩展源物理功率与五方案比较

用户纠正停在先导的执行判断，明确继续实际仿真、交付结果/失败原因而非状态页。0-6保持删除，无定时任务；新唯一job1715988已RUNNING，科学包system_realism_stage2_modes_run_20261019_v1，7文件manifest 2b7dca79e84dae407dc03944410471ab036f7a5acbaa591aef7ba4219314bad6；全部部署hash/先前真实六点验收/无副本/四候选权限/所有冻结依赖hash通过后提交。原v2/pilot/V5只读，不热改。下列均本地保存。

| 路径（相对work/02_analysis_code） | 接口/功能、输入输出、依赖与执行位置 | 验证状态 |
| --- | --- | --- |
| system_realism_stage2_modes_run_20261019_v1/config.json | 原pilot精确输入hash、2几何/3波长、5单因素f/D方案、同高斯GH0/3/5/7/9、3100秒内部预算与原门槛；非全谱配置 | 本地结构检查通过，完整物理资格待计算 |
| system_realism_stage2_modes_run_20261019_v1/mode_run.py | --output；Slurm CuPy，原frozen pilot cavity/receiver/incident，模式内Gram干涉/模式间原始功率和；匹配点源基准、各模精确cache、各组功率/比值/收敛差、失败和continuation；不对3点做ILS插谱 | 新job实际运行；冻结+1sigma物理闭合和实际组结果待本地验收，不是先导重复任务 |
| system_realism_stage2_modes_run_20261019_v1/ops.py | prepare/status/collect，7文件allowlist，旧submit拒绝；只读3套依赖 | prepare部署hash实际全通过，status/collect同显式回执 |
| system_realism_stage2_modes_run_20261019_v1/remote_batch.sbatch | 单GPU1h/原CUDA及离线venv/三处设备probe/三套冻结hash，入口mode_run | 已实际提交运行，1h内部3100秒保存剩余任务，不称预算终止失败 |
| system_realism_stage2_modes_run_20261019_v1/test_modes_run.py | 5项同源GH权重/模式数、五单因素/原门槛、精确旧输入、原始功率和顺序、精确cache键 | 本地5/5实际通过，非GPU物理结果 |
| system_realism_stage2_modes_run_20261019_v1/preflight.py | --output，AST/5测试/实际六点delivery_audit证据/hash/环境，拒绝覆盖 | 同名results/preflight_v1实际通过 |
| system_realism_stage2_modes_run_20261019_v1/verify_modes.py | --snapshot，完整/部分mode cache输入和NPZ/Gram有限性/功率重建/hash，组权重和/原始功率先和后比值，mode_readback | AST通过，实际终态后读回；有failure拒绝、不降门槛 |
| system_realism_stage2_mode_ops_20261019_v1/submit_once.py | run/reconcile --chunk N --attempt attempt_NNN，可选明确previous-receipt/snapshot；本地完整先导或前块读回后持久回执，未知不重试 | 首块8本地运维测试/真实证据后实际唯一提交1715988 |
| system_realism_stage2_mode_ops_20261019_v1/remote_preflight.py | 单SSH前驱COMPLETED/无活跃realism/四资源四test-only/三依赖与本包hash，先UNKNOWN后sbatch；续块需前一job匹配 | 本次全部前置实际通过，非科学门槛替代 |
| system_realism_stage2_mode_ops_20261019_v1/partition_policy.py | 技能原样来源副本，四候选CPU/account/free表解析 | 与技能原hash一致，不新实现资源算法 |
| system_realism_stage2_mode_ops_20261019_v1/test_submit_ops.py | 8项运维门禁/真实前驱证据/hash/原生资源备用格式控制 | 本地8/8通过 |
| system_realism_stage2_mode_ops_20261019_v1/watch_foreground.py | --receipt，单前台只读SSH等待当前job/progress，每30秒元数据查询、持久日志；不提交/不创建定时器 | AST及实际执行确认1715988 RUNNING，连接失联为UNKNOWN |
| system_realism_stage2_modes_analysis_20261019_v1/analyze.py | --snapshot，只读已验收mode_readback/实际组，导出逐ROI原始sample/reference/ratio、相对点源变化和求积差CSV/JSON/三波长散点PNG；标明不收敛与非绝对通量 | AST通过，待真实终态数据后实际执行，不生成未算全谱 |

首块实际入口mode_ops/submit_once.py run --chunk 1 --attempt attempt_001，回执同名科学results/submission_chunk_001.json；前台等待用watch_foreground.py --receipt该完整路径。终态ops collect→旧安全长路径unpack→verify_modes.py --snapshot→analyze.py --snapshot；旧报告不覆盖。续块仅在旧终态/完整本地验收/无未调查失败/无副本后显式previous-receipt/snapshot，不恢复阶段0旧扩展、不建定时任务。

## 2026-10-19 19:27 阶段2六点GPU先导完成、实际读回

1714087已13:54:06 COMPLETED0:0，RTX5090/单GPU；19:27完整307200字节包和原verify_pilot、独立精确输入/设备/来源审计实际通过6/6，Gram最大差6.106226635438361e-16。只签有限三波长先导，非全谱/模式/OAP/生产资格。用户要求仅等待输出，0-6定时跟进已删除，不自动新提。旧v1环境失败/全部历史保留。详见[结果与复现](../04_Experiments/Stage2_GPU_Pilot_Results_20261019.md)。

| 文件（相对work/02_analysis_code） | 功能、接口/输入输出与来源 | 验证状态 |
| --- | --- | --- |
| system_realism_stage2_pilot_readback_20261019_v1/verify_delivery.py | --snapshot DIR；仅本地，归档/十四源码manifest、6点精确JSON类型/配置/输入与NPZ hash、三位置设备一致、日志/环境及未放行标记，输出delivery_audit.json/证据hash/审计环境，拒绝覆盖 | 本次实际通过6/6及exact_configuration_and_types/device_provenance；不提交/运行GPU模型 |

### pilot_v2逐文件当前登记

路径前缀work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v2；部署14项hash/输入不变测试与原8项本地测试已通过，原pilot/detector/verify为v1逐字节副本，计算节点及本地读回已实际通过本轮六点。

| 文件 | 功能/接口、输入输出与执行位置 | 实际验证与边界 |
| --- | --- | --- |
| config.json | 仅version变化，原两锚点/三波长/空间/精度/门槛 | 逐点JSON值及类型与该冻结配置完全一致 |
| pilot.py | 原v1副本，Slurm CuPy旧场原始Gram/固定轴/单源双偏振与密轴检测；inputs/NPZ/报告/失败 | 实际6点及本地读回通过，非全谱/模式收敛 |
| detector_port.py | 原v1副本RawDetector.apply/ratio，总样品/参考分别过线性检测后比值 | GPU单位参考闭合2.498001805406602e-16，非物理全谱 |
| ops.py | prepare/status/collect、14allowlist；旧submit拒绝并转独立v4 | 已部署hash/同回执status/collect；终态squeue返回1不否定sacct |
| remote_batch.sbatch | 单GPU1h/旧新hash/CUDA12.8/离线venv/三位置设备探针 | 1714087实际执行，完整环境及原始日志已回收 |
| device_probe.py | --mode metadata/gpu --output JSON；Slurm-only白名单分配/设备/CuPy/nvidia-smi，GPU须恰1 | 三位置实际保存，后两恰1 RTX5090；不改CUDA可见性、无模型/benchmark |
| test_pilot.py | 原5检测/配置控制加核与配置不变、分配不改、拒绝登录 | 本地8/8通过，不替代GPU科学验证 |
| local_preflight.py | --output DIR，AST/8测试/Azero基线/hash/环境；原实现复制 | preflight_20261019_v2实际通过，拒绝覆盖 |
| verify_pilot.py | 原v1副本，--snapshot DIR，6点NPZ/Gram/功率/载波/有限性/Hermitian/hash读回 | pilot_readback.json本次实际6/6通过；不放行全谱/生产 |
| verify_failed_predecessor.py | 本地1714013完整归档/环境/错误/无科学输出与原验证拒绝，failure_readback.json | 已实际完成旧失败审查，scientific_pass=false/0点，不覆盖失败 |

4个allowlist依赖原样来源：power_contract.py为ports_v1固定轴/RawModeResponse/原始模式功率和；receiver_port.py为ports_v1注入xp/transform的固定轴原始Gram；incident_port.py为incident_v1旧场复制/介质偏振/理想孔径前通量；mode_tables.py为modes_v1同高斯求积与临时映射。各接口/来源见原逐文件条目和manifest.local_origins，非新增实现；本轮使用通过不等真实OAP/多模式资格。

### submit_ops_v4逐文件登记

路径前缀work/02_analysis_code/system_realism_stage2_submit_ops_20261019_v4；旧v2/v3运维及原科学包不改。

| 文件 | 功能与实际验证 |
| --- | --- |
| submit_once.py | run/reconcile --attempt，本地14hash/旧1714013真实失败完整读回/逐文件hash/0点环境失败，保存UNKNOWN请求与环境；实际唯一提交1714087，不重提 |
| remote_preflight.py | 单SSH旧FAILED1:0/无活跃realism/四资源四test-only/全hash/先UNKNOWN后sbatch；5090临时排除失败分配节点 | 
| partition_policy.py | 技能原样来源副本，四候选/CPU/account/资源解析，SHA256同原97227f57e40e29f58e72023ca2381c945673c51a03d96b0c10a09e0a2779f0b0 |
| test_submit_ops.py | 8项运维门禁/真实失败证据hash/原生备用格式控制，本地8/8通过；非光学资格 |

实际前置/持久回执/全部stdout-stderr与源码hash保留同名results，详细边界见[独立恢复复现](Stage2_GPU_Pilot_v2_Recovery_20261019.md)。本次等待/交付未再提交任何作业。

阶段2v2和运维v4逐文件增补见 [独立设备恢复复现](Stage2_GPU_Pilot_v2_Recovery_20261019.md)，1714087唯一排队，旧1714013为环境失败0科学点。

## 2026-10-19 阶段2运维v3：空平台表时用新原生Slurm记录

12:48执行更新：v3/attempt_001实际唯一提交1714013（原pilot_v1科学十二文件不改），RUNNING，gpu_5090/8CPU/1h；完整平台表、四权限、全hash与无副本通过。本次未走原生备用分支，不能把该解析本地测试冒充远端备用实际执行。原pilot.py/detector_port.py/remote_batch.sbatch现已进入计算节点启动阶段，verify_pilot仍无结果可验收，不称GPU闭合/先导通过。完整原始日志/回执/源码hash见先导复现。

| 文件（相对work/02_analysis_code/system_realism_stage2_submit_ops_20261019_v3） | 功能、接口/输入输出与依赖 | 验证状态 |
| --- | --- | --- |
| submit_once.py | v2派生独立版run/reconcile --attempt；保留旧v2，额外拒绝其未协调请求；真实前驱/部署hash/两验收报告及单SSH持久回执 | 本地8测试/精确证据实际通过；实际调用日志保存同名results，科学执行看真实pilot回执 |
| remote_preflight.py | 原平台表完整优先；缺表时新取原生Slurm四分区逐节点固定宽度GRES总/已分配/状态，严格解析/保守idle-mixed可用物理GPU；仍四test-only/全hash/唯一副本/先UNKNOWN后sbatch | 原生只读记录实际可取得，未知schema/缺分区/重复节点拒绝；不是账号权限或启动保证，不运行模型 |
| partition_policy.py | 技能原样来源副本，与v2一致SHA256 97227f57e40e29f58e72023ca2381c945673c51a03d96b0c10a09e0a2779f0b0 | 原样hash校验通过，不改技能来源 |
| test_submit_ops.py | 原6运维控制加原生GRES格式/缺表/重复拒绝与down/draining/planned保守排除 | 本地8/8实际通过，非GPU科学验证 |

原v2、原v1科学十二文件、全部请求/失败不覆盖。详见[先导复现](Stage2_GPU_Pilot_Reproduction_20261019.md)。

## 2026-10-19 阶段2单会话运维修复（科学十二文件不变）

| 文件（相对work/02_analysis_code/system_realism_stage2_submit_ops_20261019_v2） | 功能、接口/输入输出与依赖 | 验证状态 |
| --- | --- | --- |
| submit_once.py | run/reconcile --attempt；本地前驱真实快照/两报告/无失败、12文件精确hash，单SSH元数据调度、原始stdout/stderr/环境/测试日志及持久回执；正式job才写兼容pilot回执 | 已本地实际6测试/原证据通过、远端前置执行；PRECHECK_FAILED不当科学失败或GPU运行 |
| remote_preflight.py | 登录节点仅元数据：独占锁/独立attempt/原子远端回执、旧终态/无副本/四资源与test-only/全依赖hash；先存UNKNOWN再sbatch，未知只协调 | attempt_001/002实际资源表不完整而拒绝、均未到sbatch；不是GPU或全谱资格 |
| partition_policy.py | 技能scripts/partition_policy.py原样保存，四分区解析/CPU/account定义，SHA256 97227f57e40e29f58e72023ca2381c945673c51a03d96b0c10a09e0a2779f0b0 | 第三方技能来源副本、与原文件hash实际相同；原解析不热改 |
| test_submit_ops.py | 6项可用/准入/超时缺表拒绝/原子状态/真实本地证据及安全调用顺序测试 | 本地6/6实际通过，非模型验证 |
| diagnose_session.py | 只读检查平台sinfo包装器、子进程/DEVNULL行为；原pilot ops有界日志入口 | 实际执行保存原始日志；返回0但空表仍拒绝，不推断有空卡或账号权限 |
| fence_absent_attempt.py | 特定attempt_003的UNKNOWN协调：独占远端锁、global旧前置失败与无活跃job检查，ABSENT目录独占创建作为迟到请求栅栏，持久PRECHECK_FAILED；不提交/取消Slurm | 实际远端执行与本地回执读回通过，无科学job；原未知响应/ABSENT及fence日志全保留 |

结果保留同名results与原pilot_v1操作日志，复现与最新job状态见[阶段2GPU先导](Stage2_GPU_Pilot_Reproduction_20261019.md)。原v1、v5与所有失败均保留；资源/网络故障不修改科学门槛。

## 2026-10-19 用户要求启动阶段2：独立GPU先导

| 文件（相对work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v1） | 功能、接口/输入输出/依赖 | 验证状态 |
| --- | --- | --- |
| config.json | A/zero×3波长/原3072与积分分辨率/单离轴源两偏振/闭合门槛/全谱未放行合同 | 本地配置测试通过；不是全谱/OAP |
| pilot.py | --output DIR，Slurm CuPy/v5只读方程，旧场原接收对新固定轴原始Gram/载波、单源点两偏振功率和及原始检测密谱控制；逐点NPZ/inputs/JSON/runtime/failure | AST通过、已部署，1714013计算节点启动；GPU结果未实际读回，非全谱/模式收敛/生产 |
| detector_port.py | RawDetector.apply原密轴权重/ILS/采样，无参考归一化；ratio对样品/参考分别响应后比值，复用resident后台 | 本地显式矩阵/单位参考/功率和控制通过；GPU闭合待验 |
| ops.py | prepare/submit/status/collect，有界SSH/四分区/test-only/hash/唯一job/UNKNOWN回执；submit需1713766终态且真实新snapshot/两verify | prepare实际12文件hash通过；自身4次前置未到sbatch，后续独立v3完成1714013唯一提交；原status实际RUNNING、collect待终态 |
| remote_batch.sbatch | SLURM_SUBMIT_DIR/单GPU1h/原CUDA及离线环境/新旧依赖hash/完整日志 | 原样实际由1714013计算节点启动，环境日志已有，科学结果未验收 |
| test_pilot.py | 5项本地原始线性检测/归一化顺序/输入拒绝/范围测试，NumPy/SciPy | 实际5/5通过；无光学/GPU前向 |
| local_preflight.py | --output DIR，AST/5测试/真实A与zero五控制基线证据/hash/环境/日志，拒绝覆盖 | 同名results/preflight_20261019_v1实际通过 |
| verify_pilot.py | --snapshot DIR完整6点NPZ/inputs/hash/形状/有限性/Hermitian/原始功率合成/旧场闭合及GPU控制读回，拒绝覆盖 | AST通过，尚无先导结果可实际验收 |

部署4个原样依赖power_contract.py/receiver_port.py/incident_port.py/mode_tables.py沿用此前三版本来源身份，见deployment_manifest.local_origins/hash；旧源码未改，不重复当新实现。manifest dda3691bca2aa23eed9f0613fd2daffe696739498a0db77213f7c7d067391c0c，源码/结果/操作日志见同名目录及[新复现页](Stage2_GPU_Pilot_Reproduction_20261019.md)。

## 2026-10-19 阶段2理想RF入射场/偏振与严格同网格绑定

| 文件（相对work/02_analysis_code） | 功能/接口、输入输出与依赖 | 验证状态 |
| --- | --- | --- |
| system_realism_stage2_incident_20261019_v1/incident_port.py | RFIncidentPort、legacy_port逐值旧场复制、transverse_basis介质内正交横向E3基、ideal_imaged_aperture_port显式孔径前相对通量理想场、attach_port拒绝网格/载波/相位面错配；显式xp | 本地微型代数通过，未实际CuPy/腔/NUFFT/GPU旧场回归；非外部文件导入/OAP或实机光场 |
| system_realism_stage2_incident_20261019_v1/test_incident.py | 6项控制：旧场逐值不改phi、正交横向性/等孔径前通量、遮挡不归一化、载波网格介质等拒绝 | 8×8本地6/6实际通过，非全链科学资格 |
| system_realism_stage2_incident_20261019_v1/validate_incident.py | --output DIR运行测试/生成微型NPZ并实际读回，保存源码/来源/hash/环境/日志，拒绝覆盖 | 同名results/contracts_20261019_v1实际成功；GPU/NUFFT/真实OAP/全谱/生产false |

说明见[阶段2复现](Stage2_Illumination_Design_Reproduction_20261019.md)。RF介质与空气等效横向方向区分；单位孔径前相对通量只是控制，不代表源收集损失。旧包全保留。

## 2026-10-19 阶段2源点/双偏振模式元数据

| 文件（相对work/02_analysis_code） | 功能/接口、输入输出与依赖 | 验证状态 |
| --- | --- | --- |
| system_realism_stage2_modes_20261019_v1/mode_tables.py | source_points同高斯GH点/权重；ideal_direction临时傍轴源面→旧两轴角映射；build_tables五方案×四阶数/双偏振20表1640行；NumPy求积表构造 | 本地解析矩/权重/映射结构控制通过；无实际偏振基/复场/收集光阑通量，不是GPU或真实OAP |
| system_realism_stage2_modes_20261019_v1/test_modes.py | 6项unittest：高斯0/2/4阶矩、数量/权重/ID、中心源、1/fM和符号、光阑/通量边界、非法输入及门槛拒绝 | 本地6/6通过；非模式光学收敛或全谱资格 |
| system_realism_stage2_modes_20261019_v1/prepare_mode_tables.py | --output DIR核对原design/preflight，测试后写表并实际JSON读回，日志/源码/来源/table hash及环境清单，拒绝覆盖 | 同名results/metadata_20261019_v1实际成功，20表1640行；GPU/光学模式收敛/生产false |

临时坐标映射与尚缺场/真实处方边界见[阶段2复现](Stage2_Illumination_Design_Reproduction_20261019.md)，原design/ports/v5未改。

## 2026-10-19 阶段2独立固定接收/原始模式功率端口

| 文件（相对work/02_analysis_code） | 功能/接口、输入输出与依赖 | 验证状态 |
| --- | --- | --- |
| system_realism_stage2_ports_20261019_v1/power_contract.py | FixedReceiver全局方向余弦/NA；RawModeResponse原始Gram/参考；raw_sample_power模式内干涉；ModalPowerSum原始样品参考流式和/探测线性算子后比值；显式xp | 本地代数控制通过；CuPy和实际原始仪器适配未执行，非GPU/全谱资格 |
| system_realism_stage2_ports_20261019_v1/receiver_port.py | raw_receiver显式xp/transform/disk/c/惰性fields/固定receiver；原连续接收方程派生、eps1e-12/双精度，输出原始Gram和参考，不热改旧包 | 本地8×8显式有限和/复场干涉/缩放控制通过；生产积分/旧场GPU回归/模式收敛待验 |
| system_realism_stage2_ports_20261019_v1/test_ports.py | 8个unittest，固定轴、模式内干涉、幅度平方缩放、非相干功率和、零参考、探测器顺序、输入拒绝；NumPy/标准库 | 本地实际8/8通过；不是GPU光学或空间资格 |
| system_realism_stage2_ports_20261019_v1/run_contract_tests.py | --output DIR运行测试并保存stdout/stderr/源码和来源hash/环境/未放行标记，目录存在拒绝 | 同名results/contracts_20261019_1055实际执行成功；GPU/旧场回归/全谱/生产均false |

复现及缺口见[阶段2设计与端口复现](Stage2_Illumination_Design_Reproduction_20261019.md)。原设计3文件、v5四冻结文件与历史结果未修改。

## 2026-10-19 阶段2低NA独立设计包（阶段0期间并行准备）

| 文件（相对work/02_analysis_code） | 功能/接口与输入输出 | 验证状态 |
| --- | --- | --- |
| system_realism_stage2_design_20261019_v1/design.json | 原厂源尺寸与设计假设/5单因素光路/固定接收/模式序列/谱轴门槛/原始模式功率合同；输入配置 | 结构校验实际通过，非GPU物理资格 |
| system_realism_stage2_design_20261019_v1/prepare_design.py | `--output DIR`读取design与v3/v5已验收报告，生成带实际hash/环境/5方案/模式表的design_manifest.json，拒绝覆盖 | 本地Python标准库实际执行成功；不运行模型、不提交GPU，production_release=false |
| system_realism_stage2_design_20261019_v1/test_design.py | unittest检查5单因素/模式点数/资格标记、拒绝门槛放宽及模式归一化比值平均，输出测试日志 | 本地4项实际通过；未验证光学/模式收敛/完整谱 |

输出同名results/preflight_20261019_v1，详细复现见[阶段2设计复现](Stage2_Illumination_Design_Reproduction_20261019.md)。后续独立ports_v1已完成部分接口/本地小控制，但实际GPU/外部复场/原始仪器适配仍待开发验收，不冒认光路实物/OAP已完成，不改阶段0冻结四文件。

## 2026-10-19 原名义材料全谱缺项补验独立版本

### 2026-10-19 02:42 独立v5惰性路径内存版

10:55验证更新：1713603完整68894720字节包unpacked_20261019_105031两个verify实际通过；新增large_tilt:pupil谱差4.845013279464183e-13/17留出2.800207677955413e-7，累计11/30。7×643完整缓存及large_tilt:roi144节点至288.375nm完整性通过，部分不签谱资格；冻结代码/门槛未改。

09:57验证更新：两个本地verify实际通过unpacked_20261019_095503；新增zero_tilt:returns差5.5285998001863845e-11/raw归一化闭合5.2458037913538647e-14、instrument累积8.486196504453591e-6/重放0，累计10/30。6×643完整及146大倾角瞳面部分节点读回通过，未修改冻结代码/门槛，整体未放行。

08:57验证更新：原两个本地verify实际通过unpacked_20261019_085502，新增zero_tilt:window谱差1.6880385977913193e-10/留出2.2027834334359397e-8，5×643完整及142返回部分节点读回，累计8/30；无代码/hash修改，整体未放行。

08:07新增本地只读`system_realism_nominal_qualification_20261019_v5/inspect_progress.py`：`--receipt`复用ops回执验证及40秒有界query，读取当前Slurm/worker stdout/stderr、*.inputs.json和各精确checkpoint根节点数，原始输出留同名results；不运行模型、不修改远端、不进冻结四文件。实际执行成功，核对窗口f732e36c...根仍315节点及精确配置，小GPU闭合日志通过；当前进度回调2/643不能据此判缓存丢失或重算，暂未取得新增节点。其他4根各643，已保存结果不变。后续终态仍需完整回收/两个verify。

07:56验证更新：两个本地verify实际通过unpacked_20261019_075459；新增zero_tilt:roi完整谱差1.3206102877916237e-13/留出2.2027791368728344e-8，4×643完整缓存及315窗口部分节点通过。累计7/30，四冻结文件和本地工具本次未修改，部分节点不签全谱资格。

06:47验证更新：verify_results与verify_partial_cache_v2实际验收unpacked_20261019_064545，新增zero_tilt:pupil全谱/留出通过（最大差2.4091839634365897e-14/2.2027791035661437e-8），3×643完整缓存及431部分ROI节点通过，累计6/30；没有新增或修改代码/冻结hash。

05:52验证更新：unpacked_20261019_055035实际完整验收A:returns及instrument新增通过，累计5/30；2×643完整缓存和379部分节点验收通过。原partial工具误用无版本instrument配置失败，新增`system_realism_nominal_qualification_20261019_v5/verify_partial_cache_v2.py`：本地`--snapshot`，仅将模板限定为含audit_version的配置，其余原精确类型/hash/轴/形状/有限性/Hermitian检查不变；输入完整归档，输出cache_readback.json，依赖NumPy/verify_results/audit定义，本地实际执行通过，不在远端四文件部署allowlist。旧verify_partial_cache.py及失败原样保留，后续用v2。无科学采样/门槛或冻结源码修改。

04:42验证更新：原v5四冻结文件不变，两个本地verify实际验收unpacked_20261019_044224的A:window完整谱/643节点及395返回部分节点；窗口最大差1.6621837239938486e-10、17留出最大1.3684873095831662e-7通过。此固定点4608/2.4mm完整执行不OOM，其他几何/全部28项仍待验证，累计3/30；返回部分cache不等于资格。

03:42验证更新：1713218内部预算正常结束，完整包unpacked_20261019_034225实际执行两个本地verify，0完整谱/465部分节点通过精确配置/形状/有限性/波长/hash。streaming小路径/Gram差5.003707553108401e-16/3.885780586188048e-16、变换有限和1.3348408441191698e-12；v5在465节点未OOM，完整窗口与28项资格尚未通过。以下AST/待验状态以此增补限定更新，四冻结文件未修改。

02:45执行增补：v5 ops完成四分区/权限/旧终态无副本/依赖与部署hash，唯一1713218已RUNNING；02:44:33提交/02:44:53启动，manifest 5e1399efaa670ec071bf49f216b0ef05d3164e1b742134ae26f557a81fc7b8c6。入口已执行不代表GPU闭合或窗口资格通过。

v4小GPU闭合通过、199nm一个窗口节点通过读回，但第二节点预分配OOM；完整51200字节归档与0完整谱/1部分cache验收保留。v5未降低采样、窗口、返回、精度或门槛，GPU及完整谱尚待验证。

| 文件（相对work/02_analysis_code） | 功能/接口与输入输出 | 验证状态 |
| --- | --- | --- |
| system_realism_nominal_qualification_20261019_v5/audit.py | 原剩余28项、--worker/--output；每节点前回收不可达对象/闲置池，新版本精确cache输入，NPZ/JSON与闭合 | AST通过，GPU待验；原v3两项不重算 |
| system_realism_nominal_qualification_20261019_v5/streaming.py | install(b)，LazyPaths生成单路径并立即积分，保存小像面E/U后完整Gram交叉和；小路径/Gram原实现对照≤1e-9 | AST通过，节点GPU待验；不堆叠生产大路径 |
| system_realism_nominal_qualification_20261019_v5/ops.py | submit/status/collect --receipt；前驱1713185，四分区/test-only/hash/唯一副本/完整归档 | AST通过，本地运维实际执行记录见同名结果 |
| system_realism_nominal_qualification_20261019_v5/remote_batch.sbatch | 独立v5作业入口、原CUDA/依赖、1GPU/1h、环境及原始日志 | 复制原入口并更新job-name，实际执行待回执 |
| system_realism_nominal_qualification_20261019_v5/verify_results.py | 仅本地--snapshot完整谱轴/形状/差值/留出/闭合/643缓存hash读回 | AST通过，v5结果待验；无GPU前向 |
| system_realism_nominal_qualification_20261019_v5/verify_partial_cache.py | 仅本地--snapshot精确配置及原类型/节点轴/形状/有限性/hash | AST通过，v5结果待验；部分缓存不等于资格 |

### 2026-10-19 02:18 窗口显存执行故障与独立v4

02:24执行增补：v4 ops实际完成所有前置与四文件部署hash校验，唯一提交1713185，02:23:49 PENDING；四文件manifest e9ac60040686e52acfc204857d013643432b74c8423e452f1c94aafa02dacecb。尚未完成streaming GPU小闭合或窗口节点，不将部署成功等同执行/科学验证成功。pending无output的日志读取非零不作重提依据。

| 文件（相对work/02_analysis_code） | 功能/接口与输入输出 | 验证状态 |
| --- | --- | --- |
| system_realism_nominal_qualification_20261019_v3/inspect_logs.py | 本地`--receipt`，复用ops有界query只读Slurm及子进程错误日志，保存原始stdout/stderr/操作JSON；不依赖squeue有已完成job | 首次实际SSH255保留；随后完整归档取得错误。非冻结部署文件，不改GPU核 |
| system_realism_nominal_qualification_20261019_v4/audit.py | 原30项去掉v3已通过的A:pupil/A:roi，剩28项；新输入JSON在节点计算前保存精确配置，便于不完整块核验；原双精度/门槛/全谱不变 | AST通过，执行/小闭合与窗口资格待计算节点结果；v3结果另保留，不重复重算或合并成v4已通过 |
| system_realism_nominal_qualification_20261019_v4/streaming.py | install(b)将原路径预分配写入、逐路径执行同一连续瞳面/ROI传播与Gram交叉和，保留所有路径交叉项/原积分点/eps1e-12 | GPU小128网格与原路径/原gram实现闭合≤1e-9，运行时断言；只是存储/批处理改变，尚未证实完整窗口已可计算；不称物理近似或精度通过 |
| system_realism_nominal_qualification_20261019_v4/ops.py | 同CLI及四分区/权限/旧终态/无副本/hash，前驱1712995；部署明确allowlist增加streaming.py四文件 | 首次前置SSH255无回执、无提交；后续重新核对，无未知提交重试 |
| system_realism_nominal_qualification_20261019_v4/remote_batch.sbatch | 作业名v4，环境/单GPU/1h/固定output及hash同前 | 新版本独立目录，不热改v3 |
| system_realism_nominal_qualification_20261019_v4/verify_results.py | 同完整NPZ/cache只读验收，另核对streaming_closure；--snapshot | AST通过，尚未实际验收v4；原v3两个完整任务已实际读回通过 |
| system_realism_nominal_qualification_20261019_v4/verify_partial_cache.py | 同部分/完整cache核验CLI；可用新*.inputs.json提供精确配置 | AST通过，待v4归档，不更改原始cache |

01:24验证增补：v3 audit实际完成interior_A:pupil，完整谱/17留出及小有限和/分批闭合通过；verify_results.py首次实际本地读回通过1/30项与643节点；ops实际回收完整包并在所有前置核查成功后续提1712995。保留旧失败、不扩大为整体资格。

| 文件（相对work/02_analysis_code） | 功能/接口 | 输入输出与验证 |
| --- | --- | --- |
| system_realism_nominal_qualification_20261019_v3/verify_partial_cache.py | 本地`--snapshot`，仅读取终态完整/部分checkpoint，复用已完成metadata推导精确配置并保持参数原类型 | NumPy/标准库，读取旧最终643节点轴作为参照；核对连续节点编号/输入hash/波长/13或17路径Gram形状/有限性/Hermitian并保存逐文件SHA256至cache_readback.json（存在拒绝覆盖）。实际验收643 pupil+17 ROI节点。首次整数/浮点JSON类型不符的断言后在本地修正，不改GPU冻结包；非科学计算 |

| 最新v3文件（相对work/02_analysis_code） | 功能与接口、输入输出 | 验证状态 |
| --- | --- | --- |
| system_realism_nominal_qualification_20261019_v3/audit.py | v2保存新版本，BoundedTransforms转发Plan，GPU小闭合用全域子集；其余30项/门槛/采样完全不变 | AST通过，1712866已RUNNING；完整新谱和小闭合结果尚未回收，不称资格通过 |
| system_realism_nominal_qualification_20261019_v3/ops.py | 同CLI，前驱终态改1712863，独立新路径/回执 | 实际唯一提交1712866，00:29:17→00:29:19；四分区权限/依赖和当前hash/无副本通过 |
| system_realism_nominal_qualification_20261019_v3/remote_batch.sbatch | 同环境/单GPU/1小时入口，作业名v3 | 计算节点CUDA/环境初始化正常；不是数值资格 |
| system_realism_nominal_qualification_20261019_v3/verify_results.py | 本地只读完整读回同v2，补Windows扩展路径；--snapshot | AST/存在不等于读回通过，尚无完整新谱可验收；非冻结GPU包，不热改audit |

v1实际首块1712859失败于cuFINUFFT setpts，完整失败归档已取回，不是材料或数值门槛判定。新v2按逐文件索引如下（v1三冻结文件未改）：

| 相对work/02_analysis_code文件 | 功能与接口 | 输入输出、依赖与验证 |
| --- | --- | --- |
| system_realism_nominal_qualification_20261019_v2/audit.py | 同v1 30项合同/CLI；只将gram_many的独立NUFFT变换按2行分批、释放闲置pool，加小直接有限和/原未分批变换闭合≤1e-9 | 原方程/采样/eps1e-12/双精度不改；独立新精确输入cache，无v1失败缓存借用。AST通过，job1712863提交后PENDING，尚无GPU闭合或完整谱通过结论 |
| system_realism_nominal_qualification_20261019_v2/ops.py | v1运维保存副本，默认前驱改1712859、路径从目录名生成；同submit/status/collect显式回执 | 实际四分区/权限/hash/旧终态/无副本通过并提交1712863；status/queue确认PENDING，pending无output导致progress读取失败保留。不热改部署文件、不重提 |
| system_realism_nominal_qualification_20261019_v2/remote_batch.sbatch | v1入口保存副本，仅作业名改v2 | 单GPU/1h/8或6CPU，环境与日志保存，尚待计算节点启动 |
| system_realism_nominal_qualification_20261019_v2/verify_results.py | 同v1本地只读完整读回，另核对transform_batch_closure字段 | 未运行、待新任务完成；后处理不进三文件部署包，不冒称已验证 |

| 相对work/02_analysis_code文件 | 功能与接口 | 输入输出、依赖与验证 |
| --- | --- | --- |
| system_realism_nominal_qualification_20261019_v1/audit.py | `--output`，内部`--worker CASE:VARIANT`；六点×五控制共30项，独立GPU子进程3100秒块，逐节点缓存，完整谱/留出/返回归一化闭合/仪器加密 | 旧frozen_snapshot原方程与只读fullgrid3072缓存；同名远端output的NPZ/JSON/cache/日志。CuPy/cuFINUFFT双精度，确定性无seed；AST通过，运行与科学资格须看独立回执/结果，不等于已通过。新17路径尺度及新变体不修改原核 |
| system_realism_nominal_qualification_20261019_v1/ops.py | submit/status/collect；显式`--receipt`，续块另`--previous-receipt`；分项有界SSH、四候选/test-only、旧终态/无副本/hash、先留UNKNOWN回执再提交 | OpenSSH/标准库/技能partition_policy；保存所有操作原始回执、部署tar/hash及完整结果归档，不删除/不在登录节点计算。AST通过，实际部署状态另记 |
| system_realism_nominal_qualification_20261019_v1/remote_batch.sbatch | 单GPU一小时入口，SLURM_SUBMIT_DIR定位、依赖与当前源hash验证、临时venv、cuda12.8、固定wheel安装、环境清单 | 接收ops选择的分区及8/6CPU；远端固定output、Slurm out/err和environment_JOB.txt，不清理历史依赖；未因脚本存在宣称计算通过 |
| system_realism_nominal_qualification_20261019_v1/verify_results.py | 本地`--snapshot`，仅读取安全解包后的输出及旧最终fullgrid参照；不调用前向模型 | 逐NPZ精确轴/形状/有限性/旧baseline相等/重算完整谱差值/17留出/闭合、643节点精确参数/波长/13或17路径形状/hash；新local_verification/readback.json存在拒绝覆盖。AST通过，尚未有本轮完整任务可实际验收；这是部署后新增的本地后处理文件，不属于三文件冻结GPU包 |

## 2026-10-18 08:06 新深紫外PMMA来源访问审计

| 文件 | 功能与接口 | 输入/输出 | 验证状态 |
| --- | --- | --- | --- |
| `../../work/02_analysis_code/system_realism_material_review_20261018_v1/probe_roychowdhury.py` | 无参数；两个固定公共URL各25秒有界访问，保留HTTP错误正文，记录源码与响应hash；已存在报告拒绝覆盖 | Crossref DOI10.1116/1.5095422元数据与AIP正文入口；输出同名results目录两份.response与roychowdhury_access.json | 本地Python3.12.4实际运行：Crossref200/11102字节，AIP403；已读出版社存入Crossref的摘要和PDF链接。没有取得全文/补充数值，没有生成n/k或仿真，stage1_release=false |

## 2026-10-18 07:56 材料原始图审读工具

| 文件 | 功能与接口 | 输入/输出 | 环境与验证状态 |
| --- | --- | --- | --- |
| `../../work/02_analysis_code/system_realism_material_review_20261018_v1/review_chen.py` | 无参数；从固定机构URL下载Chen/Lee2000原文，校验PDF签名/体积并记录SHA256，调用Poppler只渲染第6页；目标目录已存在即拒绝，不覆盖旧输出 | 输入为脚本内固定URL与本地pdftoppm路径；输出同名results目录PDF、page_6.png、source_review_manifest.json及render日志 | 本地Python3.12.4/Windows/Poppler；实际执行下载972495字节、渲染返回0，并已人工视觉核对Fig6/7。仅来源审读，无数字化n/k、无模型或GPU计算，不构成材料资格；上游PDF是第三方原文，脚本是本地保存运维工具 |

## 2026-10-18 03:06 调度查询恢复及替代探测

| 相对work/02_analysis_code路径 | 功能/接口 | 输入输出、依赖与验证 |
|---|---|---|
| system_realism_stage0_fullgrid_20261017_v1/probe_scheduler_alternatives.py | 无参数；独立有界只读squeue --local和scontrol show jobs | 标准库/OpenSSH，远端15秒/SSH30秒；alternative_时间戳stdout/stderr和元数据JSON本地保存。实跑local_squeue SSH255、scontrol成功确认1708259 PENDING；无提交/取消/模拟，不证明平台稳定 |

resume_chunk_v2.py验证增补：本轮在旧终态、无活跃副本、四分区、权限及hash全部成功后，实际唯一提交1708259；先前失败证据不覆盖。科学源仍原四文件包。

## 2026-10-18 02:55 续提接口诊断

| 相对work/02_analysis_code路径 | 功能/接口 | 输入输出、依赖与验证状态 |
|---|---|---|
| system_realism_stage0_fullgrid_20261017_v1/resume_chunk_v2.py | --previous-receipt/--receipt；独立有界终态/活跃/四分区查询，之后仍要求无副本、权限、源码hash和独立提交回执 | 标准库/OpenSSH/既有partition_policy；本地保存旧版副本后修改运维入口，未改四文件冻结包。实际旧终态成功、活跃列表30秒超时124，未实际提交，不当作修复已成功 |
| system_realism_stage0_fullgrid_20261017_v1/probe_scheduler.py | 无参数，只读type/command -v解析 | OpenSSH/标准库；输出scheduler_probe_时间戳.stdout/.stderr至同名结果目录；已执行返回0，解析/usr/bin和/bin，不证明调度健康；无模拟/提交/取消 |

## 2026-10-18 完整归档下载辅助增补

| 相对work/02_analysis_code路径 | 功能/接口 | 输入输出、依赖与验证 |
|---|---|---|
| system_realism_stage0_fullgrid_20261017_v1/download_archive.py | --receipt显式指定独立块回执，150秒有界SSH完整tar下载，不提交/不解包 | 当前job/固定remote的output及该job日志→tar、SHA256元数据、stderr；标准库/OpenSSH。本地实际回收1708056完整23,838,720字节，通过既有安全长路径解包及科学/缓存读回；非原四文件冻结部署内容，不赋予整体科学资格。超时保存partial并报UNKNOWN。 |

## 一句话结论

notes.md直接引用的11个Python源码路径均在本地。本页进一步覆盖`work/02_analysis_code/`中现存研究源码、网页代码、执行脚本及第三方示例副本；“源码在本地”不表示其历史结果在本地计算，也不表示任意版本现在可直接运行。

## 范围与证据

### 2026-10-17 系统完善0–1独立执行与输入审计

参见 [复现入口](System_Realism_Reproduction_20261017.md) 与 [阶段执行记录](../04_Experiments/System_Realism_Stage01_20261017.md)。下表路径相对 `work/02_analysis_code/`；来源快照置于结果目录，逐文件hash见source_manifest，身份为远端历史冻结副本，不冒充本轮新核。

| 文件 | 功能/接口与输入输出 | 执行位置、依赖和验证状态 |
|---|---|---|
| `system_realism_stage01_20261017_v1/remote_ops.py` | CLI preflight/fetch；四分区/存储/HP test-only、明确清单源码tar取回；保存stdout/stderr | 本地Python标准库+SSH；取回执行通过，早期缺失路径失败保留；此初版超时异常不总保留部分stdout，恢复工具补齐 |
| `system_realism_stage01_20261017_v1/prepare.py` | 安全展开普通文件、路径边界检查、source_manifest及五项CPU固定hash | 本地标准库；147文件取回并核验通过，拒绝覆盖 |
| `system_realism_stage01_20261017_v1/audit.py` | closure/full/nodes隔离worker与continuation；冻结snapshot→全谱NPZ/抽样加密谱/JSON | Slurm/CuPy/cufinufft；1707779因worker模块路径失败，未进入数值核，不是科学验证通过 |
| `system_realism_stage01_20261017_v1/remote_batch.sbatch` | 作业内存储探针、tmp环境/缓存、pip freeze、1GPU1小时入口 | 实际1707779运行18秒，依赖安装/写probe成功，入口导入失败 |
| `system_realism_stage01_20261017_v1/deploy.py` | 本地部署manifest/tar、资源查询、明确上传与唯一回执 | 本地标准库+SSH；初次远端hash阶段超时，没有因此重复sbatch |
| `system_realism_stage01_20261017_v1/reconcile_deploy_v2.py` | 核对无旧提交后恢复hash、保留超时部分输出 | 本地标准库；远端操作超时，未提交；保留失败版本 |
| `system_realism_stage01_20261017_v1/reconcile_deploy_v3.py` | coreutils hash清单替代登录端Python校验 | 本地标准库；CRLF清单导致路径尾CR失败，未放宽hash |
| `system_realism_stage01_20261017_v1/reconcile_deploy_v4.py` | 独立LF清单、源码hash全核对、资源与唯一sbatch回执 | 本地标准库；实际提交1707779，无重复副本 |
| `system_realism_stage01_20261017_v1/inspect_job.py` | 单次有界sacct/queue/日志；--collect安全回收明确output/两日志 | 本地标准库+SSH；实际核对终态并回收1707779完整产物，超时标UNKNOWN |
| `system_realism_stage01_20261017_v2/audit.py` | v1独立修复：补GPU适配目录搜索路径；科学方程/门槛不变 | 静态语法通过；数值资格以本版本job完整输出为准 |
| `system_realism_stage01_20261017_v2/remote_batch.sbatch` | v2唯一job名称，独立目录，仍1GPU1小时/tmp缓存 | Slurm；不热改v1、没有改旧作业或物理核 |
| `system_realism_stage01_20261017_v2/deploy.py` | 明确读取1707779终态、四分区、冻结/上传v2及hash/回执 | 本地标准库+SSH；一次资源响应不完整拒绝继续；一次解包10秒超时拒绝提交，恢复另留脚本 |
| `system_realism_stage01_20261017_v2/resume_submit.py` | 已上传不可变bundle继续解包，核对全hash/旧终态后唯一提交 | 本地标准库+SSH；解包时限独立延长至50秒（不是物理计算）；不重传/不覆盖冻结源码内容 |
| `system_realism_stage01_20261017_v2/finalize_submit.py` | 后续全hash证实解包完成，不重复解包；再次核对旧终态/资源后唯一提交 | 本地标准库+SSH；实际提交1707783，20:51:01开始RUNNING；不是数值验收 |
| `system_realism_stage01_20261017_v2/job_ops.py` | 单次35秒状态/日志查询，--collect带时间戳安全回收 | 本地标准库+SSH；缺回执报告NOT_SUBMITTED，超时UNKNOWN而非PENDING |
| `system_realism_stage01_20261017_v2/diagnose_running.py` | 已有allocation内只读srun overlap，ps/wchan及GPU可见性→原始日志；不新建job或运行数值核 | 实际观察worker等待；诊断step显式gpu:0下nvidia-smi无设备，不能外推主job无GPU；step6:0保留 |
| `system_realism_stage01_20261017_v2/diagnose_wait.py` | 继承只读诊断，观察worker fd/syscall/wchan定位文件等待 | 实际取得CuPy头文件/设备句柄路径；syscall因权限被拒，如实保留，未提权或修改进程 |
| `system_realism_inputs_20261017_v1/collect_materials.py` | 获取CC0数据库commit/两原始表，转nm CSV，检查覆盖/顺序/k及来源hash | 本地标准库、联网；实际取得Cu49行/TiO₂1208行；非本样品材料/插值/替换资格 |
| `system_realism_inputs_20261017_v1/design_inputs.py` | 官方源/OAP/纤芯/CCD候选及傍轴角展宽、Airy/像素采样尺寸→design_feasibility.json | 本地Python3.12.4标准库；已执行尺寸计算，不是阶段2–6物理仿真 |
| `system_realism_inputs_20261017_v1/validate_delivery.py` | AST语法、实际部署manifest本地源hash、原始材料hash→delivery_validation.json；不执行worker | 本地Python3.12.4标准库；18个Python文件静态检查通过，两版已部署源码未改变、材料hash一致；不赋予科学数值资格 |

### 2026-10-17 四分区可用优先（后续规则更新）

[完整交付、测试和HP限制说明](../../work/04_results_and_datasets/four_partition_policy_20261017/README.md)。`before/`、`after_final/`、`after_final_manifest.json` 保留本次前后源码与完整哈希；安装技能的前后源码与哈希也保存在同目录。没有新的物理结果，当前HP试检未通过，不能把“纳入候选”当成账号运行资格。

| 文件（相对 work/02_analysis_code） | 功能及关键接口、输入输出 | 依赖/执行位置、版本及验证 |
|---|---|---|
| [multi_roi_gpu_20261010/web_gpu_policy.py](../../work/02_analysis_code/multi_roi_gpu_20261010/web_gpu_policy.py) | `availability`解析四分区free/total、忽略多GPU规模表；`choose_partition`可用/权限选择和诊断；`hp_access`无提交检查；`transfer_pending`条件取消及唯一回执替代 | 本地标准库/SSH；v20261017-four-partition-v1，SHA `97227f57e40e`；9项行为测试通过，真实只读查询/无提交试检留证；HP当前被拒，不声称真实HP任务验证 |
| [multi_roi_gpu_20261010/test_four_partition_policy.py](../../work/02_analysis_code/multi_roi_gpu_20261010/test_four_partition_policy.py) | 新9项unittest：四者分别空闲、型号限定含hp、全忙保留当前、避免摆动、拒绝诊断、缺失/矛盾UNKNOWN、取消竞态、唯一回执丢响应恢复 | 标准库/Mock；SHA `caa78779afd6`；离线9项通过，不创建Slurm任务 |
| [multi_roi_gpu_20261010/test_web_resource_policy.py](../../work/02_analysis_code/multi_roi_gpu_20261010/test_web_resource_policy.py) | 测试夹具扩展四分区；每个网页生成四种分区脚本，检查CPU/HP账户/1GPU/1小时及原设备门槛 | NumPy/Flask/Mock；SHA `2bdaf796a6e4`；两网页10/16条原路由加四分区脚本检查通过 |
| [optical_spectrum_web_gpu_20261011/remote_tasks.py](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/remote_tasks.py) | `script`支持四者与HP账户、5090=8CPU/4090=6CPU；`_run`保存选择诊断、动态命名转交脚本；物理装配/验证不变 | 本地8768；SHA `353ea29da16d`；查询worker/路由回归通过，受保护科学函数AST不变；真实新HP任务未通过 |
| [optical_spectrum_web_unknown_film_20261011/remote_tasks.py](../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/remote_tasks.py) | 同上，保留七参数/高倾角科学逻辑和门槛 | 本地8769；SHA `e83076b1b447`；对应回归通过，受保护科学函数AST不变 |
| [optical_spectrum_web_gpu_20261011/app.py](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/app.py) | resource-policy API增加selection_version、partition_candidates、账号检查标识 | Flask；SHA `52d736c37991`；离线GET通过，空闲重启服务后加载 |
| [optical_spectrum_web_unknown_film_20261011/app.py](../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/app.py) | 同上，沿用本地留存及单副本入口 | Flask；SHA `95baee7193d9`；离线GET通过 |
| [optical_spectrum_web_gpu_20261011/static/index.html](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/static/index.html) | GPU策略下拉与提示更新为四分区可用/权限优先、UNKNOWN不重提 | 静态UI；SHA `3bc230e7ea9f`；页面入口离线GET通过，未新增浏览器交互实测 |
| [optical_spectrum_web_unknown_film_20261011/static/index.html](../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/static/index.html) | 同上，5090/4090型号限定包含gpu/hp | 静态UI；SHA `1bbff522d403`；页面入口离线GET通过 |

### 2026-10-17 网页任务本地归档与远端逐文件留存策略

本次交付：[维护与复现说明](../../work/04_results_and_datasets/storage_maintenance_20261017_161540/README.md)。前后源码、完整 SHA256、依赖版本与科学函数 AST 对照见同目录 `web_delivery_manifest.json`、`web_before/`、`web_after/`。以下是本次版本登记，不覆盖下节历史版本记录。

| 文件（均相对 work/02_analysis_code） | 功能、接口和输入输出 | 依赖、执行位置与验证状态 |
|---|---|---|
| [multi_roi_gpu_20261010/web_remote_retention_v1.py](../../work/02_analysis_code/multi_roi_gpu_20261010/web_remote_retention_v1.py) | 新增 `digest_file`、`validate_archive`、`archive_and_prune(remote_folder,folder,job,notify)`；受控 web job 路径/终态输入，完整本地 tar、解包文件、哈希清单和逐文件回执输出；校验成功后每次仅请求删除一个明确文件，不删目录 | 本地标准库/OpenSSH；版本 `20261017-local-archive-single-file-prune-v1`，SHA `a00442279097`；5项单元测试及两个专用文件真实 SSH 归档/校验/清理测试通过，未新增科学作业资格 |
| [multi_roi_gpu_20261010/test_web_remote_retention_v1.py](../../work/02_analysis_code/multi_roi_gpu_20261010/test_web_remote_retention_v1.py) | 新增5项测试：完整闭合、错误哈希/缺文件、路径逃逸、越界根路径、配额命令失败分类；仅本地测试夹具/Mock | Python unittest；SHA `646edef4efe6`；实际5项通过；不是光学数值验证 |
| [multi_roi_gpu_20261010/web_ssh_status_v2.py](../../work/02_analysis_code/multi_roi_gpu_20261010/web_ssh_status_v2.py) | 保留 `ssh/query_status/query_context`；增加 `RemoteCommandError`，SSH已连通但远程配额/命令失败不再误报连接失败；保留超时UNKNOWN | 标准库/OpenSSH；SHA `21d017fddc5b`；7项查询/worker回归及配额错误测试通过 |
| [multi_roi_gpu_20261010/test_web_ssh_status_v2.py](../../work/02_analysis_code/multi_roi_gpu_20261010/test_web_ssh_status_v2.py) | 原7项测试中为新归档接口提供Mock，避免离线worker回归产生远端副作用 | unittest/Mock/NumPy；SHA `da46c71000f8`；实际7项通过，无真实仿真 |
| [optical_spectrum_web_gpu_20261011/remote_tasks.py](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/remote_tasks.py) | `run` 在终态追加本地完整归档/核验/单文件清理；`archiving` 为非终态，归档错误保留警告；既有脚本、结果装配、输入验证不变 | 本地8768桥接；NumPy及共享模块；SHA `f3b8821ec62f`；worker回归、10条路由资源测试通过；受保护科学函数AST不变；真实科学job新流程未验证 |
| [optical_spectrum_web_gpu_20261011/app.py](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/app.py) | `/api/gpu/resource-policy` 增加归档版本与 `local_archive_required:true`，不改变科学请求接口 | Flask/既有光学环境；SHA `aa680e82442b`；离线GET与资源路由通过；旧运行服务需空闲重启加载 |
| [optical_spectrum_web_unknown_film_20261011/remote_tasks.py](../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/remote_tasks.py) | 与8768同样追加归档/单文件清理，保留未知膜厚和高倾角原科学接口及门槛 | 本地8769桥接；SHA `2c9a8c5b77d6`；worker、16条路由资源测试通过；科学函数AST不变；未认证新科学结果 |
| [optical_spectrum_web_unknown_film_20261011/app.py](../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/app.py) | 同样公开本地归档策略版本；保留现有本地job目录及单副本规则 | Flask/NumPy/既有环境；SHA `d41c46150736`；离线GET与资源路由通过；需空闲重启加载 |

### 2026-10-17 网页 SSH 查询内核更新（补充逐文件登记）

本次新增 2 个分析源码、修改 4 个网页编排源码，以下登记补充于 2026-10-14 的 490 文件历史清点，不声称重新扫描或认证全部源码。[交付快照、环境、差异与测试记录](../../work/04_results_and_datasets/web_ssh_upgrade_20261017/README.md)。

| 文件（均相对 work/02_analysis_code） | 功能与关键接口／输入输出 | 执行位置、依赖与验证状态 |
|---|---|---|
| [multi_roi_gpu_20261010/web_ssh_status_v2.py](../../work/02_analysis_code/multi_roi_gpu_20261010/web_ssh_status_v2.py) | `ssh`、`query_context`、`query_status(sid,remote_folder)`、`parse_snapshot`、`SSHQueryError`；作业号/受控路径输入，单连接取得状态/进度/日志；逐行事件与时长写入作业 ssh_queries，未知与排队分离，Slurm 实际时长独立保存 | Python 标准库/OpenSSH，本地服务调用远端只读查询；v20261017，哈希前缀 `1c153f21d65c`；离线 Mock 流式/超时/解析测试通过，未进行本次真实网页远程测试，不改变物理内核 |
| [multi_roi_gpu_20261010/test_web_ssh_status_v2.py](../../work/02_analysis_code/multi_roi_gpu_20261010/test_web_ssh_status_v2.py) | 7 项 unittest：单连接、30秒期限处理、实时回调、无状态/失败/完成/进度解析、两网页 worker 的十个子场景；不连接集群 | 标准库 unittest/Mock，加被测桥接模块与 NumPy；本地实际通过；哈希前缀 `2ede7db74d14`，不是数值资格套件 |
| [optical_spectrum_web_gpu_20261011/remote_tasks.py](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/remote_tasks.py) | `run` 包裹任务查询上下文，`_run` 接入共享 query_status；SSH 提交/控制调用有界，SCP 保持原路径；新增 unknown/submitting_unknown 与 remote_query/slurm_timing 字段，保留单副本资源策略 | 本地网页 8768；NumPy、共享查询模块、既有资源策略；哈希前缀 `e37a8ee5ebb9`；worker 和路由回归通过，生成脚本/科学装配与输入验证函数 AST 保持不变 |
| [optical_spectrum_web_gpu_20261011/app.py](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/app.py) | `/api/gpu/resource-policy` 新增查询版本、30秒上限、unknown_is_queued=false；已有作业接口返回查询阶段字段 | Flask 本地服务 8768；哈希前缀 `2252c6fb7d60`；离线 GET/API 与原 10 路由覆盖测试通过，未启动服务/远程作业 |
| [optical_spectrum_web_unknown_film_20261011/remote_tasks.py](../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/remote_tasks.py) | 同样接入查询共享模块，保留七参数/高倾角任务和科学门槛；返回真实未知状态、同次错误日志和时长 | 本地网页 8769；NumPy、共享查询模块、既有资源策略；哈希前缀 `7c713fbe3b32`；worker 和路由回归通过，受保护函数 AST 不变，未扩展科学认证 |
| [optical_spectrum_web_unknown_film_20261011/app.py](../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/app.py) | 与已知膜层网页相同的资源策略元数据，便于用户确认已加载新版查询内核 | Flask 本地服务 8769；哈希前缀 `71b42f178dc5`；离线 GET/API 与原 16 路由覆盖测试通过，未启动服务/远程作业 |

辅助交付代码位于结果归档而非分析主线：`web_ssh_upgrade_20261017/verify_api.py`（禁用恢复的离线 Flask 检查）和 `freeze_delivery.py`（显式源码快照、哈希、受保护函数 AST 比较及环境记录）。修改前源码在 before/，交付源码在 after/，未覆盖历史科学结论。启动/重启对应本地服务后才能加载新 Python 模块，仅刷新浏览器不够。

### 2026-10-15 补充运行证据：FFT / NUFFT 图复现

- `spectral_fft_nufft_20261008/analyze.py` 已通过独立目录实际复现测试；原源码不变，SHA256 `b8414a73e8d53fd92d051f97fc45a80466ad20b22f7d0ec5c12edbb4c191be73`。历史条目中的“未新增运行认证”为清点时状态，本段补充本次具体证据，不扩展为物理精度认证。
- [复现说明](../../work/04_results_and_datasets/temp_reproduction_fft_nufft_20261015_112130/README.md)；包内 `code/analyze_original.py` 为未改动的原源码快照，输入为冻结已有光谱；[reproduce.py](../../work/04_results_and_datasets/temp_reproduction_fft_nufft_20261015_112130/reproduce.py) 提供 `--output` 接口，完成路径重定向、输入哈希保护、原分析调用、数组/摘要/PNG 比较及环境清单保存。依赖 Python、NumPy、SciPy、FINUFFT、Matplotlib、Pillow，本地 CPU 执行，无 GPU 或远程提交。
- 输出 `results/`：PNG 与频谱 NPZ 哈希与历史产物一致；9 组数组和 6 算例寻峰值完全一致。未重算上游光学模型，无新增分析主线源文件，490 文件历史清点计数不变。

- 逐文件检查实际存在的源文件，依据模块说明、函数／类、导入与脚本参数整理。没有执行数值仿真，也没有以导入成功冒充物理验证。
- 纳入Python、Shell／Slurm、PowerShell、CMD／BAT、Notebook、MATLAB、JS／TS、HTML／CSS及C／C++／C#源文件（存在时列出）。
- 排除运行环境`env/venv/.venv`、`node_modules`、`__pycache__`、`.git`及编译产物（例如`.cubin`／`.dll`）；JSON／NPZ／CSV／模型／图像是配置或数据，不冒充代码。
- 第三方官方VirtualLab示例及`runs/`保存的源码副本单独标注；保留其路径，但不把重复副本当作新的研究算法。
- 功能依据标为“人工核对”的部分经过针对性源码阅读；逐文件部分同时给出源码说明及关键接口。仅能从名称／接口判断的条目标为推断，不编造测试结论。
- 执行属性只描述入口／依赖或用途，不认证当前环境安装、源哈希闭合、GPU可用性或远程存储容量。

## 当前光谱主线怎样连接（人工核对）

```text
结构、材料、参数
  → interfaces.py：材料n,k与TMM复系数
  → spatial.py：有限照明、倾斜腔、矢量角谱、多次返回
  → continuous_receiver.py：pupil及多ROI法向能流／Gram矩阵
  → simulator.py + eq99x_spectrometer.py：谱节点恢复、源/QE、ILS与采样
  → 合成单ROI／五ROI反射光谱
       ├→ run_tmm_inverse.py：已知膜厚，L₀/βx/βy的快速近似反演
       ├→ unknown_backend.py + run_stage2.py：共享未知膜厚的七参数反演
       └→ inverse.py + run_gpu.py：已知膜厚，TMM候选＋完整空间修正
```

这些是不同路线，不应把TMM-only称为完整空间模型反演。空间生成端采用自建物理核＋数值库；prysm、HCIPy、dtmm及现成tmm包主要在独立核查中使用。

## notes.md与本地代码对应（人工核对）

| notes话题 | 主要本地代码 | 功能／使用边界 |
|---|---|---|
| 第1–4节：早期二维生成／五参数局部拟合 | `open_optics_tilt_relay_20261002/spatial.py`、`paired.py`；`open_optics_validation_20261002/fullband_limit.py` | 有限光斑楔腔生成＋平行TMM局部失配拟合；paired的初值含生成真值，不能证明盲恢复 |
| 第5–9节：相干返回、E/H能流与有限光斑 | `spatial.py`；`optical_spectrum_web_multi_roi_20261009/continuous_receiver.py` | 同一模式内复场叠加、多程交叉项、pupil筛选和ROI能流；不是实际扩展源整机模型 |
| 第10／12节：开源核及接口互证 | `open_optics_validation_20261002/run_validation.py`、`interfaces.py`、`dtmm_quality.py`；`open_optics_tilt_relay_20261002/extra_checks.py` | P0–P3分层检查、传播相位、局部s/p对独立tmm及横向性／Gram不变量；不能扩大为整机认证 |
| 第11节：FFT／NUFFT粗腔长候选 | `spectral_fft_nufft_20261008/analyze.py` | 已有光谱预处理、等波数FFT与原始不等波数FINUFFT、连续峰细化、比较图；不是精密七参数反演 |
| 第13节：倾斜谱与平行谱差异 | `optical_spectrum_web_20261009/simulator.py`及对应网页输出 | 输出空间谱与parallel_tmm；notes的逐点统计不应说成一套独立新求解器。Downloads输入不属于analysis_code |
| 第14节：全波段CPU五ROI联合反演 | `multi_roi_known_film_fullband_20261009/run.py` | 已知膜层、全谱几何联合拟合、候选相关空间修正、缓存／数值门槛及固定L对照 |
| 第15节：GPU迁移与两种反演 | `multi_roi_gpu_20261010/{backend.py,source_bridge.py,validate_gpu.py,inverse.py,run_gpu.py,run_tmm_inverse.py}` | GPU物理／仪器核、资格检查、TMM候选与空间修正／纯TMM近似路线；云端结果由本地源码上传执行 |
| 第16节：物理覆盖与缺项 | `interfaces.py`、`spatial.py`、`continuous_receiver.py`、`simulator.py`、`gpu_acc/v16_optimizer/eq99x_spectrometer.py` | 支持测量区与理想接收／仪器模型；并非真实OAP、分光镜、RF实体、完整谱仪逐件建模 |

## 主要版本与阅读入口（人工核对）

| 代码目录 | 功能定位 | 状态／边界 |
|---|---|---|
| `open_optics_validation_20261002` | 场接口、材料／TMM、开源包P0–P3核查、平行腔可辨识性诊断 | 基础检查与诊断，不是当前完整整机 |
| `open_optics_tilt_relay_20261002` | 二维倾斜腔、初代理想接收、空间／谱收敛、局部五参数配对、假设敏感性 | 历史局部诊断，注意真值初值与门槛 |
| `open_optics_accuracy_20261008` | 连续圆pupil积分、谱节点与网格／ROI／pupil加密 | 数值精度研究，不直接等于测高准确度 |
| `optical_spectrum_web_multi_roi_20261009` | 多ROI CPU光谱生成、几何布局、严格仪器、网页API | 被后续网页作为保留CPU内核导入 |
| `multi_roi_known_film_inverse_20261009`、`multi_roi_known_film_fullband_20261009` | 已知膜层多ROI试算及连续全波段三参数恢复 | 固定材料／仪器，完整空间修正较慢 |
| `multi_roi_gpu_20261010` | CuPy／cuFINUFFT迁移、资格、两条三参数反演及探索入口 | `source_bridge.py`冻结源哈希；本地源码变更后资格可能不匹配 |
| `multi_roi_unknown_film_20261011` | L₀、两β及四共享膜厚的七参数GPU TMM盲反演 | 近似空间平均；材料n,k与仪器仍已知 |
| `multi_roi_stage3_20261011`、`multi_roi_stage3_stable_20261012`、`multi_roi_stage3_stable_sampling_20261012` | 六设计点／双seed／扰动，弱路径稳定归一化与波长注入采样修复 | 按各版本报告区分失败和完成；旧六点空间门槛非全部通过 |
| `multi_roi_stage3_expanded_20261014`、`_v2`、`_v3` | 28设计点、双seed及V18等级扩展；v3为进程隔离／1小时块续跑准备 | v2作业1700973失败；v3因存储配额满未提交。不能把源码准备当完成 |
| `optical_spectrum_web_gpu_20261011`／`optical_spectrum_web_unknown_film_20261011` | 8768／8769的网页、GPU提交／回收、已知／未知膜厚反演 | 服务在本地，GPU计算在集群；新网页任务限60分钟 |
| `gpu_acc/v9_gpu`、`v10_gpu`、`v11_optimizer`—`v20_optimizer` | 历史StackRT／TMM相关GPU迁移、严格仪器、局部Jacobian、波段／角度／nuisance／噪声研究 | 与当前二维空间路线不同，不能凭共享版本号当成同一模型 |
| `height_identifiability_20260915`及根目录`metrology_*` | 高度可辨识性、参数退化、非线性竞争解及误差预算 | 按对应模型、bounds和噪声口径解释，不是实验认证 |
| `virtuallab_*` | 商业软件Python／批处理／示例和GUI成功场景探针 | 历史接口测试，依赖VirtualLab；非当前开源主生成器 |

## 运行和维护注意

1. 只读查功能不要直接批量import／运行：部分诊断、绘图、复制及上传脚本在模块顶层有副作用。
2. 本地CPU版本需相应Python环境和历史配置／输入NPZ；GPU版本需CUDA、CuPy／cuFINUFFT及匹配冻结清单。一些入口含`/vast/...`路径，是部署用脚本，不能据本地存在就承诺Windows直接执行。
3. 最新功能索引不覆盖原历史代码地图；旧版科学解释仍以其manifest／报告为准。新增代码只更新知识入口，不搬动原文件。
4. 新增或实质修改analysis_code代码时，同一次交付必须更新本页、关键来源登记和日志，列出路径、功能、输入输出、依赖／运行位置、版本与验证状态；不能只添加一个文件名。
5. 下列完整清单的源码说明／接口是静态审查证据；文件重复和源码校验摘要用于追踪，不代表执行结果或数值资格。

## 全部文件清单

<!-- AUTOFILEINDEX_START -->
静态清点：**490个源文件**；39个分组。校验摘要用于辨别版本，不表示数值验证通过。接口只摘录关键项，完整参数、输入路径和输出合同以链接源码为准。

| 分组 | 文件数 |
|---|---:|
| `dev_tools` | 4 |
| `gpu_acc` | 79 |
| `gpu_acc/v10_gpu` | 58 |
| `gpu_acc/v11_optimizer` | 10 |
| `gpu_acc/v12_optimizer` | 8 |
| `gpu_acc/v13_optimizer` | 5 |
| `gpu_acc/v14_stage1` | 7 |
| `gpu_acc/v15_optimizer` | 13 |
| `gpu_acc/v16_optimizer` | 19 |
| `gpu_acc/v17_optimizer` | 9 |
| `gpu_acc/v18_optimizer` | 5 |
| `gpu_acc/v19_optimizer` | 6 |
| `gpu_acc/v20_optimizer` | 6 |
| `gpu_acc/v9_gpu` | 5 |
| `height_identifiability_20260915` | 20 |
| `multi_roi_gpu_20261010` | 20 |
| `multi_roi_known_film_fullband_20261009` | 6 |
| `multi_roi_known_film_inverse_20261009` | 4 |
| `multi_roi_stage3_20261011` | 3 |
| `multi_roi_stage3_expanded_20261014` | 13 |
| `multi_roi_stage3_expanded_20261014_v2` | 14 |
| `multi_roi_stage3_expanded_20261014_v3` | 14 |
| `multi_roi_stage3_stable_20261012` | 5 |
| `multi_roi_stage3_stable_sampling_20261012` | 5 |
| `multi_roi_unknown_film_20261011` | 4 |
| `open_optics_accuracy_20261008` | 7 |
| `open_optics_tilt_relay_20261002` | 11 |
| `open_optics_validation_20261002` | 8 |
| `optical_spectrum_web_20261008` | 8 |
| `optical_spectrum_web_20261009` | 10 |
| `optical_spectrum_web_gpu_20261011` | 14 |
| `optical_spectrum_web_multi_roi_20261009` | 11 |
| `optical_spectrum_web_unknown_film_20261011` | 10 |
| `spectral_fft_nufft_20261008` | 1 |
| `tmm_inverse_validation` | 1 |
| `virtuallab_logo_control_20260926` | 7 |
| `virtuallab_python_probe_20260924` | 34 |
| `virtuallab_python_probe_20260926_v761` | 3 |
| `根目录独立脚本` | 23 |

### 根目录独立脚本

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [compare_fit_bandwidth_v9_clean_backup_20260826_120157.py](../../work/02_analysis_code/compare_fit_bandwidth_v9_clean_backup_20260826_120157.py) | 不同实现或观测结果比较（名称与接口推断，非运行认证）<br>源码说明：V9 paired comparison of static-spectrum fitting bandwidths. The script reads existing main_v9 NPZ files only. Fitting uses the inversion-visible estimated calibrated wavelength axis and measured spectrum. Hidden physical axes neve | 接口：FitConfig, scalar, parameter_unit, bounds_arrays, material_n, propagation_cosines, vector_to_thickness_um, tmm_reflectance, reflector_to_air_angle_deg, load_fit_input …；CLI：--input-dir, --output-dir, --window-widths, --max-realizations-per-case, --stride, --global-stride, --global-popsize, --global-maxiter, --multistarts, --max-nfev, --local-gtol, --workers, --；依赖：__future__, argparse, concurrent, dataclasses, datetime, json, math, matplotlib, numpy, pandas, pathlib, scipy, time；文件字面量：static_spectrum_{case}_r*.npz, window_width_parameter_errors.png, window_width_runtime. | 研究/工具源码；`45a5d4263d4e` |
### dev_tools

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [dev_tools/Ensure-CodexConnectivity.ps1](../../work/02_analysis_code/dev_tools/Ensure-CodexConnectivity.ps1) | 检查/修复开发工具代理连通性，非光学仿真（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`cb8b7b9615d7` |
| [dev_tools/Install-CodexConnectivityWatch.ps1](../../work/02_analysis_code/dev_tools/Install-CodexConnectivityWatch.ps1) | 安装开发工具连通性定时监控（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`dc9bdc026b23` |
| [dev_tools/Invoke-MultilineCli.ps1](../../work/02_analysis_code/dev_tools/Invoke-MultilineCli.ps1) | 执行多行命令行调用辅助（静态源码/接口归类，未新增运行认证）<br>源码说明：requires -Version 5.1 > | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`137ebf8506a8` |
| [dev_tools/Watch-CodexConnectivity.ps1](../../work/02_analysis_code/dev_tools/Watch-CodexConnectivity.ps1) | 轮询开发工具网络/代理连通性（静态源码/接口归类，未新增运行认证）<br>源码说明：Clash may still be starting; the next interval retries automatically. | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`e16704f40256` |
### gpu_acc

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [gpu_acc/cancel_last_job.sh](../../work/02_analysis_code/gpu_acc/cancel_last_job.sh) | 按保存回执取消相关Slurm作业（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`38322f72b69c` |
| [gpu_acc/cancel_last_phase2_job.sh](../../work/02_analysis_code/gpu_acc/cancel_last_phase2_job.sh) | 按保存回执取消相关Slurm作业（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`68cdc9347e48` |
| [gpu_acc/cancel_last_phase3_identifiability_job.sh](../../work/02_analysis_code/gpu_acc/cancel_last_phase3_identifiability_job.sh) | 参数可辨识性/竞争解搜索（名称与接口推断，非运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`15ddb538f636` |
| [gpu_acc/cancel_last_phase3_job.sh](../../work/02_analysis_code/gpu_acc/cancel_last_phase3_job.sh) | 按保存回执取消相关Slurm作业（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`dc410d513e8b` |
| [gpu_acc/cancel_last_phase4_job.sh](../../work/02_analysis_code/gpu_acc/cancel_last_phase4_job.sh) | 按保存回执取消相关Slurm作业（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`d429bc3cd586` |
| [gpu_acc/cancel_last_phase5_job.sh](../../work/02_analysis_code/gpu_acc/cancel_last_phase5_job.sh) | 按保存回执取消相关Slurm作业（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`d2d10a0f5838` |
| [gpu_acc/cancel_last_phase6_job.sh](../../work/02_analysis_code/gpu_acc/cancel_last_phase6_job.sh) | 按保存回执取消相关Slurm作业（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`813290ece4b8` |
| [gpu_acc/cluster.sh](../../work/02_analysis_code/gpu_acc/cluster.sh) | 集群setup/submit/status/result/cancel操作分发（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`999a26a8a8a3` |
| [gpu_acc/cluster_modules.sh](../../work/02_analysis_code/gpu_acc/cluster_modules.sh) | 发现/加载集群软件模块（静态源码/接口归类，未新增运行认证）<br>源码说明：Shared module discovery for N50R5 login and gpu_5090 compute nodes. This file is sourced by other scripts and performs no work on its own. | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`abad6ee7d78c` |
| [gpu_acc/cluster_status.sh](../../work/02_analysis_code/gpu_acc/cluster_status.sh) | 读取作业状态/进度（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`6262f4b55198` |
| [gpu_acc/collect_phase1_result.sh](../../work/02_analysis_code/gpu_acc/collect_phase1_result.sh) | 回收任务结果/日志并整理摘要（静态源码/接口归类，未新增运行认证） | 文件字面量：$SCRIPT_DIR/v10_gpu/cpu_reference/cpu_benchmark.json, $RUN_DIR/machine_info.json, $RUN_DIR/phase1_benchmark.json, $RUN_DIR/phase1_result.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`c2c5af723592` |
| [gpu_acc/collect_phase2_result.sh](../../work/02_analysis_code/gpu_acc/collect_phase2_result.sh) | 回收任务结果/日志并整理摘要（静态源码/接口归类，未新增运行认证） | 文件字面量：$RUN_DIR/phase2_result.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`7d4a4d3662d1` |
| [gpu_acc/collect_phase3_identifiability_result.sh](../../work/02_analysis_code/gpu_acc/collect_phase3_identifiability_result.sh) | 参数可辨识性/竞争解搜索（名称与接口推断，非运行认证） | 文件字面量：$RUN_DIR/phase3_identifiability.json, $RUN_DIR/phase3_identifiability_jacobians.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`4f90636d87a4` |
| [gpu_acc/collect_phase3_result.sh](../../work/02_analysis_code/gpu_acc/collect_phase3_result.sh) | 回收任务结果/日志并整理摘要（静态源码/接口归类，未新增运行认证） | 文件字面量：$RUN_DIR/phase3_result.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`26ff910f0ae0` |
| [gpu_acc/collect_phase4_result.sh](../../work/02_analysis_code/gpu_acc/collect_phase4_result.sh) | 回收任务结果/日志并整理摘要（静态源码/接口归类，未新增运行认证） | 文件字面量：$O/phase4_result.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`d2e609fd6940` |
| [gpu_acc/collect_phase5_result.sh](../../work/02_analysis_code/gpu_acc/collect_phase5_result.sh) | 回收任务结果/日志并整理摘要（静态源码/接口归类，未新增运行认证） | 文件字面量：$O/phase5_10npz_results.json, $O/phase5_10npz_table.csv（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`fc6139b85d51` |
| [gpu_acc/collect_phase6_result.sh](../../work/02_analysis_code/gpu_acc/collect_phase6_result.sh) | 回收任务结果/日志并整理摘要（静态源码/接口归类，未新增运行认证） | 文件字面量：$O/phase6_401npz_results.json, $O/phase6_401npz_table.csv（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`9aa1a922ec37` |
| [gpu_acc/phase2_cluster.sh](../../work/02_analysis_code/gpu_acc/phase2_cluster.sh) | 集群setup/submit/status/result/cancel操作分发（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`ca1a71d06f8b` |
| [gpu_acc/phase2_status.sh](../../work/02_analysis_code/gpu_acc/phase2_status.sh) | 读取作业状态/进度（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`df99007f050c` |
| [gpu_acc/phase3_cluster.sh](../../work/02_analysis_code/gpu_acc/phase3_cluster.sh) | 集群setup/submit/status/result/cancel操作分发（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`30360dd4ca8e` |
| [gpu_acc/phase3_identifiability_cluster.sh](../../work/02_analysis_code/gpu_acc/phase3_identifiability_cluster.sh) | 参数可辨识性/竞争解搜索（名称与接口推断，非运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`3ff57068a105` |
| [gpu_acc/phase3_identifiability_status.sh](../../work/02_analysis_code/gpu_acc/phase3_identifiability_status.sh) | 参数可辨识性/竞争解搜索（名称与接口推断，非运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`890578d12ac3` |
| [gpu_acc/phase3_status.sh](../../work/02_analysis_code/gpu_acc/phase3_status.sh) | 读取作业状态/进度（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`a3b07509d05e` |
| [gpu_acc/phase4_cluster.sh](../../work/02_analysis_code/gpu_acc/phase4_cluster.sh) | 集群setup/submit/status/result/cancel操作分发（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`d646e37cb144` |
| [gpu_acc/phase4_status.sh](../../work/02_analysis_code/gpu_acc/phase4_status.sh) | 读取作业状态/进度（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`4ca64196536a` |
| [gpu_acc/phase5_cluster.sh](../../work/02_analysis_code/gpu_acc/phase5_cluster.sh) | 集群setup/submit/status/result/cancel操作分发（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`b03259513956` |
| [gpu_acc/phase5_status.sh](../../work/02_analysis_code/gpu_acc/phase5_status.sh) | 读取作业状态/进度（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`5f53a4f8ea62` |
| [gpu_acc/phase6_cluster.sh](../../work/02_analysis_code/gpu_acc/phase6_cluster.sh) | 集群setup/submit/status/result/cancel操作分发（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`cf0b8c9bb3c5` |
| [gpu_acc/phase6_status.sh](../../work/02_analysis_code/gpu_acc/phase6_status.sh) | 读取作业状态/进度（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`851e9ae304a5` |
| [gpu_acc/run_band_sensitivity_gpu.sh](../../work/02_analysis_code/gpu_acc/run_band_sensitivity_gpu.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=tmm_band_jac; --output=band_sensitivity_slurm_%j.out; --error=band_sensitivity_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, *.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`3d63c9d13192` |
| [gpu_acc/run_phase1_gpu.sh](../../work/02_analysis_code/gpu_acc/run_phase1_gpu.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --job-name=v10_phase1_tmm; --output=phase1_slurm_%j.out; --error=phase1_slurm_%j.err；文件字面量：v10_gpu/cpu_reference/forward_reference.npz, v10_gpu/cpu_reference/cpu_benchmark.json, $RUN_DIR/machine_info.json, $RUN_DIR/phase1_benchmark.json, $RU（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`ec71f819c7c3` |
| [gpu_acc/run_phase2_gpu.sh](../../work/02_analysis_code/gpu_acc/run_phase2_gpu.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --job-name=v10_phase2_ils; --output=phase2_slurm_%j.out; --error=phase2_slurm_%j.err；文件字面量：$RUN_DIR/phase1_freeze_validation.json, $RUN_DIR/machine_info.json, $RUN_DIR/phase2_benchmark.json, $RUN_DIR/benchmark_console.json, $PROJECT_DIR/v10_（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`1d3d5a6db057` |
| [gpu_acc/run_phase3_gpu.sh](../../work/02_analysis_code/gpu_acc/run_phase3_gpu.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --job-name=v10_phase3_jac; --output=phase3_slurm_%j.out; --error=phase3_slurm_%j.err；文件字面量：$RUN_DIR/phase1_freeze_validation.json, $RUN_DIR/phase2_freeze_validation.json, $RUN_DIR/machine_info.json, $RUN_DIR/reference_validation.json, $RUN_D（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`397c1fda740d` |
| [gpu_acc/run_phase3_identifiability_gpu.sh](../../work/02_analysis_code/gpu_acc/run_phase3_identifiability_gpu.sh) | 参数可辨识性/竞争解搜索（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --job-name=v10_p3_ident; --output=phase3_identifiability_slurm_%j.out; --error=phase3_identifiability_slurm_%j.err；文件字面量：$RUN_DIR/phase1_freeze_validation.json, $RUN_DIR/phase2_freeze_validation.json, $RUN_DIR/phase3_freeze_validation.json, $RUN_DIR/machine_info.json, $R（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`879876111c99` |
| [gpu_acc/run_phase4_gpu.sh](../../work/02_analysis_code/gpu_acc/run_phase4_gpu.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --job-name=v10_phase4_one; --output=phase4_slurm_%j.out; --error=phase4_slurm_%j.err；文件字面量：$RUN_DIR/phase1_freeze_validation.json, $RUN_DIR/phase2_freeze_validation.json, $RUN_DIR/phase3_freeze_validation.json, $RUN_DIR/phase3_diagnostics_fr（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`a5e8c1623364` |
| [gpu_acc/run_phase5_gpu.sh](../../work/02_analysis_code/gpu_acc/run_phase5_gpu.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v10_phase5_10; --output=phase5_slurm_%j.out; --error=phase5_slurm_%j.err；文件字面量：$RUN_DIR/phase1_freeze_validation.json, $RUN_DIR/phase2_freeze_validation.json, $RUN_DIR/phase3_freeze_validation.json, $RUN_DIR/phase3_diagnostics_fr（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`01ba63227b18` |
| [gpu_acc/run_phase6_case_diagnostic.sh](../../work/02_analysis_code/gpu_acc/run_phase6_case_diagnostic.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v10_phase6_diag; --output=phase6_slurm_%j.out; --error=phase6_slurm_%j.err；文件字面量：$RUN_DIR/phase1_freeze_validation.json, $RUN_DIR/phase2_freeze_validation.json, $RUN_DIR/phase3_freeze_validation.json, $RUN_DIR/phase3_diagnostics_fr（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`c7ab88b9d899` |
| [gpu_acc/run_phase6_gpu.sh](../../work/02_analysis_code/gpu_acc/run_phase6_gpu.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v10_phase6_401; --output=phase6_slurm_%j.out; --error=phase6_slurm_%j.err；文件字面量：$RUN_DIR/phase1_freeze_validation.json, $RUN_DIR/phase2_freeze_validation.json, $RUN_DIR/phase3_freeze_validation.json, $RUN_DIR/phase3_diagnostics_fr（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`dd85dab9f5b6` |
| [gpu_acc/run_v10_wideband_220_generation.sh](../../work/02_analysis_code/gpu_acc/run_v10_wideband_220_generation.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v10_wideband_220; --output=v10_wideband_220_slurm_%j.out; --error=v10_wideband_220_slurm_%j.err；文件字面量：$RUN_DIR/wideband_220_path.json, static_spectrum_*.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`4a677da44ce1` |
| [gpu_acc/run_v10_wideband_generation.sh](../../work/02_analysis_code/gpu_acc/run_v10_wideband_generation.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v10_wideband_data; --output=v10_wideband_slurm_%j.out; --error=v10_wideband_slurm_%j.err；文件字面量：$RUN_DIR/wideband_paths.json, static_spectrum_*.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`ea74c682112b` |
| [gpu_acc/run_v11_220_580_gpu_global_401.sh](../../work/02_analysis_code/gpu_acc/run_v11_220_580_gpu_global_401.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v11_220_gpu401; --output=v11_220_gpu401_slurm_%j.out; --error=v11_220_gpu401_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, *.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`add0fef14d53` |
| [gpu_acc/run_v11_450_580_gpu_global_401.sh](../../work/02_analysis_code/gpu_acc/run_v11_450_580_gpu_global_401.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v11_450_gpu401; --output=v11_450_gpu401_slurm_%j.out; --error=v11_450_gpu401_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, *.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`eabcf8d30637` |
| [gpu_acc/run_v11_global_basin_gpu.sh](../../work/02_analysis_code/gpu_acc/run_v11_global_basin_gpu.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v11_global_basin; --output=v11_global_basin_slurm_%j.out; --error=v11_global_basin_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`97a5f7df4235` |
| [gpu_acc/run_v11_gpu_global_batch_benchmark.sh](../../work/02_analysis_code/gpu_acc/run_v11_gpu_global_batch_benchmark.sh) | 性能计时与实现对照（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=gpu_global_b48; --output=gpu_global_b48_slurm_%j.out; --error=gpu_global_b48_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`84ae1d38ea01` |
| [gpu_acc/run_v11_stage12_gpu.sh](../../work/02_analysis_code/gpu_acc/run_v11_stage12_gpu.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v11_stage12; --output=v11_stage12_slurm_%j.out; --error=v11_stage12_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`7bd32d410874` |
| [gpu_acc/run_v11_wideband_220_independent_de_gpu.sh](../../work/02_analysis_code/gpu_acc/run_v11_wideband_220_independent_de_gpu.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v11_220_de; --output=v11_220_de_slurm_%j.out; --error=v11_220_de_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, static_spectrum_*.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`4eabddf30ac7` |
| [gpu_acc/run_v11_wideband_401_gpu.sh](../../work/02_analysis_code/gpu_acc/run_v11_wideband_401_gpu.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v11_wide401; --output=v11_wide401_slurm_%j.out; --error=v11_wide401_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, $PROJECT_DIR/phase6_401npz_results_1496648.json, static_spectrum_*.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`d26ef1305225` |
| [gpu_acc/run_v11_wideband_gpu.sh](../../work/02_analysis_code/gpu_acc/run_v11_wideband_gpu.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v11_wideband; --output=v11_wideband_slurm_%j.out; --error=v11_wideband_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, $PROJECT_DIR/phase6_401npz_results_1496648.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`96d83b961cbe` |
| [gpu_acc/run_v12_220_580_gpu_global_401.sh](../../work/02_analysis_code/gpu_acc/run_v12_220_580_gpu_global_401.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v12_fixed401; --output=v12_fixed401_slurm_%j.out; --error=v12_fixed401_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, $INPUT_DIR/simulation_manifest.json, $INPUT_DIR/dataset_index.csv, static_spectrum_*.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`24db9bda1bb6` |
| [gpu_acc/run_v12_stackrt_450_580_gpu_global_401.sh](../../work/02_analysis_code/gpu_acc/run_v12_stackrt_450_580_gpu_global_401.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v12_srt401; --output=v12_srt401_slurm_%j.out; --error=v12_srt401_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, simulation_manifest.json, static_spectrum_*.npz, $INPUT_DIR/simulation_manifest.json, $INPUT_DIR/dataset_index.csv（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`ecb9c8aa9eff` |
| [gpu_acc/run_v12_stackrt_sigma0001_220_580_gpu_global_401.sh](../../work/02_analysis_code/gpu_acc/run_v12_stackrt_sigma0001_220_580_gpu_global_401.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v12_wide_a001; --output=v12_wide_a001_slurm_%j.out; --error=v12_wide_a001_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, simulation_manifest.json, static_spectrum_*.npz, dataset_index.csv, $INPUT_DIR/simulation_manifest.json, $INPUT_DIR/datase（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`5ecce89181df` |
| [gpu_acc/run_v12_stackrt_sigma0001_450_580_gpu_global_401.sh](../../work/02_analysis_code/gpu_acc/run_v12_stackrt_sigma0001_450_580_gpu_global_401.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v12_a001; --output=v12_a001_slurm_%j.out; --error=v12_a001_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, simulation_manifest.json, static_spectrum_*.npz, $RUN_DIR/dataset_audit/target_simulation_manifest.json, $RUN_DIR/dataset_（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`308591d98b15` |
| [gpu_acc/run_v13_map_nuisance.sh](../../work/02_analysis_code/gpu_acc/run_v13_map_nuisance.sh) | nuisance参数与退化分析（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v13_map; --output=v13_map_slurm_%j.out; --error=v13_map_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, static_spectrum_*_typical_*.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`1d3e1843fae2` |
| [gpu_acc/run_v13_multiframe.sh](../../work/02_analysis_code/gpu_acc/run_v13_multiframe.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v13_frames; --output=v13_frames_slurm_%j.out; --error=v13_frames_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, multiframe_g*.npz, multiframe_manifest.json, $INPUT_DIR/multiframe_manifest.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`68545993529b` |
| [gpu_acc/run_v14_stage1_band.sh](../../work/02_analysis_code/gpu_acc/run_v14_stage1_band.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_4090; --cpus-per-task=6; --time=01:00:00; --job-name=v14_band; --output=v14_band_slurm_%j.out; --error=v14_band_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, static_spectrum_*_typical_*.npz, multiframe_g*.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`5bd7127a4345` |
| [gpu_acc/run_v15_stage1_band.sh](../../work/02_analysis_code/gpu_acc/run_v15_stage1_band.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_4090; --cpus-per-task=6; --time=01:00:00; --job-name=v15_band; --output=v15_band_slurm_%j.out; --error=v15_band_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, static_spectrum_*_typical_*.npz, multiframe_g*.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`481ec9622fa1` |
| [gpu_acc/run_v15_stage3_band.sh](../../work/02_analysis_code/gpu_acc/run_v15_stage3_band.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_4090; --cpus-per-task=6; --time=02:00:00; --job-name=v15_stage3; --output=v15_stage3_slurm_%j.out; --error=v15_stage3_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, multiangle_*_typical_*.npz, multiframe_g*.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`8342b34148c0` |
| [gpu_acc/run_v16_stage1b_longwave_information.sh](../../work/02_analysis_code/gpu_acc/run_v16_stage1b_longwave_information.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_4090; --cpus-per-task=6; --time=00:20:00; --job-name=v16_s1b_info; --output=v16_s1b_info_slurm_%j.out; --error=v16_s1b_info_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, multiangle_*_typical_*.npz, multiframe_g*.npz, $INPUT_DIR/simulation_manifest.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`c287adfc44a3` |
| [gpu_acc/run_v16_stage1c_equal_bandwidth_information.sh](../../work/02_analysis_code/gpu_acc/run_v16_stage1c_equal_bandwidth_information.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_4090; --cpus-per-task=6; --time=00:20:00; --job-name=v16_s1c_equal_info; --output=v16_s1c_equal_info_slurm_%j.out; --error=v16_s1c_equal_info_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, multiangle_*_typical_*.npz, multiframe_g*.npz, $INPUT_DIR/simulation_manifest.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`e465b17fab85` |
| [gpu_acc/run_v16_stage1c_equal_bandwidth_v15_angles.sh](../../work/02_analysis_code/gpu_acc/run_v16_stage1c_equal_bandwidth_v15_angles.sh) | 角度/测角误差敏感性（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_4090; --cpus-per-task=6; --time=01:00:00; --job-name=v16_s1c_v15ang; --output=v16_s1c_v15ang_slurm_%j.out; --error=v16_s1c_v15ang_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, static_spectrum_*_typical_*.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`758aa2e874d9` |
| [gpu_acc/run_v16_stage3_200_600_user_pair.sh](../../work/02_analysis_code/gpu_acc/run_v16_stage3_200_600_user_pair.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_4090; --cpus-per-task=6; --time=02:00:00; --job-name=v16_200_600_pair; --output=v16_stage3_slurm_%j.out; --error=v16_stage3_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, multiangle_*_typical_*.npz, multiframe_g*.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`f12cb1c2025b` |
| [gpu_acc/run_v16_stage3_band.sh](../../work/02_analysis_code/gpu_acc/run_v16_stage3_band.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_4090; --cpus-per-task=6; --time=02:00:00; --job-name=v16_stage3; --output=v16_stage3_slurm_%j.out; --error=v16_stage3_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, multiangle_*_typical_*.npz, multiframe_g*.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`65db5e00a86c` |
| [gpu_acc/run_v17_combined_ablation.sh](../../work/02_analysis_code/gpu_acc/run_v17_combined_ablation.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_4090; --cpus-per-task=6; --time=01:30:00; --job-name=v17_ablation; --output=v17_ablation_slurm_%j.out; --error=v17_ablation_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, *__static_spectrum_combined_typical_r*.npz, multiframe_g*.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`524d2e7ecffc` |
| [gpu_acc/run_v17_combined_ablation_50pairs_increment.sh](../../work/02_analysis_code/gpu_acc/run_v17_combined_ablation_50pairs_increment.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_4090; --cpus-per-task=6; --time=01:30:00; --job-name=v17_ablation_r10_r49; --output=v17_ablation_50pairs_increment_slurm_%j.out; --error=v17_ablation_50pairs_increment_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, *__static_spectrum_combined_typical_r*.npz, multiframe_g*.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`5473c79a45d1` |
| [gpu_acc/run_v17_joint_calibration_angle_50pairs.sh](../../work/02_analysis_code/gpu_acc/run_v17_joint_calibration_angle_50pairs.sh) | 角度/测角误差敏感性（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_4090; --cpus-per-task=6; --time=01:30:00; --job-name=v17_cal_angle_joint; --output=v17_joint_calibration_angle_slurm_%j.out; --error=v17_joint_calibration_angle_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, *static_spectrum_combined_typical_r*.npz, multiframe_g*.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`2515268df9ff` |
| [gpu_acc/run_v18_combined_in_spec_50.sh](../../work/02_analysis_code/gpu_acc/run_v18_combined_in_spec_50.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_4090; --cpus-per-task=6; --time=01:00:00; --job-name=v18_in_spec_50; --output=v18_combined_in_spec_slurm_%j.out; --error=v18_combined_in_spec_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, static_spectrum_combined_in_spec_r*.npz, multiframe_manifest.json, multiframe_g*.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`eb4957f5976b` |
| [gpu_acc/run_v19_wavelength_nuisance.sh](../../work/02_analysis_code/gpu_acc/run_v19_wavelength_nuisance.sh) | 波长扰动/标定误差分析（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=6; --time=02:00:00; --job-name=v19_wave_nuisance; --output=v19_wavelength_nuisance_slurm_%j.out; --error=v19_wavelength_nuisance_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, static_spectrum_combined_in_spec_r*.npz, $RUN_DIR/local_gate.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`b7d49693f00b` |
| [gpu_acc/run_v20_independent_pool_marginalized.sh](../../work/02_analysis_code/gpu_acc/run_v20_independent_pool_marginalized.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --time=02:00:00; --job-name=v20_marg_pool; --output=v20_marginalized_slurm_%j.out; --error=v20_marginalized_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, static_spectrum_combined_in_spec_r*.npz, $RUN_DIR/local_gate.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`b45e524351b1` |
| [gpu_acc/run_v9_gpu.sh](../../work/02_analysis_code/gpu_acc/run_v9_gpu.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --job-name=v9_gpu_301; --output=v9_gpu_slurm_%j.out; --error=v9_gpu_slurm_%j.err；文件字面量：$RUN_DIR/machine_info.json, static_spectrum_*.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`143ca5179a8c` |
| [gpu_acc/setup_cluster_env.sh](../../work/02_analysis_code/gpu_acc/setup_cluster_env.sh) | 配置对应Python/CUDA环境（静态源码/接口归类，未新增运行认证） | 文件字面量：$SCRIPT_DIR/v10_gpu/cpu_reference/forward_reference.npz, $SCRIPT_DIR/v10_gpu/cpu_reference/cpu_benchmark.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`7391b2d2d1a1` |
| [gpu_acc/submit_phase1.sh](../../work/02_analysis_code/gpu_acc/submit_phase1.sh) | 提交对应版本/阶段的Slurm任务（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`896937616704` |
| [gpu_acc/submit_phase2.sh](../../work/02_analysis_code/gpu_acc/submit_phase2.sh) | 提交对应版本/阶段的Slurm任务（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`43ff2d1fb9c1` |
| [gpu_acc/submit_phase3.sh](../../work/02_analysis_code/gpu_acc/submit_phase3.sh) | 提交对应版本/阶段的Slurm任务（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`428672500f7e` |
| [gpu_acc/submit_phase3_identifiability.sh](../../work/02_analysis_code/gpu_acc/submit_phase3_identifiability.sh) | 参数可辨识性/竞争解搜索（名称与接口推断，非运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`cb38c6546ba1` |
| [gpu_acc/submit_phase4.sh](../../work/02_analysis_code/gpu_acc/submit_phase4.sh) | 提交对应版本/阶段的Slurm任务（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`45317568f7cf` |
| [gpu_acc/submit_phase5.sh](../../work/02_analysis_code/gpu_acc/submit_phase5.sh) | 提交对应版本/阶段的Slurm任务（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`2e3f44f6b4b5` |
| [gpu_acc/submit_phase6.sh](../../work/02_analysis_code/gpu_acc/submit_phase6.sh) | 提交对应版本/阶段的Slurm任务（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`726e6a68cc07` |
| [gpu_acc/submit_v15_eq99x_stage1_stage3.sh](../../work/02_analysis_code/gpu_acc/submit_v15_eq99x_stage1_stage3.sh) | 提交对应版本/阶段的Slurm任务（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；Shell/集群入口，非数值核；`8bd5f9f02438` |
### gpu_acc/v10_gpu

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [gpu_acc/v10_gpu/__init__.py](../../work/02_analysis_code/gpu_acc/v10_gpu/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：Phase 0/1 backends for the frozen V10 strict TMM. | 依赖：backend | 研究/工具源码；`12ae663bb2ee` |
| [gpu_acc/v10_gpu/backend/__init__.py](../../work/02_analysis_code/gpu_acc/v10_gpu/backend/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：CPU/CUDA strict-TMM backend implementations. | 依赖：base, cupy_backend, numpy_backend | 研究/工具源码；`96b90922788a` |
| [gpu_acc/v10_gpu/backend/base.py](../../work/02_analysis_code/gpu_acc/v10_gpu/backend/base.py) | 计算后端公共接口/抽象约定（静态源码/接口归类，未新增运行认证）<br>源码说明：Common Phase 1 strict-TMM forward interface. | 接口：BackendUnavailableError, ForwardBackend；依赖：__future__, abc, numpy, typing | 研究/工具源码；`1b9f19aaefd7` |
| [gpu_acc/v10_gpu/backend/cupy_backend.py](../../work/02_analysis_code/gpu_acc/v10_gpu/backend/cupy_backend.py) | 相应模块CuPy设备计算后端（静态源码/接口归类，未新增运行认证）<br>源码说明：CuPy float64/complex128 batched implementation of V10 strict TMM. | 接口：_import_cupy, CupyStrictTMMBackend；依赖：__future__, base, numpy, typing, v10_source | 研究/工具源码；`733cf9240efd` |
| [gpu_acc/v10_gpu/backend/numpy_backend.py](../../work/02_analysis_code/gpu_acc/v10_gpu/backend/numpy_backend.py) | 相应模块NumPy CPU参照后端（静态源码/接口归类，未新增运行认证）<br>源码说明：Frozen NumPy adapter around the unchanged formal V10 strict forward. | 接口：NumpyStrictTMMBackend；依赖：__future__, base, numpy, typing, v10_source | 研究/工具源码；`e071d24a28e4` |
| [gpu_acc/v10_gpu/backend/v10_source.py](../../work/02_analysis_code/gpu_acc/v10_gpu/backend/v10_source.py) | 历史CPU源模型封装/冻结依赖适配（静态源码/接口归类，未新增运行认证）<br>源码说明：Load the unchanged formal V10 module and record its provenance. | 接口：source_path, source_sha256, load_v10_module；依赖：__future__, functools, hashlib, importlib, pathlib, sys, types | 研究/工具源码；`eb6da7ef29f6` |
| [gpu_acc/v10_gpu/band_correlation_analysis.py](../../work/02_analysis_code/gpu_acc/v10_gpu/band_correlation_analysis.py) | 波段/参数相关性分析（静态源码/接口归类，未新增运行认证）<br>源码说明：Post-process the frozen dual-band Jacobian sensitivity result. This module reads ''band_sensitivity.json'' only. It does not evaluate the forward model, change finite-difference steps, or run an optimizer. | 接口：_load, _nonzero_angle_cases, _correlation_aggregate, _phase_compensation_um_per_deg, _compensation_rows, _annotated_heatmap, _plot_correlations, _plot_decorrelation, _plot_compensation, _write_correlation_csv …；CLI：--input, --output-dir；依赖：__future__, argparse, csv, json, math, matplotlib, numpy, pathlib, typing；文件字面量：figure6_median_parameter_correlation_heatmaps.png, figure7_wideband_decorrelation_heatmap.png, figure8_air_angle_compensation_source.png, parameter_co（完整I/O见源码） | 研究/工具源码；`9b15018b53f9` |
| [gpu_acc/v10_gpu/band_sensitivity.py](../../work/02_analysis_code/gpu_acc/v10_gpu/band_sensitivity.py) | 参数或波段灵敏度分析（静态源码/接口归类，未新增运行认证）<br>源码说明：Matched-parameter GPU Jacobian sensitivity comparison for two wavelength bands. This is a diagnostic-only runner. It evaluates the frozen strict reported response R(lambda), including the formal spectrometer response and ILS, with | 接口：_sha256, _finite, _stats, _svd_diagnostics, _case_metrics, _load_truth_grid, _load_band, _closure, _band_aggregate, _representative_index …；CLI：--dataset-220, --dataset-450, --output-dir, --machine；依赖：__future__, argparse, backend, csv, datetime, hashlib, identifiability, jacobian, json, numpy, optimizer_contract, pathlib, spectr；文件字面量：static_spectrum_*.npz, figure1_jacobian_columns_vs_wavelength.png, figure2_correlation_matrices.png, figure3_column_sensitivity_comparison.png, figure（完整I/O见源码） | 研究/工具源码；`dc9e85e3edf4` |
| [gpu_acc/v10_gpu/benchmark_forward.py](../../work/02_analysis_code/gpu_acc/v10_gpu/benchmark_forward.py) | 性能计时与实现对照（名称与接口推断，非运行认证）<br>源码说明：Independent Phase 1 strict-TMM benchmark for B=1,7,13,32,64. | 接口：timed_min, make_parameter_bank, benchmark_backend, compare_backends, parse_args, main；CLI：--backend, --device-id, --warmup, --repeat, --seed, --batch-sizes, --reference, --output；依赖：__future__, argparse, backend, datetime, json, numpy, pathlib, platform, reference, sys, time, typing；文件字面量：forward_reference.npz, cpu_benchmark.json（完整I/O见源码） | 研究/工具源码；`2fbed5029dfb` |
| [gpu_acc/v10_gpu/benchmark_jacobian.py](../../work/02_analysis_code/gpu_acc/v10_gpu/benchmark_jacobian.py) | 性能计时与实现对照（名称与接口推断，非运行认证）<br>源码说明：Phase 3 formal CPU versus one-call B=13 GPU Jacobian benchmark. | 接口：timed_gpu, main；CLI：--reference, --gpu-repeat, --output；依赖：__future__, argparse, backend, datetime, jacobian, json, numpy, pathlib, reference, spectrometer, time；文件字面量：jacobian_reference.npz（完整I/O见源码） | 研究/工具源码；`22bc6112e328` |
| [gpu_acc/v10_gpu/benchmark_spectrometer.py](../../work/02_analysis_code/gpu_acc/v10_gpu/benchmark_spectrometer.py) | 性能计时与实现对照（名称与接口推断，非运行认证）<br>源码说明：Independent Phase 2 CPU/CuPy strict spectrometer benchmark. | 接口：timed_min_sync, benchmark_backend, compare_backends, parse_args, main；CLI：--backend, --batch-sizes, --warmup, --repeat, --seed, --reference, --output；依赖：__future__, argparse, backend, datetime, json, numpy, pathlib, reference, spectrometer, time, typing；文件字面量：spectrometer_reference.npz, cpu_benchmark.json（完整I/O见源码） | 研究/工具源码；`3dd8a10b3d3e` |
| [gpu_acc/v10_gpu/cluster_machine_info.py](../../work/02_analysis_code/gpu_acc/v10_gpu/cluster_machine_info.py) | 记录集群硬件/软件执行环境（静态源码/接口归类，未新增运行认证）<br>源码说明：Record allocated-GPU and Python runtime metadata on a Slurm compute node. | 接口：cuda_version, command_output, collect, main；CLI：--output；依赖：__future__, argparse, cupy, datetime, json, numpy, os, pathlib, platform, scipy, socket, subprocess, sys | 研究/工具源码；`48951576123e` |
| [gpu_acc/v10_gpu/cluster_report.py](../../work/02_analysis_code/gpu_acc/v10_gpu/cluster_report.py) | 读取保存产物并汇总阶段报告（静态源码/接口归类，未新增运行认证）<br>源码说明：Merge Phase 1 machine, benchmark and CPU-baseline JSON into final reports. | 接口：load_json, rows_by_batch, build_report, markdown, parse_args, main；CLI：--machine, --benchmark, --baseline, --output-json, --output-md；依赖：__future__, argparse, datetime, json, pathlib | 研究/工具源码；`8675c6a33a04` |
| [gpu_acc/v10_gpu/global_search.py](../../work/02_analysis_code/gpu_acc/v10_gpu/global_search.py) | 全局候选搜索与筛选（静态源码/接口归类，未新增运行认证）<br>源码说明：GPU population-batched full-ILS objective for SciPy differential_evolution. | 接口：robust_objective_batch_device, GpuFullIlsPopulationObjective；依赖：__future__, backend, collections, numpy, time, typing | 研究/工具源码；`52fef1c30a5c` |
| [gpu_acc/v10_gpu/identifiability.py](../../work/02_analysis_code/gpu_acc/v10_gpu/identifiability.py) | 参数可辨识性/竞争解搜索（名称与接口推断，非运行认证）<br>源码说明：Pure NumPy diagnostics for Phase 3 Jacobian identifiability. All identifiability quantities are computed from the formal CPU Jacobian. The GPU Jacobian is used only for numerical-consistency metrics. | 接口：finite_or_none, normalized_column_correlation, correlation_as_json, analyze_case, angle_norm_power_law, sha256_file；依赖：__future__, hashlib, jacobian, numpy, pathlib | 研究/工具源码；`eafed2ed93fe` |
| [gpu_acc/v10_gpu/identifiability_plot.py](../../work/02_analysis_code/gpu_acc/v10_gpu/identifiability_plot.py) | 已有结果可视化/统计图生成（名称与接口推断，非运行认证）<br>源码说明：Render the five requested Phase 3 identifiability figures. | 接口：_series, _finish, render_identifiability_figures；依赖：__future__, jacobian, matplotlib, numpy, pathlib；文件字面量：figure1_angle_norm_vs_abs_angle.png, figure2_angle_relative_error_vs_abs_angle.png, figure3_air_angle_correlation_vs_abs_angle.png, figure4_condition_（完整I/O见源码） | 研究/工具源码；`92f46ccd5302` |
| [gpu_acc/v10_gpu/jacobian/__init__.py](../../work/02_analysis_code/gpu_acc/v10_gpu/jacobian/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：Phase 3 bounded center-difference GPU batch Jacobian. | 依赖：batched, contract, cpu_oracle | 研究/工具源码；`6a24a22fc1f1` |
| [gpu_acc/v10_gpu/jacobian/batched.py](../../work/02_analysis_code/gpu_acc/v10_gpu/jacobian/batched.py) | Jacobian批量计算、CPU参照、合同或误差指标（静态源码/接口归类，未新增运行认证）<br>源码说明：One-call B=13 GPU batch center-difference Jacobian. | 接口：JacobianEvaluation, BatchedCenterDifferenceJacobian；依赖：__future__, contract, dataclasses, numpy, typing | 研究/工具源码；`1f155300a1e2` |
| [gpu_acc/v10_gpu/jacobian/contract.py](../../work/02_analysis_code/gpu_acc/v10_gpu/jacobian/contract.py) | Jacobian批量计算、CPU参照、合同或误差指标（静态源码/接口归类，未新增运行认证）<br>源码说明：Frozen six-parameter bounded center-difference perturbation contract. | 接口：CenterDifferenceBatch, build_center_difference_batch；依赖：__future__, backend, dataclasses, numpy | 研究/工具源码；`645ae29ddc13` |
| [gpu_acc/v10_gpu/jacobian/cpu_oracle.py](../../work/02_analysis_code/gpu_acc/v10_gpu/jacobian/cpu_oracle.py) | Jacobian批量计算、CPU参照、合同或误差指标（静态源码/接口归类，未新增运行认证）<br>源码说明：Direct adapter to the existing formal V10 CPU center difference. | 接口：formal_cpu_jacobian；依赖：__future__, backend, numpy | 研究/工具源码；`1db370565493` |
| [gpu_acc/v10_gpu/jacobian/metrics.py](../../work/02_analysis_code/gpu_acc/v10_gpu/jacobian/metrics.py) | Jacobian批量计算、CPU参照、合同或误差指标（静态源码/接口归类，未新增运行认证）<br>源码说明：Column-wise Jacobian closure metrics, including zero-derivative handling. | 接口：column_metrics, aggregate_case_metrics；依赖：__future__, contract, numpy | 研究/工具源码；`b994da360a52` |
| [gpu_acc/v10_gpu/optimizer_contract.py](../../work/02_analysis_code/gpu_acc/v10_gpu/optimizer_contract.py) | 计算数组/优化器/仪器接口合同与一致性约定（静态源码/接口归类，未新增运行认证）<br>源码说明：Frozen adapter for the formal V10 local optimizer coordinates. The formal source optimizes solver variables in [0, 1]^6 with x_scale=1.0. The first five physical parameters use a linear bounds mapping. Angle uses the formal square | 接口：EffectiveScales, bounds_and_span, physical_to_solver, solver_to_physical, effective_physical_scales, solver_jacobian_from_physical；依赖：__future__, backend, dataclasses, jacobian, numpy | 研究/工具源码；`a9167f36d432` |
| [gpu_acc/v10_gpu/phase2_reference.py](../../work/02_analysis_code/gpu_acc/v10_gpu/phase2_reference.py) | 生成/检查CPU或基准参照产物（静态源码/接口归类，未新增运行认证）<br>源码说明：Generate the frozen CPU reference for Phase 2 strict spectrometer response. | 接口：load_contract_input, generate_reference, parse_args, main；CLI：--input-npz, --output, --manifest；依赖：__future__, argparse, backend, datetime, json, numpy, pathlib, platform, reference, spectrometer, sys；文件字面量：spectrometer_reference.npz, reference_manifest.json（完整I/O见源码） | 研究/工具源码；`4a45d6bbd87f` |
| [gpu_acc/v10_gpu/phase2_report.py](../../work/02_analysis_code/gpu_acc/v10_gpu/phase2_report.py) | 读取保存产物并汇总阶段报告（静态源码/接口归类，未新增运行认证）<br>源码说明：Build Phase 2 strict spectrometer-response machine and Markdown reports. | 接口：load_json, rows_by_batch, build_report, markdown, main；CLI：--machine, --benchmark, --baseline, --output-json, --output-md；依赖：__future__, argparse, datetime, json, pathlib | 研究/工具源码；`aac57568a1c1` |
| [gpu_acc/v10_gpu/phase3_identifiability.py](../../work/02_analysis_code/gpu_acc/v10_gpu/phase3_identifiability.py) | 参数可辨识性/竞争解搜索（名称与接口推断，非运行认证）<br>源码说明：Run Phase 3 identifiability diagnostics without changing numerical contracts. | 接口：_fmt, _finite, _evaluate_cases, _classify, _write_summary, main；CLI：--reference, --output-dir, --machine；依赖：__future__, argparse, backend, datetime, identifiability, identifiability_plot, jacobian, json, numpy, pathlib, spectrometer, time；文件字面量：jacobian_reference.npz, phase3_identifiability_jacobians.npz, phase3_identifiability.json（完整I/O见源码） | 研究/工具源码；`d865b61be1e3` |
| [gpu_acc/v10_gpu/phase3_reference.py](../../work/02_analysis_code/gpu_acc/v10_gpu/phase3_reference.py) | 生成/检查CPU或基准参照产物（静态源码/接口归类，未新增运行认证）<br>源码说明：Generate at least 20 formal CPU center-difference Jacobian references. | 接口：validation_parameters, generate, main；CLI：--phase2-reference, --output, --manifest；依赖：__future__, argparse, backend, datetime, jacobian, json, numpy, pathlib, platform, reference, spectrometer, sys, time；文件字面量：spectrometer_reference.npz, jacobian_reference.npz, reference_manifest.json（完整I/O见源码） | 研究/工具源码；`e5ceb5fcb532` |
| [gpu_acc/v10_gpu/phase3_report.py](../../work/02_analysis_code/gpu_acc/v10_gpu/phase3_report.py) | 读取保存产物并汇总阶段报告（静态源码/接口归类，未新增运行认证）<br>源码说明：Build Phase 3 Jacobian machine-readable and Markdown reports. | 接口：load, build, markdown, main；CLI：--machine, --benchmark, --output-json, --output-md；依赖：__future__, argparse, datetime, json, pathlib | 研究/工具源码；`6afb18805042` |
| [gpu_acc/v10_gpu/phase4_optimizer.py](../../work/02_analysis_code/gpu_acc/v10_gpu/phase4_optimizer.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Phase 4 single-NPZ CPU/GPU strict local least-squares integration. | 接口：json_default, sha256_file, robust_cost, TimedResidual, TimedGpuJacobian, trajectory_callback, run_local, boundary_hits, rank_diagnostics, truth_errors …；CLI：--input, --output-dir, --machine；依赖：__future__, argparse, backend, dataclasses, datetime, hashlib, inspect, jacobian, json, numpy, optimizer_contract, pathlib, scipy,；文件字面量：static_spectrum_clean_r0000_seed20260825.npz, phase4_trace_arrays.npz, phase4_result.json（完整I/O见源码） | 研究/工具源码；`346da46e115a` |
| [gpu_acc/v10_gpu/phase4_report_audit.py](../../work/02_analysis_code/gpu_acc/v10_gpu/phase4_report_audit.py) | 交付文件/来源/结果完整性审计（名称与接口推断，非运行认证）<br>源码说明：Audit a completed Phase 4 report without changing numerical results. | 接口：rel_delta, build_audit, main；CLI：--result, --summary, --identifiability；依赖：__future__, argparse, json, numpy, pathlib | 研究/工具源码；`2d3a3b421fdb` |
| [gpu_acc/v10_gpu/phase5_cache.py](../../work/02_analysis_code/gpu_acc/v10_gpu/phase5_cache.py) | 预计算量/阶段结果缓存管理（静态源码/接口归类，未新增运行认证）<br>源码说明：Exact-key B=13 residual/Jacobian cache for Phase 5. | 接口：CachedEvaluation, ExactBatchResidualJacobianCache；依赖：__future__, dataclasses, jacobian, numpy, optimizer_contract, time | 研究/工具源码；`a9bc06d68fcb` |
| [gpu_acc/v10_gpu/phase5_runner.py](../../work/02_analysis_code/gpu_acc/v10_gpu/phase5_runner.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Phase 5 formal V10 GPU local-fit integration for deterministic first 10 NPZ files. | 接口：sha256_file, json_default, backend_source_hash, resident_array_identity, exact_backend_contract, select_first_valid, GpuLeastSquaresAdapter, patched_formal_least_squares, matching_adapter_record, rank_diagnostic …；CLI：--input-dir, --output-dir, --machine, --pattern, --backend, --allow-cpu-fallback, --count, --global-forward-model, --global-popsize, --global-maxiter, --multistarts, --max-nfev, --random-see；依赖：__future__, argparse, backend, contextlib, csv, dataclasses, datetime, hashlib, jacobian, json, numpy, optimizer_contract, os, pat；文件字面量：phase5_10npz_results.json, p | 研究/工具源码；`c2ee5a018e83` |
| [gpu_acc/v10_gpu/phase6_case_diagnostic.py](../../work/02_analysis_code/gpu_acc/v10_gpu/phase6_case_diagnostic.py) | 困难算例/执行或数值诊断（静态源码/接口归类，未新增运行认证）<br>源码说明：Targeted Phase 6 audit for one formal V10 NPZ; no model or optimizer changes. | 接口：clean, attempt_summary, main；CLI：--input, --output, --seed；依赖：__future__, argparse, backend, dataclasses, json, numpy, pathlib, phase5_cache, phase5_runner, spectrometer, time | 研究/工具源码；`3debb784eb4a` |
| [gpu_acc/v10_gpu/phase6_full_runner.py](../../work/02_analysis_code/gpu_acc/v10_gpu/phase6_full_runner.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Phase 6 full-dataset execution of the frozen Phase 5 GPU local-fit integration. | 接口：sha256_file, json_default, backend_source_hash, resident_array_identity, exact_backend_contract, select_first_valid, GpuLeastSquaresAdapter, patched_formal_least_squares, matching_adapter_record, rank_diagnostic …；CLI：--input-dir, --output-dir, --machine, --pattern, --backend, --allow-cpu-fallback, --count, --global-forward-model, --global-popsize, --global-maxiter, --multistarts, --max-nfev, --random-see；依赖：__future__, argparse, backend, contextlib, csv, dataclasses, datetime, hashlib, jacobian, json, numpy, optimizer_contract, os, pat；文件字面量：phase6_401npz_results.json,  | 研究/工具源码；`97f9779cb25a` |
| [gpu_acc/v10_gpu/reference.py](../../work/02_analysis_code/gpu_acc/v10_gpu/reference.py) | 生成/检查CPU或基准参照产物（静态源码/接口归类，未新增运行认证）<br>源码说明：Generate a deterministic Phase 0 CPU strict-TMM reference. | 接口：sha256_file, array_sha256, deterministic_parameters, default_input_npz, internal_grid_from_npz, generate_reference, parse_args, main；CLI：--input-npz, --output, --manifest；依赖：__future__, argparse, backend, datetime, hashlib, json, numpy, pathlib, platform, sys；文件字面量：static_spectrum_clean_r0000_seed20260825.npz, forward_reference.npz, reference_manifest.json（完整I/O见源码） | 研究/工具源码；`c629137b2df4` |
| [gpu_acc/v10_gpu/scaled_identifiability.py](../../work/02_analysis_code/gpu_acc/v10_gpu/scaled_identifiability.py) | 参数可辨识性/竞争解搜索（名称与接口推断，非运行认证）<br>源码说明：Append formal-optimizer scaled Jacobian diagnostics to Phase 3 outputs. | 接口：finite, scaled_metrics, append_summary, main；CLI：--json, --summary, --archive；依赖：__future__, argparse, datetime, jacobian, json, numpy, optimizer_contract, pathlib | 研究/工具源码；`e030ef7093c2` |
| [gpu_acc/v10_gpu/spectrometer/__init__.py](../../work/02_analysis_code/gpu_acc/v10_gpu/spectrometer/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：Phase 2 strict spectrometer-response backends. | 依赖：base, cupy_backend, numpy_backend | 研究/工具源码；`47b83c5b55a8` |
| [gpu_acc/v10_gpu/spectrometer/base.py](../../work/02_analysis_code/gpu_acc/v10_gpu/spectrometer/base.py) | 仪器响应公共接口/约定（静态源码/接口归类，未新增运行认证）<br>源码说明：Backend-neutral Phase 2 strict spectrometer-response interface. | 接口：SpectrometerResponseBackend；依赖：__future__, abc, backend, numpy, typing | 研究/工具源码；`9efcff5440da` |
| [gpu_acc/v10_gpu/spectrometer/contract.py](../../work/02_analysis_code/gpu_acc/v10_gpu/spectrometer/contract.py) | 计算数组/优化器/仪器接口合同与一致性约定（静态源码/接口归类，未新增运行认证）<br>源码说明：Frozen V10 nominal spectrometer-response contract. | 接口：SpectrometerContract, build_contract；依赖：__future__, dataclasses, numpy, typing | 研究/工具源码；`9d4b1dbd797d` |
| [gpu_acc/v10_gpu/spectrometer/cupy_backend.py](../../work/02_analysis_code/gpu_acc/v10_gpu/spectrometer/cupy_backend.py) | 相应模块CuPy设备计算后端（静态源码/接口归类，未新增运行认证）<br>源码说明：CuPy V10 strict TMM plus nominal spectrometer response. | 接口：CupyStrictSpectrometerBackend；依赖：__future__, backend, base, contract, numpy, typing | 研究/工具源码；`0b4eb8225bae` |
| [gpu_acc/v10_gpu/spectrometer/numpy_backend.py](../../work/02_analysis_code/gpu_acc/v10_gpu/spectrometer/numpy_backend.py) | 相应模块NumPy CPU参照后端（静态源码/接口归类，未新增运行认证）<br>源码说明：Frozen NumPy V10 strict spectrometer-response backend. | 接口：NumpyStrictSpectrometerBackend；依赖：__future__, backend, base, numpy, typing | 研究/工具源码；`957a342eff5c` |
| [gpu_acc/v10_gpu/tests/__init__.py](../../work/02_analysis_code/gpu_acc/v10_gpu/tests/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`e3b0c44298fc` |
| [gpu_acc/v10_gpu/tests/test_optimizer_contract.py](../../work/02_analysis_code/gpu_acc/v10_gpu/tests/test_optimizer_contract.py) | 计算数组/优化器/仪器接口合同与一致性约定（静态源码/接口归类，未新增运行认证）<br>源码说明：Tests for the formal V10 optimizer-coordinate adapter. | 接口：OptimizerContractTests；依赖：__future__, numpy, unittest, v10_gpu | 研究/工具源码；`92f1b9c8f982` |
| [gpu_acc/v10_gpu/tests/test_phase1.py](../../work/02_analysis_code/gpu_acc/v10_gpu/tests/test_phase1.py) | 对应模块/阶段/网页端测试入口（静态源码/接口归类，未新增运行认证）<br>源码说明：Regression tests for the Phase 0/1 strict-TMM contract. | 接口：Phase1BackendTests, ClusterReportTests；依赖：__future__, numpy, unittest, v10_gpu；文件字面量：reference.npz（完整I/O见源码） | 研究/工具源码；`ee481c0470b1` |
| [gpu_acc/v10_gpu/tests/test_phase2.py](../../work/02_analysis_code/gpu_acc/v10_gpu/tests/test_phase2.py) | 对应模块/阶段/网页端测试入口（静态源码/接口归类，未新增运行认证）<br>源码说明：Regression tests for the isolated Phase 2 spectrometer contract. | 接口：Phase2BackendTests；依赖：__future__, numpy, unittest, v10_gpu | 研究/工具源码；`130c0345fe82` |
| [gpu_acc/v10_gpu/tests/test_phase3.py](../../work/02_analysis_code/gpu_acc/v10_gpu/tests/test_phase3.py) | 对应模块/阶段/网页端测试入口（静态源码/接口归类，未新增运行认证）<br>源码说明：Regression tests for Phase 3 B=13 center differences. | 接口：LinearBackend, Phase3Tests；依赖：__future__, numpy, unittest, v10_gpu | 研究/工具源码；`c1d27b900472` |
| [gpu_acc/v10_gpu/tests/test_phase3_identifiability.py](../../work/02_analysis_code/gpu_acc/v10_gpu/tests/test_phase3_identifiability.py) | 参数可辨识性/竞争解搜索（名称与接口推断，非运行认证）<br>源码说明：Tests for the read-only Phase 3 identifiability diagnostics. | 接口：IdentifiabilityTests；依赖：__future__, numpy, unittest, v10_gpu | 研究/工具源码；`db3e6d85e699` |
| [gpu_acc/v10_gpu/tests/test_phase4.py](../../work/02_analysis_code/gpu_acc/v10_gpu/tests/test_phase4.py) | 对应模块/阶段/网页端测试入口（静态源码/接口归类，未新增运行认证）<br>源码说明：Tests for Phase 4 optimizer wiring without CUDA. | 接口：LinearPhysicalBackend, Phase4WiringTests；依赖：__future__, numpy, types, unittest, v10_gpu | 研究/工具源码；`262028fba361` |
| [gpu_acc/v10_gpu/tests/test_phase4_audit.py](../../work/02_analysis_code/gpu_acc/v10_gpu/tests/test_phase4_audit.py) | 交付文件/来源/结果完整性审计（名称与接口推断，非运行认证） | 接口：Phase4AuditTests；依赖：__future__, json, pathlib, unittest, v10_gpu；文件字面量：cluster_runs/1482539/phase4_result.json, cluster_runs/1482351/phase3_identifiability.json（完整I/O见源码） | 研究/工具源码；`d2421a9623cc` |
| [gpu_acc/v10_gpu/tests/test_phase5.py](../../work/02_analysis_code/gpu_acc/v10_gpu/tests/test_phase5.py) | 对应模块/阶段/网页端测试入口（静态源码/接口归类，未新增运行认证） | 接口：LinearBatchBackend, Phase5CacheTests；依赖：__future__, numpy, types, unittest, v10_gpu | 研究/工具源码；`c6467f62d6bd` |
| [gpu_acc/v10_gpu/tests/test_phase6_full.py](../../work/02_analysis_code/gpu_acc/v10_gpu/tests/test_phase6_full.py) | 对应模块/阶段/网页端测试入口（静态源码/接口归类，未新增运行认证） | 接口：workspace_output, Phase6FullRunnerTests；依赖：contextlib, json, pathlib, unittest, uuid, v10_gpu；文件字面量：phase6_401npz_results.json, phase6_401npz_table.csv, case.npz（完整I/O见源码） | 研究/工具源码；`26b952d4b164` |
| [gpu_acc/v10_gpu/validate_phase2_reference.py](../../work/02_analysis_code/gpu_acc/v10_gpu/validate_phase2_reference.py) | 生成/检查CPU或基准参照产物（静态源码/接口归类，未新增运行认证）<br>源码说明：Validate hashes and replay the frozen Phase 2 NumPy response. | 接口：parse_args, main；CLI：--reference, --manifest；依赖：__future__, argparse, backend, json, numpy, pathlib, reference, spectrometer；文件字面量：spectrometer_reference.npz, reference_manifest.json（完整I/O见源码） | 研究/工具源码；`de1c271b9313` |
| [gpu_acc/v10_gpu/validate_phase3_reference.py](../../work/02_analysis_code/gpu_acc/v10_gpu/validate_phase3_reference.py) | 生成/检查CPU或基准参照产物（静态源码/接口归类，未新增运行认证）<br>源码说明：Validate the frozen Phase 3 CPU Jacobian artifact and hashes. | 接口：main；CLI：--reference, --manifest；依赖：__future__, argparse, backend, json, numpy, pathlib, reference；文件字面量：jacobian_reference.npz, reference_manifest.json, spectrometer_reference.npz（完整I/O见源码） | 研究/工具源码；`1620c289f82b` |
| [gpu_acc/v10_gpu/validate_reference.py](../../work/02_analysis_code/gpu_acc/v10_gpu/validate_reference.py) | 生成/检查CPU或基准参照产物（静态源码/接口归类，未新增运行认证）<br>源码说明：Validate reference hashes and replay the frozen NumPy backend. | 接口：array_sha256, parse_args, main；CLI：--reference, --manifest；依赖：__future__, argparse, backend, hashlib, json, numpy, pathlib；文件字面量：forward_reference.npz, reference_manifest.json（完整I/O见源码） | 研究/工具源码；`5c05a1c9a654` |
| [gpu_acc/v10_gpu/verify_phase1_freeze.py](../../work/02_analysis_code/gpu_acc/v10_gpu/verify_phase1_freeze.py) | 源依赖/哈希冻结检查（名称与接口推断，非运行认证）<br>源码说明：Verify that the formally passed Phase 1 baseline has not drifted. | 接口：sha256_file, main；依赖：__future__, hashlib, json, pathlib；文件字面量：PHASE1_FREEZE_MANIFEST.json（完整I/O见源码） | 研究/工具源码；`b74458e995f6` |
| [gpu_acc/v10_gpu/verify_phase2_freeze.py](../../work/02_analysis_code/gpu_acc/v10_gpu/verify_phase2_freeze.py) | 源依赖/哈希冻结检查（名称与接口推断，非运行认证）<br>源码说明：Verify that the formally passed Phase 2 baseline has not drifted. | 接口：sha256_file, main；依赖：__future__, hashlib, json, pathlib；文件字面量：PHASE2_FREEZE_MANIFEST.json, PHASE1_FREEZE_MANIFEST.json（完整I/O见源码） | 研究/工具源码；`39a04f2ece9e` |
| [gpu_acc/v10_gpu/verify_phase3_diagnostics_freeze.py](../../work/02_analysis_code/gpu_acc/v10_gpu/verify_phase3_diagnostics_freeze.py) | 源依赖/哈希冻结检查（名称与接口推断，非运行认证）<br>源码说明：Verify frozen Phase 3 identifiability and scaled diagnostics. | 接口：sha256_file, main；依赖：__future__, backend, hashlib, json, pathlib；文件字面量：PHASE3_DIAGNOSTICS_FREEZE_MANIFEST.json, PHASE3_FREEZE_MANIFEST.json（完整I/O见源码） | 研究/工具源码；`b6f27b1f7112` |
| [gpu_acc/v10_gpu/verify_phase3_freeze.py](../../work/02_analysis_code/gpu_acc/v10_gpu/verify_phase3_freeze.py) | 源依赖/哈希冻结检查（名称与接口推断，非运行认证）<br>源码说明：Verify that the formally passed Phase 3 baseline has not drifted. | 接口：sha256_file, main；依赖：__future__, backend, hashlib, json, pathlib；文件字面量：PHASE3_FREEZE_MANIFEST.json, PHASE2_FREEZE_MANIFEST.json（完整I/O见源码） | 研究/工具源码；`1740566c1d7b` |
| [gpu_acc/v10_gpu/verify_phase5_freeze.py](../../work/02_analysis_code/gpu_acc/v10_gpu/verify_phase5_freeze.py) | 源依赖/哈希冻结检查（名称与接口推断，非运行认证）<br>源码说明：Verify the frozen Phase 5 implementation and deterministic 10-NPZ result. | 接口：digest, main；依赖：__future__, hashlib, json, pathlib；文件字面量：PHASE5_FREEZE_MANIFEST.json（完整I/O见源码） | 研究/工具源码；`1d7350db5af2` |
### gpu_acc/v11_optimizer

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [gpu_acc/v11_optimizer/__init__.py](../../work/02_analysis_code/gpu_acc/v11_optimizer/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：V11 optimizer experiments built on the frozen V10 physical model. | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`245b53afe23a` |
| [gpu_acc/v11_optimizer/global_basin_runner.py](../../work/02_analysis_code/gpu_acc/v11_optimizer/global_basin_runner.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：V11 full_ils versus fast_no_ils global-basin diagnostic with q local fitting. | 接口：QLeastSquaresAdapter, patched, select_paths, run_mode, write_summary, main；CLI：--input-dir, --output-dir, --machine；依赖：__future__, argparse, contextlib, csv, datetime, json, numpy, pathlib, q_cache, ranking, scipy, stage12_runner, time, v10_gpu；文件字面量：static_spectrum_*.npz, v11_global_basin.json, v11_global_basin_table.csv（完整I/O见源码） | 研究/工具源码；`1fac6896e3f3` |
| [gpu_acc/v11_optimizer/gpu_global_batch_benchmark.py](../../work/02_analysis_code/gpu_acc/v11_optimizer/gpu_global_batch_benchmark.py) | 性能计时与实现对照（名称与接口推断，非运行认证）<br>源码说明：One-clean-case GPU batched full-ILS differential-evolution benchmark. | 接口：de_kwargs, cpu_global, gpu_global, local_fit, semantics, summary, main；CLI：--input, --output-dir, --machine, --max-chunk-size；依赖：__future__, argparse, dataclasses, datetime, json, numpy, pathlib, q_cache, ranking, scipy, stage12_runner, time, v10_gpu；文件字面量：gpu_global_batch_benchmark.json（完整I/O见源码） | 研究/工具源码；`c2812103ae5f` |
| [gpu_acc/v11_optimizer/q_cache.py](../../work/02_analysis_code/gpu_acc/v11_optimizer/q_cache.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Exact B=13 cache in dimensionless q=theta^2 solver coordinates. | 接口：solver_to_physical_q, physical_to_solver_q, build_q_batch, QEvaluation, ExactQBatchCache；依赖：__future__, dataclasses, numpy, time, v10_gpu | 研究/工具源码；`a39b5d06f3f4` |
| [gpu_acc/v11_optimizer/ranking.py](../../work/02_analysis_code/gpu_acc/v11_optimizer/ranking.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Numerically valid candidate ranking independent of SciPy termination flags. | 接口：robust_cost, boundary_hits, enrich_attempt, select_candidate；依赖：__future__, math, numpy, typing, v10_gpu | 研究/工具源码；`54dc57b7da23` |
| [gpu_acc/v11_optimizer/stage12_runner.py](../../work/02_analysis_code/gpu_acc/v11_optimizer/stage12_runner.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：V11 Stage 1 ranking audit and Stage 2 q=theta^2 GPU local refit. | 接口：safe, errors, closure, diagnostics, q_attempt, main；CLI：--phase6-json, --input-dir, --output-dir, --machine, --count；依赖：__future__, argparse, csv, datetime, json, numpy, pathlib, q_cache, ranking, scipy, time, v10_gpu；文件字面量：stage1_ranking.json, v11_stage12_results.json, v11_stage12_table.csv（完整I/O见源码） | 研究/工具源码；`395fd6dc36db` |
| [gpu_acc/v11_optimizer/wideband_full_runner.py](../../work/02_analysis_code/gpu_acc/v11_optimizer/wideband_full_runner.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Full 401-case V11 q=theta^2 GPU inversion for one matched wideband dataset. | 接口：finite_stats, aggregate_errors, write_outputs, main；CLI：--phase6-json, --input-dir, --output-dir, --band-label, --wavelength-min-nm, --wavelength-max-nm, --machine, --count；依赖：__future__, argparse, collections, csv, datetime, json, numpy, pathlib, q_cache, ranking, stage12_runner, time, v10_gpu；文件字面量：v11_wideband_401_results.json, v11_wideband_401_table.csv, static_spectrum_*.npz（完整I/O见源码） | 研究/工具源码；`1b10a6c38aea` |
| [gpu_acc/v11_optimizer/wideband_gpu_global_401_runner.py](../../work/02_analysis_code/gpu_acc/v11_optimizer/wideband_gpu_global_401_runner.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Production 401-case GPU-global plus GPU-local inversion for a configured wavelength band. | 接口：compact_selected, append, write_outputs, main；CLI：--input-dir, --output-dir, --machine, --count, --wavelength-min-nm, --wavelength-max-nm, --output-prefix；依赖：__future__, argparse, collections, csv, dataclasses, datetime, gpu_global_batch_benchmark, json, numpy, os, pathlib, stage12_runne；文件字面量：{output_prefix}_results.json, {output_prefix}_table.csv, static_spectrum_*.npz（完整I/O见源码） | 研究/工具源码；`c7737f0234bf` |
| [gpu_acc/v11_optimizer/wideband_independent_de_runner.py](../../work/02_analysis_code/gpu_acc/v11_optimizer/wideband_independent_de_runner.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Independent 401-case 220-580 nm V11 inversion with fresh full-ILS differential evolution. | 接口：compact_attempt, match_global_candidate, append_progress, write_outputs, main；CLI：--input-dir, --output-dir, --machine, --count, --wavelength-min-nm, --wavelength-max-nm；依赖：__future__, argparse, collections, csv, dataclasses, datetime, global_basin_runner, json, numpy, os, pathlib, q_cache, ranking, st；文件字面量：v11_wideband_220_580_independent_de_results.json, v11_wideband_220_580_independent_de_table.csv, static_spectrum_*.npz（完整I/O见源码） | 研究/工具源码；`499580a2b38e` |
| [gpu_acc/v11_optimizer/wideband_runner.py](../../work/02_analysis_code/gpu_acc/v11_optimizer/wideband_runner.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：V11 matched-bandwidth q-fit and identifiability diagnostics. | 接口：matrix_diagnostics, jacobian_closure, find_clean, write_summary, main；CLI：--phase6-json, --output-dir, --machine；依赖：__future__, argparse, csv, datetime, json, numpy, pathlib, q_cache, ranking, stage12_runner, time, v10_gpu；文件字面量：static_spectrum_clean_r0000_seed*.npz, v11_wideband_diagnostics.json, v11_wideband_table.csv（完整I/O见源码） | 研究/工具源码；`a9ad6e9e15bd` |
### gpu_acc/v12_optimizer

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [gpu_acc/v12_optimizer/__init__.py](../../work/02_analysis_code/gpu_acc/v12_optimizer/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：V12 fixed-angle GPU production inversion. | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`b414e5b44c8e` |
| [gpu_acc/v12_optimizer/analyze_v12_angle_sigma_comparison.py](../../work/02_analysis_code/gpu_acc/v12_optimizer/analyze_v12_angle_sigma_comparison.py) | 角度/测角误差敏感性（名称与接口推断，非运行认证）<br>源码说明：Paired analysis for V12 fixed-angle runs with sigma(theta)=0.001 vs 0.01 deg. | 接口：percentile, stats, boundary_hits, clean_case, four_class_row, aggregate, compare_group, validate_pairing, write_csv, main；CLI：--sigma-0001, --sigma-001, --output-dir；依赖：__future__, argparse, csv, json, math, pathlib, statistics；文件字面量：v12_sigma0001_vs_sigma001_paired_cases.csv, v12_sigma0001_four_class_table.csv, {level}.csv, v12_sigma0001_vs_sigma001_comparison.json（完整I/O见源码） | 研究/工具源码；`2ed03f4919e9` |
| [gpu_acc/v12_optimizer/analyze_v12_bandwidth_comparison.py](../../work/02_analysis_code/gpu_acc/v12_optimizer/analyze_v12_bandwidth_comparison.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Compare V12 StackRT 220-580 nm and 450-580 nm GPU production results. | 接口：percentile, describe, boundary_hits, compare, main；CLI：--wide, --narrow, --output-dir；依赖：__future__, argparse, csv, json, math, pathlib, statistics；文件字面量：v12_220_580_vs_450_580_paired_cases.csv, v12_220_580_vs_450_580_comparison.json（完整I/O见源码） | 研究/工具源码；`b40d807d759b` |
| [gpu_acc/v12_optimizer/analyze_v12_stackrt_results.py](../../work/02_analysis_code/gpu_acc/v12_optimizer/analyze_v12_stackrt_results.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Analyze the V12 StackRT 450-580 nm production result. The optional TMM reference is paired by filename, but it used 220-580 nm data. Consequently the comparison measures a combined backend-and-bandwidth change. | 接口：load, finite, quantile, describe, pearson, pct, case_metric, group_rows, aggregate, fmt …；CLI：--stackrt, --tmm-reference, --output-dir；依赖：__future__, argparse, collections, csv, datetime, json, math, pathlib, statistics, typing；文件字面量：results/v12_fixed_angle_gpu_results.json, v12_stackrt_450_580_analysis.json, v12_stackrt_450_580_group_statistics.csv, v12_stackrt_450_580_worst_air_c（完整I/O见源码） | 研究/工具源码；`80a0e9191255` |
| [gpu_acc/v12_optimizer/analyze_v12_vs_v11.py](../../work/02_analysis_code/gpu_acc/v12_optimizer/analyze_v12_vs_v11.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Reproducible analysis for the V12 fixed-angle GPU production run. The V11 and V12 datasets use different angle-generation protocols. Therefore the version comparison in this script is an aggregate cross-version benchmark, not a pa | 接口：load_json, quantile, describe, pearson, percent_change, group_stats, aggregate_metrics, fmt, build_markdown, main；CLI：--v12, --v11, --output-dir；依赖：__future__, argparse, collections, csv, datetime, json, math, pathlib, statistics, typing；文件字面量：results/v12_fixed_angle_gpu_results.json, v11_220_580_gpu_global_401_results.json, v12_vs_v11_analysis.json, v12_vs_v11_group_statistics.csv（完整I/O见源码） | 研究/工具源码；`07fcd91ecd4f` |
| [gpu_acc/v12_optimizer/fixed_angle_gpu.py](../../work/02_analysis_code/gpu_acc/v12_optimizer/fixed_angle_gpu.py) | 角度/测角误差敏感性（名称与接口推断，非运行认证）<br>源码说明：GPU population/global and B=11 local primitives for V12 fixed-angle fitting. | 接口：FixedAngleGpuPopulationObjective, FixedAngleEvaluation, ExactFixedAngleBatchCache, run_gpu_global, _local_attempt, run_gpu_local, augmented_six_parameter_diagnostics；依赖：__future__, collections, dataclasses, numpy, scipy, time, tmm_joint_inversion_v12, typing, v10_gpu | 研究/工具源码；`891d1af56f98` |
| [gpu_acc/v12_optimizer/gpu_runner.py](../../work/02_analysis_code/gpu_acc/v12_optimizer/gpu_runner.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：V12 fixed-angle five-parameter GPU production runner. | 接口：safe, append_jsonl, load_angle_overrides, apply_angle_override, finite_stats, aggregate, compact_selected, write_outputs, parse_args, main；CLI：--input-dir, --output-dir, --machine, --count, --require-production-count, --wavelength-min-nm, --wavelength-max-nm, --global-maxiter, --max-nfev, --angle-overrides-csv；依赖：__future__, argparse, collections, csv, dataclasses, datetime, fixed_angle_gpu, json, numpy, os, pathlib, time, tmm_joint_inversio；文件字面量：{prefix}_results.json, {prefix}_table.csv, static_spectrum_*.npz（完整I/O见源码） | 研究/工具源码；`f1221485ce2f` |
| [gpu_acc/v12_optimizer/recover_v12_report_from_progress.py](../../work/02_analysis_code/gpu_acc/v12_optimizer/recover_v12_report_from_progress.py) | 读取保存产物并汇总阶段报告（静态源码/接口归类，未新增运行认证）<br>源码说明：Recover a complete V12 report after quota failure during final JSON serialization. | 接口：finite_stats, aggregate, main；CLI：--progress, --old-report-template, --machine, --output-dir, --slurm-job-id, --slurm-elapsed-raw-s；依赖：__future__, argparse, collections, csv, datetime, json, math, pathlib, statistics；文件字面量：/data/home/scxl838/v12_sigma0001_inputs/dataset_index.csv, v12_fixed_angle_gpu_results.json, v12_fixed_angle_gpu_table.csv（完整I/O见源码） | 研究/工具源码；`a3de46aac20c` |
### gpu_acc/v13_optimizer

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [gpu_acc/v13_optimizer/__init__.py](../../work/02_analysis_code/gpu_acc/v13_optimizer/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：V13 MAP-nuisance and multi-frame GPU experiments. | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`f690ac3aba45` |
| [gpu_acc/v13_optimizer/build_multiframe_detector_dataset.py](../../work/02_analysis_code/gpu_acc/v13_optimizer/build_multiframe_detector_dataset.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Build repeated detector frames from saved StackRT expected-electron arrays. This does not replace the optical forward model. Every group inherits its StackRT-generated optical state and resamples only shot/read/dark detector noise | 接口：scalar, sha256, adc_counts, make_frame, build_group, parse_args, main；CLI：--input-dir, --output-dir, --groups, --frames；依赖：__future__, argparse, datetime, hashlib, json, numpy, pathlib；文件字面量：static_spectrum_detector_typical_*.npz, multiframe_manifest.json（完整I/O见源码） | 研究/工具源码；`b9270b867722` |
| [gpu_acc/v13_optimizer/multiframe_runner.py](../../work/02_analysis_code/gpu_acc/v13_optimizer/multiframe_runner.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：GPU comparison of single, averaged, and shared-structure joint frame fitting. | 接口：safe, scalar, sha256, load_group, observed_for_mode, MultiFrameObjective, MultiFrameCache, fit_mode, stats, parse_args …；CLI：--input-dir, --output-dir, --machine, --count, --global-maxiter, --max-nfev；依赖：__future__, argparse, csv, dataclasses, datetime, hashlib, json, numpy, pathlib, scipy, time, tmm_joint_inversion_v12, v10_gpu；文件字面量：multiframe_g*.npz, multiframe_manifest.json, v13_multiframe_results.json, v13_multiframe_table.csv（完整I/O见源码） | 研究/工具源码；`12cec0b5bcfd` |
| [gpu_acc/v13_optimizer/nuisance_backend.py](../../work/02_analysis_code/gpu_acc/v13_optimizer/nuisance_backend.py) | nuisance参数与退化分析（名称与接口推断，非运行认证）<br>源码说明：Strict 220-580 nm spectrometer response with three instrument nuisances. The structural TMM kernel is unchanged. Nuisance parameters alter only the experiment-side signal chain: * axis_offset_nm and axis_scale_ppm move the hidden  | 接口：_validate_nuisance, CupyNuisanceSpectrometerBackend, NumpyNuisanceSpectrometerBackend；依赖：__future__, numpy, scipy, typing, v10_gpu | 研究/工具源码；`5c65974e7277` |
| [gpu_acc/v13_optimizer/nuisance_runner.py](../../work/02_analysis_code/gpu_acc/v13_optimizer/nuisance_runner.py) | nuisance参数与退化分析（名称与接口推断，非运行认证）<br>源码说明：V13 one-at-a-time MAP nuisance GPU runner for V12 StackRT data. | 接口：safe, append_jsonl, source_hash, bounds, population, nuisance_matrix, quadratic_prior_residual, select_candidates, MapPopulationObjective, MapCache …；CLI：--input-dir, --output-dir, --machine, --nuisance, --count, --noise-case, --require-typical-count, --global-maxiter, --max-nfev；依赖：__future__, argparse, collections, csv, dataclasses, datetime, hashlib, json, nuisance_backend, numpy, pathlib, scipy, time, tmm_j；文件字面量：{prefix}_results.json, {prefix}_table.csv, static_spectrum_*_typical_*.npz（完整I/O见源码） | 研究/工具源码；`350f59338de5` |
### gpu_acc/v14_stage1

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [gpu_acc/v14_stage1/__init__.py](../../work/02_analysis_code/gpu_acc/v14_stage1/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：V14 Stage 1 information-aware wavelength-band study. | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`0cfb8c3594c2` |
| [gpu_acc/v14_stage1/analyze_bands.py](../../work/02_analysis_code/gpu_acc/v14_stage1/analyze_bands.py) | 已保存数据/参数/波段结果分析（静态源码/接口归类，未新增运行认证）<br>源码说明：Aggregate and compare the five paired V14 Stage 1a band reports. | 接口：finite, stats, load_report, write_csv, parse_args, main；CLI：--reports, --output-dir；依赖：__future__, argparse, band_runner, collections, csv, datetime, json, numpy, pathlib, typing；文件字面量：v14_stage1_band_summary.csv, v14_stage1_noise_case_summary.csv, v14_stage1_paired_vs_220_580.csv, v14_stage1_analysis.json（完整I/O见源码） | 研究/工具源码；`2424e29b8e23` |
| [gpu_acc/v14_stage1/band_runner.py](../../work/02_analysis_code/gpu_acc/v14_stage1/band_runner.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：V14 Stage 1a GPU runner for nested bands wider than 220-580 nm. One locally generated 200-800 nm StackRT dataset is the immutable source for all candidate bands. Every candidate contains the historical 220-580 nm baseline. The V12 | 接口：safe, append_jsonl, finite_stats, aggregate, compact_selected, validate_master_npz, dataset_bundle_hash, write_outputs, parse_args, main；CLI：--input-dir, --noise-calibration-dir, --output-dir, --machine, --band, --count, --require-production-count, --noise-case, --global-maxiter, --max-nfev；依赖：__future__, argparse, collections, csv, dataclasses, datetime, hashlib, information, json, noise_covariance, numpy, os, pathlib, t；文件字面量：{prefix}_results.json, {prefix}_table.csv, static_spectrum_*_typical_*.npz（完整I/O见源码） | 研究/工具源码；`1232e704ea35` |
| [gpu_acc/v14_stage1/build_wideband_detector_calibration.py](../../work/02_analysis_code/gpu_acc/v14_stage1/build_wideband_detector_calibration.py) | 构建/读取探测器或波长标定输入（静态源码/接口归类，未新增运行认证）<br>源码说明：Build V14 Stage 1 detector frames over the 200-800 nm master band. Optical spectra and expected electron arrays must already come from local ''main_v12.py --backend api'' StackRT generation. This script only resamples the saved sh | 接口：validate_source, build_group, parse_args, main；CLI：--input-dir, --output-dir, --groups, --frames；依赖：__future__, argparse, datetime, json, numpy, pathlib, v13_optimizer；文件字面量：static_spectrum_detector_typical_*.npz, multiframe_manifest.json（完整I/O见源码） | 研究/工具源码；`22fbf2dcfe7e` |
| [gpu_acc/v14_stage1/generate_wideband_stackrt_dataset.py](../../work/02_analysis_code/gpu_acc/v14_stage1/generate_wideband_stackrt_dataset.py) | 生成/组织相应模型数据集（静态源码/接口归类，未新增运行认证）<br>源码说明：Generate the paired 200-800 nm V14 Stage 1 master dataset with StackRT. Only the ten ''typical'' noise cases are generated (ten realizations each). Seeds retain their original position in the complete V12 case matrix. The longer w | 接口：sha256, load_main_v12, parse_args, main；CLI：--output-dir, --repeats, --seed；依赖：__future__, argparse, csv, datetime, hashlib, importlib, json, pathlib, sys；文件字面量：dataset_index.csv, simulation_manifest.json（完整I/O见源码） | 研究/工具源码；`82d5d0d6b63c` |
| [gpu_acc/v14_stage1/information.py](../../work/02_analysis_code/gpu_acc/v14_stage1/information.py) | 参数信息量/可辨识性分析（静态源码/接口归类，未新增运行认证）<br>源码说明：Noise-whitened Jacobian and Fisher-information diagnostics for Stage 1. | 接口：signal_jacobian_normalized_solver, _safe_power10, _matrix_metrics, whitened_information_metrics；依赖：__future__, numpy, tmm_joint_inversion_v12, typing | 研究/工具源码；`ad0e3999c605` |
| [gpu_acc/v14_stage1/noise_covariance.py](../../work/02_analysis_code/gpu_acc/v14_stage1/noise_covariance.py) | 噪声注入/等级/恢复分析（名称与接口推断，非运行认证）<br>源码说明：Diagonal wavelength-noise covariance estimated from V13 detector frames. The calibration data contain ten independent detector-noise groups and sixteen frames per group. Each group is centered independently before pooling its with | 接口：sha256_file, _scalar, estimate_diagonal_sigma, write_covariance_audit；依赖：__future__, hashlib, json, numpy, pathlib, typing；文件字面量：multiframe_g*.npz, multiframe_manifest.json（完整I/O见源码） | 研究/工具源码；`492c9e08a42d` |
### gpu_acc/v15_optimizer

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [gpu_acc/v15_optimizer/__init__.py](../../work/02_analysis_code/gpu_acc/v15_optimizer/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：V15 Stage 1 information-aware wavelength-band study. | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`534907aade23` |
| [gpu_acc/v15_optimizer/analyze_bands.py](../../work/02_analysis_code/gpu_acc/v15_optimizer/analyze_bands.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Aggregate and compare the five paired V15 Stage 1a band reports. | 接口：finite, stats, load_report, write_csv, parse_args, main；CLI：--reports, --output-dir；依赖：__future__, argparse, band_runner, collections, csv, datetime, json, numpy, pathlib, typing；文件字面量：v15_stage1_band_summary.csv, v15_stage1_noise_case_summary.csv, v15_stage1_paired_vs_220_580.csv, v15_stage1_analysis.json（完整I/O见源码） | 研究/工具源码；`f8e30b6cec7e` |
| [gpu_acc/v15_optimizer/analyze_stage1_stage3.py](../../work/02_analysis_code/gpu_acc/v15_optimizer/analyze_stage1_stage3.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Aggregate V15 EQ-99X Stage 1 and Stage 3 paired comparisons. | 接口：load, stats, write_csv, parse_args, main；CLI：--stage1-reports, --stage3-reports, --output-dir；依赖：__future__, argparse, collections, csv, json, numpy, pathlib；文件字面量：v15_stage1_stage3_summary.csv, v15_stage3_paired_comparisons.csv, v15_stage3_noise_case_means.csv, v15_stage1_stage3_analysis.json（完整I/O见源码） | 研究/工具源码；`d5b565a0c350` |
| [gpu_acc/v15_optimizer/angle_design.py](../../work/02_analysis_code/gpu_acc/v15_optimizer/angle_design.py) | 角度/测角误差敏感性（名称与接口推断，非运行认证）<br>源码说明：V15 Stage 3 robust two-angle experiment design with EQ-99X. | 接口：matrix_metrics, write_csv, parse_args, main；CLI：--input-dir, --noise-calibration-dir, --output-dir；依赖：__future__, argparse, band_runner, csv, datetime, eq99x_spectrometer, information, itertools, json, noise_covariance, numpy, pathl；文件字面量：static_spectrum_*_typical_*.npz, simulation_manifest.json, v15_stage3_angle_pairs.csv, v15_stage3_single_angles.csv, v15_stage3_angle_design.json（完整I/O见源码） | 研究/工具源码；`b5a81b6abfa0` |
| [gpu_acc/v15_optimizer/band_runner.py](../../work/02_analysis_code/gpu_acc/v15_optimizer/band_runner.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：V15 Stage 1a GPU runner for nested bands wider than 220-580 nm. One locally generated 200-800 nm StackRT dataset is the immutable source for all candidate bands. Every candidate contains the historical 220-580 nm baseline. The V15 | 接口：load_v15_fit_input, safe, append_jsonl, finite_stats, aggregate, compact_selected, validate_master_npz, dataset_bundle_hash, write_outputs, parse_args …；CLI：--input-dir, --noise-calibration-dir, --output-dir, --machine, --band, --count, --require-production-count, --noise-case, --global-maxiter, --max-nfev；依赖：__future__, argparse, collections, csv, dataclasses, datetime, eq99x_spectrometer, hashlib, information, json, noise_covariance, n；文件字面量：{prefix}_results.json, {prefix}_table.csv, static_spectrum_*_typical_*.npz（完整I/O见源码） | 研究/工具源码；`69699af49bab` |
| [gpu_acc/v15_optimizer/build_wideband_detector_calibration.py](../../work/02_analysis_code/gpu_acc/v15_optimizer/build_wideband_detector_calibration.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Build V15 Stage 1 detector frames over the 200-800 nm master band. Optical spectra and expected electron arrays must already come from local ''main_v15.py --backend api'' StackRT generation. This script only resamples the saved sh | 接口：validate_source, build_group, parse_args, main；CLI：--input-dir, --output-dir, --groups, --frames；依赖：__future__, argparse, datetime, json, numpy, pathlib, v13_optimizer；文件字面量：static_spectrum_detector_typical_*.npz, multiframe_manifest.json（完整I/O见源码） | 研究/工具源码；`4ca696fdc0ab` |
| [gpu_acc/v15_optimizer/compact_remote_inputs.py](../../work/02_analysis_code/gpu_acc/v15_optimizer/compact_remote_inputs.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Create compact, hash-audited remote input bundles without altering full local data. | 接口：sha256, copy_fields, main；CLI：--stage1, --calibration, --output-root；依赖：__future__, argparse, hashlib, json, numpy, pathlib；文件字面量：static_spectrum_*_typical_*.npz, multiframe_g*.npz, multiframe_manifest.json, compact_manifest.json（完整I/O见源码） | 研究/工具源码；`b371603674ab` |
| [gpu_acc/v15_optimizer/eq99x_spectrometer.py](../../work/02_analysis_code/gpu_acc/v15_optimizer/eq99x_spectrometer.py) | 名义EQ-99X源/QE及谱仪ILS卷积、采样的仪器响应<br>源码说明：EQ-99X strict CPU/GPU spectrometer backends for V15. The frozen V10 TMM, QE, throughput, photon conversion, Gaussian ILS, and reference normalization are preserved. Only the nominal source envelope is replaced by the digitized EQ- | 接口：eq99x_source_numpy, Eq99xNumpyStrictSpectrometerBackend, Eq99xCupyStrictSpectrometerBackend；依赖：__future__, numpy, typing, v10_gpu | 研究/工具源码；`d913dedeaa90` |
| [gpu_acc/v15_optimizer/generate_multiangle_stackrt_dataset.py](../../work/02_analysis_code/gpu_acc/v15_optimizer/generate_multiangle_stackrt_dataset.py) | 角度/测角误差敏感性（名称与接口推断，非运行认证）<br>源码说明：Generate paired V15 EQ-99X two-angle StackRT datasets for Stage 3. | 接口：sha256, load_main_v15, parse_args, main；CLI：--angle-design, --output-dir, --repeats, --seed；依赖：__future__, argparse, csv, datetime, hashlib, importlib, json, numpy, pathlib, sys, v13_optimizer；文件字面量：multiangle_{case_name}_r{realization:04d}_seed{base_seed}.npz, dataset_index.csv, simulation_manifest.json（完整I/O见源码） | 研究/工具源码；`1df24d1635fb` |
| [gpu_acc/v15_optimizer/generate_wideband_stackrt_dataset.py](../../work/02_analysis_code/gpu_acc/v15_optimizer/generate_wideband_stackrt_dataset.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Generate the paired 200-800 nm V15 Stage 1 master dataset with StackRT. Only the ten ''typical'' noise cases are generated (ten realizations each). Seeds retain their original position in the complete V15 case matrix. The longer w | 接口：sha256, load_main_v15, parse_args, main；CLI：--output-dir, --repeats, --seed；依赖：__future__, argparse, csv, datetime, hashlib, importlib, json, pathlib, sys；文件字面量：dataset_index.csv, simulation_manifest.json（完整I/O见源码） | 研究/工具源码；`18888a357537` |
| [gpu_acc/v15_optimizer/information.py](../../work/02_analysis_code/gpu_acc/v15_optimizer/information.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Noise-whitened Jacobian and Fisher-information diagnostics for Stage 1. | 接口：signal_jacobian_normalized_solver, _safe_power10, _matrix_metrics, whitened_information_metrics；依赖：__future__, numpy, tmm_joint_inversion_v12, typing | 研究/工具源码；`01e0ba5a9ce3` |
| [gpu_acc/v15_optimizer/multiangle_runner.py](../../work/02_analysis_code/gpu_acc/v15_optimizer/multiangle_runner.py) | 角度/测角误差敏感性（名称与接口推断，非运行认证）<br>源码说明：V15 Stage 3 EQ-99X single-angle versus two-angle GPU joint fitting. | 接口：safe, scalar, sha256, bundle_hash, load_group, physical_batch, JointObjective, JointCache, fit, stats …；CLI：--input-dir, --noise-calibration-dir, --output-dir, --machine, --band, --count, --require-production-count, --global-maxiter, --max-nfev；依赖：__future__, argparse, collections, csv, dataclasses, datetime, eq99x_spectrometer, hashlib, information, json, noise_covariance, n；文件字面量：multiangle_*_typical_*.npz, simulation_manifest.json, {prefix}_results.json, {prefix}_table.csv（完整I/O见源码） | 研究/工具源码；`3057bc3472c0` |
| [gpu_acc/v15_optimizer/noise_covariance.py](../../work/02_analysis_code/gpu_acc/v15_optimizer/noise_covariance.py) | 噪声注入/等级/恢复分析（名称与接口推断，非运行认证）<br>源码说明：Diagonal wavelength-noise covariance estimated from V13 detector frames. The calibration data contain ten independent detector-noise groups and sixteen frames per group. Each group is centered independently before pooling its with | 接口：sha256_file, _scalar, estimate_diagonal_sigma, write_covariance_audit；依赖：__future__, hashlib, json, numpy, pathlib, typing；文件字面量：multiframe_g*.npz, multiframe_manifest.json（完整I/O见源码） | 研究/工具源码；`0d2c3604d290` |
### gpu_acc/v16_optimizer

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [gpu_acc/v16_optimizer/__init__.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：V15 Stage 1 information-aware wavelength-band study. | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`534907aade23` |
| [gpu_acc/v16_optimizer/analyze_bands.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/analyze_bands.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Aggregate and compare the five paired V15 Stage 1a band reports. | 接口：finite, stats, load_report, write_csv, parse_args, main；CLI：--reports, --output-dir；依赖：__future__, argparse, band_runner, collections, csv, datetime, json, numpy, pathlib, typing；文件字面量：v15_stage1_band_summary.csv, v15_stage1_noise_case_summary.csv, v15_stage1_paired_vs_220_580.csv, v15_stage1_analysis.json（完整I/O见源码） | 研究/工具源码；`f8e30b6cec7e` |
| [gpu_acc/v16_optimizer/analyze_nonzero_stage3.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/analyze_nonzero_stage3.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Compare V15 zero-angle and V16 optimized nonzero-angle Stage 3 results. | 接口：args, load, key, mean, main；CLI：--v15-220, --v15-800, --v16-220, --v16-800, --output-dir；依赖：__future__, argparse, collections, csv, datetime, json, numpy, pathlib；文件字面量：v16_stage3_summary.csv, v16_stage3_noise_case_means.csv, v16_stage3_paired_comparisons.csv, v16_nonzero_angle_stage3_analysis.json（完整I/O见源码） | 研究/工具源码；`59ec3460e635` |
| [gpu_acc/v16_optimizer/analyze_stage1_stage3.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/analyze_stage1_stage3.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Aggregate V15 EQ-99X Stage 1 and Stage 3 paired comparisons. | 接口：load, stats, write_csv, parse_args, main；CLI：--stage1-reports, --stage3-reports, --output-dir；依赖：__future__, argparse, collections, csv, json, numpy, pathlib；文件字面量：v15_stage1_stage3_summary.csv, v15_stage3_paired_comparisons.csv, v15_stage3_noise_case_means.csv, v15_stage1_stage3_analysis.json（完整I/O见源码） | 研究/工具源码；`d5b565a0c350` |
| [gpu_acc/v16_optimizer/angle_design.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/angle_design.py) | 角度/测角误差敏感性（名称与接口推断，非运行认证）<br>源码说明：V16 Stage 3 robust two-angle experiment design with EQ-99X. | 接口：matrix_metrics, write_csv, parse_args, main；CLI：--input-dir, --noise-calibration-dir, --output-dir；依赖：__future__, argparse, band_runner, csv, datetime, eq99x_spectrometer, information, itertools, json, noise_covariance, numpy, pathl；文件字面量：static_spectrum_*_typical_*.npz, simulation_manifest.json, v16_stage3_angle_pairs.csv, v16_stage3_single_angles.csv, v16_stage3_angle_design.json（完整I/O见源码） | 研究/工具源码；`5bf198eb1b39` |
| [gpu_acc/v16_optimizer/band_runner.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/band_runner.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：V15 Stage 1a GPU runner for nested bands wider than 220-580 nm. One locally generated 200-800 nm StackRT dataset is the immutable source for all candidate bands. Every candidate contains the historical 220-580 nm baseline. The V15 | 接口：load_v15_fit_input, safe, append_jsonl, finite_stats, aggregate, compact_selected, validate_master_npz, dataset_bundle_hash, write_outputs, parse_args …；CLI：--input-dir, --noise-calibration-dir, --output-dir, --machine, --band, --count, --require-production-count, --noise-case, --global-maxiter, --max-nfev；依赖：__future__, argparse, collections, csv, dataclasses, datetime, eq99x_spectrometer, hashlib, information, json, noise_covariance, n；文件字面量：{prefix}_results.json, {prefix}_table.csv, static_spectrum_*_typical_*.npz（完整I/O见源码） | 研究/工具源码；`69699af49bab` |
| [gpu_acc/v16_optimizer/build_wideband_detector_calibration.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/build_wideband_detector_calibration.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Build V15 Stage 1 detector frames over the 200-800 nm master band. Optical spectra and expected electron arrays must already come from local ''main_v15.py --backend api'' StackRT generation. This script only resamples the saved sh | 接口：validate_source, build_group, parse_args, main；CLI：--input-dir, --output-dir, --groups, --frames；依赖：__future__, argparse, datetime, json, numpy, pathlib, v13_optimizer；文件字面量：static_spectrum_detector_typical_*.npz, multiframe_manifest.json（完整I/O见源码） | 研究/工具源码；`4ca696fdc0ab` |
| [gpu_acc/v16_optimizer/compact_multiangle_inputs.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/compact_multiangle_inputs.py) | 角度/测角误差敏感性（名称与接口推断，非运行认证）<br>源码说明：Create compact, hash-audited V16 multi-angle remote inputs. | 接口：sha256, main；CLI：--input-dir, --output-dir；依赖：__future__, argparse, hashlib, json, numpy, pathlib；文件字面量：multiangle_*_typical_*.npz, simulation_manifest.json（完整I/O见源码） | 研究/工具源码；`1a4b300da864` |
| [gpu_acc/v16_optimizer/compact_remote_inputs.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/compact_remote_inputs.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Create compact, hash-audited remote input bundles without altering full local data. | 接口：sha256, copy_fields, main；CLI：--stage1, --calibration, --output-root；依赖：__future__, argparse, hashlib, json, numpy, pathlib；文件字面量：static_spectrum_*_typical_*.npz, multiframe_g*.npz, multiframe_manifest.json, compact_manifest.json（完整I/O见源码） | 研究/工具源码；`b371603674ab` |
| [gpu_acc/v16_optimizer/eq99x_spectrometer.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/eq99x_spectrometer.py) | 名义EQ-99X源/QE及谱仪ILS卷积、采样的仪器响应<br>源码说明：EQ-99X strict CPU/GPU spectrometer backends for V15. The frozen V10 TMM, QE, throughput, photon conversion, Gaussian ILS, and reference normalization are preserved. Only the nominal source envelope is replaced by the digitized EQ- | 接口：eq99x_source_numpy, Eq99xNumpyStrictSpectrometerBackend, Eq99xCupyStrictSpectrometerBackend；依赖：__future__, numpy, typing, v10_gpu | 研究/工具源码；`d913dedeaa90` |
| [gpu_acc/v16_optimizer/equal_bandwidth_information.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/equal_bandwidth_information.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：V16 Stage 1C equal-bandwidth sliding-window information study without inversion. | 接口：parse_args, main；CLI：--input-dir, --noise-calibration-dir, --output-dir, --machine；依赖：__future__, argparse, csv, datetime, eq99x_spectrometer, information, json, multiangle_runner, noise_covariance, numpy, pathlib, t；文件字面量：multiangle_*_typical_*.npz, simulation_manifest.json, v16_stage1c_equal_bandwidth_information_results.json, v16_stage1c_equal_bandwidth_information_ta（完整I/O见源码） | 研究/工具源码；`f6888ecaa166` |
| [gpu_acc/v16_optimizer/equal_bandwidth_v15_angles.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/equal_bandwidth_v15_angles.py) | 角度/测角误差敏感性（名称与接口推断，非运行认证）<br>源码说明：V16 Stage 1C equal-bandwidth information using V15 Stage 1 fixed measured angles; no inversion. | 接口：scalar, parse_args, load_case, jacobian_batch, stats, main；CLI：--input-dir, --noise-calibration-dir, --output-dir, --machine；依赖：__future__, argparse, collections, csv, datetime, eq99x_spectrometer, information, json, multiangle_runner, noise_covariance, nump；文件字面量：static_spectrum_*_typical_*.npz, simulation_manifest.json, compact_manifest.json, v16_stage1c_equal_bandwidth_v15_angles_results.json, v16_stage1c_equ（完整I/O见源码） | 研究/工具源码；`d4564790b95f` |
| [gpu_acc/v16_optimizer/generate_multiangle_stackrt_dataset.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/generate_multiangle_stackrt_dataset.py) | 角度/测角误差敏感性（名称与接口推断，非运行认证）<br>源码说明：Generate paired V16 EQ-99X two-angle StackRT datasets for Stage 3. | 接口：sha256, load_main_v15, parse_args, main；CLI：--angle-design, --output-dir, --repeats, --seed；依赖：__future__, argparse, csv, datetime, hashlib, importlib, json, numpy, pathlib, sys, v13_optimizer；文件字面量：multiangle_{case_name}_r{realization:04d}_seed{base_seed}.npz, dataset_index.csv, simulation_manifest.json（完整I/O见源码） | 研究/工具源码；`6211eca4e007` |
| [gpu_acc/v16_optimizer/generate_wideband_stackrt_dataset.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/generate_wideband_stackrt_dataset.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Generate the paired 200-800 nm V15 Stage 1 master dataset with StackRT. Only the ten ''typical'' noise cases are generated (ten realizations each). Seeds retain their original position in the complete V15 case matrix. The longer w | 接口：sha256, load_main_v15, parse_args, main；CLI：--output-dir, --repeats, --seed；依赖：__future__, argparse, csv, datetime, hashlib, importlib, json, pathlib, sys；文件字面量：dataset_index.csv, simulation_manifest.json（完整I/O见源码） | 研究/工具源码；`18888a357537` |
| [gpu_acc/v16_optimizer/information.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/information.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Noise-whitened Jacobian and Fisher-information diagnostics for Stage 1. | 接口：signal_jacobian_normalized_solver, _safe_power10, _matrix_metrics, whitened_information_metrics；依赖：__future__, numpy, tmm_joint_inversion_v12, typing | 研究/工具源码；`01e0ba5a9ce3` |
| [gpu_acc/v16_optimizer/longwave_information.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/longwave_information.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：V16 Stage 1B long-wave-only information diagnostics without inversion. | 接口：parse_args, norms, main；CLI：--input-dir, --noise-calibration-dir, --output-dir, --machine；依赖：__future__, argparse, csv, datetime, eq99x_spectrometer, information, json, multiangle_runner, noise_covariance, numpy, pathlib, t；文件字面量：multiangle_*_typical_*.npz, simulation_manifest.json, v16_stage1b_longwave_information_results.json, v16_stage1b_longwave_information_table.csv（完整I/O见源码） | 研究/工具源码；`07d73a1097fc` |
| [gpu_acc/v16_optimizer/multiangle_runner.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/multiangle_runner.py) | 角度/测角误差敏感性（名称与接口推断，非运行认证）<br>源码说明：V16 Stage 3 EQ-99X single-angle versus two-angle GPU joint fitting. | 接口：safe, scalar, sha256, bundle_hash, load_group, physical_batch, JointObjective, JointCache, fit, stats …；CLI：--input-dir, --noise-calibration-dir, --output-dir, --machine, --band, --count, --require-production-count, --global-maxiter, --max-nfev；依赖：__future__, argparse, collections, csv, dataclasses, datetime, eq99x_spectrometer, hashlib, information, json, noise_covariance, n；文件字面量：multiangle_*_typical_*.npz, simulation_manifest.json, {prefix}_results.json, {prefix}_table.csv（完整I/O见源码） | 研究/工具源码；`3b7f080190f0` |
| [gpu_acc/v16_optimizer/multiangle_runner_200_600.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/multiangle_runner_200_600.py) | 角度/测角误差敏感性（名称与接口推断，非运行认证）<br>源码说明：V16 Stage 3 EQ-99X single-angle versus two-angle GPU joint fitting. | 接口：safe, scalar, sha256, bundle_hash, load_group, physical_batch, JointObjective, JointCache, fit, stats …；CLI：--input-dir, --noise-calibration-dir, --output-dir, --machine, --band, --count, --require-production-count, --global-maxiter, --max-nfev；依赖：__future__, argparse, collections, csv, dataclasses, datetime, eq99x_spectrometer, hashlib, information, json, noise_covariance, n；文件字面量：multiangle_*_typical_*.npz, simulation_manifest.json, {prefix}_results.json, {prefix}_table.csv（完整I/O见源码） | 研究/工具源码；`8a75754855e3` |
| [gpu_acc/v16_optimizer/noise_covariance.py](../../work/02_analysis_code/gpu_acc/v16_optimizer/noise_covariance.py) | 噪声注入/等级/恢复分析（名称与接口推断，非运行认证）<br>源码说明：Diagonal wavelength-noise covariance estimated from V13 detector frames. The calibration data contain ten independent detector-noise groups and sixteen frames per group. Each group is centered independently before pooling its with | 接口：sha256_file, _scalar, estimate_diagonal_sigma, write_covariance_audit；依赖：__future__, hashlib, json, numpy, pathlib, typing；文件字面量：multiframe_g*.npz, multiframe_manifest.json（完整I/O见源码） | 研究/工具源码；`0d2c3604d290` |
### gpu_acc/v17_optimizer

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [gpu_acc/v17_optimizer/__init__.py](../../work/02_analysis_code/gpu_acc/v17_optimizer/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：V17 single-angle combined-typical ablation. | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`149d06006ee7` |
| [gpu_acc/v17_optimizer/ablation_runner.py](../../work/02_analysis_code/gpu_acc/v17_optimizer/ablation_runner.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：V17 200-600 nm fixed-angle combined-typical GPU ablation runner. | 接口：scalar, ablation_metadata, validate_input, aggregate, parse_args, main；CLI：--input-dir, --noise-calibration-dir, --output-dir, --machine, --count, --require-production-count, --global-maxiter, --max-nfev；依赖：__future__, argparse, collections, csv, dataclasses, datetime, json, numpy, os, pathlib, time, tmm_joint_inversion_v12, typing, v1；文件字面量：*__static_spectrum_combined_typical_r*.npz, v17_ablation_results.json, v17_ablation_table.csv（完整I/O见源码） | 研究/工具源码；`a9ab2eb85a3b` |
| [gpu_acc/v17_optimizer/ablation_runner_50pairs_increment.py](../../work/02_analysis_code/gpu_acc/v17_optimizer/ablation_runner_50pairs_increment.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：V17 r10-r49 incremental GPU runner for the 50-pair extension. | 接口：scalar, ablation_metadata, validate_input, aggregate, parse_args, main；CLI：--input-dir, --noise-calibration-dir, --output-dir, --machine, --count, --require-production-count, --global-maxiter, --max-nfev；依赖：__future__, argparse, collections, csv, dataclasses, datetime, json, numpy, os, pathlib, time, tmm_joint_inversion_v12, typing, v1；文件字面量：*__static_spectrum_combined_typical_r*.npz, v17_ablation_increment_r10_r49_results.json, v17_ablation_increment_r10_r49_table.csv（完整I/O见源码） | 研究/工具源码；`c2416b728c1b` |
| [gpu_acc/v17_optimizer/ablation_runner_joint_calibration_angle.py](../../work/02_analysis_code/gpu_acc/v17_optimizer/ablation_runner_joint_calibration_angle.py) | 角度/测角误差敏感性（名称与接口推断，非运行认证）<br>源码说明：GPU runner for 50 V17 simultaneous wavelength-calibration and angle-error reductions. | 接口：scalar, ablation_metadata, validate_input, aggregate, parse_args, main；CLI：--input-dir, --noise-calibration-dir, --output-dir, --machine, --count, --require-production-count, --global-maxiter, --max-nfev；依赖：__future__, argparse, collections, csv, dataclasses, datetime, json, numpy, os, pathlib, time, tmm_joint_inversion_v12, typing, v1；文件字面量：*static_spectrum_combined_typical_r*.npz, v17_joint_calibration_angle_results.json, v17_joint_calibration_angle_table.csv（完整I/O见源码） | 研究/工具源码；`c74fb302f16f` |
| [gpu_acc/v17_optimizer/compact_ablation_inputs.py](../../work/02_analysis_code/gpu_acc/v17_optimizer/compact_ablation_inputs.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Build field-lossless compact remote inputs for V17 ablation. | 接口：sha256, main；CLI：--input-dir, --output-dir；依赖：__future__, argparse, hashlib, json, numpy, pathlib；文件字面量：*/static_spectrum_combined_typical_r*.npz, simulation_manifest.json（完整I/O见源码） | 研究/工具源码；`7e4dfb1b06ee` |
| [gpu_acc/v17_optimizer/compact_ablation_inputs_50pairs_increment.py](../../work/02_analysis_code/gpu_acc/v17_optimizer/compact_ablation_inputs_50pairs_increment.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Build compact V17 r10-r49 inputs for the 50-pair extension. | 接口：sha256, main；CLI：--input-dir, --output-dir；依赖：__future__, argparse, hashlib, json, numpy, pathlib；文件字面量：*/static_spectrum_combined_typical_r*.npz, simulation_manifest.json（完整I/O见源码） | 研究/工具源码；`385fc2c04f28` |
| [gpu_acc/v17_optimizer/generate_ablation_stackrt_dataset.py](../../work/02_analysis_code/gpu_acc/v17_optimizer/generate_ablation_stackrt_dataset.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Generate paired V17 combined-typical one-factor-reduction StackRT data. | 接口：sha256, load_main_v15, augment, parse_args, main；CLI：--output-dir, --repeats, --seed；依赖：__future__, argparse, collections, copy, csv, datetime, hashlib, importlib, json, numpy, os, pathlib, sys；文件字面量：.v17tmp.npz, dataset_index.csv, simulation_manifest.json（完整I/O见源码） | 研究/工具源码；`bd477d672b20` |
| [gpu_acc/v17_optimizer/generate_ablation_stackrt_dataset_50pairs_increment.py](../../work/02_analysis_code/gpu_acc/v17_optimizer/generate_ablation_stackrt_dataset_50pairs_increment.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Generate V17 r10-r49 paired StackRT data for the 50-pair extension. | 接口：sha256, load_main_v15, augment, row_from_path, parse_args, main；CLI：--output-dir, --seed；依赖：__future__, argparse, collections, copy, csv, datetime, hashlib, importlib, json, numpy, os, pathlib, sys, time；文件字面量：.v17tmp.npz, static_spectrum_combined_typical_r{realization:04d}_seed{seed}.npz, dataset_index.csv, simulation_manifest.json（完整I/O见源码） | 研究/工具源码；`cc44cfd8e66a` |
| [gpu_acc/v17_optimizer/generate_ablation_stackrt_dataset_joint_calibration_angle.py](../../work/02_analysis_code/gpu_acc/v17_optimizer/generate_ablation_stackrt_dataset_joint_calibration_angle.py) | 角度/测角误差敏感性（名称与接口推断，非运行认证）<br>源码说明：Generate 50 paired V17 StackRT cases with wavelength-calibration and angle errors reduced together. | 接口：sha256, load_main_v15, augment, row_from_path, parse_args, main；CLI：--output-dir, --seed；依赖：__future__, argparse, collections, copy, csv, datetime, hashlib, importlib, json, numpy, os, pathlib, sys, time；文件字面量：.v17tmp.npz, static_spectrum_combined_typical_r{realization:04d}_seed{seed}.npz, dataset_index.csv, simulation_manifest.json（完整I/O见源码） | 研究/工具源码；`6add88e2612a` |
### gpu_acc/v18_optimizer

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [gpu_acc/v18_optimizer/__init__.py](../../work/02_analysis_code/gpu_acc/v18_optimizer/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：V18 combined in-spec StackRT generation and GPU inversion. | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`2ef4c609ae8b` |
| [gpu_acc/v18_optimizer/build_in_spec_detector_calibration.py](../../work/02_analysis_code/gpu_acc/v18_optimizer/build_in_spec_detector_calibration.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Build 10x16 detector-in-spec calibration frames for V18. | 接口：scalar, sha256, build_group, main；CLI：--input-dir, --output-dir；依赖：__future__, argparse, datetime, hashlib, json, numpy, pathlib, v13_optimizer；文件字面量：static_spectrum_detector_in_spec_r*.npz, multiframe_manifest.json（完整I/O见源码） | 研究/工具源码；`fc3068e3fbf0` |
| [gpu_acc/v18_optimizer/combined_in_spec_runner.py](../../work/02_analysis_code/gpu_acc/v18_optimizer/combined_in_spec_runner.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：V18 GPU inversion for 50 formal combined-in-spec StackRT realizations. | 接口：scalar, sha256, metadata, validate_input, validate_calibration, aggregate, parse_args, main；CLI：--input-dir, --noise-calibration-dir, --output-dir, --machine, --count, --require-production-count, --global-maxiter, --max-nfev, --expected-true-angle-deg, --angle-source；依赖：__future__, argparse, csv, dataclasses, datetime, hashlib, json, math, numpy, pathlib, time, tmm_joint_inversion_v12, typing, v10_；文件字面量：multiframe_manifest.json, multiframe_g*.npz, static_spectrum_combined_in_spec_r*.npz, v18_combined_in_spec_results.json, v18_combined_in_spec_table.cs（完整I/O见源码） | 研究/工具源码；`262ef3ee2e29` |
| [gpu_acc/v18_optimizer/generate_v18_stackrt_inputs.py](../../work/02_analysis_code/gpu_acc/v18_optimizer/generate_v18_stackrt_inputs.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Generate formal V18 combined-in-spec and detector-in-spec StackRT inputs. | 接口：sha256, load_main_v15, augment, row, parse_args, main；CLI：--output-root, --true-angle-deg, --combined-only；依赖：__future__, argparse, collections, csv, datetime, hashlib, importlib, json, numpy, os, pathlib, sys；文件字面量：.v18tmp.npz, dataset_index.csv, simulation_manifest.json（完整I/O见源码） | 研究/工具源码；`d909a59938e1` |
| [gpu_acc/v18_optimizer/noise_covariance.py](../../work/02_analysis_code/gpu_acc/v18_optimizer/noise_covariance.py) | 噪声注入/等级/恢复分析（名称与接口推断，非运行认证）<br>源码说明：V18 diagonal covariance from detector-in-spec 200-600 nm frames. The calibration data contain ten independent detector-noise groups and sixteen frames per group. Each group is centered independently before pooling its within-group | 接口：sha256_file, _scalar, estimate_diagonal_sigma, write_covariance_audit；依赖：__future__, hashlib, json, numpy, pathlib, typing；文件字面量：multiframe_g*.npz, multiframe_manifest.json（完整I/O见源码） | 研究/工具源码；`7d5f021b44b8` |
### gpu_acc/v19_optimizer

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [gpu_acc/v19_optimizer/__init__.py](../../work/02_analysis_code/gpu_acc/v19_optimizer/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：V19 low-dimensional wavelength nuisance validation. | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`18af49fad9af` |
| [gpu_acc/v19_optimizer/marginalized.py](../../work/02_analysis_code/gpu_acc/v19_optimizer/marginalized.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Distribution-agnostic marginalized nuisance interface for V19. | 接口：stable_weighted_logsumexp, marginalized_nuisance_log_likelihood；依赖：__future__, numpy, typing | 研究/工具源码；`4e1be28387c8` |
| [gpu_acc/v19_optimizer/paired_runner.py](../../work/02_analysis_code/gpu_acc/v19_optimizer/paired_runner.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：V19 paired baseline/profile/oracle wavelength-nuisance GPU validation. | 接口：sha256, formal_source_audit, load_oracle_curve_after_blind_modes, fit_fixed, mode_record, profile_record, stats, aggregate, paired_analysis, write_outputs …；CLI：--input-dir, --noise-calibration-dir, --output-dir, --machine, --count, --require-production-count, --global-maxiter, --max-nfev；依赖：__future__, argparse, csv, dataclasses, datetime, hashlib, json, math, numpy, pathlib, profile_optimizer, time, tmm_joint_inversio；文件字面量：v19_paired_results.json, v19_paired_table.csv, static_spectrum_combined_in_spec_r*.npz（完整I/O见源码） | 研究/工具源码；`03342e3bc635` |
| [gpu_acc/v19_optimizer/profile_optimizer.py](../../work/02_analysis_code/gpu_acc/v19_optimizer/profile_optimizer.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Eight-parameter strict GPU profile-nuisance optimizer for V19. | 接口：bounds_arrays, latin_population, select_candidates, ProfilePopulationObjective, Evaluation, ProfileCache, rank_attempts, matrix_diagnostics, fit_profile；依赖：__future__, collections, dataclasses, numpy, scipy, time, tmm_joint_inversion_v12, v10_gpu, wavelength_profile_backend | 研究/工具源码；`311c9daad87e` |
| [gpu_acc/v19_optimizer/validate_local.py](../../work/02_analysis_code/gpu_acc/v19_optimizer/validate_local.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Local CPU and pure-math gates for V19. | 接口：scalar, main；CLI：--npz；依赖：__future__, argparse, json, numpy, pathlib, sys, v16_optimizer, v19_optimizer | 研究/工具源码；`9475ccf8dc5b` |
| [gpu_acc/v19_optimizer/wavelength_profile_backend.py](../../work/02_analysis_code/gpu_acc/v19_optimizer/wavelength_profile_backend.py) | 波长扰动/标定误差分析（名称与接口推断，非运行认证）<br>源码说明：Strict EQ-99X wavelength-coordinate nuisance backends for V19. The generator is untouched. The inverse-only curve uses the generator sign convention axis_error = reported - true, so candidate pixel centers are reported - delta_lam | 接口：normalized_coordinate, controls_to_coefficients, coefficients_to_curve, controls_to_curve, nuisance_boundary_metrics, NumpyWavelengthProfileBackend, CupyWavelengthProfileBackend, OracleGpuView, OracleCpuView；依赖：__future__, numpy, scipy, typing, v10_gpu, v16_optimizer | 研究/工具源码；`4eca6fac471d` |
### gpu_acc/v20_optimizer

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [gpu_acc/v20_optimizer/__init__.py](../../work/02_analysis_code/gpu_acc/v20_optimizer/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：V20 independent high-order wavelength-residual pool marginalization. | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`6a39db7feefe` |
| [gpu_acc/v20_optimizer/analyze_with_v19.py](../../work/02_analysis_code/gpu_acc/v20_optimizer/analyze_with_v19.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Post-fit comparison of blind V20 marginalization with frozen V19 baseline/oracle. | 接口：main；CLI：--v20, --v19, --dataset-dir, --pool, --output-dir；依赖：__future__, argparse, csv, json, numpy, pathlib, v16_optimizer；文件字面量：static_spectrum_combined_in_spec_r*.npz, v20_vs_v19_comparison.json, v20_vs_v19_paired_table.csv（完整I/O见源码） | 研究/工具源码；`7da62ece5faa` |
| [gpu_acc/v20_optimizer/generate_independent_pool.py](../../work/02_analysis_code/gpu_acc/v20_optimizer/generate_independent_pool.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Generate an oracle-free wavelength-residual sample pool with the V18 mechanism. | 接口：sha_bytes, sha_file, scalar, main；CLI：--input-dir, --output-dir, --count, --seed-base；依赖：__future__, argparse, datetime, hashlib, json, main_v10, numpy, pathlib, sys；文件字面量：static_spectrum_combined_in_spec_r*.npz, v20_independent_residual_pool.npz, v20_independent_residual_pool_manifest.json（完整I/O见源码） | 研究/工具源码；`46476cd54a99` |
| [gpu_acc/v20_optimizer/marginalized_optimizer.py](../../work/02_analysis_code/gpu_acc/v20_optimizer/marginalized_optimizer.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Five-parameter strict GPU inversion marginalized over an external curve pool. | 接口：_stable_nll_device, MarginalPoolEngine, MarginalPopulationObjective, LocalEvaluation, MarginalLocalCache, rank_attempts, fit_marginalized；依赖：__future__, collections, dataclasses, numpy, scipy, time, tmm_joint_inversion_v12, v10_gpu | 研究/工具源码；`6e8490c975a4` |
| [gpu_acc/v20_optimizer/runner.py](../../work/02_analysis_code/gpu_acc/v20_optimizer/runner.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Run blind V20 marginalized inversion over an independent residual pool. | 接口：scalar, blind_validate, load_pool, aggregate, args, main；CLI：--input-dir, --pool, --output-dir, --machine, --count, --require-production-count；依赖：__future__, argparse, csv, dataclasses, datetime, hashlib, json, marginalized_optimizer, numpy, pathlib, time, tmm_joint_inversion；文件字面量：static_spectrum_combined_in_spec_r*.npz, v20_marginalized_results.json, v20_marginalized_table.csv（完整I/O见源码） | 研究/工具源码；`e93d44b3f71f` |
| [gpu_acc/v20_optimizer/validate_local.py](../../work/02_analysis_code/gpu_acc/v20_optimizer/validate_local.py) | 对应版本优化器/局部或全局反演流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Pure-math and pool provenance gates for V20. | 接口：main；CLI：--pool, --npz；依赖：__future__, argparse, hashlib, json, numpy, pathlib, runner, v19_optimizer | 研究/工具源码；`621b7154f421` |
### gpu_acc/v9_gpu

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [gpu_acc/v9_gpu/__init__.py](../../work/02_analysis_code/gpu_acc/v9_gpu/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：GPU production adapter for the frozen V9 inversion. | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`aabd81d7771a` |
| [gpu_acc/v9_gpu/backend.py](../../work/02_analysis_code/gpu_acc/v9_gpu/backend.py) | 源码用途：CuPy float64/complex128 batched strict TMM for the frozen V9 model.（静态源码/接口归类，未新增运行认证）<br>源码说明：CuPy float64/complex128 batched strict TMM for the frozen V9 model. | 接口：BackendUnavailableError, import_cupy, CupyV9StrictTMMBackend；依赖：__future__, numpy, source, typing | 研究/工具源码；`a4a42d00989c` |
| [gpu_acc/v9_gpu/cache.py](../../work/02_analysis_code/gpu_acc/v9_gpu/cache.py) | 预计算量/阶段结果缓存管理（静态源码/接口归类，未新增运行认证）<br>源码说明：Exact-key B=13 residual/Jacobian cache for formal V9 solver coordinates. | 接口：bounds_and_span, physical_to_solver, solver_to_physical, build_center_difference_batch, solver_jacobian_from_physical, CachedEvaluation, ExactV9BatchCache；依赖：__future__, dataclasses, numpy, source, time, typing | 研究/工具源码；`7aaad105e8ad` |
| [gpu_acc/v9_gpu/production_runner.py](../../work/02_analysis_code/gpu_acc/v9_gpu/production_runner.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Production V9 GPU local-fitting runner; formal V9 source remains frozen. | 接口：GpuLocalContext, FrozenPatches, parse_args, json_safe, append_jsonl, closure_metrics, aggregate_cache, build_formal_outputs, main；CLI：--input-dir, --output-dir, --count, --pattern, --machine, --global-popsize, --global-maxiter, --multistarts, --max-nfev, --random-seed；依赖：__future__, argparse, backend, cache, dataclasses, json, numpy, pandas, pathlib, platform, scipy, source, time, typing；文件字面量：static_spectrum_*.npz, fit_results.csv, multistart_results.csv, case_summary.csv, level_summary.csv, sampling_audit.csv, fit_summary.json, v9_gpu_resu（完整I/O见源码） | 研究/工具源码；`93f4983d7ac4` |
| [gpu_acc/v9_gpu/source.py](../../work/02_analysis_code/gpu_acc/v9_gpu/source.py) | 历史CPU源模型封装/冻结依赖适配（静态源码/接口归类，未新增运行认证）<br>源码说明：Load the frozen formal V9 inversion without modifying it. | 接口：source_path, source_sha256, load_v9_module；依赖：__future__, functools, hashlib, importlib, pathlib, sys, types | 研究/工具源码；`4d128780a32d` |
### gpu_acc

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [gpu_acc/watch_and_collect_v9.ps1](../../work/02_analysis_code/gpu_acc/watch_and_collect_v9.ps1) | 回收任务结果/日志并整理摘要（静态源码/接口归类，未新增运行认证） | 文件字面量：${RemoteAlias}:$RemoteRun/machine_info.json, v9_gpu_results.json（完整I/O见源码） | 研究/工具源码；`ae5e1bf4d915` |
### height_identifiability_20260915

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [height_identifiability_20260915/audit_outputs.py](../../work/02_analysis_code/height_identifiability_20260915/audit_outputs.py) | 交付文件/来源/结果完整性审计（名称与接口推断，非运行认证）<br>源码说明：Audit persisted final spectra, source preservation, bounds and coverage records. | 接口：read, main；CLI：--input-dir, --report, --coverage, --search；依赖：argparse, csv, json, model, numpy, pathlib, run, scipy；文件字面量：design_manifest.json, largest_verified_witnesses.json, _pair.json, _spectra.npz, _full_residual.csv, coverage_manifest.json, coverage_cases.json, *_gl（完整I/O见源码） | 研究/工具源码；`170583860dc6` |
| [height_identifiability_20260915/composite_pairs.py](../../work/02_analysis_code/height_identifiability_20260915/composite_pairs.py) | 源码用途：Combine a verified spectral ambiguity with the exact coordinate gauge. No optimization or relaxed likelihood threshold. Spatial averaging is checked afresh; it is not assumed to preserve the material-only spectral distance.（静态源码/接口归类，未新增运行认证）<br>源码说明：Combine a verified spectral ambiguity with the exact coordinate gauge. No optimization or relaxed likelihood threshold. Spatial averaging is checked afresh; it is not assumed to preserve the material-only spectral distance. | 接口：main；CLI：--input, --material, --output, --threads；依赖：argparse, json, model, numpy, pathlib, run；文件字面量：composite_summary.json, backend.json（完整I/O见源码） | 研究/工具源码；`faf0551b5c03` |
| [height_identifiability_20260915/constructive.py](../../work/02_analysis_code/height_identifiability_20260915/constructive.py) | 源码用途：Independent CPU witnesses; not a duplicate global GPU production run.（静态源码/接口归类，未新增运行认证）<br>源码说明：Independent CPU witnesses; not a duplicate global GPU production run. | 接口：main；CLI：--input, --output；依赖：argparse, json, numpy, pathlib, run；文件字面量：constructive_summary.json（完整I/O见源码） | 研究/工具源码；`5c0d6e0b35ba` |
| [height_identifiability_20260915/cpu_kernels.py](../../work/02_analysis_code/height_identifiability_20260915/cpu_kernels.py) | 源码用途：Float64/complex128 CPU batching, exactly the same fixed-grid TMM and ILS. The ILS is evaluated at the two grid nodes needed by each reported pixel, rather than materializing unused convolved grid nodes. The Gaussian stencil, physi（静态源码/接口归类，未新增运行认证）<br>源码说明：Float64/complex128 CPU batching, exactly the same fixed-grid TMM and ILS. The ILS is evaluated at the two grid nodes needed by each reported pixel, rather than materializing unused convolved grid nodes. The Gaussian stencil, physi | 接口：adm, combine, avg_gap, raw_batch, response_batch, configure, predict；依赖：cmath, math, numba, numpy | 研究/工具源码；`8cbb012b6ca7` |
| [height_identifiability_20260915/export_search_pairs.py](../../work/02_analysis_code/height_identifiability_20260915/export_search_pairs.py) | 候选解搜索（静态源码/接口归类，未新增运行认证）<br>源码说明：Preserve full spectra for all nuisance-stage globally discovered local fits. | 接口：main；CLI：--input, --search, --output；依赖：argparse, json, numpy, pathlib, run；文件字面量：*_global.json, _svd.json, global_pair_summary.json（完整I/O见源码） | 研究/工具源码；`d106193022f8` |
| [height_identifiability_20260915/gauge_curve.py](../../work/02_analysis_code/height_identifiability_20260915/gauge_curve.py) | 源码用途：Direct full-spectrum check of the continuous coordinate/reference gauge.（静态源码/接口归类，未新增运行认证）<br>源码说明：Direct full-spectrum check of the continuous coordinate/reference gauge. | 接口：main；CLI：--input, --pairs, --output；依赖：argparse, json, model, numpy, pathlib, run；文件字面量：continuous_height_support.csv, continuous_height_support_spectra.npz, continuous_gauge_proof.json（完整I/O见源码） | 研究/工具源码；`8aba71c81c2b` |
| [height_identifiability_20260915/geometry_coverage.py](../../work/02_analysis_code/height_identifiability_20260915/geometry_coverage.py) | 结构几何/光路计算（静态源码/接口归类，未新增运行认证）<br>源码说明：Conditional geometry coverage with exact-gauge membership before refitting. The unrestricted inversion is unchanged. At the evaluation-only true height, try the analytically identical spectrum obtained by trading ROI center and re | 接口：main；CLI：--input, --search, --output, --count, --threads；依赖：argparse, json, numpy, pathlib, run, scipy, time；文件字面量：geometry_00_coverage_seed.json, coverage_manifest.json, coverage_cases.json（完整I/O见源码） | 研究/工具源码；`44981af8e1e1` |
| [height_identifiability_20260915/grid_check.py](../../work/02_analysis_code/height_identifiability_20260915/grid_check.py) | 针对性数值或接口核查（静态源码/接口归类，未新增运行认证）<br>源码说明：Numerical grid convergence only; formal production grid remains unchanged. | 接口：main；CLI：--input, --output；依赖：argparse, copy, json, model, numpy, pathlib, run | 研究/工具源码；`482c97221bf0` |
| [height_identifiability_20260915/guard_pairs.py](../../work/02_analysis_code/height_identifiability_20260915/guard_pairs.py) | 源码用途：Retain witnesses feasible on all three internal grids with no relaxed cutoff.（静态源码/接口归类，未新增运行认证）<br>源码说明：Retain witnesses feasible on all three internal grids with no relaxed cutoff. | 接口：main；CLI：--input, --summary, --output, --threads；依赖：argparse, copy, json, model, numpy, pathlib, run；文件字面量：guarded_witnesses.json（完整I/O见源码） | 研究/工具源码；`0b32db17199f` |
| [height_identifiability_20260915/guard_profile.py](../../work/02_analysis_code/height_identifiability_20260915/guard_profile.py) | 源码用途：Verify feasible support endpoints after a stopped profile optimization. These are candidate support points relative to the found minimum, NOT certified profile extrema or calibrated 95% confidence intervals.（静态源码/接口归类，未新增运行认证）<br>源码说明：Verify feasible support endpoints after a stopped profile optimization. These are candidate support points relative to the found minimum, NOT certified profile extrema or calibrated 95% confidence intervals. | 接口：read, main；CLI：--input, --profile, --search, --coverage, --output；依赖：argparse, json, numpy, pathlib, run, scipy；文件字面量：representative_profile_intervals.json, _00_coverage_seed.json, coverage_cases.json, candidate_support_path.csv, candidate_support_segment.json（完整I/O见源码） | 研究/工具源码；`1889002e1270` |
| [height_identifiability_20260915/model.py](../../work/02_analysis_code/height_identifiability_20260915/model.py) | 模型定义/计算（静态源码/接口归类，未新增运行认证）<br>源码说明：Height identifiability: unchanged V18 limit and explicit bounded extensions. All thicknesses and the reference-delay equivalent are nm. Angles remain separate: alpha is the frozen RefReflector incidence; beta is a local-gap wedge  | 接口：freeze_parameters, Model；依赖：__future__, numpy, pathlib, scipy, sys, time, v16_optimizer | 研究/工具源码；`bdee4550cd39` |
| [height_identifiability_20260915/profile_intervals.py](../../work/02_analysis_code/height_identifiability_20260915/profile_intervals.py) | 源码用途：Representative noisy-data nonlinear height support intervals (local branch). Coverage for all 50 draws is checked separately by the fixed-true-height LR test. These representative endpoints are not claimed to enumerate every disco（静态源码/接口归类，未新增运行认证）<br>源码说明：Representative noisy-data nonlinear height support intervals (local branch). Coverage for all 50 draws is checked separately by the fixed-true-height LR test. These representative endpoints are not claimed to enumerate every disco | 接口：main；CLI：--input, --search, --output, --threads, --coverage-root, --stages, --maxiter；依赖：argparse, json, numpy, pathlib, run, scipy, time；文件字面量：coverage_cases.json, _00_coverage_seed.json, representative_profile_intervals.json, backend.json（完整I/O见源码） | 研究/工具源码；`64208506afed` |
| [height_identifiability_20260915/recover_trace.py](../../work/02_analysis_code/height_identifiability_20260915/recover_trace.py) | 源码用途：Export near-feasible stopped pair-search iterates for independent grid guarding. These raw candidates are explicitly NOT accepted results until guard_pairs.py rechecks the complete spectra on all three grids and, if needed, contra（静态源码/接口归类，未新增运行认证）<br>源码说明：Export near-feasible stopped pair-search iterates for independent grid guarding. These raw candidates are explicitly NOT accepted results until guard_pairs.py rechecks the complete spectra on all three grids and, if needed, contra | 接口：main；CLI：--input, --traces, --output；依赖：argparse, json, numpy, pathlib, run；文件字面量：near_feasible_trace_candidates.json（完整I/O见源码） | 研究/工具源码；`790f8eb57d8e` |
| [height_identifiability_20260915/refine_pairs.py](../../work/02_analysis_code/height_identifiability_20260915/refine_pairs.py) | 源码用途：Both members of a counterexample may move: bounded nonlinear pair search. This complements fixed-anchor support searches. Feasible results certify lower bounds on Dh, even if the optimizer cannot certify a global optimum.（静态源码/接口归类，未新增运行认证）<br>源码说明：Both members of a counterexample may move: bounded nonlinear pair search. This complements fixed-anchor support searches. Feasible results certify lower bounds on Dh, even if the optimizer cannot certify a global optimum. | 接口：refine, main；CLI：--input, --search-dir, --output, --device, --threads, --chunk, --maxiter, --stages；依赖：argparse, json, numpy, pathlib, run, scipy, time；文件字面量：_optimization.json, _trace.json, search_summary.json, constructive_summary.json, joint_pair_summary.json, backend.json（完整I/O见源码） | 研究/工具源码；`3b5532536aea` |
| [height_identifiability_20260915/run.py](../../work/02_analysis_code/height_identifiability_20260915/run.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Reproducible strict-TMM bounded height ambiguity search (not a new fitter). Searches produce feasible witnesses/lower bounds, never certified global upper bounds. Coverage is conditional local profile-likelihood coverage after a s | 接口：safe, dump, sha, csvout, progress, prepare, inputs, sanity, Fit, global_search …；CLI：--input, --output, --device, --chunk, --threads, --cases, --global-iterations, --slabs, --coverage；依赖：__future__, argparse, csv, hashlib, json, model, numpy, os, pathlib, platform, scipy, sys, time, traceback；文件字面量：*.npz, input.npz, design_manifest.json, sanity.json, _global.json, _global_archive.npz, _endpoint.json, _pair.json, _spectra.npz, _full_residual.csv, （完整I/O见源码） | 研究/工具源码；`554a9a609caa` |
| [height_identifiability_20260915/run_gpu.sh](../../work/02_analysis_code/height_identifiability_20260915/run_gpu.sh) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | Slurm：--gpus=1; --partition=gpu_5090; --cpus-per-task=8; --time=03:00:00; --job-name=height_id_3levels; --output=height_id_slurm_%j.out; --error=height_id_slurm_%j.err；Python入口：run.py；文件字面量：$TASK_DIR/input.npz（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`cd5a8e4f0470` |
| [height_identifiability_20260915/selective_coverage.py](../../work/02_analysis_code/height_identifiability_20260915/selective_coverage.py) | 源码用途：Run independently saved, branch-conditional coverage for one completed stage. This makes detector-noise coverage resumable without repeating global searches. The unchanged run.coverage routine and 150-evaluation local budgets are（静态源码/接口归类，未新增运行认证）<br>源码说明：Run independently saved, branch-conditional coverage for one completed stage. This makes detector-noise coverage resumable without repeating global searches. The unchanged run.coverage routine and 150-evaluation local budgets are  | 接口：main；CLI：--input, --search, --output, --stage, --count, --threads；依赖：argparse, json, pathlib, run, time；文件字面量：_00_coverage_seed.json, coverage_manifest.json（完整I/O见源码） | 研究/工具源码；`0e84760b465b` |
| [height_identifiability_20260915/stage_search.py](../../work/02_analysis_code/height_identifiability_20260915/stage_search.py) | 候选解搜索（静态源码/接口归类，未新增运行认证）<br>源码说明：One full-bounds nuisance-stage search, reusing completed global work if present. After nonuniqueness has already been disproved constructively, this bounded search checks distant spectral basins; it does not claim a maximum certif | 接口：main；CLI：--input, --output, --stage, --reuse-global, --threads, --global-iterations；依赖：argparse, json, numpy, os, pathlib, run, time；文件字面量：_svd.json, stage_manifest.json, _global.json, _coverage_seed.json（完整I/O见源码） | 研究/工具源码；`46c5c797a252` |
| [height_identifiability_20260915/summarize.py](../../work/02_analysis_code/height_identifiability_20260915/summarize.py) | 已有算例结果汇总（静态源码/接口归类，未新增运行认证）<br>源码说明：Aggregate persisted witnesses and diagnostics; never infer completion from exit alone. | 接口：read, main；CLI：--search, --constructive, --joint, --extra, --coverage-root, --global-extra, --require-grid-guard, --output；依赖：argparse, json, matplotlib, numpy, pathlib, run, scipy；文件字面量：*_pair.json, guarded_witnesses.json, pair_grid_audit.json, all_witnesses.csv, largest_verified_witnesses.json, height_separation_summary.png, _pair.js（完整I/O见源码） | 研究/工具源码；`625d273a6044` |
| [height_identifiability_20260915/verify_pair_grids.py](../../work/02_analysis_code/height_identifiability_20260915/verify_pair_grids.py) | 接口或结果验证（名称与接口推断，非运行认证）<br>源码说明：Re-evaluate actual counterexamples at 0.002/0.001/0.0005 nm grids. | 接口：main；CLI：--input, --summaries, --output, --threads；依赖：argparse, copy, json, model, numpy, pathlib, run | 研究/工具源码；`d353d93a524e` |
### 根目录独立脚本

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [metrology_information_20260914.py](../../work/02_analysis_code/metrology_information_20260914.py) | 参数信息量/可辨识性分析（静态源码/接口归类，未新增运行认证）<br>源码说明：Declared local uncertainty budgets and gauge tests; no accuracy forecast. | 接口：jn, main；CLI：--output；依赖：argparse, json, metrology_validation_20260914, metrology_wedge_fits_20260914, numpy, pathlib；文件字面量：*.npz, joint_wavelength_material_information.json, tilt_local_uncertainty.json, known_step_scale_budget.csv, manifest.json（完整I/O见源码） | 研究/工具源码；`daca8fb1d7b6` |
| [metrology_transfer_budget_20260914.py](../../work/02_analysis_code/metrology_transfer_budget_20260914.py) | 源码用途：Deterministic calibration-transfer sensitivities, not a residual ensemble.（静态源码/接口归类，未新增运行认证）<br>源码说明：Deterministic calibration-transfer sensitivities, not a residual ensemble. | 接口：main；CLI：--output；依赖：argparse, json, metrology_validation_20260914, numpy, pathlib；文件字面量：*.npz, wavelength_transfer_modes.csv, manifest.json（完整I/O见源码） | 研究/工具源码；`a589c262ee0b` |
| [metrology_validation_20260914.py](../../work/02_analysis_code/metrology_validation_20260914.py) | 源码用途：Independent, local metrology diagnostics; does not change V18--V20. All lengths passed to DiagnosticModel are nm. This is NOT a replacement production generator: known-material calibration uses the parallel limiting case; wedge ca（静态源码/接口归类，未新增运行认证）<br>源码说明：Independent, local metrology diagnostics; does not change V18--V20. All lengths passed to DiagnosticModel are nm. This is NOT a replacement production generator: known-material calibration uses the parallel limiting case; wedge ca | 接口：digest, dump, table, material_n, DiagnosticModel, model_checks, wedge_analysis, environment_analysis, ReferenceCalibration, fit_structure …；CLI：--output, --count, --skip-calibration；依赖：__future__, argparse, csv, hashlib, importlib, json, matplotlib, numpy, pathlib, scipy, sys, time；文件字面量：wedge_visibility.csv, wedge_spectra.npz, wedge_diagnostics.png, environment_budget.csv, calibration_fit_cases.json, calibration_curve_metrics.csv, cal（完整I/O见源码） | 研究/工具源码；`2f4fb9fa3363` |
| [metrology_wedge_fits_20260914.py](../../work/02_analysis_code/metrology_wedge_fits_20260914.py) | 源码用途：Paired noiseless local inversions for an explicitly limited wedge model.（静态源码/接口归类，未新增运行认证）<br>源码说明：Paired noiseless local inversions for an explicitly limited wedge model. | 接口：WedgeModel, main；CLI：--output；依赖：argparse, json, metrology_validation_20260914, numpy, pathlib, time；文件字面量：*.npz, jacobian_checks.json, wedge_fit_cases.json, wedge_fit_table.csv, manifest.json（完整I/O见源码） | 研究/工具源码；`96f2fdaff9c9` |
### multi_roi_gpu_20261010

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [multi_roi_gpu_20261010/backend.py](../../work/02_analysis_code/multi_roi_gpu_20261010/backend.py) | 设备驻留的二维空间光谱、仪器响应、插值及有限差分Jacobian<br>源码说明：Resident double-precision spatial + five-ROI + strict ILS backend. NumPy mode is an explicit adapter diagnostic, never a GPU fallback. Spatial nodes execute sequentially to bound VRAM; path/component transforms are batched. | 接口：cpu_web, NotAKnotSpline, SpatialBackend；依赖：importlib, numpy, pathlib, source_bridge, sys；文件字面量：node_{i:04d}.npz（完整I/O见源码） | 研究/工具源码；`b753d537127a` |
| [multi_roi_gpu_20261010/deploy_bundle.py](../../work/02_analysis_code/multi_roi_gpu_20261010/deploy_bundle.py) | 源码用途：Non-destructive explicit allowlist bundle; excludes environments/big datasets.（静态源码/接口归类，未新增运行认证）<br>源码说明：Non-destructive explicit allowlist bundle; excludes environments/big datasets. | 接口：main；CLI：--output；依赖：argparse, hashlib, json, pathlib, source_bridge, zipfile；文件字面量：generation.json, spatial_{key}.npz, nodes_{key}/configuration.json, observations.npz, deployment_manifest.json（完整I/O见源码） | 研究/工具源码；`28884d1ca0d4` |
| [multi_roi_gpu_20261010/explore_contract.py](../../work/02_analysis_code/multi_roi_gpu_20261010/explore_contract.py) | 计算数组/优化器/仪器接口合同与一致性约定（静态源码/接口归类，未新增运行认证）<br>源码说明：Conservative exploration safety policy, NOT numerical qualification. | 接口：resource_policy；依赖：math | 研究/工具源码；`7a2c354ac577` |
| [multi_roi_gpu_20261010/inverse.py](../../work/02_analysis_code/multi_roi_gpu_20261010/inverse.py) | 反演候选搜索、局部优化与参数恢复；具体模型见下列源码接口<br>源码说明：Same finite proxy search + candidate-specific spatial defect correction. This preserves the current scientific inversion, not a new DE certification. All proxy and exact physical evaluations, response and residual construction run | 接口：fit_proxy, search, refine；依赖：json, numpy, pathlib, scipy；文件字面量：_iterations.json, _spectra.npz（完整I/O见源码） | 研究/工具源码；`895a2487d826` |
| [multi_roi_gpu_20261010/qualification.sbatch](../../work/02_analysis_code/multi_roi_gpu_20261010/qualification.sbatch) | GPU数值资格检查（名称与接口推断，非运行认证）<br>源码说明：Supply cluster-specific partition/account and initialized Python environment at submission. This template does NOT submit, sync or install automatically. | Slurm：--job-name=roi-gpu-closure; --gres=gpu:1; --cpus-per-task=2; --mem=16G; --time=04:00:00; --output=roi_gpu_%j.out; --error=roi_gpu_%j.err；Python入口："$CODE/run_gpu.py, "$CODE/validate_gpu.py | 研究/工具源码；Shell/集群入口，非数值核；`4dd72aae3b64` |
| [multi_roi_gpu_20261010/remote_invert.sbatch](../../work/02_analysis_code/multi_roi_gpu_20261010/remote_invert.sbatch) | 辅助接口模块：Slurm：--job-name=multi-roi-gpu-inverse; --partition=gpu_5090; --gres=gpu:1; --cpus-per-task=8; --time=04:00:00; --output=multi_roi_inverse_%j.out; --error=multi_roi_inverse_%j.err；文件字面量：INVERSE_FINISHED=$RESULT/summary.json（完整I/O见源码）（静态源码/接口归类，未新增运行认证） | Slurm：--job-name=multi-roi-gpu-inverse; --partition=gpu_5090; --gres=gpu:1; --cpus-per-task=8; --time=04:00:00; --output=multi_roi_inverse_%j.out; --error=multi_roi_inverse_%j.err；文件字面量：INVERSE_FINISHED=$RESULT/summary.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`74e6b5befb5f` |
| [multi_roi_gpu_20261010/remote_qualify.sbatch](../../work/02_analysis_code/multi_roi_gpu_20261010/remote_qualify.sbatch) | 源码用途：Login-node /tmp is full and persistent quota is small. Install only into an isolated compute-node temporary venv from the explicit offline wheelhouse. Keep this directory for diagnosis; no automatic deletion of user files.（静态源码/接口归类，未新增运行认证）<br>源码说明：Login-node /tmp is full and persistent quota is small. Install only into an isolated compute-node temporary venv from the explicit offline wheelhouse. Keep this directory for diagnosis; no automatic deletion of user files. | Slurm：--job-name=multi-roi-gpu-qual; --partition=gpu_5090; --gres=gpu:1; --cpus-per-task=8; --time=04:00:00; --output=multi_roi_gpu_%j.out; --error=multi_roi_gpu_%j.err；文件字面量：deployment_manifest.json, $RESULT/qualification.json, QUALIFICATION_FINISHED=$RESULT/qualification.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`6526c241ab17` |
| [multi_roi_gpu_20261010/remote_tmm.sbatch](../../work/02_analysis_code/multi_roi_gpu_20261010/remote_tmm.sbatch) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证） | Slurm：--job-name=multi-roi-tmm-only; --partition=gpu_5090; --gres=gpu:1; --cpus-per-task=8; --time=01:00:00; --output=multi_roi_tmm_%j.out; --error=multi_roi_tmm_%j.err | 研究/工具源码；Shell/集群入口，非数值核；`81dec1b12f2e` |
| [multi_roi_gpu_20261010/run_gpu.py](../../work/02_analysis_code/multi_roi_gpu_20261010/run_gpu.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Independent GPU runner. Never writes into or resumes the active CPU output. | 接口：fingerprint, main；CLI：--config, --parameters, --observations, --qualification, --output, --device, --checkpoint-dir；依赖：argparse, hashlib, json, numpy, pathlib, source_bridge, time；文件字面量：contract.json, progress.json, manifest.json, spectrum.npz, global_profile.npz, search.json, rival_{i}.npz, summary.json（完整I/O见源码） | 研究/工具源码；`b76dd52f81e0` |
| [multi_roi_gpu_20261010/run_gpu_explore.py](../../work/02_analysis_code/multi_roi_gpu_20261010/run_gpu_explore.py) | 按探索配置运行远程GPU空间光谱生成，保留未验证标记<br>源码说明：Unqualified configurations: forward only, pinned physical core unchanged. | 接口：ExplorationSpatialBackend, execute；CLI：--config, --qualification, --output；依赖：argparse, backend, explore_contract, hashlib, json, numpy, pathlib, source_bridge, sys, time；文件字面量：progress.json, manifest.json, spectrum.npz, summary.json（完整I/O见源码） | 研究/工具源码；`3645e103ac54` |
| [multi_roi_gpu_20261010/run_tmm_explore_inverse.py](../../work/02_analysis_code/multi_roi_gpu_20261010/run_tmm_explore_inverse.py) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证）<br>源码说明：Unqualified-config TMM fitting, separate from the frozen qualified route. | 接口：execute；CLI：--checkpoint-dir；依赖：argparse, backend, hashlib, inverse, json, numpy, pathlib, scipy, source_bridge, time；文件字面量：progress.json, joint_spectra.npz, global_profile.npz, search.json, manifest.json, summary.json（完整I/O见源码） | 研究/工具源码；`c73fddeddfa1` |
| [multi_roi_gpu_20261010/run_tmm_high_tilt_inverse.py](../../work/02_analysis_code/multi_roi_gpu_20261010/run_tmm_high_tilt_inverse.py) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证）<br>源码说明：Explicitly unqualified high-tilt known-film TMM-only inverse exploration. This runner is isolated per web job. It never changes the pinned spatial inverse bounds or invokes the full spatial forward model. | 接口：execute；CLI：--checkpoint-dir；依赖：argparse, backend, hashlib, itertools, json, numpy, pathlib, scipy, source_bridge, sys, time；文件字面量：progress.json, joint_spectra.npz, global_profile.npz, search.json, manifest.json, summary.json（完整I/O见源码） | 研究/工具源码；`c1476acaac9b` |
| [multi_roi_gpu_20261010/run_tmm_inverse.py](../../work/02_analysis_code/multi_roi_gpu_20261010/run_tmm_inverse.py) | 已知膜层三参数TMM-only盲候选搜索、严格ILS局部拟合及竞争解输出<br>源码说明：Fast TMM/local-gap ROI inverse ONLY. Never calls spatial propagation. This is the qualified analytic proxy promoted to an explicitly approximate inverse model, not the full model renamed. Shared films known, local gap L0+x*tan(bet | 接口：execute；CLI：--config, --observations, --output, --qualification, --checkpoint-dir, --backend；依赖：argparse, backend, hashlib, inverse, json, numpy, pathlib, run_gpu, source_bridge, time；文件字面量：progress.json, joint_spectra.npz, global_profile.npz, search.json, manifest.json, summary.json（完整I/O见源码） | 研究/工具源码；`584ef5d2f6c7` |
| [multi_roi_gpu_20261010/source_bridge.py](../../work/02_analysis_code/multi_roi_gpu_20261010/source_bridge.py) | 冻结CPU源码适配为CuPy/cuFINUFFT接口，校验来源与设备数组<br>源码说明：Execute hash-pinned equations with an explicit NumPy/CuPy namespace. Only named function/class AST nodes are compiled; no source-module imports, global output paths or main routines execute. This is a backend adapter, not a silent | 接口：verify_sources, gpu_source_hashes, ArrayNamespace, NufftNamespace, load_nodes, build_equations, availability；依赖：ast, functools, hashlib, numpy, pathlib, types | 研究/工具源码；`75f9235f0aad` |
| [multi_roi_gpu_20261010/test_web_resource_policy.py](../../work/02_analysis_code/multi_roi_gpu_20261010/test_web_resource_policy.py) | 历史CPU源模型封装/冻结依赖适配（静态源码/接口归类，未新增运行认证）<br>源码说明：Offline API/script contract tests: no SSH submissions or simulations. | 接口：resources, capture；依赖：importlib, io, json, numpy, os, pathlib, remote_tasks, sys, web_gpu_policy；文件字面量：/device_qualification.json, test.npz（完整I/O见源码） | 研究/工具源码；`5af33abbf1ce` |
| [multi_roi_gpu_20261010/update_web_resource_policy.py](../../work/02_analysis_code/multi_roi_gpu_20261010/update_web_resource_policy.py) | 历史CPU源模型封装/冻结依赖适配（静态源码/接口归类，未新增运行认证）<br>源码说明：Mechanical upgrade of the two web adapters, not frozen physical kernels. | 接口：replace；依赖：pathlib；文件字面量：/device_qualification.json, device_qualification.json（完整I/O见源码） | 研究/工具源码；`40a830cf00be` |
| [multi_roi_gpu_20261010/update_web_resource_selection.py](../../work/02_analysis_code/multi_roi_gpu_20261010/update_web_resource_selection.py) | 历史CPU源模型封装/冻结依赖适配（静态源码/接口归类，未新增运行认证） | 依赖：pathlib | 研究/工具源码；`f34518ccd139` |
| [multi_roi_gpu_20261010/validate_gpu.py](../../work/02_analysis_code/multi_roi_gpu_20261010/validate_gpu.py) | CPU/GPU物理、仪器与数组接口一致性资格检查<br>源码说明：Explicit diagnostic / CUDA qualification. No silent emulation of CUDA. Production closure tolerances are backend agreement targets, not noise sigma or a replacement for the separate physical discretization convergence gate. | 接口：error, transform_checks, diagnostic, qualify, main；CLI：--config, --reference-cache, --output；依赖：argparse, backend, faulthandler, json, numpy, pathlib, run_gpu, scipy, source_bridge, time；文件字面量：configuration.json（完整I/O见源码） | 研究/工具源码；`4317610d943b` |
| [multi_roi_gpu_20261010/web_device_gate.py](../../work/02_analysis_code/multi_roi_gpu_20261010/web_device_gate.py) | 源码用途：Per-allocation device transfer gate; never alter the archived 5090 gate.（静态源码/接口归类，未新增运行认证）<br>源码说明：Per-allocation device transfer gate; never alter the archived 5090 gate. | 接口：prepare；CLI：--original, --output, --code；依赖：argparse, json, pathlib, sys；文件字面量：device_transfer_checks.json（完整I/O见源码） | 研究/工具源码；`32393e7d1435` |
| [multi_roi_gpu_20261010/web_gpu_policy.py](../../work/02_analysis_code/multi_roi_gpu_20261010/web_gpu_policy.py) | 源码用途：Resource availability selection for a cluster rejecting multi-partition jobs.（静态源码/接口归类，未新增运行认证）<br>源码说明：Resource availability selection for a cluster rejecting multi-partition jobs. | 接口：validate_gpu_policy, choose_partition, transfer_pending；依赖：re | 研究/工具源码；`aa4bc24a3293` |
### multi_roi_known_film_fullband_20261009

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [multi_roi_known_film_fullband_20261009/launch_restart_20261010.py](../../work/02_analysis_code/multi_roi_known_film_fullband_20261009/launch_restart_20261010.py) | 源码用途：Independent process supervisor; does not change simulation equations/settings.（静态源码/接口归类，未新增运行认证）<br>源码说明：Independent process supervisor; does not change simulation equations/settings. | 接口：save, main；依赖：datetime, hashlib, json, os, pathlib, subprocess, sys, time, traceback；文件字面量：launcher_restart_{STAMP}.json（完整I/O见源码） | 研究/工具源码；`942529e350f4` |
| [multi_roi_known_film_fullband_20261009/report.py](../../work/02_analysis_code/multi_roi_known_film_fullband_20261009/report.py) | 读取保存产物并汇总阶段报告（静态源码/接口归类，未新增运行认证）<br>源码说明：Generate a result report only after a persisted fullband summary exists. | 接口：main；依赖：json, matplotlib, numpy, pathlib；文件字面量：summary.json, observations.npz, joint_fullband_spectra.npz, fixed_coarse_L_fullband_spectra.npz, fullband_spectra_residuals.png（完整I/O见源码） | 研究/工具源码；`869a4e4f898d` |
| [multi_roi_known_film_fullband_20261009/run.py](../../work/02_analysis_code/multi_roi_known_film_fullband_20261009/run.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Continuous 200-600 nm, five-ROI, known-film inverse verification. Reuses the unchanged pilot equations, not its fitted parameters or observations. Every final spatial candidate is evaluated across the entire continuous band. Run t | 接口：Tee, save, progress, spatial_config, spatial_cache_key, compatible_manifest, FullBand, numerical_gate, fitted, main；依赖：hashlib, importlib, json, numpy, pathlib, scipy, sys, time, traceback；文件字面量：progress.json, cache_index_repair_20261010.json, configuration.json, node_{i:04d}.npz, numerical_gate.json, manifest.json, generation.json, observatio（完整I/O见源码） | 研究/工具源码；`07ca2093f407` |
| [multi_roi_known_film_fullband_20261009/run_before_cache_fix_20261010.py](../../work/02_analysis_code/multi_roi_known_film_fullband_20261009/run_before_cache_fix_20261010.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Continuous 200-600 nm, five-ROI, known-film inverse verification. Reuses the unchanged pilot equations, not its fitted parameters or observations. Every final spatial candidate is evaluated across the entire continuous band. Run t | 接口：Tee, save, progress, FullBand, numerical_gate, fitted, main；依赖：hashlib, importlib, json, numpy, pathlib, scipy, sys, time, traceback；文件字面量：progress.json, configuration.json, node_{i:04d}.npz, numerical_gate.json, manifest.json, generation.json, observations.npz, search.json, global_profil（完整I/O见源码） | 研究/工具源码；`50d814795c70` |
| [multi_roi_known_film_fullband_20261009/smoke.py](../../work/02_analysis_code/multi_roi_known_film_fullband_20261009/smoke.py) | 最小运行/接口测试（名称与接口推断，非运行认证）<br>源码说明：Short-array regression of new blocked reconstruction, without disturbing the running task. | 依赖：hashlib, json, numpy, pathlib, run, scipy；文件字面量：blocked_reconstruction_smoke.json（完整I/O见源码） | 研究/工具源码；`62da30e7fff7` |
| [multi_roi_known_film_fullband_20261009/verify_cache_fix_20261010.py](../../work/02_analysis_code/multi_roi_known_film_fullband_20261009/verify_cache_fix_20261010.py) | 接口或结果验证（名称与接口推断，非运行认证）<br>源码说明：Validate the narrowly scoped cache repair and preserve original manifest. | 接口：digest；依赖：hashlib, json, numpy, pathlib, run；文件字面量：manifest.json, node_*.npz, observations.npz, generation.json, cache_index_repair_20261010.json（完整I/O见源码） | 研究/工具源码；`29e26691069c` |
### multi_roi_known_film_inverse_20261009

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [multi_roi_known_film_inverse_20261009/check_density.py](../../work/02_analysis_code/multi_roi_known_film_inverse_20261009/check_density.py) | 针对性数值或接口核查（静态源码/接口归类，未新增运行认证）<br>源码说明：Additional pupil/ROI integration refinement for this generation geometry. | 依赖：json, numpy, run；文件字面量：generation.json, integration_density_gate.json（完整I/O见源码） | 研究/工具源码；`87dacfde414b` |
| [multi_roi_known_film_inverse_20261009/check_spectral_nodes.py](../../work/02_analysis_code/multi_roi_known_film_inverse_20261009/check_spectral_nodes.py) | 针对性数值或接口核查（静态源码/接口归类，未新增运行认证）<br>源码说明：Independent raw spatial holdouts for the exact pilot configuration. | 接口：main；依赖：hashlib, json, numpy, run, scipy；文件字面量：generation.json, spectral_node_gate.json（完整I/O见源码） | 研究/工具源码；`81b232a3d371` |
| [multi_roi_known_film_inverse_20261009/plot_results.py](../../work/02_analysis_code/multi_roi_known_film_inverse_20261009/plot_results.py) | 已有结果可视化/统计图生成（名称与接口推断，非运行认证）<br>源码说明：Plot persisted outputs, without running optical simulations. | 接口：main；依赖：json, matplotlib, numpy, pathlib；文件字面量：summary.json, observations.npz, joint_spectra.npz, fixed_coarse_L_spectra.npz, rival_{i}_spectra.npz, spectra_and_residuals.png, global_profile.npz, s（完整I/O见源码） | 研究/工具源码；`d7c05cb8bdb6` |
| [multi_roi_known_film_inverse_20261009/run.py](../../work/02_analysis_code/multi_roi_known_film_inverse_20261009/run.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Known-film blind-start pilot. Proxy search, actual spatial residual iteration. No truth geometry is passed to search(), refine(), or fixed_gap_fit(). Sparse, widely separated spectral windows are not a fullband certificate. | 接口：save, config, Window, joined, proxy_fit, search, refine, main；依赖：hashlib, interfaces, json, numpy, pathlib, scipy, simulator, sys, time；文件字面量：global_profile.npz, search.json, _iterations.json, _spectra.npz, observations.npz, generation.json, summary.json（完整I/O见源码） | 研究/工具源码；`f2ac2dc5589e` |
### multi_roi_stage3_20261011

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [multi_roi_stage3_20261011/invert_blind.py](../../work/02_analysis_code/multi_roi_stage3_20261011/invert_blind.py) | 源码用途：New callback qualification followed by a finite-budget unknown-film pilot. Only observations.npz enters inversion. No generation.json, previous recovered parameters or truth initialization. A finite search is NOT global uniqueness（静态源码/接口归类，未新增运行认证）<br>源码说明：New callback qualification followed by a finite-budget unknown-film pilot. Only observations.npz enters inversion. No generation.json, previous recovered parameters or truth initialization. A finite search is NOT global uniqueness | 接口：save, qualify, main；CLI：--observations, --output, --generations, --local-nfev, --seed；依赖：argparse, hashlib, json, numpy, pathlib, scipy, source_bridge, sys, time, unknown_backend；文件字面量：qualification.json, progress.json, manifest.json, initialization.npz, global.json, local_candidates.json, joint_spectra.npz, summary.json（完整I/O见源码） | 研究/工具源码；`d79460acb775` |
| [multi_roi_stage3_20261011/remote_stage3.sbatch](../../work/02_analysis_code/multi_roi_stage3_20261011/remote_stage3.sbatch) | 辅助接口模块：Slurm：--job-name=roi-stage3-blind; --partition=gpu_5090; --gres=gpu:1; --cpus-per-task=8; --time=04:00:00; --output=stage3_%j.out; --error=stage3_%j.err（静态源码/接口归类，未新增运行认证） | Slurm：--job-name=roi-stage3-blind; --partition=gpu_5090; --gres=gpu:1; --cpus-per-task=8; --time=04:00:00; --output=stage3_%j.out; --error=stage3_%j.err | 研究/工具源码；Shell/集群入口，非数值核；`50b1a11b64c6` |
| [multi_roi_stage3_20261011/run_batch.py](../../work/02_analysis_code/multi_roi_stage3_20261011/run_batch.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Independent spatial observations, truth-isolated blind inverse subprocesses. No truth/config enters invert_blind. Finite cases/search are not uniqueness. | 接口：ShiftedROI, capture_wavelength, score, run_inverse, main；CLI：--output；依赖：argparse, backend, hashlib, json, numpy, pathlib, run_stage2, source_bridge, subprocess, sys, time, unknown_backend；文件字面量：summary.json, joint_spectra.npz, progress.json, baseline_manifest.json, manifest.json, generation.json, observations.npz, node_refinement.npz, numeric（完整I/O见源码） | 研究/工具源码；`7d09caf1abf3` |
### multi_roi_stage3_expanded_20261014

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [multi_roi_stage3_expanded_20261014/bootstrap.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014/bootstrap.py) | 初始化官方Python/.NET运行时及软件路径（静态源码/接口归类，未新增运行认证）<br>源码说明：Create isolated mechanical copies; originals are never overwritten. | CLI：--observations, --instrument；依赖：hashlib, json, numpy, pathlib, scipy, shutil；文件字面量：baseline_manifest.json, multi_roi_stage3_stable_sampling_20261012/baseline_manifest.json, known_instrument.json, design.json（完整I/O见源码） | 研究/工具源码；`dbe7d7512dcf` |
| [multi_roi_stage3_expanded_20261014/deploy.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014/deploy.py) | 冻结/上传本版本源文件并提交远程任务，保存提交回执<br>源码说明：Explicit allowlist upload and durable one-job submission receipt. | 接口：call；依赖：hashlib, json, pathlib, shutil, subprocess；文件字面量：submission.json, *.json, freeze_manifest.json（完整I/O见源码） | 研究/工具源码；`b8248c507495` |
| [multi_roi_stage3_expanded_20261014/formal_noise_v10.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014/formal_noise_v10.py) | 噪声注入/等级/恢复分析（名称与接口推断，非运行认证）<br>源码说明：V10 单帧静态光谱仪信号生成器：固定报告轴真实场景。 本版本采用“固定报告波长轴、隐藏真实像素响应中心发生偏差”的测量口径： 1. reported_wavelengths 是光谱仪驱动导出的固定出厂标定轴，不随 realization 改变。 2. true_pixel_center_wavelengths 是每个像素 ILS 的隐藏真实中心，只用于生成计数和审计。 3. StackRT/TMM 始终在 0.002 nm 固定绝对物理波长网格上计算 R | 接口：zero_profile, active_profile, all_case_names, parse_case, select_cases, amplitude_fraction, signed_level_value, positive_level_value, remove_constant_and_linear_terms, smoothed_random_base …；CLI：--cases, --repeats, --clean-repeats, --backend, --seed, --output-dir, --wavelength-start-nm, --wavelength-stop-nm, --output-sampling-nm, --describe；依赖：__future__, argparse, csv, datetime, json, math, matplotlib, numpy, os, pathlib, scipy, subprocess, sys, time；文件字面量：]}.npz, representative_static_spectrometer_realizations.png, dataset_index.csv, simulation_manifest.json（完整I/O见源码） | 研究/工具源码；`bc4720702773` |
| [multi_roi_stage3_expanded_20261014/invert_blind.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014/invert_blind.py) | 源码用途：New callback qualification followed by a finite-budget unknown-film pilot. Only observations.npz enters inversion. No generation.json, previous recovered parameters or truth initialization. A finite search is NOT global uniqueness（静态源码/接口归类，未新增运行认证）<br>源码说明：New callback qualification followed by a finite-budget unknown-film pilot. Only observations.npz enters inversion. No generation.json, previous recovered parameters or truth initialization. A finite search is NOT global uniqueness | 接口：save, qualify, main；CLI：--instrument, --observations, --output, --generations, --local-nfev, --seed；依赖：argparse, hashlib, json, numpy, pathlib, scipy, seven_backend, source_bridge, sys, time；文件字面量：qualification.json, progress.json, manifest.json, initialization.npz, global.json, local_candidates.json, joint_spectra.npz, summary.json（完整I/O见源码） | 研究/工具源码；`d09ed5d62a44` |
| [multi_roi_stage3_expanded_20261014/prepare_v2.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014/prepare_v2.py) | 准备输入/冻结任务资料（静态源码/接口归类，未新增运行认证）<br>源码说明：Preserve the submitted snapshot; prepare a separately frozen correction. | 依赖：pathlib, shutil；文件字面量：submission.json, freeze_manifest.json（完整I/O见源码） | 研究/工具源码；`af15faeb7e60` |
| [multi_roi_stage3_expanded_20261014/remote_batch.sbatch](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014/remote_batch.sbatch) | 辅助接口模块：Slurm：--job-name=roi-expanded28-v18; --partition=gpu_5090,gpu_4090; --gres=gpu:1; --cpus-per-task=6; --time=12:00:00; --output=expanded28_%j.out; --error=expanded28_%j.err；文件字面量：$CODE/device_gate_${SLURM_JOB_ID}.json（完整I/O见源码）（静态源码/接口归类，未新增运行认证） | Slurm：--job-name=roi-expanded28-v18; --partition=gpu_5090,gpu_4090; --gres=gpu:1; --cpus-per-task=6; --time=12:00:00; --output=expanded28_%j.out; --error=expanded28_%j.err；文件字面量：$CODE/device_gate_${SLURM_JOB_ID}.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`b062047677e2` |
| [multi_roi_stage3_expanded_20261014/run_batch.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014/run_batch.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Resumable clean batch. Truth is restricted to generation and post-fit scoring. | 接口：save, inverse, numerical, score, main；CLI：--output；依赖：argparse, hashlib, json, numpy, pathlib, source_bridge, subprocess, sys, time, traceback, wide_backend；文件字面量：summary.json, joint_spectra.npz, local_candidates.json, design.json, manifest.json, progress.json, callback_gate/qualification.json, baseline_manifest（完整I/O见源码） | 研究/工具源码；`64503af5ec6b` |
| [multi_roi_stage3_expanded_20261014/run_noise.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014/run_noise.py) | 噪声注入/等级/恢复分析（名称与接口推断，非运行认证）<br>源码说明：V18 factor/level extension plus retained multi-ROI stress tests. Formal V10 noise realization and detector functions are reused verbatim; spatial optics replaces StackRT. No noise truth enters inverse initialization. | 接口：cubic, receiver, detector, ShiftedROI, main；CLI：--clean-output, --output；依赖：argparse, copy, formal_noise_v10, json, numpy, pathlib, run_batch, sys, time, traceback, wide_backend；文件字面量：generation.json, observations.npz, known_instrument.json, design.json, progress.json, noise_contract.json, results.json, sampling_checks.json, noise_t（完整I/O见源码） | 研究/工具源码；`c4195dedc784` |
| [multi_roi_stage3_expanded_20261014/seven_backend.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014/seven_backend.py) | 源码用途：Seven-parameter TMM inverse; fixed optical constants, unknown shared films. Retains frozen response and 13-path uniform disk approximation. NOT the full spatial forward. Candidate film thicknesses never come from nominal config.（静态源码/接口归类，未新增运行认证）<br>源码说明：Seven-parameter TMM inverse; fixed optical constants, unknown shared films. Retains frozen response and 13-path uniform disk approximation. NOT the full spatial forward. Candidate film thicknesses never come from nominal config. | 接口：UnknownFilm；依赖：backend, numpy, pathlib, sys | 研究/工具源码；`6b0a20329d03` |
| [multi_roi_stage3_expanded_20261014/stable_backend.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014/stable_backend.py) | 弱路径归一化空间算子，避免除以接近零的累计材料系数<br>源码说明：Resident double-precision spatial + five-ROI + strict ILS backend. NumPy mode is an explicit adapter diagnostic, never a GPU fallback. Spatial nodes execute sequentially to bound VRAM; path/component transforms are batched. | 接口：cpu_web, NotAKnotSpline, StableSpatialBackend；依赖：importlib, numpy, pathlib, source_bridge, sys；文件字面量：node_{i:04d}.npz（完整I/O见源码） | 研究/工具源码；`0ded36c74ffb` |
| [multi_roi_stage3_expanded_20261014/test_contract.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014/test_contract.py) | 计算数组/优化器/仪器接口合同与一致性约定（静态源码/接口归类，未新增运行认证）<br>源码说明：CPU-only sampling, AST isolation and V18 noise sampler contracts. | 依赖：ast, copy, formal_noise_v10, json, numpy, pathlib；文件字面量：design.json, known_instrument.json, generation.json（完整I/O见源码） | 研究/工具源码；`8ad9bf1fd0d0` |
| [multi_roi_stage3_expanded_20261014/web_device_gate.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014/web_device_gate.py) | 源码用途：Per-allocation device transfer gate; never alter the archived 5090 gate.（静态源码/接口归类，未新增运行认证）<br>源码说明：Per-allocation device transfer gate; never alter the archived 5090 gate. | 接口：prepare；CLI：--original, --output, --code；依赖：argparse, json, pathlib, sys；文件字面量：device_transfer_checks.json（完整I/O见源码） | 研究/工具源码；`32393e7d1435` |
| [multi_roi_stage3_expanded_20261014/wide_backend.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014/wide_backend.py) | 源码用途：Isolated angle-envelope adapter; unchanged normalized spatial equations.（静态源码/接口归类，未新增运行认证）<br>源码说明：Isolated angle-envelope adapter; unchanged normalized spatial equations. | 接口：WideSpatial, material_perturb；依赖：numpy, stable_backend | 研究/工具源码；`15e5fd340a18` |
### multi_roi_stage3_expanded_20261014_v2

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [multi_roi_stage3_expanded_20261014_v2/bootstrap.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/bootstrap.py) | 初始化官方Python/.NET运行时及软件路径（静态源码/接口归类，未新增运行认证）<br>源码说明：Create isolated mechanical copies; originals are never overwritten. | CLI：--observations, --instrument；依赖：hashlib, json, numpy, pathlib, scipy, shutil；文件字面量：baseline_manifest.json, multi_roi_stage3_stable_sampling_20261012/baseline_manifest.json, known_instrument.json, design.json（完整I/O见源码） | 研究/工具源码；`dbe7d7512dcf` |
| [multi_roi_stage3_expanded_20261014_v2/collect.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/collect.py) | 回收对应远程批次进度、日志与结果，不是物理求解器<br>源码说明：Read-only status/log/result collection using the explicit recorded job. | 接口：call；CLI：--full；依赖：argparse, json, pathlib, shlex, subprocess；文件字面量：submission.json, progress.json, manifest.json, summary.json, results.json, failures.json, noise_extension/progress.json, noise_extension/summary.json,（完整I/O见源码） | 研究/工具源码；`faa26358eb38` |
| [multi_roi_stage3_expanded_20261014_v2/deploy.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/deploy.py) | 冻结/上传本版本源文件并提交远程任务，保存提交回执<br>源码说明：Explicit allowlist upload and durable one-job submission receipt. | 接口：call；依赖：hashlib, json, pathlib, shutil, subprocess；文件字面量：submission.json, *.json, freeze_manifest.json（完整I/O见源码） | 研究/工具源码；`b8248c507495` |
| [multi_roi_stage3_expanded_20261014_v2/formal_noise_v10.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/formal_noise_v10.py) | 噪声注入/等级/恢复分析（名称与接口推断，非运行认证）<br>源码说明：V10 单帧静态光谱仪信号生成器：固定报告轴真实场景。 本版本采用“固定报告波长轴、隐藏真实像素响应中心发生偏差”的测量口径： 1. reported_wavelengths 是光谱仪驱动导出的固定出厂标定轴，不随 realization 改变。 2. true_pixel_center_wavelengths 是每个像素 ILS 的隐藏真实中心，只用于生成计数和审计。 3. StackRT/TMM 始终在 0.002 nm 固定绝对物理波长网格上计算 R | 接口：zero_profile, active_profile, all_case_names, parse_case, select_cases, amplitude_fraction, signed_level_value, positive_level_value, remove_constant_and_linear_terms, smoothed_random_base …；CLI：--cases, --repeats, --clean-repeats, --backend, --seed, --output-dir, --wavelength-start-nm, --wavelength-stop-nm, --output-sampling-nm, --describe；依赖：__future__, argparse, csv, datetime, json, math, matplotlib, numpy, os, pathlib, scipy, subprocess, sys, time；文件字面量：]}.npz, representative_static_spectrometer_realizations.png, dataset_index.csv, simulation_manifest.json（完整I/O见源码） | 研究/工具源码；`bc4720702773` |
| [multi_roi_stage3_expanded_20261014_v2/invert_blind.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/invert_blind.py) | 源码用途：New callback qualification followed by a finite-budget unknown-film pilot. Only observations.npz enters inversion. No generation.json, previous recovered parameters or truth initialization. A finite search is NOT global uniqueness（静态源码/接口归类，未新增运行认证）<br>源码说明：New callback qualification followed by a finite-budget unknown-film pilot. Only observations.npz enters inversion. No generation.json, previous recovered parameters or truth initialization. A finite search is NOT global uniqueness | 接口：save, qualify, main；CLI：--instrument, --observations, --output, --generations, --local-nfev, --seed；依赖：argparse, hashlib, json, numpy, pathlib, scipy, seven_backend, source_bridge, sys, time；文件字面量：qualification.json, progress.json, manifest.json, initialization.npz, global.json, local_candidates.json, joint_spectra.npz, summary.json（完整I/O见源码） | 研究/工具源码；`d09ed5d62a44` |
| [multi_roi_stage3_expanded_20261014_v2/prepare_v3.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/prepare_v3.py) | 准备输入/冻结任务资料（静态源码/接口归类，未新增运行认证）<br>源码说明：Mechanical isolated orchestration repair; preserve failed v2 snapshot. | CLI：--output, --case；依赖：pathlib, shutil；文件字面量：submission.json, freeze_manifest.json（完整I/O见源码） | 研究/工具源码；`87a19d0267e5` |
| [multi_roi_stage3_expanded_20261014_v2/remote_batch.sbatch](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/remote_batch.sbatch) | 辅助接口模块：Slurm：--job-name=roi-expanded28-v18; --partition=gpu_5090,gpu_4090; --gres=gpu:1; --cpus-per-task=6; --time=12:00:00; --output=expanded28_%j.out; --error=expanded28_%j.err；文件字面量：$CODE/device_gate_${SLURM_JOB_ID}.json（完整I/O见源码）（静态源码/接口归类，未新增运行认证） | Slurm：--job-name=roi-expanded28-v18; --partition=gpu_5090,gpu_4090; --gres=gpu:1; --cpus-per-task=6; --time=12:00:00; --output=expanded28_%j.out; --error=expanded28_%j.err；文件字面量：$CODE/device_gate_${SLURM_JOB_ID}.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`b97b273e0f1b` |
| [multi_roi_stage3_expanded_20261014_v2/run_batch.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/run_batch.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Resumable clean batch. Truth is restricted to generation and post-fit scoring. | 接口：save, inverse, numerical, score, main；CLI：--output；依赖：argparse, hashlib, json, numpy, pathlib, source_bridge, subprocess, sys, time, traceback, wide_backend；文件字面量：summary.json, joint_spectra.npz, local_candidates.json, design.json, manifest.json, progress.json, callback_gate/qualification.json, baseline_manifest（完整I/O见源码） | 研究/工具源码；`64503af5ec6b` |
| [multi_roi_stage3_expanded_20261014_v2/run_noise.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/run_noise.py) | 噪声注入/等级/恢复分析（名称与接口推断，非运行认证）<br>源码说明：V18 factor/level extension plus retained multi-ROI stress tests. Formal V10 noise realization and detector functions are reused verbatim; spatial optics replaces StackRT. No noise truth enters inverse initialization. | 接口：realize_accepted, cubic, receiver, detector, ShiftedROI, main；CLI：--clean-output, --output；依赖：argparse, copy, formal_noise_v10, json, numpy, pathlib, run_batch, sys, time, traceback, wide_backend；文件字面量：generation.json, observations.npz, known_instrument.json, design.json, progress.json, noise_contract.json, results.json, sampling_checks.json, noise_t（完整I/O见源码） | 研究/工具源码；`af49999fadfa` |
| [multi_roi_stage3_expanded_20261014_v2/seven_backend.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/seven_backend.py) | 源码用途：Seven-parameter TMM inverse; fixed optical constants, unknown shared films. Retains frozen response and 13-path uniform disk approximation. NOT the full spatial forward. Candidate film thicknesses never come from nominal config.（静态源码/接口归类，未新增运行认证）<br>源码说明：Seven-parameter TMM inverse; fixed optical constants, unknown shared films. Retains frozen response and 13-path uniform disk approximation. NOT the full spatial forward. Candidate film thicknesses never come from nominal config. | 接口：UnknownFilm；依赖：backend, numpy, pathlib, sys | 研究/工具源码；`6b0a20329d03` |
| [multi_roi_stage3_expanded_20261014_v2/stable_backend.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/stable_backend.py) | 弱路径归一化空间算子，避免除以接近零的累计材料系数<br>源码说明：Resident double-precision spatial + five-ROI + strict ILS backend. NumPy mode is an explicit adapter diagnostic, never a GPU fallback. Spatial nodes execute sequentially to bound VRAM; path/component transforms are batched. | 接口：cpu_web, NotAKnotSpline, StableSpatialBackend；依赖：importlib, numpy, pathlib, source_bridge, sys；文件字面量：node_{i:04d}.npz（完整I/O见源码） | 研究/工具源码；`0ded36c74ffb` |
| [multi_roi_stage3_expanded_20261014_v2/test_contract.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/test_contract.py) | 计算数组/优化器/仪器接口合同与一致性约定（静态源码/接口归类，未新增运行认证）<br>源码说明：CPU-only sampling, AST isolation and V18 noise sampler contracts. | 依赖：ast, copy, formal_noise_v10, json, numpy, pathlib, run_noise；文件字面量：design.json, known_instrument.json, generation.json（完整I/O见源码） | 研究/工具源码；`c4b24ea1d622` |
| [multi_roi_stage3_expanded_20261014_v2/web_device_gate.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/web_device_gate.py) | 源码用途：Per-allocation device transfer gate; never alter the archived 5090 gate.（静态源码/接口归类，未新增运行认证）<br>源码说明：Per-allocation device transfer gate; never alter the archived 5090 gate. | 接口：prepare；CLI：--original, --output, --code；依赖：argparse, json, pathlib, sys；文件字面量：device_transfer_checks.json（完整I/O见源码） | 研究/工具源码；`32393e7d1435` |
| [multi_roi_stage3_expanded_20261014_v2/wide_backend.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/wide_backend.py) | 源码用途：Isolated angle-envelope adapter; unchanged normalized spatial equations.（静态源码/接口归类，未新增运行认证）<br>源码说明：Isolated angle-envelope adapter; unchanged normalized spatial equations. | 接口：WideSpatial, material_perturb；依赖：numpy, stable_backend | 研究/工具源码；`15e5fd340a18` |
### multi_roi_stage3_expanded_20261014_v3

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [multi_roi_stage3_expanded_20261014_v3/bootstrap.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v3/bootstrap.py) | 初始化官方Python/.NET运行时及软件路径（静态源码/接口归类，未新增运行认证）<br>源码说明：Create isolated mechanical copies; originals are never overwritten. | CLI：--observations, --instrument；依赖：hashlib, json, numpy, pathlib, scipy, shutil；文件字面量：baseline_manifest.json, multi_roi_stage3_stable_sampling_20261012/baseline_manifest.json, known_instrument.json, design.json（完整I/O见源码） | 研究/工具源码；`dbe7d7512dcf` |
| [multi_roi_stage3_expanded_20261014_v3/collect.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v3/collect.py) | 回收对应远程批次进度、日志与结果，不是物理求解器<br>源码说明：Read-only status/log/result collection using the explicit recorded job. | 接口：call；CLI：--full；依赖：argparse, json, pathlib, shlex, subprocess；文件字面量：submission.json, progress.json, manifest.json, summary.json, results.json, failures.json, noise_extension/progress.json, noise_extension/summary.json,（完整I/O见源码） | 研究/工具源码；`faa26358eb38` |
| [multi_roi_stage3_expanded_20261014_v3/deploy.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v3/deploy.py) | 冻结/上传本版本源文件并提交远程任务，保存提交回执<br>源码说明：Explicit allowlist upload and durable one-job submission receipt. | 接口：call；依赖：hashlib, json, pathlib, shutil, subprocess；文件字面量：submission.json, *.json, freeze_manifest.json（完整I/O见源码） | 研究/工具源码；`5e909bd22bcb` |
| [multi_roi_stage3_expanded_20261014_v3/formal_noise_v10.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v3/formal_noise_v10.py) | 噪声注入/等级/恢复分析（名称与接口推断，非运行认证）<br>源码说明：V10 单帧静态光谱仪信号生成器：固定报告轴真实场景。 本版本采用“固定报告波长轴、隐藏真实像素响应中心发生偏差”的测量口径： 1. reported_wavelengths 是光谱仪驱动导出的固定出厂标定轴，不随 realization 改变。 2. true_pixel_center_wavelengths 是每个像素 ILS 的隐藏真实中心，只用于生成计数和审计。 3. StackRT/TMM 始终在 0.002 nm 固定绝对物理波长网格上计算 R | 接口：zero_profile, active_profile, all_case_names, parse_case, select_cases, amplitude_fraction, signed_level_value, positive_level_value, remove_constant_and_linear_terms, smoothed_random_base …；CLI：--cases, --repeats, --clean-repeats, --backend, --seed, --output-dir, --wavelength-start-nm, --wavelength-stop-nm, --output-sampling-nm, --describe；依赖：__future__, argparse, csv, datetime, json, math, matplotlib, numpy, os, pathlib, scipy, subprocess, sys, time；文件字面量：]}.npz, representative_static_spectrometer_realizations.png, dataset_index.csv, simulation_manifest.json（完整I/O见源码） | 研究/工具源码；`bc4720702773` |
| [multi_roi_stage3_expanded_20261014_v3/invert_blind.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v3/invert_blind.py) | 源码用途：New callback qualification followed by a finite-budget unknown-film pilot. Only observations.npz enters inversion. No generation.json, previous recovered parameters or truth initialization. A finite search is NOT global uniqueness（静态源码/接口归类，未新增运行认证）<br>源码说明：New callback qualification followed by a finite-budget unknown-film pilot. Only observations.npz enters inversion. No generation.json, previous recovered parameters or truth initialization. A finite search is NOT global uniqueness | 接口：save, qualify, main；CLI：--instrument, --observations, --output, --generations, --local-nfev, --seed；依赖：argparse, hashlib, json, numpy, pathlib, scipy, seven_backend, source_bridge, sys, time；文件字面量：qualification.json, progress.json, manifest.json, initialization.npz, global.json, local_candidates.json, joint_spectra.npz, summary.json（完整I/O见源码） | 研究/工具源码；`d09ed5d62a44` |
| [multi_roi_stage3_expanded_20261014_v3/remote_batch.sbatch](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v3/remote_batch.sbatch) | 辅助接口模块：Slurm：--job-name=roi-expanded28-v18; --partition=gpu_5090,gpu_4090; --gres=gpu:1; --cpus-per-task=6; --time=01:00:00; --output=expanded28_%j.out; --error=expanded28_%j.err；文件字面量：$CODE/device_gate_${SLURM_JOB_ID}.json（完整I/O见源码）（静态源码/接口归类，未新增运行认证） | Slurm：--job-name=roi-expanded28-v18; --partition=gpu_5090,gpu_4090; --gres=gpu:1; --cpus-per-task=6; --time=01:00:00; --output=expanded28_%j.out; --error=expanded28_%j.err；文件字面量：$CODE/device_gate_${SLURM_JOB_ID}.json（完整I/O见源码） | 研究/工具源码；Shell/集群入口，非数值核；`28d33bcb33f2` |
| [multi_roi_stage3_expanded_20261014_v3/run_batch.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v3/run_batch.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Resumable clean batch. Truth is restricted to generation and post-fit scoring. | 接口：save, inverse, numerical, score, main；CLI：--output, --case；依赖：argparse, hashlib, json, numpy, pathlib, source_bridge, subprocess, sys, time, traceback, wide_backend；文件字面量：summary.json, joint_spectra.npz, local_candidates.json, design.json, manifest.json, progress.json, callback_gate/qualification.json, baseline_manifest（完整I/O见源码） | 研究/工具源码；`f8406abbcedf` |
| [multi_roi_stage3_expanded_20261014_v3/run_chunk.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v3/run_chunk.py) | 短时块调度独立配置进程并记录缓存/续跑状态<br>源码说明：One-hour single-GPU chunks with fresh per-case CUDA processes. | 接口：audit, main；CLI：--output；依赖：argparse, hashlib, json, numpy, os, pathlib, run_batch, shutil, subprocess, sys, time；文件字面量：design.json, observations.npz, numerical_checks.json, seed_comparison.json, inverse_{seed}/summary.json, inverse_{seed}/joint_spectra.npz, chunk_progr（完整I/O见源码） | 研究/工具源码；`ff41720d41b4` |
| [multi_roi_stage3_expanded_20261014_v3/run_noise.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v3/run_noise.py) | 噪声注入/等级/恢复分析（名称与接口推断，非运行认证）<br>源码说明：V18 factor/level extension plus retained multi-ROI stress tests. Formal V10 noise realization and detector functions are reused verbatim; spatial optics replaces StackRT. No noise truth enters inverse initialization. | 接口：realize_accepted, cubic, receiver, detector, ShiftedROI, main；CLI：--clean-output, --output；依赖：argparse, copy, formal_noise_v10, json, numpy, pathlib, run_batch, sys, time, traceback, wide_backend；文件字面量：generation.json, observations.npz, known_instrument.json, design.json, progress.json, noise_contract.json, results.json, sampling_checks.json, noise_t（完整I/O见源码） | 研究/工具源码；`af49999fadfa` |
| [multi_roi_stage3_expanded_20261014_v3/seven_backend.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v3/seven_backend.py) | 源码用途：Seven-parameter TMM inverse; fixed optical constants, unknown shared films. Retains frozen response and 13-path uniform disk approximation. NOT the full spatial forward. Candidate film thicknesses never come from nominal config.（静态源码/接口归类，未新增运行认证）<br>源码说明：Seven-parameter TMM inverse; fixed optical constants, unknown shared films. Retains frozen response and 13-path uniform disk approximation. NOT the full spatial forward. Candidate film thicknesses never come from nominal config. | 接口：UnknownFilm；依赖：backend, numpy, pathlib, sys | 研究/工具源码；`6b0a20329d03` |
| [multi_roi_stage3_expanded_20261014_v3/stable_backend.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v3/stable_backend.py) | 弱路径归一化空间算子，避免除以接近零的累计材料系数<br>源码说明：Resident double-precision spatial + five-ROI + strict ILS backend. NumPy mode is an explicit adapter diagnostic, never a GPU fallback. Spatial nodes execute sequentially to bound VRAM; path/component transforms are batched. | 接口：cpu_web, NotAKnotSpline, StableSpatialBackend；依赖：importlib, numpy, pathlib, source_bridge, sys；文件字面量：node_{i:04d}.npz（完整I/O见源码） | 研究/工具源码；`0ded36c74ffb` |
| [multi_roi_stage3_expanded_20261014_v3/test_contract.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v3/test_contract.py) | 计算数组/优化器/仪器接口合同与一致性约定（静态源码/接口归类，未新增运行认证）<br>源码说明：CPU-only sampling, AST isolation and V18 noise sampler contracts. | 依赖：ast, copy, formal_noise_v10, json, numpy, pathlib, run_noise；文件字面量：design.json, known_instrument.json, generation.json（完整I/O见源码） | 研究/工具源码；`c4b24ea1d622` |
| [multi_roi_stage3_expanded_20261014_v3/web_device_gate.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v3/web_device_gate.py) | 源码用途：Per-allocation device transfer gate; never alter the archived 5090 gate.（静态源码/接口归类，未新增运行认证）<br>源码说明：Per-allocation device transfer gate; never alter the archived 5090 gate. | 接口：prepare；CLI：--original, --output, --code；依赖：argparse, json, pathlib, sys；文件字面量：device_transfer_checks.json（完整I/O见源码） | 研究/工具源码；`32393e7d1435` |
| [multi_roi_stage3_expanded_20261014_v3/wide_backend.py](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v3/wide_backend.py) | 源码用途：Isolated angle-envelope adapter; unchanged normalized spatial equations.（静态源码/接口归类，未新增运行认证）<br>源码说明：Isolated angle-envelope adapter; unchanged normalized spatial equations. | 接口：WideSpatial, material_perturb；依赖：numpy, stable_backend | 研究/工具源码；`df9efb352509` |
### multi_roi_stage3_stable_20261012

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [multi_roi_stage3_stable_20261012/invert_blind.py](../../work/02_analysis_code/multi_roi_stage3_stable_20261012/invert_blind.py) | 源码用途：New callback qualification followed by a finite-budget unknown-film pilot. Only observations.npz enters inversion. No generation.json, previous recovered parameters or truth initialization. A finite search is NOT global uniqueness（静态源码/接口归类，未新增运行认证）<br>源码说明：New callback qualification followed by a finite-budget unknown-film pilot. Only observations.npz enters inversion. No generation.json, previous recovered parameters or truth initialization. A finite search is NOT global uniqueness | 接口：save, qualify, main；CLI：--observations, --output, --generations, --local-nfev, --seed；依赖：argparse, hashlib, json, numpy, pathlib, scipy, source_bridge, sys, time, unknown_backend；文件字面量：qualification.json, progress.json, manifest.json, initialization.npz, global.json, local_candidates.json, joint_spectra.npz, summary.json（完整I/O见源码） | 研究/工具源码；`d79460acb775` |
| [multi_roi_stage3_stable_20261012/remote_stage3.sbatch](../../work/02_analysis_code/multi_roi_stage3_stable_20261012/remote_stage3.sbatch) | 辅助接口模块：Slurm：--job-name=roi-stage3-stable; --partition=gpu_5090; --gres=gpu:1; --cpus-per-task=8; --time=04:00:00; --output=stage3_stable_%j.out; --error=stage3_stable_%j.err（静态源码/接口归类，未新增运行认证） | Slurm：--job-name=roi-stage3-stable; --partition=gpu_5090; --gres=gpu:1; --cpus-per-task=8; --time=04:00:00; --output=stage3_stable_%j.out; --error=stage3_stable_%j.err | 研究/工具源码；Shell/集群入口，非数值核；`335ef1ebb0f8` |
| [multi_roi_stage3_stable_20261012/run_batch.py](../../work/02_analysis_code/multi_roi_stage3_stable_20261012/run_batch.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Independent spatial observations, truth-isolated blind inverse subprocesses. No truth/config enters invert_blind. Finite cases/search are not uniqueness. | 接口：ShiftedROI, cubic_sample, capture_wavelength, score, run_inverse, main；CLI：--output；依赖：argparse, hashlib, json, numpy, pathlib, run_stage2, source_bridge, stable_backend, subprocess, sys, time, unknown_backend；文件字面量：summary.json, joint_spectra.npz, progress.json, smoke_gate.json, baseline_manifest.json, manifest.json, generation.json, observations.npz, node_refine（完整I/O见源码） | 研究/工具源码；`d61b9ef21cba` |
| [multi_roi_stage3_stable_20261012/smoke.py](../../work/02_analysis_code/multi_roi_stage3_stable_20261012/smoke.py) | 最小运行/接口测试（名称与接口推断，非运行认证）<br>源码说明：Slurm-only direct spatial closure + original failing case full-band smoke. | 接口：main；CLI：--output；依赖：argparse, hashlib, json, numpy, pathlib, run_batch, source_bridge, time；文件字面量：progress.json, baseline_manifest.json, observations.npz, qualification.json, smoke_gate.json（完整I/O见源码） | 研究/工具源码；`d8014962a738` |
| [multi_roi_stage3_stable_20261012/stable_backend.py](../../work/02_analysis_code/multi_roi_stage3_stable_20261012/stable_backend.py) | 弱路径归一化空间算子，避免除以接近零的累计材料系数<br>源码说明：Resident double-precision spatial + five-ROI + strict ILS backend. NumPy mode is an explicit adapter diagnostic, never a GPU fallback. Spatial nodes execute sequentially to bound VRAM; path/component transforms are batched. | 接口：cpu_web, NotAKnotSpline, StableSpatialBackend；依赖：importlib, numpy, pathlib, source_bridge, sys；文件字面量：node_{i:04d}.npz（完整I/O见源码） | 研究/工具源码；`0ded36c74ffb` |
### multi_roi_stage3_stable_sampling_20261012

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [multi_roi_stage3_stable_sampling_20261012/invert_blind.py](../../work/02_analysis_code/multi_roi_stage3_stable_sampling_20261012/invert_blind.py) | 空间或谱采样检查（静态源码/接口归类，未新增运行认证）<br>源码说明：New callback qualification followed by a finite-budget unknown-film pilot. Only observations.npz enters inversion. No generation.json, previous recovered parameters or truth initialization. A finite search is NOT global uniqueness | 接口：save, qualify, main；CLI：--observations, --output, --generations, --local-nfev, --seed；依赖：argparse, hashlib, json, numpy, pathlib, scipy, source_bridge, sys, time, unknown_backend；文件字面量：qualification.json, progress.json, manifest.json, initialization.npz, global.json, local_candidates.json, joint_spectra.npz, summary.json（完整I/O见源码） | 研究/工具源码；`d79460acb775` |
| [multi_roi_stage3_stable_sampling_20261012/remote_stage3.sbatch](../../work/02_analysis_code/multi_roi_stage3_stable_sampling_20261012/remote_stage3.sbatch) | 空间或谱采样检查（静态源码/接口归类，未新增运行认证） | Slurm：--job-name=roi-stage3-sampling; --partition=gpu_5090; --gres=gpu:1; --cpus-per-task=8; --time=04:00:00; --output=stage3_sampling_%j.out; --error=stage3_sampling_%j.err | 研究/工具源码；Shell/集群入口，非数值核；`762900a83323` |
| [multi_roi_stage3_stable_sampling_20261012/run_batch.py](../../work/02_analysis_code/multi_roi_stage3_stable_sampling_20261012/run_batch.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Independent spatial observations, truth-isolated blind inverse subprocesses. No truth/config enters invert_blind. Finite cases/search are not uniqueness. | 接口：ShiftedROI, cubic_sample, capture_wavelength, score, run_inverse, main；CLI：--output；依赖：argparse, copy, hashlib, json, numpy, pathlib, run_stage2, source_bridge, stable_backend, subprocess, sys, time, unknown_backend；文件字面量：summary.json, joint_spectra.npz, progress.json, smoke_gate.json, baseline_manifest.json, manifest.json, generation.json, wavelength_sampling_checks.js（完整I/O见源码） | 研究/工具源码；`f6aa358be60d` |
| [multi_roi_stage3_stable_sampling_20261012/smoke.py](../../work/02_analysis_code/multi_roi_stage3_stable_sampling_20261012/smoke.py) | 最小运行/接口测试（名称与接口推断，非运行认证）<br>源码说明：Slurm-only direct spatial closure + original failing case full-band smoke. | 接口：main；CLI：--output；依赖：argparse, hashlib, json, numpy, pathlib, run_batch, source_bridge, time；文件字面量：progress.json, baseline_manifest.json, path_closure.json, CPU_GPU_closure.json, wavelength_sampling_diagnostics.json, observations.npz, qualification.（完整I/O见源码） | 研究/工具源码；`36692ae86eaf` |
| [multi_roi_stage3_stable_sampling_20261012/stable_backend.py](../../work/02_analysis_code/multi_roi_stage3_stable_sampling_20261012/stable_backend.py) | 弱路径归一化空间算子，避免除以接近零的累计材料系数<br>源码说明：Resident double-precision spatial + five-ROI + strict ILS backend. NumPy mode is an explicit adapter diagnostic, never a GPU fallback. Spatial nodes execute sequentially to bound VRAM; path/component transforms are batched. | 接口：cpu_web, NotAKnotSpline, StableSpatialBackend；依赖：importlib, numpy, pathlib, source_bridge, sys；文件字面量：node_{i:04d}.npz（完整I/O见源码） | 研究/工具源码；`0ded36c74ffb` |
### multi_roi_unknown_film_20261011

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [multi_roi_unknown_film_20261011/remote_stage2.sbatch](../../work/02_analysis_code/multi_roi_unknown_film_20261011/remote_stage2.sbatch) | 辅助接口模块：Slurm：--job-name=roi-unknown-film; --partition=gpu_5090; --gres=gpu:1; --cpus-per-task=8; --time=02:00:00; --output=stage2_%j.out; --error=stage2_%j.err（静态源码/接口归类，未新增运行认证） | Slurm：--job-name=roi-unknown-film; --partition=gpu_5090; --gres=gpu:1; --cpus-per-task=8; --time=02:00:00; --output=stage2_%j.out; --error=stage2_%j.err | 研究/工具源码；Shell/集群入口，非数值核；`82fe047557a2` |
| [multi_roi_unknown_film_20261011/run_stage2.py](../../work/02_analysis_code/multi_roi_unknown_film_20261011/run_stage2.py) | 未知膜层七参数GPU盲搜索、双seed及整段预测/残差输出<br>源码说明：New callback qualification followed by a finite-budget unknown-film pilot. Only observations.npz enters inversion. No generation.json, previous recovered parameters or truth initialization. A finite search is NOT global uniqueness | 接口：save, qualify, main；CLI：--observations, --output, --generations, --local-nfev；依赖：argparse, hashlib, json, numpy, pathlib, scipy, source_bridge, time, unknown_backend；文件字面量：qualification.json, progress.json, manifest.json, initialization.npz, global.json, local_candidates.json, joint_spectra.npz, summary.json（完整I/O见源码） | 研究/工具源码；`82a3123b60f2` |
| [multi_roi_unknown_film_20261011/run_web.py](../../work/02_analysis_code/multi_roi_unknown_film_20261011/run_web.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Web entry: verify frozen seven-parameter kernels before the existing pilot. Only observations and output paths enter; no generated structure initialization. | 接口：main；CLI：--observations, --output；依赖：argparse, hashlib, pathlib, run_stage2, types | 研究/工具源码；`326d3256a853` |
| [multi_roi_unknown_film_20261011/unknown_backend.py](../../work/02_analysis_code/multi_roi_unknown_film_20261011/unknown_backend.py) | 未知四层膜厚和L/两倾角的七参数GPU TMM预测与Jacobian<br>源码说明：Seven-parameter TMM inverse; fixed optical constants, unknown shared films. Retains frozen response and 13-path uniform disk approximation. NOT the full spatial forward. Candidate film thicknesses never come from nominal config. | 接口：UnknownFilm；依赖：backend, numpy, pathlib, sys | 研究/工具源码；`0af9e055d9fc` |
### open_optics_accuracy_20261008

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [open_optics_accuracy_20261008/checks.py](../../work/02_analysis_code/open_optics_accuracy_20261008/checks.py) | 数值一致性/闭合/采样门槛检查（静态源码/接口归类，未新增运行认证）<br>源码说明：Independent quadrature, proportional-field and wide-pupil checks. | 依赖：hashlib, numpy, receiver, run；文件字面量：wide_pupil_quadrature.json, open_optics_tilt_relay_20261002_run01/smooth_paired_spectra.npz, independent_checks.json, wide_roi_extra.json（完整I/O见源码） | 研究/工具源码；`6eca03c2bbed` |
| [open_optics_accuracy_20261008/combined.py](../../work/02_analysis_code/open_optics_accuracy_20261008/combined.py) | 组合空间/仪器验证流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Jointly refined reference at four wavelengths; sampled, not uniform bound. | 依赖：run；文件字面量：joint_refinement.json（完整I/O见源码） | 研究/工具源码；`070f5cb1e9ce` |
| [open_optics_accuracy_20261008/direct_check.py](../../work/02_analysis_code/open_optics_accuracy_20261008/direct_check.py) | 针对性数值或接口核查（静态源码/接口归类，未新增运行认证）<br>源码说明：Explicit two-transform sums independently verify receiver Gram pipeline. | 依赖：numpy, receiver, run, types；文件字面量：receiver_direct_sum.json（完整I/O见源码） | 研究/工具源码；`7f97975e1fdf` |
| [open_optics_accuracy_20261008/extra_checks.py](../../work/02_analysis_code/open_optics_accuracy_20261008/extra_checks.py) | 独立tmm偏振系数、矢量横向性与Gram矩阵不变量检查<br>源码说明：Reproduce the added wide-pupil and worst-space-grid checks. | 依赖：run；文件字面量：wide_pupil_extra.json, worst_grid2048.json（完整I/O见源码） | 研究/工具源码；`c5047dd36b71` |
| [open_optics_accuracy_20261008/receiver.py](../../work/02_analysis_code/open_optics_accuracy_20261008/receiver.py) | 接收pupil/ROI积分（名称与接口推断，非运行认证）<br>源码说明：Continuous circular-pupil quadrature, SI units and exp(-i omega t). The sampled RF-port field is a finite-window midpoint representation. We do NOT claim to restore fields lost outside that window. Quadrature integrates the pupil  | 接口：disk, gram, value, transform_unit_test；依赖：finufft, numpy | 研究/工具源码；`cfba1ef278ed` |
| [open_optics_accuracy_20261008/run.py](../../work/02_analysis_code/open_optics_accuracy_20261008/run.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Isolated accuracy-first receiver and wavelength convergence experiment. | 接口：save, cavity, cached, pupil_tests, spectral_tests；CLI：--stage；依赖：argparse, concurrent, hashlib, json, numpy, pathlib, receiver, scipy, spatial, sys, threadpoolctl, time；文件字面量：pupil_quadrature.json, space_window.json, roi.json, spectral_convergence.json, spectral_{step}.npz, fullband_spectrum.npz, transform_check.json（完整I/O见源码） | 研究/工具源码；`5ba0806f29b7` |
| [open_optics_accuracy_20261008/summarize.py](../../work/02_analysis_code/open_optics_accuracy_20261008/summarize.py) | 已有算例结果汇总（静态源码/接口归类，未新增运行认证）<br>源码说明：Persist completed result summary and figures; never rewrite old evidence. | 接口：read；依赖：hashlib, json, matplotlib, numpy, pathlib；文件字面量：pupil_quadrature.json, space_window.json, roi.json, wide_pupil_quadrature.json, spectral_convergence.json, independent_checks.json, transform_check.js（完整I/O见源码） | 研究/工具源码；`e60c284ebbf2` |
### open_optics_tilt_relay_20261002

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [open_optics_tilt_relay_20261002/deliver.py](../../work/02_analysis_code/open_optics_tilt_relay_20261002/deliver.py) | 打包/绘制/整理已保存验证产物（静态源码/接口归类，未新增运行认证）<br>源码说明：Persist QA, figures and machine-readable audit for this isolated study. | 接口：main；CLI：--out；依赖：argparse, hashlib, json, matplotlib, numpy, pathlib, py_compile, run_tests, spatial, threadpoolctl；文件字面量：input_manifest.json, gates.json, spatial.json, spectral_gate512.json, paired.json, spatial_gate512.json, smooth_paired.json, smooth_spectral_gate.json（完整I/O见源码） | 研究/工具源码；`9331176cc527` |
| [open_optics_tilt_relay_20261002/extra_checks.py](../../work/02_analysis_code/open_optics_tilt_relay_20261002/extra_checks.py) | 独立tmm偏振系数、矢量横向性与Gram矩阵不变量检查<br>源码说明：Independent tilted-polarization and numerical invariant cross-checks. | 接口：main；CLI：--out；依赖：argparse, numpy, pathlib, run_tests, spatial, threadpoolctl, tmm；文件字面量：gram_knots.npz, extra_checks.json（完整I/O见源码） | 研究/工具源码；`78553a1bb66d` |
| [open_optics_tilt_relay_20261002/factor_gate.py](../../work/02_analysis_code/open_optics_tilt_relay_20261002/factor_gate.py) | 路径系数分离与谱插值数值门槛（静态源码/接口归类，未新增运行认证）<br>源码说明：Correct the failed spectral surrogate: analytic dispersive TMM factors. Retains the failed result unchanged. Uses existing independent direct-field holdouts; no fit optimizer, nuisance bounds or threshold changes. | 接口：main；CLI：--out；依赖：argparse, numpy, pathlib, run_tests, scipy, spatial；文件字面量：gram_knots.npz, spectral_holdout.npz, spectral_gate_factored.json, geometry_gram.npz（完整I/O见源码） | 研究/工具源码；`744de592885c` |
| [open_optics_tilt_relay_20261002/paired.py](../../work/02_analysis_code/open_optics_tilt_relay_20261002/paired.py) | 二维空间生成与平行TMM局部配对拟合；历史入口含真值初值<br>源码说明：Fullband conditional model-mismatch tests with unchanged strict instrument. No additional fit nuisance, measured gap angle fixed; RF material matched in both truth and fit. These are local paired bias tests, NOT global D_h coverag | 接口：Platform, fullband, sensitivity；CLI：--out, --variant；依赖：argparse, copy, fullband_limit, json, numpy, pathlib, run_tests, scipy, spatial, sys, threadpoolctl, time, v16_optimizer；文件字面量：spectral_gate512.json, smooth_spectral_gate.json, spatial_gate512.json, smooth_spatial_gate.json, geometry_gram512.npz, smooth_geometry_gram.npz, pair（完整I/O见源码） | 研究/工具源码；`de9d4ee55854` |
| [open_optics_tilt_relay_20261002/pupil_refine.py](../../work/02_analysis_code/open_optics_tilt_relay_20261002/pupil_refine.py) | 接收pupil积分节点加密验证（静态源码/接口归类，未新增运行认证）<br>源码说明：Repair test for coarse frequency sampling of small pupils. Zero-padding changes pupil quadrature, not the original cavity grid. A scalar intensity-only pupil approximation is deliberately NOT used: same E/flux observable as the co | 接口：observe, main；CLI：--out；依赖：argparse, numpy, pathlib, run_tests, spatial, threadpoolctl；文件字面量：pupil_refine.json（完整I/O见源码） | 研究/工具源码；`2d4e391a2494` |
| [open_optics_tilt_relay_20261002/refine_grid.py](../../work/02_analysis_code/open_optics_tilt_relay_20261002/refine_grid.py) | 空间窗口/网格加密对照（静态源码/接口归类，未新增运行认证）<br>源码说明：Expanded wavelength grid gate, including the newly discovered worst point. | 接口：main；CLI：--out；依赖：argparse, json, numpy, pathlib, run_tests, spatial, threadpoolctl, time；文件字面量：spatial.json, grid512_checkpoint.json, spatial_gate512.json（完整I/O见源码） | 研究/工具源码；`718412d0933c` |
| [open_optics_tilt_relay_20261002/refine_spectral.py](../../work/02_analysis_code/open_optics_tilt_relay_20261002/refine_spectral.py) | 波长节点加密及插值误差对照（静态源码/接口归类，未新增运行认证）<br>源码说明：N=512 re-evaluation after N=256 failed withheld-wavelength gates. | 接口：main；CLI：--out；依赖：argparse, numpy, pathlib, run_tests, scipy, spatial, threadpoolctl, time；文件字面量：gram_knots.npz, gram512_checkpoint.npz, geometry_gram512.npz, spectral_holdout.npz, holdout512_checkpoint.npz, spectral_gate512.json（完整I/O见源码） | 研究/工具源码；`29f36eb40d94` |
| [open_optics_tilt_relay_20261002/run_all.py](../../work/02_analysis_code/open_optics_tilt_relay_20261002/run_all.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Run every test in a NEW output directory; expected failed branches retained. Use this project validation venv. --resume is explicit; never points to formal datasets. Independent stages are still run when the coarse spectral branch | 接口：main；CLI：--out, --resume；依赖：argparse, json, pathlib, subprocess, sys；文件字面量：spectral_gate.json, spectral_gate_factored.json（完整I/O见源码） | 研究/工具源码；`6d58c535502c` |
| [open_optics_tilt_relay_20261002/run_tests.py](../../work/02_analysis_code/open_optics_tilt_relay_20261002/run_tests.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Reproducible staged gates, no edits to the formal forward/inverse code. | 接口：save, manifest, gates, spatial, spectral；CLI：--out；依赖：argparse, hashlib, importlib, interfaces, json, numpy, pathlib, scipy, spatial, sys, threadpoolctl, time；文件字面量：input_manifest.json, gates.json, spatial.json, fields_400nm.npz, gram_checkpoint.npz, gram_knots.npz, spectral_gate.json, spectral_holdout.npz（完整I/O见源码） | 研究/工具源码；`10393df1347b` |
| [open_optics_tilt_relay_20261002/smooth_branch.py](../../work/02_analysis_code/open_optics_tilt_relay_20261002/smooth_branch.py) | 平滑照明/接收分支比较（静态源码/接口归类，未新增运行认证）<br>源码说明：Separate controlled illumination experiment; NEVER replaces hard top-hat. E(r)=exp[-(r/0.5mm)^8], hence 1mm is the intensity 1/e^2 diameter. Keeps all interfaces, geometry, pupil and ROI definitions unchanged. | 接口：main；CLI：--out；依赖：argparse, numpy, pathlib, run_tests, scipy, spatial, threadpoolctl, time；文件字面量：smooth_spatial_gate.json, smooth_geometry_gram.npz, smooth_spectral_gate.json, smooth_holdout.npz（完整I/O见源码） | 研究/工具源码；`9072591b56c2` |
| [open_optics_tilt_relay_20261002/spatial.py](../../work/02_analysis_code/open_optics_tilt_relay_20261002/spatial.py) | 二维倾斜腔有限照明、矢量角谱与多次返回复场生成<br>源码说明：Isolated 2D vector angular-spectrum tilted cavity and ideal relay. SI lengths internally, vacuum wavelengths; exp(-i wt). RF is z=0, wafer z=L+tan(beta_x)*x+tan(beta_y)*y. Fields are global tangential Ex,Ey. No RF upper face, real | 接口：circle_weights, Cavity, reconstruct, central_amplitudes, remove_central_factors, restore_central_factors；依赖：finufft, interfaces, numpy, pathlib, sys | 研究/工具源码；`34ce2792d6d6` |
### open_optics_validation_20261002

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [open_optics_validation_20261002/audit_results.py](../../work/02_analysis_code/open_optics_validation_20261002/audit_results.py) | 交付文件/来源/结果完整性审计（名称与接口推断，非运行认证）<br>源码说明：Persist cross-artifact checks; does not relabel partial tests as full passes. | 接口：read, main；依赖：hashlib, json, numpy, pathlib, run_validation, subprocess, sys；文件字面量：p0.json, p1.json, dtmm_quality.json, fullband_limit.json, spectrometer_check.json, fullband_spectra.npz, manifest.json, audit.json, run01/p0.json: ene（完整I/O见源码） | 研究/工具源码；`89e84aad424f` |
| [open_optics_validation_20261002/dtmm_quality.py](../../work/02_analysis_code/open_optics_validation_20261002/dtmm_quality.py) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证）<br>源码说明：Investigate a failed dtmm finite-beam gate; no production integration. | 接口：main；CLI：--out；依赖：argparse, dtmm, interfaces, numpy, pathlib, run_validation, time；文件字面量：dtmm_matched_fields.npz, dtmm_quality.json, dtmm_quality_{quality}_{passes}.npz（完整I/O见源码） | 研究/工具源码；`6c348b375ee9` |
| [open_optics_validation_20261002/fullband_limit.py](../../work/02_analysis_code/open_optics_validation_20261002/fullband_limit.py) | 平行TMM全波段闭合、粗搜索/严格仪器复核及竞争高度解诊断<br>源码说明：P2/P3 full spectral band in the validated parallel plane-wave LIMIT. Explicitly not a released finite-beam/wedge system. Reuses the unchanged formal source/QE/ILS response, but RF material and incidence port are explicit. Coarse s | 接口：raw, Flat, main；CLI：--out；依赖：argparse, interfaces, json, numba, numpy, pathlib, run_validation, scipy, sys, time；文件字面量：fullband_limit.json, fullband_spectra.npz（完整I/O见源码） | 研究/工具源码；`af8c73ed25ff` |
| [open_optics_validation_20261002/interfaces.py](../../work/02_analysis_code/open_optics_validation_20261002/interfaces.py) | 统一复场接口、材料色散、自建TMM复反射/透射与传播相位<br>源码说明：Isolated validation adapters, not a replacement of the formal inverse model. | 接口：FieldPort, exact_tf, propagate, silica_n, indices, rt, cavity_terms, cavity_r；依赖：dataclasses, numpy, prysm | 研究/工具源码；`0cf0358f518f` |
| [open_optics_validation_20261002/plot_traced_system.py](../../work/02_analysis_code/open_optics_validation_20261002/plot_traced_system.py) | 已有结果可视化/统计图生成（名称与接口推断，非运行认证）<br>源码说明：Scientific ray-path visualization from saved intersection coordinates. No CAD import, no invented ray splines, no claim of whole-system coherent field propagation. Existing v008 geometric prescription is read-only. | 接口：read, unit, line, arrows, setup, main；依赖：hashlib, json, matplotlib, numpy, pathlib, run_validation；文件字面量：external_specular_rays.json, spectral_rays_continuous.json, optical_interfaces.json, traced_system_3d.png, traced_system_details.png, diagram_audit.js（完整I/O见源码） | 研究/工具源码；`4ce41ffc1be9` |
| [open_optics_validation_20261002/run_validation.py](../../work/02_analysis_code/open_optics_validation_20261002/run_validation.py) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证）<br>源码说明：Evidence-generating P0/P1 tests and P2/P3 gated diagnostics. CPU only. Run each stage separately. No edits to the formal TMM, source data or survey. | 接口：save, relative, p0, dtmm_test, optiland_test, field_cavity, p1, p2, p3, main；CLI：--out；依赖：argparse, hashlib, importlib, interfaces, json, numpy, pathlib, scipy, sys, time, traceback；文件字面量：p0_spectra.npz, p0.json, dtmm_original_fields.npz, dtmm_matched_fields.npz, dtmm.json, optiland_oap.npz, optiland.json, p1_spectra.npz, p1_fields.npz,（完整I/O见源码） | 研究/工具源码；`ec4fca05743b` |
| [open_optics_validation_20261002/spectrometer_check.py](../../work/02_analysis_code/open_optics_validation_20261002/spectrometer_check.py) | 针对性数值或接口核查（静态源码/接口归类，未新增运行认证）<br>源码说明：Read-only replay of v008 ray prescription, not factory optical validation. | 接口：main；CLI：--out；依赖：argparse, numpy, pathlib, run_validation, sys；文件字面量：spectrometer_check.json（完整I/O见源码） | 研究/工具源码；`5b3752e03cbc` |
| [open_optics_validation_20261002/tilted_plane_check.py](../../work/02_analysis_code/open_optics_validation_20261002/tilted_plane_check.py) | 针对性数值或接口核查（静态源码/接口归类，未新增运行认证）<br>源码说明：Independent 1-D exact plane-wave reflection at a tilted, planar wafer. Analytic wave-vector reflection + direct nonuniform Fourier synthesis; compares the low-NA phase-screen cavity at identical RF planes. Film coefficients use th | 接口：solve, main；CLI：--out；依赖：argparse, interfaces, numpy, pathlib, run_validation, time；文件字面量：tilted_plane_check.json（完整I/O见源码） | 研究/工具源码；`ebf44635f9ef` |
### optical_spectrum_web_20261008

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [optical_spectrum_web_20261008/app.py](../../work/02_analysis_code/optical_spectrum_web_20261008/app.py) | 本地网页HTTP/API服务、任务管理和结果导入/导出<br>源码说明：Single-worker local optical simulation service. | 接口：snapshot, compute, index, plotly_source, plotting_library, defaults, reference, create_job, get_job, cancel_job …；依赖：concurrent, datetime, flask, functools, hashlib, io, json, numpy, pathlib, simulator, threading, uuid；文件字面量：result.json, spectrum.npz, {job_id}.csv（完整I/O见源码） | 研究/工具源码；`fb6c7811384e` |
| [optical_spectrum_web_20261008/audit_delivery.py](../../work/02_analysis_code/optical_spectrum_web_20261008/audit_delivery.py) | 交付文件/来源/结果完整性审计（名称与接口推断，非运行认证）<br>源码说明：Audit saved UI jobs and actual downloads without launching new simulations. | 接口：main；依赖：hashlib, io, json, numpy, pathlib, simulator, urllib；文件字面量：*/result.json, delivery_audit.json（完整I/O见源码） | 研究/工具源码；`9c9a3bc173cc` |
| [optical_spectrum_web_20261008/simulator.py](../../work/02_analysis_code/optical_spectrum_web_20261008/simulator.py) | 网页参数校验、结构/ROI布局、空间/TMM光谱及仪器响应生成<br>源码说明：Browser adapter for the existing TMM, vector cavity and strict instrument. | 接口：Cancelled, validate, parameters, instrument, WebCavity, central_factors, direct_gram, reconstruct_current, simulate；依赖：copy, fullband_limit, interfaces, json, numpy, pathlib, scipy, spatial, sys, threadpoolctl, time, v16_optimizer | 研究/工具源码；`5819cdd8dea1` |
| [optical_spectrum_web_20261008/start.cmd](../../work/02_analysis_code/optical_spectrum_web_20261008/start.cmd) | 启动对应本地网页服务与Python入口 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`14c5081fdf2f` |
| [optical_spectrum_web_20261008/static/app.js](../../work/02_analysis_code/optical_spectrum_web_20261008/static/app.js) | 网页参数交互、API任务提交/轮询、光谱/残差绘图与下载 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`513dbb497752` |
| [optical_spectrum_web_20261008/static/index.html](../../work/02_analysis_code/optical_spectrum_web_20261008/static/index.html) | 网页参数面板、计算/解算控件与图表页面结构 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`7bd13ed59b58` |
| [optical_spectrum_web_20261008/static/style.css](../../work/02_analysis_code/optical_spectrum_web_20261008/static/style.css) | 网页布局、控件、颜色与图表显示样式 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`c7f832c41dde` |
| [optical_spectrum_web_20261008/verify.py](../../work/02_analysis_code/optical_spectrum_web_20261008/verify.py) | 接口或结果验证（名称与接口推断，非运行认证）<br>源码说明：Adapter regression checks; output remains in the isolated web result folder. | 接口：main；依赖：json, numpy, paired, pathlib, simulator, spatial；文件字面量：adapter_verification.json（完整I/O见源码） | 研究/工具源码；`6492e6ec9faf` |
### optical_spectrum_web_20261009

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [optical_spectrum_web_20261009/app.py](../../work/02_analysis_code/optical_spectrum_web_20261009/app.py) | 本地网页HTTP/API服务、任务管理和结果导入/导出<br>源码说明：Single-worker local optical simulation service. | 接口：snapshot, compute, index, plotly_source, plotting_library, defaults, reference, create_job, get_job, cancel_job …；依赖：concurrent, datetime, flask, functools, hashlib, io, json, numpy, pathlib, simulator, threading, uuid；文件字面量：result.json, spectrum.npz, {job_id}.csv（完整I/O见源码） | 研究/工具源码；`404bced2c4d7` |
| [optical_spectrum_web_20261009/audit_delivery.py](../../work/02_analysis_code/optical_spectrum_web_20261009/audit_delivery.py) | 交付文件/来源/结果完整性审计（名称与接口推断，非运行认证）<br>源码说明：Audit saved UI jobs and actual downloads without launching new simulations. | 接口：legacy_audit, main；依赖：hashlib, io, json, numpy, pathlib, simulator, urllib；文件字面量：*/result.json, delivery_audit.json, spectrum.npz（完整I/O见源码） | 研究/工具源码；`58c7b6ec84c0` |
| [optical_spectrum_web_20261009/continuous_receiver.py](../../work/02_analysis_code/optical_spectrum_web_20261009/continuous_receiver.py) | 连续圆pupil及多ROI的E/H法向能流、路径Gram矩阵积分<br>源码说明：Continuous circular-pupil quadrature, SI units and exp(-i omega t). The sampled RF-port field is a finite-window midpoint representation. We do NOT claim to restore fields lost outside that window. Quadrature integrates the pupil  | 接口：disk, gram, value, transform_unit_test；依赖：finufft, numpy | 研究/工具源码；`335f8f365f4f` |
| [optical_spectrum_web_20261009/simulator.py](../../work/02_analysis_code/optical_spectrum_web_20261009/simulator.py) | 网页参数校验、结构/ROI布局、空间/TMM光谱及仪器响应生成<br>源码说明：Browser adapter for the existing TMM, vector cavity and strict instrument. | 接口：Cancelled, validate, parameters, instrument, WebCavity, central_factors, direct_gram, reconstruct_current, simulate；依赖：continuous_receiver, copy, fullband_limit, interfaces, json, numpy, pathlib, scipy, spatial, sys, threadpoolctl, time, v16_optimiz | 研究/工具源码；`5b98363702cf` |
| [optical_spectrum_web_20261009/start.cmd](../../work/02_analysis_code/optical_spectrum_web_20261009/start.cmd) | 启动对应本地网页服务与Python入口 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`91a9144be4ef` |
| [optical_spectrum_web_20261009/static/app.js](../../work/02_analysis_code/optical_spectrum_web_20261009/static/app.js) | 网页参数交互、API任务提交/轮询、光谱/残差绘图与下载 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`53c9136e2819` |
| [optical_spectrum_web_20261009/static/index.html](../../work/02_analysis_code/optical_spectrum_web_20261009/static/index.html) | 网页参数面板、计算/解算控件与图表页面结构 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`847a5919ed23` |
| [optical_spectrum_web_20261009/static/style.css](../../work/02_analysis_code/optical_spectrum_web_20261009/static/style.css) | 网页布局、控件、颜色与图表显示样式 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`c7f832c41dde` |
| [optical_spectrum_web_20261009/verify.py](../../work/02_analysis_code/optical_spectrum_web_20261009/verify.py) | 接口或结果验证（名称与接口推断，非运行认证）<br>源码说明：Adapter regression checks; output remains in the isolated web result folder. | 接口：main；依赖：json, numpy, paired, pathlib, simulator, spatial；文件字面量：adapter_verification.json（完整I/O见源码） | 研究/工具源码；`040b8d784b3a` |
| [optical_spectrum_web_20261009/verify_upgrade.py](../../work/02_analysis_code/optical_spectrum_web_20261009/verify_upgrade.py) | 接口或结果验证（名称与接口推断，非运行认证）<br>源码说明：Regression, explicit-sum receiver and persisted narrow-band API checks. | 接口：explicit_receiver, main；依赖：continuous_receiver, hashlib, importlib, json, numpy, simulator, time, types；文件字面量：result.json, adapter_verification.json（完整I/O见源码） | 研究/工具源码；`281e5255bf40` |
### optical_spectrum_web_gpu_20261011

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [optical_spectrum_web_gpu_20261011/app.py](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/app.py) | 本地网页HTTP/API服务、任务管理和结果导入/导出<br>源码说明：Independent local web upgrade; pinned CPU/GPU physics remain untouched. | 接口：worker, create, local_writes, baseline, gpu_resource_policy, create_remote, upload, status_gpu, active_gpu, cancel_gpu …；依赖：concurrent, flask, importlib, io, json, numpy, os, pathlib, remote_tasks, sys, threading, uuid；文件字面量：config.json, request.json, observations.npz, multi_roi.npz, result.json, spectrum.csv, summary.json, job.json（完整I/O见源码） | 研究/工具源码；`b5c10efd90b4` |
| [optical_spectrum_web_gpu_20261011/audit_explore_inverse_live.py](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/audit_explore_inverse_live.py) | 交付文件/来源/结果完整性审计（名称与接口推断，非运行认证）<br>源码说明：Audit completed exploratory inverse plus JSON/NPZ/CSV unverified labels. | 依赖：io, json, numpy, pathlib, urllib；文件字面量：explore_inverse_live_receipt.json, explore_inverse_live_audit.json（完整I/O见源码） | 研究/工具源码；`18e007c3c383` |
| [optical_spectrum_web_gpu_20261011/audit_live.py](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/audit_live.py) | 交付文件/来源/结果完整性审计（名称与接口推断，非运行认证）<br>源码说明：Actual HTTP->Slurm->GPU->HTTP return audit; does not submit an inverse. | 接口：api；依赖：json, numpy, pathlib, remote_tasks, time, urllib | 研究/工具源码；`dd3996b24d2e` |
| [optical_spectrum_web_gpu_20261011/audit_live_tmm.py](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/audit_live_tmm.py) | 交付文件/来源/结果完整性审计（名称与接口推断，非运行认证）<br>源码说明：Verify actual web remote completion and exported five-channel data. | 接口：read；依赖：io, json, numpy, pathlib, urllib；文件字面量：tmm_live_receipt.json, tmm_live_audit.json（完整I/O见源码） | 研究/工具源码；`94eee2a1b31c` |
| [optical_spectrum_web_gpu_20261011/audit_tmm.py](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/audit_tmm.py) | 交付文件/来源/结果完整性审计（名称与接口推断，非运行认证）<br>源码说明：Audit persisted full-band TMM results; no forward simulation here. | 依赖：json, matplotlib, numpy, pathlib；文件字面量：summary.json, joint_spectra.npz, search.json, tmm_residuals.png, tmm_spectrum_zoom.png, audit.json（完整I/O见源码） | 研究/工具源码；`198134fc0805` |
| [optical_spectrum_web_gpu_20261011/remote_tasks.py](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/remote_tasks.py) | 网页远程任务提交、状态轮询、回收与异常处理（静态源码/接口归类，未新增运行认证）<br>源码说明：Server-side SSH/Slurm bridge. No credentials or shell commands from browser. | 接口：call, ssh, put, get, validate_setup, inverse_is_exploratory, normalize_observations, read_upload, save_job, script …；依赖：explore_contract, io, json, numpy, pathlib, re, shlex, subprocess, sys, time, web_gpu_policy, zipfile；文件字面量：inverse_1686841/manifest.json, job.json, /config.json, /device_qualification.json, request.json, /observations.npz, config.json, observations.npz, sum（完整I/O见源码） | 研究/工具源码；`e0ea59c0b51e` |
| [optical_spectrum_web_gpu_20261011/start.cmd](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/start.cmd) | 启动对应本地网页服务与Python入口 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`cc23b2690ebc` |
| [optical_spectrum_web_gpu_20261011/static/app.js](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/static/app.js) | 网页参数交互、API任务提交/轮询、光谱/残差绘图与下载 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`e3e13a254b79` |
| [optical_spectrum_web_gpu_20261011/static/index.html](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/static/index.html) | 网页参数面板、计算/解算控件与图表页面结构 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`5ea4daf9219c` |
| [optical_spectrum_web_gpu_20261011/static/style.css](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/static/style.css) | 网页布局、控件、颜色与图表显示样式 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`c7f832c41dde` |
| [optical_spectrum_web_gpu_20261011/test_explore_inverse_live.py](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/test_explore_inverse_live.py) | 对应模块/阶段/网页端测试入口（静态源码/接口归类，未新增运行认证）<br>源码说明：Actual exploratory spectrum -> web -> Slurm smoke, not accuracy certification. | 依赖：json, pathlib, urllib；文件字面量：explore_inverse_live_receipt.json（完整I/O见源码） | 研究/工具源码；`a87851abc91f` |
| [optical_spectrum_web_gpu_20261011/test_explore_live.py](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/test_explore_live.py) | 对应模块/阶段/网页端测试入口（静态源码/接口归类，未新增运行认证）<br>源码说明：One narrow-band exploration smoke. Submission and audit are explicit modes. | 接口：read；依赖：io, json, numpy, pathlib, sys, urllib；文件字面量：explore_live_receipt.json, explore_live_audit.json（完整I/O见源码） | 研究/工具源码；`2cf02fcf294c` |
| [optical_spectrum_web_gpu_20261011/test_live_tmm.py](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/test_live_tmm.py) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证）<br>源码说明：Submit one actual web TMM job from previously generated spatial observations. | 接口：get；依赖：json, pathlib, urllib；文件字面量：tmm_live_receipt.json（完整I/O见源码） | 研究/工具源码；`11dbe802ef80` |
| [optical_spectrum_web_gpu_20261011/verify.py](../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/verify.py) | 接口或结果验证（名称与接口推断，非运行认证）<br>源码说明：API and observation-contract regression, plus actual completed GPU output audit. | 接口：Contracts；依赖：app, io, json, numpy, os, pathlib, remote_tasks, tempfile, unittest；文件字面量：config.json, request.json, observation.npz, obs.npz, spectrum.npz, summary.json, qualification_1686832.json, joint_spectra.npz（完整I/O见源码） | 研究/工具源码；`af467a6edb66` |
### optical_spectrum_web_multi_roi_20261009

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [optical_spectrum_web_multi_roi_20261009/app.py](../../work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/app.py) | 本地网页HTTP/API服务、任务管理和结果导入/导出<br>源码说明：Single-worker local optical simulation service. | 接口：snapshot, compute, index, plotly_source, plotting_library, defaults, status, reference, create_job, get_job …；依赖：concurrent, datetime, flask, functools, hashlib, io, json, numpy, pathlib, simulator, threading, uuid；文件字面量：result.json, spectrum.npz, multi_roi.npz, {job_id}.csv（完整I/O见源码） | 研究/工具源码；`730182ac99fb` |
| [optical_spectrum_web_multi_roi_20261009/audit_delivery.py](../../work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/audit_delivery.py) | 交付文件/来源/结果完整性审计（名称与接口推断，非运行认证）<br>源码说明：Audit saved UI jobs and actual downloads without launching new simulations. | 接口：legacy_audit, main；依赖：hashlib, io, json, numpy, pathlib, simulator, urllib；文件字面量：*/result.json, delivery_audit.json, multi_roi.npz（完整I/O见源码） | 研究/工具源码；`6eba2553c414` |
| [optical_spectrum_web_multi_roi_20261009/continuous_receiver.py](../../work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/continuous_receiver.py) | 连续圆pupil及多ROI的E/H法向能流、路径Gram矩阵积分<br>源码说明：Continuous circular-pupil quadrature, SI units and exp(-i omega t). The sampled RF-port field is a finite-window midpoint representation. We do NOT claim to restore fields lost outside that window. Quadrature integrates the pupil  | 接口：disk, gram, gram_many, value, transform_unit_test；依赖：finufft, numpy | 研究/工具源码；`e9873fa790cc` |
| [optical_spectrum_web_multi_roi_20261009/simulator.py](../../work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/simulator.py) | 网页参数校验、结构/ROI布局、空间/TMM光谱及仪器响应生成<br>源码说明：Browser adapter for the existing TMM, vector cavity and strict instrument. | 接口：Cancelled, validate, roi_layout, parameters, instrument, WebCavity, central_factors, direct_grams, direct_gram, reconstruct_current …；依赖：continuous_receiver, copy, fullband_limit, interfaces, json, numpy, pathlib, scipy, spatial, sys, threadpoolctl, time, v16_optimiz | 研究/工具源码；`bfac0b985332` |
| [optical_spectrum_web_multi_roi_20261009/start.cmd](../../work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/start.cmd) | 启动对应本地网页服务与Python入口 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`024e5b7ce120` |
| [optical_spectrum_web_multi_roi_20261009/static/app.js](../../work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/static/app.js) | 网页参数交互、API任务提交/轮询、光谱/残差绘图与下载 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`05711d056835` |
| [optical_spectrum_web_multi_roi_20261009/static/index.html](../../work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/static/index.html) | 网页参数面板、计算/解算控件与图表页面结构 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`885d97352999` |
| [optical_spectrum_web_multi_roi_20261009/static/style.css](../../work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/static/style.css) | 网页布局、控件、颜色与图表显示样式 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`c7f832c41dde` |
| [optical_spectrum_web_multi_roi_20261009/verify.py](../../work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/verify.py) | 接口或结果验证（名称与接口推断，非运行认证）<br>源码说明：Adapter regression checks; output remains in the isolated web result folder. | 接口：main；依赖：json, numpy, paired, pathlib, simulator, spatial；文件字面量：adapter_verification.json（完整I/O见源码） | 研究/工具源码；`f54bf6169c87` |
| [optical_spectrum_web_multi_roi_20261009/verify_multi_roi.py](../../work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/verify_multi_roi.py) | 接口或结果验证（名称与接口推断，非运行认证）<br>源码说明：Multi-ROI shared-field regression and narrow-band integration evidence. | 接口：main；依赖：continuous_receiver, hashlib, importlib, io, json, numpy, simulator, time；文件字面量：multi_roi_verification.json（完整I/O见源码） | 研究/工具源码；`851529799e69` |
| [optical_spectrum_web_multi_roi_20261009/verify_upgrade.py](../../work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/verify_upgrade.py) | 接口或结果验证（名称与接口推断，非运行认证）<br>源码说明：Regression, explicit-sum receiver and persisted narrow-band API checks. | 接口：explicit_receiver, main；依赖：continuous_receiver, hashlib, importlib, json, numpy, simulator, time, types；文件字面量：result.json, adapter_verification.json（完整I/O见源码） | 研究/工具源码；`281e5255bf40` |
### optical_spectrum_web_unknown_film_20261011

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [optical_spectrum_web_unknown_film_20261011/app.py](../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/app.py) | 本地网页HTTP/API服务、任务管理和结果导入/导出<br>源码说明：Independent local web upgrade; pinned CPU/GPU physics remain untouched. | 接口：worker, create, local_writes, baseline, gpu_resource_policy, create_remote, upload, status_gpu, active_gpu, cancel_gpu …；依赖：concurrent, flask, importlib, io, json, numpy, os, pathlib, remote_tasks, sys, threading, uuid；文件字面量：config.json, request.json, observations.npz, multi_roi.npz, result.json, spectrum.csv, summary.json, job.json（完整I/O见源码） | 研究/工具源码；`f6dc080f4227` |
| [optical_spectrum_web_unknown_film_20261011/audit_live.py](../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/audit_live.py) | 交付文件/来源/结果完整性审计（名称与接口推断，非运行认证） | 依赖：io, json, numpy, pathlib, urllib；文件字面量：live_receipt.json, live_audit.json（完整I/O见源码） | 研究/工具源码；`ee37cf44abe2` |
| [optical_spectrum_web_unknown_film_20261011/remote_tasks.py](../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/remote_tasks.py) | 网页远程任务提交、状态轮询、回收与异常处理（静态源码/接口归类，未新增运行认证）<br>源码说明：Server-side SSH/Slurm bridge. No credentials or shell commands from browser. | 接口：call, ssh, put, get, validate_setup, validate_high_tilt_setup, inverse_is_exploratory, validate_unknown, normalize_observations, read_upload …；依赖：explore_contract, io, json, numpy, pathlib, re, shlex, subprocess, sys, time, web_gpu_policy, zipfile；文件字面量：inverse_1686841/manifest.json, job.json, /config.json, /device_qualification.json, request.json, /observations.npz, config.json, observations.npz, sum（完整I/O见源码） | 研究/工具源码；`44c3010c4a74` |
| [optical_spectrum_web_unknown_film_20261011/start.cmd](../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/start.cmd) | 启动对应本地网页服务与Python入口 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`cc23b2690ebc` |
| [optical_spectrum_web_unknown_film_20261011/static/app.js](../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/static/app.js) | 网页参数交互、API任务提交/轮询、光谱/残差绘图与下载 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`2401f23498e8` |
| [optical_spectrum_web_unknown_film_20261011/static/index.html](../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/static/index.html) | 网页参数面板、计算/解算控件与图表页面结构 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`cf236d48c6d5` |
| [optical_spectrum_web_unknown_film_20261011/static/style.css](../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/static/style.css) | 网页布局、控件、颜色与图表显示样式 | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`c7f832c41dde` |
| [optical_spectrum_web_unknown_film_20261011/static/unknown.js](../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/static/unknown.js) | 未知膜厚网页交互、七参数反演提交及结果显示（静态源码/接口归类，未新增运行认证）<br>源码说明：Separate version extension. Existing known-film controls remain unchanged. | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`b9c099413dd8` |
| [optical_spectrum_web_unknown_film_20261011/test_live.py](../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/test_live.py) | 对应模块/阶段/网页端测试入口（静态源码/接口归类，未新增运行认证） | 依赖：json, pathlib, urllib；文件字面量：live_receipt.json（完整I/O见源码） | 研究/工具源码；`460793e9298b` |
| [optical_spectrum_web_unknown_film_20261011/verify.py](../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/verify.py) | 接口或结果验证（名称与接口推断，非运行认证） | 接口：Contracts；依赖：app, io, json, numpy, os, pathlib, remote_tasks, unittest；文件字面量：config.json, obs.npz（完整I/O见源码） | 研究/工具源码；`10a1796c3315` |
### 根目录独立脚本

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [plot_npz_spectrum_interactive.py](../../work/02_analysis_code/plot_npz_spectrum_interactive.py) | 已有结果可视化/统计图生成（名称与接口推断，非运行认证）<br>源码说明：Interactively plot measured spectra stored in STACK_simu NPZ files. Examples -------- python plot_npz_spectrum_interactive.py path/to/file.npz python plot_npz_spectrum_interactive.py first.npz second.npz | 接口：parse_args, scalar, main；CLI：--spectrum-key, --wavelength-key；依赖：__future__, argparse, matplotlib, numpy, pathlib | 研究/工具源码；`63f039fee6f7` |
| [plot_v12_air_angle_compensation.py](../../work/02_analysis_code/plot_v12_air_angle_compensation.py) | 已有结果可视化/统计图生成（名称与接口推断，非运行认证）<br>源码说明：Classified Air-angle compensation scatter plot for V12 220-580 nm results. | 接口：_statistics, _plot_panel, _write_markdown, main；CLI：--input, --output-dir；依赖：__future__, argparse, json, matplotlib, numpy, pandas, pathlib, scipy；文件字面量：v12_air_angle_compensation_classified_scatter.png, v12_air_angle_compensation_regression_summary.json（完整I/O见源码） | 研究/工具源码；`c3a2d5974402` |
| [plot_v12_fixed_angle_band_heatmaps.py](../../work/02_analysis_code/plot_v12_fixed_angle_band_heatmaps.py) | 已有结果可视化/统计图生成（名称与接口推断，非运行认证）<br>源码说明：Create paired-band V12 Air/film heatmaps from the split result workbooks. The source workbooks are read-only. Within each band, all realizations are included in the mean even when ''boundary_hits'' is non-empty. Both bands are req | 接口：_realization, _factor, _load_sheet, _aggregate, _format_value, _matrix, _draw_panel, _plot, main；CLI：--band-220, --band-450, --output-dir；依赖：__future__, argparse, json, matplotlib, numpy, pandas, pathlib, re, typing；文件字面量：v12_fixed_angle_{sheet}_air_film_band_heatmap_1000x800px.png, v12_fixed_angle_band_heatmap_summary.json（完整I/O见源码） | 研究/工具源码；`38195dbcc10a` |
### spectral_fft_nufft_20261008

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [spectral_fft_nufft_20261008/analyze.py](../../work/02_analysis_code/spectral_fft_nufft_20261008/analyze.py) | 等波数FFT、原始非均匀波数NUFFT与粗腔长峰细化（静态源码/接口归类，未新增运行认证）<br>源码说明：Reproduce spectral FFT and compare weighted native-q NUFFT, read-only inputs. | 接口：trap_weights, detrend, native_transform, continuous_peak, main；依赖：finufft, hashlib, json, matplotlib, numpy, pathlib, scipy, sys；文件字面量：summary.json, frequency_comparison.npz, fft_nufft_comparison.png（完整I/O见源码） | 研究/工具源码；`b8414a73e8d5` |
### 根目录独立脚本

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [stackrt_vs_tmm_inverse_validation.py](../../work/02_analysis_code/stackrt_vs_tmm_inverse_validation.py) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证） | 接口：stackrt_material_n, stackrt_reflectance, StackRTObservationFactory, make_nominal_tmm_observation, save_comparison_plot, run_scenario, write_report, run_validation, parse_args, main；CLI：--cases, --include-cavity, --mc-trials, --truth-samples, --multistarts, --max-nfev, --random-seed, --spectral-resolution-nm, --noise-sigmas, --wavelength-offset-sigma-nm, --wavelength-scale-；依赖：__future__, argparse, dataclasses, json, matplotlib, numpy, os, pandas, pathlib, sys, time, tmm_inverse_validation_robust；文件字面量：stackrt_vs_tmm_mae.png, fit_results.csv, metrics_summary.csv, config_a | 研究/工具源码；`65dfdbf7d49e` |
| [stackrt_vs_tmm_inverse_validation_v2.py](../../work/02_analysis_code/stackrt_vs_tmm_inverse_validation_v2.py) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证） | 接口：stackrt_material_n, stackrt_reflectance, StackRTObservationFactory, make_nominal_tmm_observation, save_comparison_plot, run_scenario, write_report, run_validation, parse_args, main；CLI：--cases, --include-cavity, --mc-trials, --truth-samples, --multistarts, --max-nfev, --random-seed, --spectral-resolution-nm, --noise-sigmas, --wavelength-offset-sigma-nm, --wavelength-scale-；依赖：__future__, argparse, dataclasses, json, matplotlib, numpy, os, pandas, pathlib, sys, time, tmm_inverse_validation_robust；文件字面量：stackrt_vs_tmm_mae.png, fit_results.csv, metrics_summary.csv, config_a | 研究/工具源码；`3d14e3baebd8` |
| [stackrt_zemax_compare.py](../../work/02_analysis_code/stackrt_zemax_compare.py) | 不同实现或观测结果比较（名称与接口推断，非运行认证）<br>源码说明：Wavelength range 500nm to 700nm with 0.01nm resolution Generate wavelength array | 接口：run_simulation；依赖：matplotlib, numpy, os, pandas, sys；文件字面量：results/zemax_compare_stackrt.csv, results/zemax_compare_full.png, results/zemax_compare_zoom.png（完整I/O见源码） | 研究/工具源码；`23250d989287` |
| [tmm_combination_noise_pipeline_v8.py](../../work/02_analysis_code/tmm_combination_noise_pipeline_v8.py) | 噪声注入/等级/恢复分析（名称与接口推断，非运行认证）<br>源码说明：Lumerical StackRT combination-noise generation and Python TMM inversion. | 接口：FitConfig, scalar, parameter_unit, bounds_arrays, material_n, propagation_cosines, vector_to_thickness_um, tmm_reflectance, reflector_to_air_angle_deg, load_fit_input …；CLI：--output-root, --show-fdtd, --repeats, --seed, --smoke, --global-popsize, --global-maxiter, --multistarts, --max-nfev, --local-gtol；依赖：__future__, argparse, concurrent, dataclasses, datetime, json, math, matplotlib, numpy, os, pandas, pathlib, scipy, sys, time；文件字面量：cavity_error_boxplot.png, noise_factor_accuracy_heatmaps.png, representative_fits.png, r{realization_index:04d}_seed{seed}.npz, dataset_i | 研究/工具源码；`5be61cd06536` |
| [tmm_compare_L_P_MAP.py](../../work/02_analysis_code/tmm_compare_L_P_MAP.py) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证） | 接口：FitConfig, scalar, parameter_unit, bounds_arrays, material_n, propagation_cosines, vector_to_thickness_um, tmm_reflectance, reflector_to_air_angle_deg, load_fit_input …；CLI：--input-dir, --pattern, --output-dir, --instances-per-case, --theta-prior-deg, --theta-prior-sigma-deg, --wavelength-min-nm, --wavelength-max-nm, --stride, --global-stride, --global-popsize,；依赖：__future__, argparse, concurrent, dataclasses, datetime, json, math, matplotlib, numpy, pandas, pathlib, scipy, time；文件字面量：static_spectrum_*.npz, selected_inputs.csv, comparison_results.csv, multistart_comparis | 研究/工具源码；`4b09b18ccfb5` |
### tmm_inverse_validation

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [tmm_inverse_validation/run_tmm_inverse_validation.py](../../work/02_analysis_code/tmm_inverse_validation/run_tmm_inverse_validation.py) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证） | 接口：ValidationConfig, material_n, characteristic_admittance, tmm_reflectance, case_layers, nominal_thicknesses_um, case_definition, param_to_um, param_from_um, apply_params …；CLI：--mc-trials, --truth-samples, --max-nfev, --random-seed, --noise-sigmas, --no-affine；依赖：__future__, argparse, dataclasses, json, math, matplotlib, numpy, pandas, pathlib, scipy, time；文件字面量：example_fit_{case_name}_noise_{noise:g}.png, error_vs_noise_mae.png, correlation_{case}.png, fit_results.csv, metrics_summary.csv, config_and_outputs.（完整I/O见源码） | 研究/工具源码；`2d48ab7c5f1a` |
### 根目录独立脚本

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [tmm_inverse_validation_robust.py](../../work/02_analysis_code/tmm_inverse_validation_robust.py) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证） | 接口：ValidationConfig, wavelength_axis, material_n, characteristic_admittance, tmm_reflectance, case_layers, nominal_thicknesses_um, case_definition, default_cases, param_to_um …；CLI：--cases, --mc-trials, --truth-samples, --multistarts, --max-nfev, --random-seed, --spectral-resolution-nm, --noise-sigmas, --wavelength-offset-sigma-nm, --wavelength-scale-sigma-ppm, --mater；依赖：__future__, argparse, dataclasses, json, math, matplotlib, numpy, pandas, pathlib, scipy, time, typing；文件字面量：robust_error_vs_noise_mae.png, example_fit_{case_name}_{scenario}.png, metrics_summary.csv, fit_ | 研究/工具源码；`44c31e4d412f` |
| [tmm_joint_inversion_lockin.py](../../work/02_analysis_code/tmm_joint_inversion_lockin.py) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证）<br>源码说明：Fit units: Air in um, films in nm. | 接口：FitConfig, material_n, characteristic_admittance, tmm_reflectance, find_latest_npz, fit_vector_to_um, initial_vector, bounds_arrays, dI_dair_model, robust_sigma …；CLI：--input-npz, --amplitude-nm, --wavelength-min-nm, --wavelength-max-nm, --stride, --derivative-step-um, --multistarts, --max-nfev, --random-seed, --no-prior, --loss, --modes；依赖：__future__, argparse, dataclasses, json, math, matplotlib, numpy, pandas, pathlib, scipy, time；文件字面量：dynamic_spectra_*.npz, fit_results.csv, multistart_results.csv, best_fit_spectrum.png, best_fit_dIdL.png, joint_residual.png, jacobia | 研究/工具源码；`a8a737c72a4e` |
| [tmm_joint_inversion_lockin_v2.py](../../work/02_analysis_code/tmm_joint_inversion_lockin_v2.py) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证） | 接口：FitConfig, material_n, characteristic_admittance, tmm_reflectance, fit_vector_to_um, initial_vector, bounds_arrays, dI_dair_model, robust_sigma, load_measurement …；CLI：--input-npz, --amplitude-nm, --wavelength-min-nm, --wavelength-max-nm, --stride, --derivative-step-um, --multistarts, --max-nfev, --random-seed, --no-prior, --loss, --modes；依赖：__future__, argparse, dataclasses, json, math, matplotlib, numpy, pandas, pathlib, scipy, time；文件字面量：dynamic_spectra_20260714_161153.npz, fit_results.csv, multistart_results.csv, best_fit_spectrum.png, best_fit_dIdL.png, joint_residu | 研究/工具源码；`66e02840eda9` |
| [tmm_joint_inversion_lockin_v3.py](../../work/02_analysis_code/tmm_joint_inversion_lockin_v3.py) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证） | 接口：FitConfig, material_n, characteristic_admittance, tmm_reflectance, fit_vector_to_um, bounds_arrays, finite_modulation_observables, robust_sigma, load_measurement, make_residual …；CLI：--input-npz, --amplitude-nm, --wavelength-min-nm, --wavelength-max-nm, --stride, --multistarts, --max-nfev, --global-popsize, --global-maxiter, --global-stride, --global-phase-samples, --loc；依赖：__future__, argparse, dataclasses, json, math, matplotlib, numpy, pandas, pathlib, scipy, time；文件字面量：dynamic_spectra_high_20260716_164051.npz, fit_results.csv, multistart_results.csv, best_fit_spectru | 研究/工具源码；`97badee2350a` |
| [tmm_joint_inversion_lockin_v4.py](../../work/02_analysis_code/tmm_joint_inversion_lockin_v4.py) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证） | 接口：FitConfig, material_n, parameter_unit, air_phase_length_um, propagation_cosines, oblique_tmm_reflectance, fit_vector_to_um, finite_modulation_observables, bounds_arrays, robust_sigma …；CLI：--inputs, --input-dir, --pattern, --output-dir, --max-files, --amplitude-nm, --wavelength-min-nm, --wavelength-max-nm, --stride, --multistarts, --max-nfev, --global-popsize, --global-maxiter；依赖：__future__, argparse, dataclasses, json, math, matplotlib, numpy, pandas, pathlib, scipy, time；文件字面量：best_fit_spectrum.png, best_fit_dIdL.png, joint_residual.png, jacobian_singular_values.png, f | 研究/工具源码；`ca6ac0be697c` |
| [tmm_joint_inversion_lockin_v6.py](../../work/02_analysis_code/tmm_joint_inversion_lockin_v6.py) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证） | 接口：FitConfig, material_n, parameter_unit, air_phase_length_um, propagation_cosines, oblique_tmm_reflectance, fit_vector_to_um, static_spectrum_model, bounds_arrays, robust_sigma …；CLI：--inputs, --input-dir, --pattern, --output-dir, --max-files, --wavelength-min-nm, --wavelength-max-nm, --stride, --multistarts, --max-nfev, --global-popsize, --global-maxiter, --global-strid；依赖：__future__, argparse, dataclasses, json, math, matplotlib, numpy, pandas, pathlib, scipy, time；文件字面量：best_fit_static_spectrum.png, jacobian_singular_values.png, fit_results.csv, multistart_results.csv,  | 研究/工具源码；`ca580a6bd207` |
| [tmm_joint_inversion_v10.py](../../work/02_analysis_code/tmm_joint_inversion_v10.py) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证）<br>源码说明：V10 固定报告轴光谱的六参数 TMM + 光谱仪响应反演。 拟合参数顺序固定为： [Air_um, HSQ_nm, PSS_nm, SOC_nm, TiO2_nm, reflector_angle_deg] 本文件只使用 main_v10.py 输出的固定 reported 波长轴和 spectrum_measured。隐藏的 true_pixel_center_wavelengths、光谱仪真实轴误差、光源漂移、材料扰动、真实膜厚和真实 角度均不得进入 | 接口：FitConfig, scalar, parameter_unit, bounds_arrays, material_n, propagation_cosines, vector_to_thickness_um, tmm_reflectance, source_power_envelope, quantum_efficiency …；CLI：--inputs, --input-dir, --pattern, --output-dir, --max-files, --wavelength-min-nm, --wavelength-max-nm, --stride, --global-stride, --global-forward-model, --global-popsize, --global-maxiter, ；依赖：__future__, argparse, concurrent, dataclasses, datetime, json, math, matplotlib, numpy, pandas, pathlib, scipy, time；文件字面量：cavity_error_boxplot.png, noise_factor_accuracy_heatmaps.png, representative_fits.png, s | 研究/工具源码；`d0c5076deef9` |
| [tmm_joint_inversion_v12.py](../../work/02_analysis_code/tmm_joint_inversion_v12.py) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证）<br>源码说明：V12 fixed-angle five-parameter strict TMM inversion. The fitted parameters are ''[Air, HSQ, PSS, SOC, TiO2]''. Angle is read from the independent experiment-visible measurement stored by ''main_v12.py'' and is fixed in every globa | 接口：FitConfig, scalar, bounds_arrays, full_parameters, boundary_metrics, penalized_objective, load_fit_input, load_evaluation_truth, latin_hypercube_population, select_diverse_candidates …；CLI：--input-dir, --pattern, --output-dir, --max-files, --wavelength-min-nm, --wavelength-max-nm, --global-stride, --global-popsize, --global-maxiter, --multistarts, --max-nfev, --local-gtol, --r；依赖：__future__, argparse, csv, dataclasses, datetime, json, math, numpy, pathlib, scipy, sys, time, tmm_joint_inversion_v10, typing；文件字面量：static_spectrum_*.npz, v12_cpu_results.json, v12_cpu_table.c | 研究/工具源码；`43ca3fb4d413` |
| [tmm_joint_inversion_v8.py](../../work/02_analysis_code/tmm_joint_inversion_v8.py) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证） | 接口：FitConfig, scalar, parameter_unit, bounds_arrays, material_n, propagation_cosines, vector_to_thickness_um, tmm_reflectance, reflector_to_air_angle_deg, load_fit_input …；CLI：--inputs, --input-dir, --pattern, --output-dir, --max-files, --wavelength-min-nm, --wavelength-max-nm, --stride, --global-stride, --global-popsize, --global-maxiter, --multistarts, --max-nfe；依赖：__future__, argparse, concurrent, dataclasses, datetime, json, math, matplotlib, numpy, pandas, pathlib, scipy, time；文件字面量：cavity_error_boxplot.png, noise_factor_accuracy_heatmaps.png, representative_fits.png,  | 研究/工具源码；`db9ce6915c50` |
| [tmm_joint_inversion_v9.py](../../work/02_analysis_code/tmm_joint_inversion_v9.py) | 薄膜TMM及光谱拟合/对照（名称与接口推断，非运行认证）<br>源码说明：V9 单帧静态光谱六参数 TMM 反演。 拟合参数顺序固定为： [Air_um, HSQ_nm, PSS_nm, SOC_nm, TiO2_nm, reflector_angle_deg] 本文件只读取 main_v9.py 输出的“光谱仪估计校正轴”和参考归一化测量光谱。真实物理 波长轴、真实膜厚、真实角度和噪声 realization 仅用于输入契约审计或拟合完成后的误差 统计，不能进入 model、residual、全局搜索起点或候选结果排序。 求解 | 接口：FitConfig, scalar, parameter_unit, bounds_arrays, material_n, propagation_cosines, vector_to_thickness_um, tmm_reflectance, reflector_to_air_angle_deg, load_fit_input …；CLI：--inputs, --input-dir, --pattern, --output-dir, --max-files, --wavelength-min-nm, --wavelength-max-nm, --stride, --global-stride, --global-popsize, --global-maxiter, --multistarts, --max-nfe；依赖：__future__, argparse, concurrent, dataclasses, datetime, json, math, matplotlib, numpy, pandas, pathlib, scipy, time；文件字面量：cavity_error_boxplot.png, noise_factor_accuracy_heatmaps.png, representative_fits.png,  | 研究/工具源码；`80ff6aca073d` |
### virtuallab_logo_control_20260926

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [virtuallab_logo_control_20260926/probe_logo.py](../../work/02_analysis_code/virtuallab_logo_control_20260926/probe_logo.py) | 软件/运行时/API可用性探针（名称与接口推断，非运行认证）<br>源码说明：Controlled VLF 7.6.1 Logo / Classic Field Tracing test. Vendor setups and binaries are read-only. No license or registry modifications. The --prepare-only option never starts VirtualLab or loads its assemblies. | 接口：save, digest, readable, api_child, make_command, inspect_outputs, parent；CLI：--mode, --prepare-only, --timeout, --child；依赖：argparse, hashlib, json, os, pathlib, shutil, subprocess, sys, time, traceback, xml；文件字面量：api_result.json, manifest.json, process.json, launch_error.json, result.json（完整I/O见源码） | 研究/工具源码；`75d603339e9f` |
| [virtuallab_logo_control_20260926/probe_logo_ascii_output.py](../../work/02_analysis_code/virtuallab_logo_control_20260926/probe_logo_ascii_output.py) | 软件/运行时/API可用性探针（名称与接口推断，非运行认证）<br>源码说明：Controlled VLF 7.6.1 Logo / Classic Field Tracing test. Vendor setups and binaries are read-only. No license or registry modifications. The --prepare-only option never starts VirtualLab or loads its assemblies. | 接口：save, digest, readable, api_child, make_command, inspect_outputs, parent；CLI：--mode, --prepare-only, --timeout, --child；依赖：argparse, hashlib, json, os, pathlib, shutil, subprocess, sys, time, traceback, xml；文件字面量：api_result.json, manifest.json, process.json, launch_error.json, result.json（完整I/O见源码） | 研究/工具源码；`8e7befbcef1c` |
| [virtuallab_logo_control_20260926/probe_logo_interactive_trial.py](../../work/02_analysis_code/virtuallab_logo_control_20260926/probe_logo_interactive_trial.py) | 软件/运行时/API可用性探针（名称与接口推断，非运行认证）<br>源码说明：Controlled VLF 7.6.1 Logo / Classic Field Tracing test. Vendor setups and binaries are read-only. No license or registry modifications. The --prepare-only option never starts VirtualLab or loads its assemblies. | 接口：save, digest, readable, api_child, make_command, inspect_outputs, parent；CLI：--mode, --prepare-only, --timeout, --child；依赖：argparse, hashlib, json, os, pathlib, shutil, subprocess, sys, time, traceback, xml；文件字面量：api_result.json, manifest.json, process.json, launch_error.json, result.json（完整I/O见源码） | 研究/工具源码；`ee7491b57b87` |
| [virtuallab_logo_control_20260926/probe_vendor_batch_20260927.py](../../work/02_analysis_code/virtuallab_logo_control_20260926/probe_vendor_batch_20260927.py) | 软件/运行时/API可用性探针（名称与接口推断，非运行认证）<br>源码说明：Run the GUI-exported VirtualLab batch command once, preserving evidence. Only processes launched for this run are stopped on timeout. Existing GUI sessions are not modified. The vendor-generated files remain untouched. | 接口：digest, vlf_pids, save, main；依赖：datetime, hashlib, json, os, pathlib, psutil, subprocess, time；文件字面量：result.json（完整I/O见源码） | 研究/工具源码；`fb3af0184469` |
| [virtuallab_logo_control_20260926/run_logo_api.cmd](../../work/02_analysis_code/virtuallab_logo_control_20260926/run_logo_api.cmd) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`0eb1689e4f9e` |
| [virtuallab_logo_control_20260926/run_logo_batch.cmd](../../work/02_analysis_code/virtuallab_logo_control_20260926/run_logo_batch.cmd) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`4958ac0baaa6` |
| [virtuallab_logo_control_20260926/test_probe_logo.py](../../work/02_analysis_code/virtuallab_logo_control_20260926/test_probe_logo.py) | 软件/运行时/API可用性探针（名称与接口推断，非运行认证）<br>源码说明：Offline harness checks. Never loads or starts VirtualLab; retains fixtures. | 接口：HarnessTests；依赖：json, pathlib, probe_logo, time, unittest；文件字面量：api_result.json（完整I/O见源码） | 研究/工具源码；`29134b314891` |
### virtuallab_python_probe_20260924

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [virtuallab_python_probe_20260924/fetch_dependencies.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/fetch_dependencies.py) | 下载软件Python探针依赖与来源记录（静态源码/接口归类，未新增运行认证）<br>源码说明：Fetch pure Python.NET wheels from official PyPI, verify published hashes. | 依赖：hashlib, json, pathlib, urllib；文件字面量：sources.json（完整I/O见源码） | 研究/工具源码；`595b06f0c9c4` |
| [virtuallab_python_probe_20260924/official/SampleFiles/bootstrap.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/official/SampleFiles/bootstrap.py) | 初始化官方Python/.NET运行时及软件路径（静态源码/接口归类，未新增运行认证）<br>源码说明：Lightweight environment check for TUT.0131. This module only checks whether the Python packages needed by the use case are available in the currently selected interpreter. It does not install anything automatically. | 接口：_print_status, _get_pip_version, check_python_packages, check_environment；依赖：__future__, configparser, importlib, pathlib, subprocess, sys, typing | 第三方官方示例/包装器副本；`ef112eeb02fa` |
| [virtuallab_python_probe_20260924/official/SampleFiles/main.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/official/SampleFiles/main.py) | 官方光纤耦合示例主调用流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Python-Version: 3.10 Packages: Check requirements.txt! (run "pip install -r requirements.txt") Check README.html for further information! | 接口：_print_diagnostics, single_run；依赖：bootstrap, pathlib, sys, time, traceback | 第三方官方示例/包装器副本；`b5d5e7b20f5e` |
| [virtuallab_python_probe_20260924/official/SampleFiles/vlfpy/__init__.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/official/SampleFiles/vlfpy/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：read configuration file get paths get global settings | 接口：__add_assembly_redirect；依赖：System, VirtualLabAPI, VirtualLabWrapperAPI, clr, configparser, pathlib, sys | 第三方官方示例/包装器副本；`069b4d15215b` |
| [virtuallab_python_probe_20260924/official/SampleFiles/vlfpy/objects.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/official/SampleFiles/vlfpy/objects.py) | 官方封装的光学对象/参数接口（静态源码/接口归类，未新增运行认证） | 接口：PhysicalPropertyPy, PhysicalValueBase, PhysicalValue, PhysicalValueComplex, Document；依赖：abc, enum, pathlib | 第三方官方示例/包装器副本；`6c4b7190423a` |
| [virtuallab_python_probe_20260924/official/SampleFiles/vlfpy/simulation.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/official/SampleFiles/vlfpy/simulation.py) | 官方光学系统加载、执行与结果接口（静态源码/接口归类，未新增运行认证） | 接口：path_check, ParameterSet, DetectorResultCollection, OpticalSetup, parameter_scan_1D, parameter_scan_2D；依赖：System, objects, pathlib, typing | 第三方官方示例/包装器副本；`65317da46ae0` |
| [virtuallab_python_probe_20260924/probe.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/probe.py) | 软件/运行时/API可用性探针（名称与接口推断，非运行认证）<br>源码说明：Audited probe of the unmodified official LightTrans TUT.0131 wrapper. Only config.ini is customized in a versioned working copy. No licensing, GUI automation or vendor assembly changes are performed. | 接口：prepare, child, parent；CLI：--mode, --child, --working, --output；依赖：argparse, hashlib, json, os, pathlib, shutil, subprocess, sys, time, traceback, zipfile；文件字面量：official_hashes.json, VirtualLab.runtimeconfig.json, result.json, process.json（完整I/O见源码） | 研究/工具源码；`36f1290bb8a5` |
| [virtuallab_python_probe_20260924/probe_types.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/probe_types.py) | 软件/运行时/API可用性探针（名称与接口推断，非运行认证）<br>源码说明：Probe: enumerate file types supported by the installed VirtualLab engine. | 依赖：json, pathlib, sys；文件字面量：VirtualLab.runtimeconfig.json, probe_types_result.json（完整I/O见源码） | 研究/工具源码；`b6e280615d3c` |
| [virtuallab_python_probe_20260924/run_test.cmd](../../work/02_analysis_code/virtuallab_python_probe_20260924/run_test.cmd) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`a7e47bd5ca1f` |
| [virtuallab_python_probe_20260924/runs/20260924T222229_default/SampleFiles/bootstrap.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222229_default/SampleFiles/bootstrap.py) | 初始化官方Python/.NET运行时及软件路径（静态源码/接口归类，未新增运行认证）<br>源码说明：Lightweight environment check for TUT.0131. This module only checks whether the Python packages needed by the use case are available in the currently selected interpreter. It does not install anything automatically. | 接口：_print_status, _get_pip_version, check_python_packages, check_environment；依赖：__future__, configparser, importlib, pathlib, subprocess, sys, typing | 第三方官方示例/包装器副本；`ef112eeb02fa` |
| [virtuallab_python_probe_20260924/runs/20260924T222229_default/SampleFiles/main.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222229_default/SampleFiles/main.py) | 官方光纤耦合示例主调用流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Python-Version: 3.10 Packages: Check requirements.txt! (run "pip install -r requirements.txt") Check README.html for further information! | 接口：_print_diagnostics, single_run；依赖：bootstrap, pathlib, sys, time, traceback | 第三方官方示例/包装器副本；`b5d5e7b20f5e` |
| [virtuallab_python_probe_20260924/runs/20260924T222229_default/SampleFiles/vlfpy/__init__.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222229_default/SampleFiles/vlfpy/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：read configuration file get paths get global settings | 接口：__add_assembly_redirect；依赖：System, VirtualLabAPI, VirtualLabWrapperAPI, clr, configparser, pathlib, sys | 第三方官方示例/包装器副本；`069b4d15215b` |
| [virtuallab_python_probe_20260924/runs/20260924T222229_default/SampleFiles/vlfpy/objects.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222229_default/SampleFiles/vlfpy/objects.py) | 官方封装的光学对象/参数接口（静态源码/接口归类，未新增运行认证） | 接口：PhysicalPropertyPy, PhysicalValueBase, PhysicalValue, PhysicalValueComplex, Document；依赖：abc, enum, pathlib | 第三方官方示例/包装器副本；`6c4b7190423a` |
| [virtuallab_python_probe_20260924/runs/20260924T222229_default/SampleFiles/vlfpy/simulation.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222229_default/SampleFiles/vlfpy/simulation.py) | 官方光学系统加载、执行与结果接口（静态源码/接口归类，未新增运行认证） | 接口：path_check, ParameterSet, DetectorResultCollection, OpticalSetup, parameter_scan_1D, parameter_scan_2D；依赖：System, objects, pathlib, typing | 第三方官方示例/包装器副本；`65317da46ae0` |
| [virtuallab_python_probe_20260924/runs/20260924T222237_coreclr/SampleFiles/bootstrap.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222237_coreclr/SampleFiles/bootstrap.py) | 初始化官方Python/.NET运行时及软件路径（静态源码/接口归类，未新增运行认证）<br>源码说明：Lightweight environment check for TUT.0131. This module only checks whether the Python packages needed by the use case are available in the currently selected interpreter. It does not install anything automatically. | 接口：_print_status, _get_pip_version, check_python_packages, check_environment；依赖：__future__, configparser, importlib, pathlib, subprocess, sys, typing | 第三方官方示例/包装器副本；`ef112eeb02fa` |
| [virtuallab_python_probe_20260924/runs/20260924T222237_coreclr/SampleFiles/main.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222237_coreclr/SampleFiles/main.py) | 官方光纤耦合示例主调用流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Python-Version: 3.10 Packages: Check requirements.txt! (run "pip install -r requirements.txt") Check README.html for further information! | 接口：_print_diagnostics, single_run；依赖：bootstrap, pathlib, sys, time, traceback | 第三方官方示例/包装器副本；`b5d5e7b20f5e` |
| [virtuallab_python_probe_20260924/runs/20260924T222237_coreclr/SampleFiles/vlfpy/__init__.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222237_coreclr/SampleFiles/vlfpy/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：read configuration file get paths get global settings | 接口：__add_assembly_redirect；依赖：System, VirtualLabAPI, VirtualLabWrapperAPI, clr, configparser, pathlib, sys | 第三方官方示例/包装器副本；`069b4d15215b` |
| [virtuallab_python_probe_20260924/runs/20260924T222237_coreclr/SampleFiles/vlfpy/objects.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222237_coreclr/SampleFiles/vlfpy/objects.py) | 官方封装的光学对象/参数接口（静态源码/接口归类，未新增运行认证） | 接口：PhysicalPropertyPy, PhysicalValueBase, PhysicalValue, PhysicalValueComplex, Document；依赖：abc, enum, pathlib | 第三方官方示例/包装器副本；`6c4b7190423a` |
| [virtuallab_python_probe_20260924/runs/20260924T222237_coreclr/SampleFiles/vlfpy/simulation.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222237_coreclr/SampleFiles/vlfpy/simulation.py) | 官方光学系统加载、执行与结果接口（静态源码/接口归类，未新增运行认证） | 接口：path_check, ParameterSet, DetectorResultCollection, OpticalSetup, parameter_scan_1D, parameter_scan_2D；依赖：System, objects, pathlib, typing | 第三方官方示例/包装器副本；`65317da46ae0` |
| [virtuallab_python_probe_20260924/runs/20260924T222250_coreclr/SampleFiles/bootstrap.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222250_coreclr/SampleFiles/bootstrap.py) | 初始化官方Python/.NET运行时及软件路径（静态源码/接口归类，未新增运行认证）<br>源码说明：Lightweight environment check for TUT.0131. This module only checks whether the Python packages needed by the use case are available in the currently selected interpreter. It does not install anything automatically. | 接口：_print_status, _get_pip_version, check_python_packages, check_environment；依赖：__future__, configparser, importlib, pathlib, subprocess, sys, typing | 第三方官方示例/包装器副本；`ef112eeb02fa` |
| [virtuallab_python_probe_20260924/runs/20260924T222250_coreclr/SampleFiles/main.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222250_coreclr/SampleFiles/main.py) | 官方光纤耦合示例主调用流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Python-Version: 3.10 Packages: Check requirements.txt! (run "pip install -r requirements.txt") Check README.html for further information! | 接口：_print_diagnostics, single_run；依赖：bootstrap, pathlib, sys, time, traceback | 第三方官方示例/包装器副本；`b5d5e7b20f5e` |
| [virtuallab_python_probe_20260924/runs/20260924T222250_coreclr/SampleFiles/vlfpy/__init__.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222250_coreclr/SampleFiles/vlfpy/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：read configuration file get paths get global settings | 接口：__add_assembly_redirect；依赖：System, VirtualLabAPI, VirtualLabWrapperAPI, clr, configparser, pathlib, sys | 第三方官方示例/包装器副本；`069b4d15215b` |
| [virtuallab_python_probe_20260924/runs/20260924T222250_coreclr/SampleFiles/vlfpy/objects.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222250_coreclr/SampleFiles/vlfpy/objects.py) | 官方封装的光学对象/参数接口（静态源码/接口归类，未新增运行认证） | 接口：PhysicalPropertyPy, PhysicalValueBase, PhysicalValue, PhysicalValueComplex, Document；依赖：abc, enum, pathlib | 第三方官方示例/包装器副本；`6c4b7190423a` |
| [virtuallab_python_probe_20260924/runs/20260924T222250_coreclr/SampleFiles/vlfpy/simulation.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222250_coreclr/SampleFiles/vlfpy/simulation.py) | 官方光学系统加载、执行与结果接口（静态源码/接口归类，未新增运行认证） | 接口：path_check, ParameterSet, DetectorResultCollection, OpticalSetup, parameter_scan_1D, parameter_scan_2D；依赖：System, objects, pathlib, typing | 第三方官方示例/包装器副本；`65317da46ae0` |
| [virtuallab_python_probe_20260924/runs/20260924T222640_coreclr/SampleFiles/bootstrap.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222640_coreclr/SampleFiles/bootstrap.py) | 初始化官方Python/.NET运行时及软件路径（静态源码/接口归类，未新增运行认证）<br>源码说明：Lightweight environment check for TUT.0131. This module only checks whether the Python packages needed by the use case are available in the currently selected interpreter. It does not install anything automatically. | 接口：_print_status, _get_pip_version, check_python_packages, check_environment；依赖：__future__, configparser, importlib, pathlib, subprocess, sys, typing | 第三方官方示例/包装器副本；`ef112eeb02fa` |
| [virtuallab_python_probe_20260924/runs/20260924T222640_coreclr/SampleFiles/main.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222640_coreclr/SampleFiles/main.py) | 官方光纤耦合示例主调用流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Python-Version: 3.10 Packages: Check requirements.txt! (run "pip install -r requirements.txt") Check README.html for further information! | 接口：_print_diagnostics, single_run；依赖：bootstrap, pathlib, sys, time, traceback | 第三方官方示例/包装器副本；`b5d5e7b20f5e` |
| [virtuallab_python_probe_20260924/runs/20260924T222640_coreclr/SampleFiles/vlfpy/__init__.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222640_coreclr/SampleFiles/vlfpy/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：read configuration file get paths get global settings | 接口：__add_assembly_redirect；依赖：System, VirtualLabAPI, VirtualLabWrapperAPI, clr, configparser, pathlib, sys | 第三方官方示例/包装器副本；`069b4d15215b` |
| [virtuallab_python_probe_20260924/runs/20260924T222640_coreclr/SampleFiles/vlfpy/objects.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222640_coreclr/SampleFiles/vlfpy/objects.py) | 官方封装的光学对象/参数接口（静态源码/接口归类，未新增运行认证） | 接口：PhysicalPropertyPy, PhysicalValueBase, PhysicalValue, PhysicalValueComplex, Document；依赖：abc, enum, pathlib | 第三方官方示例/包装器副本；`6c4b7190423a` |
| [virtuallab_python_probe_20260924/runs/20260924T222640_coreclr/SampleFiles/vlfpy/simulation.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222640_coreclr/SampleFiles/vlfpy/simulation.py) | 官方光学系统加载、执行与结果接口（静态源码/接口归类，未新增运行认证） | 接口：path_check, ParameterSet, DetectorResultCollection, OpticalSetup, parameter_scan_1D, parameter_scan_2D；依赖：System, objects, pathlib, typing | 第三方官方示例/包装器副本；`65317da46ae0` |
| [virtuallab_python_probe_20260924/runs/20260924T222724_coreclr/SampleFiles/bootstrap.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222724_coreclr/SampleFiles/bootstrap.py) | 初始化官方Python/.NET运行时及软件路径（静态源码/接口归类，未新增运行认证）<br>源码说明：Lightweight environment check for TUT.0131. This module only checks whether the Python packages needed by the use case are available in the currently selected interpreter. It does not install anything automatically. | 接口：_print_status, _get_pip_version, check_python_packages, check_environment；依赖：__future__, configparser, importlib, pathlib, subprocess, sys, typing | 第三方官方示例/包装器副本；`ef112eeb02fa` |
| [virtuallab_python_probe_20260924/runs/20260924T222724_coreclr/SampleFiles/main.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222724_coreclr/SampleFiles/main.py) | 官方光纤耦合示例主调用流程（静态源码/接口归类，未新增运行认证）<br>源码说明：Python-Version: 3.10 Packages: Check requirements.txt! (run "pip install -r requirements.txt") Check README.html for further information! | 接口：_print_diagnostics, single_run；依赖：bootstrap, pathlib, sys, time, traceback | 第三方官方示例/包装器副本；`b5d5e7b20f5e` |
| [virtuallab_python_probe_20260924/runs/20260924T222724_coreclr/SampleFiles/vlfpy/__init__.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222724_coreclr/SampleFiles/vlfpy/__init__.py) | Python包初始化/公开接口声明（静态源码/接口归类，未新增运行认证）<br>源码说明：read configuration file get paths get global settings | 接口：__add_assembly_redirect；依赖：System, VirtualLabAPI, VirtualLabWrapperAPI, clr, configparser, pathlib, sys | 第三方官方示例/包装器副本；`069b4d15215b` |
| [virtuallab_python_probe_20260924/runs/20260924T222724_coreclr/SampleFiles/vlfpy/objects.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222724_coreclr/SampleFiles/vlfpy/objects.py) | 官方封装的光学对象/参数接口（静态源码/接口归类，未新增运行认证） | 接口：PhysicalPropertyPy, PhysicalValueBase, PhysicalValue, PhysicalValueComplex, Document；依赖：abc, enum, pathlib | 第三方官方示例/包装器副本；`6c4b7190423a` |
| [virtuallab_python_probe_20260924/runs/20260924T222724_coreclr/SampleFiles/vlfpy/simulation.py](../../work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222724_coreclr/SampleFiles/vlfpy/simulation.py) | 官方光学系统加载、执行与结果接口（静态源码/接口归类，未新增运行认证） | 接口：path_check, ParameterSet, DetectorResultCollection, OpticalSetup, parameter_scan_1D, parameter_scan_2D；依赖：System, objects, pathlib, typing | 第三方官方示例/包装器副本；`65317da46ae0` |
### virtuallab_python_probe_20260926_v761

| 文件 | 功能及源码说明 | 接口/依赖/文件线索 | 属性及SHA256前12位 |
|---|---|---|---|
| [virtuallab_python_probe_20260926_v761/probe_v761.py](../../work/02_analysis_code/virtuallab_python_probe_20260926_v761/probe_v761.py) | 软件/运行时/API可用性探针（名称与接口推断，非运行认证）<br>源码说明：Version-isolated Python.NET probe of the installed official 7.6.1 API. This is our compatibility harness, NOT the newer official vlfpy wrapper. No vendor binaries, licenses, registry permissions, or original setups are edited. | 接口：save, child, parent；CLI：--mode, --child；依赖：argparse, hashlib, json, os, pathlib, shutil, subprocess, sys, time, traceback, xml；文件字面量：result.json, input_manifest.json, process.json（完整I/O见源码） | 研究/工具源码；`f12e219ce120` |
| [virtuallab_python_probe_20260926_v761/run_batch_v761.cmd](../../work/02_analysis_code/virtuallab_python_probe_20260926_v761/run_batch_v761.cmd) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`592fcc742c23` |
| [virtuallab_python_probe_20260926_v761/run_test_v761.cmd](../../work/02_analysis_code/virtuallab_python_probe_20260926_v761/run_test_v761.cmd) | 本版本主任务/算例执行入口（名称与接口推断，非运行认证） | 无可提取Python接口；查看脚本/页面源码 | 研究/工具源码；`05aad16e11cf` |
<!-- AUTOFILEINDEX_END -->

## 系统真实性2026-10-17：运行回收及材料研究补充

### 阶段0独立补充：system_realism_stage0_refinement_20261017_v1

补充：`system_realism_stage0_refinement_20261017_v1/verify_refinement.py`（本地后处理，NumPy/标准库）：接口--snapshot/--previous，从新18项NPZ和v2 fine节点重算网格/返回差及原始-归一化闭合，输出快照local_verification/refinement_readback.json和逐文件hash。已对终态213830快照执行，六点均过采样门槛，stage0_release=false；不运行新光学模拟、不认证全谱。

### 严格仪器网格：system_realism_stage0_instrument_20261017_v1

新增本地 `system_realism_stage0_instrument_20261017_v1/verify_results.py`：--snapshot，输入终态两算例四级网格NPZ/JSON，验证5×20001形状、精确轴、有限性、逐级差及默认→最细累计差，输出local_verification/instrument_readback.json/hash。NumPy/标准库、仅结果读回；实际在215748终态快照执行通过，stage0_release=false，不做新光学计算。

### 完整空间网格：system_realism_stage0_fullgrid_20261017_v1

#### 2026-10-18 同版本续块本地辅助（不在原部署包）

| 文件（上述目录下） | 功能/接口、输入输出 | 依赖/位置、验证状态 |
|---|---|---|
| collect_full.py | 原回执完整回收，--collect；总超时扩为130秒，保留stderr/tar | 标准库/SSH本地；取回12.1MB终态归档成功，但普通路径解包WinError206，失败目录保留，不作已完整解包声明 |
| unpack_longpaths.py | --archive/--target，新目录安全解包，Windows扩展路径，不允许非普通文件/路径逃逸 | 标准库本地；实际解包unpacked_20261018_000556成功，不执行物理或删除 |
| verify_cache.py | --snapshot，校验cache节点连续索引/参数/波长/5×13×13形状/有限性/hash，输出cache_readback.json | NumPy/标准库本地；实际验证643完整及518部分节点通过；不认证未完成全谱 |
| resume_chunk.py | --previous-receipt/--receipt；终态/无活动副本/continuation/hash/四分区权限后唯一续提 | 标准库/SSH/技能policy本地；权限查询首次SSH255未提交，第二次成功1708056；原冻结代码未修改，新回执chunk002保留 |
| chunk_ops.py | --receipt/--collect，按显式独立回执查询状态/四分区或完整回收 | 标准库/SSH本地，130秒有界；原回执不被覆盖，状态以保存stdout为准，UNKNOWN不重提 |
| collect_chunk_science.py | --receipt，按显式回执轻量回收科学结果/日志，排除checkpoints | 标准库/SSH本地；已保存、语法检查，不把脚本存在称为新块科学验证，完整归档仍须终态取回 |

新增本地后处理 `system_realism_stage0_fullgrid_20261017_v1/verify_results.py`：--snapshot，NumPy/标准库，读取已完成任务完整NPZ及JSON，逐数组检查5×20001形状/精确波长轴/有限性/hash/17留出数值，配对齐全后重算完整谱2048→3072差，输出local_verification/fullgrid_readback.json，恒不自动放行stage0。已在science_20261017_222737对large_tilt:2048执行通过（最大留出2.79976e-7），对应3072未完成、无配对判定；部署后本地辅助不修改冻结运行文件。

新增本地辅助 `system_realism_stage0_fullgrid_20261017_v1/collect_science.py`：标准库/SSH，沿用v2有界回收和安全解包，排除可再生成checkpoints，submission.json/远端output→带时间戳science目录、tar及collection_state.json；当前实跑science_20261017_221804成功，非原子运行中快照，只含progress/日志，尚无完整NPZ。旧完整回收因gateway超时失败保留。新脚本语法通过、实际部署源码hash未改，不在原部署包内，不运行新物理，不代替终态完整日志/缓存回收。

| 文件（work/02_analysis_code下） | 功能/关键接口、输入→输出 | 依赖/位置、版本与验证状态 |
|---|---|---|
| system_realism_stage0_fullgrid_20261017_v1/audit.py | --worker/--output；六组2048/3072完整谱及17点holdout、精确缓存、continuation | 固定v2snapshot→独立output；GPU CuPy/cufinufft及CPU调度；语法/部署hash通过，1707897提交，数值未验证 |
| system_realism_stage0_fullgrid_20261017_v1/deploy.py | 四分区权限/旧终态/全部hash/唯一提交回执 | 本地标准库/SSH/技能policy；首查资源不完整拒绝，第二次完整校验后1707897；源码已冻结 |
| system_realism_stage0_fullgrid_20261017_v1/remote_batch.sbatch | 一GPU一小时、计算节点独立环境及逐job日志 | Bash/module/venv、只读旧requirements；实际提交1707897，非科学资格 |
| system_realism_stage0_fullgrid_20261017_v1/job_ops.py | 有界状态/--collect、安全解包，超时UNKNOWN | 回执→原始状态及新tar/collected；本地标准库/SSH，数值结果待回收 |
| system_realism_stage0_fullgrid_20261017_v1/pending_resources.py | 单次有界只读当前回执与四分区查询 | 本地后加辅助，不在原部署包；标准库/SSH，无取消/重提权限扩张，运行状态见原始stdout |

另存本地 `system_realism_stage0_instrument_20261017_v1/pending_resources.py`：单次只读查询当前回执作业与四分区，35秒总超时、保存原始stdout/stderr；标准库/SSH，无取消/重提行为。21:42:12实跑1707885 PENDING Priority、公共GPU均0空闲；HP可见空闲但权限试检拒绝，未据此迁移。该脚本在部署后新增，不在原包内。两补充目录共11个Python语法检查通过，两套实际部署manifest的源码hash均未改变；静态检查不赋予数值资格。

| 文件（work/02_analysis_code下） | 功能/接口、输入→输出 | 执行位置/依赖、版本与验证状态 |
|---|---|---|
| system_realism_stage0_instrument_20261017_v1/audit.py | --worker/--output；两同算例旧冻结精确Gram→四级内部网格完整谱NPZ及JSON；分离仪器误差 | GPU/CuPy/cufinufft，CPU不可变初始化；语法/部署hash通过，1707885已提交，数值未验证 |
| system_realism_stage0_instrument_20261017_v1/remote_batch.sbatch | 一GPU一小时、逐job独立环境及日志 | Bash/module/venv及旧只读wheels；实际提交1707885，非资格通过 |
| system_realism_stage0_instrument_20261017_v1/deploy.py | 四分区权限检查及hash上传 | 标准库/SSH/技能policy；首版无空闲断言退出，未提交，保留 |
| system_realism_stage0_instrument_20261017_v1/deploy_v2.py | 同上，无空闲保留唯一等待作业 | 实跑已上传但SSH返回255，未走到提交；原始证据保留，不盲目重跑 |
| system_realism_stage0_instrument_20261017_v1/reconcile_submit.py | 已上传hash、旧终态/当前资源重新核对，独立提交恢复 | 本地标准库/SSH；先因资源不完整拒绝，第二次完整核对后1707885唯一提交；后加本地工具非原部署包 |
| system_realism_stage0_instrument_20261017_v1/job_ops.py | 有界状态/--collect安全解包 | 回执→本地状态/tar；标准库/SSH；运行状态以保存输出为准，超时UNKNOWN不重提 |

以下均位于 `work/02_analysis_code/`，与旧冻结版本分离，不覆盖旧科学结论。

| 相对路径 | 功能/接口 | 输入输出、依赖及验证状态 |
|---|---|---|
| system_realism_stage0_refinement_20261017_v1/audit.py | --worker/--output；每任务独立CUDA进程、3072/3584网格及12→16返回审计 | 引用v2固定snapshot、六参数组/四波长→节点NPZ/JSON/continuation；NumPy/CuPy/cufinufft；静态检查通过，1707860已提交，未授科学资格 |
| system_realism_stage0_refinement_20261017_v1/remote_batch.sbatch | 单GPU一小时计算节点环境入口 | 原离线requirements→逐job环境/原始日志/output；Bash/module/venv；实际用于1707860，bootstrap/数值状态待核验 |
| system_realism_stage0_refinement_20261017_v1/deploy.py | 四分区/权限test-only、旧终态及hash、部署hash、唯一提交回执 | 固定本地allowlist→独立远端/manifest/submission；Python标准库/SSH/scp/技能policy；实际执行成功1707860，HP拒绝保留；不是科学通过 |
| system_realism_stage0_refinement_20261017_v1/job_ops.py | --collect或有界状态查询 | 本地回执→状态原始输出/独立tar及安全解包；标准库/SSH；语法检查、查询执行状态见日志；UNKNOWN不重提，运行中tar变化会拒绝解包 |
| system_realism_stage0_refinement_20261017_v1/verify_previous.py | --snapshot；不做新数值光学计算 | v2全部42个空间NPZ→local_verification/spatial_readback.json；NumPy；实跑形状/有限性/轴/hash/差重算通过，采样4过2未过、stage0=false |

以下均在 `work/02_analysis_code/`，Windows Python3.12.4本地入口；不是运行中冻结GPU源码的修改。2026-10-17交付语法检查通过；科学资格按逐项结果区分。

| 相对路径 | 功能/接口 | 输入→输出、依赖与验证状态 |
|---|---|---|
| system_realism_stage01_20261017_v2/collect_results.py | 初版SSH/tar回收，排除checkpoints缓存 | submission.json及远端output→本地tar；标准库/SSH；实跑遇运行中进度文件变化失败，保留证据，由v2取代，不当成功回收 |
| system_realism_stage01_20261017_v2/collect_results_v2.py | 有界55秒回收，严格白名单识别运行中tar变化警告、安全解包、不覆盖 | 同上→science_时间戳及collection_state.json；标准库/SSH；已回收211146快照，rc0，非原子；终态还需完整日志 |
| system_realism_stage01_20261017_v2/verify_and_plot_replay.py | --snapshot，逐数组有限性/形状/轴/差分闭合及历史同点比较、绘图 | 快照full_*.npz和历史观测→local_verification/verification.json及PNG；NumPy/Matplotlib；interior_A全谱已执行通过，不代表所有空间门槛 |
| system_realism_inputs_20261017_v1/research_proxies.py | 上游树按PMMA/PS/C筛选候选 | GitHub公开元数据→proxy_database_candidates.json；网络/标准库；已执行，元数据非材料资格 |
| system_realism_inputs_20261017_v1/collect_proxies.py | 初版PMMA严格列数收集 | 作者PMMA.txt→原始表；联网/NumPy；原始9/10列混合触发断言失败，证据保留 |
| system_realism_inputs_20261017_v1/collect_proxies_v2.py | 固定提交及hash，正确读取PMMA9/10列并收集taC/SiO₂ | 原始TXT/YAML→CSV/proxy_materials_manifest.json；联网/NumPy；实际执行通过数据读取/有限性，非物理身份确认 |
| system_realism_inputs_20261017_v1/material_audit.py | 局部CPU参考TMM、解析对照、插值与边缘敏感性 | 固定interfaces.py中的rt和五种材料CSV→material_reference_audit.json/npz；NumPy/SciPy；被动性/解析对照通过，边缘未资格，插值差为模型敏感性；PCHIP警告保留 |
| system_realism_inputs_20261017_v1/fit_pmma_proxy.py | 被动三振子固定三起点拟合和隔行留出，本地预处理 | PMMA作者表→PMMA_passive_fit.json/npz；NumPy/SciPy；已执行但拟合最大n偏差0.13330，release=false；199–200nm解析延拓不是实测 |


### 2026-10-21 三路光纤 DWS 与原五 ROI 条件对比

| 文件（work/02_analysis_code下） | 功能/输入输出 | 版本与验证状态 |
|---|---|---|
| dws_multiroi_comparison_20261021_v1/compare.py | 原五 ROI 冻结观测/TMM 局部噪声传播和新三光纤复场相位模型；输出 comparison.json | 本地已执行，哈希与谱闭合通过；条件仿真非实机资格 |
| dws_multiroi_comparison_20261021_v1/scan_drift.py | DWS 双轴小扫描与两方法四小时条件时序；输出 scan_drift.json | 本地已执行；ROI 扫描新 forward 未做 |
| dws_multiroi_comparison_20261021_v1/repair_*.py、document_results.py | 保存输入快照接入修复与报告/索引生成步骤 | 辅助脚本，本地已执行 |


### 2026-10-21 高角度三路 DWS 与原五 ROI 条件对比

| 文件（work/02_analysis_code下） | 功能/输入输出 | 验证状态 |
|---|---|---|
| dws_multiroi_high_angle_20261021_v1/high_angle.py | 平面波初版三纤高角跟踪与 TMM-only ROI 探索；输出 v1 results.json | 本地执行，未包含曲率下横移相位；保留历史非最终物理版本 |
| dws_multiroi_high_angle_20261021_v2/high_angle.py | 加入匹配曲率场、三纤解缠/纤位/横移敏感性、原冻结五 ROI 高角代理；输出 v2 results.json | 本地执行；高角完整空间资格未验证 |
| dws_multiroi_high_angle_20261021_v2/validate_high_angle.py | ROI 局部雅可比半/双步长诊断；输出 derivative_check.json | 本地执行，局部数值稳定，非物理资格 |
| dws_multiroi_high_angle_20261021_v2/make_v2.py、document_high_angle.py | 从 v1 保留历史生成 v2 与报告/索引 | 本地执行的辅助脚本 |

### 2026-10-21 OAP真实反射修正与原生光场检查

以下逐文件位于 `work/02_analysis_code/oap_real_reflection_field_20261021_v1/`。原始输入保持只读，独立输出位于同名 `work/04_results_and_datasets/`；结果文件存在、接口执行、几何/功率门和光场采样资格分别记录。正式报告：[[../04_Experiments/OAP_Real_Reflection_Field_Validation_20261021]]。**当前严格逐面最终模型为model_v5，v3/geometry_03和fields_02仅是中间控制**；早期行中“最终”指当时版本，后续补充明确其未过的逐面资格。

| 文件 | 功能与关键接口；输入→输出 | 依赖/执行位置、版本与验证状态 |
|---|---|---|
| common.py | ROOT/HERE/OUT/SOURCE、sha/save/state；固定旧ZMX→独立结果/continuation | 标准库/本地；已实际使用；save拒绝覆盖，state只更新轻量进度 |
| model.py | build/trace/geometry/frame；镜后负厚度与坐标断点、原生49光线/物理方向→几何门 | NumPy/pythonnet/ZOS-API/Windows；v1 geometry_01通过，但RF未最终居中；保留 |
| model_v2.py | RF平移随反射分支反号、居中门→geometry_02 | 原生API；实际运行，12.4nm残差未通过1e−7mm门，失败保留 |
| model_v3.py | 一次400nm已知机械RF居中并跨波长固定；不拟合角/波前/未知膜层 | 原生API/NumPy；geometry_03通过，最终fields_02及后续对照实际使用 |
| run_geometry.py | 独占原生实例→geometry_01模型、原始光线NPZ、报告 | Windows原生API；v1已执行，不能代替最终RF居中 |
| run_geometry_v2.py | 独立v2几何入口→geometry_02 | 动态加载保存的base；实际执行，居中失败，不覆盖旧模型 |
| run_geometry_v3.py | 最终固定居中入口→geometry_03 | 动态加载base/model_v3；实际执行，几何门通过 |
| native_fields.py | case/export；偏振POP、ZBF、旧D1圆孔面积/功率换算、下游File beam | ZOS-API/NumPy/SciPy/保存的zbf_reader；实际用于smoke_01、fields_01/02/03，原生场非几何拟合，采样未通过 |
| native_fields_v2.py | 仅下游计算窗3.2→6.4mm，物理孔径和功率不变 | 原生POP/保存base；fields_04独立窗口对照，资格见配对报告 |
| native_fields_v3.py | 仅输入计算窗0.6→1.2mm，以核实际OAP输出步长 | 原生POP/保存base；对应run_fields_v6；点数不等于实际空间加密 |
| run_fields.py | --run-id/--waves/--pols/--grids/--budget；逐算例冻结哈希、几何门、原生场/回执 | 本地独占原生API；v1实际执行smoke_01/fields_01；非GPU全谱替代 |
| run_fields_v2.py | model_v2+3.2mm窗口入口 | 已保存/语法检查；未直接执行，不赋数值资格 |
| run_fields_v3.py | model_v2+6.4mm窗口入口 | 已保存/语法检查；未直接执行，不赋数值资格 |
| run_fields_v4.py | model_v3+6.4mm窗口入口→fields_04 | 原生API；实际独立窗口对照，结果不能代替全波段资格 |
| run_fields_v5.py | model_v3+3.2mm基线入口→fields_02/03 | 原生API；最终12算例及单点4096实际完成，采样仍未通过 |
| run_fields_v6.py | model_v3+1.2mm输入窗入口→实际OAP空间步长对照 | 已保存/语法检查；因发现逐面问题而未执行，未创建fields_05，不赋数值资格 |
| verify_fields.py | --run-id；逐数组/轴/功率/哈希读回，同物理坐标复场配对→*_readback | NumPy/SciPy/本地只读；fields_01实际完整执行，采样失败；不降低1e−3探索门或历史谱门 |
| diagnose_stop_sampling.py | --run-id；旧圆孔输入与RF输出网格差分分离 | 仅重读原生ZBF/NumPy/SciPy；fields_01实际完成，输入已有约2.13%复场差 |
| export_layout.py | 原生3D导出基模板→显示/科学模型及PNG | ZOS-API；由v2加载修正import顺序，原基模板未直接执行，不用其图修补物理模型 |
| export_layout_v2.py | model_v3与正确CLR导入顺序，原生actual/coverage YZ/Isometric | Windows原生3D；native_layout_02四图/模型实际成功，扩大入瞳只用于观察 |
| plot_fields.py | --case/--name；保存ZBF→辐照度/包裹相位PNG及figure_sources | NumPy/Matplotlib；field_plot_02实际执行；不重算光学、不拟合波前 |
| audit_all_segments.py | --name；三个波长所有相邻1→15面、正路径/横向闭合/OPL→原生NPZ/JSON | Windows原生API；独立加强检查，实际状态见all_segments_01，不把稀疏面组合当逐面检查 |
| audit_artifacts.py | --run-id/--name；NPZ各数组精确闭合、原生功率/峰值文本核验、全部文件哈希/小型源码冻结 | 本地读回/NumPy；artifact_audit_02已实际12算例通过；1e−4是文本舍入容差，不是采样门 |
| compare_cases.py | --coarse/--fine/--name；跨run同波长/偏振/几何的OAP/圆孔/RF复场比较 | NumPy/SciPy；comparison_density_03实际执行，2048→4096 RF仍约1.785%失败；完整公共支持，不排边缘 |
| inspect_pop_api.py | 只读本机DLL类型/枚举/属性→api_metadata_01/pop_types.json | pythonnet/netfx；实际执行，无OpticStudio光学实例，不将元数据当计算资格 |

`artifact_audit_*/frozen_code/` 为运行留存副本，不是新科学实现；第三方/既有依赖副本 `zbf_reader.py`、`connect_probe.py`、`zbf_stop.py` 在 artifact_audit.json 中标明源路径及哈希。旧模型小型ZMX副本只用于复现，不把整个历史输出或环境复制到wiki。

同一目录的06:29之后独立加强版本（保留之前全部代码/失败）：

| 文件 | 功能/接口、输入输出 | 依赖、执行与资格状态 |
|---|---|---|
| model_v4.py | 保持物理光学面与源焦点不变，移动空参考面/入镜与出窗口CB；同步源参考距离183.2mm | 原生ZOS-API；geometry_04执行，因未同步EPD参考位置而圆孔外缘遮挡，失败保留 |
| model_v5.py | 在v4基础上变换空参考面EPD至0.901575mm，保持原光源角域；真实D1圆孔不变 | 原生API；geometry_05和all_segments_03实际通过，当前物理模型 |
| run_geometry_v4.py | v4→geometry_04原生模型/失败报告 | 原生API；实际失败，不放宽门槛 |
| run_geometry_v5.py | v5→geometry_05模型/49原生光线/报告 | 原生API；实际通过几何门，不自动授予光场资格 |
| audit_all_segments_v2.py | v4的同一严格逐面检查入口 | 已保存/语法检查；未执行，v4外缘失败先由v5修复 |
| audit_all_segments_v3.py | v5三个波长全部相邻段1→15、光程/共线闭合→all_segments_03 | 原生API；实际通过；三波长各49条，重合空面允许零 |
| native_fields_v4.py | 初始空参考面移动20mm后，SurfaceToBeam同步−183.2mm，不改物理束腰/源焦点 | 原生POP；run_fields_v8实际使用，旧helper未热改 |
| run_fields_v7.py | v4+源参考同步的入口 | 已保存/语法检查；未执行，几何外缘门失败时不提交光场 |
| run_fields_v8.py | v5+源参考同步→fields_06三个波长双偏振1024/2048 | 原生API；最终逐面模型的基线光场，资格见完整读回 |
| native_fields_v5.py | v5匹配源参考下，将输入计算窗增至1.2mm以真实加密OAP输出 | 原生POP；物理源、孔径和功率不变，核实际ZBF dx |
| run_fields_v9.py | v5+真实OAP输出加密→fields_07 400nm x/4096 | 原生API；单点空间步长对照，不能替代全谱/有限源资格 |
| export_layout_v3.py | 最终v5原生布局/模型→native_layout_03，EPD同步新参考面 | 原生3D；显示副本与科学模型分离，扩大入瞳仍仅观察 |
| reference_invariance.py | 读geometry_03/05原生光线和fields_02/06场→reference_invariance_01 | 本地NumPy/SciPy读回；实际物理交点/方向不变，400nm原生复场差约1e−9，非采样收敛 |
| finalize_delivery.py | 严格核最终逐面/数组/功率/配对/布局报告、语法/哈希、小型代码/原始输入/Corning目录冻结→delivery_01 | 本地只读数值结果/复制明确小文件；保留失败门，最终状态以delivery_manifest为准；无新光学或调度 |
| finalize_delivery_v2.py | 独立增加分析索引/旧reader与圆孔源依赖哈希检查，不改数值模块 | 打包辅助；原v1按fields_07清单的字节保留，额外检查在独立v2中执行，无新光学计算 |

## 2026-10-21 真实反射修正后的工程全谱/反演独立版本

目录前缀 `work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/`，对应结果目录同名；报告 [[../04_Experiments/OAP_Corrected_Fullband_Inverse_20261021]]。用户授权复场继续门1e−3→3%，不修改原采样失败记录，也不降低几何/有限性/CPU-GPU/功率闭合门。当前运行阶段见实际回执，不以文件存在推定全部完成。

| 文件（上述前缀下） | 功能、接口和输入输出 | 依赖/执行位置、版本与验证状态 |
|---|---|---|
| common.py | 明确本地/远端根、科学ZMX哈希、独占保存/状态写入和有界SSH参数 | Python标准库；原生与云端运行共同冻结，不热改 |
| init_run.py | 读取旧配置/节点计划，独立创建新输出与授权/时间界限记录 | 本地已执行；不执行光学，不覆盖旧版 |
| config.json | 名义源/空间/膜系生成设置、严格门、3%工程继续门和新物理坐标约定 | 前向生成输入；不供反演初值；完整科学资格仍false |
| initial_plan.json | 实际5nm响应支持/三锚点/独立留出点；禁止复场波长插值 | 实际93波长计划；继承配置2.5nm字段不是调度值 |
| native_series.py | --run-id/--budget；geometry_05原生模型→每波长双偏振ZMX/CFG/ZBF/case与series | Windows/ZOS-API/pythonnet；native_run01实际运行，六锚点仅复用相同最终模型；禁止热改 |
| build_ports.py | 哈希核旧依赖，机械复制/显式移植物理反射方向/坐标及冻结依赖 | 本地已执行；port_audit记录改动，非光学结果资格 |
| native_zbf_reader.py | read_zbf(path)严格头部/尺寸/单位/有限性→复数组/轴/功率 | 既有reader逐字节副本；NumPy，本地实际使用；不是新物理公式 |
| geometry.py | 原生平面/镜面法线→真实反射/折射chief、有限源位置/Jones/GH权重 | 旧geometry独立移植；source_table每波长与原生chief严格核对；有限源衍射仍近似 |
| field_map.py | 原生x/Ex反号、纵向E/角谱旋转与NUFFT→实际RF平面复场 | NumPy/FINUFFT；本地实际映射；代数/chief闭合不是完整离轴POP资格 |
| model.py | evaluate跨NumPy/CuPy、13路径raw Gram与非相干源积分；center_carrier用实际−Y反射 | 原model独立移植；云端离轴双偏振CPU/GPU实际通过；生产GPU，CPU仅独立诊断 |
| prepare_mapping_env.py | 独立mapping venv+FINUFFT2.5.1，保存安装日志/环境回执 | 本地已执行；不改原生/全局环境；首次缺包失败保留 |
| pack_watch.py | --native/--record/--upload/--limit；读原生双偏振→512格场/元数据/不可变上传 | 本地映射；smoke实际15波长（limit在整批后判断），无覆盖 |
| pack_watch_v2.py | 校验同config已存在不可变场，先上传后继续新波长，冻结主程序文本移植 | 本地正式流入口；pack_run01实际运行；单个映射副本 |
| receiver_port.py | raw_receiver，实际有限NA/五ROI路径功率与Gram，不强制归一 | 已有receiver逐字节保存，来源见port_audit/deployment清单；GPU生产 |
| power_contract.py | 固定接收轴、raw_sample_power和强度/功率契约 | 已有模块逐字节副本，实际GPU生产；闭合门不放宽 |
| cloud_runtime.py | 固定snapshot载入/设备检查/严格Detector乘权-ILS-采样 | 已有模块逐字节副本，唯一GPU上下文；实测探测器闭合通过 |
| cloud_finalize.py | 全部新节点raw Gram→连续全谱/独立留出/GH对照/NPZ/CSV | 已有模块逐字节副本；云GPU执行，未通过源/插值门仍如实报告，不当资格 |
| cloud_worker.py | 新场流→独立烟测→189节点→完整谱→隔离观测/校准→独立反演子进程 | 新冻结入口，云端单GPU/1h；不自动重复、旧Gram/旧拟合不加载 |
| launch.sh | 共享flock/盘UUID/空GPU/源与环境SHA校验；3500秒timeout/日志/回执 | 云端tmux实际启动；无Slurm，不关机、不取消别的进程 |
| cloud_ops.py | deploy/status/collect有界操作，显式冻结tar与逐次回执；退出后安全回收 | 本地已实际部署/查询；禁止未知状态重复deploy，回收状态单独核实 |
| source_bridge.py | 原有反演源哈希登记/设备查询；前向方程构造另由frozen_snapshot中的同名bridge负责 | 原反演模块逐字节副本；前向初始化与独立反演进程的模块来源区分，依赖快照保留身份 |
| inverse_backend_v2.py | 原七参数TMM/ROI/批量有限差分，已知独立参考校准与新chief | 原反演版本逐字节副本；云端运行，新commercial_model冻结为修正方向；非完整空间反演 |
| qualification_v2.py | 三个非生成参数点CPU/GPU、标量TMM、总体排序与Jacobian核对 | 原资格模块逐字节副本；云端运行，检查通过才拟合；不证明整机精度 |
| run_inverse_v2.py | 新观测/已知仪器→bounds-only模板/新seed总体、DE和局部候选/残差NPZ | 原入口逐字节副本；seed2026102101/40代/100nfev，不加载旧恢复值 |
| readback_and_plot.py | --collection/--name；先封存反演哈希，再逐数组/严格ILS读回、后验评分与图 | 本地NumPy/SciPy/Matplotlib；已保存，待完整回收后实际执行；不重算CPU光学 |
| audit_delivery.py | --name；186原生算例/93新场完整数组与功率/SHA、运行源码不变、小型依赖冻结 | 本地NumPy只读审计；已保存，待原生流完整后执行；不复制大型环境或覆盖原输出 |
| capture_environment.py | 无参；只读云端Python包metadata/pip freeze、GPU/盘UUID→environment_01回执 | 本地有界SSH，实际执行；不创建第二GPU计算上下文、不安装软件、不改运行源 |
| native_series_v2.py | 冻结原生光学代码不变，核179缓存后跳过；状态替换最多1秒重试→native_resume02 | 原进程WinError5已退出后执行的独立I/O修复；7未完成算例续算，不改旧失败/云端源 |
| pack_watch_v3.py | 合并两原生目录，只接受已验证上传回执；跳过89已提交新场，继续缺失波长 | 本地映射/上传恢复；pack_resume02入口，不重复远端已完成节点 |
| audit_delivery_v2.py | 原audit_delivery.py只读逻辑，独立选择恢复台账并同时列两原生目录 | 本地读回入口；不热改初版审计，原WinError5保留 |
| pack_watch_v4.py | 一次建立两次成功上传回执索引，核90不可变场，补最后3波长→pack_resume03 | v3状态变量receipt被循环路径覆盖而失败，v4独立修复，93波长实际全部完成；数值源不改 |
| audit_delivery_v3.py | 原完整数组审计选择最终native_resume02/pack_resume03台账 | 本地实际执行入口；v2未执行，保留，不热改冻结数值模块 |
| readback_and_plot_v2.py | 原保存数组读回，独立修正“计数绝对值与谱比门混比”单位错误→readback_02/后验参数/图 | 实际通过；原readback_01断言失败保留。谱比门仍1e−9、计数相对误差另限1e−12，不重算光学或改拟合 |
| seal_handoff.py | --collection；189回收节点逐NPZ有限性/功率/闭合/输入SHA，最终小型代码和wiki哈希封存→handoff_01 | 本地只读审计/小型源留存；不重算光学、改变科学门或远端运行 |

本批次最终执行确认：189新节点、GH3/GH5全谱与GH7三锚点、七参数反演、完整本地回收及v3原生审计/v2谱读回均完成。GH5留出通过；GH3留出/有限源积分、原严格场采样/窗口仍失败。索引“待完整回收”的初始状态已由此最终记录更新；base审计由v3精确包装执行，base读回由v2包装执行，不以包装版本覆盖历史源。

`work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/frozen_snapshot/` 七个既有前向依赖、`bundle/frozen/` 既有反演依赖为运行冻结副本，不是另行改写的科学实现；逐项路径和哈希见deployment_01.json。其中commercial_model.py为本次修正model.py的明确冻结副本。不把环境/缓存/编译产物登记为新分析算法。

## 2026-10-21 独立NA—中心角验证 v1/v2

目录`work/02_analysis_code/na_incidence_validation_20261021_v1/`与`..._v2/`；结果在各自同名`work/04_results_and_datasets/`。独立均匀平行样品/理想收集筛查，不接入或改写既有全系统。v1部署目录权限失败后修复，数值先导因margin单位误乘1000失败；v1代码、日志与归档保留。v2科学源已冻结部署；实际运行与本地读回状态须由结果文件确认，不以本索引代替通过。复现见[[NA_Incidence_Validation_Reproduction_20261021]]。

| 文件/版本 | 功能与关键接口 | 输入/输出/依赖/执行位置/验证口径 |
| --- | --- | --- |
| config.json / v1,v2 | NA与chief二维扫描、精确3D、求积与优化预算 | NA0–.1/4中心角；严格.002nm内轴/20001输出点；本轮仅已知膜厚腔长反演，不是全参数资格 |
| generator_truth.json / v1,v2 | 生成/后验评分真值与名义材料身份 | 不由inverse.py读取，不作初始点；四膜仍名义材料 |
| angular_model.py / v1,v2 | directions→3D方向/立体角权重；AngularModel→原TMM/12返回/功率/严格探测响应 | 原interfaces.py函数AST与ArrayNamespace；NumPy仅云端独立oracle，生产CuPy；无本地光学运算 |
| inverse.py / v1,v2 | fit_gap→新seed总体GPU-DE与GPU中心差分B=3局部拟合 | 只接观测/已知配置/bounds，不接真值；返回腔长/残差/全局与局部状态，有限搜索不称唯一 |
| prepare_instrument.py / v1,v2 | 原EQ99X CPU仪器构造→resident所需数组/完整配置 | 仅云端锁内执行；v1错误单位失败，v2修复margin单位并加有限/波长断言；不改原源/QE/ILS |
| run.py / v1,v2 | CPU/GPU/法向s-p/路径/仪器闭合→36全谱→12已知膜拟合 | 角度收敛2e-5、闭合1e-9；逐点NPZ/JSON/CSV检查点；3540秒限额；失败不覆盖 |
| cloud_ops.py / v1,v2 | deploy/launch/status/collect，固定SSH、显式tar/SHA与独占目录/回执 | 本地执行；无未知重复提交；v2独立目录权限处理，不用Slurm或旧账号 |
| run_cloud.sh / v1,v2 | 核盘/GPU/空进程、共享flock、环境、硬限时与退出码 | 云端nohup唯一科学进程；沿用原云环境，不自动关机/重试 |
| finish_deployment.py / v1,v2 | 初次mkdir权限失败后明确目标sudo建目录/设置所有者/独占上传与SHA | v1实际执行；v2保留复制但未执行，不在科学bundle或入口；不递归改权限/删除 |
| readback.py / v1,v2 | 安全解包、20001点轴/形状/有限性与smoke检查→误差CSV/图 | 仅本地已有数组读回；v1失败不当有效结果，v2待终态实际验收 |
| create_corrected_v2.py / v1 | 保留v1，机械复制v2并显式修复margin与部署目录 | 本地实际执行；不覆盖历史源或运行中源；不是新物理模型 |
| test_metadata.py / v2 | 零NA/单位方向/权重/立体角矩/非标量相加/非法NA | 5本地几何元数据测试实际通过；不在冻结科学bundle；不是光学资格 |
| summarize_results.py / v2 | 四控制非加性交互项、扫描/拟合状态汇总 | 本地已回收谱的代数后处理，不重算光学；交互=both−NAonly−chiefonly+zero |

每个bundle/frozen/interfaces.py与source_bridge.py为明确原始来源的逐字节副本；哈希登记在manifest，不是新TMM实现。v2后处理文件不热上传或改变运行源。

## 2026-10-21 8769修正OAP云GPU与可编辑反演范围

共同路径前缀`work/02_analysis_code/optical_spectrum_web_cloud_oap_20261021_v1/`与`..._v2/`。下表每行在两版本各登记一个同名文件，除明确仅某版外；对应结果在各同名04_results目录。v1本地19接口测试通过，部署被GPU忙检查拒绝，随后无目录提交失败保留，无v1远端数值运行。v2独立修复共享锁等待/生产资格门，实际部署36冻结文件并通过GPU核对；前向/反演生产实测状态见[[Optical_Web_Cloud_OAP_8769_20261021]]及实际回收。不是热改运行中代码。

| 相对文件（上述每个版本目录内） | 功能、关键接口与输入输出 | 依赖/执行位置/验证状态 |
| --- | --- | --- |
| settings.py | 固定主机/盘/GPU/物理默认；validate/validate_bounds→严格有限值、上下限、正间隙；原子状态 | 标准库；本地/云端；19接口测试，动态范围实际请求已验证 |
| inputs.json | 原93波长双偏振场/元数据、原仪器与独立校准/基准谱SHA和明确来源 | 配置，不是新代码；冻结部署前已读数组SHA；不复制大型输入 |
| engine.py | qualify/generate/plan/detector/reconstruct；修正原生场→新样品GH3/5节点/GH7锚点→严格ILS/五ROI | CuPy/FINUFFT/原冻结前向；生产云端，CPU仅资格oracle；v2实际GPU核对通过，非光场收敛 |
| remote_run.py | 单job资格/新生成/隔离七参数反演→progress/report/completed哈希；未知量不传入反演 | 云端GPU；锁内，独立子进程与已知独立参考臂；实际核对完成 |
| inverse_entry.py | 读bounds.json更新保留backend LO/HI，原优化入口仅显式替换501点扫描端点 | 云端NumPy/CuPy；沿用原初始化/DE/局部公式，无真值/旧拟合初值；范围端到端验收另见交付 |
| remote_control.py | launch/status/cancel/archive/promote；严格hexID、持久幂等回执、证书SHA、单副本 | 云端标准库+tmux；核对已完成/晋级；UNKNOWN不当排队，无未知重复提交 |
| launch_job.sh | 共享flock/实际空GPU/盘UUID/GPU UUID/36源SHA、3500s含等待硬限和退出回执 | 云端bash，v2等待他任务而不抢占；未自动关机/取消他人 |
| ops.py | deploy/qualify/status/promote固定SSH稳定别名、有界30秒查询与本地逐次日志 | 本地；实际v2部署/核对/晋级；上传60秒，未知不重投 |
| bridge.py | 单job监测/收集，request与逐输出SHA、安全tar解包→本地完整结果 | 本地标准库；无本地物理计算；含等待3600s上限，不因重连重置 |
| results.py | 仅读保存谱序列化、原始观测契约/NPZ导入、完整五ROI轴/有限性验证 | 本地NumPy；旧理想内核/拟合预测拒绝；本地接口实际通过 |
| app.py | localhost8769 Flask API、仅新云内核、单活动任务、上传/导出/用户上下限 | Flask/Plotly/NumPy；v2实际服务PID见local_server_01，19接口通过，v1离线测试保留 |
| prepare_ui.py | 从旧页面保留样式/表单，机械更新内核说明/范围面板和新JS | 本地生成一次，实际执行；不是科学模型 |
| static_app.js | 新API、范围14框、提交/状态/图表/下载、禁用不兼容原生设置 | 本地浏览器；Node语法与真实浏览器表单/范围提交已验；源版 |
| static/app.js | 上述JS实际服务副本；不是另一算法 | 本地浏览器实际执行；与源副本一致 |
| static/index.html | 旧布局独立改版、明确历史谱/工程限制与范围输入容器 | 本地浏览器实际显示；v2缓存版本 |
| static/style.css | 原页面样式保留副本与范围布局 | 浏览器；来源是旧8769页面，非新科学实现 |
| prepare_release.py | 原小型科学依赖副本/93大输入SHA→36冻结源清单、独占tar和部署回执 | 本地机械打包，v1/v2实际执行；禁止为查询重复部署 |
| test_contract.py | 19项本地接口/上下限/真值隔离/单副本/下载/旧CPU410 | Flask test_client，mock提交无SSH/GPU；两版本实际通过，不能称GPU资格 |
| launch_local.py | 空端口确认后隐藏启动自身服务、PID/日志，不停止未知监听者 | 本地，v2已执行；仅服务，不执行数值模型 |
| create_v2.py（仅v1） | 保留v1，机械复制独立v2并修复等待/资格门 | 本地实际执行；v1失败不覆盖，无物理门槛改动 |
| delivery_tools.py（仅v2） | collect-qualification/backup-launcher/audit，完整hash回收/旧启动备份/保存数组核对 | 本地后处理与有界SSH；已回收资格并备份，最终审计以delivery_audit_01为准，不上传数值源 |
| start.cmd（仅v2） | 本地固定已有环境启动新版服务 | 用户入口；本轮服务由launch_local.py实际启动；已有8769时不应重复开启 |

`work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/start.cmd`本轮仅改默认启动路径到v2，原文件在v2结果`launcher_backup/start.cmd`及backup.json保留SHA；旧app/科学源不覆盖。

各版本结果`bundle/code/model.py/cloud_runtime.py/receiver_port.py/power_contract.py`、`bundle/frozen_snapshot/`七个前向依赖、`bundle/inverse_code/`四原反演文件与`bundle/inverse_frozen/`六依赖为已明确来源的逐字节冻结副本；逐项哈希在deployment清单，不登记为重新发明的物理算法。生产新节点不复用旧样品Gram；资格阶段基准重建允许只读旧节点，二者用途分开。

### 同轮独立v3边界修正与当前服务

当前代码目录为`work/02_analysis_code/optical_spectrum_web_cloud_oap_20261021_v3/`；上表除create_v2.py外，同名settings.py、inputs.json、engine.py、remote_run.py、inverse_entry.py、remote_control.py、launch_job.sh、ops.py、bridge.py、results.py、app.py、prepare_ui.py、static_app.js、static/app.js、static/index.html、static/style.css、prepare_release.py、test_contract.py、launch_local.py、delivery_tools.py、start.cmd逐文件均在v3目录登记，功能/依赖同表。科学前向、原优化器保留原字节；v3的inverse_entry.py在LO/HI和L扫描端点外，明确把粗扫零倾角夹到用户倾角范围，避免不包含0°时初值越界。不是重用上一恢复值。

| 另增/变化文件 | 接口与状态 |
| --- | --- |
| v2/create_v3.py | 独立复制v3、固定主机目录/版本/缓存身份，显式修正粗扫倾角；本地实际执行，v2提交不热改 |
| v2/prepare_delivery_tools_v3.py | 仅机械复制本地回收/审计helper到v3并要求显式资格ID；本地实际执行，不上传/改运行数值源 |
| v2/delivery_tools.py | 最终新增solver manifest与全部初始化/DE/局部候选范围、501端点验证；v2实际回收审计通过；后处理文件不在已部署科学bundle |
| v3/delivery_tools.py | 同一明确来源的本地审计helper，资格ID显式传参；核对任务完整回收已执行，生产读回以delivery_audit_01为准 |

v3已实际36源SHA核查部署、19接口测试和云GPU核对63.76秒通过并晋级；新本地服务PID13872，v2服务在已完成自己的任务且完整回收后才停止。v2测试L99.5–100.5μm实际GPU98.29秒完成，全部初值/DE/局部结果/501扫描范围与谱残差回收审计通过，非科学采样/实验精度资格。v3测试另行记录，不用v2通过替代v3实际验收。

| 最终新增后处理文件 | 接口与实际状态 |
| --- | --- |
| v3/delivery_audit_v2.py | 保留delivery_tools.py输出名/循环变量冲突失败与源码，显式仅改audit输出名作用域后读保存数组；实际执行audit --name delivery_audit_02.json，通过两个生产任务全数组/SHA/候选范围核对，不重算光学/改门槛 |
| v3/seal_handoff.py | 只读localhost状态/ready/活动任务、核冻结部署源未变，当前本地源/截图/报告/启动文件SHA→handoff_01；交付封存，不创建GPU任务/改系统 |

最终v3独立七参数范围（两β不含0°）实际GPU74.23秒完成，全部初始化/501端点/DE/7局部候选均在用户范围，残差闭合0；新L100.123/HSQ31.2、400–402nm实际GPU115.11秒新算5波长11GH节点、5×101输出，全部节点/谱有限和SHA、严格ILS闭合2.22e−16通过。终态审计delivery_audit_02与两张真实网页截图已保存，范围已恢复默认；不是新200–600全带生产重算、实机资格或唯一性证明。

## 2026-10-21 有限源GH带权采样与单源位置角谱示意

目录`work/02_analysis_code/source_weighted_sampling_illustration_20261021_v1/`，结果在同名04_results/figure_01与figure_02。用户要求论文式示意而非新光学计算，详见[[Source_Weighted_Sampling_Illustration_20261021]]。

| 逐文件路径（上述目录内） | 功能/接口/输入输出/依赖 | 验证状态与限制 |
| --- | --- | --- |
| draw_figure.py | --record；读保存400nm元数据GH5的25个源点/权重与名义FWHM→解析高斯底图+权重面积、概念角谱箭头；PNG400dpi/SVG/manifest | 本地Anaconda NumPy/Matplotlib/Times New Roman；figure_01实际绘制，底部图例重叠；原代码/图保留，无光学模型或GPU执行 |
| draw_figure_v2.py | 原draw_figure文本保持另存，显式改图例位置/角标/脚注→figure_02 | 本地实际执行并读图验证无重叠；不改节点/权重/任何光学公式。右图角度人工夸张，仅概念示意，不宣称实际NA/发散角 |
| verify_delivery.py | 读保存manifest/PNG/SVG，核25权重和/输入身份/输出SHA/图像可读与尺寸，保存3小型脚本副本和delivery_verification | 本地后处理；不计算新传播或提交任务，不把绘图验证称科学收敛；全部原数据/网页保持原样 |

v2实际终态更新：退出0，240.9698秒，36谱与12已知膜腔长反演全部完整回收。readback.py与summarize_results.py本地实际执行；所有36×20001点轴/形状/有限性通过，36角度收敛，最大2.43486e−7。11/12 DE触及16代预算，12局部成功，不称全局/唯一性认证。

| 后增文件 | 接口与输入/输出 | 执行/验证状态 |
| --- | --- | --- |
| audit_dependencies.py / validation_v2 | 本地原仪器4源SHA→云端冻结源只读核对、少量源码留存 | 实际一致；不启动GPU上下文、不改环境 |

### 独立五参数联合补验

`work/02_analysis_code/na_incidence_joint_inverse_20261021_v1/`与同名results。继承v2四组已收敛观测，不重算或覆盖旧谱，不读取生成真值或旧反演；腔长与四层膜厚未知，中心方向与照明NA仍已知。无噪声/理想收集的边界不变。

| 文件 | 功能/关键接口 | 输入输出/依赖/执行/验证口径 |
| --- | --- | --- |
| joint_backend.py | JointModel.raw_parameters/predict_parameters，五参数整批原始功率与完整仪器 | 原rt AST，NumPy/CuPy；两候选×8角度内存块，不降波长；生产GPU |
| fit_joint.py | fit→GPU向量DE popsize8/16代→两个局部初始盆地/B=11中心差分 | bounds-only中心与新总体最优，5未知；全部残差/能量GPU，仅SciPy编排CPU；保留候选/全局状态/奇异值 |
| run_joint.py | 非生成点CPU/GPU总体/FD、原固定膜退化与三bounds点角度细化→四对照×两模型 | 真值不输入；每fit JSON/全20001点残差NPZ；2400秒停止发新fit，2800秒硬限；不称任意NA/未知角资格 |
| prepare_joint.py | 显式bundle/复制已验收观测和仪器/哈希部署/唯一nohup/status/collect | 本地已执行部署，前驱退出0才启动，共享GPU锁不并发；源码/原始请求/回执均保存 |
| readback_joint.py | 本地安全解包/逐谱轴有限性/后验真值评分→五参数误差CSV/JSON | 真值仅在拟合完成后本地读取；不运行光学，不覆盖旧版结果 |
| bundle/angular_model.py | 原validation_v2角度/仪器端口逐字节副本 | 既有来源身份，不是新改写角度/TMM；frozen中原接口/namespace同理 |
| bundle/config.json | 实际已知输入、四控制、角度压缩与严格门 | q4/phi8需独立非真值bounds点q8/phi16谱比门通过；不减少波长或放宽2e−5 |
| bundle/run_cloud.sh | 明确独立目录、旧环境、盘/GPU/空进程/共享锁与硬时间限 | 原已验收guard机械路径/入口替换；单GPU，无周期任务，不关实例 |

实际联合补验终态/资格由同名results的qualification/local_verification确认，不把启动或文件存在当完成。

联合补验最终更新：退出0、240.8502秒；8/8最佳局部解成功并全部回收，readback_joint.py已实际执行。CPU/GPU总体差1.98175e−14、Jacobian相对差4.91299e−11、三bounds点角度加密差2.63123e−14。NA=.005/chief=.1°单角联合反演L偏差−.62654006nm，四膜最大偏差.000333556nm；匹配残差1.36508e−14。全部8次DE触及预算，保留，不当全局唯一性。中心角仍已知，噪声/真实收集未覆盖。

`joint_inverse_v1/seal_delivery.py`：本地核两个成功bundle逐文件SHA、全部回收NPZ浮点有限性/CSV/源码与最终文档SHA，核验8拟合完整读回和局部状态，并只读核远端两任务退出/GPU当前进程；输出delivery_manifest.json，不重算光学、不改远端状态、不重提或释放实例。该脚本为本次最终封存入口。

## OAP 入腔准直指标诊断（2026-10-23）

报告入口：[[../04_Experiments/OAP_Incident_Collimation_20261023]]。以下目录均在 `work/02_analysis_code/`，同名结果目录在 `work/04_results_and_datasets/`。这是独立保存复场诊断，不改网页、既有光谱或反演。原生场/完整离轴有限源资格不因本次数值控制通过而升级。

| 逐文件相对路径 | 功能、输入输出、关键接口与依赖 | 实际执行与验证边界 |
| --- | --- | --- |
| oap_incident_collimation_20261023_v1/config.json | 3 波长、GH1/3/5/7、2/4倍补零、平面玻璃→空气界面与距离列表 | 初始冻结配置；未启动数值作业 |
| oap_incident_collimation_20261023_v1/diagnostic.py | mode_fft、transmit、flux_spectrum、角功率CDF/中心/RMS与矢量传播 | 原始 NumPy/CuPy 诊断实现；部署校验CRLF失败，保留 |
| oap_incident_collimation_20261023_v1/launch.sh | 固定主机盘/GPU UUID、共享锁、单 GPU、有界运行与源码/输入SHA | v1未启动；不取消他人任务 |
| oap_incident_collimation_20261023_v1/prepare.py | 显式文件清单、归档、SSH/SCP、部署/查询/回收 | 原失败清单/归档/回执本地保留；不隐式重复提交 |
| oap_incident_collimation_20261023_v1/make_v2.py | 机械复制到独立v2，Linux换行与复用原生文件链接 | 本地实际运行；不改物理公式 |
| oap_incident_collimation_20261023_v2/config.json | v2独立版本标识，同一科学参数 | 冻结源保存 |
| oap_incident_collimation_20261023_v2/diagnostic.py | v1逐公式复制，准备在云端执行 | 启动先导时CuPy不支持divide(where=)，退出1；未产生可采用光学结果 |
| oap_incident_collimation_20261023_v2/launch.sh | v2独立路径与同一GPU/盘/锁/超时约束 | 唯一PID 471037，原错误日志已回收 |
| oap_incident_collimation_20261023_v2/prepare.py | LF校验清单、源冻结、复用已核输入 | 缺inputs目录的初次部署失败保留 |
| oap_incident_collimation_20261023_v2/repair_deploy.py | 精确补建未启动inputs目录、核SHA、记录唯一nohup PID | 实际执行；没有改数值代码或重提未知作业 |
| oap_incident_collimation_20261023_v2/make_v3.py | 创建独立v3，以safe denominator+where替代不支持的ufunc关键词 | 实际执行；公式、阈值与原数据不变 |
| oap_incident_collimation_20261023_v3/config.json | 200/400/600nm，当前1.6mm RF窗口、GH1/3/5/7及补零控制 | 当前网页输入场的条件诊断，不声称完整光束窗口已收敛 |
| oap_incident_collimation_20261023_v3/diagnostic.py | mode_fft按原源点平移/Jones生成；方向功率不相干累加；玻璃/空气分列；D4σ传播 | 云RTX4090实际退出0；数值/界面/功率闭合通过，原生采样科学资格仍false |
| oap_incident_collimation_20261023_v3/launch.sh | 共享锁、盘/GPU UUID、校验与3400s硬限 | 实际只启动一个版本；启动SSH超时后独立确认运行，未重复启动 |
| oap_incident_collimation_20261023_v3/prepare.py | 部署/状态/收集、归档SHA、路径安全解包 | 端到端实际回收15案例；保留超时与先导错误，不把UNKNOWN当排队 |
| oap_incident_collimation_20261023_v3/additional_checks.py | 云端独立解析高斯束径/角RMS、单平面波零发散控制 | 实际通过；高斯仅是软件控制，未对真实场拟合 |
| oap_incident_collimation_20261023_v3/run_additional.py | 原任务终态后单独受锁运行解析控制、回收v2失败日志 | 实际完成；不热改生产冻结源 |
| oap_incident_collimation_20261023_v3/readback.py | 本地逐返回数组有限性/身份/15案例/CSV/PNG/SVG | 实际执行；仅后处理，GH5→7及原生RMS不稳定如实记录 |
| oap_incident_collimation_20261023_v4/build.py | 从v3/冻结field_map/geometry/reader机械复制，生成3.2mm独立诊断配置 | 本地实际执行、静态语法检查；没有覆盖v3或正式内核 |
| oap_incident_collimation_20261023_v4/config.json | 3.2mm/1024 RF场、GH1/5/7/11/15、200nm另GH21；0–10mm诊断 | 增加积分密度/分析窗口；不改源分布、硬光阑或科学验收阈值 |
| oap_incident_collimation_20261023_v4/diagnostic.py | v3诊断数值实现逐字节副本；由map_and_refine调用 | 同一公式；CPU/GPU控制与真实产物状态以报告/回收为准 |
| oap_incident_collimation_20261023_v4/field_map.py | 冻结CPU精确子午面矢量k旋转/NUFFT参考副本 | 来源oap_corrected_fullband_inverse_v1；仅用于云端独立语义控制 |
| oap_incident_collimation_20261023_v4/geometry.py | 冻结名义源点、精确chief/Jones与GH输入准备副本 | 同一Gaussian分布；扩阶前核GH5 carrier与旧元数据一致，不代表离轴逐点POP |
| oap_incident_collimation_20261023_v4/native_zbf_reader.py | 版本/长度/单位/有限性严格ZBF读取 | 原冻结副本；检查参考球条件，不拿pilot半径当真实准直证明 |
| oap_incident_collimation_20261023_v4/map_and_refine.py | 原生双偏振→CuPy/cuFINUFFT 3.2mm RF场；CPU/GPU/旧复场闭合；高阶有限源诊断 | 单GPU执行，所有FFT/NUFFT/传播/角功率在云端；名义源metadata准备保留原冻结函数 |
| oap_incident_collimation_20261023_v4/launch.sh | v4唯一目录、校验、GPU共享锁/UUID与时间限 | 不与其他作业并行、不改既有光谱/网页 |
| oap_incident_collimation_20261023_v4/prepare.py | 显式10输入身份、少量原生ZBF允许清单上传、PID/状态/回收 | 本地完整保存；实际状态见同名results回执与最终报告 |
| oap_incident_collimation_20261023_v4/readback.py | 完整返回数组审计、窗口/积分敏感性、CSV与论文式PNG/SVG | 本地后处理，不执行新光学模型；最终主表GH21(200)/GH15(400/600)区别于网页仍GH5 |
| oap_incident_collimation_20261023_v4/seal_delivery.py | 读已回收完整数组审计、逐源码/原模型/文档/结果SHA与远端终态，保存本地所有实际版本源快照与delivery_manifest | 只读远端、无光学重算/取消/重提/实例释放；通过只表示交付完整性，不是实验准直认证 |
| oap_incident_collimation_20261023_v4/resume_collection.py | 回收连接reset后核本地部分文件与远端前缀SHA，按精确字节分块追加、整包SHA与路径安全解包 | 只读远端文件传输，不重算、不重启；保留原失败回执与原连续等待截止时间 |
| oap_incident_collimation_20261023_v4/recover_prefix.py | 远端失联时从本地不完整gzip流提取完整成员，逐NPZ全部成员CRC/有限性与JSON解析，保存prefix_recovery | 原partial_01与截断错误均保留；明确whole_archive_verified=false，不把部分回收当完整交付 |

`source_snapshot/`、v4回收`code/`里的同名代码是运行保存副本，不是额外科学版本；第三方/原有reader、field_map、geometry来源身份及哈希由各清单明确记录。最终结果、未通过的原生场长尾/采样资格与全部复现路径见上述报告。

本轮实际终态：v3约86秒/15案例、v4约455秒/16案例均退出0并完整回收。v4原生映射CPU/GPU复场L2=4.938e−13，传播功率闭合2.565e−14；GH5全部位置/权重/平移/carrier/Jones与原元数据一致。v4回收reset/短时22端口超时后按用户一分钟要求复查恢复，校前缀SHA后断点续传完整723,544,155字节，整包SHA通过；原partial与全部失败保留。readback.py实际默认readback_01，支持--record独立重画。空气侧NA95约.00107/.00166/.00241，100μm内最大束径变化.00814%；200nm GH15→21尚差1.72%，原生角RMS采样差41.6%仍保留，不当真实装置验收。
# 入射场数值不确定性传递（2026-10-25，独立实验版本）

目录：`work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v1/`。冻结的F0光学代码/配置为原样快照；新入口只在独立输出目录写入。复现方式与约束见目录内`REPRODUCTION.md`。

| 文件 | 功能、接口、输入输出 | 执行位置/依赖/验证状态 |
|---|---|---|
| `code/run_gh7_fq.py` | 读93波长原生输入及逐文件SHA、复用匹配GH3/GH5/GH7锚点节点，补算GH7缺失节点；保存逐节点NPZ/完成标记/continuation，完成后调用冻结全谱汇总 | RTX4090实际退出0；GH3→GH5/GH5→GH7均未通过2e-5全谱积分门 |
| `code/run_inverse_fresh_m0.py` | 独立M0副本，七参数TMM+局部楔角+均匀圆ROI；保留原bounds/loss/DE与local预算，按新seed从bounds生成DE总体及4个独立局部起点 | RTX4090实际四次搜索退出0；回调资格通过，但全局DE均达40代上限，第二seed高残差，搜索稳定性未通过 |
| `code/run_inverse_set.py` | 顺序组织F0/GH5与GH7两观测、每种两个新seed；检查仪器输入无未知参数，输出逐seed记录和continuation | RTX4090实际顺序完成，四组及continuation均回收 |
| `code/launch_fq.sh` | 校验持久盘UUID、GPU UUID、空闲进程、代码/环境哈希及共享锁；3300s软预算/3500s硬限启动FQ | 实际回执 `gh7_fq_01`退出0、2398.35秒 |
| `code/launch_inverse.sh` | 同上安全检查并启动四个fresh M0反演 | 实际回执 `m0_fq_01`退出0、364.26秒 |
| `task_code.sha256`、`code.sha256` | 分别登记新增入口/输入及冻结源快照身份 | 本地和远端sha256校验通过；哈希通过不代表科学验证 |

## 入射场数值不确定性传递后处理（2026-10-25）

| 文件 | 功能、接口、输入输出 | 执行位置/依赖/验证状态 |
|---|---|---|
| `work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v2/audit_delivered_results.py` | 只读回收后的JSON/NPZ，评分七参数、汇总每ROI residual，并输出 `inverse_audit.json` 与残差图 | 本地 Python 3.12.4/NumPy 1.26.4/Matplotlib 3.8.4实际运行；不调用光学模型；L2后处理成功，输入版本/数值资格见实验报告 |
| `work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v2/REPRODUCTION.md` | 记录后处理运行命令、输入输出、Python/NumPy版本查询与边界 | 与脚本同目录；本地文档 |
| `work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v2/code.sha256` | 审计脚本和复现说明 SHA256 | 对应本地文件；校验值记录，不代表科学资格 |

## 入射场有限源积分 GH9 传递验证（2026-10-25，独立 v3）

代码目录：work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v3/。冻结光学源和前向指纹与v1完全相同；新脚本单独登记，不改v1。

| 文件 | 功能、接口、输入输出 | 执行位置/依赖/验证状态 |
|---|---|---|
| code/run_gh9_fq.py | 读取F0的93份有哈希原生输入；只新增GH9节点，按完整输入/配置/前向指纹缓存；每节点保存NPZ和完成标记，支持continuation；完成后调用GH9全谱汇总 | 本地AST/远端py_compile及哈希通过；GPU全谱执行尚未开始 |
| code/cloud_finalize_gh9.py | 对同一组节点缓存生成GH3/5/7/9全带五ROI光谱与holdout，比较相邻积分阶数，保存全谱NPZ/CSV/JSON | 从v1 finalizer独立改版；静态审查待完成，未执行 |
| code/run_inverse_gh9.py | 仅对GH9观测按两组新seed顺序调用冻结M0，独立初始化；先核对F0 instrument输入与v3冻结副本，再生成每seed manifest/候选/残差/continuation | AST已通过；首次启动因缺少v3固定校准输入失败，修复后待重跑 |
| code/audit_cache_sources.py | 只读检查93份原生输入SHA、F0配置/前向哈希及可复用GH3/GH5/GH7节点身份并计数；写preflight JSON | 修复计数后远端preflight_pass，三缓存各93项 |
| code/launch_gh9.sh、code/launch_inverse_gh9.sh | 持久盘/GPU/机器ID/源码与环境哈希/共享锁检查；3300秒软预算与3500秒硬超时 | 远端bash -n、源码/环境哈希通过；两次有界运行回执已保存 |
| data/instrument.json、data/instrument.npz、data/reference_calibration.npz、data/input_files.sha256 | 固定M0仪器输入与参考校准副本；来自同一F0输入路径，逐文件SHA校验 | 已从远端取回并做SHA核对；非未知样品参数 |
| code/gh9_plan.json、task_code.sha256、code.sha256、v3_local_manifest.sha256 | 固定变量声明与逐文件身份 | 本地清单已生成；执行前/后继续核验 |
| REPRODUCTION.md | 运行命令、续跑条件、预算和结果边界 | 随代码保存；未验证运行 |

### OAP输入不确定性续作 v4（M0输入修复）

代码目录：`work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v4/`。独立于v3；只对v3生成的GH9全谱运行相同M0。

| 文件 | 功能与输入输出 | 验证状态 |
|---|---|---|
| `code/run_inverse_gh9.py` | 以F0 `known.json`作为已知模型配置，校验与本地副本哈希后使用两组新seed反演GH9观测 | AST/远端py_compile通过；尚未优化 |
| `code/launch_inverse_gh9.sh` | 校验主机/GPU/盘/代码/环境/校准数据哈希和共享锁；调用GH9 M0入口 | bash语法、远端哈希通过；运行待验 |
| `data/known.json`、`instrument.json`、`instrument.npz`、`reference_calibration.npz`、`observations_GH9.npz`、`data/input_files.sha256` | F0固定已知配置/仪器与参考校准、v3 GH9观测及身份清单 | 5文件SHA通过；known无未知膜参数泄露字段 |
| `code.sha256`、`task_code.sha256`、`v4_local_manifest.sha256`、`REPRODUCTION.md` | 冻结/任务代码哈希和复现步骤 | 本地/远端校验通过 |


## OAP入射场敏感性续作 v3–v5（2026-10-25）

| 文件/目录 | 功能、接口、输入输出 | 执行位置与验证状态 |
|---|---|---|
| `work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v3/` | GH9（9×9源积分）原生节点续跑、全谱收尾和资格审计；沿用F0 93个原生波长场 | RTX4090已分两块完成：77/93续点后补齐93/93；谱积分收敛门槛未通过，执行/闭合检查通过；详细逐文件接口见版本内REPRODUCTION.md及sha清单 |
| `work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v4/` | 修复M0固定known/仪器/校准输入接线，以独立GH9观测做两组fresh-seed七参数反演 | RTX4090实际完成、退出0；两DE均40代上限且高残差，不判全局收敛；输入SHA与复现命令见本地版本目录 |
| `work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v5/audit_gh9_results.py` | 后处理GH5/GH7/GH9全谱、逐ROI差异、GH9双seed残差与参数后验偏差，核验GH9节点及两归档SHA；生成JSON/CSV/PNG和manifest | 本机Python 3.12.4 / NumPy 1.26.4 / Matplotlib 3.8.4实际执行；不运行光学模型或优化；输入路径错误首跑失败后修复并成功，代码和结果SHA见对应清单 |
| `work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v5/REPRODUCTION.md` | v5后处理复现命令、输入/输出与边界 | 与脚本同目录；已保存 |
| `work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v5/analysis_01/` | GH3/5/7/9谱差汇总、GH9 M0两seed参数/ROI残差、有限性和SHA审计及图表 | 后处理成功；数值敏感性证据，不表示积分收敛、参数唯一或实验精度 |


## M0 搜索策略后验数组审计（2026-10-26）

| 文件 | 功能、输入输出 | 执行位置/依赖/验证 |
|---|---|---|
| `work/02_analysis_code/oap_m0_search_stability_20261026_v1/code/audit_historical_searches.py` | 只读加载六组封存M0结果与GH5/GH7/GH9观测；核验输入SHA、轴、有限性、观测身份、逐点残差闭合、RMSE，并计算6×3后验交叉残差及三角不等式；输出独立审计JSON/CSV | 本机Python 3.12.4/NumPy 1.26.4已实际运行；不调用光学模型/优化器/GPU；仅阶段A L2后验数据核验通过，不能推断数值或科学资格 |
| `work/02_analysis_code/oap_m0_search_stability_20261026_v1/REPRODUCTION.md` | 精确复现命令、环境、输入和范围说明 | 本地；SSH不可达，B/C未运行 |
| `work/04_results_and_datasets/oap_m0_search_stability_20261026_v1/audit_01/audit_manifest.json` | 51个获准输入及代码/输出SHA、运行命令与远程连接状态 | 本地产生；不是计算回执 |


### 2026-10-26 M0搜索策略敏感性 v2–v5

| 文件 | 功能 / 输入输出 | 依赖、执行位置与状态 |
|---|---|---|
| `work/02_analysis_code/oap_m0_search_stability_20261026_v2/code/run_inverse_strategy.py` | 冻结M0下执行单组独立seed搜索；读v2包中的已存GH观测/known与仪器输入，写每组资格、候选、谱残差和汇总 | 远端GPU包；v2首例在CUDA库装载阶段退出，未进入资格/优化；保留SHA与回执 |
| `work/02_analysis_code/oap_m0_search_stability_20261026_v2/code/run_batch.py` | 按B1、B2、C1–C6顺序执行，3300秒软预算/3500秒硬限，失败停止 | 远端GPU包；此v2失败批次未自动重试 |
| `work/02_analysis_code/oap_m0_search_stability_20261026_v2/code/launch_remote.sh` | 检查machine/disk/GPU及包SHA、取得GPU锁、启动批次 | 远端脚本；缺NVRTC动态加载路径，失败原因已确认；保留不改 |
| `work/02_analysis_code/oap_m0_search_stability_20261026_v2/code/inverse_backend_v2.py` | 七参数固定M0模型接口与GPU目标函数 | 复制冻结的v4后端；v2未进入计算 |
| `work/02_analysis_code/oap_m0_search_stability_20261026_v2/code/qualification_v2.py` | CPU/GPU、标量TMM、Jacobians和探测器闭合检查 | v2未执行；由v3同哈希模块通过 |
| `work/02_analysis_code/oap_m0_search_stability_20261026_v2/code/source_bridge.py` | 连接冻结前向实现并核验源SHA | 远端GPU包；v2首例未通过导入初始化 |
| `work/02_analysis_code/oap_m0_search_stability_20261026_v2/code/analyze_strategy_results.py` | 本地检查已收回的谱数组和历史同seed对照 | v2版本随包保存；v3实际审计使用修正版v4，以本机case路径读取 |
| `work/02_analysis_code/oap_m0_search_stability_20261026_v2/code/build_manifest.py` | 核验输入哈希并建立包SHA清单 | 本地打包工具；记录到v2包清单 |
| `work/02_analysis_code/oap_m0_search_stability_20261026_v3/code/run_inverse_strategy.py` | 对GH5/GH7/GH9固定谱进行8组搜索策略比较 | 云端已有CuPy/SciPy环境；qualification通过，输出数组审计通过；DE均到代数上限 |
| `work/02_analysis_code/oap_m0_search_stability_20261026_v3/code/run_batch.py` | 单GPU串行批处理，按B/C计划及3300/3500秒限额写回执 | 实际云端执行8/8，wall time 601.136秒，退出0 |
| `work/02_analysis_code/oap_m0_search_stability_20261026_v3/code/launch_remote.sh` | 身份/哈希检查、设置现有CUDA动态库路径和CuPy缓存、获取锁并启动 | v3启动器实际使用；CuPy/NVRTC导入及批次运行通过；未安装/升级环境 |
| `work/02_analysis_code/oap_m0_search_stability_20261026_v3/code/inverse_backend_v2.py` | 七参数M0近似反演后端 | 冻结M0接口，使用float64/complex128与GPU前向；本次qualification通过 |
| `work/02_analysis_code/oap_m0_search_stability_20261026_v3/code/qualification_v2.py` | CPU/GPU、TMM、Jacobian与探测器闭合 | 八组均记录passed；只属回调数值实现检查 |
| `work/02_analysis_code/oap_m0_search_stability_20261026_v3/code/source_bridge.py` | 冻结物理模块适配及哈希验证 | 实际云端运行，源码SHA在package manifest和结果manifest |
| `work/02_analysis_code/oap_m0_search_stability_20261026_v3/code/analyze_strategy_results.py` | v3原分析器，尝试读取运行回执/数组 | 本地路径不适配云端绝对输出目录；没有用来生成最终审计，保留原样 |
| `work/02_analysis_code/oap_m0_search_stability_20261026_v3/code/build_manifest.py` | 输入SHA检查、包清单和LF哈希文件生成 | v3本地实际运行；清单21项通过 |
| `work/02_analysis_code/oap_m0_search_stability_20261026_v4/code/analyze_strategy_results.py` | 本机核验v3八组输入/波长身份、qualification、有限数组、残差闭合、RMSE，并与GH9历史同seed比较 | Python/NumPy；本机后处理实际运行，审计JSON/CSV见结果`analysis_01/`；SHA在v4 manifest |
| `work/02_analysis_code/oap_m0_search_stability_20261026_v5/code/compare_strategy_results.py` | 从v4审计JSON比较B策略、profile单因素、seed差异并输出差值 | 本机只读后处理实际运行；JSON见结果`analysis_02/`；SHA在v5 manifest |


## 默认倾角新算例 v2（2026-10-26，块1运行完成；数值资格未全过）

包目录：`work/02_analysis_code/oap_tilt_default_20261026_v2/`；结果目录：`work/04_results_and_datasets/oap_tilt_default_20261026_v2/run_20261026_01/`。代码和配置SHA见包内`package_manifest.json`与`package.sha256`。

| 文件 | 功能、接口、输入输出 | 执行位置/依赖/验证状态 |
|---|---|---|
| `REPRODUCTION.md` | 版本用途、接口隔离、命令边界与状态。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `code/cloud_finalize.py` | 历史全谱收尾入口；不是本任务调用入口。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `code/cloud_finalize_tilt.py` | 从原生节点缓存生成GH5全带五ROI数组、检测器处理、holdout审计和报告。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `code/cloud_runtime.py` | 绑定冻结前向桥、GPU可见性与探测器响应/闭合。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `code/cloud_worker.py` | v1遗留通用worker；v2启动器不调用。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `code/cloud_worker_tilt.py` | GH5单GPU节点缓存、400nm CPU/GPU smoke、全谱生成、blind M0串行入口。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `code/config.json` | 名义case与材料/仪器设置；唯一新生成变化为βx/βy。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `code/initial_plan.json` | 93节点与holdout/响应波长计划。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `code/inverse_backend_v2.py` | 冻结M0七参数近似TMM/ROI目标函数；不作全空间前向反演。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `code/launch_remote.sh` | 身份/盘/GPU/包哈希/共享锁/预算检查及受限启动。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `code/m0_provenance_bridge.py` | M0运行器读取的来源SHA、代码SHA与GPU环境接口；与前向source_bridge分名。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `code/model.py` | 有限源空间前向与节点评估，来自原冻结工程。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `code/power_contract.py` | 固定接收端功率计算接口。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `code/qualification_v2.py` | M0回调CPU/GPU、标量TMM、Jacobian实现资格。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `code/receiver_port.py` | 接收功率/反射端接口。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `code/run_inverse_pair.py` | 只运行两个指定seed，检查观测/known/task输入身份并阻止不完整seed自动重启。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `code/run_inverse_strategy.py` | M0单seed运行器；由SHA绑定的新观测与known-only输入驱动，不读生成配置。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `data/instrument.json` | 冻结仪器响应元数据。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `data/instrument.npz` | 冻结仪器响应数组。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `data/known.json` | 原包已知配置副本；本任务优化器改由run级known_GH5.json显式注入。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `data/native_input_manifest.json` | 93个原生POP输入/元数据逐文件SHA与仅复用范围。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `data/reference_calibration.npz` | 固定独立参考校准，SHA见包manifest。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `frozen/array_namespace.py` | M0冻结数组命名空间/计算模块。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `frozen/commercial_model.py` | M0冻结几何/中心载波模型。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `frozen/interfaces.py` | M0冻结材料接口。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `frozen/seven_backend.py` | M0冻结七参数候选模型定义。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `frozen_forward_manifest/code.sha256` | 本v2所有代码/冻结快照SHA，作为节点缓存指纹。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `frozen_snapshot/work/02_analysis_code/multi_roi_gpu_20261010/source_bridge.py` | 完整空间前向GPU接口实际加载源。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `frozen_snapshot/work/02_analysis_code/multi_roi_known_film_fullband_20261009/run.py` | 冻结依赖快照，非本任务入口。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `frozen_snapshot/work/02_analysis_code/multi_roi_stage3_stable_sampling_20261012/stable_backend.py` | 稳定采样缓存/样条后端，导入冻结前向API。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `frozen_snapshot/work/02_analysis_code/open_optics_tilt_relay_20261002/spatial.py` | 前向空间传播冻结依赖。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `frozen_snapshot/work/02_analysis_code/open_optics_validation_20261002/interfaces.py` | 材料接口冻结副本。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `frozen_snapshot/work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/continuous_receiver.py` | 接收端冻结参考源码。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |
| `frozen_snapshot/work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/simulator.py` | 冻结网页旧版光学模拟源码，仅作依赖身份记录。 | v2冻结包SHA已通过云端核验；块1实际执行，具体调用见实验报告；资格回执不等于科学资格 |

执行入口为`code/launch_remote.sh run_20261026_01 01`；块1退出0且状态completed，未启动块2。执行记录与资格界限见`wiki/04_Experiments/OAP_Tilt_Default_Fullband_Inverse_20261026.md`。v2全包独立保存，未覆盖v1；索引不列`.pyc`编译缓存。

## 默认倾角结果后处理 v1（2026-10-26，本地审计通过）

目录：`work/02_analysis_code/oap_tilt_default_20261026_postprocess_v1/`；输入为v2已回收结果，输出写入v2 run的`analysis_NN/`。不执行光学模型、GPU或优化器。

| 文件 | 功能、接口、输入输出 | 执行位置/依赖/验证状态 |
|---|---|---|
| `audit_completed_run.py` | 核对云端/本地文件SHA（可选只读SSH）、continuation/退出码、光谱和反演数组形状/有限性/逐点残差闭合，汇总参数误差及逐ROI指标，输出JSON/CSV。 | 本机Python/NumPy；`--verify-remote`已运行通过：239文件无差异；数值结果读取审计已执行。科学资格仍按原报告分别判定 |
| `REPRODUCTION.md` | 说明命令、依赖、输入/输出路径和只读边界。 | 可复现说明；未运行计算 |
| `package_manifest.json` | 后处理源码与复现说明的SHA/大小清单。 | 静态清单 |
| `package.sha256` | 后处理源码和复现说明的SHA256。 | 静态清单 |



## OAP默认倾角 DE60 收敛检查 v3（2026-10-26）

运行包：`work/02_analysis_code/oap_tilt_default_20261026_v3/`；包内35个文件的路径、大小和SHA由`package_manifest.json`/`package.sha256`列出。该版本以v2为基线，唯一数值算法设置变化为DE `maxiter=60`。

| 文件 | 功能、接口、输入输出 | 执行位置/依赖/验证状态 |
|---|---|---|
| `code/run_inverse_strategy.py` | 单seed S_both M0；同seed新建bounds-uniform 56×7种群，`maxiter=60`；保存DE结果/逐代trace、最多12个局部候选、谱和残差。 | RTX4090实际执行；两个seed都到60代上限且DE未收敛；包内SHA可复核。 |
| `code/run_inverse_pair.py` | 检查运行输入身份，顺序运行两个指定seed，写continuation；遇已有完整结果按身份跳过，遇不完整结果不自动重启。 | RTX4090实际执行，两个seed完成；无第二个并行副本。 |
| `code/launch_de60.sh` | 校验机器/数据盘/GPU/包哈希、输入存在性和共享GPU锁；3300秒软预算、3500秒硬限；记录运行身份、环境、日志和退出码。 | 云主机实际入口；匹配冻结机器及RTX4090，launcher退出0。 |
| `REPRODUCTION.md`、`package_manifest.json`、`package.sha256` | 记录目标、边界、输入SHA、命令、路径与逐文件哈希。 | 本地复现材料已保存；远端包SHA检查通过。 |

后处理代码包：

| 目录/文件 | 功能、输入输出与验证 |
|---|---|
| `work/02_analysis_code/oap_tilt_de60_audit_20261026_v1/audit_de60_results.py` | 比较v2/v3输入SHA、种群初始化、DE轨迹/输出及远端36文件哈希；输出`analysis/de60_audit.json`。 | 本地Python/NumPy运行；36/36远端SHA匹配，same-seed初始种群bitwise相等。 |
| `work/02_analysis_code/oap_tilt_de60_audit_20261026_v2/enhance_de60_audit.py` | 读取v1审计与v2 40代DE轨迹，补末代收敛指标及MSE相对变化。 | 本地只读后处理；JSON输出在v3 run的`analysis_02/`。 |
| `work/02_analysis_code/oap_tilt_de60_audit_20261026_v3/audit_result_arrays.py` | 检查两个seed NPZ尺寸/有限性/波长端点、预测残差闭合和summary RMSE。 | 本地只读后处理；检查通过，输出`analysis_03/spectral_array_audit.json`。 |

三个后处理目录均保存`REPRODUCTION.md`、`package_manifest.json`和`package.sha256`；它们只读已有结果，不运行GPU/前向模型/优化器。详细执行口径与结论见`wiki/04_Experiments/OAP_Tilt_DE60_Convergence_20261026.md`。


## 接收端A/B整合 P1（2026-10-27，未通过实现控制）

任务：`TASK_RECEIVER_ROI_INTEGRATION_20261027_01`。v1-v3均保留；v1清单绑定DE60，不能用作本任务冻结包；v3/v2分别在P1前/执行阶段失败。v2包36代码/配置文件的SHA与`receiver_package_manifest.json`绑定。所有光学数值控制仍未通过。

| 文件 | 功能/接口、输入输出 | 执行与验证状态 |
|---|---|---|
| `work/02_analysis_code/receiver_roi_integration_20261027_v2/code/run_p1_p2.py` | P1 CPU/GPU接收功率、固定Detector、旧算子退化、通量控制；P2锚点入口。输入冻结model config、receiver config、原生复场；输出p1报告、continuation、case NPZ。 | 上传SHA通过；RTX4090执行34.55秒后在`al_two_mirror_jones`失败；无P1报告。 |
| `work/02_analysis_code/receiver_roi_integration_20261027_v2/code/receiver_fourf.py` | 名义4f反射中继有限瞳、离焦、Jones/分光和像面纤芯通量；输入complex128矢量场，输出五路功率/瞳孔比例/可选通量图。 | 参与P1；Jones返回CuPy标量的`xp.asarray`接口失败，未验证数值闭合。 |
| `work/02_analysis_code/receiver_roi_integration_20261027_v2/code/receiver_eval.py` | GH5双偏振25源复场、12返回路径相干合成、样品/参考分开评估A/B。 | 语法检查通过；P1未走完，未作科学验证。 |
| `work/02_analysis_code/receiver_roi_integration_20261027_v2/code/cloud_runtime.py` | 显式云项目上下文、加载冻结前向桥与CuPy/FINUFFT环境、原Detector线性ILS。 | 来源继承冻结快照；本次P1执行未能完成验证。 |
| `work/02_analysis_code/receiver_roi_integration_20261027_v2/code/model.py` | 冻结TMM/腔体基线、源模式和返回路径接口。 | 与`oap_tilt_default_20261026_v3`配置一致；P1发生在新接收Jones接口，未评定物理资格。 |
| `work/02_analysis_code/receiver_roi_integration_20261027_v2/code/power_contract.py`、`receiver_port.py` | 旧原始通量/Gram契约，用于理想极限对照；样品路径相干、模式间功率相加。 | 静态继承；退化对照未完成。 |
| `work/02_analysis_code/receiver_roi_integration_20261027_v2/code/launch_receiver.sh` | 核对机器/GPU/磁盘、SHA、锁、环境；3300秒软预算/3500秒硬限。 | Shell语法与逐文件SHA通过；入口运行至P1并退出码1。 |
| `work/02_analysis_code/receiver_roi_integration_20261027_v2/receiver_config.json`、`code/config.json` | 分别记录接收光路与冻结forward样品/源/空间参数，避免旧配置键混淆。 | 静态合并完成；无L2成功。 |
| `work/02_analysis_code/receiver_roi_integration_20261027_v2/receiver_package_manifest.json`、`receiver_package.sha256`、`REPRODUCTION.md` | 绑定task/version、逐文件SHA与执行命令。 | 远端逐文件SHA通过；不代表P1资格。 |
| `work/02_analysis_code/receiver_roi_integration_20261027_v3/code/run_p1_p2.py`、`code/launch_receiver.sh`、`receiver_config.json` | v3早期P1控制和启动入口。 | 保留；P1因配置缺少`spatial`退出码1，6.43秒。 |
| `work/04_results_and_datasets/receiver_roi_integration_20261027_v2/run_20261027_01/block_02/block_02_manifest.json` | 保存P1失败的进程身份、退出码、日志SHA和预算记录。 | 本地回收；未有科学结果。 |

完整失败证据见`wiki/06_Issues/Receiver_ROI_P1_Interface_Blocker_20261027.md`；不得把接口静态修正或SHA通过描述为科学验证通过。


## 接收端 A/B 示意图生成 v2（2026-10-27）

目录：`work/02_analysis_code/receiver_roi_AB_diagrams_20261027_v2/`；用于制作方案A顺序采集与方案B五路同步采集的论文风格可编辑PPT图。

| 文件 | 功能、输入输出、依赖及验证 |
|---|---|
| `create_deck.mjs` | 使用 `@oai/artifact-tool` 原生可编辑形状生成两页PPTX及PNG预览；依据 `wiki/04_Experiments/Receiver_ROI_Design_20261027.md`。 |
| `REPRODUCTION.md` | 运行环境、命令、路径和验证边界。 |
| `package_manifest.json`、`package.sha256` | 源码/复现说明的SHA256和文件大小。 |

状态：artifact finalizer包结构、版面和运行时导入检查通过，已人工检查PNG预览；未在PowerPoint原生程序验证，未执行Zemax或接收端科研仿真。B1四楔片仍是待验证候选设计。

## 2026-10-27 接收端 A/B 示意图 v4：明确 B1 五路级联分光

- ../../work/02_analysis_code/receiver_roi_AB_diagrams_20261027_v4/create_deck.mjs：从 v2 独立派生的三页可编辑PPT生成入口；新增四楔片顺序取光及五路功率账目说明页，修正B总览标注。输入为本地设计知识页和固定图形参数；输出PPTX、PNG预览、inspect与finalizer回执。Node.js bundled runtime + @oai/artifact-tool；本地执行。源码SHA256=b6002a17d85aad3f92803cf08e02bcc18e07fd5f1b26be863cafe5eefd4809f6。
- ../../work/02_analysis_code/receiver_roi_AB_diagrams_20261027_v4/REPRODUCTION.md、package_manifest.json、package.sha256：复现命令、环境、逐文件哈希和资格边界。
- 成品：../../work/04_results_and_datasets/receiver_roi_AB_diagrams_20261027_v4/Receiver_ROI_AB_Diagrams_20261027_v4.pptx；交付清单为同目录delivery_manifest.json。
- 验证：三页PNG均已检查；PPTX包完整性、版面及Artifact Tool导入通过、无布局告警。尚未用原生PowerPoint打开，未运行Zemax/接收光学仿真。B1仍是候选；公式说明按波长、偏振分别记账，不主张五路等分。


## 接收端A/B v4（P1入口失败，未通过科研控制）

任务`TASK_RECEIVER_ROI_INTEGRATION_20261027_01`。本地源码与配置完整保存在`work/02_analysis_code/receiver_roi_integration_20261027_v4/`，逐文件绑定见`receiver_package_manifest.json`和`receiver_package.sha256`。

| 文件 | 功能与接口 | 执行/验证状态 |
|---|---|---|
| `code/cloud_runtime.py` | 载入冻结模型、CuPy运行时、Detector及状态/哈希辅助；输入v4包与只读原生数据。 | 被P1导入；未完成P1数值门槛。 |
| `code/model.py` | 冻结样品/源及返回路径模型。 | 包校验通过；P1中断，模型资格未评定。 |
| `code/power_contract.py`、`code/receiver_port.py` | 原始矢量通量和接收算子接口。 | 静态检查；控制未完成。 |
| `code/receiver_fourf.py` | 4f有限瞳、镜面Jones、分光及通量计算；CuPy矩阵采用设备端stack。 | Python静态编译通过；P1入口在调用前因遗漏`rotation`导入退出，数值核未获验证。 |
| `code/receiver_eval.py` | 多源、偏振与返回路径的A/B接收评估。 | Python静态编译通过；未完成P1。 |
| `code/run_p1_p2.py` | P1控制与P2锚点驱动；要求成功报告/continuation哈希门控。 | 远端入口退出1：`NameError rotation is not defined`；无P1/P2结果。 |
| `code/config.json`、`receiver_config.json` | 分别保存冻结前向与接收几何/设置。 | JSON解析、包内SHA/size一致；不代表科学验证。 |
| `code/launch_receiver.sh` | 机器/盘/GPU、SHA、共享锁与单块时间限制；启动唯一P1/P2流程。 | 远端`bash -n`和包SHA通过；block_03退出1。 |
| `receiver_package_manifest.json`、`receiver_package.sha256`、`REPRODUCTION.md`、`static_review.json` | 逐文件身份、复现命令、静态审查和已知资格边界。 | 29项逐文件检查通过；运行门槛未通过。 |


## 接收端A/B v4r1（一次授权修复已耗尽；P1前版本门控失败）

v4r1相对v4只增加`rotation`显式导入，并调整包版本标识/独立远端根。29个包文件逐项SHA/size见`work/02_analysis_code/receiver_roi_integration_20261027_v4r1/receiver_package_manifest.json`。远端SHA和shell检查通过，但Python入口仍硬编码要求v4，block_04 exit=1，无P1或P2计算。

| 相对路径 | 功能/用途 | 验证状态 |
|---|---|---|
| `code/cloud_runtime.py` | 云端运行时、Detector及哈希/状态接口；P1未执行到模型控制。 | SHA/size通过；运行状态按上文说明。 |
| `code/config.json` | 冻结前向配置副本；JSON/SHA通过，未运行。 | SHA/size通过；运行状态按上文说明。 |
| `code/launch_receiver.sh` | 身份/磁盘/GPU/锁/预算校验及P1/P2入口；LF语法检查通过，block04由Python包门控退出。 | SHA/size通过；运行状态按上文说明。 |
| `code/model.py` | 冻结样品、源模式和返回路径模型副本；未完成科学计算。 | SHA/size通过；运行状态按上文说明。 |
| `code/power_contract.py` | 功率/场契约接口；静态包校验通过，未完成数值控制。 | SHA/size通过；运行状态按上文说明。 |
| `code/receiver_eval.py` | A/B多源、偏振与返回路径接收评估；静态编译通过，未运行。 | SHA/size通过；运行状态按上文说明。 |
| `code/receiver_fourf.py` | 4f接收、Jones和分光实现；静态编译通过，未运行。 | SHA/size通过；运行状态按上文说明。 |
| `code/receiver_port.py` | 接收端端口和旧算子比较接口；未运行。 | SHA/size通过；运行状态按上文说明。 |
| `code/run_p1_p2.py` | P1控制/P2锚点驱动；补rotation导入后仍因manifest版本硬编码在P1前退出。 | SHA/size通过；运行状态按上文说明。 |
| `data/instrument.json` | 仪器设置副本；哈希通过，未运行。 | SHA/size通过；运行状态按上文说明。 |
| `data/instrument.npz` | 仪器数组副本；哈希通过，未运行。 | SHA/size通过；运行状态按上文说明。 |
| `data/known.json` | 名义参数副本；哈希通过，未运行。 | SHA/size通过；运行状态按上文说明。 |
| `data/native_input_manifest.json` | 原生入射场身份清单副本；哈希通过，未在本轮执行读场。 | SHA/size通过；运行状态按上文说明。 |
| `data/reference_calibration.npz` | 独立参考校准数组副本；哈希通过，未处理。 | SHA/size通过；运行状态按上文说明。 |
| `frozen/array_namespace.py` | 冻结数组命名空间辅助；哈希通过，未运行。 | SHA/size通过；运行状态按上文说明。 |
| `frozen/commercial_model.py` | 冻结商业前向模型快照；哈希通过，未运行。 | SHA/size通过；运行状态按上文说明。 |
| `frozen/interfaces.py` | 冻结接口快照；哈希通过，未运行。 | SHA/size通过；运行状态按上文说明。 |
| `frozen/seven_backend.py` | 冻结七参数后端快照；哈希通过，未运行。 | SHA/size通过；运行状态按上文说明。 |
| `frozen_forward_manifest/code.sha256` | 冻结前向源码指纹记录；哈希通过，未执行其指向代码。 | SHA/size通过；运行状态按上文说明。 |
| `frozen_snapshot/work/02_analysis_code/multi_roi_gpu_20261010/source_bridge.py` | 历史来源快照；哈希通过，未运行。 | SHA/size通过；运行状态按上文说明。 |
| `frozen_snapshot/work/02_analysis_code/multi_roi_known_film_fullband_20261009/run.py` | 历史全谱来源快照；哈希通过，未运行。 | SHA/size通过；运行状态按上文说明。 |
| `frozen_snapshot/work/02_analysis_code/multi_roi_stage3_stable_sampling_20261012/stable_backend.py` | 历史采样后端快照；哈希通过，未运行。 | SHA/size通过；运行状态按上文说明。 |
| `frozen_snapshot/work/02_analysis_code/open_optics_tilt_relay_20261002/spatial.py` | 历史空间模型快照；哈希通过，未运行。 | SHA/size通过；运行状态按上文说明。 |
| `frozen_snapshot/work/02_analysis_code/open_optics_validation_20261002/interfaces.py` | 历史光学接口快照；哈希通过，未运行。 | SHA/size通过；运行状态按上文说明。 |
| `frozen_snapshot/work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/continuous_receiver.py` | 历史网页接收器快照；仅作为来源，未运行/发布。 | SHA/size通过；运行状态按上文说明。 |
| `frozen_snapshot/work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/simulator.py` | 历史网页仿真器快照；仅作为来源，未运行/发布。 | SHA/size通过；运行状态按上文说明。 |
| `receiver_config.json` | 独立接收配置；JSON/SHA通过，未运行。 | SHA/size通过；运行状态按上文说明。 |
| `REPRODUCTION.md` | v4r1入口、环境与预算说明；随包绑定，未完成可复现运行。 | SHA/size通过；运行状态按上文说明。 |
| `static_review.json` | 静态审查边界与风险记录；随包绑定，不是科学资格结果。 | SHA/size通过；运行状态按上文说明。 |
| `receiver_package_manifest.json` | task/version与逐文件SHA/size绑定。 | 29项远端匹配；程序运行门控拒绝v4r1身份。 |
| `receiver_package.sha256` | 远端逐文件SHA校验清单。 | LF格式最终校验通过。 |

## 接收端 A / B1 / B2 结构示意图 v8（2026-10-27）

| 文件 | 功能与接口 | 依赖、执行与验证 |
|---|---|---|
| `work/02_analysis_code/receiver_roi_AB_diagrams_20261027_v8/create_deck.mjs` | 以可编辑 PowerPoint 形状和原生表格生成 A 顺序采集、B1 共用像面五位置取样、B2 完整视场分光后五支路分别选点四页示意；输出 PPTX 与 PNG 预览。 | Node.js 24.22.1、`@oai/artifact-tool` bundled runtime，Microsoft YaHei；本地执行。四页人工检查，PPTX finalizer/布局/完整性/Artifact Tool 导入均通过。未运行 Zemax，也未核实真实光学性能。 |
| `work/02_analysis_code/receiver_roi_AB_diagrams_20261027_v8/REPRODUCTION.md` | 复现环境、命令、输入假设与验证边界。 | 人工整理，未执行文档内独立复现命令。 |
| `work/02_analysis_code/receiver_roi_AB_diagrams_20261027_v8/package_manifest.json`、`package.sha256` | 代码与复现说明的 SHA256、文件大小及验证状态。 | 静态清单。 |
| `work/04_results_and_datasets/receiver_roi_AB_diagrams_20261027_v8/Receiver_ROI_AB_Diagrams_20261027_v8.pptx` | 可编辑四页方案结构图。 | PPTX 包、布局、原生表格、导入检查通过；PowerPoint 原生程序未打开。 |

B2坐标及尺寸采用用户给出的近轴名义数据；实际反射坐标、耦合、通光与串扰仍待验证。 v7保留为中间稿，不作正式成品引用。


## 2026-10-28 接收端积分加速 v3/v4 增量索引

独立代码目录：../../work/02_analysis_code/receiver_roi_integration_20261028_accel_v3/（block_28实际执行冻结版本）与..._accel_v4/（后续缓存验证修复版）。结果目录分别为../../work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v3/、..._accel_v4/。v3 manifest 18e1572e596d8d1d4e4594eabfc4cdc1cd99d7f6d3c049260aea3271525e7b76，36项；v4 manifest 84d77c498b11146f37a2f49a9a90cdbec01aa825cb7b757943c3be381692b276，37项。均由r17实际包独立复制，r17/v1/v2未覆盖。

| 文件 | 功能/输入输出/依赖 | 验证与状态 |
|---|---|---|
| code/receiver_fourf.py | 五Jones矩阵精确相同时只构造一次系数并变换52行，仍分别积分全部五个ROI；Jones不同则保持260行通用算法。输入13回返路径和双偏振complex128场、五ROI/Jones/接收配置；CuPy/cuFINUFFT GPU输出complex128 Gram。 | v3 block_28 GPU 24/24模式等价；B1回退确认；最大Gram相对差8.62e-16。仅局部变换，不代表全谱端到端加速。 |
| code/run_stage34.py | compare分支比较一般/优化Gram、真实receiver_power_polar五元素功率数组闭合、case×wavelength×source×polarization；输出receiver_accel_compare.json和计时/显存。谱延续验证缓存case/wavelength及NPZ数组身份。 | v1/v2接口失败均保留；v3 block_28实测通过。v4仅增加缓存读取检查，不改比较光学计算。全谱/P4未完成。 |
| code/prepare_accel_resume.py | 只读扫描r17历史节点/continuation/SHA和配置输入；复制selection并写缓存索引。v4动态匹配本包manifest，创建父目录、确认SHA，逐节点检查Gram/reference/base phase/wavelength形状/有限性。 | v3第一次缓存准备失败回执保留；v4云端执行退出0，登记A_D47的117个节点；详见v4结果目录。非光学数值资格。 |
| tests/test_stage34_contract.py | 比较返回数组契约、门槛累积、缓存波长/相位、版本与父目录等契约测试。 | v3 29项，v4 30项相关套件测试均通过；全包总测试32项。 |
| tests/test_prepare_accel_resume.py | 临时目录测试selection父目录创建、SHA不变及拒绝覆盖异文件。 | v4本地通过；不运行光学代码。 |
| maintenance/freeze_package.py | 从受管包文件生成逐文件sha/size manifest与checksum，明确以LF写入，便于Linux sha256sum校验。 | v3/v4重复冻结稳定；hash/size检查通过。 |
| REPRODUCTION.md / static_review.json | 记录远端根目录、冻包与复现命令、预算/环境、完成与未完成门槛。 | v3比较边界和v4缓存待验边界分别记录。 |
| receiver_package_identity.json / receiver_package_manifest.json / receiver_package.sha256 | 绑定task/version、逐文件哈希、文件大小与上传清单。 | v3/v4身份分开；v4目前32项unittest及37文件本地完整性通过，远端校验待做。 |

交付证据：v3 block_28原始远端回执在同名results下；v4缓存索引已只读核验，block_29 A_D47全谱块已单GPU启动并等待终态核验。版本号不沿用旧包身份；所有失败均保留。


#### v4 metadata import execution (2026-10-28)

`code/prepare_accel_resume.py` executed on the verified RTX4090 host as metadata/cache validation only (not a GPU optical calculation). It imported the selected-case record and indexed 117 complete r17 A_D47 NPZ/JSON nodes, 199.000–271.500 nm; source arrays and old metadata remained read-only. Index SHA256 `bbc5712aef59fe040542a1d446a4cc967f80cefc726f1f4293520611c641dd59`. This verifies cache identity/structure only, not full-spectrum or inversion qualification. v4 block_29 was then started for A_D47 spectrum; its completion remains pending.


## 2026-10-28 v4 post-run node audit helper

| File | Function and interface | Inputs/outputs, dependencies and execution | Verification |
|---|---|---|---|
| `work/02_analysis_code/receiver_roi_integration_20261028_accel_v4_postrun_audit/verify_block_29.py` | Read-only per-node audit: continuation coverage, new vs imported cache source, NPZ/JSON identity, SHA, Gram/reference dtypes and shapes, finite arrays, partial-file check. | Takes `--new-case`, `--imported-case`, `--index`, `--out`; Python 3 + NumPy, executed locally against collected cloud output only; no optical model/GPU. | Pass: 385/385 nodes, 268 generated +117 imported. Report `work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_29/block_29_integrity_report.json`. Does not establish spectrum convergence. |

## 2026-10-28 block_30终态及本地全谱审计辅助脚本

| 文件 | 功能/接口 | 验证状态 |
|---|---|---|
| `work/02_analysis_code/receiver_roi_integration_20261028_accel_v4_postrun_audit/verify_full_A_D47_block30.py` | 只读检查A_D47的continuation、644个NPZ/JSON节点、签名/哈希、Gram/reference数组及最终五路×20001光谱和holdout。 | 在本机针对已回收云端文件执行并通过；644/644节点，8个holdout最大绝对差3.905490342903661e-6 < 2e-5。报告在对应v4 `block_30/recovered_spectrum_A_D47/full_A_D47_integrity_report.json`。不等于整项P3/P4完成。 |

## 2026-10-28 P4 v5结果评分与P6 v1偏离范围包

### P4封存结果评分

| 文件 | 功能/接口 | 依赖与实际验证 |
|---|---|---|
| `work/02_analysis_code/receiver_roi_integration_20261028_p4_postfit_v1/score_p4_results.py` | 读取三case×双seed的已封存summary、continuation、NPZ与完整性审计；真值评分、ROI残差统计、seed差值、旧基线描述性比较；输出JSON/CSV。 | Python 3.12.4、NumPy 1.26.4本地实际运行6/6通过；不调用前向模型/GPU。六组DE仍各自报告60代上限未收敛。 |
| `work/02_analysis_code/receiver_roi_integration_20261028_p4_postfit_v1/REPRODUCTION.md` | 评分入口、允许的真值读取时序、输入哈希及复现命令。 | 供本地评分复现；不能复现云端GPU搜索。 |

### P6 v1：超出原冻结代数的保留诊断（未经授权）

以下包是在未授权情况下把DE最大代数从60改为1000后启动的独立版本；应保存其终态供透明审计，但不得与P4 v5正式六组结果混算或据此续开其他case。只有`run_receiver_p4.py`的`MAX_GENERATIONS`、对应终止标记/身份及脚本版本字符串变化；物理模型、损失、bounds、seed、人口、容差与局部拟合规则从v5复制。

| P6文件（逐文件） | 用途与接口/验证状态 |
|---|---|
| `work/02_analysis_code/receiver_roi_integration_20261028_p6_v1/code/run_receiver_p4.py` | P4 M0 runner副本；DE上限1000；已完成A_D47 seed 2026102601独立拟合并归档。 |
| `work/02_analysis_code/receiver_roi_integration_20261028_p6_v1/code/inverse_backend_v2.py` | 从v5复制的冻结M0模型后端；本版本无代码差异。 |
| `work/02_analysis_code/receiver_roi_integration_20261028_p6_v1/code/qualification_v2.py` | 复制的离真值响应/群体/Jacobian检查；不改条件。 |
| `work/02_analysis_code/receiver_roi_integration_20261028_p6_v1/code/preflight_p4.py` | 只读P3输入身份、5×20001形状及比值闭合检查；本地已通过。 |
| `work/02_analysis_code/receiver_roi_integration_20261028_p6_v1/code/cloud_static_check.py` | 云端逐文件SHA、P3输入和CuPy/GPU可见性只读门禁；补齐漏传文件后18/18通过。 |
| `work/02_analysis_code/receiver_roi_integration_20261028_p6_v1/code/launch_p4.sh` | 启动单case/seed并唯一receipt，结果写入`results/run_20261028_02/`。 |
| `work/02_analysis_code/receiver_roi_integration_20261028_p6_v1/code/locked_run_p4.sh` | 单GPU flock、主机/盘/GPU身份核验、依赖预检及3300/3495秒保护。bash -n已通过。 |
| `work/02_analysis_code/receiver_roi_integration_20261028_p6_v1/code/freeze_package.py` | 对本地包清单逐文件生成SHA256；v6包已冻结。 |
| `work/02_analysis_code/receiver_roi_integration_20261028_p6_v1/p4_cases.json` | case/seed/P3输入映射和包身份配置。 |
| `work/02_analysis_code/receiver_roi_integration_20261028_p6_v1/package_manifest.json` | 18个冻结文件SHA/size身份清单；云端校验通过。 |
| `work/02_analysis_code/receiver_roi_integration_20261028_p6_v1/REPRODUCTION.md` | P6 v1独立复现说明；记录1000代上限和与正式P4的边界。 |
| `work/04_results_and_datasets/receiver_roi_integration_20261028_p6_v1/run_20261028_02/README.md` | A_D47 seed 2026102601结果/receipt说明；该单组已结束。 |

本包由于将冻结60代改为1000代而偏离原P4协议，不是P4的正式追加资格。语法检查、GPU运行或DE收敛都不能反向授权此范围变更。

### P6 v2–v4及收敛后审计（独立于正式P4）

| 文件/路径 | 功能、接口与验证状态 |
|---|---|
| `work/02_analysis_code/receiver_roi_integration_20261028_p6_v2/code/run_receiver_p4.py`、`inverse_backend_v2.py`、`qualification_v2.py`、`cloud_static_check.py`、`freeze_package.py`、`launch_p4.sh`、`locked_run_p4.sh` | P6 v2独立1000代包；因遗漏冻结源文件在拟合前失败。保留代码和回执，不作为科学结果。 |
| `work/02_analysis_code/receiver_roi_integration_20261028_p6_v2/p4_cases.json`、`package_manifest.json`、`REPRODUCTION.md` | v2包身份、逐文件清单及复现记录；该版未完成拟合。 |
| `work/04_results_and_datasets/receiver_roi_integration_20261028_p6_v2/run_20261028_03/README.md` | 记录缺`frozen/seven_backend.py`导致的拟合前退出。 |
| `work/02_analysis_code/receiver_roi_integration_20261028_p6_v3/code/run_receiver_p4.py`、`inverse_backend_v2.py`、`qualification_v2.py`、`cloud_static_check.py`、`freeze_package.py`、`launch_p4.sh`、`locked_run_p4.sh`、`preflight_p4.py` | P6 v3独立包；虽加入冻结源码但缺少必需模型/仪器数据，拟合前失败。 |
| `work/02_analysis_code/receiver_roi_integration_20261028_p6_v3/frozen/array_namespace.py`、`commercial_model.py`、`interfaces.py`、`seven_backend.py`、`p4_cases.json`、`package_manifest.json`、`REPRODUCTION.md`、`README.md` | v3冻结模块与包说明；对应失败结果说明在`work/04_results_and_datasets/receiver_roi_integration_20261028_p6_v3/README.md`。 |
| `work/02_analysis_code/receiver_roi_integration_20261028_p6_v4/code/run_receiver_p4.py`、`inverse_backend_v2.py`、`qualification_v2.py`、`cloud_static_check.py`、`freeze_package.py`、`launch_p4.sh`、`locked_run_p4.sh`、`preflight_p4.py` | 完整P6 v4运行包；逐文件清单冻结，云端静态检查及本地预检通过；DE cap=1000。云端误调用本地专用`preflight_p4.py`的失败未进入拟合。 |
| `work/02_analysis_code/receiver_roi_integration_20261028_p6_v4/frozen/array_namespace.py`、`commercial_model.py`、`interfaces.py`、`seven_backend.py`、`data/instrument.json`、`instrument.npz`、`known.json`、`reference_calibration.npz`、`p4_cases.json`、`package_manifest.json`、`REPRODUCTION.md` | M0冻结输入和复现说明；manifest SHA256=`e78a2d23f51051b72b501545b264768293cd8d0196e366f3f8625d660e204ba3`。 |
| `work/04_results_and_datasets/receiver_roi_integration_20261028_p6_v4/run_20261028_05/cases/`、`receipts/` | 五组v4拟合输出和每组运行回执；每次均单GPU串行运行。 |
| `work/04_results_and_datasets/receiver_roi_integration_20261028_p6_v4/run_20261028_05/p6_convergence_integrity_summary.json`、`p6_convergence_integrity_summary.csv` | 汇总P6六组（含v1一组）：DE 6/6在220–252代收敛、最佳局部6/6成功、5×20001有限谱和配套SHA审计通过；不等同实验或全局唯一性资格。 |
| `work/02_analysis_code/receiver_roi_integration_20261028_p6_postrun_v1/audit_convergence_runs.py` | 只读后处理审计脚本；读取摘要/continuation/NPZ检查形状、有限值及哈希，不执行科研模型。 |
| `work/04_results_and_datasets/receiver_roi_integration_20261028_p6_v4/run_20261028_05/p6_convergence_integrity_summary.json`、`.csv` | 后处理审计输出；六组完整性通过，云端回收SHA对照144/144。 |

`verify_block_29.py`和上文block_29仍是历史审计记录；本次新增的block_30审计结果是A_D47全谱完成的当前证据。block_31正用同一冻结v4包生成B0，运行状态以云端continuation和PID回读为准。

## 2026-10-28 B0 block_31本地审计

| 文件 | 功能/输入输出 | 执行与验证 |
|---|---|---|
| `work/02_analysis_code/receiver_roi_integration_20261028_accel_v4_postrun_audit/verify_B0_block31.py` | 只读审计B0 continuation登记节点与回收NPZ/JSON的身份、版本、哈希、Gram/reference类型/形状、有限性及partial/额外文件。 | 本地Python+NumPy执行，283/283节点通过；报告`work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_31/block_31_integrity_report.json`。不执行光学模型。 |

| work/02_analysis_code/receiver_roi_integration_20261028_accel_v4_postrun_audit/verify_B0_block32.py | 只读审计B0 block_32累计continuation登记的539个NPZ/JSON节点身份、签名、SHA、数组类型/形状、有限性及partial/额外文件。 | 本机指定Python+NumPy执行，py_compile通过且539/539节点审计通过；报告在对应v4结果
uns/run_20261027_01/block_32/block_32_integrity_report.json。不执行光学模型。源码SHA256 7c560f87e9e75c0e095c9970b0ac3b6bb2c3252ae22b9aae507e0c8789109a65。 |

| `work/02_analysis_code/receiver_roi_integration_20261028_accel_v4_postrun_audit/verify_B0_block32.py` | 本地只读审计B0 block_32登记的539个节点身份、签名、SHA、数组类型/形状、有限性及临时/额外文件。 | 指定Python+NumPy执行，py_compile与539/539节点完整性审计通过；不运行光学模型。结果见v4 `runs/run_20261027_01/block_32/block_32_integrity_report.json`；源码SHA256 `7c560f87e9e75c0e095c9970b0ac3b6bb2c3252ae22b9aae507e0c8789109a65`。 |

| `work/02_analysis_code/receiver_roi_integration_20261028_accel_v4_postrun_audit/verify_full_B0_block33.py` | 本地只读审计B0完整五ROI光谱、holdout及644个节点的身份/SHA/数组合法性和比值闭合。 | 指定Python+NumPy执行，py_compile与全量本地审计通过；不运行光学模型。结果见v4 `runs/run_20261027_01/block_33/block_33_full_B0_integrity_report.json`。 |


## 2026-10-28 8769 参数可编辑版 v4（本地，未发布）

| 文件 | 功能与接口 | 输入/输出、依赖和验证 |
|---|---|---|
| `work/02_analysis_code/optical_spectrum_web_cloud_oap_20261028_v4/settings.py` | 参数默认值、边界、组合安全校验、ROI中心和反演优化选项校验。 | 本版本参数契约；7项单测通过。网格/视场要求匹配原生数据包。 |
| `.../app.py` | 8769 Flask 页面/API：读取默认值、接收前向参数/反演范围与优化选项、串行管理任务。 | 本地 Flask 测试客户端GET通过；未部署。 |
| `.../static/index.html`、`.../static_app.js`、`.../static/app.js` | 可编辑参数、反演候选与预算表单、请求组装及光谱/ROI结果显示。 | HTML/JavaScript静态检查通过；未在已运行网页上验收。 |
| `.../engine.py`、`.../model.py`、`.../geometry.py` | 将可编辑ROI/NA/焦移/面积分/源FWHM/GH阶数/谱节点/ILS及输出采样传给前向任务。 | 静态参数映射测试通过；无GPU或物理计算验证。 |
| `.../remote_run.py`、`.../remote_control.py`、`.../ops.py`、`.../bridge.py`、`.../launch_job.sh` | 云端单任务入口、请求验证、状态及发布操作。 | 未打包、未上传、未在云端运行。 |
| `.../run_inverse_v2.py`、`.../inverse_entry.py` | 反演控制参数传递和七参数近似M0入口。 | 反演设置契约有单测；M0没有证明与所有新前向设置完全一致。 |
| `.../test_parameter_controls.py`、`.../test_contract.py` | 无云端依赖的参数校验/映射契约检查。 | 7项通过；不等于GPU或科学资格。 |
| `.../README_repro.md`、`.../TASK_STATE.md` | 可复现命令、设置清单、锁定项、状态和下一步。 | 本地文档。 |

**版本边界：**`..._20261028_v3/` 未覆盖。v4只完成本地实现；8769的本轮绕过系统代理确认当前进程为v3，不是该版本。

### v4逐文件记录（附SHA）

| 文件 | 用途 | 本地验证状态 | SHA256 |
|---|---|---|---|
| `app.py` | Flask页面与API；生成/反演请求与结果接口。 | 本地版本；部署/云执行状态见任务状态页 | `e1b6d23b6756674da9ab8aa5b803c70fc500d5f40e9f1f0117943f1de571941e` |
| `bridge.py` | 云任务队列、监测与结果SHA回收。 | 本地版本；部署/云执行状态见任务状态页 | `da9d20a96890bf2e1cd9cf67d57a776dd0572cb8790cd5c15cec3daa2b3a15e3` |
| `delivery_audit_v2.py` | 交付审计辅助；非运行时。 | 本地版本；部署/云执行状态见任务状态页 | `ce926cb59665b617c053573a21ad39e105747fbb3f79860d24a01fe9c3c30d3d` |
| `delivery_tools.py` | 交付包辅助；非前向计算。 | 本地版本；部署/云执行状态见任务状态页 | `afe2416ff4047336304aaf7953c2055d6a9bf5b28bef2d629f362e770a5c5d02` |
| `engine.py` | 网页参数映射与前向任务规划。 | 本地版本；部署/云执行状态见任务状态页 | `bc7e15f4c10e19f18f411e13a42f7fa05dc41d320e5574ba2b092cfc2474ad7a` |
| `geometry.py` | 有限源GH节点与权重。 | 本地版本；部署/云执行状态见任务状态页 | `f05e95d912f9c0687e8791f2dce5dcca1390d835916c304bf3f35f6e05a58f13` |
| `inverse_entry.py` | 七参数近似反演入口。 | 本地版本；部署/云执行状态见任务状态页 | `c0aa5ae21a93b0f4cb5e95a6d4a904d4130c22f6ff5a655600f72471abcdb818` |
| `launch_job.sh` | 云端任务运行与进程锁。 | 本地版本；部署/云执行状态见任务状态页 | `eef60fbb92fe321efae35a4049d2b6180778aee7ddba300ee102ed1a6aa35aee` |
| `launch_local.py` | 本地网页启动辅助。 | 本地版本；部署/云执行状态见任务状态页 | `621f7d75bc055c70b7fa4721784c87e5fb24b628a5ea52af89c380b5f8231c9f` |
| `model.py` | OAP空间光场/接收模型适配。 | 本地版本；部署/云执行状态见任务状态页 | `94aa6fcd60c07906f3f476a84bfcaf96c626800db9ad54494a85b9c911ee16e9` |
| `ops.py` | SSH、文件上传及远端控制。 | 本地版本；部署/云执行状态见任务状态页 | `a7d032cf724a0cb5d643c6bd707eee7550e73674d11ce3adf020566fc8e6e67a` |
| `prepare_release.py` | 生成独立v4远端包；本轮未执行。 | 本地版本；部署/云执行状态见任务状态页 | `c5c12d59aa4bebb511a2027c3f8edec02e8d1138cde60bc8bcb123bd04f6be4c` |
| `prepare_ui.py` | 同步网页静态脚本。 | 本地版本；部署/云执行状态见任务状态页 | `c56ffa3f6e00efbb9ab71cb48aa4394e1e43ef182461fc1dafb2bdf9db3a6df6` |
| `remote_control.py` | 远端请求验证及任务控制。 | 本地版本；部署/云执行状态见任务状态页 | `940d3bb7e3f6aef3b0a1961f73da750da803dcb9d26aa97515e92d1aac0feb2e` |
| `remote_run.py` | 远端计算、进度与完成清单。 | 本地版本；部署/云执行状态见任务状态页 | `796ba85508d2e2bbfaa67017c45794549eaa10db331cb73012796dc19b02092b` |
| `results.py` | 结果序列化及NPZ输入校验。 | 本地版本；部署/云执行状态见任务状态页 | `f036acf851440e20246fc171b6c0964da69758c0164f9ad72e3469648010c46c` |
| `run_inverse_v2.py` | 反演预算/seed参数传递。 | 本地版本；部署/云执行状态见任务状态页 | `f47105d6a8acbdea31fa3459b8d9cfd10c63c8f86dfb0ab1a76e3ca2cbd887c6` |
| `seal_handoff.py` | 交接证据辅助。 | 本地版本；部署/云执行状态见任务状态页 | `413f85d9506249f3c057dd24eeda3edcc7a0a6a027636d88dfae9d074308baa2` |
| `settings.py` | 参数范围、默认值及组合校验。 | 本地版本；部署/云执行状态见任务状态页 | `5acf9c76afa9c122383350cbdf73b41cf74df824fed5aa510903995a382116ea` |
| `static_app.js` | 网页交互和表单参数传递。 | 本地版本；部署/云执行状态见任务状态页 | `1e386335048360aa7e880aa5f1fda251e2d746fe8fa7dcc648acb3b695dea7f8` |
| `test_contract.py` | 契约测试兼容入口。 | 本地版本；部署/云执行状态见任务状态页 | `6186d8f42767ec625bb0736396f7fc256c2986d8b763e784e58453f04e98080c` |
| `test_parameter_controls.py` | v4参数校验/映射测试。 | 本地版本；部署/云执行状态见任务状态页 | `a045a421444d4873a85ae436481116b254e11219afedbcb798535cbd427a2cd3` |
| `start.cmd` | 本机网页启动入口。 | 本地版本；部署/云执行状态见任务状态页 | `674f89edba3166e402b51381834e45a745d2f4f710a67177fde96f93616aebb9` |
| `static/index.html` | 网页或复现材料 | 本地版本；部署/云执行状态见任务状态页 | `5080b93d7beb6aacc35316bfb7365ac3b3d8017c3b287288d3568640a2876610` |
| `static/app.js` | 网页或复现材料 | 本地版本；部署/云执行状态见任务状态页 | `1e386335048360aa7e880aa5f1fda251e2d746fe8fa7dcc648acb3b695dea7f8` |
| `README_repro.md` | 网页或复现材料 | 本地版本；部署/云执行状态见任务状态页 | `4be5c94937ac0980840d509832cd1329c53522f06096d1f1f887d2b27f00296f` |
| `TASK_STATE.md` | 网页或复现材料 | 本地版本；部署/云执行状态见任务状态页 | `8e8d87438495c16698e713822451ee8c3bfe3e241af68c4938aa3825909b9596` |
| `local_manifest.json` | 文件大小与SHA256清单 | 本地静态清单，不代表远端一致 | 不自包含哈希 |

## 2026-10-29：B1多光纤连接论文样式示意图

本地Matplotlib说明图，无光学仿真/远程操作。逐文件功能/输入输出/依赖与精确命令详见[复现页](B1_Multifiber_Connection_Figure_20261029.md)。

| 仓库相对路径 | 功能与接口 | 输入→输出 | 版本/验证 |
|---|---|---|---|
| `work/02_analysis_code/b1_multifiber_connection_figure_20261029_v1/draw_connection.py` | `main()`生成初稿；`--allow-overwrite`非默认显式重绘 | 同目录配置→v1 PNG/SVG/manifest | Python3.12.4/Matplotlib3.8.4本地执行；初稿保留不用于报告 |
| `work/02_analysis_code/b1_multifiber_connection_figure_20261029_v1/figure_config.json` | 画布/字体/通道编号与颜色/输出目录 | v1脚本配置 | 已实际读取，无科学参数 |
| `work/02_analysis_code/b1_multifiber_connection_figure_20261029_v2/draw_connection.py` | `main()`生成最终拓扑连接及多行谱带示意；文本边界检查 | 同目录配置→v2 PNG/SVG/manifest | 本地执行和PNG视觉检查通过；非科学L3，非Zemax |
| `work/02_analysis_code/b1_multifiber_connection_figure_20261029_v2/figure_config.json` | 最终图尺寸/300dpi/MSYaHei/五路身份与独立性说明 | v2脚本配置 | 已实际读取；SHA见清单 |

最终结果在`work/04_results_and_datasets/b1_multifiber_connection_figure_20261029_v2/`，含`visual_review.json`。无环境安装/全谱/反演/ILS改动。


## 2026-11-02 协作身份校验 v1

| 仓库相对路径 | 功能与接口 | 输入→输出 | 版本/验证 |
|---|---|---|---|
| `work/06_environment/codex_dual_agent/task_identity.py` | 公用任务身份规则：task_id/request_id/thread_id/report_path 校验、task binding 路由、状态哈希和 contextCompaction 事件判定 | 任务绑定/身份信封→明确异常或已验证路由 | v1；39项离线模拟测试中相关8项通过；未做在线监听资格测试 |
| `work/06_environment/codex_dual_agent/orchestrator.py` | 本地协调器：支持完整项目任务ID，派发前/回执后/缓存与最终验收校验；使用绑定线程并留存拒绝结果 | 任务+授权+绑定→同一请求回执/拒绝记录 | v1；30项既有协调器测试及1项Echelle路由串线模拟通过；无真实模型/RPC新派发 |
| `work/06_environment/codex_dual_agent/native_handoff.py` | 原生桌面接力 prepare-task/collect；准确 request_id、线程和报告路径；与本地状态文件共享任务操作记录 | 精确准备回执+桌面发送结果→已校验执行回执或 invalid_output | v1；静态检查；未使用新 Echelle 科研派发实测 |
| `work/06_environment/codex_dual_agent/mock_tests.py` | 离线协调器测试；旧 P1 与新 Echelle 同时存在时验证新绑定路由及旧回执拒收 | FakeRPC 固定夹具→31项用例结果 | v1；31/31通过 |
| `work/06_environment/codex_dual_agent/task_identity_tests.py` | 身份格式、字段错配、路径穿越、contextCompaction 线程范围和新旧答案模拟 | 纯内存及文件哈希样例→8项结果 | v1；8/8通过 |
| `work/06_environment/codex_dual_agent/task_identity_acceptance.py` | 运行两套离线用例并保存机器可读回执/控制台记录 | 两测试模块→`evidence/task_identity_fix_20261102_v1/` | v1；39/39通过，无网络/RPC/科学计算 |

## 2026-11-02 多光纤Echelle P2：Huygens源积分与收敛检查

任务：`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。各版本使用本机现有POP_V2 Python/OpticStudio 2024 R1；无GPU、SSH、依赖安装或网页修改。结果/模型分别存于同名04/01目录。

| 文件 | 功能/接口 | 输入→输出 | 版本/验证 |
|---|---|---|---|
| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v60/run_full_core_huygens_400nm.py` | 冻结v57模型上五路×37等面积芯节点原生Huygens，保存NPZ/CFG/TXT，绝对坐标下非相干加权，固定9 μm像元中点面积积分及400 nm局部LSF | v43源节点/面积权重、v53几何门、v55瞳门、v57场偏移、v59轴审计→v60模型、185个原生PSF和初步五路像元响应 | 185/185完成、errors=0；线宽仍为单波长预估、待多项收敛；manifest仅Tee日志时序不符，185个NPZ一致 |
| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v61/audit_pixel_integration_convergence.py` | 读取v60数组并比较9 μm像元积分步长 | v60结果→v61审计 | 失败版本保留；仓库ROOT路径少一级，在数据读取前退出；无光学程序启动 |
| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v62/audit_pixel_integration_convergence.py` | 修正路径后导入保留的v61函数；SHA核验185个NPZ并比较0.5/0.25 μm子像元中点积分 | v60原生数组与manifest→v62两种像元响应/差值JSON | L2局部门：五路全部通过该积分步长的FWHM/功率变化限；不是PSF图采样资格 |
| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v63/run_full_core_huygens_400nm.py` | 校验固定v60引擎哈希，PUPIL_SAMPLE由128改256，其余固定；原生重算五路×37点 | 同v60物理输入/模型→v63模型、185个256²瞳Huygens及像元积分结果 | 185/185、errors=0、manifest自检通过；128→256五路FWHM变化和原始积分功率变化均在既定门槛内；像面/窗口/节点/波长仍待收敛 |
| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v64/pilot_huygens_image_grid_window.py` | 从v63每路选择边缘占比最大的源节点，固定256²瞳，对512²像面/0.25与0.5 μm步长分别跑原生Huygens | v63固定模型/185点报告→五路各两个PSF/CFG/TXT和独立模型 | 10/10完成、errors=0、关闭应用；只做五个最差边缘源点小试，不是全芯收敛 |
| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v65/audit_image_grid_window_pilot.py` | 校验v63/v64输入manifest并对齐同窗像面网格和扩大窗中心区域 | v63/64原生数组→10条逐设置比较 | 595个输入文件SHA匹配；报告每场点强度积分/变化。两种设置行重复一次，保留原输出由v66去重 |
| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v66/deduplicate_image_grid_pilot_audit.py` | 检验v65两种设置产生的重复行完全一致，归并为五个唯一fiber/node | v65审计JSON→唯一五场点总结 | 5/5重复对完全相同；扩大窗口新增捕获强度0.3896%–0.3963%，五点均低于1%门槛；非全芯像质资格 |
| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v67/run_91node_core_huygens_400nm.py` | 91等面积源点/纤芯，原生Huygens与固定像元积分，400 nm/56级 | v57固定模型与上游几何/瞳/场偏移门→v67模型及PSF | 预检通过；因错误Python解释器缺pythonnet，在OpticStudio连接前退出；失败输出保留 |
| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v68/run_91node_core_huygens_400nm.py` | v67失败后的独立复现版本，仅改版本标识/输出命名，以POP_V2解释器运行 | 同一冻结输入与91节点设定→455个原生Huygens场点、像元响应及LSF | 455/455完成、errors=0、数组有限、OpticStudio自有应用关闭；仅400 nm/56级，须由更密度/波长验证 |
| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v69/audit_source_quadrature_37_vs_91.py` | 只读比较v63/v68保存的37/91节点光场与像元积分；无OpticStudio连接 | 两版本原生数组/报告→五路像元图、功率、质心及投影FWHM差 | 已执行并保留；摘要节点标签误记v60，输入实际为v63；由v70更正版本接续，不作为最终审计 |
| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v70/audit_source_quadrature_37_vs_91.py` | 校验v63/v68源清单、全部Huygens数组、共同设置及固定探测器坐标；比较源积分设置敏感性 | v63/v68完整芯Huygens和像元积分NPZ→JSON/CSV/manifest | L1只读审计通过，五路完整；37/91点集非嵌套，故不构成严格源积分收敛或全带资格 |
| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v71/run_181node_core_huygens_400nm.py` | 使用同一固定Zemax处方和nc.disk(n)规则，五路完整400 μm芯、181节点/纤芯原生Huygens及固定像元积分 | v43源点物理包、v53几何门、v55瞳门、v57场/模型、v59轴审计、v63身份→v71模型、905场点与五路像元响应 | 本次记录时3/905、errors=0、OpticStudio仍运行；完成后须核完整清单/场数，不是全带资格 |

| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v75/audit_and_rebuild.py` | 只读审计v71/v72完整芯PSF、输入哈希和像元响应；复用保存的v72模型做400 nm/m56主光线色散步长校验，离线重建五路像元LSF与manifest | v71/v72结果、恢复账本、v68色散/91节点锚点、v53探测器面索引→独立v75报告/continuation/manifest | 905/905、errors=0；3800条清单记录哈希/大小匹配，905个唯一PSF阵列有效；LSF局部锚点门槛通过。仅400 nm/m56，非嵌套源点不证明严格积分收敛或全带资格 |

复现说明：各代码目录内`REPRODUCTION.md`。v60和v63均保持非归一化、每节点真实绝对探测器坐标、非相干源点强度相加。v60初始manifest在Tee最后追加日志之前生成，唯一差异为日志SHA；v63控制台日志置于结果目录外，清单共563项并经当前哈希核验缺失0/不符0。详细数值与资格边界见`wiki/04_Experiments/Multifiber_Echelle_Zemax_20261101.md`及`wiki/01_Projects/Multifiber_Echelle_Zemax_TASK_STATE.md`。


## 2026-11-02 多光纤 Echelle Python 独立处方复核 v5

| 仓库相对路径 | 功能与接口 | 输入→输出 | 版本/验证 |
|---|---|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v5/audit_prescription.py` | 解析 UTF-16 ZMX 面块、按 intrinsic XYZ 重建坐标断点与面姿态；用解析处方求交、镜面反射、反射光栅和 Snell 折射 | v20/v57/v71 固定 ZMX、v20 位姿/逐面光线表、v57 detector chief-ray 报告、玻璃 Sellmeier 系数→`prescription_audit.json` | v5；v20 12面位姿误差≤6.36e-13 mm；五条中心光线逐面误差≤2.16e-12 mm、方向≤3.33e-15 rad；v57五路终端坐标误差≤1.54e-12 mm；非完整源面起始/非PSF/非全带验证 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v5/REPRODUCTION.md` | 记录现有POP_V2环境、执行命令、输入输出和验证范围 | audit_prescription.py→v5 JSON | 与实际执行一致；未安装依赖、未调用ZOS-API |

结果与失败记录：`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v5/`。保留初始direction-frame误读的失败结果；不作为验收证据。


## 2026-11-02 多光纤 Echelle Python 独立处方复核 v6

| 仓库相对路径 | 功能与接口 | 输入→输出 | 版本/验证 |
|---|---|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v6/trace_source_to_detector.py` | 从实际纤芯面/NA源分布出发，解析固定ZMX曲面和位姿，追迹90条原生源样本及375条中心/边缘/锥边界射线 | v41处方、表与材料，v43配置/源包→源到探测器逐面坐标、首损失对照JSON | v6；源构造逐项匹配，最大交点差9.14e-12 mm；P2锥边界55条碰撞候选；不含衍射/LSF |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v6/fullband_order_branch_scan.py` | 对m=37…111所有舍入级次的波段低/中/高样本与74个级次交接两侧作五路主光线几何扫描 | 固定v41处方/材料/79 lines/mm→探测器局部坐标、提前碰撞类别、JSON | v6；1865条皆算到探测器平面且坐标在8192²内，但仅1221条无预测提前碰撞；有限轴向采样，不是全芯/连续全带证明 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v6/REPRODUCTION.md` | 记录命令、环境、输入输出和验证边界 | 两脚本→v6结果目录 | Python3.11.15/NumPy2.4.4/SciPy1.17.1；无新依赖；不运行OpticStudio |

报告/证据：`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v6/validation_report.md`、`manifest.json`；覆盖与FWHM当前均为INCONCLUSIVE，遮挡待核实。


## 2026-11-03 多光纤 Echelle Python 独立衍射原型 v7

| 仓库相对路径 | 功能与接口 | 输入→输出 | 版本/验证 |
|---|---|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_pupil_fft_fullwindow.py` | 固定v57、纤路1/节点21、400 nm/56级；对实际出口瞳做512²复场插值、2048² FFT、9µm像元子像素积分；输出零/实际OPD与9–101像元窗口序列，并在21²窗口和16k样点direct-RS交叉比较 | v57冻结处方、已有源点/波前瞳构造→完整FFT强度/复场NPZ与窗口/PSF JSON | 静态编译通过；单点计算完成。实际OPD 101²窗口捕获99.9725%栅格Parseval功率，边缘环0.00587%；局部色散FWHM≈0.0022045nm，但FFT/direct-RS像素图RMS差0.1874%，仅局部原型，不代表完整芯或全带验收 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_pupil_fft_fullwindow.md` | 固化运行命令、环境、参数、哈希、局部指标与验证边界 | fullwindow脚本和v57输入→v7结果目录 | 实际执行留档；不安装依赖、不调用ZOS-API |

结果/阶段哈希：`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/CHECKPOINT_v57_pupil_fft_fullwindow_20261103.md`；当前仅零/实际OPD单个芯节点，完整芯与全带仍未验证。


| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_calibration_0p25nm_holdout_0p125.py` | 对固定v57五路各工作级次中心线，在每个连续有效面阵支路上以0.25nm直追点做PCHIP x(λ),y(λ)，对0.125nm中点独立直追并拆分色散/跨色散误差 | v57处方、v53面表、v60源表及v7 0.25nm几何结果→17,508个中点/375分支JSON | L1执行通过；几何插值留出max等效波长残差5.00e-5nm；非有限芯LSF或全带资格 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_psf_fft_convergence_400nm.py` | 每个芯面源点分别构造v57出口瞳标量场，FFT传播、固定全局像元窗积分和非相干强度累加；参数N=37/91/181、fiber、亚像元间距 | v57模型、v60 37点/派生等面积芯节点→源点图、Parseval捕获、像元LSF/FWHM | 静态编译通过；PID 24300正在运行f1/400nm/m56、37点；未验证 |

结果/哈希/状态：`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/CHECKPOINT_v57_fixed_calibration_0p25nm_20261103.md`。

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_psf_fft_convergence_400nm_v2_checkpointed.py` | 每个v57纤芯面源点分别计算标量出口瞳PSF，映射到固定全局8192×8192探测器像素并非相干叠加；支持N=37/91/181和可配置NA/像元采样，逐节点checkpoint | v57/v53冻结处方与v60源点→全芯像素图、捕获功率与9µm LSF | 静态编译通过；f1/400nm/m56、37节点、32×64瞳、0.5µm像元子采样已执行；仅局部原型，空间/瞳/像元和全带尚未收敛 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_fullcore_psf_fft_400nm.md` | 记录命令、环境、输入哈希、参数、结果哈希及验证边界 | checkpointed full-core runner→v7结果/逐节点清单 | L1运行成功；L2仅局部窗收敛；L3未建立 |

附加资源失败记录：`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/CHECKPOINT_fullcore_400nm_f1m56_pupil128_20261103.md`。

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_psf_fft_convergence_400nm_v3_isolated.py` | v57独立芯点出口瞳FFT、固定像元映射与全芯强度非相干积分；每组参数写入独立子目录，避免subpixel checkpoint碰撞 | 固定v57/v53与v60源点，N/fiber/subpixel/瞳采样→逐点NPZ、聚合JSON/NPZ、窗口LSF | 静态编译及f1/400nm/m56/37点/sub1.0µm运行通过；仅局部参数敏感度，未完成全带资格；SHA `A913E10DFDE2735F64FC94C131B1271FF67A1D9C6D70CC6B4AF5DD91F675DA2B` |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_finite_core_handoff_screen_v1.py` | 有限芯全带交接几何筛查失败版本；错误地重复减去source offsets，将37节点折回纤芯中心 | v57、v60源节点、候选调度→保留的失败JSON | 编译/执行完成但输入位置逻辑错误；结果无效，勿用于覆盖结论；SHA `F363C983780FEABEA437BAD51EFF9448111E18E1C3B230EE25F03F12ACE97EA7` |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_finite_core_handoff_screen_v2_absolute_nodes.py` | 纠正绝对源点坐标后扫描全带order交接与50个最差面阵余量样点；交接侧取5个芯点，低余量样点用37点 | 固定v57、v60 source table、候选调度→37,830条chief ray及几何并集JSON | L1完成；单order芯点接收率0.432–0.730、候选order±1几何并集50/50全点；未建模NA/效率/实体，不是L3；SHA `D349821008F61CD45CC01F77882A7459C4993E8B4A5627EE68B2E487804B0EB4` |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_psf_fft_convergence_band_v5_shortpaths.py` | 参数化指定波长/级次的完整芯独立PSF、像元积分与非相干LSF；短路径隔离运行目录防止Windows路径超限 | 固定v57/v53/v60，N/fiber/λ/order/subpixel/pupil grid→逐点NPZ及固定51² LSF | L1编译通过；f5/365.5nm/m60，N37/32×64/0.5µm、51²运行完成但捕获95.45%且窗未收敛；仅候选局部LSF；SHA `1A29FE947E73E9567A2906BFD56CD4B85AB2BF1612886E807D077BC81F45205B` |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_psf_fft_convergence_band_v6_window101.py` | 对指定λ/order扩大完整芯FFT固定全局像元窗至101²；分窗统计捕获功率和色散LSF | v57/v53/v60，N/fiber/λ/order/window/subpixel/pupil→宽窗像元图和FWHM序列 | 失败配置检查：脚本PATCH仍为51，61–101窗口切片越界，输出保留但无效；SHA `018E2C63201F6D4CD47D1D410D7B0869B009178F6C97780DF4FFECF4E7C12881` |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_psf_fft_convergence_band_v7_patch101.py` | 指定λ/order的N37整芯独立PSF/像元积分，真实101²全局数组并计算9–101²嵌套窗 | v57/v53/v60与命令行参数→源点PSF数组、Parseval捕获与色散LSF | f5/365.5nm/m60，PID20852 BelowNormal，阶段检查6/37；进行中；SHA `A223E23C06F50B04DE569688C4DDFF5718FABB35286B5C6A6594012F9314390A` |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_detector_active_mask_postprocess_v3.py` | 对保存的v57 full-core像元图按全局8192²像元有效索引做mask、未归一提取与窗口收敛，含边界索引断言 | 全芯51²未掩膜聚合图、v57 detector坐标→有效像元数/功率/LSF JSON和NPZ | f5/365.5nm/m60边缘点执行通过；索引边界L1通过；局部active-mask L2，非全带资格；SHA待记录 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_active_masked_continuation_v2.py` | 复用已哈希的28个原始节点图、计算缺失9节点后施加active mask，生成101²窗口全芯局部LSF | f5/365.5nm/m60 N37原始节点图及v57→mask像元、窗口功率、FWHM | v57局部active-array运行完成；51→101窗口FWHM稳定，但总功率捕获约44.9%；L2仅局部，不是全带判定；SHA `B0C679009175E9443E3DF2435E25EDEFA39A10152530E724188AF1921047A7AB` |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_active_masked_band_v1.py` | 为指定fiber/λ/order从37个v60芯节点独立生成含8192² active mask的标量FFT PSF/LSF | v57/v53/v60和命令行fiber/λ/order/采样→每节点masked/unmasked图与窗口LSF | f5/365.5nm/m61，PID22728，检查点10/37；执行中；SHA待写入 |


## 2026-11-03 v57 fiber-center full-array and three-order extraction audit

| 仓库相对路径 | 功能与接口 | 输入→输出 | 版本/验证 |
|---|---|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_m60_N37_local_vs_fullactive_pernode_audit_v3.py` | 同一37源点逐节点核算m60局部101² active窗功率与完整8192²阵列交集；显式区分绝对功率、Parseval比例和顶层chief坐标的µm单位 | v57 m60局部masked map + FFT4096 full-array per-source结果→逐源CSV/集合包含验证JSON | 实际执行通过；37/37局部≤整阵列。汇总输入单位错名曾在v2保留，v3才为有效报告 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_f5_m60m61m62_center_map_fixed_extract_v1.py` | 三阶PCHIP固定提取初稿 | m60–62 N37像元图→三阶LSF JSON | 失败版本保留：把9µm面积积分像元按0.00025nm点直方导致虚假窄FWHM；不得引用 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_f5_m60m61m62_center_map_fixed_extract_v2.py` | 物理芯中心校准；每阶0.25nm PCHIP+0.0625nm直接留点；对m60–62的N37二维像元图用固定±450µm跨色散窗、原生9µm等效谱样本并作三阶条件性合成 | v57 wavefront/chief model、v60源表、m60–62像元NPZ→每阶/三阶LSF和提取JSON | 实际执行；本地等权合成FWHM 0.024997nm，归一形状平均0.022147nm；仅原型，N37/32×64瞳未收敛、无实际级次效率 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_f5_m60m61m62_fullactive_pernode_audit_v1.py` | 对m60–62完整阵列和局部101²功率逐源比较，并核验输入hash和功率子集关系 | 三阶局部masked NPZ/JSON与全阵列FFT4096结果→111节点明细CSV/汇总JSON | 实际执行通过；111/111节点满足局部窗功率≤全阵列功率；非全带科学资格 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_center_array_three_order_extraction_20261103.md` | 环境、命令、输入SHA、单位修正、提取规则和验证限制 | 上述审计/提取代码及v57输入→可复现v7结果 | Python3.12.4/NumPy1.26.4/SciPy1.13.1；无安装新依赖、不调用OpticStudio |

结果检查点：`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/CHECKPOINT_v57_center_array_and_three_order_extraction_20261103.md`；同源功率审计：`.../v7_three_order_array_audit_v1/`。m62 64×64瞳对照已完成（PID17188）：FWHM相对32×64增加64.3%。128×64与256×64对照均已完成；256序列Parseval增至0.519215、101²窗捕获95.02%、FWHM 0.069471nm，NR128→256变化明显，瞳积分及窗口均未收敛。

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_center_tilted_RS_fixed_pixels_v1.py` | v57物理纤芯中心；拟合映射/OPD/J；在实际倾斜探测器面分块RS并对固定9µm像元做子像元面积积分、8192² active mask与固定色散投影LSF | v57 ZMX解析/`wavefront_huygens_pilot.py`/v60 source table→局部二维像元图及留出残差/FWHM JSON、NPZ | 语法与静态编译已过，数值运行待启动；不能外推为全芯或全带结果 |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_center_tilted_RS_fixed_pixels_v1.py` | 真实倾斜探测器RS/像元面积积分首版 | v57物理纤芯中心及拟合瞳→像映射→失败日志 | 失败保留：meshgrid未展平导致输出点坐标构造异常，无科学结果 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_center_tilted_RS_fixed_pixels_v2.py` | 首版的坐标展平修复 | v57中心点和图像patch→本地JSON/NPZ | 失败保留：哈希函数把bytes错误传入Path；计算未持久化 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_center_tilted_RS_fixed_pixels_v3.py` | v57物理芯中心、64×128拟合映射/OPD/J、实际倾斜sensor的分块RS及9µm像元3×3面积积分、active mask | v57模型与v60源表→二维像元图、投影LSF及holdout误差 | 已运行3/21/51/101窗；峰漂移和边缘能量未收敛，仅方法诊断，不可作FWHM结论 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_center_tilted_RS_fixed_pixels_v4.py` | 固定128×64 ray拟合数据，独立加密实际倾斜面GL传播采样 | 同v57中心点→可比像元图/峰稳定性 | 静态编译已过；128×512传播、21²输出运行中，待结果 |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_tilted_RS_phase_sampling_audit_v1.py` | 对v57拟合OPD/真实倾斜探测面12个位置计算径向/方位局部相位增量与必要Nyquist采样下界 | v57 m61/f5/365.5nm模型、v60 source table、128×64光线拟合→相位采样审计JSON | 72个位置/网格记录已运行；必要条件诊断，不等于收敛 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/tilted_detector_airy_control_v6.py` | 理想圆瞳的源面obliquity RS、倾斜像面9µm像元3×3面积积分，与单位功率投影Airy比较 | 理想均匀固角辐亮度圆瞳→二维像素图/总接收功率/LSF FWHM | 64×128到128×256通过局部数值交叉控制；仅验证算法控制，不代表v57系统 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_center_pixel_phase_convergence_v2.py` | 实际v57/f5中心/m61/365.5nm的固定9µm像素，3×3子点，源面RS与多级倾斜面瞳积分 | v57 source table、拟合OPD/映射/J→单像元功率及逐子点强度 | 已执行256×1024至1024×4096；像元积分强烈未收敛，不含FWHM结论 |


| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_handoff_midpoint_and_top50_fine_recheck_v1.py` | v57固定处方对保存的739个交接括区端点/中点直接追迹并对状态边界二分9轮；对Top50边缘余量候选在分支区间内0.025nm局部加密 | v57任务绑定/候选调度/已有trace函数→handoff midpoint JSON、Top50细扫及summary | 静态编译和执行完成；只限chief-ray几何，未证明连续全波段覆盖；SHA `358DD4B8169C416D9E8C5F862040E099A2DD9360A572B68BB25E570BCCC6A3FA` |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_all_order_handoff_coverage_recheck_v1.py` | 在所有handoff左右/中点、200–220nm 0.125nm网格及Top50余量λ处直追m37–111全部候选阶 | 固定v57、source node21、候选表→每fiber/λ每order detector/active-array margin JSON | 静态编译和执行完成；几何any-order screen，不含有限芯/NA/效率/实体；SHA `B0B19AC213B4516368DAC6ED0D9EB905FD7814932FE01655B80C9741F5E94874` |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_schedule_coverage_postprocess_v1.py` | 将全阶直接追迹限定为既有branch-segment candidate schedule orders，逐λ报告几何覆盖与margin | schedule JSON+all-order raw JSON→候选阶几何coverage摘要 | 执行通过；仅条件性几何筛选，无物理效率；SHA `3518C246CD6D075EA0FA8758A978C178EBD5DA6C9D0695D0A13B4E07B502C119` |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_pixel_area_patch_v1.py` | 复制direct RS传播函数并尝试固定全局sensor 3×3像元局部面积积分 | v57/line profile anchors→像元patch | 失败保留：遗漏Camera OAP曲率赋值，NameError；无科学输出；SHA `93CFBEA2326E7C703AF500AE17066F71CE7A82B75427A82F9BC3EE8109F839E5` |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_pixel_area_patch_v2.py` | 固定sensor坐标3×3像元patch，实际倾斜面RS，以3×3/5×5子像元中点面积求积比较节点功率图 | v57节点1/19、512×4096瞳、保存RS line peak→局部像素积分NPZ/JSON | node1完成、node19计算中；局部诊断，非±450µm提取或整芯LSF；SHA `B0871200A59EBAE1919DB80CA2E80664675BFC67DE7AFC9042BDB8F1F89B4F13` |

阶段结果与复现说明：`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/CHECKPOINT_v57_handoff_allorder_pixelarea_20261103.md`；`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_handoff_allorder_pixelarea_20261103.md`。

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_core_na_handoff_edge_screen_v1.py` | Traces finite source nodes and sampled NA directions at handoff, band-edge, and low-margin conditions; checkpoints groups and reports active-array margin/modeled aperture losses. | Inputs: frozen v57 trace code, v60 source nodes, candidate schedule and prior all-order geometry. | Writes checkpoint and final group/union summaries under matching `work/04_results_and_datasets/.../v57_core_na_handoff_edge_screen_v1/`. | Python, NumPy, project trace code. | v1; running BelowNormal, static compile passed; science pending. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_line_dispersion_bin_subpixel_diagnostic_v1.py` | Estimates 1D pixel-bin sensitivity from saved detector-line samples using linear interpolation. | Saved node1/node19 9 µm direct RS line profiles. | Writes diagnostic `summary.json`. | NumPy. | v1; executed; diagnostic only, not 2D pixel integration or fixed extraction. |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_core_na_direction_boundary_screen_v1.py` | Directly traces exact NA disk center and rho=1 boundary directions at handoff, band-edge, and low-margin samples; reports finite-direction active-array/aperture screening and candidate-order union. | v57 trace code, v60 source nodes, saved candidate schedule and handoff probes. | Checkpoint and raw/summary JSON under matching `work/04_results_and_datasets/.../v57_core_na_direction_boundary_screen_v1/`. | Python, NumPy, project trace code. | v1; py_compile passed; not run yet; finite boundary diagnostic only. |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullband_core_na_candidate_grid_v1.py` | Screens all five fibers on a 2 nm 200–600 nm grid, all candidate schedule orders, complete 37-node source stencil, and 16 equal-solid-angle NA directions; stores per-node masks/margins and candidate-order union. | Saved branch-segment schedule, v60 source nodes, v57 ray model. | Appended `order_samples.jsonl`, atomically replaced checkpoint, and summary/coverage JSON under matching `work/04_results_and_datasets/.../v57_fullband_core_na_candidate_grid_v1/`. | Python, NumPy, project trace code. | v1; syntax compilation passed; not run; finite 2nm geometry screen only. |


| work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v2.py | F5/365.5nm/m61单支路37芯点非相干直RS诊断：实际倾斜面9µm像元Gauss面积积分，独立波长PCHIP定位和固定ROI投影分箱提取 | v57固定ZMX、v60 37芯节点、v7波前/光线代码→逐节点像元图、固定投影profile、断点JSON | 静态编译通过；运行中/低采样烟测；不代表FWHM达标、全带或验收；SHA B0E2FCF8C36094E73C1536122786B63C45A4F66FDE16C86B6FC32BCA3615A1E6；复现见REPRODUCTION_v57_fullcore_direct_tilted_RS_extract_v2.md |

| work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v1.py | 第一版2D像元积分直RS管线；保留失败 | v57/v60 37节点→交点插值异常 | 失败版本，错误右半高插值索引，不得使用；failure_manifest保留于结果目录 |
| work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v3.py | F5/365.5nm/m61全芯节点非相干倾斜面直RS、9µm像元面积积分及固定投影bin提取 | v57模型/v60芯节点→每节点2D像元图、提取profile与checkpoint | 静态编译通过；运行PID19044，16×32瞳/15×15 ROI/sub3；0.125nm校准排除目标波长；结果待收敛；SHA 71A1D3C228B9D9D76B03CF4E4D8067A30CE49548187554D2B375B2F7BB287398；复现见REPRODUCTION_v57_fullcore_direct_tilted_RS_extract_v3.md |

| work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v4.py | v57 F5/365.5nm/m61 37芯节点直接倾斜面RS，NR32×64瞳积分、31×31面阵ROI、3×3像元面积积分和固定投影bin提取；逐节点断点 | v57/v60/v7 ray model→节点像元图、聚合profile、边缘功率比例 | 静态编译通过；PID5732 BelowNormal运行；目标标定波长留出；SHA C52F330D5FFE80AB326E34431C8F676C8AF4B158DBEB80EDDCCF667BB5AEABB8；结果待数值检查/收敛；复现见REPRODUCTION_v57_fullcore_direct_tilted_RS_extract_v4.md |

| work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v5.py | v4固定输入下扩大ROI至51×51，比较像元边缘功率与LSF窗收敛；其余模型/积分一致 | v57 F5/m61/365.5、37源点、NR32×64、sub3→51²图与profile | 静态编译通过；准备启动；SHA 2E401D8AC18CD61ACC01EA7FA98DEFA56ADBB44CDDA1EE763DABB8A078C67610；候选extractor，不是验收结论；复现见REPRODUCTION_v57_fullcore_direct_tilted_RS_extract_v5.md |

| work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/aggregate_v57_fullband_candidate_union_v2.py | 独立重算全带201点×5路候选order schedule，检查2239分支JSONL完整性、分支接受率及同源点跨候选级次16方向mask并集；不推断并集margin | schedule + order_samples.jsonl→逐branch/λ coverage JSON和摘要 | 静态编译/执行通过；2239/2239 rows、1005/1005路-波长组；union有限采样最低1.0、0 gap，最低单branch 0.5；仅几何候选并集；SHA FC0EF36D0EFE59FB211D12E102EDC99C42C2535CAC5F02BCDFC1814AD480D3B4 |

| work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6.py | v5固定模型下扩大101×101 ROI以检查窗截断；37芯点非相干直RS及9µm 3×3像元面积积分/固定投影提取 | v57 F5/m61/365.5→逐节点像元图/固定profile/边缘能量与checkpoint | 静态编译通过；PID23808 BelowNormal运行；SHA 0A42837A4FE82740685D4C63A7A4951CDF3D9CC5B539358C78B2F3D152095440；仅窗口敏感度，不是验收；复现见REPRODUCTION_v57_fullcore_direct_tilted_RS_extract_v6.md |

| work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v1.py | 2D像元面积直RS提取首次实现 | v57 F5/m61→首节点运行诊断 | 失败/无效：右侧交点插值索引错误，日志和manifest保留；复现见REPRODUCTION_v57_fullcore_direct_tilted_RS_extract_v1.md |
| work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/aggregate_v57_fullband_candidate_union_v1.py | 全带候选order几何union第一次独立聚合 | schedule+JSONL快照→branch/union有限NA接受率 | 执行成功但仅PARTIAL_SNAPSHOT且全局margin字段含义不当；已由v2修正/全量复核；复现见REPRODUCTION_aggregate_v57_fullband_candidate_union_v1.md |


| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v77_serial/run_181node_core_huygens_400nm.py` | v77串行吞吐微基准执行器；仅400 nm/order56五路中心场；5点Huygens及像元/局部色散后处理 | 固定v57 ZMX、已锁定配置/源点→continuation、CFG/TXT/NPZ及pixel/LSF数据 | 实际5/5完成；errors=0；仅局部L1/吞吐测量，无全芯或全带资格；复现说明`REPRODUCTION.md`及`REPRODUCTION_FINAL_ADDENDUM.md` |
| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v77_parallel_a/run_181node_core_huygens_400nm.py` | 独立OpticStudio实例A吞吐微基准，隔离模型副本和输出目录 | 固定v57 ZMX和独立A配置→A continuation/PSF及局部后处理 | 实际5/5完成；与B可同时运行；不能单独证明并行加速；见同目录REPRODUCTION附记 |
| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v77_parallel_b/run_181node_core_huygens_400nm.py` | 独立OpticStudio实例B吞吐微基准，隔离模型副本和输出目录 | 固定v57 ZMX和独立B配置→B continuation/PSF及局部后处理 | 实际5/5完成；输出与A逐点哈希一致；不能单独证明并行加速；见同目录REPRODUCTION附记 |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6.py`（参数阶段p101） | 固定v57 F5/365.5nm/m61、37芯源点非相干合成、实际倾斜面直RS、9µm像元sub3面积积分及固定投影bin提取；101²窗敏感性 | v57/ZMX、v60源点与校准波长→逐节点像元图/profile/checkpoint | 完成37/37，SHA `0A42837A4FE82740685D4C63A7A4951CDF3D9CC5B539358C78B2F3D152095440`；边缘功率3.8968%、半高接近边界，提取窗未收敛，不是有效FWHM；见 `REPRODUCTION_v57_fullcore_direct_tilted_RS_extract_v6_p101_checkpoint.md` |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_fullcore_roi_overlap_v1.py` | 对v6 p101/p201固定全局像元中心做37源点重叠ROI逐像素比较、核对校准/网格元数据与扩窗功率变化 | p101/p201 checkpoint →逐点像素误差和新增面积积分占比 | 实际运行通过；37/37 common pixels exact；p101/p201平均捕获比25.2032%；SHA `F48EF8639306470492F2BE381FFFADBE67C333563F7567C081F4E49D73B8CE78`；结果不构成完整PSF窗口/分辨率验收；复现见 `REPRODUCTION_audit_v57_fullcore_roi_overlap_v1.md` |


| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_fullcore_chunk_consistency_v1.py` | 重算既存node_01地图26固定像素，比较RS query chunk 16/32/64一致性及局部吞吐 | v6 node_01.npz + v57 source table/wavefront model → chunk差值/耗时 | L1语法与运行通过；最大相对差2.05e−16；仅子集诊断，未做全图提速认证；复现说明同目录REPRODUCTION_audit_v57_fullcore_chunk_consistency_v1.md |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_roi_profile_projection_v1.py` | 只读核对p101/p201共同像素，并固定色散列、扫描cross-dispersion积分条带 | p101/p201像元图/传感器索引/色散方向 → 条带功率与剖面诊断 | L1运行通过；中心101² bitwise相同；窗口结果被裁切，不是仪器FWHM；复现说明同目录REPRODUCTION_audit_v57_roi_profile_projection_v1.md |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_angular_refine_v1.py` | v57 NA0.00625候选级次在手递交接两侧、端点/低余量的有限芯与rho×phi几何直接复核 | frozen candidate schedule + v60 37源节点表 + ray model → 分支/相邻阶次的有限方向接受状态 | 运行中PID26332，BelowNormal；采样非连续NA证明；需加交接中点/局部细化；复现说明同目录REPRODUCTION_v57_primary_na_handoff_angular_refine_v1.md |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/aggregate_v57_stress_na_loss_v1.py` | 汇总既存NA压力场景105个gap记录的接收率和首损位置 | v2 gap audit JSON → 按NA/屏幕分层的summary | L1通过；仅既存有限几何screen，不是主NA或实体遮挡结论；复现同目录REPRODUCTION_aggregate_v57_stress_na_loss_v1.md |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_midpoints_angular_refine_v2.py` | 对739个0.25nm交接区中点以0.125nm间隔加密主NA方向网格；方位/边界角度嵌套、径向独立等面积分层 | frozen handoff brackets/source nodes/ray model → 256内部方向+64 rho=1方向候选order ray states | 运行中PID13100，BelowNormal；有限NA/λ点筛查，无连续边界保证；复现同目录REPRODUCTION_v57_primary_na_handoff_midpoints_angular_refine_v2.md |


## 2026-11-03 v57 direct-RS GPU backend migration v1

| 仓库相对路径 | 功能与接口 | 输入→输出 | 版本/验证 |
|---|---|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_direct_rs_backend_v1.py` | 对原v6直接RS求和式提供NumPy float64/complex128参考路径和CuPy float64/complex128后端；按相同query tile计算obliquity、相位、复场及强度 | 固定像面查询点、瞳面点/法线/振幅/OPD及波长→像元强度 | L1仅内存静态编译通过；CPU/GPU语义闭合、数值误差、显存/吞吐均待远端复验；未提交GPU生产任务 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v7_backend.py` | 从v6隔离派生，保留波前拟合、完整芯节点权重、几何、固定校准/提取和像元面积积分，仅增加CPU/GPU kernel dispatch、单节点语义烟测及独立结果目录 | 固定v57、v60 37节点表与wavefront model→独立CPU/GPU结果/checkpoint | 回退新增dispatch/隔离控制后与冻结v6源码完全一致；静态编译通过；GPU尚未运行，不能视为科学验证 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_fullcore_direct_tilted_RS_extract_v7_backend.md` | 记录远端只读门禁、CPU/GPU语义闭合命令、精度门槛和隔离目录 | v7 backend runner→v57_gpu_migration_v1 | 主机TCP/22超时，GPU/驱动/持久盘/计费状态未知；生产阻止条件清楚列出 |

输入哈希与环境探针：`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/`。本版本无模拟输出，未触碰现有PID27076/26332/13100。

| work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3.py | 从v1端点/边缘/低余量及v2中点结果选择关键组；保留v1/v2角度与等面积径向父点，插入径向/方位子点和独立方向留点，记录父子状态及探测器margin差 | candidate schedule + v60 source nodes + v1/v2 JSONL + ray model → 局部父子角度网格/交点几何记录 | L1语法及采样集包含/面积权重检查通过；尚未执行仿真（v1/v2仍在运行），无连续角度界；复现说明 `REPRODUCTION_v57_primary_na_local_nested_v3.md`；SHA `1118A41E89231CA107726541A32BDF332CD5AFACFB8945E3F97AF90B6309925D` |

| work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_margin_units_v1.py | 从持久化detector_xy_mm重算活动面阵margin_mm与margin_px，按固定输入byte-prefix独立重聚合v1/v2/v3覆盖与父子采样 | v1/v2/v3 JSONL + sampling_points.json → corrected group JSONL和单位审计summary | 执行通过；v1=607组、v2=178组快照，旧margin_px比例精确×1000，状态坐标不一致=0；SHA A34D34BBABE923CB3141790955ADC70F9B42A011A28252421F61D5A6B7A99873；复现见REPRODUCTION_audit_v57_margin_units_v1.md |
| work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix.py | v3严格父子角/径向局部采样，按 detector xy mm 修正边缘margin单位，记录独立holdout | v1/v2 critical group snapshot + frozen schedule/source/ray model →局部直接几何与margin差 | L1通过；PID8120 BelowNormal运行中；独立输出目录；SHA 1DC31A388F0EEDCFFDBC4D7E052AAFD70F0655AC8F97F366CBEDA809CA4D5FB0 |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_multigroup.py` | 从活动v1/v2只读快照选最多8个边缘、交接、低margin候选组，保留父方向并嵌套细化NA角/径向、rho=1边界与holdout；修正margin单位 | v1/v2 groups.jsonl + candidate schedule/source table/ray model → 独立多组局部几何 JSONL/checkpoint | L1语法编译通过；PID16828 BelowNormal运行中，首个checkpoint待生成；不含实体遮挡、效率或衍射；复现 `REPRODUCTION_v57_primary_na_local_nested_v3_marginfix_multigroup.md`；SHA `CFF7BF063C0354F40146047844BE4FB07D3AE98E1849910F13CD15362D9075C6` |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v1.py` | 对v1/v2活动JSONL固定字节前缀并计算SHA；按纤路端点、分箱handoff和full37低余量筛选下一批候选 | v1/v2 JSONL固定prefix + detector XY mm → `candidate_selection_manifest.json`及缺失纤路/端点报告 | L1语法检查与运行通过，Python3.12.4；当前prefix v1=1018行/v2=334行，manifest显示f5两端、f4 600nm缺失；仅候选选择，不是仿真；SHA BADA515AEF53AD00467C3966A995D48751647C009757812BA0F3CDCE4A193527；复现见`REPRODUCTION_v57_primary_na_v3_stratified_selector_v1.md` |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v3.py` | 对固定byte-prefix进行可重现分层选择；将所有排定node-direction计入coverage分母，无探测器交点计拒收并另计数；缺失margin使用JSON null | v1/v2 JSONL frozen prefix → 修正分层critical-group manifest/缺少端点报告 | L1语法、冻结SHA复核、严格标准JSON通过；当前21项，fiber4缺600nm、fiber5缺两端；候选而非追迹/覆盖结论；SHA `2A5C1D3D3383C4BF0393F9E71D7EC80E5467AD450148DC0D94B9B1D0AEB55556`；复现`REPRODUCTION_v57_primary_na_v3_stratified_selector_v3.md` |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v4.py` | v3选择器修正版并纳入v1实际角色`top50_minimum`；固定byte-prefix与修正coverage denominator | 活动v1/v2 JSONL → 多纤band edge/handoff/full37 min-margin候选和缺项manifest | L1语法通过；尚未在当前更新snapshot运行；SHA `1D368F115049DB702D5F8FA3018A134687F4D5BA9DDAB2A29ED8E8E0BB7CF184`；复现`REPRODUCTION_v57_primary_na_v3_stratified_selector_v4.md` |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_stratified_highband_v1.py` | 从冻结manifest恢复关键row，排除首批已完成key，把sentinel handoff升级到v60完整37芯节点并执行nested NA追迹 | selector manifest + 冻结输入prefix/source table → 独立高段多组JSONL/checkpoint | L1语法与loader/37节点面积权重检查通过；2026-11-03已按v4冻结manifest启动BelowNormal PID10156（fiber1–4、λ≥400nm、limit16），独立输出目录首组计算中，首个checkpoint待写；SHA `1F8D8CB818B5A3C584BF3793A18870807D6F114E5369C6FCBA21483A88BE6BC4`；复现`REPRODUCTION_v57_primary_na_local_nested_v3_marginfix_stratified_highband_v1.md` |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v5.py` | v4基础上更新活动v1完整行与v2固定完整行prefix，选择五纤端点、分箱handoff和top50低margin | 活动v1/v2固定prefix JSONL → 独立v5 manifest | Python静态编译通过；manifest 35组、五纤200/600端点齐全；SHA `BA80DC3DDEEC14D3474147453B5AF1C9ED45CBAC3F36C3B93C78895638278DC1`；manifest SHA `1AF1097CF8DD87E98DD3DEAA128930843D1CD1EFC1C4B7DAFD3405CF863CB434`；仅有限样本几何候选筛选 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_f5_v2.py` | 基于v5 manifest将f5端点、交接及低margin选择提升到完整37芯节点并做nested角度/径向几何验证 | v5 manifest + 冻结v1/v2前缀 + v60源点表 → 独立f5 JSONL/checkpoint | L1编译通过；PID24680 BelowNormal运行，输出隔离；manifest SHA `1AF1097CF8DD87E98DD3DEAA128930843D1CD1EFC1C4B7DAFD3405CF863CB434`；代码SHA `812F67775840478302ECD3F9085910EFFC29BEF20CB13BD5FD12E86586E7FDDA`；尚无科学验收结论 |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fixed_extraction_calibration_plan_v1.py` | 从冻结v57候选schedule构造5纤、200–600nm名义标定点、各handoff左右标定点与中点留出；记录source SHA | candidate schedule JSON → calibration/holdout manifest | L1运行通过；nominal 25组行、handoff-side 1478点、holdout 794点；manifest SHA `4B152241907DF6B0AA8E629855C3446632733738A4F76C2199223D5C239EEF78`；仅计划清单 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v1.py` | 从v6 direct-RS算子隔离派生，生成f5/400nm/m56完整37源节点、9µm像元3×3面积积分的固定101²响应图，作为W校准首个pilot | v57处方+v60 37芯源+`wavefront_huygens_pilot.py` → per-node RS像元图/checkpoint/response profile | L1编译通过；BelowNormal PID17240运行中，CPU约30s/RSS86MB，首节点尚未落盘；runner SHA `5C3435CC50E7E660C77575596D370DAB61C4E9636590DB91CF7EC6FB347B857D`；不可当收敛FWHM或冻结W |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_w90_from_pixel_map_v1.py` | 从完整像素面积响应图按cross-dispersion投影估计候选对称W90及固定条带谱 | full-core pixel map +中心/色散坐标 → W90诊断JSON与固定条带profile | L1编译通过；目前尚未对完整标定响应执行；像素中心条带近似且随ROI截断，未冻结W，不作验收 |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2.py` | v1独立保留版本的宽窗复算；生成f5/400nm/m56完整37芯、9um像元面积积分的201² direct-RS图，以核查W90截断 | v57处方+v60芯节点+wavefront模型 → 逐节点图、profile与checkpoint | Python 3.12.4 py_compile通过；PID21112运行中；SHA `0A762BB9B51F91A663E6837CA14EBE44314171F562F2FD761AD008EFBAE072F6`；只作校准候选/ROI核验，未冻结窗口 |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v3.py` | 参数化独立标定response runner，可逐次运行manifest中的fiber/λ/order并保存全芯像元图 | `NR NPHI PATCH NSUB FIBER λ_nm ORDER` + v57输入绑定 → key隔离的逐节点RS map/checkpoint | Python 3.12.4 py_compile通过；尚未运行；SHA `49DC44008BCE071BEA18F579D0793608C75174BF2C2E21FC2A1689FC691B9B29`；单次pilot不能用于冻结/验收；复现见`REPRODUCTION_v57_fixed_aperture_calibration_response_v3.md` |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_handoff_v1_v2_margin_comparison_audit_v2.py` | 从handoff v1/v2 detector_xy_mm流式重算corrected pixel margins；比较同波长v1/v2组和rho1共享方向 | v1/v2 groups.jsonl → corrected finite-grid margins、共享点一致性、交接覆盖摘要 | Python 3.12.4 py_compile通过；summary SHA `C737D67B204B08E9F10C1F373B08410A567B12F2621C63C4BA67F6E36CE89135`；不建立连续λ/NA界 |


### 2026-11-03

| 文件 | 功能 / 接口 | 输入 → 输出 | 依赖 / 版本 | 验证状态 |
|---|---|---|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_true_nested_v3.py` | 对冻结的722组handoff做主NA真实径向+角向nested有限网格复核；可用`--validate-only`只核输入/key/网格并退出；默认逐组计算、JSONL checkpoint可恢复 | v1/v2 handoff JSONL、固定schedule、v60 source table、detector trace模块 → v3 per-group parent replay/holdout/coverage摘要与summary/checkpoint | Python 3.12、NumPy、仓库`wavefront_huygens_pilot.py`；SHA256 `6FC6F493A963F95C521BC3805A69C8DCE3D324D12D85794DE0089CB6B7FF146D` | py_compile与validate-only通过；parent坐标嵌套、source点数和rho²权重和断言通过；PID9424运行中，尚无最终数值结论；有限方向几何，不证明连续NA/λ或实体遮挡 |


| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1.py` | 全部75个衍射级×201个2nm波长×5纤的全芯37节点、主NA 16角方向几何筛查；复用已完成的精确candidate键，缺项追加JSONL并checkpoint续算 | v57 trace模块、2nm粗扫、candidate schedule、v60 source node table、先前candidate全芯JSONL → all-order per-sample及fiber-λ union输出 | Python/NumPy既有环境；py_compile通过；3样本smoke通过；PID5452 BelowNormal运行中；SHA256 `2AB76DAF8CB85CC3093A6522F801B570CB23573D1CDC738F6F4053533B5F4BF3`；有限角/波长几何screen，不是条件A/B或连续覆盖证明；复现见`REPRODUCTION_v57_allorder_fullcore_primaryNA_2nm_v1.md` |


| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_v1_v3_common_nodes_audit_v2.py` | 对活动/已落盘v1、v3以fiber-λ配对，并按共同5个芯节点重算assigned-order parent/child finite-grid接收计数与corrected margin；source_mode不匹配显式标注 | v1 full37 与 v3 sentinel5 JSONL → 每个已匹配共同键的节点级有限网格对照 | Python 3.12；py_compile通过；本次summary SHA `7720BF49A397D4424C21B816AB9B26FBCCDCBDCC624349F45C489A634A9CDA57`；仅1个配对且source_mode不同，不是完整芯收敛证据 |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v16_bodies_vs_v57_binding_v1.py` | 对v16有限棱镜hull与v57同名光学面逐面比对，并拟合单一刚体变换残差，审计实体模型能否移植 | v16 finite_bodies/surface_table + v57 input_binding/prescription_table →逐面姿态差、刚体残差、适用性结论 | Python/NumPy；py_compile和运行通过；summary SHA256 `1B1B1A4A4EC753CA93ED436AC21AF0CE1D7A6E6B63D1AF99EBFCC38EC74DC14E`；结论仅确认v16 hull不可直接绑定，v57实体形状仍缺 |


## 2026-11-03 v57 surface/material binding audit

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_surface_material_binding_v1.py`：只读核验冻结v57 ZMX与V53面表、v57输入绑定和native glass记录；输入为ZMX、`input_binding.json`、`prescription_table_v57.json`、V53 `surface_table.json`、V41 `native_biconic_replay.json`。输出逐面pose/清口/材料比较和材料目录SHA/波长范围摘要；Python标准库；版本v1；L1绑定审计已运行。代码SHA256 `ce8e9c740d1db2b7d6d745c66c9147b31bf5c008bfb7fd0878c85f8395002e8f`，复现说明`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_v57_surface_material_binding_v1.md`。


## 2026-11-03 v57 1 nm candidate-order envelope runner

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v1.py`：从冻结branch schedule生成200–600nm 1nm工作阶任务，并加入逐点相邻阶m±1敏感性；执行时对v60全部37芯节点×16主NA方向追迹，保存逐射线XY和正确分列的margin。输入/输出、哈希与限制见`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_candidate_envelope_fullcore_primaryNA_1nm_v1.md`。NumPy+项目本地传播脚本；版本v1；本轮只执行prepare-only任务集静态检查，尚未执行射线计算。代码SHA256 `A6A2A80CC9DCDA44B2DB0493837EE300F27F0852710B07CB0FC3D54DDACB62BE`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_surface_material_binding_v1.py`：L1逐面/材料文件绑定审计；仅身份检查，不是光学性能验证。代码SHA256 `CE8E9C740D1DB2B7D6D745C66C9147B31BF5C008BFB7FD0878C85F8395002E8F`，summary SHA256 `f22f291025c9c1f7f8962ef20b23405d4482ec338c898dfba8b4532f42c7be25`。


- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/bind_v57_allorder_run_inputs_v1.py`：只读扫描活动checkpoint及v57输入文件sha，生成全阶run输入身份sidecar，不修改活动checkpoint/JSONL；标准库；版本v1；L1已运行。代码SHA256 `B159FE8D66A3D21D9D30723ACDE6204E0766D59421BDE0B1E2CDE92DF84305AE`，当前sidecar SHA256 `5F820A48D97D95D848FBF772F7E4509FB1ED116FFD0979CFC0C25C982B624C43`，仅为活动任务快照。


- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v2.py`：待2nm全阶扫描完整后，使用冻结schedule、全阶命中非候选、旧异常组和邻阶构造1nm×37芯×16角风险envelope；每射线XY与detector/clear-aperture余量单位分列；异常重试/分类字段与覆盖分开。NumPy/项目传播模型；版本v2；本轮仅`py_compile`，未运行追迹；代码SHA256 `078CA1EB7FF2F18E590E38A0FAEB254545245D102D5A4350CA7DF8BF6C55E27B`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_exceptions_v1.py`：全阶结果完成后逐异常组按v60 37芯×16角复追，分类非传播光栅阶与其他异常；不改原JSONL。标准库+NumPy；版本v1；当前仅partial preflight已运行、未追迹，完整运行SHA一致性门控；代码SHA256 `056985F7A790B0F1D9975DF033B1B8B3D4C38DA3FF011CF9EA67675D834EADAD`。


### 2026-11-03 v57 1 nm risk-envelope runner v3 exception correction

- Preserved v2 unchanged as an invalid, unrun draft: its exception handler returned before initializing `recovered_exception`, so a non-`ok` status could raise `NameError`; the original catch did not retry or distinguish nonpropagating grating orders.
- Added `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v3.py` (SHA256 `A907BF9ED885593369484334088082B40D83AB0A911D1EF421DE0B7222B43307`) and `REPRODUCTION_v57_candidate_envelope_fullcore_primaryNA_1nm_v3.md`. New output directory is `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v3/`; no manifest or trace data has been generated.
- v3 initializes retry state, retries each caught propagation exception once, maps repeated `ValueError: nonpropagating grating order` to `nonpropagating_order` / `grating_equation_nonpropagating`, and keeps other repeated exceptions as unresolved `exception`. Summary counts these classes independently. New adjacent-order records carry both risk/exception provenance arrays.
- `py_compile` passed. Mock tests passed for repeated nonpropagating and unclassified exceptions and synthetic task-expansion provenance. No numerical simulation, manifest generation, or active-process operation was performed. L1 static validation only; v3 still must wait for complete/hash-consistent 2 nm all-order inputs before manifest preparation.

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v4.py`：等待完整/hash一致2nm全阶输入后生成1nm×37芯×16角风险包络；覆盖分数按实际源面积权重和角度数归一，并校验权重合法；保留异常重试/非传播级分类。依赖NumPy和项目传播模型；版本v4；本轮仅静态编译通过，未生成manifest或射线结果；代码SHA256 `DBDE2420CC5FDE37A6B9714146C1B339749BB44B0BD1CDD4BA534ADD6782614B`；复现说明同目录`REPRODUCTION_v57_candidate_envelope_fullcore_primaryNA_1nm_v4.md`。v3保留为不用于面积比例判读的未运行版本。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_completed_pairs_v1.py`：只读扫描正在追加或已完成的2nm all-order JSONL；只聚合完成的fiber-wavelength格点，合并m37..m111方向掩膜，以`sum(area_weight)*16`归一；核对扫描中快照稳定性、唯一键及完整哈希门禁。标准库；版本v1；已生成诊断快照但扫描仍运行，不能作为最终全带证明；代码SHA256 `3536F477861DA8567B2D5954CC819BC8EC27C6FF4DA816D25FBAF9DA91EC52F9`，复现SHA256 `E51E82CE57784CE0E304058A8B29A8CF54495C8915C9FDD23AE70778711CA1D5`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_partial_allorder_exceptions_v1.py`：将当前活动2nm扫描已落盘异常键冻结为源前缀清单，并重追37芯×16角，区分nonpropagating order和未分类/混合异常；标准库+NumPy+项目光线模型；版本v1；当前运行中，仅部分诊断；代码SHA256 `517DB24A448269759837476AC09620D7D4B6199FE80CBCF477043D9F78C81FCC`、复现SHA256 `21F8D043521AB1D4344FE6D8C90D7C308AA8DD8572D53DB1F7403DD73821DD38`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_fixed_aperture_fwhm_crossing_v1.py`：读取固定像元面积响应p101/p201节点NPZ，复现旧半高交点并用正确线性插值重算递增坐标轴上的FWHM；比较共同节点和加权partial profile。NumPy；版本v1；实际运行并生成诊断JSON，静态/数值后处理已核；不构成最终提取验收；代码SHA256 `D58F1023F72C521DF1D090DFED82B2C9634D81D70E6B0E65551AAA9E805D9B5F`、复现SHA256 `42E1B8DAF1E394EB304819662932DA0F2D40368B591DC6E86F03975916E2D1DA`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_roi_profile_projection_v5.py`：只读复核f5/365.5nm/m61全芯像元响应；校验p101与p201共同101×101像素图逐元素一致，并按固定色散列和多种cross-dispersion条带计算功率及半高交点，修复递增坐标上的右交点线性插值符号。依赖NumPy；v5；已运行并生成结果，L1/局部后处理已核，不是冻结仪器提取算子或全带FWHM验收；代码SHA256 `663FA29E52CF5B2574E74828ECFDA506888A877F7ED338A13A1EF2ED34314D0A`，复现SHA256 `9CA91057790099E86EF7554934DA11BB6B4B4912893AC2FA9F076257DF30E77C`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p401_partial_weighted_profile_v1.py`：读取p401活动计算的稳定checkpoint及节点NPZ，核对逐节点profile和源面积权重，按已完成芯点权重合成投影剖面并计算纠正后的FWHM；Python标准库+NumPy；v1；已运行并生成31/37芯诊断，L1后处理通过，不是冻结提取算子/全带验收；代码SHA256 `C10ADAC2FC619C882D27B2E817616B5B00D72A7395D90E3D67F03E9712693DC4`，复现SHA256 `9528EAC1049C8B1C5D073A7AC38E0F0CDBF948CB08F180E73DF8E27B82D8069A`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_stable_prefix_v1.py`：从正在追加的2nm全阶JSONL与checkpoint冻结稳定前缀，验证复制期间源大小/mtime与checkpoint字节不变；对完整m37–m111的fiber-wavelength格点合并37芯×16方向接受掩膜，计算面积加权覆盖分数并保存不可变快照。Python标准库+NumPy；v1；已运行并生成稳定前缀诊断，非全带验收；代码SHA256 `B833D66DDA0D2BBE2F10D52733023EFEE83AD372F7E57619D4F5AFC0C627C451`、复现SHA256 `1F3F60BC827945CF98B15A3101669A97C8BEEB4001C9546E57E0D4FECEBF0FDF`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p401_vs_p201_nested_map_v1.py`：对p401局部扩窗与完整p201响应逐节点匹配像元索引、源面积权重并比较嵌套201×201像元图；汇总积分功率比及p401边缘功率。Python标准库+NumPy；v1；已运行，p401稳定checkpoint有32/37节点、p201为37/37；仅局部映射/裁窗诊断；代码SHA256 `754B8ABD539E0EE87075F223D8CD38835F7412E7D8D884E6B0A5E99B9247FF12`，复现SHA256 `B889C20C1FBF43614F09B47DCCF352FECBAAE18A5E9EB896148528A21AD1E611`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v2.py`：从稳定不可变2nm前缀提取完整fiber1粗网格（15,075 keys）并构造200–600nm 1nm schedule/noncandidate-hit/exception/adjacent风险任务；在独立输出目录执行37芯×16方向追迹，复用v4传播模型与正确源面积归一。Python+NumPy；v2；静态编译通过、尚未生成manifest/运行；仅部分纤维离散几何筛查，不是全五纤维或连续域验收；SHA256 `BB3CE1E2A48283200A4F2A26B24DBDCC9492E8CD1DD0DAF9216DF0BC28F3D3AF`，复现SHA256 `466D84D0DFD59DB866659B9DCB3B4CB505A85C70578860EBFA9CC776F9F0A7F5`。v1保留未运行、provenance字段不匹配，不得运行。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_stable_prefix_v2.py`：冻结正在追加的全阶JSONL固定字节前缀，复制后从原文件回读同一前缀哈希并要求checkpoint字节稳定；再只汇总完整fiber-wavelength的75阶方向并集。标准库+NumPy；v2；已运行并生成15,252行稳定诊断快照，snapshot完整性成立但父checkpoint落后2行、全五纤维任务未完成；非验收；代码SHA256 `12B9AD6A7CDD1D750A22112A7640290F8E7200613B8DAA3DC318E8C16B0A9560`，复现SHA256 `0EEDCBD2A97583C0065C82A6014F46F405642F939EE2206660B274B6C74A3F9B`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4.py`：冻结完整fiber1 2nm父前缀→构造401个1nm点的schedule阶、父级非候选实际命中阶、父级异常阶及各波长正确相邻阶；复用v4传播/追迹模型并使用37芯面积权重×16 NA方向，数组mm与px、孔径margin分开。Python+NumPy；v4；独立manifest审计通过后已启动，第一检查点25/20,819；只限fiber1离散几何pilot，不是五纤维/连续域验收；代码SHA256 `AA8EC94F7B020A73512B751E18AF77464C52155B03A171E251E54EA001F3B702`，复现SHA256 `33286485EFDCE4FC8E46307C394963279E957ECA4AAE8BFF0C299A0E790E1204`。v2/v3清单有来源/邻阶标签缺陷，保留但不得运行。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1pilot_manifest_roles_v3.py`：从稳定父JSONL和冻结schedule独立重建fiber1 401波长assign/risk/exception/adjacent任务键与角色；Python标准库；v3；v4清单审计通过；SHA256 `C2384121D91754B9BA65E6D646F2E714F3F2553A5F5A895395DDFEA96F86F667`，复现SHA256 `E1065CE92EE1EBE8EFED11DFD8413D9FD165E1D63C31A4E84B6689C32494CA50`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1pilot_prefix_integrity_v3.py`：审计v57 fiber1 1nm pilot JSONL已检查前缀的manifest键/角色、37芯×16方向、接受掩膜、孔径损失状态与阵列mm/px边界余量，并回读同一字节前缀确认稳定；Python标准库；v3；750/750已审计、PASS，限定离散fiber1 pilot前缀而非连续域/LSF验收；代码SHA256 `F22F448809617BEEAB14DE468819AA0E934D5965C20756AE7EA93496B54FE1F2`，复现SHA256 `96DE121240781BE9E55941414CC7B62ABBA1D8B4918C0FD77D6DE9E4148F7AFD`。v1运行时报NameError，v2因未识别合法aperture_clip状态而FAIL，均保留作审计纠错记录。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1pilot_prefix_integrity_v5.py`：固定任务数审计活动fiber1 pilot的JSONL前缀；允许扫描器同步追加，但要求检查点前后均覆盖审计行数且对应源字节段哈希稳定；核验manifest角色、37芯×16方向、accepted mask、有效aperture_clip、阵列mm/px余量与源权重。Python标准库；v5；1200/1200 PASS，范围限离散pilot数据完整性；代码SHA256 `9EA9CD08C3D72B13131497243C1B7CAA06A7B576764CEDD64F339A8238DB1360`，复现SHA256 `F5CDB1EDF4D198C9993265829B13332A887437324E2418B08E7BF6C268300FA4`。v1-v4运行缺陷/过严判据版本保留。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1pilot_completed_wavelength_coverage_v2.py`：从稳定pilot前缀只聚合完整λ组，分别算schedule指定阶联合覆盖与每个指定阶的37芯×16NA面积加权命中率，并记录阵列边界余量；Python标准库；v2；2,000行前缀审计PASS、94个完整组覆盖评估；代码SHA256 `F54223637103E70FD2AC53FEB2330B1B0B6F90EDA296B97DE52112DB5ED31ABC`，复现SHA256 `23D71E411F274DF8667EF559C370C39D2ECBD50DB04658D00D7CF645F550B85D`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/refine_v57_f1_assigned_order_coverage_025nm_v1.py`：fiber1在219–231nm以0.25nm间距，对每个命中分段candidate order执行37芯×16方向追迹；标准v57追迹模型+NumPy；v1；171/171完成，覆盖边界自适应复核；代码SHA256 `7F40774BA2BF200C0311A0E20BEC997F58E5C1746949B0D4B98FD2D79A4C9BEE`，复现SHA256 `399F3B38CCA6000F0744AF1FB0BBC60E6F2BFF38C95CDD327A45E630288B72A9`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1_refinement_union_v2.py`：校验0.25nm加密任务/检查点/JSONL哈希，分别重算各单阶和候选阶并集覆盖；Python标准库；v2；171条hash-bound audit PASS；代码SHA256 `C53ED1B9064898FD15B3B2B90B68B3C804B93EC3BB281AF16A5EC3AFFD374011`，复现SHA256 `0D3D68FF12BD6F27B249F609BB27C79AA6701FDEBF21F911574864CE57436366`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/refine_v57_f1_assigned_order_coverage_00625nm_v2.py`：针对m97/m96边界，在226.4375–229.5625nm按0.0625nm间距进行下一层37芯×16方向candidate order覆盖细化；代码SHA256 `0A25AB891965213F0808E951AA9E120CE3C2A6592EB1DB53FD4176D0D13CFA13`，复现SHA256 `87AD9E4E19ADEDEEE54527B5D0FC605A72DD8348A8D47FDD131DEAF524FE664E`；当前运行中。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1_refinement_union_00625_v1.py`：对fiber1 226.4375–229.5625nm 0.0625nm自适应任务核对完整键集、manifest/checkpoint/JSONL哈希、37芯×16NA及单阶/联合覆盖；Python标准库；v1；51个λ组hash-bound PASS；SHA256 `5E38CAE12CF74AE69A8B4FF015F4429C7FAB5E0AF455B303DA308AF7C6FE8085`，复现SHA256 `434E62ED32A165E37B10ED2B42A571AD34A791FC4BB66D441353D82DFF5AEAB7`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/root_v57_assigned_order_array_edge_v1.py`：对m97/m96单阶面阵边界转换逐射线二分，完成后做阈值前后独立检验；Python+NumPy+v57 ray model；v1；固定37芯×16方向网格，波长括区≤1e−8nm；代码SHA256 `B428063D00B3C483CEDF98D732D3DA0BADCFF11C4018181A5C98F06956BE3E30`，复现SHA256 `E256EA02ED89AD09329FAFE2A873DBCB9CFFC2F7B1D297EA0198C6E4EC76F73C`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_direct_tilted_RS_single_node_convergence_v1.py`：与v6同一直接RS模型，限定源节点以诊断pupil/window采样收敛；Python+NumPy+SciPy；v1；当前运行node19、64×128瞳、p401、GL3，非全芯结果；代码SHA256 `0E9DD9B4A703E9D12D603DAD01AFEC135436A2420B6F7AD1EAE1B007BB1D9BD5`，复现SHA256 `1FC5BAC8CC3A7DC4CA91348105790BCC75E5771890163005D1660C83AADD28C4`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6.py`：为一个纤路/波长/级次计算37芯等面积点的直接RS像元面积积分，并以固定投影bin合成候选LSF；Python+NumPy+SciPy；v6；f5/365.5nm/m61完成p101/p201/p401，但FWHM随ROI增长、半高点接近边缘，未收敛；p401结果SHA256 `9A6CF791461A2855B5B21736B4C488A55DAA8B89252224012E6A06E8C3ECADFB`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_direct_tilted_RS_single_node_convergence_v1.py`：复用直接RS模型对指定单芯点进行高瞳/扩窗诊断，可按NR、NPHI、ROI、像元GL阶及node id选择；不输出全芯资格结论；v1；node19/64×128/p401/GL3运行中；代码SHA256 `0E9DD9B4A703E9D12D603DAD01AFEC135436A2420B6F7AD1EAE1B007BB1D9BD5`，复现SHA256 `1FC5BAC8CC3A7DC4CA91348105790BCC75E5771890163005D1660C83AADD28C4`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/refine_v57_assigned_order_angle32_v1.py`：m97/m96局部handoff的16→32方向NA加密，比较四个阈值邻域波长的37芯单阶覆盖率；Python+NumPy+v57 ray model；v1；8/8任务完成；SHA256 `B7E708A70AAC1BF2151E75ECAFB7199E9145BAAAC7A236849948D18108A4B00C`，复现SHA256 `3B1966DB7F0991C4D1459FBF457BA28621C287C1D9C77FE3E8B386886E66E3CB`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/root_v57_assigned_order_array_edge_angle32_v2.py`：在嵌套32方向×37芯固定网格重做m97/m96逐射线面阵边界二分及阈值前后独立检查；Python+NumPy+v57 ray model；v2；两个根括区≤1e−8nm、PASS；SHA256 `AAE782AE5A5BEC7CC68573E02C4F3C4D23703D76106185B9405F6EDF9409F506`，复现SHA256 `068915F328D28FD637860E882A1554D3E5023DF5A1F4442C673E404533B897E8`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_node19_pupil_grid_refinement_v1.py`：配对比较同一F5/365.5nm/m61/node19在32×64与64×128瞳网格下的p401像元图和固定投影profile；检查坐标/面积权重一致，计算FWHM交点、归一化图差及ROI边缘功率。依赖NumPy+标准库；v1已`py_compile`并实际运行；0.00153866nm绝对变化超过taskbook 0.0005nm门槛，仅单节点候选算子，不是全芯/全带结论。代码SHA256 `26EF021D6F4EED198F9B7F6646FBF92EEC8BB4579B060A438FB0C6A2CBA5F13D`，复现说明SHA256 `CEA99869B90E6161DD4BBA5201152E90AD721D0B2AA31D58210E1AE873F1681D`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_node19_pupil_grid_comparison.json`：上述瞳积分配对审计结果，输出SHA256 `EC16EA40ECC839782A3DFE0BDA83E277EA86267274959FFF9930A0EE6CD3A7AB`。


| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v57_structure_diagram/draw_v57_optical_structure_svg.py` | 从任务绑定v57顺序模式ZMX生成可编辑的光学元件顺序示意SVG；输入哈希、元件注释、光栅参数和棱镜材料不匹配时拒绝生成 | v57 ZMX（UTF-16）→ `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v57/v57_optical_structure_schematic.svg` | Python标准库；实际运行通过，SHA门控和SVG XML解析通过；图是非比例元件顺序图，不是全局布局或科学成像结论；复现说明同目录 `REPRODUCTION.md` |

| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_v4.py` | 从稳定v57前缀/冻结schedule选择f1–f3低余量与handoff候选，以37芯节点、真正包含v1/v2父点的嵌套方向网格及独立holdout做有限几何细化；验证后将v3唯一已完成组原样导入并记双runner lineage | stable prefix + schedule + v57 trace model → v4独立目录中的groups.jsonl/checkpoint/lineage | Python+NumPy；v4；py_compile与prepare-only通过；BelowNormal分片PID16340，checkpoint 1/78（1条为经哈希/任务键核验的导入记录），几何筛查，不是连续覆盖/光学接收/FWHM结论；代码SHA256 `7D58A8F665E307356A181EF632AA8ADDD9E5AF386FF95E8733DF6EEA4FC26D4C`，manifest SHA256 `02B563D75A252415705023D7BB870CBACE473F0A55BD82F88E90438DA0E2B45B`，复现说明 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_prefix_adaptive_fullcore_refinement_v4.md` |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_v4_handoff_order_union_v1.py` | 对v4已落盘group JSONL做稳定行前缀审计；按同fiber/λ/node/direction逐ray OR 相邻阶mask，分别报告assigned阶和有限阶次并集、缺阶及整数计数 | v4 `selection_manifest.json` + 完整行前缀 `groups.jsonl` → hash-bound JSON audit | Python标准库；v1；py_compile和实际运行通过；child interior重算方向面积权重，rho=1/holdout仅raw count；几何屏显，不含真实效率、光学组合或FWHM；SHA256 `394496E3ED88DBF5233F1EE0629F8697462E6AF3E86DC0A2922D72034126C688`；复现说明 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_v57_v4_handoff_order_union_v1.md` |



| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/build_checkpoint_bound_allorder_prefix_v1.py` | 按checkpoint行数/hash裁取稳定snapshot前缀 | captured stable snapshot → checkpoint-bound JSONL和有限覆盖清单 | Python标准库；v1执行失败于关闭文件后的冗余flush，复制出的prefix经独立核验有效；代码SHA256 `F075D1151E410E606444F8319D3E00818E37D6A41061A212254049B4864ECE18`；失败状态保存在输出目录。 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/build_checkpoint_bound_allorder_prefix_v2.py` | 修复v1异常；只复制checkpoint count/hash绑定的完整JSONL行并审计finite order union | snapshot + checkpoint → prefix JSONL、manifest、coverage audit | Python标准库；py_compile通过，未在新输出目录复制大文件；SHA256 `B96A2DE6E971461C120D78AA2B25937396338F77CD9B2EFB3294665679197D89`；复现 `REPRODUCTION_build_checkpoint_bound_allorder_prefix_v2.md`。 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_existing_checkpoint_bound_prefix_v1.py` | 对已复制prefix独立核hash/行数/唯一键并重算37芯16方向any-order几何并集 | stable snapshot + bound prefix → bound_prefix_manifest.json / coverage_audit.json | Python标准库；py_compile及实际运行通过，输出578完整pair、0有限采样gap；SHA256 `2DD149C53396EE743AF7DF4B580D8E8AD8C36BEBB0E34EDFC66921F3C2874C54`；复现同上。 |


| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v58_structure_figure/export_native_frames_and_chief_rays.py` | 绑定v57 ZMX的ZOS-API只读面全球矩阵导出，以及400nm/m56、200nm/m111、600nm/m37中心场单光线逐面命中追迹 | v57 ZMX SHA门控→`native_geometry_and_rays_attempt3.json`、逐面检查点与日志 | v58；Pythonnet/NumPy、ZOSAPI、既有native_common.py；实际运行，读取v57 ZMX→三组12面光线与39面姿态JSON/检查点/日志；模型未Save/SaveAs，仅绘图数据，不是全带仿真；复现见同目录REPRODUCTION.md |
| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v58_structure_figure/render_v57_native_layout_svg.py` | 将实际ZOS-API global frame、CLAP/SQAP aperture、曲面Sag与逐面射线落点转换为可编辑SVG三维等轴投影 | 绑定v57 ZMX+native_geometry_and_rays_attempt3.json→`v57_native_global_layout_figure.svg` | v58；NumPy/ElementTree；v57 ZMX+原生坐标/光线JSON→可编辑SVG；实际生成并解析通过，400nm终点对照/逐面曲面方程一致性门控通过；不证明PSF/效率/线宽；复现见同目录REPRODUCTION.md |


## 2026-11-03 cross-dispersion EE90 method pilot

| 仓库相对路径 | 功能与接口 | 输入→输出 | 版本/验证 |
|---|---|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/analyze_cross_dispersion_ee90_v1.py` | 对完整37芯像元功率图计算绕指定中心线的对称横向条带EE90；使用9 um方像元与条带几何相交面积，在像元内均匀功率假设下分数积分；可接受校准中心线偏置 | 多ROI同branch像元图 + 中心线模式/偏置 → W90、ROI边缘功率、参考ROI捕获比例JSON | 实际运行于f5/m61/365.5nm单锚点p101/p201/p401 CPU及p401 GPU；L1执行通过。ROI-center仅方法近似，p101/p201/p401 W90随ROI扩展近似翻倍，未收敛；不冻结W、不作全带/分辨率验收。输出在`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/w90_pilot_p401_roi_v1/result.json`；复现说明同目录源码旁。SHA `8032779723E6E4D53F5CBF8F27198C385502A2C5A758DD8E031D0A647F46D1E0`。
## 2026-11-03 Zemax v57 实际几何光线图

| 代码路径 | 功能 / 接口 | 输入 / 输出 | 版本 / 验证状态 |
|---|---|---|---|
| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v59_optical_model_render/render_v57_actual_surface_ray_model.py` | 从绑定 ZMX 读取处方曲率/圆锥常数/孔径与偏心；将已保存的 ZOS-API 全局面框架变换成 OAP 曲面网格和平面孔径面片；叠加已保存的中心场逐面光线；导出 PNG、SVG、审计 JSON。接口为仓库根目录运行脚本。 | 输入：v57 ZMX 与 v58 `native_geometry_and_rays_attempt3.json`；输出：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v59_optical_model_render/` 下 PNG、SVG、audit、manifest。 | v59；脚本运行成功，模型与光线 JSON 哈希门禁通过，12面处方残差最大 `9.120e-14 mm`。属于几何/路径可视化验证，不是光学性能或全带科学验证；复现说明在同版本目录 `REPRODUCTION.md`。 |


## 2026-11-03 GPU支线：固定提取算子与W90流式分析

| 仓库相对路径 | 功能与接口 | 输入→输出 | 版本/验证 |
|---|---|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/build_fixed_extraction_operator_manifest_v1.py` | 生成逐fiber/order分支的固定提取规则与schedule绑定；calibration-only `W_branch=max_i(W90_i)`，holdout只验证 | v57输入哈希+calibration/holdout schedule → operator manifest | v1；SHA256 `7A14A15F9F70B70A66F81BB1B6CC601D684264CFF4A677387067C992C51C5C7C`；manifest `.../v57_fixed_extraction_operator_manifest_v1/manifest.json` SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`?（当前核对值见sources.md；规则仍待数值冻结） |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/register_fixed_extraction_response_v1.py` | 按schedule键、full-core节点数、输入/runner哈希注册响应；拒绝重复或不匹配条目 | full-core result + operator manifest → append-only response JSONL | v1；SHA256 `AD8A2A3DA627DCECC6775CCD0F9A05C5D92C7843FE9BCDE9FCF61646B2191277`；完成p101响应登记，非全标定集 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/analyze_fixed_extraction_batch_v1.py` | 单锚点/小集合的校准中心EE90及固定条带profile分析；含校正后的右半高交点 | operator manifest + registered response JSONL → branch summary/response records | v1历史版本；SHA256 `4D208A600249CC439C5A0C58FBB7F4ED853D0742BAEDC76139AB14193973AD0A`；p101 pilot执行过，结果PILOT_ONLY，非收敛 |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/analyze_fixed_extraction_batch_v2_stream.py` | 按fiber/order分支流式处理，一次读取一张像元图；每分支原子落盘、绑定operator/response manifest哈希并可校验恢复 | full-core response JSONL → branch records/checkpoint与summary | v2-stream；SHA256 `FC51A57870B2A6674ED6FEF363EB50185F5D2A00CB3430D1C508140E8366016D`；对既有p101响应做CPU后处理并实际运行/恢复核验；无新光学响应；仅1/5 calibration row、`W_branch=null`，PILOT_ONLY，非全带/非数值收敛；复现 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_fixed_extraction_operator_and_W90_pilot.md` |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fwhm_crossing_sign_v1.py` | 从已保存原profile独立复算下降侧半高交点并检查交点在括区内 | CPU/GPU v6原始profile result JSON → FWHM formula audit JSON | v1；SHA256 `B467C9408A2BB3EEA2E565F41AE9129A1A77793DAC61E282BF8DD72003261181`；发现并量化旧右交点分母符号错误；旧FWHM禁作判据，审计对象仅ROI投影诊断 |


| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/compare_nested_roi_w90_v1.py` | 核验同一(fiber,order,λ)、同模型输入哈希的嵌套ROI响应；比较裁图内W90、相对最大ROI捕获功率、外围像元份额及共同像元区域误差 | 多级 full-core result.json（需独立PCHIP中心线）→ ROI growth diagnostic JSON | v1；源码编译并实际运行于同锚点p101/p201 full-core图；p101 W90 811.487µm、p201 W90 1629.994µm，p101捕获p201有限图25.3249%，共同像元误差为0；仍仅两级、p201外能量无界，结果标注`ROI_GROWTH_DIAGNOSTIC_NOT_CONVERGENCE`；SHA256 `78FB9116116D489A62CA25DFC56F3EB26FE91F8E66040A9427A0457A10243BFD`；使用方式及限制见`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_fixed_extraction_operator_and_W90_pilot.md` |


## 2026-11-03 CPU固定孔径profile右半高交点聚合审计v2

| 仓库相对路径 | 功能与接口 | 输入→输出 | 版本/验证 |
|---|---|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_fixed_aperture_crossing_aggregate_v2.py` | 读取p101/p201共同芯节点NPZ；复核checkpoint稳定性；分别计算旧右交点写法（越出下降括区即标invalid）与正确线性插值的单节点/加权profile宽度 | 保存的pixel-integrated node profiles→`v57_fixed_aperture_fwhm_crossing_audit_v2/aggregate_crossing_audit_current.json` | v2；SHA256 `8699796751E1B9E126B1F9160D5004C461B87C6787F605537FEF9CE0506B4583`；实际运行成功，p101/p201共同28节点，checkpoint前后稳定；只作有限方窗投影profile诊断，不是验收LSF。复现说明SHA256 `3EAB1DB1E73E47D6E52A12AD3CD7AE3D563A8704DE643760343F089F8C1FF875`。结果SHA256 `01E1EF3B909400830996B5E9348613374B330E0E1A328B070FFB47FA42958745`。 |
## 2026-11-03 Zemax v57 面序尺寸与光路图

| 代码路径 | 功能 / 接口 | 输入 / 输出 | 版本 / 验证状态 |
|---|---|---|---|
| `work/02_analysis_code/multifiber_echelle_zemax_20261101_v60_face_sequence_geometry_figure/render_v57_face_sequence_model_figure.py` | 读取绑定 ZMX 处方与已保存 ZOS-API 全局坐标/射线，绘制真实曲面/平面孔径、按光线命中点编号，并列出处方类型、角色、尺寸和全局面原点间距；导出 PNG/SVG/audit。接口为仓库根目录运行。 | 输入：v57 ZMX、v58 `native_geometry_and_rays_attempt3.json`；输出：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60_face_sequence_geometry_figure/`。 | v60；输入SHA门禁、12面处方对应、36个逐面命中/状态核对通过；最大曲面残差 `9.120e-14 mm`。只验证图形与模型数据对应关系，不是性能或全带验证。`REPRODUCTION.md` 记录命令/依赖/哈希。 |


## 2026-11-03 v4 相邻级次同ray联合审计

| 仓库相对路径 | 功能与接口 | 输入→输出 | 版本/验证 |
|---|---|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v4_handoff_union_v1.py` | 对同一(fiber, wavelength, source-core node, angular sample)的相邻级次mask做逐ray OR；先校验groups JSONL与checkpoint hash绑定、角度mask bit_count及采样schema | v4 `groups.jsonl` + `checkpoint.json` → `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v4_handoff_union_f3_274p1875_v1/result.json` | v1；py_compile及实际运行通过；f3@274.1875nm、m79–81，37芯、五类角采样各自联合几何分数1.0；仅有限采样几何诊断，不含连续域、效率/挡光、通量或FWHM验收。源码SHA256 `47032F67AB901E9CDAD04A3B813D133FF6C9873EBB52572833159B4BD4389AE8`；结果SHA256 `2AD2C27D363B40F9C39AB6A067C72CA68EA85611FEE2554E3BBDEDF6BFCF20F4`；复现说明 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_v4_handoff_union_v1.md`。 |


## 2026-11-03 p101/p201嵌套ROI逐像元审计

| 仓库相对路径 | 功能与接口 | 输入→输出 | 版本/验证 |
|---|---|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_nested_roi_pixel_maps_v1.py` | 校验p101/p201除ROI尺寸外的光学/校准元数据、逐像元公共索引和checkpoint内嵌图；对共同完成芯节点比较p201中央101²与p101 map并求外环能量 | p101/p201 checkpoint与node NPZ → `.../v57_fixed_aperture_nested_roi_pixelmap_audit_v1/result.json` | v1；py_compile与部分节点实际运行通过，p101 37/37、p201 30/37；共同像元最大差为0；当前p201 ROI仍未收敛，结果为诊断非FWHM验收。脚本SHA256 `373302DF24F71EE43B8C2F01FBBE49BD8DCE4BDFB088E80F6D236442585D4854`；输出SHA256 `E58C75CC011B460651AF46A96B7027EAA39428EC066F489A34068C366D9B7239`；复现 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_nested_roi_pixel_maps_v1.md`。 |


## 2026-11-03 Live checkpoint-bound f5 geometry audit

| 仓库相对路径 | 功能与接口 | 输入→输出 | 版本/验证 |
|---|---|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_live_f5_allorder_checkpoint_prefix_v1.py` | 对活跃全阶JSONL精确读取checkpoint绑定行数并核SHA，验证37芯权重表哈希；聚合指定光纤每个完整波长的75阶次同阶次几何mask并集 | 活跃checkpoint + JSONL + 芯权重表 → `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result.json` | v1；py_compile及实际运行通过；f5已有6个完整波长200–210nm，六点离散几何并集=1且采样gap=0；全带/连续误差/效率/实体遮挡/FWHM未证明。源码SHA256 `AA923DD2BB0B83A58A70848EF3269A401969E503A4F3C6CB8BFD18D37BCCFA08`，复现 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_live_f5_allorder_checkpoint_prefix_v1.md`，结果SHA256 `97A3E73E34E8E547ACF41CACC17E186855091A8E28B298578A784C8AC0E894E5`。 |


## 2026-11-03 Five-fiber adaptive preparation

| 仓库相对路径 | 功能与接口 | 输入→输出 | 版本/验证 |
|---|---|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/prepare_v57_fivefiber_promoted_adaptive_manifest_v1.py` | 将已筛选的五纤35个关键键转为显式full37要求，并展开assigned order及m±1；只生成准备清单，不运行射线 | v5 `candidate_selection_manifest.json` + frozen schedule → `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fivefiber_promoted_adaptive_manifest_prep_v1/selection_manifest_prep.json` | v1；实际运行成功；35键、五纤各7键，20个sentinel5明确升级为待执行full37，展开105个fiber/λ/order任务。尚不是最终全阶自适应清单；完整75,375行扫描后需纳入实际命中非候选级次再冻结。代码SHA256 `9F87F2E4083222619EB8931D99B0C7F0BF5D73E71716AFD2882B336EA6DB13F8`；输出SHA256 `2AE3BA1813FAA3B28F8FC34C24B6F5810B071AD38A25983B2E33879A1579D9BB`；复现 ` work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_prepare_v57_fivefiber_promoted_adaptive_manifest_v1.md` |


| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/build_v57_fivefiber_adaptive_selection_from_bound_prefix_v1.py` | 完整all-order checkpoint-bound前缀后处理器；校验5纤×201波长×75阶×37芯完整性，按分支指派、实际有限网格命中阶/邻阶、每个handoff的左右/中点、重算schedule低余量点及2nm mask变化生成full37任务清单；不追迹 | 完整bound prefix + frozen schedule + prep manifest → 新输出目录中的`selection_manifest.json` | v1；`py_compile`与`--help`通过；尚未在不完整主扫描上运行；必需75,375行。代码SHA256 `206B703F279BA8E767C2BB836E1FC5445E21E3B9C57D7B809F291BDC36720534`；复现`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_build_v57_fivefiber_adaptive_selection_from_bound_prefix_v1.md`；结果待all-order完成 |


### `audit_v57_direct_rs_p401_node19_profiles_v1.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_direct_rs_p401_node19_profiles_v1.py`
- Function: reads saved nr64×128 and nr128×256 node19 profiles; independently recomputes half-height crossings with the corrected falling-edge interpolation and reports peak, ROI-edge fraction, image sum, and input hashes.
- Inputs/outputs: two immutable `result.json` files under `v57_direct_tilted_RS_single_node_convergence_v1`; writes compact `v57_direct_rs_p401_node19_profile_audit_v1/result.json`. NumPy; deterministic; no random seed.
- Version/verification: SHA256 `324DA38BD79DEA3B5240FA496CB31FEEFE2E509DE215E4A0E5745CC03944497C`; `py_compile` and execution passed (L1). Scientific status: diagnostic only; ROI-truncated single-node widths cannot qualify instrument FWHM. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_v57_direct_rs_p401_node19_profiles_v1.md`.


### `audit_v57_f1_1nm_pilot_v4_completion_v1.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1_1nm_pilot_v4_completion_v1.py`
- Function: streams and hashes the completed f1 1nm order rows; verifies checkpoint, summary, coverage hashes and all 401 wavelength cells; checks exception classification and bound v57/schedule/source inputs.
- Inputs/outputs: completed f1 pilot directory `v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4`; writes `.../v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4_completion_audit_v1/result.json`. Standard library only, deterministic.
- Version/verification: script SHA256 `3C868E685ED202C0A46AA323E5549F4240C3138BD9E6B38994519C225C8B607B`; result SHA256 `9110D306E26093B2BCDDAA572BFB5A7D24643CCFED312D93DC116D792337095E`; integrity checks passed (L1). Scientific status: f1-only finite geometry, not acceptance. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_v57_f1_1nm_pilot_v4_completion_v1.md`.

### `build_v57_f1_adaptive_refinement_plan_v1.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/build_v57_f1_adaptive_refinement_plan_v1.py`
- Function: validates the completed f1 pilot binding and produces a refinement plan from handoff brackets, corrected detector XY margins and band endpoints.
- Inputs/outputs: frozen candidate schedule and completed f1 summary/checkpoint/coverage; writes `.../v57_f1_1nm_adaptive_refinement_plan_v1/selection_manifest.json`. Standard library only, deterministic.
- Version/verification: script SHA256 `96F5ACA18E1585B40A847283762A2824F14D1EC4960432AEEF3020C16FC6340F`; syntax/execution passed (L1). Manifest SHA256 `902B56BF2E01D47160E6B57B59400E6E9294E298B309D2BB89525CEB03A22E77`; 24 priority handoffs, top 15 corrected margins, endpoints, 520 unique task keys. This is a plan; trace results are separate. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_build_v57_f1_adaptive_refinement_plan_v1.md`.

### `run_v57_f1_adaptive_refinement_v1.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_f1_adaptive_refinement_v1.py`
- Function: traces 37 source-core nodes ×16 primary-NA directions for selected f1 handoff/margin/endpoints and order neighbors; saves per-node direction masks and loss classes with every-ten-task checkpoints.
- Inputs/outputs: adaptive manifest, source node table, frozen v57 trace model; output `.../v57_f1_adaptive_refinement_v1/` with manifest, JSONL, checkpoint and summary. NumPy and existing `wavefront_huygens_pilot.py`.
- Version/verification: SHA256 `151A74F9E4980E007179487F19D2968254B8D039139F6F6AB5315446A611B5BC`; syntax check passed, execution session 58289 active at 170/520 tasks when recorded. No scientific conclusion until complete and hash-verified. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_run_v57_f1_adaptive_refinement_v1.md`.


### `v57_same_anchor_fullcore_gpu_closure_v1.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_same_anchor_fullcore_gpu_closure_v1.py`
- Function: isolated parameterized copy of the full-core direct-RS CPU/GPU runner for f5/400nm/m56; supports ROI, pupil grid, GL pixel integration, backend and selected node; output root is GPU-migration-only. Fixes the descending FWHM crossing interpolation sign; projection width remains diagnostic.
- Inputs/outputs: frozen v57 ZMX/source-node table/wavefront model and direct-RS backend → per-node NPZ, checkpoint and result under `.../same_anchor_fullcore_closure_v1/`. NumPy/SciPy; GPU requires CuPy.
- Version/verification: SHA256 `EC65364ECB566B3EBA83D3BAF6DF6C70C9E24AA818401F3780164E57D4608C11`; static syntax compilation passed (L1); no simulation executed. Bound operator-manifest SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_same_anchor_f5_400nm_m56_p401_cpu_gpu_closure_v1.md`.

### `compare_same_anchor_fullcore_cpu_gpu_v1.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/compare_same_anchor_fullcore_cpu_gpu_v1.py`
- Function: verifies matching CPU/GPU target metadata, node sets, pixel grids and pixel/profile arrays; reports per-node discrepancies and corrected projection-width diagnostics. Requires one selected node or all 37 nodes.
- Inputs/outputs: CPU/GPU run directories with checkpoint/result and per-node NPZ → explicit comparison JSON; NumPy only.
- Version/verification: SHA256 `EFAF0B8D6001E107776128B31AA206802B56A95144F368E8CD2934D2A9B7687F`; static syntax compilation passed (L1); not run because the same-anchor CPU/GPU outputs do not yet exist. FWHM is not an acceptance metric. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_same_anchor_f5_400nm_m56_p401_cpu_gpu_closure_v1.md`.


### `audit_v57_f1_adaptive_refinement_v2.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1_adaptive_refinement_v2.py`
- Function: independently binds the completed f1 0.0625nm adaptive geometry run to its plan/manifest/summary/checkpoint; verifies exact task keys, 37×16 samples, state totals and adjacent-order unions, and compares matched pilot wavelengths where assigned-order sets are complete.
- Inputs/outputs: f1 adaptive plan and run artifacts; writes `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f1_adaptive_refinement_audit_v2/result.json`. Standard library only.
- Verification: script SHA256 `9708AA697A05A493F966EDA8A127A761E048A786A62B1D0874BD06E67682B27D`; result SHA256 `AA73667CC631555375B748F84360F39EAA502A26C6CD6F5D8CCD7926E37AE545`; syntax/execution passed. Finite f1 sampled geometry audit only; no continuous bound, margin refinement, diffraction or FWHM. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_v57_f1_adaptive_refinement_v2.md`.


### `audit_v57_allorder_complete_integrity_v1.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_complete_integrity_v1.py`
- Function: streams the completed all-order scan to verify row/hash/checkpoint/summary binding, exact `(fiber, wavelength, order)` key grid, 37×16 masks and compressed state counts; independently recomputes finite all-order and schedule-candidate union fractions from masks.
- Inputs/outputs: immutable completed run under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/`; writes `.../v57_allorder_complete_integrity_audit_v1/result.json`. Python standard library only.
- Verification: complete scan audit execution passed; exact 75,375 keys, 0 malformed/duplicate/unexpected entries, 44,622,000 direction trials; both finite-grid unions 1.0 in 1,005 cells. The script excludes known-invalid legacy margin fields; exception directions remain separately unclassified. See `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_v57_allorder_complete_integrity_v1.md`. Geometry only, not optical reception or LSF/FWHM acceptance.


### `run_v57_fivefiber_adaptive_refinement_v2.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_fivefiber_adaptive_refinement_v2.py`
- Function: executes the completed-scan five-fiber selected task manifest over 37 source nodes ×16 primary-NA directions per selected fiber/wavelength/order; writes resumable JSONL and atomic checkpoint every 25 tasks.
- Inputs/outputs: verifies the bound prefix manifest/data SHA and selection manifest; outputs `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fivefiber_adaptive_refinement_v2_20261103T183120/`. Depends on NumPy and project ray-trace module.
- Verification: SHA256 `C45170D105DBACB3C61CB66F6A809953D1CB1364DE2042C5A4687E9B5BCA608D`; py_compile/--help passed; PID19976 active, 75/19,920 at last checkpoint. Finite geometry only, no continuous bound/efficiency/obstruction/FWHM acceptance. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_run_v57_fivefiber_adaptive_refinement_v2.md`.

### `audit_v57_allorder_exceptions_v1.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_exceptions_v1.py`
- Function: re-traces legacy exception directions from a completed all-order scan and distinguishes nonpropagating grating orders from unresolved/mixed exceptions; saves resumable per-group results.
- Inputs/outputs: completed all-order checkpoint/raw JSONL; output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_exception_classification_v1/`. NumPy and `wavefront_huygens_pilot.py`.
- Verification: currently executing PID10668, BelowNormal, full run not yet checkpointed; no classification conclusion until completion. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_v57_allorder_exceptions_v1.md`.


### `accelerate_v57_tilted_rs_numba_v1.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/accelerate_v57_tilted_rs_numba_v1.py`
- Function: computes the same scalar direct-RS pupil-to-sensor integral with a fused Numba-parallel CPU loop; retains curved pupil geometry, obliquity, phase, detector coordinates and 3×3 Gauss-Legendre pixel area integration. It is a model-preserving implementation benchmark, not an FFT solver.
- Inputs/outputs: binds v57 ZMX, v60 source-node table, `wavefront_huygens_pilot.py`, and saved p201 node-01 NPZ. Smoke output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_exact_rs_speed_check_v1/smoke_node01.json`; full map replay writes row-checkpointed data under `.../v57_numba_exact_rs_speed_check_v1/node##_p{201,401}/`. Depends on NumPy/SciPy/Numba already present; no installation.
- Verification: SHA256 `93846F2D08651EDA2E82698065765030C97FC666EBC2510608D001C95058B0AD`; py_compile passed. 12-pixel equivalence smoke max relative difference `6.42e-15`. Full 201² replay completed: map max relative error 1.6711e−13; corrected profile FWHM delta −7.11e−15 µm; measured 73.33 s vs direct 618.12 s (~8.43× local speed). Local exact-kernel closure only; ROI is not converged and this is not acceptance. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_accelerate_v57_tilted_rs_numba_v1.md` (SHA256 `CA0A67C30DE365483E59274564342DC4894EC77F62E6B4846EC2ED3A3BE4E0AB`).


### `accelerate_v57_tilted_rs_numba_v2.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/accelerate_v57_tilted_rs_numba_v2.py`
- Function: isolated parameterized copy of the exact-kernel Numba direct-RS replay, adding ROI size selection so a p401 map can be generated without changing v1 or active runs.
- Inputs/outputs: same bound v57 ZMX, v60 source table, wavefront model and p201 reference where dimensions permit; p401 output uses a distinct `node##_p401` path. Requires existing NumPy/SciPy/Numba only.
- Verification: SHA256 `C6C66A177B0422DD21DA22E8097B49AE37C1DDC2EC9098B5DABCE10E949091EE`; py_compile and --help passed. Numba p401 node01 replay completed 401/401 rows in 289.82s; exact direct-map comparison awaits the independent CPU p401 node01 output. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_accelerate_v57_tilted_rs_numba_v2.md`.


### `audit_v57_numba_rs_profile_v1.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_numba_rs_profile_v1.py`
- Function: offline full 201×201 pixel-map/profile comparison of the Numba replay and saved direct-RS p201 node01; reconstructs the same fixed detector projection and computes FWHM with corrected right-crossing interpolation.
- Inputs/outputs: saved Numba node01 map/result and direct p201 NPZ/checkpoint; writes `.../v57_numba_exact_rs_speed_check_v1/profile_audit_v1/`. Uses NumPy only.
- Verification: SHA256 `390C2E507688CDD322C2E32D8964A5E43AB8C2646E94180542CD935F8DACBACF`; syntax and execution passed on the full p201 map; exact pixel/profile closure and corrected FWHM comparison completed (diagnostic only). Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_v57_numba_rs_profile_v1.md`.



### `audit_v57_numba_p401_direct_rs_v1.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_numba_p401_direct_rs_v1.py`
- Function: when both same-key f5/400nm/m56/node01 p401 maps exist, compare full 401×401 direct-RS/Numba pixel maps, detector-projected profiles, and corrected FWHM crossings.
- Inputs/outputs: direct CPU p401 node NPZ/checkpoint and Numba p401 NPZ/result; writes `.../v57_numba_exact_rs_speed_check_v1/p401_direct_audit_v1/`. Uses NumPy only.
- Verification: SHA256 `E3335C19F90135A45AC3DB6AFFAC2B6CAB15E9C0022987350A2CA5E3AE9065EB`; py_compile passed; numerical execution pending because the direct p401 process has not yet emitted node01. Reproduction SHA256 `4FA3FF183AA3E8018C7EA72F94FE72D49EE4B2601F6291638A9A7B50261241D9`. It is an implementation cross-check, not a converged ROI/pupil or full-band acceptance test.


### `run_v57_numba_fullcore_p401_v3.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_numba_fullcore_p401_v3.py`
- Function: prepared, resumable sequential 37-source-node p401 exact direct-RS Numba replay for f5/400nm/m56. Stores fixed detector pixel maps and profiles with normalized source area weights and per-node/per-row hash-bound checkpoints.
- Inputs/outputs: v60 source nodes, v57 ZMX, wavefront model, p201 anchor and v2 exact Numba kernel; intended output `.../v57_numba_fullcore_p401_v3_f5_400nm_m56/`. Uses existing NumPy/SciPy/Numba.
- Verification: SHA256 `94156C3FBC5220C7CD8C5E3EB1EE125C47E3AE083CF8A3EE93001DA7C96A78AD`; syntax check passed; started as PID2760, BelowNormal/one thread, after same-key node01 p401 closure passed; latest run checkpoint has zero completed nodes while initialization/first node proceeds. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_run_v57_numba_fullcore_p401_v3.md` (SHA256 `1D34B90845BF606EC7FAC98C0AE5B624F1DE355FE2E5059D7EE69FB93D33169D`).

### `audit_v57_numba_fullcore_p401_v1.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_numba_fullcore_p401_v1.py`
- Function: prepared full37 fixed-coordinate map/profile aggregation audit; verifies node hashes/weights, recomputes weighted pixel profile, checks profile power closure and corrected half-crossing FWHM, and reports ROI-edge energy.
- Inputs/outputs: only full37 node maps/checkpoints from the runner above; intended output `.../aggregate_profile_audit_v1/`. Requires NumPy/SciPy.
- Verification: SHA256 `33977715350838B3D32C4D57B6E3D90A38E4FD41F3E1ACC626198E9D80A640BE`; syntax check passed, not executed because parent full37 runner is active as PID2760; auditor will run after its hash-bound 37/37 checkpoint. Reproduction SHA256 `1FD739E931A3BEBEF91A53A1DC122922721BB3F0418F8FE01DF8BBAE8EEDC07F`. Any resulting profile remains a single-anchor diagnostic until ROI, pupil, and calibration/holdout convergence.


### `extract_v57_calibration_pixel_area_profile_v2.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/extract_v57_calibration_pixel_area_profile_v2.py`
- Function: derives a calibrated-center fixed cross-dispersion strip from a full-core response, clips each pixel square by the W90 strip and fixed dispersion bins, and reports the extracted profile/FWHM without normalizing away ROI loss.
- Inputs/outputs: p201 full-core response plus W90 pilot result → fixed-strip profile JSON/NPZ in `.../v57_fixed_extraction_w90_pilot_v2/f5_400nm_m56_p201_calibrated_center/`; NumPy only.
- Verification: SHA256 `57903CEB7386B78A4BA83245C1A53B1D2015EA714EFD3DC1CFCCA59416684C1A`; py_compile passed; corrected pixel intersection controls passed. p201 result is truncated and same-response W90 is only a candidate, not acceptance. Earlier v1 SHA `BCB58EE269E5E68E58CD145EFA3DDF8AE06DACFFEF117C93F6E40B9CC0D619EF` is retained invalid because strip inequalities were reversed. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_fixed_extraction_p201_and_p401_node01_pilots.md`.

### `extract_v57_node_fixed_strip_profile_v1.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/extract_v57_node_fixed_strip_profile_v1.py`
- Function: applies a common calibrated fixed W90 and exact polygon pixel-area clipping to a single direct-RS or Numba node map; keeps detector ROI and source-node limitations explicit.
- Inputs/outputs: direct/Numba p401 node NPZ, matching detector metadata checkpoint and p201 W90 candidate → per-node profile/JSON/NPZ. NumPy only.
- Verification: SHA256 `6617D621E42D8C1BCE6C9D1C8B0D73FA765FB4C708D89C1D180AE0836BE78A6C`; py_compile passed. Direct and Numba same-key node profile bins agree with max peak-normalized difference `8.23e-16`; diagnostic only, not a full-core LSF. Reproduction: same pilot reproduction note above.

### `audit_v57_extracted_multipeak_profile_v1.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_extracted_multipeak_profile_v1.py`
- Function: reports every connected interval above global half maximum, local maxima, interpeak valleys, peak-connected width and conservative envelope width.
- Inputs/outputs: extracted profile NPZ/record → multipeak audit JSON. Python/NumPy only.
- Verification: SHA256 `BFBE70F557A218B82EBACDB91D7F2815CFD28C6864A306DF6C95C663DA148949`; py_compile/execution passed. p201 profile yielded 7 above-half intervals, 21 peaks, connected width `60.2264 µm`, envelope `1792.7105 µm`; the rule remains an engineering candidate pending calibration and 794 holdouts. Reproduction: same pilot reproduction note above.

### `audit_v57_pixel_area_clipping_controls_v1.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_pixel_area_clipping_controls_v1.py`
- Function: validates exact polygon clipping/partition area for a 9×9 µm pixel, a half-width cross strip and a rotated two-bin split.
- Inputs/outputs: imports the node extractor geometry helpers → `.../v57_fixed_extraction_w90_pilot_v2/pixel_area_clip_control.json`.
- Verification: SHA256 `BE8CD24852552C07A2019EEF59F72CAE2A2F3AB65179E235E55445AE4AAEEC64`; all expected areas matched exactly (81, 40.5, 81 µm²); result SHA256 `99E67CF42AD6103267E48FEBD44D4E1010384AEA5624839539D4D2EC70879D85`. Reproduction: same pilot reproduction note above.


### `run_v57_numba_fullcore_p601_f5_m61_v1.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_numba_fullcore_p601_f5_m61_v1.py`
- Function: initial p601 f5/365.5nm/m61 full37 Numba runner draft.
- Verification: retained failed; startup referenced nonexistent `f5_365p5nm_m61_nr64_np128_p201_s3/node_01.npz`; PID11284 exited before simulation rows. Do not treat as valid result.

### `run_v57_numba_fullcore_p601_f5_m61_v2.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_numba_fullcore_p601_f5_m61_v2.py`
- Function: corrected input path/output attempt for same p601 anchor.
- Verification: syntax and help passed, but retained failed launch because P201 name was removed while still referenced in the input hash; PID17240 exited before simulation rows. Do not treat as valid result.

### `run_v57_numba_fullcore_p601_f5_m61_v3.py`
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_numba_fullcore_p601_f5_m61_v3.py`
- Function: resumable Numba full37 p601 runner for f5/365.5nm/m61; derives chief-detector center and fixed dispersion projection at the exact target key, enforces common sensor pixel coordinates across 37 nodes, integrates 9µm pixels with GL3, and atomically checkpoints image rows and source nodes.
- Inputs/outputs: v57 ZMX, wavefront model, v60 source table, Numba direct-RS kernel, and same-key p201 nr32×nphi64 node01 reference (hash only) → unique p601 v4 output directory; NumPy/Numba.
- Verification: SHA256 `5AE837865B9401CB0AEEE7BCF67ACE20B0E8B47A5EF2D1EBCB921F0485A7D4FF`; py_compile and --help passed; independent preflight confirmed inputs and unused target path. Started PID23632, BelowNormal/1 thread, row chunk4; checkpoint node01 currently at `40/601`. This is high-risk single-key diagnostic, not fullband acceptance. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_p601_f5_365p5nm_m61_v3_20261103T192510.md` (SHA256 `81F0FEB60B54392C038081CA0434ABFAF9CB35E8B5D371A3CE97DFF8D69A8141`).


### `run_v57_numba_fullcore_p601_f5_m61_v3.py` live checkpoint addendum
- At 2026-11-03 19:28, PID23632 had node01 at 92/601 rows; prefix SHA256 `8F9358C987827A0E4A2D8C37F565615239680F719B75D52EBD48A29373140397`; checkpoint SHA256 `EE4830BF9CDF2EC141A99976B518FE486D2A3E8B6CD0F0942174EB421ED94F04`; stderr empty. This is an incomplete row checkpoint and must not be treated as a completed PSF/pixel map. Run checkpoint snapshot: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p601_v4_f5_365p5nm_m61/run_checkpoint_20261103T192800.json` SHA256 `195163006243B6F21492D9860D4E0318D39B94FC91831555676821148121CB08`.


### Path correction and latest p601 progress (19:30)
- Path erratum: the earlier 19:28 run-snapshot citation accidentally duplicated the repository-relative `work/04_results_and_datasets/...` prefix. Preserve the old line as an erratum record; the actual file path is `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p601_v4_f5_365p5nm_m61/run_checkpoint_20261103T192800.json` (SHA256 `195163006243B6F21492D9860D4E0318D39B94FC91831555676821148121CB08`). The incorrectly doubled path `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p601_v4_f5_365p5nm_m61/run_checkpoint_20261103T192800.json` does not exist.
- PID23632 is still active at BelowNormal, one thread. p601 node01 has advanced to 164/601 rows; prefix SHA256 `B07107D0BB7842E495D6FF824D8F105CAAD8D7EE226CA6F11AC557527BD67620`, node checkpoint SHA256 `D329204A669AE566EE0AFFCB42D0F1058CA96712D76769B883BC54E9FA49B911`; top checkpoint `RUNNING` SHA256 `1B1541D2E86C521915DA0537FF23F6807AF319761C89BAB4D26A6FF7BDA152F2`; stderr bytes `0`. No complete p601 source-node map or profile exists yet.

### 2026-11-03 — v57 full-core p201 pupil-refinement runner
- File: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_numba_fullcore_p201_f5_m61_nr64_np128_v1.py`
- Function: resumable 37-node non-coherent direct-RS image synthesis at f5/365.5nm/m61, fixed 201×201 sensor ROI, NR64×NPHI128 pupil, GL3 pixel-area integration; same pixel grid and detector projection enforced across source nodes.
- Interface: `--threads`, `--rows-per-chunk`, `--output-dir`; inputs are v60 source table, v57 ZMX, wavefront model, Numba kernel and hash-bound same-key p201 NR32×64 comparison reference. Output is per-node pixel maps/checkpoints plus aggregate metadata in a unique run directory.
- Dependencies: project Python, NumPy, Numba. Validation: `py_compile` and `--help` passed; launched PID2668 BelowNormal/one thread; numerical result pending. This is a local one-factor convergence diagnostic, not an acceptance model.
- Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_p201_f5_365p5nm_m61_nr64_np128_v1_20261103.md`.

### 2026-11-03 — sampled direct/Numba RS pixel closure
- File: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f5m61_p201_node01_direct_numba_pixels_v1.py`
- Function: independently evaluates 3×3 pixel-area direct complex RS at 16 selected sensor pixels and compares against Numba queries and stored NR64×128/NR32×64 pixel maps.
- Interface: run with project Python from repository root; inputs are the saved p201 node01 maps and the bound v57 source/wavefront/ZMX through the existing accelerator geometry setup; output `result.json` in `v57_f5m61_p201_node01_direct_numba_pixel_closure_v1`.
- Dependencies: NumPy, SciPy, Numba. Validation: syntax and execution completed; max sampled direct-vs-Numba relative error 5.48e-15. Diagnostic pixel closure only, not full-map convergence or scientific acceptance.

### 2026-11-03 — prepared p201 NR128×256 pupil level
- File: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_numba_fullcore_p201_f5_m61_nr128_np256_v1.py`
- Function: planned resumable full37 direct-RS Numba map at fixed p201 ROI with NR128×NPHI256 pupil; one-factor pupil refinement relative to p201 NR64×128.
- Interface/output: `--threads`, `--rows-per-chunk`, `--output-dir`; unique target `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p201_nr128_np256_v1_f5_365p5nm_m61/`.
- Dependencies: project NumPy/Numba. Validation: compile and help pass; prepared, not launched pending CPU capacity. Diagnostic only. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_p201_f5_365p5nm_m61_nr128_np256_v1_20261103.md`.

### 2026-11-03 — pixel closure reproduction record
- Reproduction for `audit_v57_f5m61_p201_node01_direct_numba_pixels_v1.py` saved at `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_f5m61_pixel_kernel_closure_v1_20261103.md`, SHA256 `69817192EB6BE578B13A02C848FF8C351A6A3D450434377F8FF22533A4B8BC9F`.

### v57 p201/p601 nested ROI pixel-map audit v1 (2026-11-03)
- Path: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p201_p601_nested_roi_v1.py`
- Function: loads completed same-key p201/p601 node maps, validates NPZ hashes and physical input identities, aligns by global pixel indices, compares the common subarray bitwise, and reports map energy outside the smaller ROI and saved edge fractions.
- Inputs/outputs: hard-bound p201/p601 node01 NPZ+metadata under `work/04_results_and_datasets/.../v57_numba_fullcore_p201_nr64_np128_v1_f5_365p5nm_m61/` and `.../v57_numba_fullcore_p601_v4_f5_365p5nm_m61/`; writes `.../v57_p201_p601_nested_roi_audit_v1/result.json`. NumPy + Python stdlib.
- Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_p201_p601_nested_roi_audit_v1_20261103.md`. Validation: executed, hashes verified, same-index submaps exactly equal. Scope is node01 ROI/truncation diagnostic only; no FWHM/acceptance claim. SHA256 `6BF84D8D3D5D97ED144D0C87F5A23A8A38D353F5D9A8E0A6197A03B53A801EFF`.


### v57 candidate-envelope vs 2nm all-order hit audit v1/v2
- v1 file `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_candidate_v1_vs_allorder_hits_v1.py`; v1 run `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_v1_allorder_hit_key_audit_v1/result.json`. It completed the raw scan but its assigned-pair comparison incorrectly counted 1,000 odd-λ fiber pairs absent from the 2nm source, and its JSON duplicate key overwrote one sidecar digest. Preserve v1 output as superseded audit, do not use its assigned-pair validation or sidecar hash field.
- Corrected v2 file `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_candidate_v1_vs_allorder_hits_v2_even_alignment.py`, SHA256 `205E198436E32D258935E8D053D443A9D3E84B87F311ACE61CD5188F2ED949B9`; reproduction `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_candidate_v1_allorder_hit_audit_v2_20261103.md`, SHA256 `A61E77FC354D1B98F8B2CED4654312EA7AC4264CB27B3BD270356D8BDF95052F`. The v2 run is `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_v1_allorder_hit_key_audit_v2_even_alignment/result.json`, SHA256 `DA075C9BB6DAD6D32470D98BAC76AA39C746346D8D4A1A0E5A012FC8F4DE1EB5`.
- Interface: `--preflight-only` validates frozen inputs without scanning; `--run` streams the all-order JSONL, validates row/node/direction/mask/first-loss counts, compares assigned schedule only on even wavelengths present in the 2nm dataset, and separately writes detected-hit omissions and legacy exception-key sidecars. It emulates v4 task-set closure for sampled even-grid hits only. Dependencies: Python stdlib.
- Inputs bound: 1nm candidate manifest SHA256 `2E7F8D49A60E9A9FC4A95DFA5905A529479869ED060E8D918CD31C9FA58FF706`; 2nm all-order 75,375-row source SHA256 `2B0FDCADD3FD0CD4D0213CDD02D26D5D01117D989F612B5EFC19F1C71A34E2D4`. v2 outcome: 2,367 per-order detector-hit keys; zero candidate/adjacent omissions and zero nonadjacent nonassigned sampled hits; assigned schedule exactly matches on scanned even λ (0 mismatches), while 1,000 odd-λ fiber pairs are explicitly untested by the 2nm source. v4-emulated even-grid hit closure missing=0.
- Sidecars: empty omitted-hit file SHA256 `E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855`; exception keys file SHA256 `7B59C19E999DDB7E6B7211890B265A8F565B79FBCD0F0B9A96F5D49012DE805C`. The raw all-order scan has 46,915 exception keys / 27,773,440 exception ray records. At the current classifier checkpoint (20,380/46,915), bound JSONL prefix SHA matches checkpoint; 20,377 keys are classified nonpropagating, 3 are unclassified/mixed, and 26,535 remain pending.
- Validation: v2 syntax/preflight/scan and hash/schema checks pass (L1; finite-grid comparison L2). This is not continuous-band/NA coverage, not physical obstruction/efficiency, and not LSF/FWHM acceptance.

### v57 p201/p601 nested ROI audit v2, nodes 01–02
- Code: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p201_p601_nested_roi_v2_nodes01_02.py`, SHA256 `AE71F96CAE8C449D30F95E3FB2E098A6B41D192246D7395E3C772335EBC38CA9`.
- Function: validates checkpoint-bound p201/p601 NPZ files for source nodes 1 and 2, exact physical source/input binding, identical global pixel-index overlap, pixel-map differences, perimeter fractions, and all stored half-height crossings around each global main peak.
- Interface/dependencies: run from repository root with project Python; NumPy + Python stdlib; no arguments, reads existing outputs only and refuses an existing output directory. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_p201_p601_nested_roi_nodes01_02_v2_20261103.md`.
- Result: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_p201_p601_nested_roi_audit_v2_nodes01_02/result.json`, SHA256 `FD85E042E005EE9DEC8B3E8D85B8DC2F882BBE7D301DCB7519596244D0342618`. Both source nodes are bitwise identical on the common pixel subarray; p201/p601 total map energy ratio ~0.112; projected-profile widths grow from ~1.80mm to ~5.40mm as ROI expands and remain near the stored profile domain. This is only a two-node ROI truncation/closure diagnostic, not a full-core, W90, or FWHM acceptance result.

### 2026-11-03 — same-anchor f5/400nm/m56 CPU/GPU closure and full-core batch
- Runner: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_same_anchor_fullcore_gpu_closure_v1.py`, SHA256 `ec65364ecb566b3eba83d3baf6df6c70c9e24aa818401f3780164e57d4608c11`.
- Comparator: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/compare_same_anchor_fullcore_cpu_gpu_v1.py`, SHA256 `efaf0b8d6001e107776128b31aa206802b56a95144f368e8cd2934d2a9b7687f`; compares checkpoint-bound per-node pixel maps/profiles with fixed thresholds, diagnostic FWHM only.
- Energy auditor: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_same_anchor_cpu_gpu_energy_v1.py`, SHA256 `57f33ee6d4fe7b356465c6052ad327f4e05ddba43c383d606bd4df2a8c353ad8`; checks pixel-map/profile energy accounting without extrapolating outside the ROI.
- Inputs: isolated operator manifest `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_p401_node19_closure_snapshot_v1/evidence/manifest.json`, SHA256 `4107687b6615e70886c5330356f1f9d9b753333af2d1a1f7d2940b87aebe95b4`. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_same_anchor_f5_400nm_m56_p401_cpu_gpu_closure_v1.md`. Node19 snapshot: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_p401_node19_closure_snapshot_v1`.
- Validation: CPU/GPU same-node semantic closure passed (pixel rel-peak 1.53e-17, profile masked relative 2.13e-13, ROI energy delta 0); measured 38.7x node speedup. It is not science acceptance. Authorized full37 GPU batch is a separate checkpointed run, currently preparing.

### 2026-11-03 — same-anchor full37 GPU audit and nominal batch preparation
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/verify_same_anchor_gpu_full37_snapshot_v1.py` — checks the 37 raw NPZ hashes against the remote audit manifest, binds them to checkpoint/result/model hashes, verifies each NPZ map/profile exactly against the checkpoint, reconstructs weighted full-core map/profile, and compares node19 against its CPU reference; SHA256 `203A8DBE91A32A79EC2377F37FBC40890A2831CF2660670A38EE67314671B50E`.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_fiber_batch_v1.py` — same direct-RS model as the validated v1 runner, with fiber selection added to source-node loading, metadata, and output naming; SHA256 `36D7DD603781221140A167C2C8BBC81EA94F9608B4E301AE2FF78B4ED40BBF1C`.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/run_v57_nominal_gpu_coarse_screen_v1.py` — builds 13 nominal rows from the calibration plan, runs them sequentially, refuses existing outputs, records per-row result/checkpoint hashes, and enforces a 2GB disk reserve; SHA256 `C74D18301B64DD18E5E8525A6436DDD6E99664EB1183AD6640A4B472B122B7F7`.
- Full37 verification: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_p401_gpu_full37_v1/evidence/local_full37_verification.json`, SHA256 `5A1F35EC1D676B4B2A8F2FBFF4F3A2AF79AAB2E6373E6B94C7DF868228BD068D`. Validation: all 37 NPZ hashes/schema/checkpoint maps match; reconstructed map/profile relative peak errors 1.32e-16/4.70e-13; node19 CPU/GPU pixel/profile errors 1.53e-17/5.11e-14. This is backend/transfer closure, not acceptance.
- Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_nominal_gpu_coarse_screen_v1.md`. The planned 13-row screen is prepared, not yet started.


### v57 GPU nominal scout resume v2 (2026-11-03)
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_fiber_batch_v2.py` — same v1 direct-RS and pixel-area formulas; excludes chief-ray calibration samples unless `status=ok`, records rejected points, enforces target validity, ≥4 valid samples per side, and contiguous remaining sample spacing. Emits full-core 37-node candidate outputs only after completing each row. SHA256 `BFD7DEEA0132C74C9CD31B41DF05A527656E31F822813DBA8D7894E2B4C5F347`.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/run_v57_nominal_gpu_coarse_screen_v2.py` — validates the exact v1 `FAILED_ROW` seed and schedule, carries forward only verified f5/400nm/m56 row1 as v1 evidence, and resumes at f5/200nm/m110 without re-running row1; then continues remaining rows with 2GB disk reserve gate. Python stdlib; SHA256 `4C1667935860BAF4952C6BEDE5E87CC376733821480591608C34C8A3F6BB02F6`.
- Inputs: plan manifest `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_extraction_calibration_plan_v1/manifest.json` (SHA256 `4B152241907DF6B0AA8E629855C3446632733738A4F76C2199223D5C239EEF78`), candidate schedule SHA256 `C2AC8D7A91204F66690E14E74CAEEF4EAB5F9DDE918F09D6812ECA460E797238`, operator manifest SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1F7D2940B87AEBE95B4`. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_nominal_gpu_coarse_screen_v2.md`.
- Validation: AST and 13-row plan/seed alignment pass. Remote 200nm/m110 field preflight found a valid target chief ray and 84 valid calibration points; 12 invalid points clipped at P3_exit and are excluded. Live row2 started and had 7/37 nodes at last check; no science/acceptance claim.


### 2026-11-03 — v57 edge ROI nested GPU diagnostic

| File | Function, interface, inputs/outputs and validation |
|---|---|---|
| `multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v4.py` | CLI positional parameters `NR NPHI PATCH NSUB BACKEND NODE_ONLY WAVELENGTH_NM ORDER FIBER`; full37 virtual ROI image, active detector mask, active/off-detector patch power, checkpoint and per-node NPZ. SHA256 `061D67937D7BB9161192500AF0D2157534B2BABBAA22137C60EDCCA7D8E3D57B`. Ran f5/200nm/m110 NR64×128/p401/GL3 GPU, 37/37; local/remote checkpoint and NPZ hashes verified. Result is edge diagnostic only; its full-patch projection FWHM is not the frozen extraction metric. |
| `multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_p401_overlapcheck.py` | Same p401 model with unique overlapcheck output root; one selected source node is independently recomputed to test nested-map reuse. SHA256 `E008EA319BBE931B2A063B862F5F395D91E370D2D7CF5A392A9E9B309EF87443`. Node19 map hash and all 401² pixel values match previous p401 output exactly. |
| `multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v5_nested.py` | First nested ROI v5 implementation; checkpointhash-gated p401 center reuse and p601 ring calculation. SHA256 `C6C4DACE092189BFE395E18E1DD180A00143CD019F507980295EFBB1921627DF`. Actual launch exited at preflight only due a mistyped operator-manifest SHA; no simulation output. Retained as failed version. |
| `multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v5_preflight.py`, `.../v57_fullcore_gpu_roi_closure_v6_preflight.py` | Remote identity/hash preflight diagnostics, no propagation. SHA256 `9CE8188076A76513A376FCD6455D07702BA8709F9FB5E12BE4718AF43F4C332` / `A3CF533077E8FCB191C9B16006D96C0F18D5CEE738387ED8D8E7307C825BC61D`. v5 identified operator hash mismatch; v6 all 13 checks passed. |
| `multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v6_nested.py` | Corrected nested p601 runner. It verifies exact model/source/centerline/sampling hashes and all 37 p401 NPZs, reuses 401² map pixels and propagates only 200,400 newly introduced ring pixels per node. SHA256 `052C0EA2212D9316A56D4DFB4F708F45ABB8487D64A647EB6A320F2893EAAA4C`. Running at last checkpoint (PID37140, 16/37); final ROI comparison pending. Reproduction: `.../REPRODUCTION_v57_fullcore_gpu_roi_closure_v6_nested.md`. |

### 2026-11-03 - v57 p801 nested ROI and fixed aperture audit

| File | Function, interface, inputs/outputs and validation |
|---|---|
| multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fixed_aperture_nested_roi_v1.py | CLI reads p401/p601 result, checkpoint, node NPZs, virtual ROI sidecar and operator manifest; verifies all 37 node hashes, computes W90 from unmasked virtual ROI, fixed-width profiles from active detector maps without renormalization, and nested common-crop pixel differences. NumPy; imports analyze_fixed_extraction_batch_v1.py. SHA256 0B91BBAD1D24B331B8B05B23349BF886D717ECA8AE3740A9BBFCFD4F5469DB6C. Result audit.json SHA256 39E1B7AB5A4E71F123108130A4CCD087B6EF60EEAAA4C02D215CCD76C154D0A8; pilot only. |
| multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v7_nested.py | Extends exact p601 center ROI to p801 by reusing the checkpoint/hash-bound 601x601 center and calculating only the new ring; same f5/200nm/m110 direct-RS model, NR64x128, GL3, 9um pixels. SHA256 D4D1028C6A304A827D06DD1F87B5060F2A9DAB96C871A77A335BF369DDBC5AE7; remote run02 started, first checkpoint 1/37. |
| multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_run_p801_guarded_v2.py | Sequential per-node wrapper with exact code hash, checkpoint/NPZ validation, and a 2GB plus 10MB free-space gate; uses absolute project root. SHA256 99DBC831CFB9B71F2F307D21BF52C5917320DF9C1353771F4046FBB8CDA33351. v1 cwd failure is retained in remote log; no propagation occurred. |
| Reproduction | work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p801_and_fixed_audit_v1.md |
| Interpretation | p401 and p601 virtual W90 are 3268.902um and 4898.993um; pilot common width 4898.993um gives active-map FWHM 0.126504nm and 0.185682nm. These are finite-ROI, single-anchor diagnostics; no frozen branch W or acceptance. p401/p601 common maps match exactly. |

### 2026-11-03 - p801 resume repair v8
- v57_fullcore_gpu_roi_closure_v8_nested.py: repairs module-scope profile-axis variable shadowing during checkpoint resume; permits only v7-to-v8 runner-hash transition when all other input hashes match and validates each node NPZ before reuse. Physics/propagation formula unchanged. SHA256 9EFCB36088599FDB0F8378F140ED5BA074B860A2A92E4B2AC25AC1F594A66AA4.
- v57_run_p801_guarded_v3.py: absolute project root, v8 runner hash pin, sequential source-node resume, checkpoint and NPZ hash validation, and 2GB+10MB space gate. SHA256 49CA012B7CD00F3EA413F7B2C327027531C57DBFCF2C5279E647ABDE4DE1646D.
- Reproduction addendum in REPRODUCTION_v57_f5_200_m110_p801_and_fixed_audit_v1.md. run02 failed on node2 statistics, leaving node1 intact; run03 resumed from node1 and is active at node2.


### 2026-11-03 — v57 1 nm full-scan integrity and adaptive optical follow-up selection

| File | Function, interface, inputs/outputs and validation |
|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_1nm_fullscan_adaptive_selection_v1.py` | CLI `--scan-dir --out`; streams final scan, verifies checkpoint hashes/task keys, aggregates assigned/expanded masks, and prepares follow-up points. SHA256 `5D5B26059D9E3014BD982295B77E18B893BD362A39BE686CC1B2095AA93C654F`. Runtime failed at final Counter aggregation after scan integrity checks; preserve as failed version. Reproduction `.../audit_v57_1nm_fullscan_adaptive_selection_v1_REPRODUCTION.md`. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_1nm_fullscan_adaptive_selection_v2.py` | Same interface; fixes final state-counter aggregation and exact-key/reconciliation reporting. SHA256 `CD5EA98F719E5D5C6F0BCE74D43DD0EAC55235BF0DE6914BD8E576B0A324783E`. Runtime completed successfully, exact manifest keys 8,421/8,421, 2,005 fiber/wavelength pairs, zero malformed/duplicate/missing/unexpected keys and zero raw-union summary mismatches. Outputs `result.json` SHA `7DA211FB503903F2893DFD84925A2A15551852C77CB510E14BC0547480BCC494` and `gpu_adaptive_plan.json` SHA `A4705675C353043167EDF383E24A4D654B4A01E494D027DFB57FDDD572ED3809`. Reproduction `.../audit_v57_1nm_fullscan_adaptive_selection_v2_REPRODUCTION.md`. Geometry scheduling aid only, not PSF/FWHM validation. |
| multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v9_nested.py | P1001 nested direct-RS GPU ROI runner; validates p801 37-node checkpoint and every node NPZ hash, reuses only verified 801² center crop, propagates new ring, writes isolated p1001 outputs. Same v8 physics/operator; ROI/path/reuse constants updated. SHA256 `97604CBBD92DC446468181AE1BB8D323EAB2110A1373801C1B431249E82F2FA9`; static AST pass; GPU run active. |
| multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_run_p1001_guarded_v1.py | Sequential P1001 remote wrapper; sets isolated PYTHONPATH/CuPy cache, refuses preexisting output, pins runner hash, checks each checkpoint/NPZ and keeps >2GB free. SHA256 `322A017E2C3DF10E9A22CBE8CDF7255FCE021A6B1FA42E9AE7DBE5954991A4D4`; active run wrapper PID60649. |
| multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fixed_aperture_nested_roi_v2.py | Extends nested p401/p601 audit to p801; validates 37 NPZ hashes per level, detector mask semantics, virtual W90 and fixed active-map profile, and common-crop pixels. SHA256 `F8CDF877B390B2A6C9FACFB8046ECFD280A4463038B93B27A5AA88978D88CD4A`; output `.../fixed_operator_roi_audit_f5_200nm_m110_v2/audit.json` SHA256 `B5C033400A1E81620B3AA7B7FAFD31B549B42794302A24701A2356A494FC3B79`; pilot, not acceptance. |
| Reproduction | `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p1001_nested_roi_v1.md`. |
| multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v10_nested.py | P1201 nested ROI GPU runner; verifies p1001 checkpoint and all node hashes, reuses verified 1001² center and computes added ring using unchanged direct-RS/pixel integration model. SHA256 `DE074697795BA43ECD3C1760B317D62D62C3B04B515F242DA8D92FF020ABF523`; remote GPU task active. |
| multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_run_p1201_guarded_v1.py | Sequential P1201 orchestrator, exact runner hash pin, isolated PYTHONPATH/CuPy cache, per-node checkpoint/NPZ verification, 2GB disk floor. SHA256 `4BAA112F6FE7F63EDA9C47ACA9C0C1F7C0372D75A01FAB92B430AF9C51BAD2ED`; wrapper PID73510. |
| multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fixed_aperture_nested_roi_v3.py | Four-level p401/p601/p801/p1001 nested ROI audit; verifies checkpoint/NPZ hashes, nested parent checkpoint bindings, active/virtual map semantics and common-crop equality, W90 and fixed pilot width profiles. SHA256 `5DC8FFD5CB38D9BF85C1C543F43BA2D7DC790348B8DEB810B694EE42610CC115`; result SHA `FC5EED083840582E2851BA8D46DD25BF6D0EF931A669B472368E0FA17188DDAD`; not acceptance. |
| Reproduction | `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p1201_nested_roi_v1.md`. |


### 2026-11-04 — p1201 nested ROI audit and p1601 continuation

| File | Function, interface, inputs/outputs and validation |
|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fixed_aperture_nested_roi_v4.py` | CLI extends the nested full-core ROI audit to p401/p601/p801/p1001/p1201; checks all 37 NPZ hashes per level, runner pins, p801→p1001→p1201 checkpoint binding, map/mask consistency, W90, fixed active-array profile, aperture/ROI edge contact and nested crops. NumPy plus `analyze_fixed_extraction_batch_v1.py`. SHA256 `542B13211BF2F58FD3E7CAEA5301851A1C21C672C5D5367C265F88CEF5F2D077`; remote audit output SHA256 `AAF70B46CFC501D63760F39E36D179EED01460D796440A582335E47786F1A4A8`. Pilot only, ROI not closed. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p1201_nested_roi_v1.md`. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v11_nested.py` | CLI `NR NPHI PATCH NSUB BACKEND NODE_ONLY WAVELENGTH_NM ORDER FIBER`; p1601 version reuses only hash-verified p1201 central map and propagates the outer ring under unchanged direct-RS/pixel-area model. SHA256 `F8F52FDF84D6E3C50834E7AD16AB06436BE40E93B7EFA80F824DF2C28B350442`. Remote p1601 run active, wrapper PID 91089; first node 1/37 verified; not an acceptance result. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_run_p1601_guarded_v1.py` | Sequential per-node runner wrapper; validates exact runner hash, refuses existing output, verifies each NPZ against checkpoint and keeps at least 2GB free. SHA256 `1DB90252F49AB759A9EF26009DF38A5C6FB9EF7300125DC7E39059CFE802EFAC`. Remote log is `p1601_f5_200_m110_nr64_np128_20261104_run01.log`. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p1601_nested_roi_v1.md`. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p1601_nested_roi_v1.md` | Captures p1201 parent hashes, p1601 runner/wrapper hashes, launch command, output/log paths, resource reserve and pilot-only acceptance limits; updated as the run progresses. |
| Validation | p1201 five-level audit: W90 rises 3.269→4.899→6.529→8.159→9.789mm; fixed pilot active-profile FWHM rises 0.126504→0.185682→0.247423→0.309227→0.372006nm; p1001→p1201 outer-ring share 30.53%, active common crop exact. Aperture strip intersects ROI boundaries at every level, confirming no closure. Operator manifest stays `engineering_rule_pending_numeric_freeze`; full branch calibration/holdout and all-band acceptance remain pending. |

### 2026-11-04 — p1601 six-level ROI audit v5

| File | Function, interface, inputs/outputs and validation |
|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fixed_aperture_nested_roi_v5.py` | CLI requires `--p401`, `--p601`, `--p801`, `--p1001`, `--p1201`, `--p1601`, `--operator-manifest`, `--analysis-module`, and `--output`; checks result/checkpoint identities, all 37 NPZ SHA values per level, map/mask alignment, nested checkpoint links and then reports W90, fixed active-array profile, edge/ring power and common-crop differences. NumPy and `analyze_fixed_extraction_batch_v2_stream.py`. SHA256 `E73CF1DDF3F5884A21D1339186692BE8A990012B62F4D74814ED34517D61B654`; syntax compile passed. Pilot ROI diagnostic only; p1601 run/ROI not yet closed. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p1601_nested_roi_v1.md`. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/analyze_fixed_extraction_batch_v2_stream.py` | CLI `--operator-manifest --response-manifest --output-dir` with optional `--allow-incomplete-branch-pilot` and `--resume`; streams branch W90/fixed-profile analysis with per-branch checkpoints and input SHA binding, calling existing v1 core analysis. SHA256 `FC51A57870B2A6674ED6FEF363EB50185F5D2A00CB3430D1C508140E8366016D`. Full branch calibration/holdout use and numerical acceptance remain pending. |
| Reproduction | `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p1601_nested_roi_v1.md`; SHA256 `AB5D9772D157D02BD8D2E999C3EF3E1A573E46C8964C7C5941BD0C3B9A4BA591`. |


### 2026-11-04 — all-branch chief-ray geometry mapping refinement

| File | Function, interface, inputs/outputs and validation |
|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_all_branch_geometry_mapping_v1.py` | CLI `--output-dir`; streams existing 1nm `order_samples.jsonl`, computes accepted-ray array-edge margins and samples chief-ray PCHIP inverse-dispersion mapping for all 375 fiber/order branches at 0.5nm fit / 0.25nm independent heldout. NumPy/SciPy and existing `wavefront_huygens_pilot.py`; writes branch JSONL/checkpoint/summary. SHA256 `4F437F049B0FAC7859F1F7ACD079C3D450FD0E76760F5D014BE8A6629A9E2631`. Summary SHA `D5AE8431A9D1B570AD8821D183F9C9B1F8088EC736A5B1B0AAD8568228153C67`; sampled max error 3.1945e-4nm, not acceptance. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_all_branch_geometry_mapping_refine_v1.py` | Runs level2 0.25nm calibration / 0.125nm heldout for all 375 branches and per-branch checkpoints. SHA256 `0B8CDB549B2066EA9015DDCB933998E1F0E7EAAB167E4CB37CE49F91101A3735`. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/finalize_all_branch_geometry_mapping_refine_v1.py` | Non-retracing key/hash audit and summary finalizer for the 375 level2 branch JSON outputs. SHA256 `AFA095552990631335FD7E9CF8E99D2CDB34C3ECB12A643EEF92974B10A546B2`; summary SHA `D3E019EF1C9739CAEDBD09C601A4C8DBB2C4366C1C2E9067502644A1823FF72C`; sampled max 5.4744e-5nm, p95 5.0577e-5nm, 0 invalid. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_all_branch_geometry_highrisk_refine_v1.py` | Superseded first attempt; retained with SHA256 `E700EB786EC5FE3FB2791C920043A153E9A6763AB31D8FD010F403B8C4023D8C`. Input loading failed before traces; no result. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_all_branch_geometry_highrisk_refine_v2.py` | Corrected high-risk refinement on 62-branch union (top mapping error, curvature, lowest accepted-ray edge margin, prior critical neighbors), 0.125nm fit / 0.0625nm independent heldout. SHA256 `0AB4EC5B669DF561D3A3E77EE8DCFA82636C3CAC15441C2D0F3D6A8A81373801`; summary SHA `D5041A9A45AB0D215974C02A66319A53F6C138C3ED7D1D4EDFD197D1953A1F16`; sampled max 6.0533e-6nm, 0 invalid. |
| Reproduction | `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_all_branch_geometry_mapping_v1.md`, SHA256 `A4A3C5D22BAE4FD09E4A6964DF256E561826BEEAD85E047B8D88B3BE6C718C28`; execution log `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_all_branch_geometry_mapping_v1/audit_execution_log.md`, SHA256 `1A8B4A62BA8D6E197005A60AD566F8098C0ED9D622F8D6DD775D6B64DB16AFAB`. |
| Validation boundary | Geometry-only empirical heldout residuals, not rigorous continuous bounds or optical acceptance. 24 branches have <0.05px minimum accepted-ray edge margin in the existing 1nm scan; full-core PSF, active-array signal loss, fixed extraction and FWHM remain pending. |



### 2026-11-04 — six-level ROI audit and p2001 continuation

| File | Function, interface, inputs/outputs and validation |
|---|---|
| work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fixed_aperture_nested_roi_v5.py | Six-level p401-p1601 nested ROI integrity and diagnostic audit. Validates every node hash, operator/identity, map-mask and parent-checkpoint chain, then computes local-ROI W90, fixed active-array profile, ring/edge fractions and common-crop differences. SHA256 E73CF1DDF3F5884A21D1339186692BE8A990012B62F4D74814ED34517D61B654; ran with core analyze_fixed_extraction_batch_v1.py SHA 4D208A600249CC439C5A0C58FBB7F4ED853D0742BAEDC76139AB14193973AD0A; output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v8/audit_nested_roi_v5_result.json SHA F25EA36B3ABBA916F1E88A84A35DA7BE73FECF43972A0D9922A685625792B00E. PILOT_NOT_ACCEPTANCE; p1601 ROI not closed. |
| work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v12_nested_p2001.py | P2001 nested ROI GPU runner. Reuses only all 37 hash-verified p1601 central maps and computes the new ring, preserving NR64xNphi128, GL3 pixel integration and frozen model/operator inputs. SHA256 00A38AF861E6D07FE6BD2E2A4C8B6A4A8E6B86410CCB854DEF75D29C4F31CAEB; node1 ran successfully and node2 is active. |
| work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_run_p2001_guarded_v1.py | Sequential wrapper; pins runner hash, checks unique output, per-node checkpoint/NPZ SHA and enforces 2GB minimum free space. SHA256 18C0856EAD44A5318C4BA7C590D5D3FB4E9C137D556F725D1C5D48B0E5180A3F; wrapper PID128359 active at last check. |
| work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p2001_nested_roi_v1.md | Remote command, input hashes, p1601 parent binding, resources, status and post-run audit requirements. SHA256 1CB1632089794E17AD748994987AC177D6B5542146D693FDEA1811BE0748FC91. |


### 2026-11-04 02:29 +08 — p2001 node5 verified
- Same remote wrapper PID 128359 remains active; node5 completed and was hash-verified, node6 PID 134028 started. Node5 elapsed 161.9s; NPZ SHA256 `D4D16FC7D548D0E551D78881C5D9C4367F0F916842B701D19D76E19AF54B3039`; result SHA256 `D094CF8D5620678FACA71735DB4B7CF12340CE2DE37AB65945BC792B72566C01`; checkpoint SHA256 `B71CD078CA24AD8CD932EACE2888188E749C1B02308D187094B7FF6952815990`.
- `/mnt/stack_simu_data` free bytes `30,705,491,968`; RTX4090 reported 100% / 1246 MiB. Active wrapper log is `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2` (literal space before `2`); log tail verified node5 and node6. No restart/resubmission.
- Local run manifest `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v9/run_manifest_p2001.json`, SHA256 `d9e327d7349dff75be27d067528d545634b2adce5ee04307208d4c335d7a2132`. This remains a single-anchor ROI diagnostic, not acceptance.


### 2026-11-04 02:44 +08 — p2001 node10 verified
- Same wrapper PID 128359 active; node10 verified, node11 PID 139599 started. Node10 elapsed 166.3s; NPZ SHA256 `DAA0E5BDE27EA5680859A98D3434B4A619D3075F970AE3778EAE020E9A7E780E`; result SHA256 `A3546843B878B1437A4EAB982B4EAEB3D2E3732A0A020C430FAC183B75F42053`; checkpoint SHA256 `A02D5EF45B95762E707C07FA0CCE29A6851E4BDAA77173A894380348DEA11F5B`.
- Free disk `30,554,914,816B`; RTX4090 at 100% / 1246 MiB. Active log remains the literal path `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`. Single-anchor ROI diagnostic only; no ROI-tail error bound or fullband acceptance.
- Live manifest path `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v9/run_manifest_p2001.json`, SHA256 `15e18ff9a17f8e1802bab5a2625f90d711db0b77661ce48c1709955d1a823020`.


### 2026-11-04 02:58 +08 — p2001 node15 verified
- Same wrapper PID 128359 active; node15 verified and node16 PID 145643 started. Node15 elapsed 167.7s; NPZ SHA256 `BD20C3AA816EEB9FBEFE3BF3598F954A3422DBE4D2E05AC18BB253415864AD5C`; result SHA256 `3255D34C353AE423DCB56B784EBAA97911895D8EF72AC899A05D8CDD365E2735`; checkpoint SHA256 `43729CED9FB02B4A61FE77A2BE967EE6663206410A4344F9E4956B6B9A6EC903`.
- Free disk `30,404,263,936B`; RTX4090 at 30% / 1246 MiB. Active log remains `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`. This is still a single-anchor ROI diagnostic without an ROI-tail bound or fullband acceptance.
- Local manifest SHA256 `5bffd4d46f2455b9152165345692e50bf1bc659b034bad9be96af857452f9d09`.


### 2026-11-04 03:12 +08 — p2001 node20 verified
- Same wrapper PID 128359 active; node20 verified, node21 PID 151295 started. Node20 elapsed 168.9s; NPZ SHA256 `4C9CE30F23D34BA2BD4C69CEFAC7908EE3E5B7EB0E0500DA6E951DCD9203E4F4`; result SHA256 `3AE227C90254F4218D61292D51A8A6AD4A66D24F1067E04F76E2618EC80F1EAE`; checkpoint SHA256 `EF65AD1BD4804492865E96C90BA112E21AA4C027167B1F6A9868D436A058BA0A`.
- Free disk `30,253,563,904B`; RTX4090 at 100% / 1246 MiB. Active log remains `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`. Still one-anchor ROI diagnostic, not acceptance.
- Manifest SHA256 `651a11b47f39b9ebb688c18dbeecbf18239942a929306665e526a914fbf5a113`.


### 2026-11-04 03:28 +08 — p2001 node25 verified
- Same wrapper PID 128359 active; node25 verified and node26 PID 157316 running. Node25 elapsed 170.5s; NPZ SHA256 `B49AEC0CC4E5798C9DCB11256BCD42753F55A29D02C44EF8392B1F5FA48F0940`; result SHA256 `8F8B0833CD50B81CB44A752B078E85E731AE7607BD50DCA74900A62B9496FFC8`; checkpoint SHA256 `48FCF8CB0F9F32E23D018C9231A41C62A5AB2A3B8D011A3816A2416B46462E51`.
- Free disk `30,102,843,392B`; RTX4090 at 100% / 1246 MiB. Active log path is `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`; no rename or cleanup. Single-anchor ROI diagnostic only.
- Manifest SHA256 `a024b8222dde730f933cd54d2c3d0eb2bf13abdb29c4fc3b15e1503a3eb59a26`.


### 2026-11-04 03:42 +08 — p2001 node30 verified
- Wrapper PID 128359 remains active; node30 verified, node31 PID 162766 started. Node30 elapsed 171.3s; NPZ SHA256 `C62111486060585A3772EBA3285357C4E9018A7D7BE1B6DF20003CED253ACFCA`; result SHA256 `C8E55BACE8129064C42EF72A19BFC99529E6EBEBF69A9FE5EBB85A007DCDFFA4`; checkpoint SHA256 `8C8B145F690FD0625411920E7FD7AD7ECB1AB152465DA3C34CEE35CC25120C79`.
- Free disk `29,952,110,592B`; RTX4090 briefly 0% at node transition. Active log remains `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`. This is a one-anchor ROI diagnostic, not fullband acceptance.
- Manifest SHA256 `d0530f3a2e2569c6a1cc7ab52e773146160e79195965c2b5bc2a27ae6ac7e556`.


### 2026-11-04 03:57 +08 — p2001 node35 verified
- Same wrapper PID 128359 active; node35 verified, node36 PID 168709 running. Node35 elapsed 172.2s; NPZ SHA256 `785A576B0BFBAE95E651FB23712A5F7462FB2AD8A6F63D5FF9BDF5CBD2FAA5FE`; result SHA256 `0FF7D8F50F2EE705786CDB5AF5CC543224A213272315573087D42918B01A98BB`; checkpoint SHA256 `3F8250C32A4C85D8D280B3981602E85212E0F0D791C143B58F1BCB0C65A81EB8`.
- Free disk `29,801,361,408B`; RTX4090 at 100% / 1246 MiB. Active wrapper log remains `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`. This is a single-anchor ROI diagnostic without fullband acceptance or ROI-tail error bound.
- Manifest SHA256 `8932ce74117265ab57901de49408ddaac7a2f9a3e7fc9db769032039dc1c0977`.


### 2026-11-04 04:10 +08 — p2001 completion and seven-level ROI audit
| File | Function and verification |
|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fixed_aperture_nested_roi_v6_p2001.py` | Extends the v5 nested ROI audit to p401/p601/p801/p1001/p1201/p1601/p2001. Validates 37 node NPZ hashes per level, result/checkpoint/operator/fiber-order-wavelength identity, runner pins for p801–p2001, nested checkpoint parent links, mask/map equality and exact common crops; computes local ROI W90, active-array loss, boundary energy, fixed pilot profile/FWHM and ring shares. Depends on NumPy and `analyze_fixed_extraction_batch_v1.py`. SHA256 `0784E31326ACBDB501D32A606AB987C6A3B7E2866550F6883A2870E7E037C274`; remote execution succeeded. Result SHA256 `EAF0EE1495345936243DAECA477F819E0E2D8688062C7BD711846C8F675AD68A`; state `PILOT_NOT_ACCEPTANCE`, ROI unclosed. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p2001_nested_roi_audit_v6.md` | Exact remote environment/command, inputs and hashes, outputs, results and scientific limits for the v6 audit. |
| Evidence | p1601→p2001 common crop mismatch=0; added ring share 35.9809%; W90 13.0493→16.3086mm; pilot fixed profile FWHM 0.495430→0.619099nm; active-array exclusion 70.3027% of virtual p2001 ROI. No tail bound, branch W freeze, or fullband decision. p2401 is next ROI-only extension; estimated about 1.70GB and 2.5h, pending preflight/authorized execution. |


### 2026-11-04 04:18 +08 — p2401 nested ROI v14 launched
| File | Function and verification |
|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v14_nested_p2401.py` | Sequential node CLI inherits p2001 direct-RS/pixel-area equations, verifies p2001 checkpoint SHA and every node NPZ SHA, reuses only its 2001² center and computes the p2401 exposed ring. SHA256 `7BD033D882CFCD650C93AA26571CA22F762F6F985323BF78BFC8F97AE188C2B7`; remote py_compile/hash passed; first node running. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_run_p2401_guarded_v2.py` | Unique-output, sequential 37-node wrapper with runner hash pin, per-node checkpoint/NPZ verification and 2GB free-space floor. SHA256 `03A6D8791654438EAA728E4A44C7096A69D88C72A78B10905E121BD42C6E9FE1`; remote wrapper PID177030. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p2401_nested_roi_v2.md` | Reproduction, inputs/parent hashes, failed v13 attempt, v14 correction, launch command, resource estimate and limits. |
| Validation boundary | p2001 remains unclosed (added outer ring 35.98%, local W90 16.309mm, pilot fixed profile FWHM 0.619099nm). p2401 is a continuation diagnostic only, not full-band acceptance. |

- Run progress, UTC20:27:52: p2401 verified 3/37, node4 PID182835 active; node3 NPZ SHA256 `63272D381272DCAC95381CACE4211429A2D5BA5C2BE85B673783DC0D4936649D`; disk free 29,518,147,584B.


### 2026-11-04 04:53 +08 — p2401 v14 active at 10/37
| Item | Function and evidence |
|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v14_nested_p2401.py` | Nested p2001→p2401 outer-ring runner; hash-pins p2001 checkpoint and re-verifies all parent node NPZ hashes, then computes only the new ring with unchanged direct-RS/GL3/pixel-area equations. SHA256 `7BD033D882CFCD650C93AA26571CA22F762F6F985323BF78BFC8F97AE188C2B7`. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_run_p2401_guarded_v2.py` | Sequential GPU wrapper with runner SHA pin, no-overwrite output path, checkpoint/NPZ verification, and 2GB free-space floor. SHA256 `03A6D8791654438EAA728E4A44C7096A69D88C72A78B10905E121BD42C6E9FE1`; wrapper PID177030. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p2401_nested_roi_v2.md` | Reproduction binds prior checkpoint, command, resources, failed initial attempt, v14 correction, and diagnostic-only limits; SHA256 `05A5F055C7382A2F013DFA956BD7EDDF0776364A4B9D6448EC6A185A0C12785C`. Current manifest `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v10/run_manifest_p2401_v2.json`, SHA256 `2F0785B134B56F697EE041F3D98FAB85BA878DA771EEF74BCFA49F117608E0A8`. |
| First start | v13 runner SHA `0A922FD974C2C34E132FA5F76F32104DBC1607ACC77B6BEAC13414C11FA23F90` failed pre-propagation because its pinned p2001 runner SHA constant was malformed. Preserve log `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p2401_f5_200_m110_nr64_np128_20261104_run01.log` and empty closure_v10 output; do not reuse it. |
| Active run | v14 log `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p2401_f5_200_m110_nr64_np128_20261104_run02.log`; remote output `.../same_anchor_fullcore_roi_closure_v11/f5_200nm_m110_nr64_np128_p2401_s3_gpu/`. At UTC20:52:55, 10/37 passed; node10 SHA `78A90D37384AC14ECEDEE8D22A19C5A938226C0577C1DA344ED43DC14640E8FD`, result SHA `CFC8FC5F34463B13D85B2452E8658D9A5D8BB78AC8D61C0647D9600EC7370B1E`; node11 active. Disk free 29,214,711,808B; GPU RTX4090 100% / 1334MiB. |

### 2026-11-04 — p2401 nested ROI audit v7
| File | Function and verification |
|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fixed_aperture_nested_roi_v7_p2401.py` | Extends v6 to p401/p601/p801/p1001/p1201/p1601/p2001/p2401. Validates 37 node NPZs per level, expected runner pins, response/operator identity, each nested parent checkpoint, map/mask semantics and exact shared crops; calculates local virtual W90, active-array loss, edge fraction, fixed pilot aperture profile/FWHM and ring share. NumPy plus `analyze_fixed_extraction_batch_v1.py`. SHA256 `8402468723490D5C0C06C3ADFD63118FA32F9B71493810EC28DB5CDD4FC4282B`; local/remote syntax compilation and remote run succeeded. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p2401_nested_roi_audit_v7.md` | Reproducible remote command, exact inputs/hashes, result, environment, and diagnostic limits. |
| Result | `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_nested_roi_v7_p2401_20261104/audit_nested_roi_v7_p2401_result.json`, SHA256 `BB58BB9FB54E492D13FB3FC1AE4936593FB9A9E55847914F528C3038899EC8A9`, state `PILOT_NOT_ACCEPTANCE`. All 8×37 node hashes verified; all adjacent virtual/active common crops had zero mismatches. p2001→p2401 outer ring share 30.5411%, W90 16.3086→19.5676mm, fixed pilot FWHM 0.619099→0.742166nm; ROI not closed and no tail bound. |

### 2026-11-04 — p3201 nested ROI continuation
| File | Function and verification |
|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v15_nested_p3201.py` | Outer-ring extension from p2401 to a 3201×3201 patch. Reuses only hash-verified p2401 core pixels; retains direct-RS model, 37-core incoherent weighting, pixel-area integration and 3×3 subpixel quadrature. Runner SHA256 `817659F9518E78F2225E4AA6CC18DA5A078868B99DD395E1946A337CCE4809DC`; local/remote syntax compilation passed; running. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_run_p3201_guarded_v1.py` | Unique output, per-node checkpoint/hash and ≥2GB free-space guard. SHA256 `BFCA4153E0909142CA7D39C681C9061D55654524B5FB9A12003480ABE695F384`; wrapper PID230349. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p3201_nested_roi_v1.md` | Parent, code, resource estimate, launch and recovery instructions; diagnostic-only boundary. |
| Run state | `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v12/run_manifest_p3201_v1.json`. Node1 active at initial poll. Parent p2401 had 37/37 hashes matched. This is a single edge anchor, not fullband acceptance. |



### 2026-11-04 — p3201 nested ROI audit v8
| File | Function and verification |
|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fixed_aperture_nested_roi_v8_p3201.py` | Extends the v7 read-only audit through p3201. Checks nine ROI levels, 37 NPZ hashes per level against checkpoint, version-pinned runner/operator/response identity, parent checkpoint links, active-mask semantics, exact shared pixel crops, W90, edge/active-array loss, and same pilot fixed-aperture profile/FWHM. Python 3.10/NumPy remote execution passed; 333 node hashes and all adjacent crop comparisons passed (zero differing pixels). SHA256 `164258849ADF4D5BA52C824B33034FC7508940282B6FACBBB33C4A5C2E2627A1`.
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p3201_nested_roi_audit_v8.md` | Exact remote command, paths, input/result hashes, status and scientific limits. SHA256 `3723dec6dcbc0c30e75f51bc727d2aa506d7a71f77ba0a2907f28f6e1d750639`. |
| Result | `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_nested_roi_v8_p3201_20261104/audit_nested_roi_v8_p3201_result.json`, SHA256 `8B1CFCE36945359A011B3FC463DA4E8A3684CE27BE5C2CF7A858E1F6919FBFEA`, status `PILOT_NOT_ACCEPTANCE`. p2401→p3201 added ring share 43.7336%; local W90 19.568→26.084mm; fixed pilot FWHM 0.742166→0.989301nm; virtual ROI edge fraction 0.1249%; active-array loss 72.7402%. ROI not closed; finite-window tail unbounded. |


### 2026-11-04 04:45 UTC — branch-stream production-patch closure
| File | Function and verification |
|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/compare_branch_stream_fullpatch_backend_node_v1.py` | Decodes matched f5/m56/400nm node19 CPU/GPU checkpoint accumulators, verifies global pixel axes/weights and compares 201×201 maps plus consumer W90/profile/FWHM; also compares common global pixels to saved p201 CPU source-node NPZ. SHA256 `07F71016A4CEFB0A662FCB7021089E6F0C952F955E4B73B5BC0E437FC6AC1E0D`; execution passed. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_branch_stream_p201_fullcore_v1.py` | Verifies 37-node checkpoint/response/profile/map SHA bindings and node-hash set, independently reapplies fixed-extraction consumer to the streamed GPU map, compares with old CPU full response on common global pixels, and reports pilot W90/profile/FWHM. SHA256 `EDC5635F85B1058014C567C8E5077E456CA0067BBD1583DF367A43E856B61EEC`; execution passed. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_branch_stream_p201_fullpatch_cpu_gpu_closure_v1.md` | Input/code hashes, exact commands, remote artifacts, comparison and limits; SHA256 `CB7C0A55CD2F080BFD1B4877F4000C433B7F8FEFF6DC17CCB7D5C3BE9DBD4E37`. |
| Validation | Production 201×201 node19 CPU/GPU map difference max-relative `1.22e-16`; full 37-core GPU map vs prior CPU p201 common-pixel max-relative `1.654e-10`; all 37 hashes/checkpoint bindings passed. This is one f5/m56/400nm calibration response at p201 only, not full-band acceptance. |


### 2026-11-04 — virtual-patch edge/active-array diagnostics
| File | Function, interface, and verification |
|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_virtual_patch_response_producer_v1.py` | New isolated producer based on `branch_stream_fullcore_response_producer_v1.py`. Preserves all requested global detector pixels in a virtual patch and applies active-array masking only after pixel integration; stores active/off-detector power and full/common-crop node hashes. Inputs: the existing 37 source nodes, branch context, direct-RS model/backend, 9 µm pixels, 3×3 subpixel integration. Outputs: checkpoint, virtual/active profiles and optional virtual map. SHA256 `A45F036FBD8F461E8F3E0C0FAB9C1B08407BED8A8869DF28426F24A50AF7D83A`; `py_compile` passed locally/remotely; numerical closure pending. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/compare_virtual_patch_node_closure_v1.py` | Reads node19 CPU/GPU accumulators and compares legacy clipped active crop vs virtual-map active crop; reports shape, max absolute/relative error, RMS and per-node digest matches. NumPy CLI. SHA256 `6ED5186E15E4FEEF97F36B46156F8D99EBED7CCFDE699B2B7A6D24A1D5A3D4CD`; execution pending. |
| Manifest/REPRO | `.../virtual_patch_f5m56_391p5_p401_node19_closure_manifest_v1.json` binds code, context, source, model and parameters. `.../REPRODUCTION_virtual_patch_f5m56_391p5_p401_v1.md` specifies ordered legacy CPU → virtual CPU → virtual GPU closure and recovery. Status `PREPARED_NOT_RUN`; p401 closure pending. |

### Virtual patch closure (2026-11-04)
| File | Function, interface, and verification |
|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/compare_virtual_patch_node_closure_v2.py` | Compares legacy clipped CPU active crop, virtual CPU map, and virtual GPU map for one node; reports pixel and energy partition errors. Inputs are three checkpoint-bound accumulators; output is JSON. NumPy; node19 implementation gate passed (exact active crop; virtual CPU/GPU normalized max `5.165e-16`, RMS `6.332e-17`). SHA256 `D98F112F8FD8EAC123F06D883EB38C7A5939EA2EC9C3B477BE0A5A3F805C9627`. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_virtual_patch_response_producer_v1.py` | Full global virtual pixel patch producer; retains active and off-detector indices/power after unchanged pixel integration. Input: frozen v57 context/source nodes; output: per-node checkpoint/accumulator plus virtual/active map and profiles. NumPy/SciPy/CuPy; node19 gate passed, full37 f5/m56/391.5nm run active, not scientific acceptance. SHA256 `A45F036FBD8F461E8F3E0C0FAB9C1B08407BED8A8869DF28426F24A50AF7D83A`. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_virtual_patch_f5m56_391p5_p401_v3.md` | Records exact parameters, input hashes, node19 results/artifacts and full37 launch/recovery. SHA256 `3E442B63B203ED96F0292B68F763E880E1B94EEB805429A4CD060B8BA1C1C880`. |



Manifest update after full37 launch: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p401_node19_closure_manifest_v1.json`, SHA256 `BDDBF2878F45D1C14ACD3CEA6F30530DC86F6F613C12102434E91BCB7AB7B518`; records full37 PIDs 401043/401045, initial 3/37 checkpoint and remote log/output paths. This supplements prior manifest hash entries; history retained.

REPRO v3 progress revision: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_virtual_patch_f5m56_391p5_p401_v3.md`, current SHA256 `013F8C1CF4CE1EB8C5938791164E26DA3A710A1EF3BEE530CE609B9610B275F4`; records 10/37 progress at UTC 05:40.

Progress revision: REPRO v3 current SHA256 `08C39D13BBFB29B5F34796DCD1920ABDF00958FF52E56AC3ACB5994F23B0B9D6`; closure manifest current SHA256 `C5872EFC515CE395266EEAF703379954D76105C7EFF7DA91F10354C41F987DCC`; both record full37 16/37 at UTC 05:43.

Full37 progress revision UTC 05:45: REPRO v3 SHA256 `6575B90B78E300D33A20A3247BB0825534A103E8E6B136E5B07262A4E2C063E4`; manifest SHA256 `B1B1D1B1CFCF4F054AA3D61224285FD328DB81567BBC9EE6287F68D5B19408AF`; checkpoint 22/37.

Full37 progress revision UTC 05:49: REPRO v3 SHA256 `72922293452E080F25A1B654BB5DD6247F594D6AB84B003C34FE0A437788850C`; manifest SHA256 `0E02E9A2222F1058C42AC13FEBFBE5744750DBEACC28C49631993B01737DC1C1`; checkpoint 27/37.

Full37 progress revision UTC 05:51: REPRO v3 SHA256 `8F2B991BE0556A321906F7C661814D04FEFCC4569A75AA66956E779A1B2B68E8`; manifest SHA256 `5E587C1E8384951074858AD7FD7C1C78C90E104B9BD5DFCB099368CFA7DF11F1`; checkpoint 32/37.

### Full37 virtual patch audit and p601 continuation
| File | Function, interface, and verification |
|---|---|
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_virtual_patch_full37_v1.py` | Offline integrity audit of full37 response/checkpoint/profile/map bundle; recomputes node hash-set and active/off-detector partition from global pixel axes. Input: compact artifact directory; output: JSON audit. Local Python/NumPy execution passed 37/37 bindings and power partition; result status `PILOT_NOT_ACCEPTANCE`. SHA256 `8AE585AB7C658900C67B72740570D7F670B14205F81017A854E8F8CA9A5C5C34`. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p601_full37_manifest_v1.json` | Binds the p601 nested ROI GPU run to p401 parent hashes, producer/context, parameters, remote PIDs, checkpoint and resource limits. Current status 4/37; not acceptance. SHA256 `096B200EBBD68D200193EA1D7E8E5DAF29C37CDAB3B16CF70DD526F2A629F480`. |
| `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_virtual_patch_f5m56_391p5_p601_v1.md` | Reproduces p601 full37 command and documents p401 parent, inputs, checkpoint and scientific boundary. SHA256 `DEDEE9D4CD4FA1705B8E3280FB9BBFAB7BB1EA47C87B23246487FC3872CE756D`. |

P601 run update UTC 05:58: manifest `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p601_full37_manifest_v1.json` SHA256 `CB53B32F3C434BB1C16568C566A639D2BC029AFBE529B9B115A8403D09274CA2`; REPRO `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_virtual_patch_f5m56_391p5_p601_v1.md` SHA256 `89C3A8D66B61D3BEDF87D0D67120812D17F6E8D7F47AA001054A964DD255E30E`; checkpoint 7/37.

P601 progress revision UTC 06:19: manifest SHA256 `3025E1A1CC70918CEA9D796C06871D0361840B83C85D9544087A4F7792F23984`; p601 REPRO SHA256 `C9F80B2561DD8568A902854A8B82E581C5B6868F5A059C1856B944A063ECEDCD`; p401 REPRO updated with p601 continuity note SHA256 `EC575E4D49E65210FB667AB9FCF1FAB9932F72C42C7CFBA441A4B3ABC147B11B`. p601 checkpoint is 9/37.

P601 checkpoint revision UTC 06:22: manifest SHA256 `497B705C5C3478CB08ACCC5287E99CD5307AB14218B2A5033FD1ACFAB70230A5`; REPRO v1 SHA256 `E77EF0BAF4231C946AA8ABA37B69C2EAD71A78EBB6EA0E1A57A5DFB5B8F8E692`; checkpoint 12/37.

P601 checkpoint revision UTC 06:25: manifest SHA256 `853903948A28F1E563915089E02B7892A478B124DD6C4F9CEAC76B297F63A63C`; p601 REPRO SHA256 `3491F75F161872D4C96C8DFAC93275DFDD2983B455CF3B869D3951FA569BB474`; checkpoint 15/37.

P601 progress revision UTC 06:28: manifest SHA256 `0C189E694D55589B6A79C465CA29A301C148669E20F028950474917E81F71FE4`; p601 REPRO SHA256 `39BD38DFE1ED7835C07F6D61D75D78BDA87EE0296DD012DB9C2D24B486CBC1BF`; checkpoint 18/37.

P601 checkpoint revision UTC 06:33: manifest SHA256 `8A8BA4C0E16D070DDCDE61370FC34190299C0FACA80BF2B89612FF08F1AFE82D`; p601 REPRO SHA256 `D7159982F983C4C1A4D372BDBF72A0E42AB8B90676AFD70DBF9D78CEF6A1803B`; checkpoint 22/37.

P601 checkpoint revision UTC 06:36: manifest SHA256 `B6690FA2AB5F4ACFC84D54EA2F1CE7AC537BC91A8C6A0D9C633C86F0001AB6C9`; p601 REPRO SHA256 `01F75FB50C914808BC4F7A1F307126D1170B68E36985454AB7310B563964F62F`; checkpoint 25/37.

P601 checkpoint revision UTC 06:40: manifest SHA256 `93706FDA785099D9D9BF93BAC738D21A0334A15DF5DB62E25CBD06EEB60B845C`; p601 REPRO SHA256 `FDFF45087F34A012DECA07C4FF7C5611BA0762B7B590A84A44B4FD39B39FD44C`; checkpoint 27/37.


## 2026-11-22 五 ROI 对称差分倾角初始化

| 文件 | 功能与接口 | 输入与输出 | 依赖与版本 |
| --- | --- | --- | --- |
| `work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/roi_difference_init.py` | `initialize_angles(model, start, lower, upper, fd)` 用对称差分做一次受限倾角更新 | 输入五路光谱回调、物理参数初值、边界和差分步长。返回初值及双残差诊断 | NumPy，本次新增 |
| `work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/run_inverse_v3.py` | 七参数反演 v3，`fit_local_candidate(...)` 接入差分初始化 | CLI 读取观测和仪器配置，写出全局/局部结果及初始化诊断 | SciPy、原冻结 TMM 后端及本次差分初始化模块，正式入口使用 CuPy |
| `work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/replay_roi_difference_init.py` | 本地 CPU 回放，比较同候选的差分初始化开关 | 输入冻结 OAP 批次、候选数，输出 JSON Lines 对照 | NumPy、SciPy、原归档后端及 v3 局部入口，本次新增 |

验证状态、命令和环境见 `work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/REPRO_ROI_DIFFERENCE_INIT_20261122.md`。


## michelson_5roi_20261124_v1（基线及模块控制）

- `work/02_analysis_code/michelson_5roi_20261124_v1/baseline_controls.py`：读取93个冻结场文件及元数据，核 SHA256 和 GH5 权重，计算理想标量单色 OPD/FFT 与直接离散和；输入和输出、参数见同目录 `REPRODUCE.md`；依赖 Python、NumPy、SciPy；已执行成功，局部一致性，不代表系统资格。SHA256 `2da33ff79fb28e8152080ce7fe07263725381732740af63f5446c117423ba242`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/rf_control.py`：调用冻结旧物理方程重建400 nm中央 GH5 模式双偏振、13返回路径相干 RF 切向场；依赖 NumPy、FINUFFT、冻结 bundle；输出和复现见同目录 `REPRODUCE.md`；已执行且有限性通过，未经取光回程与系统验证。SHA256 `5fef101a3ca06cf87ff91d29480ae287e8ddd8b8f6440973bba06e8fe5967265`。

### 2026-11-24 回程续算

- `work/02_analysis_code/michelson_5roi_20261124_v1/return_geometry_v1.py`：早期语法错误，未执行；输入输出及复现见同目录 `REPRODUCE.md`，依赖 NumPy，角谱另需 FINUFFT；SHA256 `5b1cb3e478a22c64cabb833f0b4f55b0f3bc718de97276c0240eb9de8e8e6146`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/return_geometry_v2.py`：RF坐标重复翻转，因有向距离为负失败；输入输出及复现见同目录 `REPRODUCE.md`，依赖 NumPy，角谱另需 FINUFFT；SHA256 `1704e3f95766edeee6d686ae947b4e5d8a7971acef669e4b133adbac4cfaa4ca`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/return_geometry_v3.py`：93节点首光线主支和一级鬼像，100 mm面，执行成功，仅几何；输入输出及复现见同目录 `REPRODUCE.md`，依赖 NumPy，角谱另需 FINUFFT；SHA256 `4137885638e097c716e27c3237123bb3dddd811f17e043c057fd7068d1439341`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/return_geometry_v4.py`：同一几何至1000 mm面，执行成功，仅几何；输入输出及复现见同目录 `REPRODUCE.md`，依赖 NumPy，角谱另需 FINUFFT；SHA256 `14a9a5481f3be07b67f014edc577eb05161cd2c628bd9a638d59057c28364413`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/verify_geometry.py`：几何审计，numpy bool JSON序列化失败；输入输出及复现见同目录 `REPRODUCE.md`，依赖 NumPy，角谱另需 FINUFFT；SHA256 `a02d76b4a7f9b82dcc05703faff7ff681492d6ac614934decadb75705f2919f0`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/verify_geometry_v2.py`：93节点面/方向/菲涅耳局部审计执行成功；输入输出及复现见同目录 `REPRODUCE.md`，依赖 NumPy，角谱另需 FINUFFT；SHA256 `6b8ad25fb326f30502a17580ac984b398e5b27353ddf3f49d4bfd393361093aa`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_angular_v1.py`：400 nm中心模式双偏振矢量角谱，pad1、2执行；未取得相位资格；输入输出及复现见同目录 `REPRODUCE.md`，依赖 NumPy，角谱另需 FINUFFT；SHA256 `4f53beed6ea4f07e3969c14c77499fb3bc7b002e8de723bfae87de1d8156cf39`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_angular_v2.py`：同上pad4执行；未取得相位资格；输入输出及复现见同目录 `REPRODUCE.md`，依赖 NumPy，角谱另需 FINUFFT；SHA256 `60b06dba25293e14f4c0510a0ddca4842e26632e3bf3deebf35da78e8213714c`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_angular_v3.py`：稀疏谱pad4、8执行；未取得相位资格；输入输出及复现见同目录 `REPRODUCE.md`，依赖 NumPy，角谱另需 FINUFFT；SHA256 `b675b3263006f890bb3567898e31a8ec4aa820de2aeb761a76b5f1089202b706`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_angular_v4.py`：稀疏谱pad16执行；未取得相位资格；输入输出及复现见同目录 `REPRODUCE.md`，依赖 NumPy，角谱另需 FINUFFT；SHA256 `baf1fed638a7063e1cde43fb849fda1faa815e8956e3ce07464dc93c916d83f3`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_audit_v1.py`：比较pad4、8及RF Poynting与首光线估计，执行成功；输入输出及复现见同目录 `REPRODUCE.md`，依赖 NumPy，角谱另需 FINUFFT；SHA256 `47e3095e832aa570a4517b97221ee04894f0771789937a7d7a2d38a4cd0a0141`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_pad8_16_audit.py`：比较pad8、16复场及通量，执行成功，仍未证明相干资格；输入输出及复现见同目录 `REPRODUCE.md`，依赖 NumPy，角谱另需 FINUFFT；SHA256 `dcabe83844b9dad742b18e60c8397cf3bf53c00f4d074905cfb3600a3e358c3d`。

### 双臂、相位、鬼像及光纤控制续算

- `work/02_analysis_code/michelson_5roi_20261124_v1/angular_stop_study_v1.py`：400nm主场与限带平移代理角谱，鬼像零值无效；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `ba8b237ac36fb5399737fa827fe3d453dc679e3708b9be04a91f575f2fbb02da`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/optiland_branch_probe_v1.py`：理想反射臂几何预检；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `cf68c93bf9f8192706709d352fb480d8206300ab65cdd75c3b2183f04edb2d52`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/optiland_michelson_v1.py`：400nm主光线、3mm平板及补偿板双臂；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `a3af79d5cf3ef71ddc261f02dab7eb861c7998ae319ab54bdc7fe7fee127bada`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/optiland_michelson_v2.py`：400nm五位置三方向±4mm扫描几何；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `7d45a8038716e1567f53f8545735de7f438ec31f60253fa3d5b746bed611a2ac`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/optiland_michelson_v3.py`：92节点三方向固定双臂几何；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `c8e704a53e16c29cbb062dab3de1696bde254eef9af39111d3623a59685790bb`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/optiland_audit_v1.py`：400nm几何审计与二维三维示意；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `18fba5d16df4fc5c1ff22c64805a41d35714958a0c67b0d226f03ac01cb45293`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/optiland_fullband_audit_v1.py`：92节点几何审计；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `8990e1ecdcd981fd5777ede8c0238e4072aed77186a118507921292b0cdfdb9e`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/scan_phase_audit_v1.py`：同P1位置相位与横移审计；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `f7f8a05416c39724babf69a4b519df55b2c865d3249f3664575eddf2985735fb`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/angle_ils_400_v1.py`：400nm角谱bucket 256/1024角分箱；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `201da995bd12c502c7d60b55f637c080da58f0b0232b89ddcbc5446efafb9058`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/angle_ils_400_v2.py`：400nm角谱bucket 4096/16384角分箱；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `a18a5031389ebc3ef51d0be5be935b618c72a49d8baabd1263016a5af30e54bd`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fiber_incoherent_control_v1.py`：偶数网格离散图像一像素偏移，已知失败；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `078fba0d4687ae5bddefe2fe44f9924125fe8d48e2a552287ca0991f104813b1`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fiber_incoherent_control_v2.py`：奇数网格理想非相干纤芯积分控制；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `0fc91784721e059b6d84a0eb6938c048fc3da6fbf1098a8fd5a94051eb839c81`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/uncoated_bs_control_v1.py`：93节点名义无损裸玻璃互易分束器控制；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `7dacf1bc72f2ac1ddc9a268a6054174d84ddfb83ef51faa1ca8a9792c6258562`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_ghost_v1.py`：400nm双偏振一级鬼像中心参考面矢量波场；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `22ae764b99ff89cfc3c695b2c7a2c237ab745a9eac4e71095749d57c25501ea1`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_ghost_main_band_v1.py`：400nm一级鬼像共同P0角带完整输入控制；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `893b71d148365b54d26d6f91575fb91d613629bd9c7b293eb6c3a8e640766a82`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/ghost_band_support_probe.py`：pad4角带所需输入角谱范围；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `5aec9c8f07395d7c03c349f59d006d1f5257b3b7eafb4bc7a1a183baf6d025e6`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_ghost_main_band_v2.py`：pad4/8稀疏角带传播；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `b640951860019e04fe12a4f21c778eeda33cad25fce8f37e750b5daeed4800bf`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_ghost_main_band_v3.py`：pad16稀疏角带传播；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `98c1b0ea4f0385eb921dd1e7754e16cc6ae60866eb0e1c299c83f58552cc4d5e`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/ghost_tail_audit_v1.py`：鬼像角带稀疏一致性及pad8→16比较，未收敛；接口、输入输出、环境及运行见同目录 `REPRODUCE.md`；非系统资格；SHA256 `78010f67446b7f8f3e75339d2be5b09a0f376f27684567278e998c01da8d4db9`。

### ZoomFFT与反射中继续算

- `work/02_analysis_code/michelson_5roi_20261124_v1/zoom_fft_verify_v1.py`：主与鬼像频带ZoomFFT对完整8192 FFT逐数组比较；输入输出、依赖与执行状态见同目录 `REPRODUCE.md` 和项目状态；非完整系统资格；SHA256 `4d17b4006ec97f2d97b45206dc47d187cc3eddb3f50513cfe6dcb73eeaf471c4`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_main_zoom_v1.py`：主场窄频初版与旧pad16差5e−5，保留；输入输出、依赖与执行状态见同目录 `REPRODUCE.md` 和项目状态；非完整系统资格；SHA256 `d22b5f3f77368b377f2d37c4a11e3835f7c97352ad76e7fd0e017be53b952ca0`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_main_zoom_v2.py`：主场扩频与旧pad16近一致；输入输出、依赖与执行状态见同目录 `REPRODUCE.md` 和项目状态；非完整系统资格；SHA256 `bd7eeb1c9cc70884c8d5f4603827681029eecdd78df1599c8a92ec55e7377f41`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_ghost_zoom_v1.py`：鬼像主支频带ZoomFFT与旧pad16近一致；输入输出、依赖与执行状态见同目录 `REPRODUCE.md` 和项目状态；非完整系统资格；SHA256 `0b82a6e0b7c9173ae582c1a1d1c35c36decf1e0b7e454b5db66cfb3f3f64d020`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/zoom_and_ghost_bounds_v1.py`：P0五测试圆鬼像与主场Poynting交叉项数值界；输入输出、依赖与执行状态见同目录 `REPRODUCE.md` 和项目状态；非完整系统资格；SHA256 `2f9508f5952a663c464c5a3287db301de723b42be3ca6c34d397cf8c2a8be830`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/optiland_reflective_relay_v1.py`：3度实球面镜几何光斑过大，保留；输入输出、依赖与执行状态见同目录 `REPRODUCE.md` 和项目状态；非完整系统资格；SHA256 `b94fed12b9134bd2f7a32c9f3bc2068a4ea99b651af3df13e403ae796b83cf23`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/optiland_reflective_relay_v2.py`：0.25度实球面镜五点几何候选；输入输出、依赖与执行状态见同目录 `REPRODUCE.md` 和项目状态；非完整系统资格；SHA256 `bc6a2bf093fc5d4facb5ff4ba86aa47ca7ed203cb2a00ff384f1c29e389732e1`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/optiland_reflective_relay_v3.py`：同候选像点相位与几何光程控制；输入输出、依赖与执行状态见同目录 `REPRODUCE.md` 和项目状态；非完整系统资格；SHA256 `f2c68fc46df4c954629d71db00448c88f008402b3b2978c651ba07e69dd186e6`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p1_fiber_prototype_v1.py`：同向玻璃相位不正确，P1未对准，保留；输入输出、依赖与执行状态见同目录 `REPRODUCE.md` 和项目状态；非完整系统资格；SHA256 `ab2a3a98507cc037ee2fd5e7469f3917400349027f926505b7bf7f21c2450242`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p1_fiber_prototype_v2.py`：Optiland固定P1相位、P0双偏振和五圆慢包络原型，未连实镜；输入输出、依赖与执行状态见同目录 `REPRODUCE.md` 和项目状态；非完整系统资格；SHA256 `2812b9a3a20edeffbadcb399c62d2d0ac2644e2658e112f49eb3b34b16f841cd`。

### 统一实体布局与快速传递续算

- `work/02_analysis_code/michelson_5roi_20261124_v1/unified_geometry_v1.py`：RF经P0、双臂、实镜的统一光线坐标链；初始纤芯猜测方向错误；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `8ca077ca3101b6697fce597c5935e2ed7defb48d4735dca0c6ea59f7d5fc9435`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/unified_geometry_audit_v1.py`：统一几何审计与400nm实际纤芯坐标修正；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `af4829d8c64622bf0d51b98333627efde4b5a8cf68077bba2b6970b8869640cd`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/vector_fts_transfer_v1.py`：400nm逐面矢量Jones和固定P1相位；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `7dff311a8f5c6b0cc3cf1a07159f8874ade2bed4fd8f0888ca41977729a072e5`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/vector_fts_audit_v1.py`：检查两臂透射次数与中心复振幅，纠正旧控制；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `c97bc482d592aefb4e9da2a21a4e0bb4ffe77e9653b2f72bc783dd3e27628a38`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fiber_400_wave_v1.py`：未折转布局五芯波场，存在实体碰撞；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `630a5bf5cec97061bb8d3eefdc346d510f44e54fcbc9977269aa669498504d97`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fiber_400_wave_v2.py`：未折转且板回程遗漏的工作控制，不可作为实机布局；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `795a0b2e7f132bec2c8293f08f7a550e50503d7676c26758d3c8f394d11bc188`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fiber_fresnel_direct_audit_v1.py`：未折转模型镜面ZoomFFT与五点直接求和比较；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `945bd3ffd46e17321830c78d415ae21826c0abecbf40ab82ff2bc27c20a69516`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fiber_400_summary_v1.py`：未折转400nm双偏振模式非相干合成；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `11a012347e3d2a1ce6414abd9dc518980d80b6b4934832b7621f85a16eea8111`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fixed_fiber_geometric_overlap_v1.py`：未校正固定阵列和折中位移几何重叠；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `92396d55b9de186b2b10e43a26dcb11630e660d432a2e987e3ed0bf2e944fa33`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fixed_plate_search_v1.py`：未折转板搜索遇镜截光断言，失败保留；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `676ecf657852696283e6336ee230ebedbaf9c15d17241bc7be8642850113cfb8`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fixed_plate_search_v2.py`：未折转校正板有限预算搜索，但回程遗漏，不用于实机；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `8629de87c2cb0154a8f7cd2b3a6fc3fe617505e8e2f969429d1b1c711fb57084`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fixed_plate_mapping_v1.py`：未折转板几何映射；回程遗漏；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `6e1d17a7f0790fabc18e779f0c00d57a14c4ed530d7e3ec6bb26a5c7158c5fac`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fixed_fiber_geometric_overlap_v2.py`：未折转校正板的几何重叠，仅历史控制；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `885c91b035b5e83ce72036e75c589b47881e869de60d9d1822f9fa6212f1d129`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/layout_collision_audit_v1.py`：检查未折转回程与FTS平面交碰；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `81b981d1816c46b197454966e137f454ef76a12794c4ef701357a3a4e0fb0373`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/folded_layout_v1.py`：0.25°反射镜和20mm折镜布局初版，宽角探针失败；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `90bbd2cbe2c744d49b1e7be6721902777fec48d3823c153cc613a868d21c2481`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/folded_plate_search_v1.py`：0.25°布局折后固定板有限搜索；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `9d82d71355c68b23873bb9b6a908f7a7ddec6b04d5685301dc7a08cbcc40d1c7`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/folded_plate_mapping_v1.py`：0.25°布局折后板五物点几何映射；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `e379f29493441e09f1f5aeab7afe2fe9efb28928a33e62ef6298676ae26ccc09`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fixed_fiber_geometric_overlap_v3.py`：0.25°布局几何重叠；宽角折镜截光；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `c260cd1654914e3f7cb39cc93324820ce0cb0389774aaccd7a6ecb2128e86bc0`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fold_pupil_probe_v1.py`：0.25°折镜±.006宽角探针，存在遮挡；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `df1437144427960ac33eb874ba5c0807797b23069153db3bd383e4d9efa6b239`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/unified_geometry_v2.py`：0.5°实镜统一几何链，输出初始纤芯猜测不可直接使用；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `48188a50ea339a68ba17d10c418a1a3f9f4d808bceec724823f05c74faab33bc`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/folded_layout_v2.py`：0.5°镜与40mm折镜固定几何；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `f649da0628d2454d8c6f310f8fc4bce7445b90aff2a3af6571961a2b02d122b1`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fold_pupil_probe_v2.py`：200/400/600nm ±.006有限光线净空控制；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `95717c721747f704406fd9915c5f369f4da664be69fde05c22e295799f0beb0c`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/folded_plate_search_v2.py`：折后固定板全节点主光线有限预算搜索；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `365ffe43f86b708b285dc08240321699fd2b952aba9d5cd3f6d2a76c1f57afb0`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/folded_plate_mapping_v2.py`：折后固定板全节点五点有限角几何映射；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `b8937a746552b8bc11968c4995d5d36fc4dba5cd4d5c79d6c260a781be02789c`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fiber_400_folded_v1.py`：0.25°折镜初版工作级波场，宽角截光；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `cc178620bfba5a17dec90463bbd4ea47bb3bb2d0fc1be98729324f9ae86e4599`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fiber_400_folded_v2.py`：0.5°固定折转/校正板400nm中心双偏振五芯工作级波动结果；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `a2ee7e05e732d2b0bd3e81de8413cc3aa1a6e451e4a83a445f518f4389ffe564`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/rf_modes_v1.py`：指定保存波长及GH5模式13路相干RF返回场；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `cb3b5c24d0888118701ecfd7d6d552a2859ef45d9c4af77cbcfa4d682b4709be`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_main_zoom_multi_v1.py`：指定波长模式矢量回程ZoomFFT与有限P0窗口；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `c2ecf28b0f9ee2e965f20b10a05c2504b3038d905b1823f654974268d6b34bbf`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/vector_fts_transfer_multi_v1.py`：指定波长固定FTS逐面矢量Jones传递；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `1ccc9ac2befd101700a913a13d1a282da2f4a2eea077bc3596b9bafe88c99333`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fiber_wave_multi_v1.py`：未折转布局指定波长控制；不用于实体布局；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `9523edc5c0ebcffcc5ce54127c2d92a9ea3003dba0832959345a95ed163b7fb4`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fiber_folded_multi_v1.py`：固定折转布局指定波长五芯波场，可按哈希检查点续算；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `b31bff5da3322476e3ffc737620ab08ac76353128738323fbf3eedba27a4155c`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fast_lct_400_v1.py`：快速LCT初版汇总报错，保留；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `79fcf21bc805d8a8e0464a441255c884f30ea18991e6c350b91faaa290d4a1a1`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fast_lct_400_v2.py`：快速LCT首版比对完整传播，误差约1.8%；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `40ccbecad91c6175455604ce9f1fa62a118a67263b7a1377a6d5957bf55f16f9`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fast_lct_400_v3.py`：加入板二阶相位但纤芯边界不一致；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `91813413bba9faa3e36f12e38d3e04221fe9c87a568d7491b6ec93d9cc875809`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fast_lct_400_v4.py`：相同纤芯边界和板二阶相位，复交叉误差约0.155%，未通过；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `f6957d2b6c7570a8c15b30d039fafe70ced3299e401c88b1010a928c6c3807d6`。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fast_lct_400_v5.py`：叠加局部近似瞳函数，误差未改善，未通过；接口与执行命令见同目录 `REPRODUCE.md`，结果与局限见项目状态；SHA256 `4a77a90ee8d3ff9d5dd5eebabfe870c15abd142c57dc271dc0ae42b6037393ec`。


### 2026-11-24 五路迈克耳孙续算代码

- `work/02_analysis_code/michelson_5roi_20261124_v1/fast_two_stage_400_v1.py`：Candidate fast conjugate-plane LCT; compare with saved 400nm full wave. Ideal paraxial spherical relay with constant Jones fold and plate. Fixed FTS pupil included, but finite primary/fold apertures and spatially varying slab phase omitted; this is a numerical test, not a validated fast system.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fast_two_stage_multi_v1.py`：Candidate fast conjugate-plane LCT; compare with saved 400nm full wave. Ideal paraxial spherical relay with constant Jones fold and plate. Fixed FTS pupil included, but finite primary/fold apertures and spatially varying slab phase omitted; this is a numerical test, not a validated fast system.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fiber_400_folded_summary_v1.py`：Incoherently sum the saved central GH5 two-polarization fibre controls.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fast_two_stage_multi_v2.py`：Candidate fast conjugate-plane LCT; compare with saved 400nm full wave. Ideal paraxial spherical relay with constant Jones fold and plate. Fixed FTS pupil included, but finite primary/fold apertures and spatially varying slab phase omitted; this is a numerical test, not a validated fast system.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/rf_reference_v1.py`：Independent ideal PEC reference at RF lower glass-side plane. Reference replaces sample at that plane, not real reference hardware.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/folded_two_line_400_v1.py`：Two equal lines separated by 0.06 nm using 400nm saved FTS slow envelope. Controlled lines, frozen transfer at 400nm; not two independently computed upstream fields.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fast_two_stage_apply_v1.py`：Candidate fast conjugate-plane LCT; compare with saved 400nm full wave. Ideal paraxial spherical relay with constant Jones fold and plate. Fixed FTS pupil included, but finite primary/fold apertures and spatially varying slab phase omitted; this is a numerical test, not a validated fast system.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fast_two_stage_apply_v2.py`：Candidate fast conjugate-plane LCT; compare with saved 400nm full wave. Ideal paraxial spherical relay with constant Jones fold and plate. Fixed FTS pupil included, but finite primary/fold apertures and spatially varying slab phase omitted; this is a numerical test, not a validated fast system.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/rf_path_basis_400_v1.py`：Save carrier-factored 13-path RF field basis for 400nm central source. New output permits a path Gram; does not rerun historical convergence gates.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_path_basis_400_v1.py`：Single-mode vector plane-wave propagation: RF lower plane to P0 main branch. Infinite planar interfaces; angular-spectrum representation and FINUFFT type 1. Not a treatment of ghost, RF feedback, finite apertures, whole source or spectrum.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/sample_reference_400_v1.py`：Single 400nm GH5 mode: sample and independent ideal-PEC reference.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/gram_path_400_v1.py`：Candidate fast conjugate-plane LCT; compare with saved 400nm full wave. Ideal paraxial spherical relay with constant Jones fold and plate. Fixed FTS pupil included, but finite primary/fold apertures and spatially varying slab phase omitted; this is a numerical test, not a validated fast system.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_path_sum_audit_v1.py`：Reconstruct saved P0 complex field from 13 independently propagated paths.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/rf_svd_400_v1.py`：13-path complex field SVD by a small Hermitian Gram at 400nm.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/gram_svd_400_v1.py`：Candidate fast conjugate-plane LCT; compare with saved 400nm full wave. Ideal paraxial spherical relay with constant Jones fold and plate. Fixed FTS pupil included, but finite primary/fold apertures and spatially varying slab phase omitted; this is a numerical test, not a validated fast system.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/rf_svd_basis0_v1.py`：Build first RF SVD mode for each independent input polarization.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/svd_basis_p0_audit_v1.py`：Independent propagation of first RF singular field vs combination of P0 paths.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_main_zoom_multi_v2.py`：Single-mode vector plane-wave propagation: RF lower plane to P0 main branch. Infinite planar interfaces; angular-spectrum representation and FINUFFT type 1. Not a treatment of ghost, RF feedback, finite apertures, whole source or spectrum.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/vector_fts_transfer_multi_v2.py`：400nm physical planar FTS: vector Jones matrices per angular mode. Optiland rays set actual directions and fixed-P1 eikonal; no coherent sum of sources.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_window_200_mode00_audit_v1.py`：Same physical P0 field with 8mm vs 16mm numerical windows.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/gram_svd_scan_400_v1.py`：Candidate fast conjugate-plane LCT; compare with saved 400nm full wave. Ideal paraxial spherical relay with constant Jones fold and plate. Fixed FTS pupil included, but finite primary/fold apertures and spatially varying slab phase omitted; this is a numerical test, not a validated fast system.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_window_fiber_audit_v1.py`：Compare P0 window effects at fixed five fibre cores with fast operator.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fiber_folded_multi_v2.py`：400 nm two-mode RF/P0 -> vector FTS -> spherical mirror -> five fiber cores. Fresnel scalar mirror propagation, exact RF-to-P0 input retained; phase and metal response at .25deg use a declared tangent-plane approximation. Does not include first ghost, all source modes or fullband. Each calculation is checkpointed.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_support_scan_v1.py`：Bound RF angular box reaching fixed P0 Nyquist square for saved wavelengths.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_main_zoom_multi_v3.py`：Single-mode vector plane-wave propagation: RF lower plane to P0 main branch. Infinite planar interfaces; angular-spectrum representation and FINUFFT type 1. Not a treatment of ghost, RF feedback, finite apertures, whole source or spectrum.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_support_scan_v2.py`：Bound RF angular box reaching fixed P0 Nyquist square for saved wavelengths.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_main_zoom_adaptive_v1.py`：Single-mode vector plane-wave propagation: RF lower plane to P0 main branch. Infinite planar interfaces; angular-spectrum representation and FINUFFT type 1. Not a treatment of ghost, RF feedback, finite apertures, whole source or spectrum.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_operator_v1.py`：Reusable vector RF->P0 main-branch operator for fixed P0 16mm grid. Engineering interfaces match saved propagation. No ghost/aperture qualification.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_adaptive_audit_v1.py`：Compare adaptive-band P0 to wide-band saved fields, identical 16mm grid.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_operator_audit_v1.py`：Validate reusable RF->P0 operator against two saved adaptive runs.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fast_relay_operator_v1.py`：Reusable two-stage finite-primary Fresnel relay/Jones operator. Fixed candidate layout; fold aperture omitted and plate phase quadratic.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fast_relay_operator_audit_v1.py`：Refactored relay vs saved single-mode fast outputs.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/pilot_svd_gram_mode_v1.py`：One saved node/mode, low-rank 13-path five-core scan Gram and PEC reference. Deterministic local engineering approximation; each polarization checkpointed. No claim of fullband reconstruction or real apparatus qualification.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/pilot_svd_gram_mode_v2.py`：One saved node/mode, low-rank 13-path five-core scan Gram and PEC reference. Deterministic local engineering approximation; each polarization checkpointed. No claim of fullband reconstruction or real apparatus qualification.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/batch_svd_controller_v1.py`：Local, resumable GH5 Gram batch, one child at a time; no qualification claim.；接口、输入及输出见源码及同目录复现说明；依赖 Python/NumPy/SciPy，波场计算另需 FINUFFT，Optiland 表面计算需 Optiland 0.6.2；版本见文件名；验证仅限对应独立报告，不代表系统通过。

- `work/02_analysis_code/michelson_5roi_20261124_v1/aggregate_gram_node_v1.py`：读取 25 个模式及双偏振已完成、哈希验证的13路 Gram 和参考，按源权重与相位载波非相干汇总单个波长；接口 `--wavelength --run`，输入批次检查点与冻结元数据，输出单节点 `node.npz/report.json`；Python/NumPy，v1；缺模式时实测拒绝汇总，完整节点尚未产生，物理结果未验证。

- `work/02_analysis_code/michelson_5roi_20261124_v1/pilot_svd_gram_mode_v3.py`：保留原五节点并补算四节点及八留出扫描点的13路样品和PEC参考 Gram；`--refine-from` 指定冻结检查点，其余接口见源码；Python/NumPy/SciPy/FINUFFT；v3 正在执行，结果待检查。
- `work/02_analysis_code/michelson_5roi_20261124_v1/aggregate_gram_node_v2.py`：汇总多模式并将通过复交叉门的五或九节点变到统一九节点；输入逐模式结果，输出单波长汇总；Python/NumPy/SciPy；v2 尚无完整节点验证，臂 B 功率的插值误差尚需单独检查。
- `work/02_analysis_code/michelson_5roi_20261124_v1/pilot_ils_v1.py`、`pilot_ils_v2.py`：单模式双偏振实算 Gram 对单色和0.06 nm双线生成干涉图与FFT；v1 广播错误导致申请超大数组失败，无输出，v2 400nm离轴成功；未证明全源全带。Python/NumPy/SciPy。

- `work/02_analysis_code/michelson_5roi_20261124_v1/profile_gram_stages_v1.py`：一次400nm冻结中心源及首个低秩基的RF、P0、两臂、镜与纤端计时；无参数、输出 `profile_gram_stages_400_01/report.json`；Python/NumPy/SciPy/FINUFFT，v1；实测为并发作业下计时，非独占基准。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fts_scan_synthesis_v1.py`：带慢扫描包络的复波数谱合成共同 OPD 干涉图与复相位参考恢复；函数接口 `synthesize`、`recover`、`reference_ratio`，依赖 NumPy/SciPy；v1 双频独立直接求和及相位参考合成控制通过，仅算法 L2，不代表全链。
- `work/02_analysis_code/michelson_5roi_20261124_v1/fts_scan_synthesis_test_v1.py`：上述合成算法独立双频直接求和、DC和0.37参考比值控制，输出 `fts_scan_synthesis_control_01/report.json`；Python/NumPy/SciPy，v1，已执行。

- `work/02_analysis_code/michelson_5roi_20261124_v1/fullband_fts_working_v1.py`：要求93个完整GH5汇总节点，将中心膜因子及往返载波相位分离后按波长插值，按波数密度合成共同扫描并生成样品/独立PEC复FFT比；`--run`、可选 `--node-prefix`，输入单节点Gram与冻结名义源/QE，输出谱与干涉图；Python/NumPy/SciPy/FINUFFT，v1。当前仅缺节点防护已实际执行，完整流程及留出门均未执行，不得作为通过证据。

- `work/02_analysis_code/michelson_5roi_20261124_v1/relay_batch_probe_v1.py`：600nm 实际双偏振场的固定中继串行与两场批量对照；无参数，输出 `relay_batch_probe_01/report.json`；NumPy/SciPy，v1，字段一致，计时受并发影响。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_batch_probe_v1.py`：400nm 两个已保存复路径P0算子串行与批量CZT/Jones对照，保留NUFFT计划，输出 `p0_batch_probe_01/report.json`；NumPy/SciPy/FINUFFT，v1，字段一致，计时受并发影响。
- `work/02_analysis_code/michelson_5roi_20261124_v1/ghost_fiber_partial_v1.py`、`ghost_fiber_partial_v2.py`：400nm同模式主束及一级鬼像有限窗口片段经两臂和五芯传播的相干敏感性；v1文件名错误且无结果，v2正在运行；严重输入截窗故不构成泄漏上界；依赖NumPy/SciPy，输入保存的P0片段及Jones。

- `work/02_analysis_code/michelson_5roi_20261124_v1/gram_rephase_audit_v1.py`：用实际400nm两个源模式、双偏振的复交叉Gram，独立直接相加与载波重相位后相加核对；无参数，输出 `gram_rephase_audit_01/report.json`；Python/NumPy，v1，数值闭合通过，非完整GH5。

- `work/02_analysis_code/michelson_5roi_20261124_v1/detector_noise_scenarios_v1.py`：假设接收功率、量子效率、积分时间、暗电流、读噪、源波动与满阱，计算每点散粒/读出/暗噪/功率波动、峰值动态范围和扫描时间；CLI 参数见源码，输出 `detector_noise_assumed_01/report.json`；Python/NumPy，v1，计算完成，仅假设情景。
- `work/02_analysis_code/michelson_5roi_20261124_v1/spatial_crosstalk_400_v1.py`：真实400nm中心源双偏振返回场乘各RF虚拟圆掩膜，分别经P0、两臂和固定五芯，保存条件5×5矩阵及三扫描位置交叉项；无参数、输出固定目录；Python/NumPy/SciPy/FINUFFT，v1，正在运行，不是全源全带串扰。

- `work/02_analysis_code/michelson_5roi_20261124_v1/slow_power_audit_v1.py`：读取200nm离轴、400/600nm中心的双偏振全传播13镜位，比较5/9节点样品臂B功率对四个留出点；无参数，输出 `slow_power_audit_01/report.json`；Python/NumPy/SciPy，v1，局部通过，不覆盖PEC参考。

- `work/02_analysis_code/michelson_5roi_20261124_v1/pilot_reference_fft_v1.py`：单实际源模式、双偏振、13路径样品和独立理想PEC参考的200001点扫描与选频复FFT比值；`--pilot --run`，Python/NumPy/SciPy，v1，200nm试算已执行，非连续谱反射率。
- `work/02_analysis_code/michelson_5roi_20261124_v1/p0_ghost_zoom_v2.py`：将既存一级鬼像新增传播的P0窗口从8mm扩展至16mm、保持像素与其他参数；`--pad --run`，Python/NumPy/SciPy/FINUFFT，v2已执行，窗口仍有边缘能量且非泄漏上界。
- `work/02_analysis_code/michelson_5roi_20261124_v1/ghost_fiber_window16_v1.py`：已保存16mm主束与鬼像进入两臂/五芯的相干敏感性；无参数，输出固定目录，Python/NumPy/SciPy，v1运行中，非严格鬼像上界。

- `work/02_analysis_code/michelson_5roi_20261124_v1/ghost_window_audit_v1.py`：比较8mm和16mm共同P0复场及两窗口纤端绝对鬼像影响的三角不等式界；无参数，输出 `ghost_window_audit_01/report.json`；Python/NumPy，v1已执行，仅限定两窗口，不约束其外尾场。


### 2026-11-25 阶段一：受控单色线型

- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_controlled_grid_audit_v1.py`：固定P0高斯双偏振控制，200/400/600nm比较512与1024网格、三个镜位的五芯两臂功率与复交叉；无参数，输入三组512/1024 Jones，输出 `goal1_grid_audit_01/report.json`；Python/NumPy/SciPy，v1已运行，仅覆盖该受控场。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_line_node_v1.py`：固定P0高斯单色输入、固定Jones和反射中继、双偏振慢扫描、独立留出、200001点五路干涉图和FFT；接口 `--wavelength --jones-run --run`，Python/NumPy/SciPy，v1已执行；仅受控角谱，非全源。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_line_angle_v2.py`：在前式中提供 `--grid --qx --qy`，用于固定大角度受控光场的独立极值测试；v2正在运行，不代表所有角谱。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_fullband_controller_v1.py`：本地按保存的波长逐节点顺序运行受控单线、记录Jones及节点日志和断点；接口 `--run [--resume]`，需Optiland 0.6.2及NumPy/SciPy环境，v1正在运行；不执行13路径样品批次。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_real_field_anchors_v1.py`：从四个已保存真实前端工程模式提取P0角谱及完整中继五芯线型；无参数，输出 `goal1_real_field_anchors_01/report.json`；Python/NumPy/SciPy，v1已执行，仅有限模式。

- `work/02_analysis_code/michelson_5roi_20261124_v1/aggregate_gram_node_v3.py`：修复v2统一九扫描节点时检查数组形状错误，保留超门拒绝及每模式哈希；`--wavelength --run`；Python/NumPy/SciPy；400/600nm 50模式贡献实际汇总及重相位闭合通过，v2汇总曾失败且无输出。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_reused_ensemble_ils_v1.py`：由此前完成的单波长50个非相干模式Gram汇总恢复五路单色干涉图/线型；`--aggregate --run`，Python/NumPy/SciPy；400/600已执行，不重新运行源传播。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_two_line_v1.py`：用既存中心波长慢传递构造相隔0.06nm等强双线；`--line-run --run`，Python/NumPy/SciPy，v1已执行600nm大角控制，两线未分别重追迹。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_direct_dtft_v1.py`：对已有有限OPD干涉图以chirp-z重新计算线宽与原零填充FFT比较；无参数，输出 `goal1_direct_dtft_01`，Python/NumPy/SciPy，v1已执行。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_opd_window_audit_v1.py`：把已计算600nm干涉图真实截为±4/6/8mm并用chirp-z测五芯线宽；无参数，输出 `goal1_opd_window_audit_01`，Python/NumPy/SciPy，v1已执行。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_fullband_summary_v1.py`：核对所有波长节点与哈希，汇总五芯线宽/调制度图表并附大角和实际场锚点；`--run`，Python/NumPy/Matplotlib，v1尚缺节点，实测拒绝不完整输入；完整执行待计算结束。

- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_jones_arbitrary_v1.py`、`goal1_line_arbitrary_v1.py`：任意单色名义材料控制初稿存在语法错误，未执行，保留；对应 `goal1_jones_arbitrary_v2.py`、`goal1_line_arbitrary_v2.py` 修复后分别提供任意波长Optiland Jones及固定大角光束线型，接口沿用原脚本，已分别对599.97/600.03nm执行，依赖Optiland与NumPy/SciPy。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_two_line_physical_v1.py`：将两条分别真实执行名义Optiland/中继的单色线强度相加，生成双线图和五芯峰谷；无参数，输出 `goal1_two_line_physical_600_01`；Python/NumPy/SciPy，v1已执行，非实测源。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_pec_actual_mode_v1.py`：指定冻结前端单源模式与双偏振，以理想PEC反射返回逐面传播至P0、FTS和五芯，保存角谱分布、单色干涉图及扫描留出验证；`--wavelength --mode --jones-run --run`；Python/NumPy/SciPy/FINUFFT；299/499nm中心模式运行中，非全源或真实参考。

- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_two_line_physical_v2.py`：将分别计算的599.94和600.00nm固定大角输入强度相加，五芯0.06nm双线；无参数，输出 `goal1_two_line_physical_inside_600_01`；Python/NumPy/SciPy，v2已执行，非实测源。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_fullband_summary_v2.py` 至 `goal1_fullband_summary_v5.py`：在v1基础上依次纳入实际PEC模式、正交大角、带内双线及独立留出点插值检查；接口 `--run`，Python/NumPy/SciPy/Matplotlib，v5尚待全节点完成后执行。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_p0_angular_plot_v1.py`：四个已保存实际模式的P0横向E²角谱径向分布，孔径内各自归一；无参数，输出 `goal1_p0_angular_plot_01`，Python/NumPy/Matplotlib，v1已执行，非全源角谱。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_layout_figure_v1.py`：据既存Optiland和折转几何绘制FTS中心平面图及中继中心3D示意；无参数，输出 `goal1_layout_figure_01`，Python/NumPy/Matplotlib，v1已执行，不作为光线净空证明。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_beam_planes_v1.py`：绘制保存的400nm中心模式P0和五芯面相对E²，标注输入窗不同；无参数，输出 `goal1_beam_planes_01`，Python/NumPy/Matplotlib，v1已执行。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_examples_figure_v1.py`：绘制600nm受控单线/干涉/调制度与独立带内双线示例；无参数，输出 `goal1_examples_figure_01`，Python/NumPy/Matplotlib，v1已执行，非实测。

- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_angular_mixture_v1.py`：将已存2.5/5.5mrad独立入射模式的干涉图按中央芯臂A等贡献非相干相加，在200/400/600nm直接测五芯线宽；无参数，输出 `goal1_angular_mixture_01`；Python/NumPy/SciPy，v1已执行，仅人为权重压力测试。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_pol_ils_audit_v1.py`：对四个保存的实际前端单模式分别计算每偏振、每芯有限扫描线宽；无参数，输出 `goal1_pol_ils_audit_01`；Python/NumPy/SciPy，v1已执行，不是全源。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_fullband_summary_v6.py`、`goal1_fullband_summary_v7.py`：纳入双角混合及分偏振控制、哈希和独立留出点，全带五芯CSV/图/报告；`--run`，Python/NumPy/SciPy/Matplotlib，v7 91节点执行成功；受控输入范围内数值结果，不代表完整硬件通过。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_write_report_v1.py`：读取已完成阶段一汇总生成 `wiki/04_Experiments/Michelson_FTS_Stage1_20261125.md`；无参数，Python标准库，v1已执行，报告保留实际范围和问题。

### 2026-11-25 阶段一补图脚本

- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_optiland_native_figures_v1.py`：从保存的固定FTS和折转几何重建 Optiland 原生两臂/中继与五芯坐标展示；无参数；输入几何JSON与400nm材料元数据，输出独立图目录，依赖 Optiland/NumPy/Matplotlib；v1 保留原型版本。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_optiland_native_figures_v2.py`：从保存的固定FTS和折转几何重建 Optiland 原生两臂/中继与五芯坐标展示；无参数；输入几何JSON与400nm材料元数据，输出独立图目录，依赖 Optiland/NumPy/Matplotlib；v2 保留原型版本。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_optiland_native_figures_v3.py`：从保存的固定FTS和折转几何重建 Optiland 原生两臂/中继与五芯坐标展示；无参数；输入几何JSON与400nm材料元数据，输出独立图目录，依赖 Optiland/NumPy/Matplotlib；v3 保留原型版本。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_optiland_native_figures_v4.py`：从保存的固定FTS和折转几何重建 Optiland 原生两臂/中继与五芯坐标展示；无参数；输入几何JSON与400nm材料元数据，输出独立图目录，依赖 Optiland/NumPy/Matplotlib；v4 最终执行，交点几何对照 L2；光线图不证明相干场或净空。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_review_spectra_interferograms_v1.py`：读取保存五路单线、双线和构成信号，输出恢复谱、全扫描与ZPD图及输入哈希；无参数，依赖NumPy/Matplotlib；v1 执行时OPD浮点容差过紧而中止。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_review_spectra_interferograms_v2.py`：读取保存五路单线、双线和构成信号，输出恢复谱、全扫描与ZPD图及输入哈希；无参数，依赖NumPy/Matplotlib；v2 保留中间版本。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_review_spectra_interferograms_v3.py`：读取保存五路单线、双线和构成信号，输出恢复谱、全扫描与ZPD图及输入哈希；无参数，依赖NumPy/Matplotlib；v3 保留中间版本。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_review_spectra_interferograms_v4.py`：读取保存五路单线、双线和构成信号，输出恢复谱、全扫描与ZPD图及输入哈希；无参数，依赖NumPy/Matplotlib；v4 最终执行并检查，原信号复用、双线闭合1.14e-7。

### 连续三维光路图

- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_optical_continuous_3d_v1.py`：Optiland 两顺序臂经共同中继的实际光线追迹、原生实体面sag网格和统一坐标三维渲染；无参数，输入已保存几何/400nm材料，输出图和哈希报告；依赖 Optiland/NumPy/Matplotlib；读取编码错误未执行完成。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_optical_continuous_3d_v2.py`：Optiland 两顺序臂经共同中继的实际光线追迹、原生实体面sag网格和统一坐标三维渲染；无参数，输入已保存几何/400nm材料，输出图和哈希报告；依赖 Optiland/NumPy/Matplotlib；保留独立原型。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_optical_continuous_3d_v3.py`：Optiland 两顺序臂经共同中继的实际光线追迹、原生实体面sag网格和统一坐标三维渲染；无参数，输入已保存几何/400nm材料，输出图和哈希报告；依赖 Optiland/NumPy/Matplotlib；保留独立原型。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_optical_continuous_3d_v4.py`：Optiland 两顺序臂经共同中继的实际光线追迹、原生实体面sag网格和统一坐标三维渲染；无参数，输入已保存几何/400nm材料，输出图和哈希报告；依赖 Optiland/NumPy/Matplotlib；保留独立原型。
- `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_optical_continuous_3d_v5.py`：Optiland 两顺序臂经共同中继的实际光线追迹、原生实体面sag网格和统一坐标三维渲染；无参数，输入已保存几何/400nm材料，输出图和哈希报告；依赖 Optiland/NumPy/Matplotlib；最终版本已执行及目检，局部几何 L2。

### 阶段二 GPU 恢复运行（2026-11-25）

- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/gpu_production_controller_v1.py`：按93场生成固定Jones并逐波长运行自适应双偏振13路径GPU worker，记录账本和隔离失败；`--wavelength`、`--modes` 为可选；GPU/CuPy物理、CPU文件编排；199nm双模式先导通过，正式运行中，完整科学结果待验收。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/gpu_numerics_new_instance_v1.py` 与 `run_new_instance_smoke_v1.sh`：新实例复用合成FFT/NUFFT数值控制；无参数，CuPy/cuFINUFFT，20261125种子，已执行通过，非样品验证。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/gpu_aggregate_node_v1.py`：候选GH5加权和13路径Gram去载波汇总，`--wavelength`、`--run`；依赖CuPy/SciPy、实际GPU检查点；199/200nm局部执行和199nm独立CPU直和检查通过；全带待运行。

- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/audit_aggregate_cpu_v1.py`：对199nm回收的50个模式偏振检查点独立CPU加权求和，比较共同33位置上的GPU汇总；无参数，NumPy/SciPy，已运行局部L2。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/gpu_spectral_integration_audit_v1.py` 与 `run_spectral_integration_audit_v1.sh`：合成谱的频率网格加倍、直接积分、五路FFT及比值控制；无参数，CuPy；已运行局部算法验证，不代表真实全带结果。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/run_aggregate_node_v1.sh`：设置既有GPU环境并运行 `gpu_aggregate_node_v1.py`；透传波长和输出参数；已用于199/200nm局部控制。

### 阶段二下游恢复（2026-11-25）

- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/cpu_aggregate_node_v1.py`：CPU实现共33 OPD点的GH5加权去相位汇总；--wavelength/--run；199nm对GPU通过局部对照。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/cpu_batch_aggregate_v1.py`：一次性遍历93波长、CPU批量汇总并标记pending/失败；无参数；已在远端处理5个完整节点。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/collect_gpu_results_v1.py`：逐文件非覆盖回收与哈希检查原型；--aggregate-only/--wavelength；保留。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/collect_gpu_results_v2.py`：逐文件回收避免复制双份，199nm节点实测；保留中间版。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/collect_gpu_results_v3.py`：回收节点并兼容wave_目录命名；199nm哈希检查通过。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/collect_gpu_wave_archives_v1.py`：每波长一次SSH归档模式并检查50偏振检查点；--wavelength可选；199nm执行通过。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/spectrum_core_v1.py`：支持NumPy/CuPy的光谱Gram分离与插值原型；导入顺序失败，保留。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/spectrum_core_v2.py`：冻结TMM路径因子与中心相位恢复、33点Gram波长插值；接口SpectralModel；CPU实际UV局部测试，GPU未验证。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/holdout_201_cpu_v1.py`：201.113nm真实留出原型，导入失败。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/holdout_201_cpu_v2.py`：四邻节点留出、各通道分量误差；已执行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/holdout_201_cpu_v3.py`：加入样品臂A/PEC臂A比值门；最大4.79e-4，不通过2e-5。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/uv_local_fts_recovery_v1.py`：实际UV局部频率积分控制原型；直接积分误差误标归一，保留。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/uv_local_fts_recovery_v2.py`：修复直接积分误差归一，1x/2x局部执行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/uv_local_fts_recovery_v3.py`：2x/4x局部频率积分对照，已执行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/uv_local_fts_recovery_v4.py`：名义权重、200nm硬切UV局部频率积分，已执行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/uv_local_fts_recovery_v5.py`：名义权重、199.854nm守护支持UV局部频率积分，已执行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/uv_boundary_compare_v1.py`：比较局部硬切与守护边界和频率网格；输出图及报告，已执行目检。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/fullband_recovery_gpu_v1.py`：全带CuPy恢复候选初版；未运行，保留。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/fullband_recovery_gpu_v2.py`：93节点、8留出、名义权重、功率和PEC相位、2x/4x与直接积分；--nodes/--output/--boundary；静态检查，GPU与全带待验证。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/run_fullband_recovery_v1.sh`：设置既有单GPU环境并启动全带恢复v2；透传参数；未执行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/fullband_recovery_cpu_control_v1.py`：全带恢复算法的CPU局部五节点控制，已执行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/fullband_recovery_cpu_control_v2.py`：加入物理非负与留出门的CPU局部控制；已执行，仅局部。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/fullband_recovery_gpu_control_v1.py`：全带恢复算法GPU五节点局部控制；未执行，等待生产结束。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/run_recovery_gpu_control_v1.sh`：设置GPU环境运行局部对照，未执行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/compare_recovery_backends_v1.py`：对同输入CPU/GPU恢复数组进行逐项比较；--cpu/--gpu/--output；未执行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/plot_recovery_v1.py`：绘制五芯样品/PEC光谱、掩膜比值和全扫描/ZPD图；--input/--output；局部数据已执行目检。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/evaluate_quality_v1.py`：检查93节点哈希、50模式、扫描门、参考和8留出；--nodes/--recovery/--output；缺88节点控制已正确标记。

### 阶段二生产后依赖作业

- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/postproduction_dependency_v1.py`：生产完成与GPU空闲依赖、模式哈希门、局部CPU/GPU对照、93节点聚合、双边界恢复及质量报告；`--self-test`/`--check-once`/`--resume`；保留原型，等待期间替换，不影响生产。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/postproduction_dependency_v2.py`：生产完成与GPU空闲依赖、模式哈希门、局部CPU/GPU对照、93节点聚合、双边界恢复及质量报告；`--self-test`/`--check-once`/`--resume`；保留原型，等待期间替换，不影响生产。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/postproduction_dependency_v3.py`：生产完成与GPU空闲依赖、模式哈希门、局部CPU/GPU对照、93节点聚合、双边界恢复及质量报告；`--self-test`/`--check-once`/`--resume`；保留原型，等待期间替换，不影响生产。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/postproduction_dependency_v4.py`：生产完成与GPU空闲依赖、模式哈希门、局部CPU/GPU对照、93节点聚合、双边界恢复及质量报告；`--self-test`/`--check-once`/`--resume`；保留原型，等待期间替换，不影响生产。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/postproduction_dependency_v5.py`：生产完成与GPU空闲依赖、模式哈希门、局部CPU/GPU对照、93节点聚合、双边界恢复及质量报告；`--self-test`/`--check-once`/`--resume`；保留原型，等待期间替换，不影响生产。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/postproduction_dependency_v6.py`：生产完成与GPU空闲依赖、模式哈希门、局部CPU/GPU对照、93节点聚合、双边界恢复及质量报告；`--self-test`/`--check-once`/`--resume`；v6自检与等待运行，完整后处理尚未执行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/audit_production_sample_v1.py`：只读检查199nm 50个偏振检查点的SHA、形状和自适应门；无参数，远端CPU已通过。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/plot_recovery_svg_v1.py`：仅依赖NumPy/标准库，从恢复数组生成五路样品/PEC谱与干涉SVG；--input/--output；小带CPU控制已运行，SVG结构检查通过。

- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/export_raw_spectrum_gpu_v1.py`：93聚合节点重建0.002nm样品/PEC原始臂功率与ZPD复交叉；--nodes/--output，GPU待验证。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/run_export_raw_spectrum_v1.sh`：单GPU原始谱导出环境包装；未执行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/raw_spectrum_cpu_control_v1.py`：深UV五节点原始谱CPU对照；--nodes/--output，已执行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/raw_spectrum_gpu_control_v1.py`：深UV五节点原始谱GPU对照；未执行，等待GPU空闲。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/run_raw_spectrum_gpu_control_v1.sh`：原始谱GPU小带控制包装；未执行。

### 阶段二执行与回收

- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/postproduction_dependency_v7.py`：修复v6节点路径变量冲突，检查后从已存断点执行hard/guard后处理；远端已执行，原失败日志保留。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/fullband_recovery_grid_4x8x_v1.py`：同一物理模型guard 4x/8x积分网格重建与对照；--nodes/--output/--boundary，GPU已运行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/run_grid_4x8x_v1.sh`：设置既有单GPU环境执行4x/8x恢复；已运行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/guard_grid_endpoint_audit_v1.py`：guard 2x/4x区域误差及奇数FFT插值对照；已执行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/guard_grid_endpoint_audit_v2.py`：增加保持同频的精确末点贡献对照；已执行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/grid_4x8x_region_audit_v1.py`：guard 4x/8x全带/去边误差、位置与RMS；已执行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/plot_stage2_channels_v1.py`：五芯原始样品/PEC及有限扫描比值图；无参数，已执行并目检。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/plot_stage2_interferograms_v1.py`：五芯样品及PEC全扫描/ZPD实际干涉图；无参数，已执行并目检。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/export_stage2_csv_v1.py`：原始谱/FFT/干涉CSV导出，报告错误用lossless一词；保留原型。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/export_stage2_csv_v2.py`：修正CSV舍入说明，导出12位有效数字及来源哈希；已执行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/final_integrity_manifest_v1.py`：对本地交付、节点和原始模式归档/代码生成SHA清单；已执行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/write_stage2_report_v1.py`：基于实际质量、留出、积分及端点结果生成阶段二报告；已执行。

- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/final_integrity_manifest_v2.py`：汇总阶段二完整输出、93波长原始归档、聚合节点、GPU任务代码及最终报告SHA；无参数，已执行，661项。

- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/write_stage2_report_v2.py`：对应最终清单路径的报告复现版本；v1已实际生成报告，随后仅更新清单路径。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/final_integrity_manifest_v3.py`：包含额外CPU/GPU对照和后处理日志的最终SHA清单，已运行，684项。

- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/compare_legacy_raw_receiver_v1.py`：单独比较旧未卷积raw样品/参考与新臂A/PEC；无参数，已执行并保存图及输入哈希，不是同接收器精度验证。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/stage2_add_legacy_v1.py`：在阶段二报告中增加旧未卷积对照；无参数，已执行。
- `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/final_integrity_manifest_v4.py`：纳入旧raw对照后的最终源码、输出、归档和报告SHA，已执行，691项。


### fts_5roi_inverse_20261127_v1/audit_blind.py

- 路径：`work/02_analysis_code/fts_5roi_inverse_20261127_v1/audit_blind.py`。功能：盲核验五路观测哈希、参考 FFT 与投影闭合、对照旧4×并扫描波数周期。接口：一个必须不存在的输出目录参数；输入及输出和依赖见同目录 `REPRODUCE.md`。版本 v1；本机 CPU 实际运行成功，属于观测一致性核查，不是参数反演。

- `work/02_analysis_code/fts_5roi_inverse_20261127_v1/blind_fit_v1.py`：六个独立起点的初步盲拟合；单输出目录参数。已运行，多个解停在边界或预算。
- `work/02_analysis_code/fts_5roi_inverse_20261127_v1/blind_fit_v2.py`：公开边界腔长扫描、多盆地 TMM 盲拟合；单输出目录参数。已运行并封存；不包含有限OPD响应。
- `work/02_analysis_code/fts_5roi_inverse_20261127_v1/score_v1.py`：验证拟合哈希后才读生成值评分；拟合JSON和输出JSON两个参数，已运行。
- `work/02_analysis_code/fts_5roi_inverse_20261127_v1/assess_v1.py`：同模型合成控制、缩放Jacobian、ROI消融及残差图；输出目录与封存拟合路径两个参数，已运行。
- `work/02_analysis_code/fts_5roi_inverse_20261127_v1/sensitivity_v1.py`：全带/裁剪/旧4×局部敏感性；输出目录与封存拟合路径两个参数，已运行。以上依赖、输入和输出见同目录 `REPRODUCE.md`；验证仅限近似模型。

- `work/02_analysis_code/fts_5roi_inverse_20261127_v1/native_refine_v1.py`：全原生频率点、指定波段和旧网格点频局部拟合；输出目录和原盲拟合路径；已运行。
- `work/02_analysis_code/fts_5roi_inverse_20261127_v1/finite_scan_v1.py`：2× PEC-only 有限扫描单步原型；输出目录和原生拟合路径；已运行。
- `work/02_analysis_code/fts_5roi_inverse_20261127_v1/finite_scan_v2.py`：2× PEC-only 因子化前向、有限扫描近似迭代及合成控制；接口同v1；已运行，未作Filon端点修正。
- `work/02_analysis_code/fts_5roi_inverse_20261127_v1/finite_scan_4x_v1.py`：4× PEC-only 单点评估；输出目录、原生拟合和2×结果三个参数；已运行。
- `work/02_analysis_code/fts_5roi_inverse_20261127_v1/score_native_v1.py`：验证原生格与有限扫描封存哈希后独立评分；两份输入及一个新输出路径；已运行。
- `work/02_analysis_code/fts_5roi_inverse_20261127_v1/summarize_native_v1.py`：整合2×/4×谱差并绘制原生格残差；结果父目录和新输出目录；已运行。输入输出、依赖、命令和局限见 `REPRODUCE_native.md`。


## 2026-11-29 五路样品 0.01° 楔角批次准备

- `work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/prepare_run_v1.py` v1。Python 3.12 标准库；`prepare|verify|archive`。从前次 freeze/交付清单、固定几何、93 个入射场和 GPU Python 链生成只切换楔角的隔离配置、包装器和 SHA-256 传输清单。可选 tar 不覆盖结果。本地 prepare/verify 已运行，未生成生产 tar。
- `work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/run_payload_v1.sh` v1。Linux Bash、flock、sha256sum、用户新实例既有 GPU Python/CuPy/cuFINUFFT 环境；`pilot|production`。复用旧控制器及 GPU/CPU 代码，隔离 checkpoint、日志和后处理目录。本地 Bash 语法检查，尚无 GPU 执行。
- `work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/audit_pilot_v1.py` v1。Python 3.10+ 标准库，读取九个新模式的 JSON/NPZ 哈希和自适应扫描误差，输出18偏振的 P0 角谱及空间边缘台账。准备阶段仅语法与本地控制输入检查。
- 准备包 `preflight_01/overrides/` 由准备入口生成。GPU worker 新增同网格 P0 q 截断诊断，FFT 端点修正入口改指向新生产树，六个 shell 包装器从本次实例环境取解释器。具体来源、相对路径和哈希见 manifest，无新 GPU 验证。

- work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/deploy_payload_v1.py v1。Python 3.12、OpenSSH；验证本地清单后流式同步至确认的持久盘，在目标端逐件复核 SHA-256；部署 230 件已通过。environment 模式的在线环境失败已保留。
- work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/bootstrap_cuda124_v1.sh v1。Ubuntu/Python 3.10 venv 及 PyPI；在线安装记录保留，生产改用离线方式。
- work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/fetch_wheels_v2.py 与 fetch_wheels_v3.py。Python 3.12 官方 PyPI range 下载、断点续传和 SHA-256。v2 的 fastrlock 多轮子选择失败由 v3 处理，14 文件均核验。
- work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/requirements_cuda124_v1.txt、deploy_wheels_v2.py 与 bootstrap_offline_v2.sh。固定 CUDA 12.4 轮子版本，复核 PyPI 官方 SHA、SSH 同步、在 Linux 数据盘安装 venv 并保存 freeze 与日志。
- work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/submit_gpu_v1.sh v1。Linux Bash、tmux、已验证 GPU 和盘；启动且仅启动一份先导/生产会话，保留运行退出收据。
- work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/collect_payload_v1.py v1。Python 3.12 标准库和 SSH；验证完成收据，流式读取结果，按远端清单检查本地逐件 SHA-256。
- work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/compare_tilt_runs_v1.py v1。NumPy、Matplotlib；读取新旧 Filon 8× 数据绘五路恢复谱与干涉图，产出相同掩膜量化对照。当前已核查命令接口，实际输出留待新计算完成。

- work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/audit_modulation_v1.py v1。NumPy；输入 18 个先导偏振 NPZ 和 pilot_polarizations.json，重组 13 路 Gram、核调制度范围并记录每芯 ZPD 及最小值；已在新实例运行成功。


## 2026-11-30 固定样品臂五 ROI 条纹 v1/v2

- `work/02_analysis_code/michelson_five_roi_fringe_20261130_v1/trace_500.py`：固定几何 Optiland 500 nm 射线三路径，输出 JSON；NumPy、SciPy、Optiland；运行成功，局部 L1。
- `work/02_analysis_code/michelson_five_roi_fringe_20261130_v1/trace_band.py`：按 25 nm 距离逐节点保存固定几何五 ROI 射线；NumPy、SciPy、Optiland；运行成功，局部 L1。
- `work/02_analysis_code/michelson_five_roi_fringe_20261130_v1/evaluate.py`、`evaluate_v2.py`：四波长有限圆芯标量高斯复交叉、条件串扰、曲线与 SNR；v1 SNR 误差已保留，v2 修正；NumPy、Matplotlib、冻结接口/prysm；运行成功，模型局部 L2。
- `work/02_analysis_code/michelson_five_roi_fringe_20261130_v1/broadband_v1.py`、`broadband_v2.py`：色散插值、全带两路径模板检出；v1 比较采样点数不同而失败，v2 固定物理采样修正；NumPy、SciPy、Matplotlib、prysm；运行成功，受控模型局部 L2。
- `work/02_analysis_code/michelson_five_roi_fringe_20261130_v1/verify_v2.py`：圆芯与解析高斯交叉项及固定种子四相移蒙特卡洛对照；运行成功，局部 L2。

各入口、输入输出和命令见同目录 `REPRODUCE.md`；适用范围见 `wiki/01_Projects/Michelson_Five_ROI_Fringe_20261130/报告.md`。


- work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/collect_payload_v2.py v2。Python 3.12、SSH、远端 flock/tar/sha256sum；使用绝对运行锁，收集正式退出后的新运行，实测 14,477 件哈希匹配。
- work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/compare_tilt_runs_v2.py v2。NumPy、Matplotlib；从已核验的旧/新 Filon 8× 数据生成五路光谱、干涉图及共同有效掩膜上新旧差，增加往返延迟视图及逐点最大变化，已运行及目检。

## 固定样品臂五 ROI 复谱 20261130 v1

目录 `work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/`，环境、参数及命令见该目录 `REPRODUCE.md`；输出位于 `work/04_results_and_datasets/michelson_five_roi_spectrum_20261130_v1/`。

- `run_v1.py`：射线与膜系生成五芯样品/标准镜双边扫描、FFT 和初版比值；输入固定几何、17 波长射线及膜系，输出扫描、复谱和图。旧比值尚未乘标准镜反射率 −1，旧离格控制使用插值，不作为最终真值。接续时已有运行结果。
- `trace_pm2.py`：独立追踪 ±2 mm 标准镜参考射线，输入固定几何和 Optiland 模型，输出三个波长射线 JSON，接续时已有结果。
- `scan_motion_v2.py`：根据 −4/0/+4 mm 参考射线拟合扫描包络，生成修正扫描和复谱，并核对 ±2 mm 射线；输入 v1 输出和射线 JSON，接续时已有结果。
- `audit_v3.py`：在实际 FFT 点重新计算解析重叠与膜系，修正标准镜符号并计算分域误差；用半波数步长独立求值进行直接积分。输入 v1/v2 数据和射线，输出 `audit_physical_reflectance.npz`、`audit_error_domains.csv`、`audit_independent_quadrature.csv` 和两幅图；本轮实际运行成功，模型内局部 L2。
- `audit_envelope_v3.py`：33 个波数及 ±1/±3 mm 镜位检验复交叉项四次扫描插值；输入现有 v1/v2 数据与射线，输出 `audit_envelope_interpolation.csv`；本轮实际运行成功，局部数值检查。
- `lines/line_check.py`：五芯单色线型与等强双线检查，输出 `lines/` 下的数据和图；依赖、接口、参数与验证见 `lines/README.md`。

依赖 Python、NumPy、SciPy、Matplotlib、prysm 和 Optiland；均不构成真实多模耦合和硬件 L3 验证。

- `work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/audit_dynamic_v3.py`：对五芯中的 ROI 0、3 重新计算 1/64 mm⁻¹ 动态重叠积分，输出 `audit_dynamic_quadrature.csv`，检查 v2 36 点；依赖及输入与 `scan_motion_v2.py` 相同，本轮运行成功。
- `work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/lines/real_fft_check.py`：实干涉图 FFT 与正频线型比较，输入线型模型，输出 `lines/real_fft_comparison.csv` 和 `real_fft_bins.csv`；环境与复现见同目录 README，专项线程实际执行。
- `work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/audit_plot_v4.py`：输入独立审核复谱，输出 395–405 nm 局部真值/恢复曲线及相位残差图；NumPy、Matplotlib，本轮运行并目检。
- `work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/plot_scans_v2.py`：输入 v2 扫描和 OPD 数组，输出全扫描及两个波包局部图；NumPy、Matplotlib，本轮实际运行并目检。
- `work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/noise/evaluate_noise.py`：输入 v2 扫描与 FFT，以泊松及读噪模拟逐芯复谱和 OPD 扰动；输出 `noise/` 的摘要、含噪复谱及图，种子、依赖与验证见 `noise/复现说明.md`。
- `work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/noise/full_band.py`：输入噪声预算和 v2 频谱，计算包含边缘的全带及分域覆盖表；具体接口与状态见专项复现说明。
- `work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/noise/verify_interpolation.py`：比较 OPD 周期延拓的插值精度，输出 `noise/interpolation_check.json`；具体输入与验证见专项复现说明。
- `work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/noise/initial/evaluate_noise.py`：初版功率换算错误历史档案，保留对照，不用于结论；见专项复现说明。


- work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/fit_gap_v1.py v1。Python 3.12、NumPy、SciPy。输入冻结的 0.01° 五路 Filon 恢复谱、PEC 交叉项、已知样品配置及材料，输出 work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/gap_inverse_01/fit.json 与 fit_arrays.npz。只拟合中心腔长，以 4×/8× 有限扫描作对照，已运行和局部 L2 检查。
- work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/plot_gap_fit_v1.py v1。NumPy、Matplotlib，读取 fit.json 与 fit_arrays.npz，生成 gap_fit.png，已运行并目检。



- work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/fit_seven_v1.py v1。Python 3.12、NumPy、SciPy。输入本算例五路 Filon 相位投影比、独立 PEC 交叉项、已知材料和几何。七参数点频盲搜索后用有限扫描残差精修，保存 JSON、NPZ 与封存 SHA，已运行并做局部数值对照。
- work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/finish_seven_v1.py v1。NumPy、Matplotlib；先校验封存后的 fit.json，再读生成配置评分并绘制拟合图，已运行和目检。
- work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/fit_seven_multistart_v2.py v2。接口 --output。依赖 NumPy、SciPy 与原七参数模型。输入五路全带光谱、采集几何、仪器权重和理想导体参考。输出 64 组初值及拟合结果、腔长初估、有限扫描拟合 JSON、NPZ 与校验值。已运行并完成本算例 L2 数值复核。
- work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/finish_seven_multistart_v2.py v2。接口为输出目录。依赖 NumPy、Matplotlib。校验拟合参数和 64 组记录后读取生成值，生成评分 JSON 和新版图。已运行并目视核图。复现见同目录 REPRODUCE_Multistart_v2.md。
- work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/fit_seven_de_v3.py v3。接口 --output。Python 3.12、NumPy、SciPy。输入五路全带光谱及独立几何、权重和参考。56 个初始候选、差分进化、有界最小二乘、原生网格和有限扫描拟合，输出种群、候选、参数和谱线文件。已运行并完成 L2 数值复核。
- work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/finish_seven_de_v3.py v3。接口为输出目录。依赖 NumPy、Matplotlib。校验拟合及各阶段产物后才读取生成值，计算偏差并绘制收敛与光谱图。已运行并目视检查。复现见同目录 REPRODUCE_DE_v3.md。


- `work/02_analysis_code/michelson_five_roi_fringe_20261130_v1/plot_monochromatic_controls.py` v1 从 `snr_v2/monochromatic_results.csv` 和 `snr_v2/snr_photons.csv` 按波长、对照汇总五芯最小可见度及最大每相位光子数，生成 `work/04_results_and_datasets/michelson_five_roi_fringe_20261130_v1/snr_v2/monochromatic_controls.png`。通过 Python 直接执行，依赖 Matplotlib，命令与环境见同目录 `REPRODUCE.md`。已运行并与报告 16 行核对。


## 2026-11-30 固定样品臂13路 v1

`work/02_analysis_code/michelson_sample_arm_13paths_20261130_v1/`：`trace_13.py` 与 `trace_uv_holdout.py` 为逐路 Optiland 新追迹；`evaluate_13.py`/`evaluate_13_v2.py` 为单色/宽带13×13相干矩阵与倍采样；`verify_13.py` 为有限芯积分、五芯同步与完整条纹；`common_gls.py` 为逐点噪声同步联合拟合。输入输出及命令见目录 `REPRODUCE.md`；本机运行成功，受控模型局部 L2。

## EQ-99X 固定样品臂 13 路（修正核 v4，2026-12-01）

共同依赖 Python、NumPy、SciPy、Optiland 及本地冻结材料和几何；命令、随机种子与文件哈希见对应 `REPRODUCE.md` 和 `corrected_v4/manifest_v4.json`。输出均限本任务 results 的 `corrected_v4/` 或明确注明的 `corrected_v2/` 控制文件。L1 表示已执行；物理近似与 L2/L3 边界见项目两阶段报告。

- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/lct_polar_corrected_v4.py`：修正 B⁻¹ 坐标的有限芯传播核。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/gh5_lct_fast_v4.py`：50 模式、13 路与模式 Gram 积分。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/gh5_refscan_v4.py`：五个镜位逐路径慢变复包络。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/node_eval_v4.py`：已有源场的波长队列及检查点。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/node_driver_v4.py`：源场、射线和 GH5 波长队列。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/ref_driver_v4.py`：参考镜包络队列。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/spectral_holdout_v4.py`：去除快速光程相位后的独立波长留出。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_diagnostic_v4.py`：EQ 频率积分及全长实干涉图。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_diagnostic_snr_v4.py`：共同镜位回波拟合和透过率阈值。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_stage1_workpoints_v4.py`：同源探测窗口及样品和标准镜峰值。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_dc_correct_v4.py`：同窗四次慢背景消除与复标定。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_truth_noise_dc_v4.py`：FFT 频点真值、误差与独立扫描噪声。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/spectral_availability_v4.py`：逐 5 nm 谱元噪声门槛和弱标准镜诊断。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/window_direct_check_v4.py`：指定离格与 FFT 格同窗直接求和。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/window_weakpoints_v4.py`：弱标准镜与最大误差点样品和标准镜复数直接求和。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_offgrid_control_v4.py`：偏移频率积分对照。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_half_step_control_v4.py`：半频率步长的积分对照。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/line_controls_v4.py`：四个代表波长的线型及双线。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/line_controls_extra_v4.py`：六个附加波长的线型及双线。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/line_controls_halfopen_v4.py`：半开端点线型对照。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/export_mono_v4.py`：四波长五芯和逐路径量导出。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/summarize_v4.py`：有效谱、模型差和噪声图表。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/intrinsic_compare_diagnostic_v4.py`：理想 TMM 与有效模式反射对照。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/lct_crop_v4_control.py`：单源模式全幅与裁边控制。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/lct_polar_v4control.py`：有限圆芯积分网格控制。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/lct_ray_wave_control_v4.py`：400 nm 射线和波动中心对应。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/lct_ray_wave_control_200_v4.py`：200 nm 射线和波动中心对应。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/scan_envelope_holdout_v4.py`：未用于镜位插值的扫描包络检查。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/path_basis_control_v4.py`：13 路插值与逐路径传播对照。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/combined_stop_test_v4.py`：孔面至探测面合成传播对照。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_truth_noise_diagnostic_v4.py`：未去直流背景的复谱和噪声历史对照。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/gh5_lct_polar_v4.py`：全路径 GH5 传播核验证。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/na_filter_control_v4.py`：早期 NA 对照；该文件保留旧坐标错误，不可作为验收依据。接口为命令行参数或本地运行脚本；输入为冻结源/几何或本任务检查点，输出为数组、表或日志。版本 v4；是否充分科学验证以报告为准。

### 204 nm 敏感性及图像补充

- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/holdout_standard_204_v4.py`：204 nm 腔口路径独立预测误差；输入为本任务源场、几何或已存检查点，输出到 `corrected_v4`；Python、NumPy、SciPy 或 Matplotlib；已本机执行，适用范围见报告。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_refined_v4.py`：加入 204 nm 的全长干涉图；输入为本任务源场、几何或已存检查点，输出到 `corrected_v4`；Python、NumPy、SciPy 或 Matplotlib；已本机执行，适用范围见报告。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_snr_refined_v4.py`：加点后的共同回波检出阈值；输入为本任务源场、几何或已存检查点，输出到 `corrected_v4`；Python、NumPy、SciPy 或 Matplotlib；已本机执行，适用范围见报告。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_stage1_workpoints_refined_v4.py`：加点后的共同工作点及满阱；输入为本任务源场、几何或已存检查点，输出到 `corrected_v4`；Python、NumPy、SciPy 或 Matplotlib；已本机执行，适用范围见报告。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_dc_refined_v4.py`：加点后的四次背景去除及复谱；输入为本任务源场、几何或已存检查点，输出到 `corrected_v4`；Python、NumPy、SciPy 或 Matplotlib；已本机执行，适用范围见报告。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_truth_noise_refined_v4.py`：加点后真值和逐谱元噪声；输入为本任务源场、几何或已存检查点，输出到 `corrected_v4`；Python、NumPy、SciPy 或 Matplotlib；已本机执行，适用范围见报告。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/spectral_availability_refined_v4.py`：加点后逐波段可用性；输入为本任务源场、几何或已存检查点，输出到 `corrected_v4`；Python、NumPy、SciPy 或 Matplotlib；已本机执行，适用范围见报告。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/summarize_refined_v4.py`：加点后复谱和噪声曲线；输入为本任务源场、几何或已存检查点，输出到 `corrected_v4`；Python、NumPy、SciPy 或 Matplotlib；已本机执行，适用范围见报告。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/intrinsic_compare_refined_v4.py`：加点后有效谱与 TMM 对照；输入为本任务源场、几何或已存检查点，输出到 `corrected_v4`；Python、NumPy、SciPy 或 Matplotlib；已本机执行，适用范围见报告。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/window_weakpoints_refined_v4.py`：加点后弱分母点独立直算；输入为本任务源场、几何或已存检查点，输出到 `corrected_v4`；Python、NumPy、SciPy 或 Matplotlib；已本机执行，适用范围见报告。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/compare_204_refinement_v4.py`：有无 204 nm 全部指标及紫外深谷对照；输入为本任务源场、几何或已存检查点，输出到 `corrected_v4`；Python、NumPy、SciPy 或 Matplotlib；已本机执行，适用范围见报告。
- `work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/plot_architecture_v4.py`：本轮接口示意绘图；输入为本任务源场、几何或已存检查点，输出到 `corrected_v4`；Python、NumPy、SciPy 或 Matplotlib；已本机执行，适用范围见报告。

## 2026-12-01 RF 窗对照（进行中）

输入为本任务隔离目录中的新几何、先前经核对的共同 GH5 复场，以及冻结的材料/中继；依赖 Python、NumPy、SciPy、Optiland。逐文件接口、命令和科学边界见任务 `REPRODUCE.md` 与 `TASK_STATE.md`；后处理脚本仅在所有所需节点完成后执行。

- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/geometry_control.py`：两种窗的共同中心几何与 400nm 一次装调；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/geometry_center_validation.py`：通过腔口中心的两臂同射线位置与角度核对；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/five_roi_geometry.py`：八波长五芯腔口和未装调控制射线；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/audit_lct_new.py`：新样品角逐路径几何及近轴矩阵；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/lct_polar_new.py`：修正核的有限圆芯复场传播；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/path_basis_check.py`：单模式完整路径与六节点路径法对照；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/path_basis_refinement.py`：不同路径基数误差对照；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/path_basis_save_fields.py`：保存单模式全部路径复场和误差；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/singlemode_uv_compare.py`：200nm 单模式局部对照；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/gh5_lct_new.py`：历史六路径快速对照，非正式全带；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/gh5_lct_full13.py`：全路径单镜位中断版本；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/gh5_full13_scan.py`：50 模式全部13路径及五镜位参考复包络；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/driver.py`：早期六路径节点队列；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/driver_full13.py`：早期全路径单镜位队列；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/driver_full13_scan.py`：正式直接路径检查点队列；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/eq_band_new.py`：全长实干涉与频率积分；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/eq_snr_new.py`：各组回波检出初算；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/eq_dc_new.py`：去背景复标准镜标定；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/eq_truth_noise_new.py`：复谱真值及独立扫描噪声；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/common_comparison.py`：同镜位双结构工作点和共同满阱；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/compare_spectra.py`：五芯标准镜和样品谱对照；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/uv_denominator_diagnosis.py`：紫外复重叠与有限窗标准谱对照；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/spectral_holdout_new.py`：去快速相位后的新几何光谱留出；从本任务几何/复场或节点数组读取，输出至本任务数据目录。部分全带脚本尚未执行，不能以存在文件视为完成验证。

- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/path0_holdout.py`：稀疏节点下204nm标准镜对应腔口复交叉留出；依赖 Python、NumPy、SciPy 和已存节点；输入/输出均为本任务隔离目录，本机已执行，适用范围见进度报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/uv_local_interpolation.py`：200/204/209nm约束的206/207nm局部插值；依赖 Python、NumPy、SciPy 和已存节点；输入/输出均为本任务隔离目录，本机已执行，适用范围见进度报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/lct_crop_new.py`：新腔角在512与1024芯面积传播上的单模式对照；依赖 Python、NumPy、SciPy 和已存节点；输入/输出均为本任务隔离目录，本机已执行，适用范围见进度报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/export_nodes.py`：已完成节点的逐芯功率、复交叉和标准镜导出；依赖 Python、NumPy、SciPy 和已存节点；输入/输出均为本任务隔离目录，本机已执行，适用范围见进度报告。

### RF 窗对照全带收尾（2026-12-01）

- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/five_roi_geometry_outerpivot.py`：原内外顶点冻结、只旋外面平行的五芯射线控制；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/geometry_center_validation_outerpivot.py`：上述外顶点控制的中心回光验证；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/path0_holdout.py`：204nm标准镜路径稀疏留出；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/path0_holdout_dense.py`：204nm标准镜路径加密留出；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/path0_holdout_dense2.py`：204nm标准镜路径进一步加密留出；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/uv_dense_interpolation.py`：206/207nm五原生节点插值对照；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/plot_uv_local.py`：局部插值标准镜对照图；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/export_nodes.py`：25原生节点逐芯复交叉和功率导出；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/lct_crop_new.py`：新腔角代表模式512/1024截幅控制；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/postprocess_driver.py`：检查节点后顺序运行双结构全带处理；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/eq_offgrid_new.py`：离格频率直接积分控制；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/eq_halfstep_new.py`：频率步长减半直接积分控制；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/common_noise_bins.py`：共同T下五芯逐5nm谱元噪声统计；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/window_weakpoints_new.py`：标准镜弱分母的同窗复数直算；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/plot_local_fringes.py`：共同窗口40nm步长的完整干涉图；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/plot_monochromatic.py`：原生波长五芯可见度图；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/plot_comparison.py`：双结构完整扫描和复谱图；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/compare_spectra.py`：双结构有效谱和标准镜对照；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。
- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/uv_denominator_diagnosis.py`：零镜位复重叠与有限窗短波谷对照；输入为本任务隔离输出及冻结源/几何，输出为同目录结果；本机已执行或由已执行后处理调用，科学适用范围见报告。

- `work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/common_noise_realization.py`：共同 T 下两结构独立样品/标准镜泊松与读噪实现；输入为已存全长扫描和共同容量条件，输出五芯复谱数组和示意图；本机已执行，单次实现非统计分布。

## 三组 RF 窗复 FFT 盲反演（2026-12-01）

依赖 Python、NumPy、SciPy 与冻结 interfaces.py；输入仅样品/标准镜复 FFT 与对应全扫描强度，输出位于 `work/04_results_and_datasets/michelson_rf_blind_inverse_20261201_v1/`。模型与验证边界见项目报告及复现说明。

- `work/02_analysis_code/michelson_rf_blind_inverse_20261201_v1/prepare_observations.py`：只抽取样品/标准镜复FFT和两臂积分强度构造固定权重、保存输入哈希；通过命令行执行，输出隔离数据/日志；本机已执行，物理有效性限点频/圆盘近似。
- `work/02_analysis_code/michelson_rf_blind_inverse_20261201_v1/forward_model.py`：七参数C79/薄膜TMM、13路圆盘复平均及Jacobian；通过命令行执行，输出隔离数据/日志；本机已执行，物理有效性限点频/圆盘近似。
- `work/02_analysis_code/michelson_rf_blind_inverse_20261201_v1/qualify_forward.py`：独立解析标准谱、有限窗和正负相位控制；通过命令行执行，输出隔离数据/日志；本机已执行，物理有效性限点频/圆盘近似。
- `work/02_analysis_code/michelson_rf_blind_inverse_20261201_v1/synthetic_recovery.py`：非真值初始化的同代理七参数闭合；通过命令行执行，输出隔离数据/日志；本机已执行，物理有效性限点频/圆盘近似。
- `work/02_analysis_code/michelson_rf_blind_inverse_20261201_v1/run_blind.py`：首次日志不完整而中断的历史盲搜索；通过命令行执行，输出隔离数据/日志；本机已执行，物理有效性限点频/圆盘近似。
- `work/02_analysis_code/michelson_rf_blind_inverse_20261201_v1/run_blind_v2.py`：具逐代日志、粗搜索/DE/12局部及全网格封存的正式盲搜索；通过命令行执行，输出隔离数据/日志；本机已执行，物理有效性限点频/圆盘近似。
- `work/02_analysis_code/michelson_rf_blind_inverse_20261201_v1/score_after_seal.py`：全部封存哈希后独立读取几何评分和五芯残差绘图；通过命令行执行，输出隔离数据/日志；本机已执行，物理有效性限点频/圆盘近似。

## 2026-12-02 固定样品臂 ABCD 盲反演（运行中）

统一环境与输入输出、参数及随机种子见 `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/REPRODUCE.md`。源自独立校准的模型及四组盲拟合尚未作最终验证；下面的验证状态仅说明已运行部分。

| 代码路径 | 功能与接口 | 验证状态 |
|---|---|---|
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/anchor_first.py` | 独立锚点模式求和；按波长读取传播核，输出复交叉项 NPZ | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/anchor_first_v2.py` | 独立锚点模式求和；按波长读取传播核，输出复交叉项 NPZ | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/anchor_full13.py` | 独立锚点模式求和；按波长读取传播核，输出复交叉项 NPZ | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/anchor_geometry.py` | 指定波长和独立几何的光线与传播矩阵；输出几何 JSON | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/anchor_geometry_all.py` | 指定波长和独立几何的光线与传播矩阵；输出几何 JSON | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/anchor_modes.py` | 独立锚点模式求和；按波长读取传播核，输出复交叉项 NPZ | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/anchor_modes_v2.py` | 独立锚点模式求和；按波长读取传播核，输出复交叉项 NPZ | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/anchor_second.py` | 独立锚点模式求和；按波长读取传播核，输出复交叉项 NPZ | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/assess_final_holdouts.py` | 本项目批处理或诊断辅助；接口见源文件和复现说明 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/blind_fft_private.py` | 盲样本独立生成、观测导出或评分；接口和隔离见复现说明 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/blind_geometry_private.py` | 指定波长和独立几何的光线与传播矩阵；输出几何 JSON | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/blind_modes_private.py` | 盲样本独立生成、观测导出或评分；接口和隔离见复现说明 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/blind_scan_private.py` | 盲样本独立生成、观测导出或评分；接口和隔离见复现说明 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/chain_first_spectral.py` | 按参数或环境选择节点的本机批处理、日志与断点；配置 JSON 为输入，节点 NPZ 为输出 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/chain_second_spectral.py` | 按参数或环境选择节点的本机批处理、日志与断点；配置 JSON 为输入，节点 NPZ 为输出 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/coupling_second.py` | 读取独立锚点并评价候选复重叠；输入波长与几何，输出五芯复数组 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/coupling_second_v2.py` | 读取独立锚点并评价候选复重叠；输入波长与几何，输出五芯复数组 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/coupling_second_v3.py` | 读取独立锚点并评价候选复重叠；输入波长与几何，输出五芯复数组 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/coupling_surrogate.py` | 读取独立锚点并评价候选复重叠；输入波长与几何，输出五芯复数组 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/coupling_surrogate_v2.py` | 读取独立锚点并评价候选复重叠；输入波长与几何，输出五芯复数组 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/coupling_surrogate_v2_partial.py` | 读取独立锚点并评价候选复重叠；输入波长与几何，输出五芯复数组 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/coupling_surrogate_v2_partial_mixed.py` | 读取独立锚点并评价候选复重叠；输入波长与几何，输出五芯复数组 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/coupling_surrogate_v3.py` | 读取独立锚点并评价候选复重叠；输入波长与几何，输出五芯复数组 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_blind_geometry.py` | 按参数或环境选择节点的本机批处理、日志与断点；配置 JSON 为输入，节点 NPZ 为输出 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_blind_modes.py` | 按参数或环境选择节点的本机批处理、日志与断点；配置 JSON 为输入，节点 NPZ 为输出 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_calibration.py` | 按参数或环境选择节点的本机批处理、日志与断点；配置 JSON 为输入，节点 NPZ 为输出 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_calibration_development_249.py` | 按参数或环境选择节点的本机批处理、日志与断点；配置 JSON 为输入，节点 NPZ 为输出 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_calibration_extra.py` | 按参数或环境选择节点的本机批处理、日志与断点；配置 JSON 为输入，节点 NPZ 为输出 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_calibration_extra_600_tail.py` | 按参数或环境选择节点的本机批处理、日志与断点；配置 JSON 为输入，节点 NPZ 为输出 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_calibration_extra_broad.py` | 按参数或环境选择节点的本机批处理、日志与断点；配置 JSON 为输入，节点 NPZ 为输出 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_calibration_final.py` | 按参数或环境选择节点的本机批处理、日志与断点；配置 JSON 为输入，节点 NPZ 为输出 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_calibration_spectral.py` | 按参数或环境选择节点的本机批处理、日志与断点；配置 JSON 为输入，节点 NPZ 为输出 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_calibration_v2.py` | 按参数或环境选择节点的本机批处理、日志与断点；配置 JSON 为输入，节点 NPZ 为输出 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_second.py` | 按参数或环境选择节点的本机批处理、日志与断点；配置 JSON 为输入，节点 NPZ 为输出 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_second_extra.py` | 按参数或环境选择节点的本机批处理、日志与断点；配置 JSON 为输入，节点 NPZ 为输出 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_second_final.py` | 按参数或环境选择节点的本机批处理、日志与断点；配置 JSON 为输入，节点 NPZ 为输出 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_second_spectral.py` | 按参数或环境选择节点的本机批处理、日志与断点；配置 JSON 为输入，节点 NPZ 为输出 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/export_blind_observation.py` | 盲样本独立生成、观测导出或评分；接口和隔离见复现说明 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/fit_diagnostics.py` | 共享观测目标、四组搜索或结果诊断；输入公共观测，输出封存拟合与残差 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/fit_model.py` | 共享观测目标、四组搜索或结果诊断；输入公共观测，输出封存拟合与残差 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/initialize_blind.py` | 盲样本独立生成、观测导出或评分；接口和隔离见复现说明 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/lct_anchor.py` | 复场传播核；读取同源模式场和几何，返回五芯复场与积分权重 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/lct_anchor_benchmark_v0.py` | 复场传播核；读取同源模式场和几何，返回五芯复场与积分权重 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/lct_anchor_full13.py` | 复场传播核；读取同源模式场和几何，返回五芯复场与积分权重 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/lct_anchor_v2.py` | 复场传播核；读取同源模式场和几何，返回五芯复场与积分权重 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/lct_blind_private.py` | 复场传播核；读取同源模式场和几何，返回五芯复场与积分权重 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/plot_development.py` | 读取本项目诊断 JSON 生成图 | L1/L2 部分通过，最终 L3 待评估 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/qualify_finite_jac.py` | 基准、合成闭合或独立留出检查，输出数值诊断 | L1/L2 部分通过，最终 L3 待评估 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/qualify_fts.py` | 基准、合成闭合或独立留出检查，输出数值诊断 | L1/L2 部分通过，最终 L3 待评估 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/reproduce_a0.py` | 基准、合成闭合或独立留出检查，输出数值诊断 | L1/L2 部分通过，最终 L3 待评估 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/run_abcd.py` | 共享观测目标、四组搜索或结果诊断；输入公共观测，输出封存拟合与残差 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/run_anchor_full13.py` | 本项目批处理或诊断辅助；接口见源文件和复现说明 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/score_after_seal.py` | 本项目批处理或诊断辅助；接口见源文件和复现说明 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/shared_fts.py` | 由独立标准镜 FFT 构造共同有限扫描投影算子 | 运行中或待验证 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/synthetic_closure.py` | 基准、合成闭合或独立留出检查，输出数值诊断 | L1/L2 部分通过，最终 L3 待评估 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/validate_development.py` | 基准、合成闭合或独立留出检查，输出数值诊断 | 运行中或待验证 |

| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/coupling_second_v4.py` | 第二返回绝对复残差径向基代理；输入波长与几何，输出五芯复重叠 | 开发点已对照，最终留出待评估 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/compare_second_models.py` | 比较第二返回插值器，仅使用开发几何 | 已运行等价比较，独立留出未读取 |

| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/chain_blind_observation.py` | 检查完整波长和参考臂后生成观测，按统一预算运行 A/C，禁止读取真值评分 | 队列等待完整输入 |

| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_calibration_development_229.py` | 229 nm 独立开发几何的首返复重叠；输入开发设计，输出节点检查点 | 计算中，未用最终留出 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_second_development_229.py` | 229 nm 开发几何的第二返回复重叠 | 计算中，未用最终留出 |

| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_calibration_development_324_449.py` | 在 324/449 nm 开发几何独立计算首返回波 | 计算中 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_second_development_324_449.py` | 在相同开发几何计算第二返回波 | 计算中 |

| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/development_checks.py` | 独立开发几何的六波长复重叠误差与名义灵敏度加权相位斜率 | 等价检查已运行；最终留出未用 |

| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_development_spectral_geometry.py` | 为第二返开发队列生成 219/299/499 nm 几何 | 运行中 |
| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_second_499_tail.py` | 以独立不重叠分区提前生成 499 nm 第二返回波 | 运行中，原队列稍后跳过输出 |

| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_second_299_tail.py` | 以四个互斥分区提前计算 299 nm 第二返回的后 16 个独立角点 | 运行中，原队列稍后跳过已完成输出 |

| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/public_interface_check.py` | 校验公共独立标准镜 FFT、物理频率轴和固定噪声权重 | 盲样本 1 已验证；其余待检查 |

| `work/02_analysis_code/michelson_abcd_coupling_20261202_v1/driver_second_299_head.py` | 提前分四区计算第二返 299 nm 前 16 个锚点，输入原设计与几何 | 运行中，原队列跳过完成输出 |
| `work/02_analysis_code/sparse_wavelength_phase_shift_20261214_v4/common_baseline_v4.py` | 复用 `_v3` 物理基线并维护 `89` 项只读冻结输入（`_v1`–`_v3` 与 `Optiland_v2`）SHA-256 校验及 8 参边界命中评分；依赖 `numpy` 与冻结 `_v3` | L2 已验证（`89/89` 冻结校验通过） |
| `work/02_analysis_code/sparse_wavelength_phase_shift_20261214_v4/blind_solver_v4.py` | 含二次滞回与对数蠕变的第一性原理 `simulate_pzt_acquisition_v4` 及基于 `ROI 0` 零倾角粗扫+可分离倾角+`8D DE`+`2×2` 消融的盲反演器 `solve_blind_sparse_8p_v4`；依赖 `scipy`/`numpy` | L2 已验证（`0%` 跳纹，`100%` 收敛） |
| `work/02_analysis_code/sparse_wavelength_phase_shift_20261214_v4/m1_blind_cross_regime.py` | 生成并先哈希封存 `30` 组跨 `50/100/500 µm` 非名义盲样本，执行 `60` 次盲反演与 `2×2`+偏置消融；输出 `m1_blind_summary.json` 与 `m1_blind_all_cases.csv` | L2 已验证（封存校验通过） |
| `work/02_analysis_code/sparse_wavelength_phase_shift_20261214_v4/m2_pzt_hysteresis_creep.py` | 在 `100 µm` 10 组非名义样本注入滞回、蠕变及 `±1–2 pm` 波长漂移并插值采购红线；输出 `m2_pzt_hysteresis_creep_summary.json` 与 CSV | L2 已验证（`460` 组完成） |
| `work/02_analysis_code/sparse_wavelength_phase_shift_20261214_v4/m3_optiland_schemeB.py` | 基于 `Optiland 0.6.1` 执行方案 B1（孔隙+角谱衍射+倾角防鬼像）与 B2（`12×/16×/24×` OAP 与熔石英单透镜）追迹及原对偶三维凸包净空审计；输出 `m3_optiland_schemeB_summary.json` 与 CSV | L2 已验证（凸包门禁 `6/6` 通过） |
| `work/02_analysis_code/sparse_wavelength_phase_shift_20261214_v4/generate_figures_and_manifest_v4.py` | 绘制 `4` 幅对比 PNG、复核 `89` 项冻结 SHA-256 与盲封存哈希并生成 `manifest_sha256.json`；依赖 `matplotlib`/`pandas`/`scipy` | L2 已验证（清单 SHA 封存） |


<!-- sparse_wavelength_vis400_k8_20261216_v1 -->
### 多波长相移干涉 可见光八参专项（2026-12-16）

| 文件 | 接口及输入输出 | 依赖 | 版本与验证 |
| --- | --- | --- | --- |
| work/02_analysis_code/sparse_wavelength_vis400_k8_20261216_v1/audit_freeze.py | before/after；冻结目录及历史清单 → SHA-256 与文件集合 | 标准库 | v1，已执行 |
| work/02_analysis_code/sparse_wavelength_vis400_k8_20261216_v1/design.py | 冻结名义点与辐射度 → 波长及 Fisher 数据 | NumPy、SciPy、冻结 _v2–_v4 | v1，已执行 |
| work/02_analysis_code/sparse_wavelength_vis400_k8_20261216_v1/run_cases.py | generate/solve；工况和盲观测 → NPZ、八参解、搜索记录 | NumPy、SciPy、冻结 _v2/_v4 | v1，已执行 |
| work/02_analysis_code/sparse_wavelength_vis400_k8_20261216_v1/m2_checks.py | 封存无 RF 观测和盲解 → 同模复核与 RF/腔可见度 | NumPy、SciPy、冻结 _v3/_v4 | v1，已执行 |
| work/02_analysis_code/sparse_wavelength_vis400_k8_20261216_v1/score_cases.py | 盲解、封存真值和冻结逐例表 → 逐例评分和汇总 | NumPy、冻结 _v4 | v1，已执行 |
| work/02_analysis_code/sparse_wavelength_vis400_k8_20261216_v1/figures.py | 设计与汇总 → 三幅 PNG、完整 CRLB/相关矩阵 CSV | Matplotlib、NumPy | v1，已执行 |
| work/02_analysis_code/sparse_wavelength_vis400_k8_20261216_v1/publish.py | 评分与核验 → 报告、索引、核验后的交付清单 | NumPy、SciPy、标准库 | v1，已执行 |


<!-- verification_b_c24_interactive_web_20261216_v1 -->
### 多波长相移干涉 C24 交互网页（2026-12-16）

| 文件 | 功能、接口及输入输出 | 依赖 | 版本与验证 |
| --- | --- | --- | --- |
| work/02_analysis_code/verification_b_c24_interactive_web_20261216_v1/build_interactive.py | 命令行生成与 --seal；冻结 _v5 数据、标称膜参数及模板 → HTML、输入前后哈希和交付清单 | Python、NumPy、Node.js | v1，L1，完整几何与 177 项输入哈希已核验 |
| work/02_analysis_code/verification_b_c24_interactive_web_20261216_v1/interface.html.in | 页面结构、渲染与交互源稿；生成器注入冻结数据和演示常数 | Tailwind CDN、Three.js r128、OrbitControls r128、标准浏览器 API | v1，经生成文件运行验证 |
| work/02_analysis_code/verification_b_c24_interactive_web_20261216_v1/verification_b_c24_interactive.html | 运行文件；内嵌冻结坐标和控制常数 → 3D 光路、两张实时 Canvas 及固定工程遥测 | 浏览器、WebGL、CDN | v1，直接页面与不透明 iframe 验收通过 |
| work/02_analysis_code/verification_b_c24_interactive_web_20261216_v1/verify_browser.py | 命令行验收；HTML → 直接打开、沙箱嵌入及数值一致性检查结果 | Chromium、Python、NumPy、SciPy、websocket-client | v1，六组视口实测通过 |
