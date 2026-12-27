# Log

- 2026-12-27（405–905 nm 多波长相移干涉 Optiland 0.6.1 三维光机与公差层 `v2` 整改闭环获独立 L2 终审**附条件通过**并归档正式报告：`visnir_405_905_optiland_3d_20261225_v2`，事项 49 / 51 / 53）：针对 `v1`（47 项只读留档，SHA-256 `f217a11c...`）在事项 51 独立审稿暴露的 4 项阻断项，由 `codex仿真工程师` 完成首轮全量实算封存（`136` 项，SHA-256 `ca2e90e1...`）、`agy仿真工程师` 按额度耗尽规则接力完成二阶段生产前取证补遗（`provenance_followup/`，`140` 项，SHA-256 `74238709...`），经主控独立只读复核（`seal_followup.py verify` 于 `2026-12-27T02:22:11Z` 退出 `0`、`writes_blocked=true`、0 缓存、19,760 项冻结输入零差异）并送交 `光学仿真审核专家` 独立只读终审（事项 53）裁决**附条件通过 L2（限本机 CPU、冻结代理模型与列明工况）**。核心结论：(1) 补偿窗沿全局 $-X$ 平移至 $-36.5\ \mathrm{mm}$ 后实体最小净空拓宽至 `2.874 mm`（四主类最小 `2.447 mm`，TO-18 `0.600 mm` 单列），550 nm 中波段对焦将全波段最差物方点列 RMS 压至 `1.13 µm`（$NA=0.0125$）；(2) 4,096 条共同光线修正 898 nm 中心芯色散至 `0.14458 mm/nm`，五芯 FWHM `0.169–0.332 nm`，统一二维像窗 890–898 nm 未过滤二阶比 `13.25%–13.72%`（25% 代理 `20.42%–20.98%`），焦面前 1 mm 分段 LP550（接缝 `-11.288 mm`、两侧包络净空 `11.277 mm`）压至 `1.42e-6–2.26e-6`；200 µm 芯直耦 20 µm 狭缝几何代理仅 `0.1258`；(3) 共同 OAP2 入面下 F1 名义跨度 `0.377 µm`、中档跨线 Q95 `5.83 µm`（优于需 `4.46 mm` 逐线补偿且中档 `18.8 µm` 的 FS），主光路须紧公差 `±5 µm / ±0.001°`；(4) 现行 4L PMMA（口径 II）四试样正负差温双机制红线：严格 `0.5 nm` 单膜为光栅 `0.018–0.038 K` / 激光 `0.018–0.053 K`，综合门槛为光栅 `0.156–0.363 K` / 激光 `0.163–0.438 K`（`5a` 单空气置换 `-0.625/-0.700 K` 重试双预算已并列披露）；(5) 55 键 v2 契约通过单位退化（`<6e-15`）与四起点无噪闭合（`<5e-12 nm`），同时暴露 `4b` 纯 5 芯空间串扰单因子即致膜厚误差 `5.96 nm`（>5 nm），须实测标定后方可进入完整端到端达标率联算；GPU/Colab 迁移等价性待另行验真。**冻结 Wiki 原代快照说明：** 撰写本报告及更新三份共享索引前原代 `wiki/` 已完整封存于 `runtime_environment_lock.json`（更新前 `log.md / sources.md / Analysis_Code_Function_Index.md` SHA-256 依次为 `19e30efe... / c8dd928c... / 9ef547e2...`），本次仅新增正式报告 [VisNIR_405_905_Optiland_3D_Optomechanical_20261227_Report.md](04_Experiments/VisNIR_405_905_Optiland_3D_Optomechanical_20261227_Report.md) 并同步三份索引，`work/` 全部文件零改动。

- 2026-12-25（多波长相移干涉联合压力 10 因素双向消融归因完成并入正式报告：`visnir_tier2_noise_ablation_20261225_v1`，事项 47，**L2 合成模型内审通过，尚未送外部审稿**）：由 `codex仿真工程师` 在全新隔离目录 `work/02_analysis_code/visnir_tier2_noise_ablation_20261225_v1/` 与 `work/04_results_and_datasets/visnir_tier2_noise_ablation_20261225_v1/` 只读复用 `visnir_stage_b_screening_20261223_v2` 同一套 48 真值、校准 CSV 与冻结 Cholesky 散斑因子，完成 2,496 份公开观测与 4,992 套盲拟合（含无先验与 2 nm 先验、十因素正向加压与反向去除、前三项联合及 3 ppm 空气折射率共模/双臂独立拆解；经主控独立复核：`G_anchor` 192 例观测/384 套拟合与 `G_replay` 8 例逆序重放最大差均 `0.0`，上游 5,946 项文件 0 改动，`manifest_sha256.json` 7,640 项复验 0 偏差、自身 SHA-256 `2fa73a27752eebc49d429b14517fc77c4ac3b880f52aae6e7c6d4b8055e0ae0b`，104 组/4,992 行评分独立重算 0 偏差，3 幅 300 dpi 图 0 遮挡）。核心实证（现行 `< 5 nm` 膜厚标准）：(1) 十通道光栅无先验联合跌幅 `−43.8 pp`（`46/48 → 25/48`）主要由人为注入的 1% 散斑（正向 `−20.8 pp`、反向 `+14.6 pp`，膜厚 Q95 `+6.45 nm`）与压电步进误差（`−8.3 pp`）主导，前三项覆盖 `81.0%` 正向跌幅与 `76.2%` 反向恢复，而 3 mm 回光窗温厚对光栅正向影响严格为 `0.0 pp`；(2) 八线激光无先验联合跌幅 `−64.6 pp`（`46/48 → 15/48`）由 3 mm 回光窗温差/厚差（正向 `−35.4 pp`、反向 `+18.8 pp`，单因子击穿 17 例中心腔长、膜厚 Q95 `+8.84 nm`；2 nm 先验下仍居首位 `−22.9 pp`）与散斑（反向 `+18.8 pp`）双重主导，次之为压电步进（`−14.6 pp`）、光学常数与五区对准（各 `−12.5 pp`）；(3) 3 ppm 空气折射率共模改为双臂独立在全部 8 组工况均产生 `0` 例通过状态翻转（由未知第 8 参 $\Delta Z_{\mathrm{arm}}$ 吸收）。主控已亲自将完整 15 项噪声清单、§3.5 双向归因分析与 3 幅主图整合写入正式报告 [VisNIR_Grating_vs_Eight_Laser_Screening_20261223_Report.md](04_Experiments/VisNIR_Grating_vs_Eight_Laser_Screening_20261223_Report.md)。

- 2026-12-23（`wiki/` 历史文档清理与近期仿真报告重构收口，事项 46）：按新版 `AGENTS.md` 与 `wiki/00_Knowledge_Flow/report_guidelines.md` 完成 `wiki/` 全量 Markdown 盘点（清理前 `618` 份 → 新增 `2` 份重构报告 → 经 sasage 逐项确认［事项 46 e290］后逐文件安全删除全部 `29` 项候选，清理后共 **`591`** 份；`work/` 零改动、零重跑、零新增管理流水）。合并 `5` 份长期文档（`wiki/00_Knowledge_Flow/D_输出成果索引.md`、`wiki/01_Projects/Optiland_Paper_Parameters_Step1_20261105/sources.md`、`wiki/01_Projects/Receiver_ROI_Acceleration_20261028.md`、`wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106/REVIEW_REPORT.md`、`wiki/01_Projects/Optiland_Three_Routes_Review_20261114/mother/sources.md`），并重构成两份符合新规范的正式报告：[2026-12-23 正式 L2 筛选报告](04_Experiments/VisNIR_Grating_vs_Eight_Laser_Screening_20261223_Report.md) 与 [2026-12-22 封存筛选及 12-23 降级历史评估](04_Experiments/VisNIR_Grating_vs_Eight_Laser_Screening_20261222_Historical_Assessment.md)。**历史封存清单替代说明：** 获批删除的 `29` 项包含原被 `visnir_stage_b_screening_20261223_v2/manifest_sha256.json`（`5,946` 项）、`visnir_stage_b_screening_20261222_v1/manifest_sha256.json`（`4,079` 项）及 `v2/scientific_frozen_inputs.json` 引用的 `3` 份旧报告（`VisNIR_vs_5aK8_StageB_Screening_20261223_v2.md`、`VisNIR_vs_5aK8_StageB_Screening_20261222_v1.md`、`VisNIR_vs_5aK8_StageB_Screening_20261222_v1_Audit_Errata_20261223.md`）以及无清单绑定的 `VisNIR_vs_5aK8_StageB_Screening_20261223_v2_L2_Acceptance_And_Errata.md`；其全部数值、验收结论与四项勘误均已 100% 并入上述两份新版重构报告，`work/` 下全部原始代码、数据、图件与清单文件保持原样零改动。

- 2026-12-23（多波长相移干涉 阶段 B v2 正式通过独立 L2 终审验收：`visnir_stage_b_screening_20261223_v2`，**通过正式 L2，限冻结模型内 `n=48` 双路线工程筛选，签认末端协方差矩阵尺度舍入补验局部例外**）：由 `codex仿真工程师` 在全新隔离目录 `work/02_analysis_code/visnir_stage_b_screening_20261223_v2/` 与 `work/04_results_and_datasets/visnir_stage_b_screening_20261223_v2/` 逐条闭环条目 43 全部阻断项并从头清洁重跑，经主控全量复核与 `光学仿真审核专家`（条目 45）独立只读终审验收通过（5,946/5,946 项清单零偏差，自身 SHA-256 `9b7bcd30793ca445c28f040060a4b5b7eb04a2399c73ff57a826cc6b453fff73`；6,013 项科学及共享冻结输入与四版历史清单 `942 / 473 / 396 / 4,079` 零增删改；盘上 UTC 时间链 `05:19:58Z → 06:16:58Z` 严格单调，T0 48 例与 B 1,296 例观测/拟合 0 跳过）。核心闭环证据：(1) 淘汰 `eigh` 改用 6 组冻结下三角 Cholesky 因子（`inputs/speckle_4d_factors.npz`）并私库存档全部逐例扰动，`G_replay` 对 T0 4 例与 B 14 例（含旧异常 `4b M2 ID 00/24/38`）逆序/乱序共 36 次重放，6 公开字段字节全一致（最大差 `0.0`）；(2) M3 轨 2 升级实际线性协方差传播与配平，`same8` 24/24 对逐 ROI×通道迹最大相对差 `3.96239e-13`（≤0.5%），异网格 48/48 对五 ROI 平均逆协方差迹最大相对差 `2.66454e-15`（独立传播 `3.10862e-15`，≤1.0%；单 ROI 最大 `2.89637%`），0 轨失配；(3) `truth_commitment_pre_obs.json` 先于观测绑定 11 份最终 `.py` 源码、协议、输入包、种子与前快照；双独立磁盘探针 `fits/isolation_probe_{tier0,stage_b}.json` 各 14 项（12 项拒绝：9 私有/角色路径 + 3 模块导入；2 项公开读放行）且每批 5/5 单字节内存篡改拒收；(4) 原冻结清洁入口 `run_clean.py` 登记为退出码 `1`（44 步成功、末端 1 步于 `4b QTH ID 06` 旧逐元素判据失败，保留原失败日志），事后隔离恢复脚本 `verify_roundoff_recovery.ps1`（写入 `selfcheck_verification.json`、中文报告与 `verification_recovery_invocation.json`，条目 45 仓外独立复验确认退出码 `0`）保留全部冻结源码/数据原字节，按矩阵尺度复核 1,296 例（旧判据触发 12 份 QTH 共 15 个非对角元素最大绝对差 `5.54211e-23`、全量最大绝对差 `6.35275e-22`、矩阵归一差 `6.24709e-16 < 8ε`）；(5) 实算汇总：T0-C2 双路线 `8/8`、T0-C3 几何 `32/32` / 内部联立 `24/24`；M1 `A01` `4b` `46/48` vs `5a` `41/48`（`p_H=0.3594`），M2 `A01` `24/48` vs `20/48`（`p_H=0.5413`；`P2p0` `36/48` vs `31/48`），M3 异网格 `47/48` vs `41/48`、`same8` `23/24` vs `21/24`，M4 筛选工作点 `4b 2 pm` / `5a 1 pm`，M6 `LDLS/Xe/QTH` `46/45/46`（`n=48`，`EQ99X` 引用 M1 评分、`40/10/2` 聚合子帧）。本验收限冻结模型 `n=48` 工程筛选（`0/48` Wilson 上界 `7.4100%`），L3 与硬件定型仍待台架实测。详见重构整合版 [2026-12-23 正式 L2 筛选报告](04_Experiments/VisNIR_Grating_vs_Eight_Laser_Screening_20261223_Report.md)（原 `VisNIR_vs_5aK8_StageB_Screening_20261223_v2.md` 与 `VisNIR_vs_5aK8_StageB_Screening_20261223_v2_L2_Acceptance_And_Errata.md` 已于 2026-12-23 按事项 46 e290 整合替代并逐文件删除）。

- 2026-12-23（多波长相移干涉 阶段 B 降级登记与终审勘误收口：`visnir_stage_b_screening_20261222_v1`，**未通过正式 L2 验收，降级保留为限定模型内 `n=48` 工程筛选参考**）：由 `agy仿真工程师` 按 sasage 特批（携带条目 41 三项补丁）在隔离目录 `work/02_analysis_code/visnir_stage_b_screening_20261222_v1/` 与 `work/04_results_and_datasets/visnir_stage_b_screening_20261222_v1/` 完成 P1–P3 前置补丁与 M1–M6 共 1,296 份观测/盲拟合（1,680 条评分、54 组汇总、5 幅 300 dpi 图件；新清单 `4,079/4,079` 自身 SHA-256 `f1488d8bdb9602566a2d471c66d19178a91e477378bf40241ecae188e158afe4`、历史 `942/473/396` 清单及 `1,929` 项上游科学输入零变更）。`光学仿真审核专家` 独立只读终审（条目 43）核验全部文件指纹与封存评分一致，但**驳回正式 L2 验收**，核心阻断项为：① M3 轨 2 仅配平名义调制电子数，未配平协方差（`same8` 24/24 对迹差 `+142%–+199%`，异网格 48/48 对逆协方差迹差 `-57.1%–-62.4%`）；② `4b` Tier-2（M2）散斑核数值重本征值致 `eigh` 特征基随调用顺序漂移，个别原始观测复算不稳定，且缺中途 40/10/2 与 `LEVELS` 修正前后留痕、共用 `isolation_probe.json` 覆盖了原 T0 探针（原 T0 探针可由 `scores_tier0_summary.json` 复原至 `fa61dac4...`）；③ 前置承诺未绑定最终代码/输入/协议且缺独立见证与 OS 角色读权限，校准表仍由观察端同名义解析函数生成。经 sasage 正式拍板（条目 36 e269），**不再重跑仿真，保留原 4,079 项封存零改动，附完整终审勘误降级登记为限定模型内 `n=48` 工程筛选参考并结项，直接转向台架硬件标定与 L3 实测**。保留筛选数据（主确认轨 1 `A01` 无先验：`M1 Tier-1` `4b_K10` `46/48` vs `5a_K8_margin` `40/48`，`p_H=0.1094`；`M2 Tier-2` `22/48` vs `12/48`，`p_H=0.0828`，均未达 Holm 显著；M3/M4/M5/M6 仅作限定模型工作点与构型参考，撤回原报告 QTH `70:1`、M2 “四膜均缩 3–4 倍”、M3 因果归因及图 1“无重叠”等表述）。详见重构整合版 [2026-12-22 封存筛选及 12-23 降级历史评估](04_Experiments/VisNIR_Grating_vs_Eight_Laser_Screening_20261222_Historical_Assessment.md)（原 `VisNIR_vs_5aK8_StageB_Screening_20261222_v1.md` 与 `VisNIR_vs_5aK8_StageB_Screening_20261222_v1_Audit_Errata_20261223.md` 已于 2026-12-23 按事项 46 e290 整合替代并逐文件删除）。

- 2026-12-22（多波长相移干涉 阶段 A-v2 完成与独立复审登记：`visnir_zero_uv_tier0_v2_20261222`）：由 `codex仿真工程师` 落盘框架与观测、`agy仿真工程师` 接力修复与收尾并经主控及 `光学仿真审核专家`（条目 41）独立只读复审（`396/396` 新清单、`942/942` 与 `473/473` 旧清单及 `1,532` 项科学基线零变更，清单 SHA-256 `30401131ec9a3b6cf8108e60888640318b6628b86a1b5c7746d9eae53b7aab72`）。核心结果：(1) V1 确证 `200–400 vs 200–1100 nm` 样品面 `<1e-4` 门禁下最低统一长通规格为 `405 nm / OD 4`（推荐 `OD 5`，机械旁路 `<3.7e-5`），剔除 `Roithner RLT850-50MGS` 后严格目录区间 `K_max=9`、`5a_K8_margin` 仍合格（最小最坏相邻间距 `17 nm`）；(2) 修复 `calibrated.py` 短窗子区间插值（全 116 例加密差 `2.66e-4 → 3.51e-13`）后，`T0-B` 与 `T0-C2` 校准核双路线 `16/16` 严格闭合（`max_5roi ≤ 1.16e-10 nm`），`T0-C3` 有界不完美校准 `32/32` 几何通过（含零触边 `24/32`，极端近界 ID 01/02 触边），V3 `same8` ID 02 `4/4` 闭合且保留 A-v1 历史归档；(3) 完成运行期 `sys.addaudithook` 6/6 探针与 4/4 单字节篡改拒收并定稿 `protocol_stage_b_frozen.json`（SHA-256 `d1020176...`）。条目 41 裁决条件 1 限模型附条件通过、条件 2 整体待补 3 项精准补丁（405 nm 贯通与 CSV 表格校准核、前置真值承诺、统一轨失配分母与可执行物理输入 JSON）；sasage 已特批将该 3 项补丁直接并入阶段 B（`n=48` 工程筛选档）一次执行，完成后合并送审核专家终审。详见 [阶段 A-v2 报告](04_Experiments/VisNIR_ZeroUV_Tier0_V2_Signoff_20261222.md)。

- 2026-12-21（多波长相移干涉 阶段 A 完成与 20261221_v1 勘误登记：严格零紫外 `≥405/413 nm` 重选 + 4L PMMA 双路线独立原始帧 Tier-0 小门禁）：基于 `光学仿真审核专家` 条目 38 独立审稿与 sasage 拍板的严格零紫外口径（剔除 `375 nm` UVA、零紫外不含 BARC、样品面亚 `400 nm` 功率占比上限 `<1e-4`），由 `codex仿真工程师` 在隔离目录 `work/02_analysis_code/visnir_zero_uv_tier0_remediation_20261221_v1/` 与 `work/04_results_and_datasets/visnir_zero_uv_tier0_remediation_20261221_v1/` 完成 R1–R4 实算并经主控与审核专家独立复核（`473/473` 新清单、`942/942` 旧清单、`123` 科学输入零改动；新清单 SHA-256 `89e6bf80daebfa14c7a93ea9587e61cb1ca277ec4588f7556ade4c29bf61d1ba`）。核心结果：(1) R1 配对反事实确证 `404/703 nm` 带内 PZT 相位混频复差为 `1.661e-4 / 4.574e-4`；(2) R2 按子集专用归一化重选严格零紫外 `5a_K8_margin (413/445/488/515/638/685/808/905 nm)`（分数 `37,659`，加权合束效率 `88.37%`，样品面亚 400 nm 占比 `6.893e-9`）与 `4b_K10`（分数 `814,019`）；(3) R3 独立 Simpson 原始帧 + Gauss-Legendre 拟合下，4 组重选配置 `T0-A/B` 全 `8/8` 闭合（`max_5roi ≤ 2.30e-10 nm`），`same8` 对照 `7/8`（ID 02 落入 `-401.7 nm` 错误条纹支路），`T0-C` 组合未校准失配 `0/48`（`4b` 最坏五区域 `1.28–1.98 nm`，`5a` `6.50–9.71 nm`）。条目 39 独立复审裁决条件 1 附条件通过、条件 2（双路线 Tier-0 整体门禁）未通过，暂缓正式 Tier-1/2 并转入阶段 A-v2 补验。详见 [阶段 A 实验报告与勘误](04_Experiments/VisNIR_ZeroUV_Tier0_Remediation_20261221_v1.md)。

- 2026-12-21（多波长相移干涉 定向 L2 复核完成，Item 35：宽狭缝 Vis-NIR/Pure-NIR 盲反演 + 先验宽度扫描 + 商用 CW 激光网格约束）：在隔离目录 `work/02_analysis_code/visnir_prior_commercial_laser_20261221_v1/` 与 `work/04_results_and_datasets/visnir_prior_commercial_laser_20261221_v1/` 完成 M1–M3 全套 L2 实算并经主控独立复核验收通过（`942/942` 产物指纹 100% 吻合、`118/118` 冻结输入 0 改动、56 组逐例指标独立重算 0 偏差；Gate G1 $2\times$ 谱积分收敛 $\le 3.68\times 10^{-13}$；Gate G2 无 RF 窗 GH-20 全盲闭合 $|\Delta L_0|\le 4.99\times 10^{-9}\ \mathrm{nm}$）。核心发现：(1) 宽狭缝去 RF Etalon 后，无紫外全 Si `Vis-NIR (400–900 nm @ 0.20 nm)` 无先验 `v4_geom_nobhit` 由 `33.3% (8/24)` 跃升至 `83.3% (20/24, +50.0 pp)`、不触边率 100%；`Pure_NIR (700–1650 nm @ 0.50 nm)` 无先验由 `0%` 升至 `58.3%`、0.5 nm 先验由 `8.3%` 升至 `87.5% (+79.2 pp)`，证实无先验上限受长波透明薄层病态（$\kappa_{s,\mathrm{worst}}=11576$）制约；5 层 BARC 避开紫外改用 `BARC_VisNIR_400_900_0p20nm` 无先验 `v4_geom_nobhit` 由 `60.0%` 升至 `90.0% (9/10, 100% 不触边)`；(2) 先验宽度扫描证实 $\sigma_{\mathrm{prior}}\le 5.0\ \mathrm{nm}$ 在 4L/5L 全部 4 配置下均实现 0% 触边并守住亚纳米腔长平台（`4L Opt250 95.8%–100%`、`4L Vis-NIR 87.5%`、`5L BARC Opt250/Vis-NIR 90.0%`），全膜 `<2 nm` 拐点在 $\sigma_{\mathrm{prior}}\le 2.0\ \mathrm{nm}$；(3) 真实商用 CW 激光库（$\ge 15\ \mathrm{nm}$ 间距、级联二向色镜均效 `85.3%–89.2%`）6 配方 Minimax 选波均命中穷举全局最优，其中分区线宽 `C2_K8_zoned`（`266/355/375` @ 0.05 nm + `405/450/488/532/638` @ 0.20 nm）在无先验/`2 nm`/`0.5 nm` 下全达 `24/24 (100%)`，零紫外全 Si 二极管 `C1_K8`（`375–905 nm` @ 0.20 nm）无先验 `87.5%`、`2 nm` 先验 `95.8%`、`0.5 nm` 先验 `100%`。详见 [实验报告](04_Experiments/VisNIR_WideSlit_PriorSweep_CommercialLaser_20261221_v1.md)。**【条目 38/39 独立审稿与阶段 A 勘误（2026-12-22 登记，保留原 942 项封存不变，详勘见 [阶段 A 报告 §7](04_Experiments/VisNIR_ZeroUV_Tier0_Remediation_20261221_v1.md)）】：① 原 `5L BARC Vis-NIR` 在 `0.5 nm` 先验下主门禁为 `8/10`（`1/2/3/5 nm` 为 `9/10`），单组零触边 Wilson 95% 下限为 `86.2%`（4L）与 `72.25%`（5L），不宣称“根除”；② 原 `C1` 含 `375 nm` 属 WHO 定义的 UVA（仅剔除 `266/355 nm` 深紫外 DPSS），原 `4b` `400 nm` 中心含未标定亚 400 nm 谱翼；③ `Pure-NIR` `58.3%` 为当前协议实测通过率而非理论上限，原 `BARC` 宽窄对照同时变动波段/选波/线宽/权重，非单因子紫外吸收归因；④ 原 G1 `GH-20` 相对精细波长积分在 `375 nm` 最坏差 `4.42e-10`，原 M3 穷举全局最优仅限固定池权重（按子集专用归一化重算将改变 5/8 最优解）；⑤ 284/284 次 DE 均用尽预算（`de_success=False`），选定 TRF 终态为 2/3/4；无先验 `Vis-NIR`/`C1_K8`/`C2_K8_zoned` 五区域 `<1 nm` 均为 `0/24`（中心门禁不可外推全口径亚纳米）。**

- 2026-12-16（多波长相移干涉 并行 A 线完成：PMMA 30 nm 新基准更新 + 任务 1 跨膜厚 10 波长依赖 + 任务 3 近红外/跨波段可行性）：在隔离目录 `work/02_analysis_code/pmma_wavelength_transfer_and_nir_20261216_v1/` 与 `work/04_results_and_datasets/pmma_wavelength_transfer_and_nir_20261216_v1/` 完成 M0、A1、A2、B 与 RF 窗 Etalon 积分全部 L2 数值验算与主控独立复核（`980/980` 产物指纹 100% 吻合、`27,283` 项冻结输入 `added=0/removed=0/modified=0`）。`Material_References.md` 已更新为 PMMA 30 nm（Sultanova 2009 Sellmeier）新基准并保留 HSQ 历史记录。任务 1 证实固定 10 波长对膜厚配方强敏感（6 配方 12 套 K10 最大精确 Jaccard `0.429`，跨配方条件数最坏劣化 `5.12×/7.10×`，PMMA CRLB 劣化 `13.03×`）；按冻结 `_v4` 标准几何口径（$|\Delta L_0|<1\ \mathrm{nm},\ \max|\Delta\beta|<0.002^\circ$）独立重算显示 6 配方鲁棒 `A2_worst_E` 在 24 组跨工况下无先验 `A01` 四膜 `<1/1.5/2 nm` 达 `3/9/14`（名义 D 为 `1/8/13`）、加 0.5 nm 先验 `A11` 四膜 `<1 nm` 达 `24/24`（`v4_geom=22/24`）。任务 3 在文献约束口径 II 下正式淘汰纯近红外 `Pure_NIR (700–1650 nm)`（$\kappa=2337\text{–}2711$，`A01` `v4_geom=0/24`、中位 $|\Delta L_0|=9.81\text{–}10.41\ \mathrm{nm}$、中位最大膜厚误差 `18.35–18.86 nm`，且 1650 nm 处 0.05 nm 线宽 RF 窗泄漏高达 `0.1262`）；`Opt250 (250–600 nm)` 保持综合最优（`A01` `v4_geom=21–22/24`、`A11` `j_v4_1=23/24`），`Hybrid_UV_NIR` 未在盲评超越 `Opt250`。详见 [实验报告](04_Experiments/PMMA_Wavelength_Transfer_And_NIR_Feasibility_20261216_v1.md)。

- 2026-12-16（多波长相移干涉 专项完成：PMMA+BARC 5 层膜 9 参数对比版 L2 数值验证）：在隔离目录 `work/02_analysis_code/pmma_barc_9p_compare_20261216_v1/` 与 `work/04_results_and_datasets/pmma_barc_9p_compare_20261216_v1/` 完成 `PMMA 30 / BARC 50 / PSS 10 / SOC 40 / TiO2 40 nm / Cu`（5 振子正阻尼 K-K Lorentz BARC，9 参联合反演）与 4 层 PMMA 8 参配对对照（M1–M4，264 份观测、464 条评分），经主控独立复核验收通过（`574/574` 产物指纹 100% 吻合、`115/115` 冻结输入 0 改动）。50 nm BARC 在 250–400 nm 双程内禀功率仅保留 `23.6%–50.8%`，下层 `PSS/SOC/TiO2` 紫外偏导范数下降约 41%；必须按五层膜重优选波（沿用四膜 E10 会使条件数从 `349.3` 恶化至 `2249.9`）。按冻结 `_v4` 标准几何口径独立重算：M3 名义与 M4 10 组跨工况盲评下五膜中心几何保持稳健（`A01` `v4_geom=20/20`、`9/10`；`A11` `20/20`、`10/10`），但无先验全五膜 `<1 nm` 为 `0/20`、`0/10`（PSS 最大 `4.89 nm`、2/10 触边），加 `0.5 nm` 工艺先验 `A11` 后 `j_v4_1nm` 达 `20/20 (100%)` 与 `9/10 (90%)`（报告正文五 ROI 局部 `<1 nm` 均受 D1 对准主导为 `0/20`、`0/10`）。已将 BARC 5 振子参考模型并入 `Material_References.md` 第 8 节，详见 [实验报告](04_Experiments/PMMA_BARC_9Param_Comparison_20261216_v1.md)。

- 2026-12-16（多波长相移干涉 并行 B 线完成：任务 4 SLD+光谱仪+PZT 相移 & 任务 5 多路单波长窄带源合束设计验证）：在隔离目录 `work/02_analysis_code/multiwavelength_source_arch_20261216_v1/` 与 `work/04_results_and_datasets/multiwavelength_source_arch_20261216_v1/` 完成 PMMA 新基准下模块 A1–A3 与 B1–B2 全部 L2 验算与主控独立复核（`35/35` 产物指纹 100% 吻合、`159/159` 冻结输入 0 改动）。证实宽带 `EQ-99X + 0.05–0.10 nm` 五路光谱仪 + 公共 8 步 PZT（路线 `4b`）彻底消除 FTS Fellgett 惩罚，2 s 内实现 10× 提速与 5.8× 最弱通道 SNR（需满足 ±1 pm 波长标定、≤15–20 pm/px 亚像素插值与高满阱/多子帧防饱和）；淘汰纯商用 SLD `4a`（缺 <380 nm 且长波 0.05 nm 狭缝复活 57%–82% RF Etalon）。多路窄带合束须展宽线宽至 0.05–0.10 nm 并配等间距 `Opt250_Spaced15nm_K10`（二向色镜最低效率 47.8%→92.5%）+ 分时与 C24 自由空间 PD（模式 `5a`）。详见 [实验报告](04_Experiments/MultiWavelength_SLD_Spectrometer_vs_Combiner_20261216_v1.md)。

- 2026-12-15（双臂 v5 补算）多波长相移干涉 Opt250 双臂 v5 补充复核。改折返立方体 24 倍通过名义外包络及单管净空检查，16 倍单管干涉。平板旋转不变性反例最大 64.73 µm。600 nm 收紧 P95 下 24 倍最差接收 84.221%，邻道最大 0.258%。保留初版失败，整机未通过全部门禁。 见 [复核报告](04_Experiments/Sparse_Wavelength_TwoArm_Optiland_Opt250_20261215_v5.md) 和 `work/04_results_and_datasets/sparse_wavelength_twoarm_optiland_20261215_v5/manifest_sha256.json`。

- 2026-12-15（多波长相移干涉 v5）多波长相移干涉 Opt250 双臂 v5。初始平板与立方体装配均未通过。改折返立方体 B2 24 倍在 20k 条件面源下最低联合接收率 96.73%，实体最小净空 0.980 mm。原布局完成 20k 与 60k 对照、100 组装配抽样、热漂局部反演及衍射和显式鬼像分支检查。整机未达全部 L2 门禁，未做 L3。 见 [实验报告](04_Experiments/Sparse_Wavelength_TwoArm_Optiland_Opt250_20261215_v5.md)、`work/02_analysis_code/sparse_wavelength_twoarm_optiland_20261215_v5/REPRODUCE.md`、`work/04_results_and_datasets/sparse_wavelength_twoarm_optiland_20261215_v5/manifest_sha256.json`。

- 2026-12-15（多波长相移干涉 `_v1–_v4` 与外置五路 FTS `_v2` 全工况误差矩阵优化模板 Excel 导出）：在隔离目录 `work/02_analysis_code/sparse_wavelength_error_matrix_export_20261215_v1/` 与 `work/04_results_and_datasets/sparse_wavelength_error_matrix_export_20261215_v1/` 完成多 Sheet 误差矩阵工作簿 `VerificationB_and_FTS_Noise_Error_Matrix_20261215_v1.xlsx`（SHA-256 `3fb5dc99d1a8e37b005d727ca22b142fb7bab9c6f78df952ba69c891085d133d`）的程序化生成与回读校验。工作簿共含 `7` 个 Sheet（`00_总对比汇总` `76×18`、`01_外置FTS_v2误差矩阵` `108×27`、`02_验证B_v1_7参理想零位` `98×31`、`03_验证B_v2_8参全耦合` `100×22`、`04_验证B_v3_硬件光源与容差` `186×22`、`05_验证B_v4_跨工况盲评与PZT` `146×22`、`06_口径说明与数据溯源` `56×4`），全面升级为绝对误差中位数 + $Q_{95}$、四膜层逐例 $\mathrm{MAE}$ 中位数、双轴倾角 $\max(\lvert\Delta\beta_x\rvert, \lvert\Delta\beta_y\rvert)$、第 8 参 $\lvert\Delta(\Delta Z_{\mathrm{arm}})\rvert$、跳纹率（$\lvert\Delta L_0\rvert > 100\ \mathrm{nm}$）、触边率（$\le 0.05\ \mathrm{nm}$）及“仅几何达标 vs 严苛七参 + Wilson $95\%$ CI”双口径验收视图（外置 FTS `_v2` 同步按 2026-12-09 严苛限值重算）。自动化回读核验确认零 `NaN`/`Inf`/Excel 错误、`2,010` 项关键统计量与原始 summary JSON 最大绝对差 $9.095\times 10^{-13} < 10^{-9}$、`30` 项只读冻结输入运行前后 SHA-256 完全一致（`frozen_input_hashes.json` `976aaedb45b0597e03d40c7c3d667d63c6098bb5df92c753ed788ed285182342`），产物与脚本已封存至 `manifest_sha256.json`（SHA-256 `b73c7afb069d71d3a63fd00a6fdf505a3a9c81b72762342adb27f5b67992d93c`），并同步登记 `sources.md` 与 `Analysis_Code_Function_Index.md`；数据工程汇总校验为 L1/L2，底层物理结论保持原仿真 L2 数值验证边界。

- 2026-12-11（多波长相移干涉 `_v3` 完成：`0.05 nm` 黄金线宽离散光源硬件可行性与波长/线型容差全耦合 L2 数值核算）：在隔离目录 `work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v3/` 与 `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/` 完成 `V3-M1`–`V3-M4` 硬件核算与审稿补强门禁验证（`60` 项只读冻结输入含 `_v1`/`_v2` 前后 SHA-256 完全一致，`8` 项代码与 `17` 项输出产物封存至 `manifest_sha256.json`，清单 SHA-256 `63a71c4e0aae62e067574b05f6bcb42a7228c17a00d77e2c46e152ce1dafbe10`）。`V3-M1`：`8` 参 Jacobian 步长减半最大列相对差 $\le 3.325\times 10^{-8}$；路线 H1（`EQ-99X + 0.05 nm` 单色仪）全段由读出噪声主导（$\eta=1.0$ 均值占比 `81.7%–88.2%`，`200 nm` 达 `98.3%`），在 $\eta=0.15, T=20\ \mathrm{s}$ 与 $\eta=0.30, T=5\ \mathrm{s}$ 下 `FullUV_Eopt_K10` 仍维持 `100%` 几何达标（Wilson $[83.9\%, 100.0\%]$）与 `65%` `C4` 严苛通过率（`0%` 跳纹、`100%` 收敛）；`C3_floor001` 对照将 `C4` 收益拆解为 `0.01` 底噪重加权（`0% \to 20%`）与外部先验（`+45%`），并同步报告 `FTS` 口径分歧拒收通过率（`Opt250` `30%–35%`、`NUV300` `40%–60%`）。`V3-M2`：`2×` 光谱积分网格加密最大差 `7.315e-7`（`< 1e-6`）；全局波长偏移红线 $\lvert\Delta L_0\rvert \le 0.1 / 0.5\ \mathrm{nm}$ 为 `0.41 / 2.11 pm`（`FullUV`）与 `0.40 / 1.97 pm`（`Opt250`），随机通道偏移 $\le 0.5\ \mathrm{nm}$ 为 `1.22 / 3.22 pm RMS`；线宽误差 `±10%` 即致 `2.07–2.46 nm` 膜厚差（严苛 `< 0.5 nm` 要求 $\le 2\%$ 线宽定标）；揭示 `0.05 nm` 下单色仪 `Triangular` 狭缝（$\mathrm{sinc}^2$ 尾翼 $V_{\mathrm{RF}} = 4.25\times 10^{-4}$–$3.87\times 10^{-2}$）、平顶 `SuperGaussian_n4`（`597 nm` `9.70%`）与 `Lorentzian`（`2.03%`）引发高阶 `3 mm` RF 窗 Etalon 泄漏，适配对应真实包络（含 $\pm 25\ \mathrm{FWHM}$ 阻带窗 `Lorentzian_win25`）后 `Opt250` 全恢复严苛通过。`V3-M3`：H2 `1 s` 快测下未监测 `RIN 3.0%` 使 `FullUV` 几何率跌至 `60%`、`Opt250` 严苛率跌至 `20%`，启用 `16-bit` 同步监测后全恢复至 `95%–100%` 几何 / `60%–65%` 严苛；现有 `Ø200 µm, NA=0.0125` 多模光纤原始散斑 `7.20%–21.50%`（$M_1$），`3.0%` 散斑即令 `FullUV` 几何率跌至 `80%`，证明 H2 须采用方案 B（`OAP5` 焦面自由空间直耦 `5` 管 `UV-Si PD` 或主动扰模）。`V3-M4`：汇总 H1/H2/H3 `7` 条路线决策矩阵（含 `NUV300` `40` 组 8 参基准，均 `0%` 跳纹）。已交付正式报告 `wiki/04_Experiments/Sparse_Wavelength_Hardware_Feasibility_20261211_v3.md`（SHA-256 `a92bfd248f2abc6d5e42af4bcb6d7fe751dab2acfd0055d2df1f788379cb6ba0`），并同步 `sources.md` 与 `Analysis_Code_Function_Index.md`；当前属 **L2 数值验证**。

- 2026-12-11（多波长相移干涉 `_v2` 完成：未知参考臂零位 8 参数与 `0.05 nm` 有限线宽 RF 窗全耦合 L2 数值压力测试）：在隔离目录 `work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v2/` 与 `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2/` 完成 `V2-M1`–`V2-M4` 全耦合验证（`35` 项只读冻结输入含 `_v1` 依赖与产物前后 SHA-256 完全一致，`8` 项代码与 `13` 项输出产物封存至 `manifest_sha256.json`，清单 SHA-256 `a2868b7edafed6fc40bf520ef7c8402de04433bd2516bd90af031c82fceea412`）。`V2-M1`：8 参数中心差分 Jacobian 步长减半最大列相对差 $\le 3.397\times 10^{-8} < 10^{-6}$，`_v1` 四配置升级为 8 参数后条件数仅上升 $1.27\times\text{–}1.30\times$、$1\sigma_{L_0}$ 仅退化 $1.13\times\text{–}1.31\times$；重选配置 `FullUV_8P_Eopt_K15` 兼顾 `201 nm` 与 `595–597 nm`（$\kappa_{s,8}=235.22$），带宽严格对齐 `0.05 nm` 后 `filtered_eq99x`（$20\ \mathrm{s}$）`Opt250-Dopt-K10` $1\sigma_{L_0}=0.003415\ \mathrm{nm}$。`V2-M2`：无 RF 上表面光谱积分与 `ComplexCavityModel8P` 闭合验证自洽（$\Delta\lambda=0$ 差 $\le 6.68\times 10^{-16}$，$0.05\ \mathrm{nm}$ 残余色散 $\le 6.68\times 10^{-4}$），`B3` 共空气正负号自洽，8 参零噪声全盲闭合 $\lvert\Delta L_0\rvert \le 2.84\times 10^{-11}\ \mathrm{nm}$；$\Delta Z_{\mathrm{arm}}$ 消融证实 7 参硬拟合在 $\pm 2\ \mathrm{nm}$ 即超限（$1.651\text{–}1.712\ \mathrm{nm}$）、$\ge 500\ \mathrm{nm}$ 跳纹，而 8 参联合盲解在 $0$ 至 $\pm 5\ \mu\mathrm{m}$ 全域保持 $0\%$ 跳纹与 `100%` 严苛通过（$C_0$ 含 `3 mm` RF 窗及随机 $\Delta T$ 误差 $\le 0.0387\ \mathrm{nm}$）。`V2-M3`：`480` 组 `C1–C4`（$n=20$ 种子，随机 $\Delta Z_{\mathrm{arm}} \in [-5,5]\ \mu\mathrm{m}$ 与 $\Delta T \in [-0.5,0.5]\ \mathrm{K}$）全程 `0%` 跳纹、`0%` 触边；`C1_E1_1s` 与 `0.05 nm` `C1_E1_filt20s` 严苛通过率均达 `100%`（Wilson $[83.9\%, 100.0\%]$）；常规 `stdPZT` 下 `C4_S4_prior_stdPZT` 严苛通过率回落至 $60\%$（$[38.7\%, 78.1\%]$），切换闭环 `closedPZT` 后 `FullUV_Eopt_K10` 恢复至 $65\%$（$[43.3\%, 81.9\%]$，无先验 `C3` 几何达标率 $100\%$、`FullUV_8P_Eopt_K15` `C4` 几何 $100\%$）。`V2-M4`：经 `24` 组 LHS 原始+去直流中心化轮廓极小化粗搜升级后，$50/100/500\ \mu\mathrm{m}$ 全部 `66` 项 8 参全耦合任务均实现 `0%` 跳纹与 `100%` 几何达标。已交付正式报告 `wiki/04_Experiments/Sparse_Wavelength_PhaseShift_8Param_Coupled_20261211_v2.md`（SHA-256 `ee0178190327eff5876cef51f3345b1eb36053918f45e2b81dc7ea985e8bd0c5`），并同步 `sources.md` 与 `Analysis_Code_Function_Index.md`；当前属 **L2 数值验证**。

- 2026-12-11（多波长相移干涉 完成：最优稀疏离散波段 + 四步压电相移含失配非线性盲反演 L2 数值预研）：在隔离目录 `work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v1/` 与 `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v1/` 完成多波长相移干涉 全部 `M1`–`M4` 模块预研（`24` 项只读冻结输入前后 SHA-256 完全一致，`7` 项代码与 `14` 项输出产物封存至 `manifest_sha256.json`，清单 SHA-256 `b33930e24645847c1f4dbc5ee1b9bc3c233715fb94c445877d9058de01ae2f96`）。`M1`：`401` 候选通道 `7` 参数 Jacobian 步长减半最大列相对差 $3.397\times 10^{-8} < 10^{-6}$，`0°` 平行 RF 窗在 `206–207 nm` 无深谷奇异性；在 `Diel_5050` 同总功率与 `20 s / 1 s` 下，`Opt250-Dopt-K10` 线性腔长 $1\sigma_{\mathrm{CRLB},L} = 0.000014 / 0.000055\ \mathrm{nm}$（`0.3 nm` 原灯滤光 `20 s` 为 $0.000599\ \mathrm{nm}$），较 $53{,}334$ 点 FTS 提升 $17\times\text{–}750\times$。`M2`：高分辨率光谱相干积分与含群折射率解析可见度交叉核验最大绝对差 $7.397\times 10^{-10} < 10^{-6}$；证明 `0°` 平行 `3 mm` RF 窗下窄线宽激光（$10^{-4}\ \mathrm{nm}$）在 $\Delta T\le 0.5\ \mathrm{K}$ 时产生 $-1.044$ 至 $-2.229\ \mathrm{nm}$ 腔长漂移与 $9.957\ \mathrm{nm}$ 膜厚崩塌，必须采用 $\Delta\lambda_{\mathrm{FWHM}}\approx 0.05\text{–}0.10\ \mathrm{nm}$ 中等相干长度源并计入前向相干包络（温漂误差降至 $0.0011\text{–}0.0080\ \mathrm{nm}$、严苛七参全通过）。`M3`：四步与共用八步 GLS 零噪声解调闭合 $\le 6.28\times 10^{-16}$，$\pm 10\ \mu\mathrm{m}$ 与 $\pm 50\ \mu\mathrm{m}$ 宽窗盲反演误差 $0.00\ \mathrm{nm}$；`480` 组 S1–S4 非线性盲反演全程 `0%` 跳纹，`FullUV-Eopt-K10` 在 `S3` 下腔长中位误差 $0.002\text{–}0.031\ \mathrm{nm}$、`PSS` 触边 `0%`，`S4` 加 $\sigma_d=0.5\ \mathrm{nm}$ 先验后严苛七参通过率达 $70\%$（旧限值 $100\%$）。`M4`：$50/100/500\ \mu\mathrm{m}$ 多腔长全程 `0%` 跳纹，证明 $500\ \mu\mathrm{m}$ 量程需保持 $\Delta\lambda_{\mathrm{FWHM}}\le 0.05\ \mathrm{nm}$。已交付正式报告 `wiki/04_Experiments/Sparse_Wavelength_PhaseShift_Feasibility_20261211_v1.md`（SHA-256 `248cf0ebfa523d4f744a3f6b91441d1c873e3de9643723f23b05d951946a2ca0`），并同步 `sources.md` 与 `Analysis_Code_Function_Index.md`；当前属 **L2 数值验证**。

- 2026-12-09（第二阶段 `_20261208_v2` 诊断图按仅 OLS 与分档位拆分重绘）：按用户要求新建 `work/02_analysis_code/external_fts_stage2_mc_20261208_v2/plot_figures_ols_by_tier.py` 与 `REPRODUCE_ols_by_tier.md`，基于只读 `stage2_summary.json` 在 `work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2/figures/ols_by_tier/` 生成 `7` 幅仅含 `OLS`（`OLS median` 与 `OLS q95`）且按 `tier` 彻底拆分的诊断图（`MC-1` 拆为 `tier 1`/`tier 2`，`MC-2` 拆为 `tier 0`/`tier 1`/`tier 2`，`MC-3` 与 `MC-4` 为各自独立 `tier 1` 图）；原始封存 `4` 幅图与 `stage2_score_and_report.py` 均未修改，L1 执行与图像核验通过，并同步 `Analysis_Code_Function_Index.md` 与 `sources.md`。

- 2026-12-09（第二阶段 `_v2` 报告联合通过率按严苛工程限值重划定）：按用户批注基于已封存 `work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2/stage2_all_cases.csv` 重算联合通过率并更新 `wiki/01_Projects/External_FTS_FullChain_Noise_Plan_20261203/第二阶段非线性盲反演报告_v2.md`（更新后 SHA-256 `71669f386418a72e92c0e760bc7d3f6787b169cd26c9ee9b2707a36d4b76e189`）：将七参数验收限值由 `[100 nm, 0.002°, 0.002°, 1 nm, 1 nm, 1 nm, 1 nm]` 收紧为腔长 $< 1\ \mathrm{nm}$、四层膜厚均 $< 0.5\ \mathrm{nm}$、倾角 $< 0.002^\circ$（七参数分歧判据同步按新限值缩放）。重算后，`MC-1` 中 `C1` 第 2 档（$15\ \mathrm{ppm}$，$1.500\ \mathrm{nm}$）由 $100\%$ 降至 $0\%$、`C5_B1b_E2` 第 1 档由 $60\%/60\%$ 降至 $0\%/0\%$（`OLS` 单解自身达标 $60\%$）；`MC-4` 中 `real_proj` 在 $\pm 0.5$ 与 $\pm 2\ \mathrm{nm}$ 保持 $100\%$、$\pm 5\ \mathrm{nm}$ 降至 $0\%$，`phase_corr_cal` 在 $\pm 30\ \mathrm{nm}$ 由 $50\%\text{–}60\%$ 降至 $10\%\text{–}40\%$；`MC-2` 与 `MC-3` 保持 $0\%$。`work/` 下已封存文件与原始清单保持零改动。

- 2026-12-09（第一阶段帕累托误差预算图竖版与简化标签重绘）：按用户要求新建 `work/02_analysis_code/external_fts_noise_budget_20261203_v1/plot_pareto_vertical.py` 与 `REPRODUCE_pareto_vertical.md`，基于只读 `stage1_bias_sweep.csv`、`stage1_random_ranking.csv` 与 `stage1_detector_grid.csv` 生成 `2×1` 竖版对数柱状图 `work/04_results_and_datasets/external_fts_noise_budget_20261203_v1/figures/pareto_error_budget_vertical.png`（SHA-256 `ec2424d184d93ec834ff3ac041b1e23b7c140f50ff54ef5fcc7343c33c44cab6`），将各柱标签精简为短编号（去除说明后缀）并添加图例；原始 `generate_stage1_report.py` 与 `pareto_error_budget.png` 均未改动，L1 执行与图像核验通过，并同步 `Analysis_Code_Function_Index.md` 与 `sources.md`。

- 2026-12-09（光路 `_v2` 报告主光线倾角口径澄清与 `OAP4` 出口准直度补充）：按用户批注修订 `wiki/01_Projects/External_FTS_HighThroughput_Design_20261204/高通量外置FTS光路设计验证报告_v2.md`（更新后 SHA-256 `a2c77d9493dc952b4f10a38e5267bd4617fd3ca78436a6c5c77d3de2f976287d`），将第 3.1 节表格倾角明确为“样品空气腔照明主光线倾角（远心度，$\mathrm{mrad}$）”并加注与返回准直段的区分说明；在第 3.2 节补充基于冻结 `_v2` Optiland `0.6.1` 追迹器只读复算的 `OAP4` 出口准直段单点发散角与离轴四芯主光线倾角（`1.639–1.642 mrad`、全圆斑最大 `2.306 mrad`，远低于 $200\ \mathrm{nm}$ Jacquinot 限 $5.00\ \mathrm{mrad}$），并交叉链接专题方法页 `wiki/03_Methods/FTS_Collimation_Jacquinot_Limit_20261208.md`；`work/` 全部目录零改动。

- 2026-12-09（第二批完成：外置五路 FTS `_20261208_v2` 接入 `_v3` 谱域契约并完成第二阶段含噪闭环重算）：在隔离目录 `work/02_analysis_code/external_fts_stage2_mc_20261208_v2/` 与 `work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2/` 完成全部重算与盲评封存（`25,728` 项冻结文件前后 SHA-256 完全一致，`318` 项检查点与审计哈希封存通过）。主要结果：基于空机 `_v3` 单位 PEC 相位斜率推得逐芯有效波数标定后，`zero` 零噪声闭合腔长绝对误差达 $0.00003742 / 0.00002529\ \mathrm{nm}$（OLS / WLS）；全量 `310` 正式工况（`510` 次拟合、`1,020` 次求解，含 `HybridPointModel` 加速与终值精确复核，最大混合/精确差 $2.798\times 10^{-6}$）中 `1,009/1,020` 收敛；`MC-2` 验证 `C4a/C4b` $0\%$ vs $1\%$ 热漂中位误差相近（`WLS` $10.134$ vs $10.567\ \mathrm{nm}$）而 $100\%$ 差分触发 $100\%$ 跳纹，但各复合组 `PSS` 触边率仍为 $100\%$、七参数联合通过率 $0\%$；`MC-3` 在独立物理监测通道（相对灰度 RMS 中位数 $0.0015712$）下 `WLS` 中位腔长误差降至 $7.666\ \mathrm{nm}$（跳纹 $20\%$）；`MC-4` 正负双向 $10$ 种子显示 `real_proj` 在 $\lvert\Delta\delta_{\mathrm{ZPD}}\rvert\le 2\ \mathrm{nm}$ 联合通过率 $100\%$（Wilson 下界 $0.722$），`phase_corr_cal` 在 $\pm 30\ \mathrm{nm}$ 保持 $0\%$ 触边与 $0.129\text{–}0.191\ \mathrm{nm}$ 中位精度；`finite_audit` 全部 `12/12` 组 $8\times 8$ 有限窗口同条件重拟合收敛且最大腔长差 $0.00939\ \mathrm{nm}$。已交付正式报告 `wiki/01_Projects/External_FTS_FullChain_Noise_Plan_20261203/第二阶段非线性盲反演报告_v2.md`（SHA-256 `b08cbad1ebc7993dc0133757d66f58100913fe9d89e46197463127f72008d0a1`），在 `_v1` 报告文首补充非破坏性更新提示并同步 `Analysis_Code_Function_Index.md` 与 `sources.md`；当前仍属 **L2 数值验证**，现正式转交 `光学仿真审核专家`（`item:7`）开展独立复审。

- 2026-12-08（FTS 准直判据与 OAP4 出口准直度方法页沉淀）：新增方法文档 `wiki/03_Methods/FTS_Collimation_Jacquinot_Limit_20261208.md`（SHA-256 `dc78d6dcf71d3f235494fd505c7bda3f656ea4e236ca062a26990a3d00bb00e8`）与五子图对比配图 `wiki/03_Methods/FTS_Collimation_Jacquinot_Limit_20261208.png`（SHA-256 `6c7edcf213044391d13f27c360fd367b63804086db00134afa926833f44c606b`），系统整理 FTS 经典 Jacquinot 发散半角判据 $\theta_J = \sqrt{\lambda/L} = 5.00\ \mathrm{mrad}$（$\lambda = 200\ \mathrm{nm},\ \mathrm{OPD}_{\max} = 8\ \mathrm{mm}$）及首次归零点 $\sqrt{2\lambda/L} = 7.07\ \mathrm{mrad}$ 的解析推导、发散半角内/外在等倾干涉环、光程域自切趾包络与频域仪器线型（ILS）上的物理对比，并补录基于冻结 `_v2` Optiland `0.6.1` 追迹器只读复算的 OAP4 出口逐芯/逐波长准直度统计（单点像差/色焦移 $0.1\text{–}17\ \mu\mathrm{rad}$、ROI 0 圆斑 $0.66\ \mathrm{mrad}$、ROI 1–4 含离轴总倾角最大 $2.31\ \mathrm{mrad}$、$200\ \mathrm{nm}$ $+8\ \mathrm{mm}$ 解析可见度与实测 `0.99988` / `0.99070–0.99082` 闭环对照、离轴余弦频移与第二阶段空机 PEC 波数标定衔接及 L2/L3 装调边界）。同步登记 `wiki/sources.md`，`work/` 冻结目录零改动。

- 2026-12-08（第一批完成：高通量外置 FTS `_v3` 辐射口径修正与分端口谱域接口导出）：在隔离目录 `work/02_analysis_code/external_fts_high_throughput_optiland_20261208_v3/` 与 `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v3/` 完成独立修正（`_v1`、`_v2` 零改动）。验证 `BS1`（$X\text{–}Z$）至 `BS2`（$X\text{–}Y$）正交偏振转换与 `A_fixed`/`B_scan` 真实界面次序后，裸石英 `Uncoated_Control` 三步复核精确闭合（$0.180690 \to 0.038766 \to 0.035388\ \mu\mathrm{W}$），正式口径含样品窗 4 次界面与独立截获后为 `Port 1` $0.032749\ \mu\mathrm{W}$（`Port 2` $1.444975\ \mu\mathrm{W}$、调制度仅 $2.64\%$）；`Metal_5050` / `Diel_5050` 在 `Port 1` 总直流为 $1.520992 / 3.724418\ \mu\mathrm{W}$（已取消 $2\times$ 双端口标量代理），并导出覆盖 `53,410` 波长点（对齐 Stage 1 `53,334` 频点）的 `spectral_transfer_v3.npz`（SHA-256 `6c45b86e4904c374c9b25f76c91e6346bb2e3a0f4d62c9c9b47f206200f41e8e`），同时严格拆分双臂同时入芯（$98.575\%\text{–}99.845\%$）与中点判据（$0.990702$）。已同步更新 `高通量外置FTS光路设计验证报告_v2.md`、`Analysis_Code_Function_Index.md` 与 `sources.md`。

- 2026-12-08（高通量外置五路 FTS 无碰撞三维光路重构 v2 与知识库同步）：经独立只读审计确认 `_v1` 存在 `OAP2` 有效口径越过晶圆空气侧边界（中心 $Z=-15.107\ \mathrm{mm}$、有效口径 $Z_{\max}=+7.486\ \mathrm{mm}$、物理外径 $+9.964\ \mathrm{mm}$）、`M_illum` 追迹与净空表半径口径不一致（$12.7\ \mathrm{mm}$ vs $6.35\ \mathrm{mm}$）及 `OAP5`→`Detector` 光束与 `OAP4`→`BS2` 光束空间交叉（$0.000\ \mathrm{mm}$ 交叉、`Detector` 距光轴 $7.763\ \mathrm{mm}$）后，在隔离目录 `work/02_analysis_code/external_fts_high_throughput_optiland_20261208_v2/` 与 `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/` 完成 `_v2` 重构（保持 `_v1` 14 项冻结文件零改动）。重构将统一为 1-inch 的 `M_illum` 移至 `AS` 后 $41.6\ \mathrm{mm}$、`OAP3` 前 $60.0\ \mathrm{mm}$（保持折叠光程 $101.600\ \mathrm{mm}$）使 `OAP2` 下沉至 $Z=-61.494\ \mathrm{mm}$，并将 `OAP4`→`BS2` 延至 $282\ \mathrm{mm}$、`BS2`→`OAP5` 延至 $175\ \mathrm{mm}$ 使 U 型探测腿全程位于 `-X` 侧。经主控独立复核，30 个本版文件与 115 个冻结输入 SHA-256 全部一致（清单 SHA-256 `1bf89266f1f2e68890572c93d594fd8ca4f5e5e7aabce7394921a3c368cc5e48`），全部 7 项三维凸包几何门禁（15 件非样品组件最高光学面 $Z_{\max}=-36.057\ \mathrm{mm}$、保守镜座 $Z_{\max}=-15.288\ \mathrm{mm}$、非共端点光束最小净空 $12.152\ \mathrm{mm}$、实体间含 $\pm 4\ \mathrm{mm}$ 扫掠最小净空 $3.815\ \mathrm{mm}$、光学坯对光束 $13.623\ \mathrm{mm}$、镜座对光束 $2.568\ \mathrm{mm}$、探测器架对 `OAP4`→`BS2` $15.554\ \mathrm{mm}$）与 11 项 Optiland `0.6.1` L2 数值门禁全部通过（$400\ \mathrm{nm}$ U 型最大 RMS $0.04195\ \mu\mathrm{m}$、$200\ \mathrm{nm}$ $+8\ \mathrm{mm}$ OPD 可见度 $0.990702$、全 135 芯自接收 $98.575\%\text{–}99.845\%$、零非对角几何计数、`Diel_5050`/`Metal_5050` 单端口标量功率 $3.743 / 1.536\ \mu\mathrm{W}$）。已新增 `wiki/01_Projects/External_FTS_HighThroughput_Design_20261204/高通量外置FTS光路设计验证报告_v2.md`、在 `_v1` 报告文首补充非破坏性更新提示并同步 `wiki/05_CodeNotes/Analysis_Code_Function_Index.md` 与 `wiki/sources.md`。当前仍为 L2 验证等级，采购装调前需按实物图纸复核 `M_illum`↔`BS1`（$3.815\ \mathrm{mm}$）、`EQ-99X` 灯头前距（$2.568\ \mathrm{mm}$）及探测器 $40\ \mathrm{mm}$ 外尾纤走线。

- 2026-12-05（外置五路 FTS 第二阶段非线性盲反演完成）：基于高通量光路工作点（`main` $3.745\ \mu\mathrm{W}$、`mid` $3.074\ \mu\mathrm{W}$、`low` $1.537\ \mu\mathrm{W}$），在 `work/02_analysis_code/external_fts_stage2_mc_20261204_v1/` 与 `work/04_results_and_datasets/external_fts_stage2_mc_20261204_v1/` 完成全套第二阶段蒙特卡洛盲反演（`zero` 零噪声闭合；`MC-1` 120 工况；`MC-2` 100 工况；`MC-3` 40 工况；`MC-4` 30 工况共 90 次反演；`smoke` 4 工况；以及 `finite_audit` 4 个 $8\times 8$ 有限窗口分层复核，全部退出码 `0`）。评分前将 294 个普通检查点与 4 个审计文件 SHA-256 封存至 `pre_score_sealed_hashes.json`，生成 1,424 条双基准评分记录与 4 幅图。主要发现：51 频点平滑参考 SNR 加权消除原始权重-分母相关性导致的约 $-0.25\ \mathrm{nm}$ 腔长系统偏差（E1 主功率第 1 档 WLS RMSE $0.0149\ \mathrm{nm}$、有符号中位数 $-0.0058\ \mathrm{nm}$）；无监测 `A1` 与延时复合误差导致 $20\%$ 跳纹，采用同步功率监测参考后 `OLS` 跳纹率降至 $0\%$（腔长中位数 $2.071\ \mathrm{nm}$）；ZPD 偏移 $\le 2\ \mathrm{nm}$ 时 `real_proj` 最优，而在 $30\ \mathrm{nm}$ 处 `phase_corr_cal` 仍保持 $0\%$ 触边与 $0.23\text{–}0.26\ \mathrm{nm}$ 有符号中位数。详见 `wiki/01_Projects/External_FTS_FullChain_Noise_Plan_20261203/第二阶段非线性盲反演报告.md`，并已同步 `REPRODUCE.md`、`wiki/05_CodeNotes/Analysis_Code_Function_Index.md` 与 `wiki/sources.md`。当前验证等级为 L2。

- 2026-12-04（高通量外置五路 FTS 光路设计验证）：在 `work/02_analysis_code/external_fts_high_throughput_optiland_20261204_v1/` 与 `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261204_v1/` 完成全反射 $45^\circ$ OAP 柯勒照明、BS1 空气面反射取光、色散补偿外置迈克尔逊与共侧 U 型 `1:1` 五芯中继的 Optiland `0.6.1` 三维追迹验证（L2）。在不更换 EQ-99X 光源前提下，单芯接收功率从旧冻结基线 $0.415\ \mathrm{nW}$ 提升至裸石英对照 $0.181\ \mu\mathrm{W}$（$435\times$）、保守金属 $50{:}50$ 膜单端口 $1.537\ \mu\mathrm{W}$（双端口平衡 $3.074\ \mu\mathrm{W}$）及低损耗介电膜单端口 $3.745\ \mu\mathrm{W}$（$\mathrm{NA}=0.015$ 达 $4.524\ \mu\mathrm{W}$）；全系统 16 组件均在晶圆空气侧（$Z \le -15.11\ \mathrm{mm}$），最小边缘净空 $+10.7\ \mathrm{mm}$，五芯自接收 $\ge 98.7\%$、串扰严格 $0.000$、$200\ \mathrm{nm}$ $+8\ \mathrm{mm}$ OPD 可见度 $0.9907$；精确伴随 DFT 衔接显示连续 $20\ \mathrm{s}$ 扫描下加权腔长 $1\sigma_L = 0.0105\text{–}0.0148\ \mathrm{nm}$（等权 $0.0457\text{–}0.0639\ \mathrm{nm}$）。详见 `wiki/01_Projects/External_FTS_HighThroughput_Design_20261204/高通量外置FTS光路设计验证报告.md`；POP 衍射传播与第二阶段非线性盲反演尚未执行。

- 2026-12-04（外置五路 FTS 第一阶段完成）：在 `work/02_analysis_code/external_fts_noise_budget_20261203_v1/` 与 `work/04_results_and_datasets/external_fts_noise_budget_20261203_v1/` 完成第一阶段本机 CPU 全链路误差预算计算与汇总。L2 数值核验全部通过：7 参数 Jacobian 步长减半最大列差 $4.16\times 10^{-8}$、伴随 DFT 恒等式误差 $3.01\times 10^{-14}$、200 次高信噪比线性 MC 闭合最大相对差 $3.45\%$、零注入 4 阶多项式去直流光谱残差 RMS $7.19\times 10^{-10}$。已生成 4 幅汇总图、`REPRODUCE.md` 与 `wiki/01_Projects/External_FTS_FullChain_Noise_Plan_20261203/第一阶段误差预算报告.md`，并同步 `wiki/05_CodeNotes/Analysis_Code_Function_Index.md`。第二阶段非线性 Monte Carlo（MC-1 至 MC-4）尚未执行。

- 2026-12-03（v2 修订）：根据用户批注与独立审核意见修订 `wiki/01_Projects/External_FTS_FullChain_Noise_Plan_20261203/规划方案.md`，全面补全 Obsidian 行内 `$...$` 数学公式，确立连续扫描为主（保留停稳采样切换）的自洽光电探测链，区分系统偏差与 $O(N\log N)$ 隐式三明治协方差，新增零注入去背景对照、ZPD 压力工况与三类估计量对比，并校准 Tier-2 三维入口与 269.85 s/次任务预算。仍处于规划待审状态，未修改 `work/`。

- 2026-12-03：完成外置五路 FTS 全链路含噪误差分析规划方案，删除旧色散光谱仪波长轴假设并覆盖新增光学元件、UV-Si PD+TIA+ADC 工程主模型、50,000 e⁻ 同口径横向对照及两阶段混合评估矩阵。仅保存规划文档，尚未编写代码或运行仿真。见 `wiki/01_Projects/External_FTS_FullChain_Noise_Plan_20261203/规划方案.md`。

- 2026-12-02：当前结构暂冻结为「多光纤FTS复合光谱仪」，以已装调的 0° 平行 RF 窗固定样品臂和五路接收为基线。结构范围与来源见 `wiki/01_Projects/Michelson_ABCD_Coupling_20261202/TASK_STATE.md`。

- 2026-12-02：ABCD_Coupling_20261202 复现 A0，发现并保留 249 nm 稀疏谱及第二返回初版失配；独立补点和盲样本波场运行中，暂无盲评分。

- 2026-12-01：完成两结构及同扫描截带的三组无噪复FFT盲腔长比较；三组先封存再事后评分，楔窗膜厚贴界，代理/空间失配及未验证含噪条件已记录。

- 2026-12-01：完成新腔角楔窗/平行窗双结构 25 节点直接13路径、五镜位包络及全带后处理；加入外顶点不动的纯旋转廉价控制。平行窗模型中短波标准镜谷明显减弱，共同50ke情景下两组逐谱元线性化SNR5均无达标点。

- 2026-12-01：启动 0.5° 楔窗和 0° 平行窗的新双向腔角对照；正式计算采用 13 路直接复场和参考多镜位包络，全带仍进行中。

- 2026-12-01：补算 204 nm 独立留出并保留，新增节点的独立后处理与原版对照显示两阶段判定不变，紫外标准镜深谷仍为插值敏感区域；报告分别链接当前光路接口示意及此前 Optiland 几何追迹。

- 2026-12-01：固定样品臂 13 路采用修正二维传播核 v4，完成共同源五芯条件检出和离散线型；全带复谱受紫外标准镜深谷与单谱元噪声限制，未判通过。旧 frame_v3 结果作废但保留。

- 2026-12-01：按用户指定将差分进化与有界最小二乘纳入五路 FTS 反演。40 代达到预算上限，两组粗扫候选进入相同低残差解，全带与波段对照复算一致。更新 wiki/04_Experiments/Michelson_FTS_Tilt001_Joint_Inversion_20261130.md，并创建腔长与角度联合解算 skill。

- 2026-12-01：针对原版初值含一个恰与生成值相等的角度分量，用固定规则生成 64 组初值重做全带拟合。第 35 组到达低残差解并复现原全带参数，其余 63 组残差更高。报告 wiki/04_Experiments/Michelson_FTS_Tilt001_Multistart_Check_20261201.md。

## 2026-11-09 光刻胶表面绝对测高与掠入射调平专项报告

- 按已确认计划新建`02_Literature/Photoresist_Absolute_Height_Grazing_Incidence_Review_20261109.md`，评价曝光前独立测量，不预设替代扫描机内传感器；膜厚定位为辅助提高高度可靠性的量。覆盖17项核心证据及七问卡，明确ASML/Nikon已有UV、光谱/偏振、气压及工艺标定路线，区分RF间隙、物理顶面、光学等效面、台面和最佳曝光焦面。
- 核对国内原文及2022 Table 4渲染页，保留工艺匹配标定后残差，不用0.05nm理论结果、<6nm模型吻合、<1nm修复均值或去零位轮廓作为绝对测高精度。记录全文/截图/页面访问失败；不从未取得全文或专利推定现售机型性能。
- 建议继续但收窄至指定膜堆/参考/局部范围，要求对比成熟补偿及独立膜校准，并优先核查外置测量后参考传递/重夹形变。只列后续最小验证，不执行科学计算、实验、GPU/SSH、网页更新或购买文献。
- 原矩阵、笔记及两份本地PDF前后SHA一致；原分析副本出现外部并发修改，已只读复核所引§2.1定义并记录起止哈希，未覆盖/回滚。同步本轮独立TASK_STATE和sources；没有新增分析代码。
- 静态验收实际通过：17卡、七字段逐卡各一次、内部锚点/本地链接存在、表格列数一致、围栏闭合、无替换字符及内部检索token。报告52,566字节，SHA256 `d0af524089300483e283e63bdea4919800890a4759d981b3065ebde5908c6853`；只读验收代码及输出要点保存于本轮TASK_STATE，复跑返回0。此为文档验收，不是本项目数值或实验资格。

## 2026-11-06 文献综述按目的/应用重新分析（新副本）

- 按用户七问新建`02_Literature/Thin_Film_Metrology_Purpose_Application_Analysis_20261106.md`，保留原矩阵，覆盖76主体及3支撑/背景条目，明确论文观点/本次推理/缺证，逐篇注明对象、先验、证据、替代性和应用边界；未把摘要升级为全文或把层数/重复性当实物准确度。
- 补核关键作者摘要/本地背景讨论页及VTS原文页；保留SI07/SR03来源范围冲突。归纳已有功能先行与实际限制，新增B1独立膜厚标定＋几何、B2相对差分等公平对照；建议继续但收窄至已知膜系下几何测量，完整七参保留条件性验证价值，不宣布实物性能领先。
- 静态验收：79卡、76唯一主体与原表一一对应，七字段/依据齐，表列数一致、无替换字符；原矩阵SHA256仍`7d4015ce5571fab2df23adb2dae22f67eaa2ccf4edc8f9abf6b0e6f97d69db98`。同步sources与本轮新任务状态，不改旧任务/原论文/科研代码，不运行GPU/SSH/仿真，不自动执行建议计划。

- 2026-11-02：按用户要求审查`wiki/02_Literature/ref_papers/`14份PDF（142页）。主综述新增10主体研究至16类76项，SI05仅重复补证、2篇波长标定另列、1篇组织仿真选波长仅保留背景；关键页含7张渲染核对，逐文件页码/原始SHA与实际工具命令保存在`Local_Ref_Papers_Review_20261102.md`。明确Rastgou 2025角度/带宽/厚度分布误差预算与旧2026文不同、Kim成像SE采48 s算60 s、VTS上层选择性计量的工业先行工作、Volkov非连续振动带宽；保留Zhang 2022 Fig.12/正文冲突，不把1.8 nm声称当已核资格。76唯一ID/题录、表结构/本地链接检查通过，14/14 PDF SHA不变；原论文未移动/修改/删除。来源和状态同步；无科研计算、远程/网页操作或其他任务恢复。

- 2026-11-02 11:21 +08：用户明确不进行B1、仅继续`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。读取新AGENTS及精确任务书/锚点/状态；恢复前无本任务/OpticStudio进程。独立复算v41入口、配置、模型、结果和continuation共5件SHA，均匹配已有登记，未重跑。旧隔离子代理已不存在，按任务书的单Executor方案由内部 `/root/echelle_executor_resume` 实际接收并开始v41审计/新v42及后续原生LSF接续；未向旧B1聊天派发、未连接远端/启动GPU/新增预约。更新准确恢复状态及来源；已有三镜候选不是全带0.020nm资格，后续进展另记。

- 2026-11-01 16:10：v32查明三镜好像质种子有真实有限面阻挡，拒绝重放；v33改用实际工作矩形footprint+12mm余量找到无挡但像质未过候选，v35/v36继续差分/尺度/固定姿态优化，未因局部预算结束任务。v34源瞳门已实测五芯+20边共25field×7样本全部通过；原生Huygens小结果保存，200nm欠采样失败不授FWHM。v37/v38原生双曲率面局部sag/反射接口通过，只作允许反射镜候选能力，不当整机资格。新增代码逐文件索引/状态/sources同步，v29旧阶段清单不回写。

- 2026-11-01 15:58：v30真实sag分支三镜种子代表最差几何RMS约1.195μm、局部优化预算耗尽不停止科研任务；仍待原生有限体/全源/PSF。v31实际Huygens瞳门发现ObjectSpaceNA设置与真实chief不一致（指R1母面顶点、约NA.09975），硬拒绝错误瞳PSF，失败保留并继续telecentric/pupil小修复，不改平行纤轴/源NA。不以DirectUnpol成功替系统瞳资格，状态与逐文件索引同步。

- 2026-11-01 15:53：当前Echelle正式阶段报告已保存；Research独立复核v29清单194件v8–v28文件存在/大小/SHA及报告快照全部匹配，清单SHA d5f9d5cd…a7373。v25实际全1nm扫描4692配置/23460通道记录终态，但单OAP像质失败、五/三路和0.020nm未过；v26诊断主要为大场成像，非数量级瞳放大。v27/v28几何三镜种子未获原生资格，v30继续修STANDARD sag分支约束和场映射后优化；阶段manifest task_complete=false，不作为全任务最终交付。索引逐文件、sources、状态与问题审计同步。

- 2026-11-01 15:45：v25已完成9代表波长的完整400μm源面/NA0.00625有限瞳原生样本，NPZ本地保存，1nm格式扫描实际至390nm、errors=[]；封存v20重开几何SHA保持一致。尽管多数样本接受1.0，UV及部分红端mm级像斑表明单OAP成像失败，未授FWHM。准备v26少量系统瞳/field/准直-棱镜瞳放大-camera像差诊断，再最多3反射面camera全局优化；不在失败候选跑全带PSF，不逐λ挪面阵。任务正确身份持续推进，sources/逐文件索引/状态同步。

- 2026-11-01 15:40：Echelle正确身份持续推进：v19离面分离预筛后v20固定原生重放，v21代表工作级chief45/45真实到同一面阵、27配置实体SHA一致，首失光前1445段最大定律角差2.12e-12rad。原生模型SHA由Research独立核匹配。独立conical fixture v21失败、v23序列化失败均保留，v24实际落盘六例通过；不混同全机与fixture资格。v25继续完整源/瞳，随后1nm全带；原生PSF须先核系统NA/stop/field而非默认EPD。索引/来源/状态同步，无远端/新任务/门槛变更。

- 2026-11-01 15:32：Echelle v15 wrapper签名错误保留，v16独立修复原生成功但v17实体审计未过，查出工作级碰撞117条及蓝端负传播；逐段定律/OPL/碰撞CSV、surface_table.csv及原生端点图本地保存，未以terminal error=0冒充物理成功。Executor当前按v18修几何；非工作已截光光线须首阻挡记损失，不强求所有级次到达。连续执行且未串回旧B1，状态与逐文件索引同步；没有启动远端/噪声/反演/网页任务。

- 2026-11-01 15:27：Echelle隔离Executor已执行P1 v13固定原生中继/准直/光栅/三棱镜/成像镜/面阵小批；45波长级次配置实体几何SHA一致，原生模型/逐面数组/断点已保存，无API错误但有真实裁光。v14读共同探测坐标提出一次平移；实体审查发现入射锥与光栅以及camera回程与P3可能相交，转独立v15调整固定离轴/空间，不改芯径/NA/面阵/0.020nm目标。持续执行，不停P0；原生运行成功与整机资格严格分开，sources/逐文件索引/状态同步。

- 2026-11-01 15:16：隔离Executor实际连续完成Echelle v8/v9/v10本地原生小验证，未再切旧B1。v8坐标失败保留；v9三波长有限棱镜与独立Snell局部一致；v10依据Research审查修正源面/NA正交旋转及真实有限镜面/遮挡，37/91名义五路样本接受1.0、400μm全芯边界像宽约40.00–40.21μm。原生模型/联合光线NPZ/源码SHA/断点与复现说明落盘，索引逐文件补齐；高NA61方向欠采样和95%程序布尔非验收标准均明示。继续P1固定全谱几何，不将局部成功当谱仪全带/0.020nm通过。

- 2026-11-01 15:08：用户再次报告Executor停止。核实Echelle纠正turn在v6单光栅6例成功后，第二次contextCompaction又切回旧B1 P0并错误结束；旧会话idle、无OpticStudio，没有额度/排队证据。下面旧B1“本轮仅P0授权”的条目保留但不代表本轮授权，不能作Echelle完成依据。Research核v6入口/配置/JSON与模型SHA，保留v7误指v6的未执行复制件；改由本任务内无历史Executor子代理单一接续（不是新建桌面聊天或并行计算），继续棱镜/材料/完整芯面缩像与P1–P4。任务书、状态、恢复入口、派发和问题页同步。只确认单光栅局部数值一致性，全谱/五路/0.020nm资格未完成。

- 2026-11-01：按用户最新指令执行`TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01`的P0复核（本轮限定尺寸来源、五端10对几何、机械未知项及本机OpticStudio/API许可；Research审查，不进入P1）。先检查旧P0封存文件和现有进程；在本机无OpticStudio进程时保存独立v2代码后运行约9.4秒。G1 400/440 μm、|M|=2名义方案最近裸包层间隙+60 μm；G0保留50 μm芯，125 μm外径仅为旧笔记假设，最近间隙−62.5 μm、对角−36.612 μm、相对位置0。涂层/座体/胶层/去涂层长度/扇出/弯曲半径无来源。自有standalone无追迹探针报告API许可PremiumEdition有效并关闭自身；瞬时进程随后自然消失，未强制结束任何实例。两方案20行独立算术核对0失败，v2 manifest 14项哈希匹配，SHA256=`49a468d33227aecbc5c375f49c02307c1599d7ce961c7d3218fe4a392bd3e768`。更新P0状态、实验报告、来源和代码索引；无远程/GPU/模型/追迹/PSF/POP/全谱/反演。P0交付并停止，等待Research审查。

- 2026-11-01：按用户“每一类技术列多项研究再比较”的要求，新增`wiki/02_Literature/Thin_Film_Metrology_Research_Matrix_20261101.md`，16类66个唯一研究条目、每类3–7项；逐篇列样品/用途、重复性/偏差/u/U、采集/计算/扫描时间及原始来源与阅读范围，综合单层/少层/周期/图形/不透明膜适用性、产品/工业用途与公开成本。修正旧综述共焦混合法也可模型化纳米测厚的边界并增加新版入口。静态核66唯一ID、分类/参考对应、占位/表格和本地链接；未核全文/时间/报价者明确留缺，XP01仅题录不采用数值。状态/来源同步，本轮文献扩展完成；无仿真、GPU、SSH、网页修改或科研资格提升。

- 2026-10-28 13:41–13:49 +08：执行`TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01`的P0（用户批准G1=400 μm芯/440 μm裸包层、|M|≈2，G0保留50 μm芯备用）。本机对两候选各计算5位置全部10对中心距和芯/名义裸包层间隙；G1最近裸包层名义间隙+60 μm，G0按未证实125 μm外径出现负间隙/相切。登记涂层、支架/座、胶层、去涂层长度、扇出和弯曲条件未知。查到本机OpticStudio 2024 R1.00，ZOSAPI initializer成功、API许可PremiumEdition有效；自有standalone无模型/无追迹探针已关闭。几何脚本首轮NameError、base Python缺pythonnet、环境报告打印KeyError均保留并修复后重跑；未安装包，未接云/GPU/网页，未追迹。`p0_validation.json`通过20行几何关系/API记录复核。报告、代码、复现说明、SHA manifest和任务状态已更新；P0交付完成，停在P0等待Research审查，不自动进入P1。详见`wiki/04_Experiments/B1_Shared_Image_Zemax_20261028.md`。

- 2026-10-28 13:41–13:47 +08：执行`TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01`的P0（用户批准G1=400 μm芯/440 μm裸包层、|M|≈2，G0保留50 μm芯备用）。本机对两候选各计算5位置全部10对中心距和芯/名义裸包层间隙；G1最近裸包层名义间隙+60 μm，G0按未证实125 μm外径出现负间隙/相切。登记涂层、支架/座、胶层、去涂层长度、扇出和弯曲条件未知。查到本机OpticStudio 2024 R1.00，ZOSAPI initializer成功、API许可PremiumEdition有效；自有standalone无模型/无追迹探针已关闭。几何脚本首轮NameError、base Python缺pythonnet、环境报告打印KeyError均保留并修复后重跑；未安装包，未接云/GPU/网页，未追迹。报告、代码、复现说明、SHA manifest和任务状态已更新；P0交付完成，停在P0等待Research审查，不自动进入P1。详见`wiki/04_Experiments/B1_Shared_Image_Zemax_20261028.md`。

- 2026-10-28 11:30–11:36 +08：A_Yp block_35 exit75，540/644检查点至535.875nm；回收全部节点及运行回执，本地审计540/540通过。核对原云主机/持久盘/RTX4090/包/selection/检查点身份、旧进程退出、锁空闲后，11:35:57启动block_36继续A_Yp。11:36:17确认单runner活动、锁占用、GPU约8696MiB/93%，尚未产生额外节点。全谱与后续反演仍未完成。

# Log

- 2026-10-28 10:29–10:36 +08：A_Yp block_34按3300秒软预算exit75，284/644检查点至375.875 nm；回收并本地审计284/284通过。云端预检确认原RTX4090/持久盘/冻结包/selection身份、continuation精确一致，旧进程退出、flock可得、GPU空闲后，10:35:18串行启动block_35。10:36:08检查287/644、GPU约8696MiB/100%、锁持有。没有全谱/反演完成结论；随任务状态和结果README登记。


- 2026-10-28：按用户睡眠期间每2小时检查要求，创建绑定本Research对话的heartbeat `automation-2`（每两小时跟进接收端全谱与反演），工具创建/更新/查看及本地配置回读均为ACTIVE、2小时、正确目标thread。提示明确未完成自主排错/从断点续行，额度不足等下次检查，不购买/重置/换模型账户，运行中不重复派发，原运维次数上限不复活，最终交付后停用。原02:00/06:00保持PAUSED。记录仅证明设置成功，不代表首次已触发；任务/状态/来源/加速页同步。

- 2026-10-28：用户要求落实接收端全谱去重复计算并询问切换时机。核原Executor仍active，最近快照v4r16 A_D47至231.5 nm/53节点；保存加速任务说明，先准备优化包、完整节点提交后停旧、小GPU等价/计时通过再复用缓存续原矩阵。保持0.625 nm/原源和积分精度，不热改运行源码，旧缓存原始SHA逐项追溯；此时尚未确认停止或实测提速。任务/状态/活跃入口/来源同步。

- 2026-10-27晚：用户指出人为次数/块数限制严重拖慢任务；实查原Executor新turn `01a17da8-5f48-7853-a302-8df589c5f651` active，且含用户直接指令“任务没完成就不要停止！修改次数不做限制！”。已取消本任务固定修复次数/版本/4块/14000秒自动停机条件，保留原科学矩阵/P1门槛、单GPU、分块检查点、历史耗时及防重复；旧授权页标为历史，状态/活跃入口/来源同步。原四块约75.85秒均为未完成P1的失败，不冒作数值结果。Executor当前在v4r2入口/身份检查，Research未另开科学进程或修改其运行源码，也未新建定时器。

- 2026-10-27 15:52：v4续行说明已单次发往原Executor，实际新turn `01a17c58-aa0d-7543-8b7c-e00ed30d4da5` active/inProgress，未新建会话/切模型；补充任务书与派发前续行页SHA及真实回执已保存。此时只确认会话续行，尚无新GPU运行/P1通过证据；不重复派发，两项旧预约保持结束。

- 2026-10-27 15:50：用户回复“继续，任务继续进行”，据此给接收端任务追加独立v4及一次接口修复授权；原4块/14000秒及已耗block_01/02不重置，所有科学门槛与ILS/GH/盲反演约束保留。核Executor仍idle及v4尚未存在；静态发现GPU标量矩阵之外还有未赋值wl、json日志参数位置和仅凭P1报告存在放行的风险，纳入完整修复/验收。保存续行任务页并同步原任务/状态/来源/活跃入口；此条记录授权准备，不代表已启动或通过。旧两项预约不改。

- 2026-10-27 06:04：`06-00-a-b`实际触发并审查接收端任务。Executor已因修复/版本上限暂停：v3缺`spatial`、v2 CuPy矩阵构造TypeError，P1未通过、P2/全谱/反演未执行。当前v2/v3包42/36文件SHA/大小、v2回收8文件SHA通过；发现v3 prelaunch历史清单SHA未闭合、部分原始回收仍缺。06:02只读云核GPU空闲、同机同盘，无本任务进程。未发送续行、改科学代码或执行计算；建议用户另授权一个v4修复版本，原块数/总时长不自动增加。检查页/状态/来源/活跃入口同步；06:00预约停用并回读PAUSED，02:00未改，未建新周期任务。

- 2026-10-27 02:09：02:00检查已向同一Executor发送一次原接收端任务的纠正交接；真实快照核新turn `01a17966-b999-7981-a545-dc5eb42dee89` active/inProgress，并明确确认正确task_id，继续状态/哈希/进程核查。不是GPU启动或科学通过证明，原预算不变。`02-00-a-b`经工具停用及回读PAUSED，`06-00-a-b`保持原ACTIVE配置，未创建新周期预约。详细回执见 `wiki/06_Issues/Receiver_ROI_0200_Check_20261027.md`。

- 2026-10-27 02:07：02:00接收端检查已实际触发。核实指定Executor已退出但最终回复误回旧DE60，接收端只留P0及未冻结草稿；旧package_manifest仍为DE60，不签收本任务完成。02:06云端身份/磁盘一致、GPU空闲，三个本任务版本目录不存在；首次目录检查语法失败后只读重查，不启动或重复计算。当前额度允许，无额度耗尽证据；状态页与独立检查页记录待纠正交接，06:00预约须保留。

- 2026-10-27 00:51：`TASK_RECEIVER_ROI_INTEGRATION_20261027_01`已发往现有`STACK | Executor`；原生状态快照核其新turn在P0进行中，尚不声称新科研计算已启动。已创建02:00/06:00两次一次性检查（`02-00-a-b`、`06-00-a-b`），回读ACTIVE、目标Research线程及本机UTC+8时区。初次缺destination的请求明确失败后修正成功，未重复创建；旧06-00-agent未改。预约到时需核实际执行；正常在跑不重提，额度中断须核进程/断点/剩余预算再续行，不购买或兑换额度。

- 2026-10-27：按用户指示编写接收端A顺序采集/B五路同步整合设计及`TASK_RECEIVER_ROI_INTEGRATION_20261027_01`，保留现有ILS、GH5/原生场和上游未通过资格，先做确定性空间/角度选择、耦合、全谱和盲反演，不加入噪声。静态核对实际接收与仪器代码，指出像面62.5 μm间距不能直接容纳常见125 μm包层五根密排，B采用宏观独立分支作为起点。创建独立TASK_STATE、来源索引及活跃入口；本条只记录方案准备，执行/定时预约成功及实际结果另有回执，未声称已运行。


- 2026-10-24：在 `wiki/组会汇报/notes_1028.md` 补充光谱生成与七参数反演对入射场处理的代码对照：前向逐源使用载波、场平移、偏振混合和权重；反演按波长使用单一中心载波及近似候选模型，不拟合照明NA。依据保存源码静态核对，未检查在线服务、未运行计算；sources已同步。
- 2026-10-24：新增 `wiki/组会汇报/notes_1028.md`，整理名义EQ-99X有限源及全谱流程、复用既有论文式源采样示意图，并列出独立OAP准直诊断NA95和资格限制。明确该诊断未并入8769网页/全谱，未执行新仿真、GPU任务或网页修改；sources已登记。

## 2026-10-24 双持久 Agent 核心交付与06:00检查

- 按用户上传实施任务，真实核对当前主线程ID及已完成节点；从同一原主线程/lastTurnId直接fork Research与Executor，分别Sol/high、Luna/medium。官方项目关联及原生导航后，两者均在STACK_simu桌面项目可见；原父完成turn、名称及科研资产哈希保护检查通过。
- 新系统代码/配置/入口/同目录复现说明全部保存work/06_environment/codex_dual_agent；30项模拟安全与恢复测试、真实四文件只读任务—报告—独立审查、20项最终回读通过。未改TMM/ML/8769或研究数据，没有连接用户已关机的GPU主机。
- 保留Windows短时占用、继承token总量误计、跨进程状态及active writer拒绝、审查错误格式、路径说明字符串等历史失败。修复仅属系统实现；原生接力复用已有输出，Research格式修正后accepted。最终缓存终结未重新派发模型/科研操作。
- 明确未完成：独立App Server不能抢占桌面持有的writer；原生接力需要运行中的Codex工具会话，不是常驻无人值守服务。真实科研代码写入、远程执行及原生接力统一预算遥测未验收，不因核心通过宣布所有目标完成。
- 06-00-agent已在约06:05触发并继续本轮，交付设PAUSED，不重复建周期任务。详见[交付报告](01_Projects/Agent_Collaboration/DELIVERY_20261024.md)，状态、任务/执行/审查、sources及本地封存同步。

## 2026-10-21 独立NA06:15未落实的只读诊断

- 按OpenAI官方文档核对并查实际MSIX应用日志/本地SQLite只读记录。创建预约的确在01:41:44返回success，但当前06-15-na条目/运行表均无记录、对应目录不存在；没有查到明确删除或调度错误根因，不将其归因用户关机、网络或规则错误。
- 记录代理未确认next_run_at/实际触发/模块产物的执行闭环缺失，不再把“创建成功”当“6:15实际开始”。没有改应用配置/数据库或原科学模型，也没有重复创建计划或擅自开新科学任务；证据及只读SQL沉淀在独立问题页。

## 2026-10-21 10:16 原阶段2终态122组实际验收，首两组9阶收敛通过

- 只读实查003与guard退出0、GPU空闲，原预算自然结束，无新GPU提交。完整46,330,210 B包收回/安全解包/原verify_migration与verify_modes通过122组5232cache、无未调查失败。
- 新纯数据导出summarize_collection.py本地保存并实际执行610行五ROI功率/参考比CSV，行数及两组9阶中心值读回一致。200nm/f203.2/D1 A与zero的9→7最大差1.6456e-6和1.2692e-6，两组注册收敛过2e-5；点源/3/5/7各30齐、9阶2/30，剩28组，下一组部分52/162缓存不签资格。全谱/OAP/实验精度未通过。
- 7目录静态测试通过、34源hash/原读回SHA/全部原始包与失败保留；逐文件索引/来源/主入口/复现同步。独立NA计划当前无模块代码、结果或本线程06:15执行记录，只能确认旧预约创建而非执行成功，原因待定位；未重新建预约、未擅自启动或混用另一OAP分支结果。

## 2026-10-21 用户指出OAP看似透射：确认原模型镜后虚传播

- 只读重查原400nm实际ZMX和扩展入瞳副本，不归咎于投影。两组逐面49原生射线、全局法线/方向及光程完整保存；原始SHA不变。首次bool序列化失败保留，由独立v2完成两组，未更改任何模型。
- 一次MIRROR之后须考虑顺序模型方向/厚度奇偶符号。实际反射方向−Y，后续面却在+Y50mm；物理有向路径−50mm且原生累计光程也减50mm。两组全部负路径，反射本身满足定律到7.351e-16，确认是镜后虚传播而非透明OAP。
- 承认此前把API带符号方向当物理能流、只核平行/无错误码不充分；撤回原图真实向上准直/仅箭头歧义解释。原全谱/反演数值保留，但基础光路资格不通过，不能以拟合偏差小证明真实光路正确。
- 本次仅诊断，未翻转图片/修模/重跑光场全谱反演；独立问题页、3新增代码逐项索引、原生图说明/全谱复现/反演报告/来源同步更正。

## 2026-10-21 实际源—OAP光路原生可视化交付

- 用户要求实际Zemax模型，不要自绘三维/拟合图。核实原光场导出400nm原生ZMX，独占standalone打开，不用旧Stack_Final，不修改源文件或其他用户窗口。实际原生3D导出；二维因离轴系统被原生拒绝，保留错误，使用3D的YZ投影。
- 初版两原生3D图/精确字节副本成功；第二版隐藏参考轮廓、尝试观察入瞳扩展时严格guard触发，保留版本/异常；独立v3只排除自动参考轮廓半口径比较、关歧义箭头，输出四张1800×1200图。原1mm入瞳文件与22.86mm观察文件明确区分，后者不冒充原算例条件。
- 终态delivery_audit通过：原SHA474342c7…7034不变，17面曲率/类型/坐标/材料/偏轴参数/实体孔径原定义一致，原生2×49有效射线、单位方向/有限性、PNG/SHA全部读回并已视觉查看。没有外部网格、曲面或光线拟合；点源近乎平行不是有限源发散角测量。
- EQ99X仍是有效源面，不含灯泡内部；OAP仍是此前按原厂参数建立的Zemax原生曲面，不称原厂完整CAD。本次无远端GPU/全谱重算/新反演，5代码及报告/来源/索引已同步保存。

## 2026-10-21 照明NA与中心入射倾角的实现覆盖分析（非新增仿真）

- 完整读用户附件及当前原阶段2/矢量腔/接收器/新近反演源，明确已有有限源多方向+chief+样品法线耦合物理，但接收NA=.0125不是照明NA；source->方向仍近轴，不是任意3D旋转；当前三波长150组不等NA×中心角二维误差矩阵。
- 标注zero_tilt只样品楔角零、chief仍.1°，且A/zero腔长膜厚不同，不能做纯角对照；反演v2已知chief且显式非finite-source/full-spatial，所以正向含效应不等反演已匹配。建议复用现有TMM/原始功率链补受控扫描、匹配/失配盲反演与误差门槛，不能预定NA≤1e-3。
- 评估页/来源同步；没有代码变更、物理前向执行、GPU任务启动/取消/热改，不改变既有材料豁免或数值门槛。参考了TMM作者原文/实现；不拿一般理论推导称本项目计算结果。

## 2026-10-21 01:27 按用户“启动GPU任务”唯一续算003已运行

- 117组4666cache原终态验收后，实查原GPU/磁盘UUID/空卡/共享锁无占用；14,308项源码输入缓存环境hash和pip freeze及前驱run/guard退出0门禁通过，复用全部精确cache，科学模型/门槛/预算不改。
- 云run20261020172611/server约01:26:39启动，回执cloud_run_003.receipt.json、守护7733/计算7752；01:26:52GPU100%，小CPU/GPU max3.1864e-13过1e-9，进入全尺寸复核。新增4运维文件、4新测试+7原静态测试实际通过，逐文件索引/来源/复现/主入口同步，collector仅AST待终态执行。
- 没有定时/重复/自动后续任务，单卡3100s科学软预算及3550+10s硬限保持；本次连续等待保守固定01:22–02:22，重试不重置。历史失败/原始结果/另一商用任务与计费实例均不动，不冒称9阶/全谱/真实OAP/实验精度通过。

## 2026-10-21 商用工程全谱：首次七参数反演实际完成

- 用户要求先反演已有光谱；从原GH5五ROI×20001谱隔离观测和独立已知参考，生成未知参数/旧恢复值不进入初值或校准。独立v1目录内保留初版UTF8准备失败及独立v2修复，实际部署v2后不改运行源码。
- 云端4090单副本，服务器01:18:12–01:20:09退出0；原CPU方程不改、严格ILS/float64/complex128、GPU总体目标与中心差分、seed2026102101。新CPU/GPU谱max1.255e-14、标量TMM闭合4.441e-16、Jacobian相对4.413e-11，数值实现资格过。
- DE40代预算结束非全局收敛，8局部候选5停止/3预算结束；最优局部xtol停止，L=99.9999900604µm、两倾角0.000813872878°/0.000603296738°、膜厚30.011691/9.966242/40.010242/40.001059nm。本地完整数组、残差精确闭合、CSV读回及图验证通过，结果封存后才读取生成值评分。
- 全谱RMSE1.644e-4/max残差7.855e-4，原源积分未收敛，近似TMM不含全空间耦合。未把L差−0.00994nm当实验精度，未降门槛、未认证唯一性或启动后续仿真；原数据/全部版本/环境/回执保留，实验页/代码逐文件索引/来源同步。

## 2026-10-21 01:12 原阶段2进度查询：117组4666cache终态验收通过

- 用户只问进度；只读实查002已退出0/guard0、GPU空闲，未另启GPU任务。停止原因是原3100s软预算正常结束，不是科学/执行失败；总体未完成。
- 既有collect_resume_v2实际收回41,357,953 B归档并原安全解包/全数组读回通过117组4666cache；原始包/输入/日志/环境/hash完整保留，新增5组q7门槛均过，最大3.972e-6＜2e-5。q7尚3组、q9尚30组，部分组96/98不签完整组；最终模式收敛/全谱/OAP/实验精度仍未通过。
- 无代码更改，只把collector验证状态从静态补为实际运行；索引/复现/主入口/来源同步。未覆盖既有报告或将旧112组CSV冒充新117组CSV。

## 2026-10-20 22:46 原阶段2按用户恢复：112组终态验收后实际续算002

- 完整回收旧20261020124417退出0的35,771,705 B包，安全解包/原verify_migration及verify_modes通过112/150、4098cache；全部原始资料保留。原analyze已输出560行真实五ROI样品/参考功率比与JSON/图，非文档空结论。
- 空GPU/原磁盘UUID核查、前驱读回及12,590文件hash/pip freeze通过，新增独立运维层使用共享flock，不改原科学或另一商业任务。云run20261020144402于服务器22:44:30实际启动；22:45:45 GPU95%/PID36267，CPU/GPU max3.188e-13、全尺寸缓存控制max2.670e-15通过1e-9，继续原A/D.75/600nm/q7（14/98），新8模式未冒充本地终态验收。
- 4新文件已逐项索引，3新静态测试与7原目录静态测试通过；collector仅AST、待终态实际执行。3100s科学预算不变、3550+10s硬限＜1h；本次用户授权等待22:37:57–23:37:57不因重试刷新，无定时/自动下块。来源/主入口/复现同步；材料名义/理想RF/三物理波长/9阶未齐界限不变。

## 2026-10-20 21:58 商用工程全谱完成回收，有限源积分资格仍不通过

- 用户要求本任务先用；实查原占用已自然结束/GPU空闲，未中断他人任务。原等待会话已在21:38完成smoke（模型36.53秒，CPU/GPU比值1.871e-14），随后全谱因ASCII读取中文JSON退出1；完整失败回收保留，不归为CUDA根因。
- 独立UTF8启动层/新回执fullband_20261020_2158_utf8，科学代码/输入/门槛不变，原终态确认后仅续全谱。21:58:03–21:58:19退出0；完整GH3/GH5五ROI×20001谱、原始样品/参考功率与Gram、CSV和设备环境日志回本地，全数组/CSV/功率比闭合通过。GH5八独立波长max8.614e-6＜2e-5。
- GH3→5全带4.629e-4；5→7在200/400/600nm max8.949e-5/4.961e-5/3.738e-5均超门槛，且GH7全带未齐。明确finite_source_convergence=false/整体科学资格false，不称实验精度或唯一性。资格JSON原始SHA差已证为CRLF/LF；结构/全部值及换行规范化字节精确一致，未覆盖原资格。bundled缺matplotlib失败保留，Anaconda3原环境读保存数组绘图/目视检查通过，非CPU光学前向。新增5文件逐项索引/本地库存/来源/主报告同步，不关停供其他任务使用的云实例。

- 2026-10-20 21:20用户询问ETA：新增只读estimate_remaining.py（零光学前向/零GPU调用/零提交），原配置下模式key元数据统计9660总、3915已有、5745剩余；本云385新模式/2111.4s→5.484s/模式，预估8.752纯GPU小时，当前块约989s至21:37。q9未测，粗范围6.56–10.94h不含共享GPU/排队/重试/额外收敛。远端110/150不是本地已验收107的自动增加；脚本/原始流/JSON与逐文件索引/来源同步。

## 2026-10-20 20:55 原阶段2云新增首组实际读回通过

- checkpoint_cloud只读不可变闭合组，未中断运行；32,067,695B档案/SHA/安全解包，原audit/analyze实际107组/3612闭合组依赖cache通过，Gram重建max1.053e-15，535行真实样品/参考功率与比值CSV、JSON与图保存。
- 新A/f152.4/D1/600nm/q7中心比0.2942593271690406，有限源减点源-7.402319358651432e-5，7对5阶max5.74266082914443e-6≤2e-5，9阶未完成，不扩张成最终模式收敛/全谱或实机精度。无新执行失败；远端下一zero组27/98，总cache3639，正在计算，不当终态；完整终态collector尚未执行。逐文件索引/当前任务/来源/复现同步，代码/环境/输入/原始数据均保留。

## 2026-10-20 20:46 原阶段2新云实际续算，控制通过

- SSH恢复，用户许可精确20GB vdb初始化/独立挂载，UUID f6a39a1f-2c71-43c1-af42-23c865183f5d；fstab备份单文件后加UUID，不碰vda，不删原结果。原10863白名单/106组3530cache逐项SHA，4源仅路径/云ID归一AST等同，原config/缓存键/float64+complex128/门槛不变。
- 原3.11.17/23科学库及私有CUDA12.0官方SHA安装，pip check/import和seed_verified通过；系统驱动/11.8未改，工具告警保留未禁用校验；本地7/7只是元数据门禁。
- 真正唯一nohup运行20261020124417/父16771/首Python16780，非Slurm。云CPU/GPU小方程paths3.1873e-13/Gram2.0323e-13；200先导6.3191e-16、400/600原尺寸数组max3.6529e-15通过≤1e-9，才进入原mode.main，已有新精确模式。旧106组复用，新整组尚需闭合组/终态实际数组读回，非完整150/9阶/全谱/OAP或实验精度。
- 24本地源/配置/入口/环境/官方元数据/hash/回执/原始流保留，逐文件索引/当前入口/来源/复现同步。前台UTC12:32:04→13:32:04最多1h，不重连重置/取消或重提；无定时任务。另一commercial等待本运行，不干涉/不关机。终态和闭合组收回代码分离，已本地保存，实际执行待证据。

## 2026-10-20 20:47 商用全谱等待工作流已真实启动

- 20:50实际4个bash工作流语法检查、完整GPU环境模块导入通过；仅导入不运行物理模型。44个本地源文件SHA/Python AST/逐文件索引库存通过，日志保留；检查命令初次PowerShell变量展开空文件名的失败也保留，随后显式路径复核通过。当前等待会话已实际复核，科学资格不由静态/导入检查代替。

- 完整独立环境v2安装退出0/pip check通过；freeze SHA599454de3f91075d668397ed4bb35b6b2f9a949881dfccbf58d8fda7b1c7f764。启动前实际发现另一仿真监督进程16771及GPU子进程16780，保留运行，不抢卡。
- 冻结新单一顺序工作流`20261020_2048`/tmux commercial-20261020_2048，源码包SHA2dbaf99dcf70ea2e2d88cf66a5256b852072f40df4d1a5cdd9d9f520f184bfb1，远端hash通过、会话创建与后续状态复核通过。当前WAITING_FOR_EXISTING_GPU，不称GPU已开算。等原监督进程退出+GPU无占用后持共享锁，串行smoke→原完整数组门禁→全谱；等待/组合GPU各3600s，任一步失败保留并停止，不自动重复提交。
- 全部新队列/门禁/运行脚本本地保存；原门禁数学AST等价、CPU参考原hash不变；完整复现/主实验/notes入口/逐文件索引/sources同步。未修改现有任务或原科学门槛，无定期自动化；不擅自关停仍有其他仿真的实例。

## 2026-10-20 20:44 商用云全谱：环境包完整传输，开始独立完整环境安装

- 原科学/输入/wheel与新增运维清单远端逐文件核对通过。第一环境安装退出0、pip check通过并冻结；静态确认原GPU spline调用线性代数，遂保留第一环境，另建完整`.venv_gpu_v2`，不热改运行代码。补充718,714,880B包SHA282efce70e779f17ad45e3d3386c7b72fbad239d84fb585ea64ec01c792ad00d，四个精确依赖及3运维文件核对通过，tmux安装已启动。
- 传递nvJitLink固定12.0.140，未部署无约束最新12.9轮；所有源/门槛不变。共享锁原子创建且不替换既有锁inode，GPU数值运行仍须新单点闭合。新保存完整数组资格/全谱读回入口，逐文件索引同步，不将环境成功写作仿真已运行。

## 2026-10-20 20:35 商用全谱云端部署与原节点核验

- 用户指定云入口后，20:32实际连接恢复，20:33 fresh探针确认新实例4090/驱动525.105.17；非原111云环境。189旧节点完整NPZ/93metadata及功率/Gram闭合本地通过，原1718321控制器终态未知，不取消/重提旧job，不重复189组。
- 本地v5科学机械端口AST审计与503MB/517成员离线包逐字读回通过，采用原科学版本cp310及独立CUDA12.0运行库，未修改系统驱动/科学定义/门槛。当前上传独立持久盘目录，随后须本机400nm GPU闭合才可全谱。
- 用户授权新空白20GB盘初始化后，保护检查发现其已被另一准备流程挂载，拒绝重复格式化；实核UUID f6a39a1f-2c71-43c1-af42-23c865183f5d/ext4/20GiB与19GB可用，建立独立可写项目父目录，无删除。旧UUID512de354…盘未动。主机别名公钥等同已信任IP键，未关闭主机校验；所有失败和原始流保留。完整复现/逐文件索引/sources同步。

## 2026-10-20 20:22 启动云仿真前置：新IP曾成功，后续SSH三次超时

- 用户开启并继续指定GPU-cloud4090别名，技能当前唯一36.103.199.179。新保存3文件，别名解析/严格IP已知键核验成功，不连接旧云/旧集群。真实新机RTX4090/23028MiB/驱动525.105.17、Python3.10.12，当时无GPU计算；系统49GB/vdb未见fs或挂载，不擅自格式化。20:20:08UTC+8本地连接对应远端20:20:36，保留双时间，不用服务器钟误作精确排队/ETA。
- 存储/CUDA只读深查三次均连接22端口timeout/SSH255，脚本未执行，尚未同步/安装/创建GPU任务；当前UNKNOWN，已请求用户核实例状态/公网IP及同命令可用。原106组3530cache保留，非数值门槛失败。不自动新IP/新账号/CPU降级，无定时任务/后台等待器。完整原始请求/流、逐文件索引、当前入口与复现已同步。

## 2026-10-20 17:14 云主机连接纠正：显式密钥成功

- 用户指出准确SSH命令，独立薄封装保留旧失败入口，指定id_ed25519_paratera_shared及IdentitiesOnly=yes实际SSH0。主机RTX4090/24564MiB、GPU0%/无计算进程；独立vdb数据盘20GB/约19GB可用，Python3.10.12与tmux/nohup可见。上次未指定身份属于本地选择问题，不是远端GPU或公钥必须重新注册。
- 原始证据同名cloud结果probe_20261020T091421Z；不读取/上传/记录私钥内容，未动其他tmux会话，未启动科学进程。云数据盘停机/释放保留与计费已请求用户确认；科学进度仍106/150，数值/缓存/精度未改。逐文件索引/来源/当前入口/复现已同步。

## 2026-10-20 17:07 原阶段2迁移新云：公钥认证拒绝，未运行GPU

- 已完整读取更新GPU技能与cloud主机参考；最新唯一目标ubuntu@111.14.140.117，禁止旧账号/Slurm。保存2文件后实际只读连接，严格已知主机、公钥专用返回255/Permission denied；远端探针尚未执行，无新云GPU输出，不能判断设备/磁盘/环境失败。
- SSH agent不可用，已向用户请求可用私钥本地路径或先在平台绑定公钥，未索要/保存任何秘密。旧成功migration_readback重新读取106/150、3530cache、production_release=false；剩44组，9阶未完成，科学源/门槛/缓存/失败未改。
- 逐文件索引/sources/当前入口/实际复现同步，无定时任务/等待器；认证后再持久盘/计费/进程检查与新GPU闭合，不凭旧RTX5090结果冒称云4090通过。

## 2026-10-20 16:57 本轮结束：106组实际结果保留，新GPU因控制器故障未提交

- 新环境真实安装/import/归档成功；共享盘GNU tar与逐文件复制仍遇文件系统等待，底层原因未确定。原部分部署、失败和准确结束的本项目元数据进程记录保留，无GPU取消/批量删除。新v6将完整已核压缩包在计算节点/tmp解，10864种子hash/3路径AST证明后运行原driver并在退出时整包持久化，科学配置/3530cache键和1e-9/2e-5不改。
- 5扁平包/源码hash、bash语法与本地门禁通过；尚无计算节点执行。16:50完整提交前置mgt01 DOWN，30秒后复核仍DOWN且queue/sinfo124；16:55带原16:50等待起点的安全前置仍DOWN。所有真实submission回执不存在，两次均在sbatch前停止，试提交ID不当job；未换账号/CPU或重复副本。按技能控制器规则停止尝试，需要平台恢复。
- finalize_attempt实际保存106/150、3530精确cache/530行CSV、16组7对5阶max7.090793004205231e-6、9阶未做、环境成功/新GPUfalse、控制器证据与26完整本地源hash。逐文件索引/sources/复现/主上下文同步；当前没有本项目本地等待器或定时任务。

## 2026-10-20 原阶段2实际回收106组，按新技能切scxm685

- 16:33独立临时盘v3环境真实就绪：原科学版本/3.11.17、pip check/import通过，conda-pack0.9.2仅打包工具，环境归档SHA256514103fbdf66525797e254af015808dd8a4496a6c4748b87ba4ba435921f8d70。之前共享盘离线Python也660秒UNKNOWN、prefix未建，准确核实只结束本项目PID3045680；两次失败与缓存保留。新增node环境/batch/controller/8测试共5文件，科学包/原driver不改；实际入口改run_node_v3，旧submit保留但不再执行。资源0空卡、批准5090 test-only通过，异常2057日期不作ETA；当前新job/数值以随后的持久回执为准。

- 环境前置online conda收到600秒SIGTERM但未退出、本地680秒UNKNOWN；目标prefix不存在，完整原始stdout/stderr保留，未当科学失败或账户余额结论。核身份与完整命令后只结束该本项目PID2744964（未动GPU/其他commercial安装器）；独立26包精确Python3.11.17官方SHA/46MB离线准备实际通过，离线安装推进。两新辅助文件逐项索引/复现/sources同步，不改冻结科学包或门槛。

- 前次一小时本地等待器15:05按期停止且未取消GPU；其14:39已唯一提交277286，15:02:11开始、15:57:43 COMPLETED0:0。此次只读完整回收30,728,136B包SHA25603bd691fb57aaf7baad015c704168504c8bfda8c7a1c8ba1cb06a3413376cb96，原两读回/物理分析实际通过：106/150、3530cache、新增1011模式，530行物理CSV，未发现执行/最终收敛失败；9阶仍缺，非全谱资格。
- 新技能scxm685实查ln01/mgt01 UP、run300GB/home和vast约1GB，gpu分区确实不存在。原探针profile未定义XDG变量失败保留；独立探针解决shell前置后明确Invalid partition，非科学或余额故障。用户明确批准新账号gpu_5090/单卡8CPU1h；无旧账号回退/新增旧sbatch，无定时任务。
- 新独立10863文件/33,127,664B包三科学入口仅账号依赖根、AST等同、原config/driver/cache不变，15本地门禁通过，环境bootstrap/原版本离线轮安装推进；不把准备成功当新GPU通过。逐文件索引/sources/复现同步，保留所有旧源码/失败/结果，不删除。

## 2026-10-20 16时商用全谱新scxm685资源与终态回收

- 16:27正式首块真实1718321，gpu_5090/scxm685、1GPU8CPU1h、3180s软预算、93λ/189组，FINALIZE=0。原解包16:25:59自然完成，无重复解包/重传；旧1718308实时终态、完整本地数组、队列空、原code/附加entry/env与189输入逐项hash、精确干跑全部通过后唯一提交。首次状态SSH255未重提，随后成功返回16:27:19提交、PENDING Priority/Start未知，不预测ETA。delivery_audit实际通过32文件AST/索引/冻结hash，最新含正式回执。
- 16:18:48新1718308 COMPLETED0:0（16:17:01提交、16:17:04开始），实际排队3s/运行104s，RTX5090独立临时盘fastenv/路径/设备与全部NPZ读回通过，五ROI比值差1.85962e-14，严格仪器8.32667e-16，原门槛不变。独立环境安装rc0和搬移导入通过；原600s共享盘venv超时/未知远端终态保留不使用，没有取消GPU或删数据。
- 随后189文件/93λ原准备输入按hash打包并上传1.512GB返回0，远端tar总hash通过；初次120s查询超时后16:24:54核原tar仍活跃、已到400nm，不重叠解包/盲提。正式首块入口batch_ops.py保护旧smoke终态/完整数组hash、队列、全输入/hash和精确dryrun，真实批次只认batch_submission_001.json。32个本地文件逐项索引，原/fast/batch纯本地门禁6+6+7项通过，无网络和真实mock作业。
- 用户要求按更新技能再次提交，并授权“集群是什么就用什么”。实查scxm685@BSCC-N56R5/mgt01 UP，run01个人区显示300GB；实际四5090/4090分区，公共两者test-only通过，HP两者拒绝。不沿用旧账号gpu字面名称/模块/路径，不切回旧账号；根AGENTS按用户新决定同步。
- 旧277248确认COMPLETED0:0，13:57:01→14:36:11→14:38:33；完整回收并本地重算数组/功率比/CPU-GPU门槛通过。队列39分10秒、运行2分22秒；仅400nm/GH3，非全谱或实验精度。
- 初始16时快照：新v4科学8文件逐字相同、原guard和7依赖hash保留；约316.8MB离线包41文件/44成员本地读回与远端hash全部通过，环境当时准备中（后续成功见上），初稿/SSH255和所有原始失败保留。超时UNKNOWN不是排队满。15:56原等待起点、16:56截止，不重置/不自动重启或取消GPU，无新后台定时器。
- 本地代码/配置/入口逐文件索引，sources、工程页、组会知识入口与新复现说明同步；93λ未重算，不降低留出/空间/GH/仪器门槛。

## 2026-10-20 用户要求任何任务等待不得超过1小时

- 已核实旧本地PID23308命令、无子进程/无本轮回执，只停止该12小时等待器，未取消任何远端GPU作业。保存原14:05:12.572618起点与15:05:12.572618截止，替换不重新计时。
- 新foreground_wait_1h.py已实际前台运行，查询仍277248/commercial-v3-smoke/PENDING(Priority)；本模式没有新GPU回执或科学结果。资源/排队/输出等待、网络重试/查询均受同一3600秒预算，超时停止、不自动重启或重复提交，不把超时当科学失败。远端运行上限仍独立1小时。
- 15项纯本地mock测试与原始记录/hash保存，AGENTS等待规则、当前入口、逐文件索引/sources和复现同步；原科学包/门槛/cache/失败及其他商用任务不改。

## 2026-10-20 14:04 新环境就绪，保留现有商用作业优先顺序

- 新环境23科学依赖固定版本、pip check、全部导入实际通过，独立setuptools80.9兼容修复不改科学库；迁移包7815文件/95组/2519cache已远端完整hash通过。新模式物理结果仍0、新GPU门禁未执行，不冒称已恢复计算或资格通过。
- 原实时旧终态/无副本守卫通过后，正式新账号前置发现277248/commercial-v3-smoke/PENDING(Priority)，实际sacct/squeue/scontrol核实13:57:01提交、属于另一commercial_v3工作目录。原模式在sbatch前止步，无新回执，无取消/改优先级，无第二等待job。
- 新deferred_foreground.py已实际直接前台运行，30秒只读等待新账号队列空后调用start_foreground_v2完整守卫；最多12小时等待，不创建定时任务，真实或UNKNOWN提交出现后不自动盲重启。19个本地代码/脚本（含保留失败原型）逐文件登记，sources、复现、机器状态和原始全部失败/日志/依赖本地保存。

## 2026-10-20 14:01 原阶段2新环境导入通过，启动原实时守卫前台接续

- 初始Python3.11成功但pip网络下载超时124；本地官方22轮SHA验证成功，旧prysm SFTP/SSH补取超时保留，官方0.21.1 sdist构建纯Python轮补齐。23轮390,932,480B归档上传成功；CRLF清单失败独立v5 LF修复，23轮hash/离线安装/pip check通过，旧prysm因setuptools84删除pkg_resources导入失败再独立v6固定80.9.0，全部导入通过，ENVIRONMENT_READY写回。未改原prysm或科学源/门槛。
- 11项本地结构/mock门禁通过。旧账号实时1716673终态/无旧realism副本13:58再次通过，归档证书原型v2/v3失败保留、未用于提交，不豁免实时守卫；正式start_foreground_v2只对只读传输失败最多3次重试，14:01已前台执行，后续真实回执/状态/新设备数值门禁另验。没有定时器/自动化/第二科学副本；逐文件索引/sources/实际复现同步。

## 2026-10-20 13:57 新账号唯一商用单点GPU作业已提交

- 固定八包离线新环境安装退出0，pip check/NumPy SciPy CuPy cuFINUFFT FINUFFT导入及环境hash通过；实际八wheel/新增三辅助hash通过。原在线venv/会话保留，未得到最终返回，不虚报其成功或失败。新作业仅使用offline_v2。
- 提交前新账号队列空、code/追加脚本/输入/环境hash再次核查，精确文件test-only通过后唯一真实sbatch277248（13:57:01，新账号gpu/n50r5、1GPU/8CPU/1h）；13:57:08 PENDING Priority、Start未知。不是试提交号码、不以2128远期估计作为可靠ETA；未重复提、不改CPU、未启动正式全谱或报告GPU一致性通过。

## 2026-10-20 用户指定以后只用新账号gpu，商用全谱独立迁移

- 默认更新到Paratera-scvk030/scvk030@NC-N50R5、gpu/n50r5、1GPU/8CPU/1h，取消旧四分区/旧账户自动回退。根AGENTS与GPU技能/模板/helper实际更新，前8/后9公开文件ZIP/hash及8项mock策略测试保留，quick_validate以UTF8运行和新配置校验通过。未复制秘密/未改SSH配置，旧技能四分区模块供历史记录保留。
- 新商用v3与v2分离。首次旧账号只读回收网络超时保留；本地77文件冻结ZIP恢复全部7依赖，每个旧科学hash及runtime仅路径AST比较通过。6个v2科学/配置文件逐字保存，新账号初始约24.6MB/29文件部署hash全部通过，只含400nm/GH3，93λ场无需重算但正式批次未上传/执行。
- 新环境在线下载慢，独立离线v2读取本地下载8个Linux wheel/hash，不改原在线venv/运行脚本。实际资源test-only通过，无空卡；试提交标识不是真实job，2128异常远期估计不当可靠排队ETA。新真实回执/ready/CPU-GPU数值检查分开认定，不静默CPU回退或降门槛。19新代码和3运维辅助逐项索引/sources/工程页同步。

## 2026-10-20 原阶段2新账号迁移准备，保留95组/2519缓存

- 用户明确授权改用scvk030继续之前原有限源模式验算。建立独立9文件本地迁移/前台运维版本，原科学文件/精确配置/缓存键及1e-9/2e-5门槛不变，仅三运行文件账号根路径派生并通过AST等同；不混同其他商用光路任务。
- 6本地结构门禁实际通过；第一build因Windows长路径WinError206失败，原代码/部分payload/失败JSON保留，独立build_v2扩展路径实际成功构造7815文件/24,212,854B完整gzip，包含全部旧结果和冻结依赖。上传及远端全部文件hash实际通过，PACKAGE_READY已写回；无真实job/无新数值输出。
- 新run300GB文件系统内独立环境创建中，Python3.11.17/pip已实际可用，正在安装原版本核心依赖；没有把大环境写入home或wiki。driver将先新GPU重算原200nm两偏振与400/600nmcache闭合，通过才原runner接续。源码/命令/环境/hash、复现、逐文件索引/sources已同步，无定时任务、不删除原始或失败。

## 2026-10-20 13:31 用户告知恢复后，确认是新账户/不同集群

- 按GPU技能先只读检查，不改CPU。配置原别名scxl838现在BSCC-N56R5，首连超时后成功；旧1716673 COMPLETED0:0、队列空、原smoke15hash全部一致，原账户关联仍MaxSubmit0。四个实际资源test-only均拒绝（公共提交限制、HP账户/分区无效），没有真实提交。
- 发现已配置新别名scvk030@NC-N50R5，只读确认MaxSubmit16/队列空/mgt05 UP，但仅gpu分区，无此前四分区，现0可调度空卡；allocated与drain不混淆。新home1GB/run300GB、ssd目录可见但个人配额未验证，不能继承旧/vast/环境/snapshot路径。
- 用户已选择远端继续；现需确认改用新集群gpu还是继续恢复旧四分区账户，未替用户推定资源集合变更。4个独立运维辅助、命令与失败原始证据、逐文件索引/sources/实验页同步；未改SSH配置、未删文件、未上传新账户、未真实sbatch。原93λ/186偏振输入及77源码ZIP完整保留。

## 2026-10-20 13:18 实查新账号gpu单卡提交资格通过，未真实提交

- 同一别名实际ln07，mgt05 UP/0、队列查询成功且空，n50r5/scvk030关联MaxSubmitJobs=16，现不能继续引用此前Munge错误当当前状态。旧四5090/4090分区test-only均无效；读取新实际分区后gpu单GPU/8CPU/1h干跑0，1g用户组权限拒绝。未改分区/权限/SSH配置，未真实提交/安装/迁移。
- 干跑277223非真实job，2103开始时间不可信；平台表1空闲与授权健康节点全ALLOCATED是非原子观察，不保证可立即启动。GPU型号与实际数值兼容尚未知。两本地新增环境脚本、原始两轮输出/命令/环境/hash、readiness_20261020_1318.json保存，旧失败保留，sources/复现入口同步，无定时任务。

## 2026-10-20 11:57 更正ln07不是新账号固定节点

- 用户手工会话为ln08；同一配置两次exec命令连接、一次无命令交互TTY登录实际均ln07/scvk030。三次原始hostname/队列/控制器错误、本地脚本/命令/环境/hash保存routing_20261020_115620_469924，全部只读，无真实或干跑提交，无远端修改。
- 先前ln07仅这些连接的落点，不代表账号固定节点；网关分流是未核推断，ln08调度状态尚未核验，不能把ln07的Munge错误推广至ln08/整个集群。环境代码按规则不纳入分析代码索引，sources及连接复现入口已同步。

## 2026-10-20 11:53 新账号公钥登录成功，Munge调度认证故障阻断迁移

- 使用用户刚提供的全局SSH别名及新增独立密钥，身份核验返回scvk030，ln07、/data/home/scvk030；不修改用户现有SSH配置/旧密钥，不再使用11:05旧密钥候选配置。新账号run目录存在/test-w通过；无实际写回，旧科学依赖不可读，环境尚未迁移。
- 补载系统profile和登录shell、等待后原生命令复核，squeue/sinfo/scontrol/sacctmgr及四分区有界test-only均缺少/run/munge/munge.socket.2、Protocol authentication error；两标准socket不存在。队列/分区/权限/余额UNKNOWN，不能声称控制器真实DOWN或队列为空，不能按干跑失败解释欠费。需要平台修复ln07认证或提供可用已授权登录节点，没有权限重启系统服务。
- 保存4个实际环境脚本、4轮原始日志/命令/环境/hash与account_readiness.json；原生-a/-p冲突留存并用独立最终脚本纠正复核。SSH/script退出0仅传输成功，非内部调度通过。源码/科学manifest未改，旧95组/2519缓存不动，真实新job=0，无定时任务；知识入口/sources同步，环境脚本依规则不纳入分析代码索引。

## 2026-10-20 11:05 用户要求新账号scvk030：候选SSH配置已建，认证尚未通过

- 读取旧全局SSH配置，保留scxl838@BSCC-N56R5及其全部冻结运行/95组本地结果；未批量替换任何旧源码绝对路径。新独立配置在work/06_environment/04_Environment_Config/paratera_scvk030_20261020_v1，仅候选沿用ssh.cn-zhongwei-1.paracloud.com:22，User为scvk030@NC-N50R5，严格主机校验不关闭。
- 实际只读原密钥尝试和本地保存probe.py均得到Permission denied (password,publickey)，不能据此判断新账号余额/权限/分区或网关已正确。OpenSSH -G解析通过≠认证成功≠环境/数据迁移完成，未远端写入、未安装或提交、未覆盖旧SSH文件。原始失败/公开解析字段/执行命令/环境和两配置源码hash已保存；已请用户提供平台完整SSH命令及公钥授权状态，不索要密码/私钥。
- 已确认冻结runner/pilot/v5及提交脚本含旧账号绝对路径，新账号登录后必须新独立部署并明确来源/路径映射/科学一致性验证，不可只改User后冒称续算已恢复。旧95组及2519精确cache保留；新环境文件按目录规则不纳入分析代码索引。

## 2026-10-20 新商用光路：批准名义近似，不再等待真实参数

09:47收尾：原生及打包均退出0，93λ/186偏振全部完成；preparation_audit_01实际通过186份RF原生hash、93份complex128复场形状/有限性、源权重和实际API中心几何、完整仪器轴与原smoke冻结包未变核查。24个Python语法解析通过，PowerShell静态检查通过；77文件ZIP逐字节通过。最后原生导出后有FRU__delta_init诊断，无完整栈、未归因CUDA，另存观察。当前没有后台计算遗留、无真实GPU新job；全谱/GPU一致性/有限源收敛均未完成，等待执行路线选择而非真实参数。

- 用户明确普通铝镜/尺寸约束高斯源/理想接收端先做工程参考，之后不用等待真实参数。新独立v2保存有限源近似、原生波长输入、单点CPU/GPU对照与严格全谱草案，旧v1/原核/网页/远程旧作业不改、无删除。
- 实际进行93λ/186偏振原生POP导出与RF打包；各λ的x/y复数基底、源表权重/Jones/载波与hash本地保存。只对原始功率作非相干累加，模式用自己的腔相位；计划对分离载波/膜因子的Gram做光谱插值，非复场插值。离轴衍射为明确局部平移不变近似，未声称每模式完整POP或三维轴资格。
- 本地400nm/GH3参考18模式约140.60秒完成，新建/共享腔路径检查通过；原源/QE/完整ILS输入已准备，目标5×20001、内部200147点。尚未获得GPU闭合/连续全谱/有限源收敛/全谱空间资格。
- 09:36各分区用实际sbatch文件test-only：两公共AssocMaxSubmitJobLimit，关联MaxSubmit=0；HP两账户/分区无效，队列为空。此前错误资源表入口/缓存刷新超时保留，独立运维修复未热改已冻结科学包。smoke仅上传/hash核验，未真实提交，无新job、无盲重提。本机无NVIDIA GPU；向用户询问恢复账户或明确改本地CPU，未静默生产回退，不推断账户上限0的上游原因。
- 29个本地文件逐项索引、sources与新工程页/旧v1入口已同步。source_freeze_01实际保存77个小型源码/依赖ZIP及hash，ZIP逐字节读回通过；原生大数据和安装环境不重复复制。新组合复现入口PowerShell静态检查，不冒称第二次独立执行或全谱完成。

## 2026-10-20 09:20 第四块95组验算通过，续块遭账户提交上限0阻断

- 完整归档安全解包unpacked_20261020_091822_447384后，原verify_modes实际95组/2519精确cache核对通过，输入/hash/NPZ/Gram功率重建与原始功率和均通过；物理分析实际生成475行CSV/JSON，五组GH7相对GH5最大4.08042906696604e-6<2e-5。未算完GH7/9，完整收敛/全谱/生产不通过。长时限压缩回收修复已在真实完整包上成功，不删除旧部分包/失败。
- 原入口chunk005_attempt001在四分区资源/权限前置拒绝，PRECHECK_FAILED且未科学sbatch；两公共sbatch --test-only报AssocMaxSubmitJobLimit，两HP拒绝。独立只读id/squeue/sacctmgr/scontrol查询确认当前用户scxl838、无排队/运行job、关联MaxSubmitJobs=0(0)，不能靠换公共GPU分区解决。前台明确停止，无第五块科学job，不绕过账户限制，不冒认仍在算；上游为何设置0未知，需要平台/账户管理员恢复。所有原始请求/日志/源码hash及逐文件索引、sources同步；用户只交付实际数据和失败原因，不以状态页代替结果。

## 2026-10-20 09:18 用户明确继续旧阶段2模式验算

- 原foreground在00:03因连续SSH255回收失败停止；其后手工补收遇120秒归档限时，30.6MB局部包/原始失败保留，不称科学失败或持续运行。新独立recovery_v1只替换回收运维：终态/无活跃realism/原7hash/前后签名，gzip完整流、900秒上限，残包不删除；原科学文件与门槛不变，原guard/submit/wait继承。
- 8项新运维测试及10项原前台测试实际通过；09:16重新前台执行，1716673完整21533850字节包09:18取得，SHA256 95cbaffa81ce434993a185c03bd25e04e88eb9eeba02b3abcbf7f7626db602c0。已安全解包，正在原verify_modes重建验算；先验算再新块，不把尚未确认的提交称运行。无定时任务/无第二科学副本，无资料删除，逐文件索引/来源/实际命令和环境同步；不混同另一新商用光路研究线。

## 2026-10-20 新商用照明方案：真实表面连接的局部验证

- 用户选择第一种新名义商用设计，独立建立#25-469 OAP→50mm/D1孔→30mm/45°楔形取光窗→100mm/3mm楔形RF窗；原厂名义几何在ZOS-API实际追迹/POP，不使用旧Stack_Final，不改网页/原科学核/其他作业，不删除文件。
- 发现并逐版保留：输出面法向反向、F_SILICA在200nm越目录范围、POP采样枚举类型、缩窗保持总功率、文件头效率不等于输入积分功率、光阑重复裁边。改用C79-80且Python显式同介质新类，原indices未改；截掉功率不归一化，单次孔径输入面功率读回≤1.27e-14。
- 三波长双偏振初始复场→腔/五ROI实际算通；新单次孔径x模式三波长RF512→1024最大2.3721398185738707e-6、上游3.2→6.4mm最大1.0735920931148613e-6，保持2e-5门槛。严格同网格旧重复光阑偏差7.058812807014814e-5，不能拿来出谱；audit_01/02的7.06018e-5混合上游网格变化，audit_03已纠正单因素归因。24份NPZ有限性/形状/Gram比值重算通过；仅局部检查。
- 25 Python+1 PowerShell及原始ZMX/ZBF/CFG/失败、官方来源/材料记录/hash/环境/复现入口本地保存，分析代码逐文件索引、sources、实验页、旧低NA/OAP/API/文件入口/notes同步。解析倾斜平面波映射1.28928e-11，非原生POP三维轴资格；组合入口reproduction_01实际整链重新导出/三波长双偏振/腔检查通过，另6份NPZ有限，x三点RF数组全等/比值差0。source_freeze_05保存45个小型代码/模型副本及外部目录/DLL hash；前两版深路径复制/hash失败保留并独立v3修复。
- 未生成200–600nm连续谱、未做EQ99X非相干有限源积分和严格全谱ILS。原厂文件不含真实DUV复参数，局部控制是普通铝镜近似/透明体材料；已询问用户是否接受明确标注的铝镜+尺寸约束高斯源+原理想接收端工程参考全谱，或等待真实输入。未擅自把该近似改称商用整机验证。

## 2026-10-20 外部低NA复场文件本地实际接入8769光谱核

- 用户要求确认光线文件能否进入8769模型，不行则解决并实际实施，网页可暂缓。只读检查原app/simulator：无光线/复场入口，原上传是反演观测谱；本轮GET8769连接拒绝，不启动/重启服务。新增独立17文件，原web/CPU/GPU核和运行作业均未改。
- 实际实现ZBF近束腰相位/单位显式转换、目标孔径、声明理想对齐中继/相位坡度及未镀膜空气→石英单界面控制、严格RF复场NPZ/直接文件入口。8格式/界面测试通过，裸光线/介质/帧/符号/双权重/错网格拒绝，损失不重归一化；新测试夹具永久保留。
- 原生Zemax15个精确λ场实际导出后，原13路径Cavity/TMM、固定五ROI、原始样品/参考功率分别经严格源/QE/完整ILS，得到400–402nm/0.02nm/5×101光谱。旧场文件往返逐值同一/原接收Gram差0，6独立留出max7.241929278478665e-12<2e-5；仅短波段/单模式/N256接口控制，未称全谱/真实源/空间生产资格。
- 从保存RF文件直接独立重算，光谱最大差0；再次实际前向检查幅值1/2→原始功率1/4、比值不变；纯二次相位使比值变2.3899413885913878e-4，证明不是忽略相位的强度输入。严格仪器实际数组读回差0。audit_02九项通过，不将接口误差当实验精度。
- 原guard发现web validator历史改动并拒绝，local_run_01保留；独立runtime_v2固定当前hash并与旧冻结snapshot的9个实际使用定义AST核对相同，不修改GPU guard。首审计GBK读UTF8失败独立v2修复；所有失败源码/结果保留。
- reproduce_v2复用原生场全程实际通过，最新reproduce_v3包含全新Zemax导出→转换→仅文件重算→九项实际审计也全部通过，分别reproduction_01/02保存完整stdout/stderr与原始输入/环境/hash。原生前缀加入输出路径hash避免跨轮同名冲突。完整结果页、17逐文件索引、sources及原低NA/OAP/API/notes入口同步；网页尚未接新入口，真实源窗/镀膜/中继与全谱/多模式收敛仍待验。

## 2026-10-19 21:45 商用OAP模型实际导入、有限源匹配与独立复现

- 按用户“不参考已有ZMX，可下载商用品并匹配EQ-99X”要求，独立保存26个本地代码/入口及官方Edmund #25-469/#25-468 ZMX/ZAR/图纸/理论反射率曲线/HTML，下载URL和hash全保留。未使用Stack_Final、未购买/联系厂商、未修改或重复提交当前GPU作业。
- 两型号×200/400/600nm原厂聚焦控制49/49光线有效；派生切平面OAP两个焦距×三源点的内部反向几何/全局下游方向控制通过。源100×180µm FWHM对应f203.2角FWHM约0.492/0.886mrad，f101.6约加倍；长焦减角宽与收光损失权衡，非严格平行光/最终选型。
- 查明空镀膜MIRROR默认Al n=0.7−7i，旧ideal措辞不正确，历史文件保留并在新报告/审计明确更正。新显式I.0理想反射偏振POP三波长六例+600nm1024两例，功率误差最大约1.60e-13W，通过1e-9门槛；不当真实DUV镀膜或复场收敛。UTF-16前置失败独立v2修复，全部反转/坐标/只读接口失败保留。
- 独立1mm圆孔FFT2048对Airy中心强度最大差2.8087e-4、面积相对差7.5486e-4、Parseval≤4.45e-16，预设门槛通过；只是理想孔控制，不是OAP后的真实部分相干光束。reproduce.ps1已实际独立跑通，24对ZBF复数组全等，audit_02实际逐NPZ/ZBF/hash审计通过。
- 完整真实光路仍false：真实有效边界、EQ99X输出窗、DUV复镀膜、全复场采样/绝对相位及RF接入尚未资格。已询问用户源窗配置，不凭理论反射率编造相位/绝对通量。完整结果与复现页Commercial_OAP_EQ99X_Validation_20261019、原低NA/API入口、26逐文件索引与sources同步。

## 2026-10-19 20:43 实际焦距比较与一次性前台续算链

- 第二checkpoint_20261019_204228_705641完整38组/188精确mode读回，Gram重建7.898721383677316e-16；f203.2的200/400/600nm、两工况，以及f101.6的200nm两工况共8个GH3结果实际产生。A/200nm同D1时扩展光源相对点源变化+6.662072824836773e-5（f203.2）与+3.2023860098467916e-4（f101.6）；zero为-9.657315693845092e-5与-3.5525167797595403e-4。只签实际数据完整性，5/7/9收敛未完成，不能作最终器件选型或实机精度。
- 新一次性前台foreground_v1链本地10安全测试通过并实际启动，复用当前只读watch，当前job1715988仍实际计算；终态完整回收/实际数值验证后才原持久回执+四候选入口唯一续算，有执行/收敛/读回问题明确停止新提并留失败，未实际发生的后续块不称已运行。无定时任务，不再把先导结束当研究结束。原科学/所有失败保留，代码逐文件索引及sources同步。

## 2026-10-19 20:36 首批扩展光源物理量实际本地验证

- checkpoint_20261019_203505_398161已完成32组/92精确mode，冻结pilot模式相对差4.212761381624653e-16，Gram功率重建最大7.374262030091443e-16；f203.2/D1/200nm中央样品参考功率比A由0.31569807068920985变0.3157646914174582（+6.662072824836773e-5），zero由0.23037003410671303变0.23027346094977458（-9.657315693845092e-5）。这是实际GH3中间值，尚未5/7/9收敛，不能扩张为全谱/绝对通量/实机精度。
- 单次只读collector首网络SSH255/零字节归档保留；第二完整归档安全解包后遇Windows普通长路径FileNotFoundError，独立v3扩展路径wrapper实际修复并完成原v2审计/CSV/JSON/PNG，原源/失败/归档不覆盖；不是GPU科学失败、不重提/不中断1715988。逐文件索引和来源同步。

## 2026-10-19 运行中回收实际物理组而非仅报告状态

- 1715988已从初始化进入实际五方案求解，30个匹配点源组及首个GH3扩展源组远端写完。新增独立modes_analysis_v2单次只读收集/精确输入与权重/Gram和原始功率读回/物理CSV与散点图，AST通过并实际执行首次收集；最终审计状态以checkpoint目录为准。只收不可变完整组，不拿运行中全目录不一致快照签资格；不中断当前job，不热改科学文件，不建定时器。源码/入口/归档/hash/环境/失败保留，来源与逐文件索引同步。

## 2026-10-19 Zemax→ZBF→Python本机控制实际通过

- 按用户“继续下一步验证”，新建独立OpticStudio后台实例，Premium/API许可通过；不触碰已有窗口/冻结核，不提交GPU。保留本地11源码/入口和失败版本，中文束腰名/BEAMFILES路径修正后，200/400/600nm×x/y共6例实际POP导出和逐数组读回通过。
- 原始场时间符号需共轭到exp(-iωt)，点功率幅值不能直接当V/m；仅对本轮近束腰/n=1横向控制验证转换，功率最大差1.5211e-13W、FFT传播相对L2差1.978e-11，绝对piston未登记，标记CONTROL_ONLY_NOT_RF_INPUT。不是EQ-99X/OAP/完整系统资格。
- 已保存reproduce.ps1实际独立重跑全流程，18对ZBF逐字节相同；最终11源码AST/hash/两快照/159证据审计通过。原pop_01/pop_02及readback_01序列化失败、退出FRU原生警告全部保留。结果/复现页、原可行性/设计入口、逐文件索引及sources同步；下一项离轴/圆孔/网格和真实元件尚未执行。

## 2026-10-19 20:21 按用户纠正继续实际扩展源与五方案计算

- 承认将“不要定时任务、等待输出”误解为先导后停止；用户要实际结果与失败原因，不要状态页当交付。0-6仍删除，未新建定时任务。新独立modes_run_v1原空间/返回/精度不改，匹配点源双偏振控制、同高斯GH3/5/7/9、5单因素f/D、两几何三波长，原始功率先和后比值；物理/收敛/执行失败分开记录，三波长不插值冒认全谱。
- 保存7科学文件/5本地结构测试通过，7部署hash与三只读依赖hash通过；独立mode_ops_v1八运维测试/旧1714087成功且实际完整验收/无副本/四候选及test-only通过后唯一提交1715988。公共5090空4/4090空0、HP5090空7但两HP拒绝；5090/8CPU/1h，运行已确认。首次status SSH255保留，不重提；前台只读watch成功确认RUNNING。科学manifest 2b7dca79e84dae407dc03944410471ab036f7a5acbaa591aef7ba4219314bad6；逐文件索引/来源/本地命令均保存，不以记录文档替代真实输出。

## 2026-10-19 19:27 按用户要求删除定时跟进，交付现有阶段2先导输出

- 用户明确不要定时任务、持续等待输出，已通过正式工具删除0-6（deleteStatus=deleted），不再创建自动跟进或新科学作业。仅查询现有v2/job1714087，确认其实际13:50:22→13:54:06 COMPLETED0:0/3分44秒，排队42分45秒，wqd10nah11g1/RTX5090。
- 完整307200字节归档SHA256 6d866415ce0671b926766cfb10867afab9ef65308c30fbe3bb6a083ac80cbeb7安全解包unpacked_20261019_192725；原verify_pilot实际6/6通过。新增独立仅本地verify_delivery.py并实际审计精确输入值/类型/配置、十四冻结源码/逐点hash/三位置设备和原始环境日志，delivery_audit.json通过，已有报告不覆盖，原科学代码/失败均保留。
- Gram关闭回归最大6.106226635438361e-16、比值4.440892098500626e-16，GPU原始探测合成密谱控制通过；只签两锚点×三波长理想RF端口先导，不等全谱/同源模式数/真实OAP或实验精度/生产资格，阶段0仍12/30。末池字节不当峰值、无未测CPU/GPU加速比。完整结果页/主报告/复现/逐文件索引/sources/当前页已同步；此前主索引工具写入问题已改用同一apply_patch CLI完成补链和逐文件登记。

## 2026-10-19 13:02–13:09 阶段2环境失败完整读回、独立v2唯一排队

- 1714013于12:51:07 FAILED1:0（2分46秒），原UNKNOWN更新为真实终态。首次collect SSH255/0字节保留，第二次完整30720字节包SHA256 4250181bbee9dd85c6067e0a8db30ae0373cfdab37ad460745346c235f89131e安全解包；failure.json报cudaErrorNoDevice，初始化失败、0科学点/无runtime/NPZ/报告。原verify_pilot实际拒绝，捕获失败stdout/stderr，新verify_failed_predecessor实际生成failure_readback.json，environment_failure_readback=true而scientific_pass=false，不混淆。
- 独立pilot_v2保持原pilot/detector/verify字节与配置除version全等；新增profile前/module后/venv后白名单设备元数据与单可见GPU fail-fast，不改CUDA_VISIBLE_DEVICES、不越分配/不CPU回退。8本地测试/AST/Azero基线通过；部署末次hash查询SSH255后READY只核hash重查，14项全通过，manifest 4b0f8d616890c706f6fe0a14ade5141ae89dc89d55ed4fb01c42c2692fd21e6d。旧版本全保留。
- 独立submit_ops_v4八本地安全测试/旧FAILED及完整失败读回/无副本、四分区test-only/旧新全hash后唯一提交1714087，13:07:37提交、PENDING(Priority)，回执pilot_v2/submission_pilot_001.json。5090临时排除本次失败分配节点wqd10nbj01g1，不冒认节点硬件根因或已修复；两公共允许两HP拒绝/公共空0，正常排队无副本。原科学门槛/阶段0 12/30不变、不chunk010。完整源码/复现/来源保存，主索引写入遇工具错误，详见独立恢复逐文件页，继续补链。

## 2026-10-19 12:52 阶段2同回执有界状态核查

- 按原pilot_v1 ops status --receipt submission_pilot_001.json实际查询1714013，SSH255，最新调度UNKNOWN；最近成功sacct/squeue为RUNNING约2分25秒，非本轮实时运行确认。原始stdout/stderr/JSON保留，无重提/取消/迁移/热改和新增科学验收；正常网络失联不当科学失败，无用户操作需求。

## 2026-10-19 12:48 阶段2GPU先导实际启动

- 独立运维v3/attempt_001八本地元数据安全测试/前驱真实报告hash、旧COMPLETED/无副本、四分区及test-only、旧/v5/十二部署全部hash均通过后，实际唯一提交1714013。12:48:10提交、12:48:21启动，排队11秒，gpu_5090/8CPU/1h/wqd10nbj01g1，sacct/squeue确认RUNNING。当前平台表公共5090/4090空0、HP5090空12但两HP均拒绝；仍只一个公共作业，空闲表及test-only远期估计不作启动保证。
- 科学十二文件manifest不变，v3仅独立运维；本次完整平台表恢复，原生备用解析未走运行分支。原始请求/8测试/源码hash/环境/逐项远端证据与持久新回执全部本地保存，原失败/UNKNOWN协调栅栏保留。当前仅计算节点启动，无先导NPZ本地验收；三波长不当全谱/模式数/OAP/实机资格。阶段0保留12/30及剩余cache，正式门槛未豁免，不续chunk010。主报告/当前页/设计/复现/逐文件索引/sources/自动跟进同步。

## 2026-10-19 12:30 第九块结束并完整读回，阶段2优先切换

- 原ops第四次也在资源空表前停止。只读诊断确认原生Slurm四分区逐节点记录能取得，保存新独立运维v3四文件：严格GRES/状态/完整四分区解析、异常状态保守排除；平台表完整时仍优先，空表必须新取原生记录，不借旧统计。8本地元数据安全测试通过，仍四test-only/全依赖hash/唯一副本/持久UNKNOWN；科学十二文件和旧v2不改。实际run后的调度真值见先导复现和新回执，不把代码保存称GPU已运行。
- 单会话运维v2实际attempt_001/002均在不完整sinfo前拒绝；attempt_003遇SSH255无输出，先只读协调ABSENT，再新增独立fence_absent_attempt.py在远端独占锁内确认002前置失败/无活跃job/003不存在，独占建目录阻断迟到请求并持久PRECHECK_FAILED，实际成功。没有删除/取消/重提科学作业；未知请求不直接当未提交。六运维文件及完整测试/原始诊断/回执本地保存并逐文件登记，原十二科学文件不改。
- 1713766于11:49:21 COMPLETED0:0（53分37秒），完整76492800字节tar及安全长路径解包unpacked_20261019_123004、verify_results与partial_v2实际通过；归档SHA256 7af3be7783b3dccd3a2eb2787a38f0c6c17a145652fc6210d17211588ddbf841。新增large_tilt:roi差8.870681966755001e-14/17留出2.8002076035704704e-7，累计12/30、余18。8×643完整缓存及large_tilt:window122节点至274.625nm完整性通过，部分不签资格。未调查科学失败为空，正式资格仍false。
- 不续阶段0chunk010，按用户要求优先阶段2GPU先导。原多SSH提交入口前置三次失败（资源表仅头、依赖hash连接255、公共4090 test-only连接255），均未到sbatch且无新回执。独立单会话运维修复及诊断在新analysis_code目录保存；不修改阶段2十二科学文件/阶段0冻结源，不放宽四分区/权限/hash/唯一副本门槛。调度最新状态和逐文件验证见先导复现与索引。

## 2026-10-19 用户明确开始阶段2：GPU先导就绪、等待当前块自然结束

- 按最新指令将下一科学作业切换为阶段2先导优先，不串行等阶段0余项；现1713766本块不中断/热改，终态完整回收/验收后再新入口提交，不并发第二科学job。11:25实查RUNNING29分41秒/大倾角ROI523节点，已有11/30本地资格/全部精确缓存及历史失败保留，正式数值门槛未豁免。
- 保存独立stage2_gpu_pilot_v1八新文件及四原样端口依赖，5本地检测代数/配置测试、全AST、A/zero真实基线证据校验通过；ops prepare实际新建远端目录/上传校验包/解包/12文件hash全部通过，manifest dda3691bca2aa23eed9f0613fd2daffe696739498a0db77213f7c7d067391c0c。无sbatch回执或阶段2GPU结果，不冒称运行或科学通过。
- 先导仅两锚点×三波长原分辨率旧场闭合与单离轴源两偏振原始功率控制；原始探测线性链新增，GPU密谱合成控制不等三波长物理全谱。新独立复现页/设计/当前页/主报告/阶段0复现/逐文件索引/sources与0-6优先级同步。原冻结源码/材料名义豁免和所有失败保留。

## 2026-10-19 11:12 阶段2有效RF入射端口推进

- 新独立system_realism_stage2_incident_20261019_v1的incident_port.py/test_incident.py/validate_incident.py已保存并实际执行6项本地代数控制，微型NPZ读回及完整源码/来源/hash/环境/日志保存。区分RF石英侧介质横向偏振与空气等效方向，旧场逐值分支不重定义功率，理想新场显式孔径前相对通量、裁孔不后归一化；绑定拒绝载波/网格/介质/相位面错配，不热改phi。未执行腔/NUFFT/GPU/OAP/外部文件转换，源收集损失/真实Jones仍未知。主报告/当前页/设计/复现/逐文件索引/sources同步，旧包全保留。
- 11:09同chunk009回执成功实查1713766 RUNNING（14分20秒），大倾角ROI288/643到378.375nm，先前SSH255/UNKNOWN已更新；累计11/30，未重提/迁移/热改。

## 2026-10-19 11:02 阶段2源点元数据与有界状态核查

- 独立system_realism_stage2_modes_20261019_v1新增mode_tables.py/test_modes.py/prepare_mode_tables.py，20表1640双偏振模式行实际生成、6项高斯矩/权重/理想映射结构控制及JSON读回通过，保存完整源码/hash/环境/日志并同步逐文件索引/复现/主报告/当前页/设计页/sources。只是不可变求积/方向元数据，未计算源角辐亮度/光阑通量/实际偏振场或GPU，不是模式光学收敛；源面映射符号仍为待真实处方核查的设计约定。原design/ports/v5冻结代码不改。
- 1713766最近sacct成功RUNNING（4分31秒），随后queue和下一次status SSH255，最新UNKNOWN；原始日志保留，无重提/取消/迁移，累计11/30。无已确认科学失败或用户决策需求。

## 2026-10-19 10:57 阶段2端口开发与第九块唯一运行

- 独立system_realism_stage2_ports_20261019_v1四文件实现固定全局接收轴、原始逐路径Gram/参考及模式功率和合同，实际8项本地代数/微型有限和测试通过并保存环境/hash/输出；无阶段2 GPU、外部光场/OAP/ZBF或原始仪器适配，旧场GPU回归和新增物理门槛未通过。未修改原设计或阶段0冻结源；设计页/复现/主报告/当前页/逐文件索引/sources同步。
- 1713603于10:49:27 COMPLETED0:0（51分55秒）；68894720字节包安全解包/两个verify实际通过。large_tilt:pupil谱差4.845013279464183e-13/留出2.800207677955413e-7，累计11/30；7×643+144大倾角ROI部分节点完整性通过，整体未放行。
- 旧终态/完整验收/无副本、四候选公共5090空29/4090空0、两公共允许/两HP拒绝及全部hash通过后唯一续提1713766/chunk009，10:55:43→10:55:44、排队1秒，5090/8CPU/1h/wqd10nbj01g3，RUNNING；原manifest不变，历史/失败均保留。

## 2026-10-19 低NA真实源与Zemax API接入判断（分析，未执行）

- 读取附件参考、最新低NA/阶段2设计清单、原空间/接收/GPU接口；新增Low_NA_Zemax_API_Feasibility_20261019.md并链接原设计页。明确EQ-99X扩展源、5单因素/多模式、固定接收轴、原始样品/参考功率合成及原数值门槛；当前设计manifest未执行GPU，不能冒充照明资格。
- 官方资料核实ZOS-API可控制POP保存ZBF；提出逐模式/两确定偏振→公共端口→原倾斜腔/接收/仪器链。记录非偏振复数据置零、ZBF介质内波长/主光线/pilot参考相位、功率闭合、谱插值留出和不完整官方员工解析示例等风险。
- 本机仅静态发现2024 R1安装与DLL；未验证许可/API/POP、未生成光场、没有执行脚本或work改动、未提交/迁移GPU、未更改冻结核。纯分析只写知识页/来源/日志，不影响另一任务的设计准备或阶段0续跑。

## 2026-10-19 阶段0期间并行启动阶段2设计

- 用户明确要求立即开展阶段2仿真设计。独立3文件设计包/5单因素方案/3–9阶同源模式/固定接收轴与原始样品参考功率求和合同保存；4结构测试、真实A/zero基线证据校验及manifest生成实际通过，未执行GPU光学。原厂源尺寸/窗边界重查，实际OAP/镀膜/绝对光子数仍未知。
- 阶段0唯一1713603继续，远端大倾角pupil完成、ROI54节点，仍10/30本地验收；不取消/热改/并发第二科学副本。设计页/新复现页/主报告/逐文件索引/sources/当前页同步，设计准备不冒充数值放行。

## 2026-10-19 09:58 第八块唯一运行

- 完整旧终态/本地验收/无副本、四候选及test-only（两公共允许/两HP拒绝）、全部hash通过后唯一1713603，09:57:20→09:57:32、排队12秒，5090/8CPU/1h/wqd10nbj04g1，RUNNING。同冻结v5/chunk008，从大倾角146节点继续，累计10/30；主报告/复现/sources/0-6同步当前回执，未热改或迁移。

## 2026-10-19 09:57 第二固定点五控制全部通过

- 1713435于09:49:11 COMPLETED0:0（51分55秒），61112320字节完整包安全解包及两个verify通过。新增zero_tilt返回谱差5.5285998001863845e-11/raw归一化闭合5.2458037913538647e-14、仪器累积8.486196504453591e-6/重放0，累计10/30、仅两固定点。6×643完整缓存及large_tilt:pupil146节点至289.625nm读回通过，整体未放行；同冻结源开始chunk008前置，报告/复现/索引/sources同步。

## 2026-10-19 08:58 第七块唯一运行

- 完整旧终态/验收/无副本、四分区公共5090空59/4090空0、两公共允许/两HP拒绝及全部hash通过后唯一1713435，08:57:02→08:57:16、排队14秒，5090/8CPU/1h/wqd10nah09g1，RUNNING。chunk007同冻结源返回142节点继续，累计8/30，报告/复现/sources/0-6当前回执同步。

## 2026-10-19 08:57 零倾角大窗口全谱通过

- 1713387于08:52:10 COMPLETED0:0（52分38秒），47667200字节完整包安全解包和两个verify通过，zero_tilt:window谱差1.6880385977913193e-10/留出2.2027834334359397e-8，累计8/30。5×643完整缓存与142返回部分节点读回通过，整体资格未放行；原门槛/冻结源不变，开始chunk007完整前置，报告/复现/索引/sources同步。

## 2026-10-19 08:07 第六块运行与缓存只读核查

- 1713387 RUNNING，07:59:32启动、排队29秒/wqd10nbm09g5。窗口回调2/643，新增本地只读inspect_progress实际核对精确配置/原315节点仍在/其余4根643/worker小闭合通过；暂无新增节点，不据回调判缓存丢失或性能原因，运行中不迁移/热改。累计7/30，报告/复现/逐文件索引/sources同步。

## 2026-10-19 07:59 第六块唯一提交

- 旧终态/完整本地验收/无副本、四分区公共5090空60/4090空0、两公共允许/两HP拒绝及全部hash通过，唯一1713387于07:59:03提交，5090/8CPU/1h，PENDING(Priority)。当前chunk006，同冻结源，窗口315节点续算；累计7/30，报告/复现/sources/0-6当前回执同步。

## 2026-10-19 07:56 零倾角ROI全谱通过

- 1713351于07:47:35 COMPLETED0:0（51分54秒），完整40837120字节包安全解包及两个verify通过，新增zero_tilt:roi差1.3206102877916237e-13/留出2.2027791368728344e-8，累计7/30。4×643完整缓存及315窗口部分节点读回通过，整体未放行；原代码/门槛不变，开始chunk006前置。主报告/复现/索引/sources同步。

## 2026-10-19 06:56 第五块唯一运行

- 网络恢复，旧终态/无副本、四分区公共5090空58/4090空0、两公共允许/两HP拒绝及全部hash通过后唯一提交1713351，06:55:36→06:55:41、排队5秒，5090/8CPU/1h/wqd10naf02g1，已RUNNING。chunk005回执独立，累计6/30，从ROI431节点续算，旧前置失败保留。主报告/复现/sources及0-6当前作业同步，未热改或重提。

## 2026-10-19 06:48 续块前置SSH超时

- chunk005两次旧终态前置SSH255，均未到sbatch且无新回执，当前无已确认运行/排队新job；6/30保持，旧1713338已完成。下一轮先查回执再完整前置续算，未绕过权限/hash或重提旧作业；当前页/报告/复现/sources与0-6已同步。

## 2026-10-19 06:47 零倾角瞳面补验通过

- 1713338于06:45:59 COMPLETED0:0，52分07秒；34273280字节完整包安全解包/两个verify实际通过，新增zero_tilt:pupil全谱差2.4091839634365897e-14/留出2.2027791035661437e-8，累计6/30。3×643完整缓存及431部分ROI节点至467.75nm实际读回，整体未放行。原冻结文件/hash/数值门槛不变，开始chunk005前置续块；报告/复现/索引/sources同步。

## 2026-10-19 05:54 第四块唯一运行

- 首次旧终态前置SSH255未到sbatch/无回执，完整重核旧终态/无副本/四候选（公共5090空21/4090空0）/两公共允许两HP拒绝/全部hash后唯一续提1713338，05:53:31→05:53:52、排队21秒，5090/8CPU/1h/wqd10naf02g1，已RUNNING。当前chunk004，同冻结源/固定output，累计5/30；主报告/复现/sources和0-6已更新。

## 2026-10-19 05:52 A返回截断及严格仪器网格通过

- 1713314于05:37:13 COMPLETED，51分55秒；首次collect SSH255/0字节保留，完整重取25978880字节包并安全解包。全谱verify通过，partial旧工具误选无版本instrument配置，新增本地v2后2×643完整节点+zero_tilt:pupil 379节点至435.25nm实际读回通过。A返回截断差3.68691743801719e-11/raw归一化闭合1.3100631690576847e-14；仪器累积8.493709148404971e-6/重放0通过。累计5/30，原门槛/四冻结文件不变，原失败均保留；主报告/复现/逐文件索引/sources同步，开始chunk004前置。

## 2026-10-19 04:52 当前作业状态恢复确认

- 同chunk003回执查实1713314 RUNNING，04:44:55→04:45:18、排队23秒，wqd10nbj04g1；返回16控制449/643至479nm。累计3/30，无新完整谱；未知状态已更新，未重提/迁移/热改，当前页/报告/复现/sources同步。

## 2026-10-19 04:45 v5第三块唯一提交

- 首次前置SSH255未到sbatch/无chunk003回执；第二次完整前置通过（旧1713284 COMPLETED/无副本、四分区公共5090空22/4090空0、两公共允许/两HP拒绝、全部hash），唯一提交1713314，5090/8CPU/1h，同冻结v5/chunk003。提交后status SSH255记UNKNOWN，不重提/迁移；累计3/30，原材料豁免及数值门槛不变，报告/复现/sources/0-6切当前回执。

## 2026-10-19 04:42 首个大窗口全谱补验通过

- 1713284于04:36:23 COMPLETED，52分03秒；完整13905920字节包安全解包/两个verify实际通过。A:window全谱/643节点最大差1.6621837239938486e-10、17留出1.3684873095831662e-7，累计3/30；395返回节点到445.25nm部分完整性通过但不签资格。此固定点完整大窗口不OOM，旧失败保留，原门槛不变。pending非空无失败，开始同冻结版本chunk003前置续块；主报告/复现/逐文件索引/sources同步。

## 2026-10-19 03:44 同冻结v5续块

- 首块完整本地验收后复查旧终态/无副本/四分区（公共5090空15/4090空0）、两公共允许/两HP拒绝及全部hash，唯一续提1713284，03:44:11→03:44:20、排队9秒，5090/8CPU/1h/wqd10nbj04g1，已RUNNING。chunk002回执独立，缓存续算/固定output，代码未改，累计2/30；主报告/复现/sources与0-6指令同步当前回执。

## 2026-10-19 03:42 v5首块完整回收与部分缓存验收

- 1713218于03:36:49 COMPLETED(0:0)，51分56秒，内部预算正常截块，窗口465/643到489nm；无OOM/无完整新谱。完整4556800字节包安全解包与两个verify实际通过，GPU小路径/Gram及有限和闭合通过，累计2/30。原文件/hash不改，pending非空无科学失败，按前置规则启动同版本独立回执续块；报告/复现/索引/sources同步。

## 2026-10-19 02:52 v5窗口正常推进

- 同回执状态确认1713218 RUNNING，7分53秒；A:window到51/643节点、230.25nm，已超过v4第2节点OOM位置，尚无完整新任务/本地资格。累计2/30保持，无重提/迁移/热改；当前页/主报告/复现/sources同步。

## 2026-10-19 02:45 v5唯一提交运行

- 旧1713185终态/无副本、四分区（公共5090空8/4090空0）、两公共test-only允许/两HP拒绝、依赖与部署hash全部通过。唯一1713218于02:44:33提交/02:44:53启动、排队20秒，5090/8CPU/1h，已RUNNING。manifest 5e1399efaa670ec071bf49f216b0ef05d3164e1b742134ae26f557a81fc7b8c6，0-6已切v5同回执；GPU闭合及完整窗口仍待实际验收，累计2/30，不热改旧代码。

## 2026-10-19 02:42 v4预分配OOM，独立v5逐路径生成

- 1713185查实02:26:20 FAILED，2分16秒，小GPU闭合通过、199nm一个窗口节点，第二节点全路径分配8.83GB OOM。完整51200字节包安全解包/两个verify读回通过0完整谱及1节点；累计2/30。新v5六文件保存/五Python AST通过，LazyPaths生产仅一条路径驻留，保留全部交叉项与原采样/门槛，节点前回收闲置内存。GPU尚待验证，旧全部失败保留。主报告/复现/逐文件索引/sources同步。

## 2026-10-19 02:32 有界状态查询

- 同回执核查1713185，SSH服务器无响应/255；原始三文件status_20261019_023225_174179已保存，状态UNKNOWN，无重复提交/迁移/热改。累计2/30，无新增数值资格；当前入口、主报告、复现及sources同步。

## 2026-10-19 02:24 独立流式窗口版本实际提交

- 首次确认1713185 PENDING后，后续一次状态SSH255，按UNKNOWN保留，不将旧快照当即时状态；有效回执已存在，未重复提交/迁移，下次查同一回执。

- SSH恢复后完整重查旧终态/无副本/四分区与权限/全部依赖和当前四文件hash，唯一提交v4/job1713185，02:23:49 PENDING，gpu_5090/8CPU/1h。先前前置失败原样保留；pending无output使progress读取非零，不否定排队有效状态、不重复提交。流式GPU小闭合和窗口节点尚未通过，累计2/30保留；主报告/复现/索引/sources同步。

## 2026-10-19 02:18 ROI全谱通过，窗口显存失败另版修复

- v4三个有界提交前置尝试均在sbatch之前停止（旧终态255、hp_4090 test-only连接255、旧终态255），无新回执/无新作业，UNKNOWN不称排队。v4只是本地保存/AST通过，不能称GPU修复已验证；下次恢复接口后先核对回执再做全部前置。当前入口/报告/复现已纠正历史RUNNING，所有原始失败保留。

- 1712995于02:06:36 FAILED，41分58秒；A:roi完整谱通过（最大差1.2839729279789935e-13，17留出1.3684875799224727e-7），随后A:window原路径堆叠OOM，窗口无节点；累计2/30。首次SSH回收失败保留，重取15646720字节完整包并安全解包，两完整谱/2×643节点实际本地验收通过。
- 新v4只补其余28项，将GPU路径预分配、逐路径连续积分/Gram求和，加与原离散实现小闭合；4608/2.4mm及所有数值门槛不变，不缩窗、不降采样、不热改旧代码。新增只读inspect_logs首次SSH255保留。索引/主报告/复现/sources同步，v4前置SSH255无回执后重核，无未知重提。

## 2026-10-19 01:24 首项全谱瞳面补验通过，完整归档后续块

- 1712866于01:21:14 COMPLETED(0:0)，运行51分55秒；完整8007680字节归档、安全解包和本地全谱/cache验收通过。interior_A:pupil全谱最大差7.749356711883593e-14，17留出最大1.368487519415318e-7，变换小闭合1.0656249179042382e-12/分批差0。643完整pupil与17部分ROI节点读回，累计1/30项，仍不放行整体。
- 新增本地verify_partial_cache及逐文件索引；本地配置推导类型修正后通过，不热改远端三文件。终态/无副本/四分区权限/hash重查后同冻结源唯一续提1712995，01:24:35→01:24:38，排队3秒，RUNNING，gpu_5090/8CPU/1h。原始/失败/旧fullgrid不删除或重提，主报告/复现/入口/sources同步。

## 2026-10-19 用户豁免材料改进，恢复实际数值工作

- 00:29：v2/job1712863失败于包装漏转发Plan，44秒，无新数值资格，完整30720字节归档/子日志解包保留；v3另存修复接口并全域小闭合子集，重查旧终态/无副本/四分区权限/hash后唯一提交1712866，00:29:17→00:29:19，排队2秒，已RUNNING。主报告/复现/逐文件索引/sources同步，所有旧包未热改。

- 00:27：1712859于00:24:09 FAILED(1:0)，首节点后cuFINUFFT setpts报错，完整归档/安全解包保留。另建v2按独立变换行分批、加GPU小闭合，不改原方程/精度/采样。旧终态/无副本/四分区权限/hash全部重查才唯一提交1712863，00:26:53 PENDING；进度文件未创建导致日志读取非零不作新提交依据。新增四文件逐项索引、报告/复现/sources同步，原失败不覆盖。

- 实际唯一提交1712859，00:20:35→00:20:42启动、排队7秒；00:22:44确认RUNNING。旧终态/无副本/四分区/test-only/依赖与部署hash通过，公共5090空15、公共4090空0、两HP拒绝，新三文件冻结未改。后台0-6已更新到新分支和材料豁免，正常运行静默、有可行动续块/后续开发则推进。新增本地只读verify_results.py并登记，尚未实际验收新数值结果。

- 用户先明确材料跳过/旧设置，再批准全谱补验及后续阶段，并询问低NA生成设计。新建nominal_qualification独立版本：30项全谱补验，旧完成分支不续提；本地AST通过，部署操作与状态独立回执，不把提交/代码存在当科学资格。
- 新增低NA设计页：扩展源焦面准直→光阑→反射中继→样品，明确源角展宽、收集NA、有限孔径衍射和相对通量/多模式收敛；尚无实际OAP处方复场验证。主报告、入口、复现、逐文件索引、sources同步，保留全部历史材料失败。

## 2026-10-18 09:24 商品光刻胶来源适用范围

- 核查MicroChemicals原厂说明第1页明确的Cauchy可见区限制，未采用其外推构造200nm输入；仅来源文本核查，无新代码、数值表、作业或资格放行，主报告及sources同步。

## 2026-10-18 08:24 剩余资格证据账本

- 主报告补充闭合、全谱空间网格、采样积分/窗口/返回、两基线仪器加密与材料边缘的适用范围及缺项；重读既存报告，不新造数值。新材料须独立冻结并复核，整体0–1仍未放行，无新提交或科学源码修改；入口、复现与来源同步。

## 2026-10-18 08:16 原文访问缺项确认

- Roychowdhury2020登记PDF入口实为购买/摘要网页，未得到全文及完整参数；没有购买、绕过限制或联系作者。请求用户如有学校权限可提供全文/补充数据，其他安全资格工作可继续；未伪造材料表或放行2–6，无新作业。

## 2026-10-18 08:06 新PMMA来源访问审计

- 找到报告191–1688nm的Roychowdhury2020来源，实际保存出版社Crossref元数据与摘要、PDF入口及AIP403证据；新增有界访问脚本已本地执行并逐文件索引。尚未取得原始n/k或振子全参数，未从摘要造表、未提交科学作业或放行。下次核查已登记公开PDF和补充材料，不重复旧fullgrid。

## 2026-10-18 07:56 材料候选原始图核对

- 新增并实际运行review_chen.py，保存原PDF/来源hash/环境/命令和Poppler渲染回执；视觉核对第6页Fig6/7。短波曲线靠近/交叉、k轴粗，不能直接当精密边缘表或取k精确零，未替换材料输入。索引/来源/复现同步，阶段0–1未放行，无新GPU作业或冻结核修改。

## 2026-10-18 07:47 阶段1边缘来源筛查

- 全谱空间审计完成后不再提交/轮询旧批次；筛查原始材料来源，确认Chen/Lee2000机构全文有纯MMA配方E及190–900nm研究。尚无原始数值表或误差，未把图/近零k当精确输入或拼接Hong表；另一193nm论文出版社访问失败，未导入常数。仅更新来源与后续资格路径，整体0–1未放行，2–6未执行，无新增代码。

## 2026-10-18 07:37 全谱空间审计全部完成

- 1708536 COMPLETED(0:0)，排队24秒、运行18分36秒；pending为空，无第九块。84,613,120字节完整归档下载/安全长路径解包，十二组全谱、六配对、12×643节点缓存和终态日志本地核验通过。
- 最后lower_edge配对差7.109866732912806e-6，全部配对低于原2e-5；仅六固定点的加密空间全谱检查，不代表全bounds、默认512核或实材/实机精度。阶段0–1整体未放行，转向剩余阶段0边界整理和阶段1材料资格，不执行2–6。未改冻结源或删除资料，后台整体任务未结束。

## 2026-10-18 07:08 第七块回收及第八块续提

- 07:08:48确认1708536 RUNNING，Start07:08:18、实际排队24秒，节点wqd10nbj04g1；跟查一次SSH失败保留后重查成功，未重提。

- 1708488 COMPLETED(0:0)，排队27秒、运行51分53秒；82,001,920字节完整归档下载/安全解包及十一组谱/五配对/缓存核验通过。最后lower_edge:3072连续456节点至483.375nm，内部截止非科学失败。
- 两次前置SSH255均未产生新回执，重查旧终态/无副本/四分区权限/四项hash后唯一续提1708536，chunk008、gpu_5090/8CPU/1小时；07:08:04 PENDING(Priority)。冻结科学核/固定output不变，整体0–1未放行。

## 2026-10-18 06:45 第十一组完整谱读回

- 1708488正常运行约37分钟；science_20261018_064433实际取回/核验十一组完整谱，新增lower_edge:2048留出通过。配对仍5/6，最后3072待完成；未改核或重提，整体0–1未放行。

## 2026-10-18 06:25 第五组全谱空间配对通过

- 1708488仍RUNNING约17分钟；zero_tilt:3072完整谱及17留出取回读回通过。2048→3072全谱最大差1.761360068353035e-6通过原2e-5，累计10/12任务、5/6配对，余lower_edge。科学快照science_20261018_062435本地保存并验证；未改核、未重提，0–1仍未放行。

## 2026-10-18 06:07 第六块回收及第七块续提

- 06:08:21确认1708488已RUNNING，06:08:09启动，排队27秒，节点wqd10nah09g5，保持单副本。

- 1708384 COMPLETED(0:0)，排队13秒、运行52分31秒；69,498,880字节完整归档取回、安全长路径解包与全谱/缓存读回通过。9/12任务、4/6配对，zero_tilt:3072缓存621节点至586.5nm，内部截止不是科学失败。
- 首次续提前置SSH255停止且无新回执，重查旧终态/无副本/四分区权限及四项hash后唯一提交1708488，gpu_5090/8CPU/1小时；06:07:49确认PENDING(Priority)。同版本固定output，未改源、未删除资料；0–1仍未放行。

## 2026-10-18 05:35 第九组完整谱读回

- 1708384正常运行约28分钟；zero_tilt:2048完整谱取回、轴/有限性/hash/17留出读回通过。累计9/12任务、4/6配对，仍无整体放行。首次归档遇运行中progress文件替换失败，原证据保留、重取成功。未改核、未重提，终态完整缓存待本块结束回收。

## 2026-10-18 05:07 第五块回收与第六块续提

- 05:07:13确认1708384 RUNNING，Submit05:06:44、Start05:06:57，实际排队13秒；保持唯一运行副本。

- 1708343 COMPLETED(0:0)，排队13秒、运行51分57秒；完整58,142,720字节归档取回/安全长路径解包/八组全谱及四配对复核通过，zero_tilt:2048缓存177节点至309nm，内部截止待恢复。
- 旧终态/无活跃副本/四分区权限/本地远端四项hash全部核查后，同冻结版本唯一续提1708384，gpu_5090/8CPU/1小时，独立chunk006回执；16个Python语法通过，未热改或删除资料。科学8/12任务、4/6配对通过，0–1未整体放行，2–6未执行。

## 2026-10-18 04:55 第四个全谱空间配对

- 1708343仍RUNNING；interior_B:3072完整谱及留出取回读回通过，2048→3072全谱差6.7592334570543144e-6通过2e-5。science_20261018_045439核验八组全谱/四配对，累计8/12任务、4/6配对通过；余zero_tilt/lower_edge。未改科学门槛或源码、不重复提交；0–1仍未整体放行。

## 2026-10-18 04:25 例行单谱读回

- 1708343仍RUNNING；新增interior_B:2048完整五路谱取回并核验轴/有限性/hash及17留出（最大1.9543668855481755e-7）。累计7/12任务，配对仍3/6，无新资格放行或提交；更新科学快照索引、复现和阶段记录，未改源码。

## 2026-10-18 04:05 第四块终态回收

- 04:08:46再次确认1708343 RUNNING，Start04:08:18，排队13秒，节点wqd10nah10g5。跟查SSH失败仅记UNKNOWN，再查成功，未重复提交。

- 04:08:05成功唯一续提1708343（gpu_5090/8CPU/1小时），chunk005独立回执；04:08:10 PENDING/Priority。两次前置SSH失败无提交，确认无回执后重查旧终态/无活跃副本/四分区权限/部署hash全部成功才提交，冻结源不变。

- 1708259 COMPLETED(0:0)，排队27秒、运行52分35秒，累计6/12任务、3/6配对通过。46,561,280字节完整归档及该job日志已回收，长路径解包与全谱/缓存本地读回通过；interior_B:2048缓存434节点至469.625nm，内部截止待恢复。首次连接失败记UNKNOWN后第二次确认终态，不重提或热改，不删除。0–1仍未整体放行，2–6未执行。

## 2026-10-18 03:45 第三个全谱空间配对

- 1708259仍RUNNING，新增interior_A:3072完整谱取回science_20261018_034434并读回；形状5×20001、轴/有限性/hash/17留出通过，两网格全谱差3.518761202192522e-6低于2e-5。累计6/12任务、3/6配对通过；完整缓存留待终态，不迁移、不重复提交、不改门槛或运行源码。主报告、复现与来源同步。

## 2026-10-18 03:06 第四块唯一续提

- 03:06:32再查已RUNNING，03:06:09启动，排队27秒；保持唯一运行副本。16个本地Python语法检查通过。

- SSH255前置失败未提交；随后旧终态、squeue空活跃列表、四分区、test-only与四项部署hash全部成功后，resume_chunk_v2.py实际提交1708259，gpu_5090/8CPU/1小时，chunk004独立回执。03:06核实PENDING(Priority)，尚无启动时间。只读scontrol备选也确认同job；备选local_squeue SSH失败保留，不据未知状态重复提交。新增备选探测本地代码、索引、来源与复现已同步，科学门槛不变、0–1未整体放行。

## 2026-10-18 02:55 续提超时细分

- 原8秒合并检查再次超时；独立本地resume_chunk_v2.py拆分前置查询，旧1708188终态立即成功，squeue活跃列表30秒仍124。只读解析探测返回/usr/bin及/bin；尚未证明替代查询可用。没有创建chunk004回执或实际提交，不冒充排队、不重复副本。15个本地Python语法通过，四项实际部署hash不变；两新增本地运维文件及证据/索引/复现已同步。科学仍5/12任务、2/6配对，不签发0–1。

## 2026-10-18 02:45 第三块完整终态

- 第四块前置资源/活跃任务查询两次返回124超时，停止于实际提交前，chunk004回执不存在。未把UNKNOWN当PENDING或无活跃副本；没有新实际提交，留待下一次有界完整核查后继续。

- 1708188 COMPLETED(0:0)，排队24秒、运行52分37秒；累计5/12任务完成、余7，2/6全谱配对通过。35,819,520字节完整归档取回、安全长路径解包、五组全谱及643×5/55节点缓存本地读回通过；interior_A:3072内部截止待续。没有热改或删除资料，0–1未整体放行，2–6未执行。

## 2026-10-18 02:25 上边界全谱空间配对

- 1708188仍RUNNING，无重复提交/迁移。轻量科学快照science_20261018_022459已本地验证四组完整谱形状/轴/有限性/hash及留出；新增upper_edge两网格全谱差9.632587524621705e-6通过原2e-5。当前4/12任务、2/6全谱配对通过，0–1仍未整体放行；完整缓存/终态日志待该块完成回收。使用已有保存入口，无源码修改或文件删除。

## 2026-10-18 第三块续提与终态回收

- 01:50:36实时确认1708188 RUNNING，实际排队24秒；第一次SSH状态失败记UNKNOWN，第二次确认，不重提。13个本地Python语法通过，4项冻结部署hash保持不变。

- 1708056 COMPLETED(0:0)，排队25秒、运行52分39秒；3/12全谱任务完成、余9。完整归档23,838,720字节取回并安全长路径解包；三组全谱形状/轴/有限性/留出/hash及643/643/643/273缓存节点校验通过。首个大倾角完整全谱2048→3072最大差1.104918868743976e-5，低于原2e-5，不代表整体0–1通过。
- 前置SSH255、资源表不一致均未提交；无新回执后重新完整核查旧终态/无副本/四分区/test-only/部署hash，仅续提1708188，gpu_5090/8CPU/1小时，独立chunk003回执，同冻结源/固定output。没有删除资料或运行中热改。新增download_archive.py及实际结果/复现/逐文件索引同步；材料UV边缘仍未放行，2–6未执行。

## 2026-10-17 20:32 再次检查HP访问

- 按用户要求只读复查：hp_5090默认/指定hp5090账户试检均被Lua提交规则拒绝（Unspecified error，根因未明），hp_4090默认/指定hp4090均为Invalid account or account/partition combination。公共gpu_5090无提交试检通过；现场空闲10卡，hp_5090空闲17卡，不能把可见资源当成HP权限成功。
- 未创建/取消/迁移真实作业，未修改技能或策略。完整本地代码、逐命令输出、返回码与时间保存在hp_access_recheck_20261017/20261017_203129_643789/，复现入口check.py；test-only试算Job号/预计时间不当成实际提交或队列时长。

## 2026-10-17 按用户要求扩展四分区与安装技能

- 同时候选gpu_5090/hp_5090/gpu_4090/hp_4090，有空闲且账号检查通过才选择；型号限定也查询对应gpu/hp。5090=8CPU、4090=6CPU，单GPU/网页1小时不变。等待约30秒复查，运行中不换，条件取消PENDING且确认CANCELLED后才重提；UNKNOWN不冒充排队，不并行重复，转交回执按原job和目标分区唯一保存。
- 项目策略、两网页桥接/API/文案、AGENTS.md及安装paratera-gpu-simulation技能的说明、参考、模板、示例和实际helper同步修改；skill-creator规范校验通过。新9项选择测试、5项helper、7项查询worker、5项归档回归、两页10/16条资源路由和离线GET均通过；受保护科学函数AST不变。源码前后快照、完整哈希及复现命令保存在four_partition_policy_20261017/，分析索引逐文件同步。
- HP并未假称可用：分区限制为hp5090/hp4090专用账户；无账户/指定账户无提交试检未过，公共gpu_5090对照成功。现场hp_5090空闲7卡仍返回slurm_job_submit_lua，hp_4090报告Invalid account or account/partition combination；保留证据待账号/平台规则解决，运行时重新试检而非永久排除。初次试检超时及快照目录冲突拒绝覆盖的失败保留；未提交真实新job、未迁移1707459，网页需用户空闲重启加载。

## 2026-10-17 授权清理历史/失败/网页残余并加入本地留存

- 最终复查（16:41:44+08:00）：5,950个清单目标全部逐文件清理，远端剩余0；/vast个人quota使用467 MiB／1024 MiB，home可用905,609,216字节，SSD可用1,055,952,896字节，run01可用320,648,974,336字节。源码目录、wheels、必要input.npz与有效资格目录仍存在。清理前备份与回执完整本地保留，可恢复；仅剩1707459存储验证作业PENDING，尚无GPU报告。
- 用户明确授权历史V18及以前数据、当前失败结果与网页残余清理，保留源码、环境依赖、必要输入、成功当前结果和V19/V20数据。本地完整tar已校验5,950个目标文件、2,537,866,489逻辑字节；远端每次只发送一个明确文件请求，核对大小/mtime/SHA后删除并收妥回执，不删除目录。本地原始资料未删除；实际完成数量/释放空间以维护目录 journal 与 postcheck 为准。
- 1700973失败产物（含前三配置/双seed/部分节点）进入完整本地归档。此后旧v3不能继续依赖已清远端PRIOR路径；恢复前必须核对本地归档并恢复同算例缓存，禁止把旧解作其他盲反演初值。未新增第三阶段结果或降低门槛。
- 新路径 `/data/run01/scxl838` 登录节点写入/fsync/读回通过；只提交一个4090/1分钟存储作业1707459。16:38:37查询仍PENDING/Priority，GPU节点和跨节点读回尚未通过；动态预计开始时间不是排队实测时长。
- 两网页增加本地完整归档/哈希闭合后单文件清理；配额命令失败与SSH连接失败分开。7+5项本地测试、10/16条资源路由与离线GET通过；两个专用文件真实SSH归档/清理通过，但不是科学作业认证。受保护科学脚本/装配/验证函数AST不变。前后源码、完整哈希、环境、备份与测试证据在 `storage_maintenance_20261017_161540/`；旧服务需空闲重启，不强制中断用户任务。

## 2026-10-17 新一轮系统真实性完善计划（待确认，未执行）

- 按用户要求核对 notes.md 第16节、第三阶段既有数值资格及材料接口，新增 [[04_Experiments/System_Realism_Upgrade_Plan_20261017]]。分阶段列明基线数值门槛、材料/非均匀膜、低NA照明/相干模式、45°分光镜/RF/Ghost、真实接收与ILS/波长标定、噪声/曝光漂移，以及建议补充的全链路盲验证与误差预算。
- 照明NA与既有接收NA分开；实测/文献/设计/假设输入分开；单因素后交互、盲反演与双类seed、模块关闭回归和数值收敛要求明确。资料不足不冒充实际整机或实测ensemble。
- 仅新增计划知识文档，未修改仿真代码、启动数值计算或提交新作业。执行与接入网页均待用户确认。

## 2026-10-17 远端数据空间盘点供用户筛选

- 全程只读清点 /vast/scxl838、/data/home/scxl838，并追踪明确个人符号链接目标 /data/run01/scxl838、/ssd/scxl838。报告与完整脚本/原始证据保存至 remote_storage_inventory_20261017_160513/，没有清理或移动文件。
- /vast主占用为多ROI项目514.12 MiB与V18历史数据483.65 MiB；home主要为gpu_acc501.24 MiB、V18倾角输入361.08 MiB和NVIDIA缓存104.61 MiB。当前stage3失败产物31.30 MiB仍用于恢复，离线wheels177.53 MiB仍是依赖来源。
- 241.81 MiB历史tar再次核验与本地备份哈希一致，是供用户判断的单文件候选，尚未删除。其他数据不因历史版本号或同名目录就视为可删/重复。
- 重要修正：run01目录df显示300 GiB总量、约298.63 GiB可用；不能继续笼统认为远端所有个人路径都满。home与SSD各1 GiB视角已满；run01可作为新输出候选，但本次未写入、未迁移，保留策略与计算节点写入条件待核实。

## 2026-10-17 将有界实时 SSH 查询接入两个 GPU 网页

- 根据用户批注，将命令行验证过的单连接/实时输出/30秒超时与未知状态分离设计，接入 8768 已知膜层和 8769 未知膜厚网页的实际远程 worker。新增共享 web_ssh_status_v2.py，保留修改前四份源码和交付快照，未热改运行中网页或物理模型。
- 同次查询采集 sacct/squeue/进度及日志尾部；记录实际 Slurm 时长和动态预计时间，失败为 unknown/submitting_unknown，不假称排队。保留回执核对、单副本资源转交、设备门槛与 SCP 完整结果回收流程。
- 7 项离线回归通过，两网页原资源/路由测试分别覆盖10/16路径，两个离线 Flask GET 测试通过；原生成脚本、科学装配和输入验证函数 AST 不变。没有 SSH/提交/仿真或网页真实远程端到端测试，用户后续自行测试。代码索引逐文件更新，说明和证据位于 web_ssh_upgrade_20261017/。

## 2026-10-16 SSH 状态查询延迟定位与修复

- 原始 -vv 分段记录表明一次连接在公钥认证完成后、会话通道 open confirmation 前等待约 11.45 秒；另一连接总耗时 1.216 秒。定位阶段，不强行断言平台内部具体根因；旧查询未计时，无法回溯其全部延迟。
- 确认旧查询脚本三次串行 SSH、每次 90 秒及 stdout 缓冲的实现问题，且旧查询最终已落盘完成状态，我未及时取回展示。新增本地独立 `work/04_results_and_datasets/ssh_status_diagnostics_20261016_v1/check_fast.py`，单连接、实时输出、逐命令超时、30 秒总期限、UNKNOWN 与排队严格区分；首轮实测 1.541 秒返回完整状态与 PASS。
- 4090 作业 1706366 实际排队 2 分 29 秒，运行 10 秒，COMPLETED(0:0)，GPU_PROBE_PASS。未修改用户 SSH 配置、仿真或远程数据。旧脚本及失败证据保留。

## 2026-10-16 22:02 4090 队列实投与旧 5090 结果回收

- 用户明确要求试投 gpu_4090；先核实旧 5090 作业 1705862 已 COMPLETED(0:0)，回收日志证实 RTX5090 CUDA 1 KiB 显存往返检查 PASS。实际排队 45 分 47 秒、运行 13 秒，先前约 23 小时仅为当时未实现的动态预估。
- 保存独立本地 `work/04_results_and_datasets/gpu_availability_probe_20261016_1554/v3_4090/`，以相同测试申请单卡、6 CPU、1 分钟，成功提交作业 1706366。22:02:29 查询 PENDING/Priority，预计当天 23:58 开始，等待约 1 小时 56 分钟；4090 运行验证未完成，保留队列，不并行重复。

## 2026-10-16 远程 GPU 队列实投检查

- 按用户要求和 paratera-gpu-simulation 技能，保留首次显式 --mem 被平台拒绝的脚本/错误，在独立 v2 修正资源声明后实际提交单 GPU 1 分钟诊断作业 1705862。
- 集群 15:56:58 查询为 PENDING/Priority；SubmitTime=2026-10-16 15:56:02，预计 StartTime=2026-10-17 15:15:00（+08:00），约等候 23 小时 19 分钟；预估可变，GPU 运行测试尚未通过，不能将成功提交视为 CUDA 可用证明。
- 本地完整脚本、回执、调度器日志与说明位于 `work/04_results_and_datasets/gpu_availability_probe_20261016_1554/`。未提交正式仿真、未删除文件；原存储阻塞仍在。

## 2026-10-15 FFT / NUFFT 插图独立复现

- 按用户指定，建立 `work/04_results_and_datasets/temp_reproduction_fft_nufft_20261015_112130/`，保存未改动原分析源码、完整输入、历史对照、运行包装器、环境与新结果。
- 实际重新执行 FFT/NUFFT 与寻峰绘图：新 PNG 及频谱 NPZ 与原文件 SHA256 一致；9 组数组、6 算例的寻峰数值差均为 0。不是复制原图作为新结果。
- 本轮仅复现已有无噪声光谱的后处理，没有重算上游光学正向模型。原件未改动。同步 notes.md、来源与代码索引的复现状态。

## 2026-10-15 本地代码与可复现交付准则

- 按用户要求，在根目录 `AGENTS.md` 新增强制规则：任务实际使用的完整代码、辅助脚本、配置及远程提交入口必须保存本地可追溯版本，并交付复现命令、依赖、输入输出路径、参数/种子及验证状态。
- 不扩大修改、运行或删除权限；不保存秘密信息，不将保存代码等同于成功复现。本次仅修改维护文档，未修改仿真代码或提交作业。

## 2026-10-15 第三阶段存储恢复准备

- 按 paratera-gpu-simulation 技能核实：个人 /vast 配额仍为 1024 MiB、使用约 1027 MiB；/data 可用约 3.2 MiB，无运行中作业。未续提。
- 将远程历史打包文件 `/vast/scxl838/v18_combined_in_spec_50_20260907/v18_in_spec_data_20260907.tar` 完整备份至 `work/04_results_and_datasets/remote_storage_recovery_20261015/`，253561344 字节，远近端 SHA256 同为 `91dfe77384a558b00fcdeda1d0b63b2fcf082c613d9b1988c0b4ac7403ba0523`。
- 此归档约 241.8 MiB，是解除 /vast 超额的具体候选；尚未删除任何远程文件，待用户确认单文件删除范围。另发现约 105 MiB NVIDIA 编译缓存，不等于科研结果；亦未删除。

## 2026-10-14 分析代码功能清单与持续维护规则

- 新增 [[05_CodeNotes/Analysis_Code_Function_Index]]：490个源文件、39分组，覆盖当前主线、历史版本、网页/部署入口及第三方示例副本；排除环境、缓存和编译产物。
- notes.md直接引用的11个Python源文件均在本地；明确区分本地持有源码、本地网页服务与远程GPU执行。
- 静态提取模块说明、函数/类、CLI、依赖及文件字面量；逐文件覆盖检查无遗漏、无重复，清点期间研究源码哈希未改变。没有启动新的数值仿真。
- 同步知识库入口、来源与notes索引；AGENTS.md新增“新增或实质修改analysis_code时，同次交付更新索引”的强制规则。未安装自动文件监控器。

## 2026-10-08 连续 pupil 与波长节点加密

- 新增隔离版本 `open_optics_accuracy_20261008`：保持原硬边照明及物理NA，改用连续圆pupil与矢量ROI积分，独立核查网格和窗口。
- 完成5→2.5→1.25→0.625 nm全波段节点加密任务及49个统一直接场留出检查；主要结果记录于 [[04_Experiments/OpenSource_Pupil_Spectral_Accuracy_20261008]]，以最终结果摘要为准。
- 保留NA=0.002、N512的空间失败；最差点追加N2048复核。未新增反演、未认证全参数范围，未自动替换旧网页内核。

## 2026-10-08 本地交互光谱参数网页

- 新增独立网页与 forward 适配：更改参数后生成二维空间或快速平行层光谱，保留严格 ILS 与现有材料/source/QE 口径；提供进度、取消、对照和 CSV/JSON/NPZ 下载。
- 完成默认二维全波段重算、修改膜厚/角度的二维窄波段计算、快速TMM、源数据保护及导出一致性检查；本机实测全波段二维约67.23 s、快速约1.44 s。
- 新增 [[04_Experiments/OpenSource_Spectrum_Web_20261008]]。明确本地服务、单空间相干模式、抽样数值门槛与无反演边界；未公网部署，未改写旧模型/历史结果。

## 2026-10-08 自建模型与开源库分工澄清

- 更新 [[组会汇报/notes]] 第2节并新增第12节，将本次架构明确为自建物理模型调用开源数值工具，列明专用光学包的对照职责。
- 区分TMM方法与tmm软件包；移除参照包后的可运行性为依赖判断，未进行卸载或无依赖版本测试。本次仅更新Markdown。

## 2026-10-08 光谱 FFT 与原始倒波长 NUFFT 对比

- 更新 [[组会汇报/notes]] 第11节，加入可复现步骤、四联图和结果；仅对已有平滑分支合成谱执行后处理。
- 复现100.213892 μm FFT格点峰；同预处理连续峰分别为原始q 100.221649 μm、重采样100.221794 μm，差约0.145 nm；未把约222 nm表观偏移归因于插值。
- 原始q采用梯形权重、q轴Hann和FINUFFT type3，独立直接求和核查约1.81e-13；未完成bounds/噪声覆盖或结构反演。

## 2026-10-07 组会讨论笔记精简与补充

- 更新 [[组会汇报/notes]]，合并重复的生成/反演与真值初始化说明，保留关键结果和未验证边界。
- 补入 ROI 法向能流、磁场等价量 U、腔返回路径相干叠加、有限光束与平面波分解、实际源模式和宽带谱干涉讨论；区分代码事实、标量估计与待验证建议。
- 本次仅修改 Markdown 与来源索引，未新增仿真、拟合或修改 work 数据/代码。

## 2026-07-16

- 新增 `work/01_simulation_models/01_Lumerical_Workflow/main_dynamic_v4.py`，保留 v2 不动；支持 `clean/low/medium/high/all` 四档可复现噪声数据生成。
- 噪声模型区分样本级系统误差与采集级随机误差：膜层 `n/k`、入射角、波长零点和调制幅值每个 NPZ 固定抽样一次；帧增益和反射率读出噪声随时间/像素变化。
- 四档实部折射率相对标准差为 `0/0.05%/0.2%/0.5%`，消光系数为 `0/1%/5%/10%`，角度为 `0/0.05/0.2/0.5 deg`；同时保存波长、振幅、增益和读出噪声配置及实际抽样值。
- v4 NPZ 增加名义/物理波长、名义/实际调制幅值、实际角度、材料扰动、frame gain、干净物理 1f 参考、裁剪比例和生成器版本等元数据。
- `py_compile`、CLI 和 mock StackRT 小规模保存链路已通过；真实四档运行因本机 `lumapi.FDTD(hide=True)` 报 `Session not found` 而未生成正式 NPZ，`work/04_results_and_datasets/dynamic_stackrt_lockin_v4/` 当前尚未建立。

## 2026-07-15

- ???? `wiki/` ? `../work/...` ????????????????????????? `0`???????????????? `work` ???
- ?? `wiki` ? `tmm_joint_inversion_lockin_v3` ????????????`sources.md` ???????????? `work/04_results_and_datasets/tmm_joint_inversion_lockin_v3_20260715_105659/`??????????? `...112455/`?
- ?? `Dynamic_StackRT_TMM_Single_Spectrum_20260713.md`??? `random_cavity_sweep_stackrt_tmm/` ? 30 ????????????????????????????????????????????
- ? `open_questions.md` ??????????v3 ??? `...105659/` ????????????????????????
- ???????`tmm_joint_inversion_lockin_v3_20260715_105659/` ????????? rerun ???????????????`random_cavity_sweep_stackrt_tmm/` ??????????????

- 更正 `tmm_joint_inversion_lockin_v2_20260714_165223` 的结论：v2 把仿真真值 `1000/30/10/40/40` 同时作为每种模式的首个优化起点和软先验中心，因此 rank 1 属于 oracle-assisted 局部闭环，不能作为未知参数反演结果。
- 核实排除真值起点后的最优随机起点 cost：I `1246.10`、D `1745.30`、joint `4203.66`，均远高于真值起点的 `2.83/6.28/10.11`；其余结果普遍偏离真值或落到 bounds，说明当前 8 起点 multistart 无法可靠找到正确解盆地。
- 更新 `Height_Modulated_Lockin_Joint_Inversion_Progress_20260714.md` 和 `height_modulated_lockin_observability.md`，撤回原 MAE 作为盲反演精度的表述，并把“真值隔离、增加起点、全局/分阶段初始化、有限幅值 forward model”列为 v3 必须修正项。
- 新增 `work/02_analysis_code/tmm_joint_inversion_lockin_v3.py`，保留 v2 不动；默认关闭先验，并保证 `EVALUATION_TRUTH` 只在全部优化结束后用于 benchmark 误差和起点审计。
- v3 为 I、D、joint 分别运行 Latin-hypercube 初始化的差分进化，population 为 80，再从每个模式的全局种群选取 32 个候选做局部 least-squares；三种模式不共享候选，避免通道信息串用。
- v3 使用有限幅值正弦 TMM 直接计算时间平均光谱和 `lockin_1f_X/A`，修正 `A=5 nm` 下静态光谱与中心差分的观测模型偏差。
- 最终结果保存到 `work/04_results_and_datasets/tmm_joint_inversion_lockin_v3_20260715_112455/`：I、D、joint 均为 `32/32` 成功、精确真值起点 `0`、边界结果 `0`，全部 rank 收敛到同一真值盆地。
- 新增 `wiki/04_Experiments/Simulation_Reports/TMM_Joint_Inversion_Lockin_v3_20260715.md`，记录算法、审计、rank 分布、结果和理想同模型闭环的适用边界。
- 更新 `wiki/sources.md`、根索引、方法索引和成果索引，加入 v3 代码与最终输出入口。

## 2026-07-14

- 新增 `wiki/04_Experiments/Simulation_Reports/Height_Modulated_Lockin_Joint_Inversion_Progress_20260714.md`，完整记录 StackRT 动态高度调制、1f/2f/3f 数字锁相、TMM 数值约定、I/D/joint 三组反演、参数同步问题和最终结果。
- 核实最终数据 `dynamic_spectra_20260714_161153.npz`：膜栈为 HSQ/PSS/SOC/TiO2 `30/10/40/40 nm`，空气腔 `1000 µm`，调制幅值 `5 nm`，数据尺寸为 `400 × 20000`。
- 核实 `tmm_joint_inversion_lockin_v2_20260714_165223` 已使用 `amplitude_nm=5.0`，并确认 v2 的 multistart 排序会把所有收敛结果排在未收敛结果之前。
- 记录最终三组结果：四层膜 MAE 分别为 I-only `0.695 nm`、D-only `3.439 nm`、joint `2.317 nm`；当前 joint 尚未优于 I-only。
- 明确当前主要限制：`I_meas` 是动态时间平均、`D_meas` 是有限幅值 1f 解调，而反演模型仍使用静态 `I(L0)` 与局部中心差分；在 `A=5 nm` 下存在可测的系统性 forward-model mismatch。
- 重写并更新 `wiki/03_Methods/Signal_Processing/height_modulated_lockin_observability.md`，修复损坏的 LaTeX，区分 `X_1f/A` 的有符号导数与 `R_1f/A` 的非负幅值，并补充有限幅值 forward model 要求。
- 更新 `wiki/index.md`、`wiki/sources.md`、`wiki/00_Knowledge_Flow/C_方法与Skill库.md` 和 `wiki/00_Knowledge_Flow/D_输出成果索引.md`，建立方法、来源、日志和结果之间的查询入口。

- 需要后续验证：
  - 用与数据相同的正弦调制和数字锁相过程构造有限幅值 TMM forward model。
  - 扫描 `A=0.5-10 nm`，比较非线性偏差、谐波比例、噪声收益和反演精度。
  - 在真值偏离先验中心、有噪声和无先验条件下重新比较 I/D/joint 的可观测性。

## 2026-07-13

- 从 `dynamic_spectra_20260708_112955.npz` 选取 `t=0`、空气腔长 `1000 µm` 的 StackRT 首帧光谱，与保持相同膜栈、材料参数、偏振和入射角的独立 TMM 做逐点对比。
- 新增 `wiki/04_Experiments/Simulation_Reports/Dynamic_StackRT_TMM_Single_Spectrum_20260713.md`，记录频率轴、复折射率符号约定、误差指标、适用范围和后续修正建议。
- 对齐 `f=3e8/lambda_nominal` 的实际频率及 StackRT 的 `n+ik` 衰减约定后，得到 `MAE=7.06e-13`、`RMSE=1.44e-12`、最大绝对误差 `1.29e-11`，确认该理想首帧的 StackRT 与 TMM 前向模型一致。
- 更新 `wiki/sources.md` 和 `wiki/00_Knowledge_Flow/D_输出成果索引.md`，加入本次动态光谱对比入口；原始 NPZ 继续留在 `work/` 且不纳入 Git。


## 2026-07-12

- ?? `work/` ? `wiki/`?????????????????????????? `../work/...` ?????
- ?? `work/03_ml_inverse_modeling/ML try/Residual MLP/` ????????????????? `wiki/04_Experiments/ML_Runs/residual_mlp_simple_pca_label_uncertainty_v3_20260706_160929.md`??? `1.0-3.0 nm` `gaussian_sigma_nm` ??? `more_feature + PCA100` ??????
- ?? `wiki/sources.md`?`wiki/00_Knowledge_Flow/D_??????.md` ? `wiki/05_CodeNotes/ML_CodeNotes/Residual_MLP_README.md`?? `label_uncertainty_v3` ????? `v2 -> v3 -> v4` ?????
- ?? `wiki/06_Issues/open_questions.md`??? `uniform_pm` ? `gaussian_sigma_nm` ??????? RMSE ??????????

- ???????
  - `label_uncertainty_v3` ? `label_uncertainty_v2` ?????????????????? train-noise RMSE?????????
  - `gaussian_sigma_nm`?`gaussian_sigma_nm_clipped` ?????????????????????????????????

## 2026-07-09

- 新增 `wiki/03_Methods/Acuitik_NanoSense_measurement_assessment.md`，整理悉识 NanoSense/NS-20/NS-Micro 的反射式膜厚测量原理、性能口径、应用案例证据，并结合当前多层膜与 FP 腔长解算需求给出适配判断。
- ?? `work/` ? `wiki/` ??????? `wiki/04_Experiments/Simulation_Reports/TMM_StackRT_Inverse_Validation_20260707_20260708.md`??? 2026-07-07 ? 2026-07-08 ? TMM ???robust ??? StackRT vs TMM mismatch ???
- ?? `wiki/04_Experiments/ML_Runs/residual_mlp_simple_pca_label_uncertainty_v4_20260707_011244.md`??? `?10 nm` ????????????/???????
- ?? `wiki/sources.md`?`wiki/00_Knowledge_Flow/D_??????.md`?`wiki/05_CodeNotes/ML_CodeNotes/Residual_MLP_README.md` ? `wiki/05_CodeNotes/STACK_simu_code_map.md`?????????????????????
- ??/?? 3 ??????????
  - `wiki/01_Projects/Thesis_Plan/??????????.md`
  - `wiki/06_Issues/GPT_Reviews/??????.md`
  - `wiki/sources.md` ?? `Test_repo` ????????????
- ?? `wiki/06_Issues/open_questions.md`??? `label_uncertainty_v4` ?????`A0_cavity_air` ?????????????????

- ???????
  - `label_uncertainty_v4` ? `?10 nm` ????????????????????????????
  - `A0_cavity_air` ? realistic ??????????????????????????


﻿# Log

## 2026-07-08

- 新增 `wiki/03_Methods/Signal_Processing/height_modulated_lockin_observability.md`，将“顶面高度调制 + 数字锁相 + `I(lambda)` 与 `dI/dz(lambda)` 联合反演”的方法沉淀为可复用流程。
- 在方法页中补充关键边界条件：单余弦 toy model 只能说明锁相导数提取，不能证明 `z` 与 `d` 可分；真实 HSQ/SOC/Hard Mask/Si 研究需使用带参考相位或外部 OPD 的 TMM/干涉 forward model。
- 更新 `wiki/00_Knowledge_Flow/C_方法与Skill库.md`，加入该方法页入口。

## 2026-07-06

- 巡检 `wiki/` 中的本地图片链接与显式 `work/...` 路径引用，当前未发现直接失效的本地图片或明确失效的 `work` 路径。
- 检查 `work/` 中新增说明性来源，确认 `Residual MLP` 新增标签不确定度扫描脚本与结果目录尚未回流到 `wiki/`：
  - `work/03_ml_inverse_modeling/ML try/Residual MLP/train_residual_mlp_simple_pca_label_uncertainty_v2.py`
  - `work/03_ml_inverse_modeling/ML try/Residual MLP/residual_mlp_simple_pca_label_uncertainty_v2_20260704_180311/`
- 新增 `wiki/04_Experiments/ML_Runs/residual_mlp_simple_pca_label_uncertainty_v2_20260704_180311.md`，整理 `1.0-3.0 nm` 标签不确定度扫描的配置、指标和结论。
- 更新 `wiki/sources.md`，登记本轮新增的 ML 训练入口脚本与运行结果目录。
- 更新 `wiki/00_Knowledge_Flow/D_输出成果索引.md` 与 `wiki/05_CodeNotes/ML_CodeNotes/Residual_MLP_README.md`，补上 `label_uncertainty_v2` 的知识入口。
- 更新 `wiki/06_Issues/open_questions.md`，补充需要后续人工确认的约束化问题与仓库根目录孤立 Markdown 占位文件问题。

- 需要人工确认：
  - 是否将 `label_uncertainty_v2` 的容差带指标上升为正式设计/验收口径。
  - 是否继续补充 `gaussian_sigma_1nm_clipped` 或更贴近工艺噪声分布的标签误差实验。
  - 根目录空白文件 `image 2.png.md` 是否属于误导入占位文件，后续是否需要整理归档。

## 2026-07-03

- 在当前仓库根目录建立 `work + wiki` 双层结构。
- 将主要研究资产按最终结构移动到 `work/`：
  - Lumerical 工作流 -> `work/01_simulation_models/01_Lumerical_Workflow/`
  - Zemax 工作流 -> `work/01_simulation_models/02_Zemax_Workflow/`
  - MATLAB 验证 -> `work/01_simulation_models/03_MATLAB_Validation/`
  - 机器学习反演 -> `work/03_ml_inverse_modeling/ML try/`
  - 0614 和根结果目录 -> `work/04_results_and_datasets/`
  - 通用说明和 Notion 导入素材 -> `work/05_reference_materials/`
  - 环境配置 -> `work/06_environment/04_Environment_Config/`
  - 遗留恢复脚本 -> `work/99_legacy_misc/新建文件夹/`
  - `.obsidian/` -> `wiki/.obsidian/`
- 移动过程中，两个大型 `.npy` 文件一度被 `git hash-object` 占用；等待 Git 进程退出后已补移动成功。
- 根目录旧空目录残留已处理；Notion 导入素材现位于 `work/05_reference_materials/Test_repo/`。
- 更新 `.gitignore`，忽略 `.npy`、`.joblib`、`.mat`、`.fsp`、`work/99_legacy_misc/empty_legacy_placeholders/data/`、`work/04_results_and_datasets/`、`.merge_tmp_v2/`、`cnn_dataset/` 和系统元数据，减少 Git 后台扫描大型研究产物。
- 将 `work/` 内知识型 Markdown 迁移到 `wiki/`：
  - 项目/博士方案进入 `wiki/01_Projects/`；
  - 材料与背景进入 `wiki/02_Literature/`；
  - 仿真、信号处理、倾斜入射方法进入 `wiki/03_Methods/`；
  - 仿真报告和 ML 训练报告进入 `wiki/04_Experiments/`；
  - prompt、README、ML 代码说明进入 `wiki/05_CodeNotes/`；
  - GPT 评审、复核意见和回复进入 `wiki/06_Issues/`。
- 按实际内容重组 `work/`：
  - `work/01_simulation_models/`：Lumerical、Zemax、MATLAB 验证；
  - `work/02_analysis_code/`：独立分析脚本；
  - `work/03_ml_inverse_modeling/`：ML 数据集、训练脚本和模型输出；
  - `work/04_results_and_datasets/`：历史结果、图、CSV/NPZ 输出；
  - `work/05_reference_materials/`：原始参考材料和非 Markdown 附件；
  - `work/06_environment/`：环境配置；
  - `work/99_legacy_misc/`：遗留脚本和旧空壳目录。
- `work/` 中剩余的 `._*.md` AppleDouble 元数据已移至 `work/99_legacy_misc/os_metadata/` 并改为 `.appledouble` 扩展名；当前 `work/` 下不再保留真正的 Markdown 文件。

## 2026-07-04

- 新增 `wiki/00_Knowledge_Flow/` 流程型入口，将现有知识库映射为“原始资料 -> 概念沉淀 -> 方法复用 -> 输出成果 -> 定期复盘”的闭环：
  - `README.md`：总控台；
  - `A_原始资料索引.md`：对应 `work/` 原始来源；
  - `B_概念沉淀库.md`：对应项目事实、理论概念、参数口径和实验结论；
  - `C_方法与Skill库.md`：对应可复用方法、流程、prompt 和代码说明；
  - `D_输出成果索引.md`：对应仿真、训练、方案和评审成果；
  - `定期复盘.md`：对应复盘节奏和回流检查表。
- 更新 `wiki/index.md`，将 `00_Knowledge_Flow/` 加入知识库入口和目录说明。
- 修正 `wiki/` 中因 `work/` 重组失效的路径引用：
  - 旧 `01_Lumerical_Workflow/...` 引用已改为 `work/01_simulation_models/01_Lumerical_Workflow/...`；
  - 旧 `01_Lumerical_Workflow/ML try/...` 引用已改为 `work/03_ml_inverse_modeling/ML try/...`；
  - 旧 `work/outputs/...` 引用已改为 `work/04_results_and_datasets/...`；
  - 移动后的仿真报告图片链接已改为指向 `work/` 中实际图片文件。
- 验证结果：
  - 本地图片链接 8 个，缺失 0 个；
  - 明确的 `work/...` 代码路径 75 个，缺失 0 个；
  - 模板型路径 26 个保留为说明用途，例如带 `YYYYMMDD` 或示例输出文件名的路径。
- 将 Notion 导入的 `每周组会讨论.md` 从 `wiki/01_Projects/Thesis_Plan/` 移动到 `wiki/06_Issues/`，按问题跟踪和讨论记录归档。
- 新增 `wiki/01_Projects/研究方向困难与下一步计划.md`，基于 `组会.pdf`、`每周组会讨论.md`、ML 训练报告和方案评审文档，总结当前研究方向、关键困难点和下一步行动建议。
- 新增 `wiki/01_Projects/先验约束与调制增强研究方案.md`，将最新组会约束落实为可执行研究方案：顶面高度先验误差按 `<=10 nm`，膜层厚度先验按工艺百分比扰动，并补充 spin coating、ALD/PEALD、PVD/溅射和椭偏仪相关引用。

## 2026-07-06

- 使用 Acuitik 薄膜反射率计算器网页 API 计算 `HSQ / PSS / SOC / TiO2(or HfO2) / Si substitute` 的 400-800 nm 垂直入射反射谱；输出 CSV、PNG 和 JSON 摘要到 `../work/04_results_and_datasets/acuitik_reflectance_20260706/`，并新增记录页 `wiki/04_Experiments/Simulation_Reports/Acuitik_Reflectance_Calculator_20260706.md`。
- 按“网页内置材料优先”口径补算 Acuitik 替代栈 `SiO2 / Acrylic / Acrylic / Al2O3 / Si`；输出到 `../work/04_results_and_datasets/acuitik_reflectance_20260706_builtin_substitutes/`，并在同一记录页标注 TiO2/HfO2 在该网页材料库中均由 Al2O3 替代。
- 对 `1 mm` 空气腔效应做本地 TMM 高分辨率测试：仅加入空气层不会改变反射率强度；加入弱 SiO2 参考层后出现约 `0.18 nm` 周期的密集条纹，并说明 Acuitik 默认 `500` 点扫描会欠采样。结果保存到 `../work/04_results_and_datasets/acuitik_reflectance_20260706_1mm_air_gap/`。

## 2026-07-17

- 新增 `wiki/04_Experiments/Simulation_Reports/TMM_Joint_Inversion_Noise_Comparison_20260717.md` 及配套 PNG，对比 clean、low、medium、high 下 I-only、D-only、Joint 的 Air 和四个膜层绝对误差。
- 已核对四个结果目录与输入等级一一对应；图中 Air 误差统一从 μm 转为 nm，另给出四膜层平均绝对误差。
- 当前单次 realization 中误差不随等级严格单调，且多组膜厚结果触及 bounds；正式鲁棒性结论仍需多随机种子统计。
## 2026-07-18

- 巡检 `work/` 与 `wiki/`，继续保持 `work/` 只读；本轮未发现失效的本地图片链接，也未发现失效的显式 `../work/...` 路径引用。
- 新增 `wiki/04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V5_Noise_Ablation_20260717.md`，回流 `main_dynamic_v5.py`、`tmm_joint_inversion_lockin_v4.py`、`dynamic_stackrt_lockin_v5/` 与 `tmm_joint_inversion_lockin_v4_20260717_182843/analysis_report.md` 的关键结论。
- 新增 `wiki/04_Experiments/Simulation_Reports/High_Speed_Static_Spectral_Inversion_v1_20260717.md`，沉淀 `high_speed_static_spectral_inversion_v1` 的独立项目说明、当前速度量级与 `100 Hz` 差距。
- 更新 `wiki/sources.md` 与 `wiki/00_Knowledge_Flow/D_输出成果索引.md`，补上上述两组来源和知识入口。
- 更新 `wiki/06_Issues/open_questions.md`，补充 V5 噪声统计、波长轴 nuisance 参数以及高速静态基准后续优先级这三类待人工确认问题。
- 补修 `wiki/04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_Lockin_v3_20260715.md` 中两处已失效的旧结果截图引用；因原 `112455` 输出目录不存在，改为保留文字说明而不继续嵌入死链。

## 2026-07-21

- 巡检 `work/` 与 `wiki/`，继续保持 `work/` 只读；本轮显式 `../work/...` 路径失效 `0`，wiki 本地图片失效 `0`。
- 发现 `work/04_results_and_datasets/tmm_joint_inversion_lockin_v4_20260720_222609/` 与 `tmm_joint_inversion_lockin_v4_20260720_215149/` 两个新增结果目录尚未回流到知识层；新增 `wiki/04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V5_I_Only_Noise_Matrix_20260720.md`，整理其 `I-only` 误差矩阵、与 2026-07-18 `joint` 结果的关系，以及 `.xlsx` 导出文件的用途。
- 更新 `wiki/sources.md` 与 `wiki/00_Knowledge_Flow/D_输出成果索引.md`，补登记上述 `I-only` 目录、对照用 `joint` 目录和矩阵导出文件。
- 更新 `wiki/06_Issues/open_questions.md`，补充输出目录复跑策略、`I-only` vs `joint` 成对对照，以及矩阵表长期汇总口径三类人工确认问题。


## 2026-07-24

- 巡检 `work/` 与 `wiki/`，继续保持 `work/` 只读；本轮新增并回流的重点来源为 `high_speed_static_spectral_inversion_v2/` 以及 `static_stackrt_v6` / `tmm_joint_inversion_lockin_v6_20260721_164459/`。
- 新增 `wiki/04_Experiments/Simulation_Reports/High_Speed_Static_Spectral_Inversion_v2_20260722.md`，整理 v2 在 `Angle` 扩维后的 pycma/IPOP CMA-ES smoke 结果与速度瓶颈。
- 新增 `wiki/04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_I_Only_Noise_Matrix_v6_20260721.md`，整理 `static_stackrt_v6` 与 `tmm_joint_inversion_lockin_v6_20260721_164459` 的 16 个静态 `I-only` case，并记录 `wavelength` / `combined` 仍最脆弱。
- 更新 `wiki/sources.md` 与 `wiki/00_Knowledge_Flow/D_输出成果索引.md`，补登记 v2 与 v6 的来源入口。
- 更新 `wiki/06_Issues/open_questions.md`，补充 v2 后续算法路线、v6 多 realization 需求，以及 v3 缺失结果目录的处理口径。
- 将 `wiki/sources.md` 与 `wiki/04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_Lockin_v3_20260715.md` 中对 `tmm_joint_inversion_lockin_v3_20260715_112455/` 的表述改为存档口径，不再视为活跃 `work/` 来源。
- 本轮显式 `../work/...` 路径失效 `0`，wiki 本地图片失效 `0`。

## 2026-07-27

- 巡检 `work/` 与 `wiki/`，本轮未发现 2026-07-24 之后新增或更新的 Markdown、README、report、manifest、summary 类说明文件。
- 确认当前最新已沉淀来源仍以 `high_speed_static_spectral_inversion_v2/`、`static_stackrt_v6/`、`tmm_joint_inversion_lockin_v6_20260721_164459/` 为主，本轮无需新增实验知识页。
- 更新 `wiki/sources.md`、`wiki/00_Knowledge_Flow/D_输出成果索引.md` 与 `wiki/04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_Lockin_v3_20260715.md`，继续维持 v3 缺失目录的存档口径，不再把该目录登记为活跃 `work/` 来源。
- 更新 `wiki/06_Issues/open_questions.md`，保留“是否存在未入库的新说明文件”“v3 缺失目录是否正式视为历史存档”“是否对最近乱码段落做 UTF-8 清洗”三类待确认问题。
- 本轮显式确认失效来源 `1` 项：`../work/04_results_and_datasets/tmm_joint_inversion_lockin_v3_20260715_112455/`；wiki 本地图片失效 `0`。

## 2026-07-30

- 巡检 `work/` 与 `wiki/`，继续保持 `work/` 只读；再次确认 2026-07-24 之后没有新增 README、report、manifest、summary 等说明性来源文件。
- 现有最新知识入口仍以 `high_speed_static_spectral_inversion_v2`、`static_stackrt_v6`、`tmm_joint_inversion_lockin_v6_20260721_164459` 和 v3 存档页为主，本轮无需新增实验知识页。
- 清理并重写 `wiki/sources.md`、`wiki/log.md`、`wiki/00_Knowledge_Flow/D_输出成果索引.md`、`wiki/06_Issues/open_questions.md` 中 2026-07-21 至 2026-07-27 的乱码段落，避免失真内容继续累积。
- 更新 `wiki/04_Experiments/Simulation_Reports/High_Speed_Static_Spectral_Inversion_v2_20260722.md` 与 `wiki/04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_I_Only_Noise_Matrix_v6_20260721.md`，恢复标题、结论、来源路径和待确认事项的中文可读性。
- 本轮核验结果：新增说明性来源 `0`；wiki 本地图片失效 `0`；需要继续人工确认的重点仍是 v3 缺失目录口径、v6 多 realization 与更早历史乱码是否专项清洗。

## 2026-08-02

- 巡检 `work/` 与 `wiki/`，继续保持 `work/` 只读；确认自 2026-07-30 之后没有新增 README、report、manifest、summary、说明性 Markdown 或新结果说明页需要回流。
- 现有最新知识入口仍以 `high_speed_static_spectral_inversion_v2`、`static_stackrt_v6`、`tmm_joint_inversion_lockin_v6_20260721_164459` 和 v3 存档页为主，本轮无需新增实验知识页。
- 更新 `wiki/sources.md`、`wiki/00_Knowledge_Flow/D_输出成果索引.md`、`wiki/06_Issues/open_questions.md` 与本页，补写本轮巡检结论，并维持 v3 缺失目录的存档口径。
- 本轮核验结果：新增说明性来源 `0`；wiki 本地图片嵌入核对 `1` 项、失效 `0`；未发现新的需要立即修复的失效路径。
- 需要继续人工确认的重点仍是 v3 缺失目录是否需要重建、v6 是否补多 realization，以及更早历史乱码是否单独做 UTF-8 清洗。

## 2026-08-05

- 巡检 `work/` 与 `wiki/`，继续保持 `work/` 只读；确认自 `2026-08-02T06:01:55Z` 之后没有新增 README、report、manifest、summary、说明性 Markdown 或新的结果说明页需要回流。
- 复核当前活跃来源：`high_speed_static_spectral_inversion_v2/`、`static_stackrt_v6/`、`tmm_joint_inversion_lockin_v6_20260721_164459/` 均存在；缺失的仍只有历史 v3 目录 `../work/04_results_and_datasets/tmm_joint_inversion_lockin_v3_20260715_112455/`。
- 更新 `wiki/sources.md`、`wiki/00_Knowledge_Flow/D_输出成果索引.md`、`wiki/06_Issues/open_questions.md` 与自动化记忆，补写本轮巡检结论，延续“v3 缺失目录仅保留知识页存档、不视为活跃来源”的口径。
- 本轮核验结果：新增说明性来源 `0`；精确核对活跃来源 `3/3` 存在；wiki 本地图片嵌入核对 `16` 项、失效 `0`；未发现新的需要立即修复的失效路径。

## 2026-08-08 v7 物理噪声链与编码修复

- 正式运行完整性：Monte Carlo 360/360、Sensitivity 235/235、Reference 100/100，failures 均为 0。
- clean StackRT/TMM 闭环 RMSE 为 1.0552e-12。
- 当前主导项：ILS_only=258.594 nm、spectrometer_only=175.274 nm、all_combined=154.322 nm。
- 确认三个 runner 的报告模板和 13 份既有 Markdown 曾被写成连续问号。
- 已使用 UTF-8 Base64 传输加 Python 写入恢复模板，三个脚本通过 py_compile。
- 已根据每个结果目录自己的 CSV/manifest 重建 12 份 analysis_report.md，并重建 workflow 总分析报告；数值未重新计算。
- 已同步修复全部 v7 Wiki 页面和索引段落。历史非 v7 乱码保留待单独处理。

## 2026-08-12

- 巡检 `work/` 与 `wiki/`，继续保持 `work/` 只读；确认 `2026-08-08` 之后新增的说明性来源集中在 `tmm_joint_inversion_lockin_v8_20260811_144205/`、`tmm_joint_inversion_lockin_v8_20260812_094452/` 与 `tmm_compare_L_P_MAP_v1_final_20260812_113857/`。
- 新增 `wiki/04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_Single_Frame_V8_20260812.md`，总结 v8 六参数单帧静态反演与 `L_theta / P_fixed / P_theta_MAP` 参数化对比。
- 更新 `wiki/sources.md`、`wiki/00_Knowledge_Flow/D_输出成果索引.md`、`wiki/05_CodeNotes/STACK_simu_code_map.md`、`wiki/06_Issues/open_questions.md`、`wiki/index.md` 与 `wiki/00_Knowledge_Flow/C_方法与Skill库.md`，补齐 v8 的来源入口、代码入口和待确认问题。
- 本轮口径：`P` 参数化明显改善速度与稳定性，但在 `fit.stride=5`、反演端缺 `ILS`、`theta_deg` 定义变化三项问题关闭前，不把 v8 升级为正式精度基线。
- 已继续保持 `work/` 原始结果只读，仅在 `wiki/` 回流总结。

## 2026-08-15

- 巡检 `work/` 与 `wiki/`，继续保持 `work/` 只读；确认自 `2026-08-12T14:00:55+08:00` 之后没有新增 README、report、manifest、summary、说明性 Markdown 或新的结果说明页需要回流。
- 复核 v8 相关知识页时，发现 `wiki` 内部仍有旧路径 `tmm_joint_inversion_lockin_v8.py`；当前 `work/02_analysis_code/` 中实际脚本名为 `tmm_joint_inversion_v8.py`，本轮已同步修正 `sources.md`、`STACK_simu_code_map.md` 与 `TMM_Static_Single_Frame_V8_20260812.md`。
- 额外处理：重写 `wiki/sources.md`、`wiki/log.md` 与 `wiki/04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_Single_Frame_V8_20260812.md` 中 2026-08-12 的 v8 相关段落，恢复中文可读性。
- 本轮核验结果：新增说明性来源 `0`；本地图片显式失效 `0`；当前需要人工确认的重点仍是 v8 验收口径、`stride/ILS/theta` 三项高优先级问题，以及是否清理更早历史乱码段落。

## 2026-08-18

- 巡检 `work/` 与 `wiki/`，继续保持 `work/` 只读；确认自 2026-08-15 之后新增的说明性来源集中在 `smoke_tmm_joint_inversion_v9_*`、`tmm_joint_inversion_v9_20260817_182044/analysis_report.md` 和 `v8_v9_result_comparison_20260818/v8_v9_detailed_comparison_report.md`。
- 新增 `wiki/04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_Single_Frame_V9_20260817.md`，整理 `1 mm` 长腔单帧静态六参数反演的正式结果，并明确 `v9` 与 `v8` 不是单变量版本对照。
- 更新 `wiki/sources.md`、`wiki/00_Knowledge_Flow/D_输出成果索引.md`、`wiki/05_CodeNotes/STACK_simu_code_map.md`、`wiki/06_Issues/open_questions.md` 与 `wiki/index.md`，补齐 v9 的来源入口、代码入口和待确认问题。
- 本轮口径：`v9` clean 基线仍可闭环，但 `absolute_accuracy_medium/high` 与 `combined_medium/high` 已显示校正后波长残差是 `1 mm` 腔主导风险；在收紧残差口径或引入带先验的波长 nuisance 参数前，不把 v9 结果写成已可用的长腔精度结论。
- 本轮核验结果：新增说明性来源 `5`；wiki 本地图片嵌入核对 `16` 项、失效 `0`；未发现新的显式 Markdown 路径失效项。

## 2026-08-18 v9 噪声等级依据审核

- 新增 `wiki/03_Methods/Simulation/V9_Noise_Level_Selection_Basis_20260818.md`，逐项审核 `main_v9.py` 的材料、角度、光源、波长轴、标定残差和探测器噪声等级。
- 明确当前 realization 在每档上限的 80%–100% 抽样，属于接近上限的压力样本，不是以零为中心的正常运行概率分布；代码中若干 `*_sigma_*` 名称与实际抽样口径不一致。
- 明确分辨率、波长准确度、重复性和校正后残差不可混用；若实际仪器最大误差为 `±0.02 nm`，当前 `0.02/0.08/0.12 nm` 应解释为 `spec_limit / out_of_spec_4x / severe_stress_6x`。
- 使用 NIST/BIPM 计量指南及 Yokogawa、Anritsu、Hamamatsu、HORIBA、Newport、Thorlabs、Excelitas 官方资料提供量级参考，同时保留“具体仪器型号与校准证书尚未确认”的边界。

## 2026-08-18 光谱仪规格对比

- 新增 `wiki/03_Methods/Simulation/Spectrometer_Resolution_Accuracy_Comparison_20260818.md`，以厂家官方资料对比可见光扫描 OSA、傅里叶 OSA、阵列光谱仪和激光频谱分析仪。
- 明确区分光学分辨率、采样间隔、波长准确度、重复性和热漂移；将覆盖 450–580 nm 的候选仪器与仅适用于通信波段的高准确度型号分开。
- 针对 1 mm 腔计算 450–580 nm 条纹周期为约 0.101–0.168 nm，并据此给出 `<=0.02–0.03 nm` 光学分辨率的工程目标。
- 结论是当前 V9 的 `0.02/0.08/0.12 nm` 不能作为通用产品 low/medium/high；选定型号后应使用校准证书或实测全波段残差，并在生成端和反演端一致建模 ILS。

## 2026-08-21

- 巡检 `work/` 与 `wiki/`，继续保持 `work/` 只读；确认自 2026-08-18 之后新增的说明性来源集中在 `static_stackrt_v9_20260819_121305/` 及三轮 `tmm_joint_inversion_v9_20260819_*` 分析报告。
- 更新 `wiki/04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_Single_Frame_V9_20260817.md`，重写为可读版本，并补入 `2026-08-19` follow-up 修复链：`122421` 明显失真，`133311` 部分修回，`142454` 基本收敛但仍未达到正式验收口径。
- 更新 `wiki/sources.md`、`wiki/00_Knowledge_Flow/D_输出成果索引.md`、`wiki/06_Issues/open_questions.md` 与 `wiki/index.md`，补记本轮来源入口、巡检结果和待人工确认问题。
- 本轮核验结果：新增说明性来源 `4`；显式 `../work/...` 文件失效 `0`；wiki 本地图片失效 `0`。
- 当前需要人工确认的重点是：`static_stackrt_v9_20260819_121305` 中 Air=`100.0` 与既有“`1 mm` 长腔”叙述是否一致；`142454` 是否应升级为新的 `v9` 参考结果；以及是否给正式结果强制补齐脚本 hash、配置 JSON 和环境快照。

## 2026-08-24

- ?? `work/` ? `wiki/`????? `work/` ?????? `2026-08-21` ?????? README?report?manifest?summary ???? Markdown ????????
- ?????????????????????????? v8?v9 follow-up ? v7 ??????????????
- ????????????? `16` ???? `0`?????????????????
- ?????????????`Air=100.0` ? `1 mm` ?????`142454` ????? v9 ???????????????? UTF-8 ???

## 2026-08-26 V10 GPU ????

- ?? wiki/03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826.md?
- ?? V10 ??? fast-global smoke ??????????????? 0.241 s???????? 168.362 s?CUDA ?????????? TMM?ILS ? Jacobian?
- ????????? Intel UHD Graphics 630??? NVIDIA CUDA ?????????????????????? GPU ???
- ?? GPU ?? TMM?ILS????? Jacobian????????????????????????

## 2026-08-27

- ?? `work/` ? `wiki`???? `2026-08-24` ?????????????????
  - `V10` ? reported axis / GPU ????
  - `V9` ?????????????
- ?? `wiki/04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Fit_Bandwidth_Comparison_V9_20260826.md`??? `20-320 nm` ????????????? RMSE ?????????
- ?? `wiki/03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826.md`?? V10 ???formal V10 + GPU ???????????????????
- ???? `wiki/sources.md`?`wiki/index.md`?`wiki/00_Knowledge_Flow/D_??????.md`?`wiki/05_CodeNotes/STACK_simu_code_map.md` ? `wiki/06_Issues/open_questions.md`?
- ???????wiki ?????? `0`?`wiki/sources.md` ???? 3 ?????? `smoke_tmm_joint_inversion_v9_*` ??????????`wiki/log.md` ?????? v3 ???????????

## 2026-08-30

- ?? `work/` ? `wiki/`????? `work/` ?????? `2026-08-27` ????????????? `work/02_analysis_code/gpu_acc/` ? Phase 2-6 README?freeze manifest ? cluster summary?
- ???????? Markdown ??????????????? `0`?
- ??????????????????????????????? `gpu_acc` ???????????????????????????????
- ????????????
  - `wiki/index.md`
  - `wiki/sources.md`
  - `wiki/log.md`
  - `wiki/00_Knowledge_Flow/D_??????.md`
  - `wiki/05_CodeNotes/STACK_simu_code_map.md`
  - `wiki/06_Issues/open_questions.md`
  - `wiki/03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826.md`
  - `wiki/04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Fit_Bandwidth_Comparison_V9_20260826.md`
- ?????????
  - `gpu_acc` ??? Phase 2-6 ???????Phase 5 ?? 10 NPZ ???Phase 6 ?? 401 NPZ ????
  - GPU ??????????????? `full_ils` clean smoke ? `541.717 nm` Air ??? `21/401` formal non-convergence ????????
  - `V9` ?????????? `Air=100.0`???? `1 mm` ??????
- ???????
  - `V9` ? `V10` ? `Air=100.0` ???????
  - `tmm_joint_inversion_v9_20260819_142454/` ????? v9 ????
  - Phase 6 ? `21/401` formal non-convergence ????????????
  - ?????? `2026-07-09` ? `2026-07-12` ??? UTF-8 ??

## 2026-09-01 V12 固定角度与 StackRT GPU 正式运行

- 新增 V12 数据生成、CPU 解算、CuPy GPU 解算和 StackRT 450–580 nm Slurm 入口；V10/V11 保持冻结。
- 第二项建议只采用方案 A：Angle 固定为独立测量值，五参数反演，不启用 MAP 先验。
- 本地 StackRT API 数据 401/401 通过逐文件检查；上传远端后组合 SHA-256 完全一致。
- Paratera smoke job `1525852` PASS；production job `1525880` 完成，401/401 strict closure PASS。
- 正式结果：Air 绝对误差均值 `3.88817 nm`，薄膜 MAE 均值 `2.72568 nm`，边界命中 `131/401`，五参数条件数中位数 `305245`。
- 新增报告：[[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V12_StackRT_Fixed_Angle_20260901]]。

## 2026-09-05 知识库例行整理

- 保持 `work/` 只读，检查 2026-08-30 之后的 README、summary、manifest 与分析文件。
- 新增 [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V13_V15_Progress_20260905]]，汇总 V13 nuisance/MAP、多帧，V14/V15 波段消融和 V15 双角度结果。
- 同步更新 `sources.md`、`index.md`、`D_输出成果索引.md`、`STACK_simu_code_map.md` 与 `open_questions.md`。
- 链接处理：确认 3 个 Acuitik 本地图片目标已从当前工作树消失，将嵌入改为历史缺失说明；从 `sources.md` 活跃表移除 3 条当前不存在的 V9/V10 文件引用。
- 本轮主要结论：200–800 nm 的总误差与边界率优于 220–580 nm；双角度显著改善局部信息指标，但尚未改善总体 Air 精度。
- 需要人工确认：默认波段是否升级为 200–800 nm；双角度是否只用于轴偏移/热漂移专项；是否补等预算对照、协方差权重、combined/out-of-spec 和实测仪器响应闭环。
- 未删除文件，未移动或修改 `work/` 中代码、数据、仿真输出或环境。

## 2026-09-06 V16 非零角度与波段信息量

- 新增 [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V16_Nonzero_Angle_Band_Information_20260906]] 和 [[01_Projects/Chat_Logs/gpu_simulation_development_state_v16_20260906]]。
- V16 排除实验上难以保证的 0°；在 0.02°–0.20° 网格中枚举 45 个双角组合，并以 9 个测角扰动场景下的最差 `sigma_min(Jw)` 优化，得到 0.02°/0.20°。
- Stage 3 jobs `1558779`、`1558780` 均 PASS；双角度明显改善可辨识性，但没有降低总体 Air 误差。
- Stage 1B job `1559755` 完成固定 0.02° 的长波嵌套窗口信息分析；该结果只保留为探索性单点口径。
- Stage 1C job `1559816` 沿用 V15 Stage 1 的 100 个逐 NPZ 固定测量角，完成五个等带宽窗口；200–500 nm 信息显著高于 600–800 nm。
- 记录 job `1559797` 角度口径错误后主动取消，以及 job `1559800` 清单路径错误；正式结论只使用 PASS 作业。
- 同步更新 `sources.md`、`index.md`、`D_输出成果索引.md`、`STACK_simu_code_map.md`、`open_questions.md` 与建议2实施状态。
- 未删除、移动或改写 `work/` 原始结果。

## 2026-09-06 V17 正式口径与消融计划

- 后续正式反演波段确定为 200–600 nm，暂不采用多角度。
- 单次真实设定角在 0.1°–0.2° 内采样，独立测角标准不确定度为 0.01°；Angle 固定为测量输入，不参与拟合。
- 启动 combined typical 单因素降低到 10% 的配对消融：10 个场景 × 10 realizations，用 Air absolute error 与 film MAE 识别主导项。
- 详见 [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V17_200_600_Single_Angle_Ablation_20260906]]。

## 2026-09-06 V17 combined typical 正式消融完成

- 本地 StackRT 生成 10 个场景 × 10 realization；正式 GPU job `1560960` 在 RTX 4090 上完成，100/100 正常终止且 100/100 CPU 闭环通过。
- baseline：Air 绝对误差均值 2.4818 nm，膜厚 MAE 均值 1.7694 nm。
- 膜厚 MAE 的明确主导项是高阶绝对波长标定残差：缩减到 10% 后均值降至 0.3427 nm，配对改善 1.4267 nm（80.6%），10/10 改善。
- Air 的前两位候选是测角误差与高阶绝对波长标定残差；均值分别改善 32.7% 和 20.9%，但 10 对 bootstrap 区间跨 0，暂不宣称稳定显著排序。
- `absolute_accuracy` 与 `axis_offset` 分开统计；后者本轮没有稳定改善。
- 结果见 [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V17_200_600_Single_Angle_Ablation_20260906]]。

## 2026-09-06 V17 消融扩展至 50 对

- 保留 job `1560960` 的 r0–r9，新增本地 StackRT r10–r49；RTX 4090 job `1561252` 完成新增 400 次拟合。合并后 10 场景 × 50 realization，500/500 正常终止且闭环通过。
- Air：测角精度缩减改善 0.6075 nm（33.4%，95% CI [0.2943, 0.9437]），绝对标定残差缩减改善 0.5722 nm（31.5%，95% CI [0.2874, 0.8513]）；两者均稳定有效，但直接差异区间跨 0，无法可靠排序。
- 膜厚：绝对标定残差缩减改善 1.3707 nm（80.1%，50/50 改善，95% CI [1.0376, 1.7572]），主导结论明确。
- 详见 [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V17_200_600_Single_Angle_Ablation_20260906]]。

## 2026-09-07 误差等级定义归一化

- 新增 [[03_Methods/Simulation/V10_V17_Noise_Level_Definitions_20260907]]，集中记录 V10–V17 四档误差上限与 realization 实际抽样区间。
- 明确 `absolute_accuracy = calibration_residual_max_nm`，与 `axis_offset`、`axis_scale`、`thermal_drift` 分开。
- 明确当前 V17 使用 combined typical、独立测角 σ=0.01°；job `1561991` 仅把高阶标定残差与测角 σ 同时降至 0.1×。
- 旧 V9 噪声等级页继续保留作历史依据，但不得用于当前 V17 数值。

## 2026-09-07 后续默认等级切换为 in_spec

- 后续新仿真默认使用 `in_spec`，不再默认运行 typical；只有任务特别说明时才使用 typical。
- 未指定单项因素时，组合噪声默认命名和统计为 `combined_in_spec`。
- 既有 V17 `combined typical` 结果保持原始口径，只作为历史基线，不与 in_spec 混合统计。
- 独立测角 baseline σ 暂保持 0.01°，切换噪声等级不自动改变测角设置。

## 2026-09-08 V1–V18 配置总览

- 新增 [[03_Methods/Simulation/TMM_StackRT_V1_V18_Configuration_Overview_20260908]]，记录版本性质、波段、角度、噪声、参数、优化器、GPU 路径和可复现性。
- 明确部分版本为优化器/专题分支；V7 源码缺失；V1、V2、V9 历史冲突显式保留。
- V18 job `1566102` 登记为当前基线：EQ-99X、200–600 nm、combined_in_spec、σθ=0.01°、50/50 closure PASS。
- 同步入口、来源、成果、代码地图、当前任务和误差等级页；未修改 `work/`。

## 2026-09-12 当前项目上下文刷新

- 重写 `CURRENT_SIMULATION_TASK.md`，将其设为新对话唯一项目上下文入口。
- 汇总 200–600 nm、EQ-99X、0.1°、0.01° 测角不确定度、combined in_spec、五参数 fixed-angle strict TMM GPU 配置。
- 补充 V18 baseline、V19 profile/oracle wavelength、V20 independent-pool marginalized、V18 measured/oracle angle sweep 的关键结果和适用边界。
- 记录 wavelength nuisance 暂停、大角度不增益、自由空间 reference-flat 为主实验方案等当前决策。
- 将 `01_Projects/STACK_simu_project_context.md` 标记 stale，保留其 2026 年 7 月动态时间序列/FFT 历史内容。
- 更新 `index.md` 与 `sources.md` 的入口和来源映射；未修改 `work/` 中代码、数据或结果。

## 2026-09-14 两表面相对倾斜、环境与标准谱标定验证

- 按用户对“角度是空气腔两表面相对倾斜”的澄清重新限定旧角度扫描的物理适用性；未改写旧 CURRENT 基线和已有结论。
- 用户明确要求直接执行仿真／算法验证；在 work 新增四个独立诊断脚本，保留原始生成／反演代码、原数据和历史输出。
- 完成楔形空间平均及 20 组非线性控制、50 组参考谱标定（220 个模式级结构拟合）、50 组共享材料误差局部分析，以及 7 种确定性波长残差敏感度分析。
- 新增 [[04_Experiments/Simulation_Reports/Metrology_Tilt_Reference_Calibration_Validation_20260914]]，记录执行方法、结果、相对倾斜／高度坐标耦合、标准误差传递、DUV／EUV 环境文献和适用限制。
- 明确上述工作是条件性 CPU 诊断，不是新 GPU 生产基线、完整二维楔形验证或实际仪器精度；两张诊断图已检查，50 输入／15 主输出／3 受保护文件哈希复核通过。
- 更新 sources 来源映射；没有覆盖 V18–V20，没有修改 CURRENT_SIMULATION_TASK.md，没有删除文件。

## 2026-09-15 三层高度不可辨认参数对与全范围搜索

- 完整阅读 CURRENT 基线后，按用户明确要求在独立 work 路径实施仿真；保留原结构 bounds、TMM、source/QE、0.002 nm 内部网格及 0.02 nm ILS，不引入标准薄膜样品。
- 完成 16 次有限预算全局搜索（37,064 组全局候选），以及局部 SVD、双端参数对搜索、精确坐标等价曲线和三档内部网格复核。
- 三层最大已验证高度差下界为 0.0460033／2.3370893／11.3184134 nm，均非跨整条纹；明确不是全局最大值认证或实验 MAE。
- 完成 50+10+10 次条件局部覆盖检查，有效数分别为 50／4／8。保留未收敛、负 LR、不满足 profile 门槛和直线插值中间点超门槛等失败结果；未宣称 nuisance 层覆盖率认证成功。
- 新增 [[04_Experiments/Simulation_Reports/Height_Identifiability_Validation_20260915]]，说明原点高度、ROI 权重、参考延迟的精确退化及模型适用边界。
- 原 CPU 模型与新后端、界面矩阵、空间独立积分闭合通过；受保护源文件和执行中核心文件哈希保持一致。GPU 两次申请均在排队状态取消，实际结果来自 CPU 批量后端。
- 更新 sources；保留原大批次和辅助搜索的停止审计，没有修改 CURRENT 基线、没有删除或覆盖历史研究结果。

## 2026-09-16 自由空间与光纤端面参考腔实验设计

- 按 00:50 定时请求执行设计研究，完整读取 CURRENT 和上一轮三层可辨识性报告，保留现有结论与失败方向。
- 新增 [[04_Experiments/Optical_Architecture_Design_20260916]]：真实 OAP 反射路径、参考面/坐标定义、100 μm 机械腔、200–600 nm 器件与仪器限制、角谱/ROI、ghost、数据获取和两架构 forward 映射。
- 核对 Thurner 博士论文实际光路图，区分 50/50 耦合器、约 4% 端面和含透镜的内部参考光程；不将通信波段精度移植到 UV 未知多层膜。
- 新增 [[04_Experiments/Optical_Architecture_Calculations_20260916]]，实际执行并核对标量公式、计数/机械/波长预算及能量守恒极限。未执行新的 TMM 全 bounds 反演、GPU、完整光线追迹或样机实验。
- 第一代推荐自由空间裸 reference-flat＋低 NA 近准直照明＋约 200 μm 共轭 ROI＋独立同链路波长标定；新增零点/剂量、实物 forward、空间与 ghost、标定传递、已知变化量和全 bounds 排他性放行门槛。
- 所有精度数字明确区分历史结果、标量估计与设计目标；保护文件哈希不变，仅新增 wiki Markdown 并追加来源/日志，没有删除文件。

## 2026-09-21 自由空间机械设计阶段一：需求与接口

- 完整阅读指定实验设计报告，按用户新要求限定为自由空间方案、300 mm 整片包络但只测中央/局部、独立近真空 10–100 Pa 暂定目标。
- 按用户澄清排除硅片夹持、装卸、机器人与 load-lock 设计，仅保留样品包络、位姿功能和近表面安全接口。
- 新增 [[04_Experiments/FreeSpace_CAD_v001_Stage01_Requirements_20260921]]：光路/基准框图、四类要求、19 项功能部件清单、右手坐标、冲突和下一阶段边界。
- 新建独立 v001/stage01 参数 JSON 和 33 项未知参数 CSV；未选商品、未建立实体、未调用 SolidWorks 或 CAD 运行时，不将推荐值作为已确认接口。
- 原实验设计报告保持不变；未删除文件或改动已有仿真模型。

## 2026-09-22 自由空间机械设计阶段二：器件检索与选型

- 依据用户最新输入去除XY/运动测量与基座高度传递，保留固定单点、RF相对高度、理想名义装配和后续STEP装配建议。
- 新建独立free_space_v002/stage02，整理官方型号、光学/机械接口、候选比较及采购风险，生成component_sources与21项unresolved参数表。
- 推荐EQ-99X-QZ-S、Newport保护铝OAP、裸楔形RF、0.25倍接收和ARYELLE 400 Setup 3有条件配置；不以全系列最大R与最大波段拼接选型。
- 记录LTB当前网页与旧PDF配置冲突、默认SMA入口未闭合、平行真空窗etalon、RF通用压环侵入100 μm间隙四项主要风险。
- 已目视核对光源/OAP背孔/转接厂家图并执行CSV字段与标量核算；未取得官方STEP，未生成CAD实体、调用SolidWorks、运行追迹或认证装配/精度。
- 新增阶段二报告与来源索引；原设计报告SHA256不变，未删除或覆盖输入、v001或仿真资产。

## 2026-09-22 自由空间机械设计阶段四：CadQuery 参数化建模

- 新建独立 `free_space_v003/stage04`，完成集中参数、逐设计自制件模块、商业尺寸代理、官方 STEP 注册接口、稳定命名坐标装配及构建脚本。未调用 SolidWorks。
- 建立解析抛物面 OAP、楔形 RF/BS、上侧 RF 支承、近真空腔体包络、接收链和仪器支承；保留单点、相对 RF 高度、无 XY/硅片装夹的范围。
- 最终构建 `20260922T032941Z_f99f41`：62 个实例有效，7 项测试通过，名义体积干涉为 0，RF–wafer gap 为 0.100 mm；导出 AP214 总装 STEP、9 实体测量头 STEP、逐实例 STEP 及 GLB。
- 已实际执行 STEP 回读、孔系/基准检查、有限参数回归和 CAD 离屏预览核对；最高零件 STEP 体积回读相对差约 4.13e-9。没有认证全波段光学、真空强度、真实器件安装或制造精度。
- 记录未知商业接口与代理值，生成39行未知参数快照；空官方注册表明确表示未取得厂商 STEP。模型中不猜画未确认的 CF 刀口、厂家足迹和自由空间光谱入口。
- 新增阶段四交付/复现报告；保留中间构建及失败记录，原报告哈希不变，未覆盖旧版本或删除文件。

## 2026-09-22 v004：STEP 装配中显示光路

- 按用户请求新增独立 v004 光路导出脚本，保留 v003 的62实例几何与位姿，增加16中心线段及9方向箭头。
- 导出完整装配、隐藏外壳的展示版及纯光路三份STEP，分别87/76/25实体，均通过回读有效性检查；已查看CAD预览。
- 区分绿色入射与红色wafer反射返回；路径粗细仅为显示辅助，不代表真实光束包络，也没有声称包含RF反射场、多次往返与ghost。
- 原装配哈希保持不变，没有覆盖旧版本、删除文件或调用SolidWorks。

## 2026-09-22 v005：光束传播状态和谱仪内部结构

- 按用户请求输出机械完整版与纯光学版两份STEP；去机械版本保留功能光阑，不保留镜架/腔壳/底板/辅助设备。
- 执行61条外部几何光线，使用解析OAP与平面界面反射/折射、镜面wafer及field stop裁剪。红色传播束与浅青色NA接受锥分开，避免把额定f/10误作真实满瞳照明。
- 用PDF技能核对厂家光路图，按双程棱镜＋中阶梯光栅＋二维CCD拓扑建立内部功能代理；明确未取得厂家内部处方或具体CCD封装型号。
- 加入12条近轴成像示例谱线，7项测试通过，双程棱镜BRep与折射段一致；CaF2材料模型限制在230 nm以上，未认证全200–600 nm性能。
- 最终构建 `20260922T100225Z_03e240` 两份STEP回读有效，共262/212实体；旧模型和输入未覆盖，没有使用SolidWorks或删除文件。

## 2026-09-22 v006：修正光谱仪光路及高对比度 STEP

- 按用户明确修正请求建立独立v006，修正入射段穿越棱镜/光栅、镜体朝向和实际CCD反射落点；完整球面BRep与求交使用同一参数。
- 对24个外部返回状态、12个代表波长连续追迹，共288条；14,976次内部光线段-实体检查无非预期穿越，各交点位于真实CAD面上。进一步发现并消除了棱镜/光栅实体边缘干涉。
- 通过10项测试，包括旧错误布局应被检出的回归反例；两份STEP回读有效，共355/305实体。有限射线验证不等于完整谱仪设计或性能认证。
- 镜面、光栅、CCD和光线不透明，透射元件仅15%透明；移除易混淆的接受范围透明光锥，以实际采样边界展示传播。
- 最终构建 `20260922T123159Z_c851ea`。v003/v005保留，未使用SolidWorks、未删除文件；内部尺寸与新增开放托板继续标明设计代理，未冒充厂家内部CAD。

## 2026-09-22 v007：替换入口掠入射布局

- 按用户请求将入口折叠镜改为45°名义入射、90°折转，保持60+340 mm折叠光程；下游整体旋转及滚转以避开入口光阑，未改变RF/wafer及外部几何。
- 镜面足迹投影长度因子由10.41降至1.414。实际采样入射角44.94354°–45.05640°；12项测试通过。
- 新增对基线实体和原外部光路的交叉检查；识别并排除了1个被有限厚度入口光阑截住的边缘输入状态，保留裁剪证据，最终23状态×12波长=276条均到CCD，不将样本比例当透过率。
- 最终构建 `20260922T152209Z_242940` 的完整/纯光学STEP分别355/305实体且回读有效；保持高对比度，增加入口45°局部正视图与命名光学接口文件。
- v003/v005/v006保持不变，未删除文件或使用SolidWorks；新增谱仪内部仍为功能设计代理，不属于厂家CAD或制造放行。

## 2026-09-22 v008：光束分布区域与器件识别

- 按用户澄清，将前端照明光阑从4 mm名义值改为1 mm，实际参数化孔径与追迹裁剪；不以单条线加粗代替束径。
- 新增有限源边缘采样与58个束包络实体，名义中心点源硅片截面约0.998×0.998 mm，有限源轮廓样本约1.217×1.120 mm。保留0.2 mm测量ROI和50 μm入口，不强行恒定全光路束径。
- 纯光学版保留EQ-99X光源本体和发光基准标记；主要元件统一O01–O18编号、STEP描述性英文名，并生成中文名称图和截面图。
- 最终构建 `20260922T155327Z_5c8d73`：完整/纯光学451/402实体STEP回读有效，15项测试通过；165条外部样本、276条通光谱线保持检查通过。
- 独立v008目录，旧版本与输入未覆盖，未删除文件或调用SolidWorks。数值为有限几何样本范围，不是实测FWHM或光强分布认证。


## 2026-09-27 VirtualLab 自动化纠错

- 通过 Windows 界面自动化在已有 GUI 会话触发官方 Logo 工程 Classic Field Tracing：一致性检查通过，约 4.814 秒完成，生成新的 Raw Data Detector 视图；未取得完整数值数组。
- 现场确认独立批处理首先被 Trial `Select Toolboxes` 弹窗阻塞；选择后主窗口仍出现工具箱菜单初始化空引用，120 秒无 `results.xml`。纯英文输出路径测试也未解决问题。
- API 在新建 Global Options 文件后重试，仍停在 `Globals..cctor()` 空引用。证据路径与适用边界已补入状态页。

- 2026-09-27：再次用 GUI 自动化加载用户另存的 `test.os` 并完成 Classic Field Tracing（3.489 秒）；确认 Raw Data Detector #600 生成结果视图。默认 Export 入口只列出图像格式，数值格式子菜单及参数扰动因远程桌面断开尚未验证；详见 [[VirtualLab_Verified_Status_and_Next_Test_20260926]] 第 11 节。
- 2026-09-27：在 `test.os` 独立副本中将 Gaussian Wave 的 X 向光束腰 500→550 µm，保存并重算；GUI 导出基线、扰动和回退后 Ex 振幅 CSV。前两份同网格数组相对 L2 差异 6.888%；回退 500 µm 后自动采样网格改变，但连续两次回退求解的数值区逐字节一致，原始与回退的平方和接近。需固定采样后才能完成初始基线的逐点回归及参数效应归因。原件哈希不变；CSV 单位疑点和独立批处理/API 阻塞仍待解决。详见 [[VirtualLab_Verified_Status_and_Next_Test_20260926]] 第 12 节。

- 2026-09-27：GUI 已生成厂商标准批处理文件，`system.os` 与用户 `test.os` 哈希一致；`parameters.xml` 指定 Classic Field Tracing 批处理编号 `2`，与旧手写脚本的 `0` 不同。按厂商原命令两次受控运行均约 100 秒超时，无求解输出；第二次直接观察到新进程的 Trial `Select Toolboxes` 模态窗口，未成功越过弹窗。原 GUI 进程与工程原件保留；见 [[VirtualLab_Verified_Status_and_Next_Test_20260926]] 第 13 节。

- 2026-09-27：第三次运行厂商标准批处理命令并通过界面自动化关闭 Trial 工具箱选择窗口；随后 18:47:49 的主窗口初始化在 `adaptEnableStateOfMenuItemsForAvailableToolboxes()` 抛空引用，约 100 秒后仍无结果，原 GUI 保留。证据见 [[VirtualLab_Verified_Status_and_Next_Test_20260926]] 第 13.3 节。

## 2026-09-28 VirtualLab 手动建模需求导出

- 新增 [[04_Experiments/VirtualLab_Manual_Model_Requirements_20260928]]，整合当前用户确认范围、自由空间拓扑、核心腔、薄膜厚度/nk、坐标角度和 GUI 手动建模验收顺序。
- 用 v008 的 1 mm 孔径、203.2/203.2/50.8 mm OAP 焦距及 6.1 mm RF 厚度替代早期名义值；保留 200 μm ROI、50 μm 像面圆孔、固定单点与相对 RF 高度定义。
- 区分真实目标、名义模型和未知处方；强调旧 n=5.8284 参考不能直接代表裸熔石英，有限束/非相干源不等于单 Gaussian，谱仪坐标仅为功能代理。
- 收录现有 GUI 导出的单位疑点、Automatic Sampling 网格变化、厂商批处理编号依工程而变等检查项。本轮只写 Markdown 和索引，未修改工作区模型、启动 GUI 或执行光学求解。

## 2026-09-30 开源替代路线首轮调研

- 新增 [[04_Experiments/OpenSource_Optical_System_Survey_20260930]]，对照 RF—100 μm 近真空腔—多层膜、1 mm 孔径与 200 μm ROI，比较 15 个候选并列出可复用 OAP、光谱仪、有限束多反射和 Michelson 示例。
- 推荐 Optiland 几何层 + 现有复振幅 TMM + 经相位审查的 prysm/NumPy-CuPy 场传播适配 + 现有 ILS；HCIPy 作独立传播基准，dtmm 作最相近局部模型验证。推荐为调研判断，尚未运行认证。
- 源码核查发现 prysm 默认角谱接口采用省略公共载波的近轴核，不能未经适配直接用于绝对腔长；记录 dtmm 默认忽略反射/干涉、Optiland NSQ 未发布及偏振限制、开发版与发布版差异、Finesse 许可标注不一致等风险。
- 仅新增调研 Markdown 并追加索引；未安装候选包、运行光学模型、修改 work/、改变既有反演或启动商用软件。下一轮验证顺序与通过条件仅作为计划。

## 2026-09-30 开源模块配套与跨尺度研究补充

- 更新 [[04_Experiments/OpenSource_Optical_System_Survey_20260930]]，保留首轮内容，新增第 14–18 节及页首更新摘要：逐包列明单独能力、所需配套、不可直接获得的结果；给出 M0–M11 模块清单和复场/边界端口要求。
- 新增 Chromatix 为重点波动候选 D；补充 xrt、WOFRY/OASYS、SAS、TMMax、TORCWA/FMMAX；仍以原 A 分层为主，不因新论文直接换正式 TMM/ILS/反演。
- 增加跨尺度分区、源模式与多程反馈、不同网格的收敛要求，以及 2023–2026 相关研究和 2022 部分相干基础；区分可用源码、论文方法和未确认开放代码的成果。
- 静态核查记录 Chromatix 指定提交 ASM 分支显式 complex64、off-axis 示例为平行面偏移、FMMAX 两个仓库已归档、JAX 原生 Windows NVIDIA GPU 不支持。未把静态风险描述为实测精度失败。
- 仅更新 wiki Markdown；未安装包、运行光学求解、修改 work/、启动商用软件或产生新的高度精度结论。

## 2026-10-02 开源主线 A 首轮实际验证

- 按用户授权，在独立 `open_optics_validation_20261002` 代码/结果目录运行 P0–P3 分层测试；新增 [[04_Experiments/OpenSource_Mainline_A_Validation_20261002]]。未覆盖用户刚修改的调研页，未修改正式 TMM/反演或 CAD。
- P0 薄膜复幅相、prysm/HCIPy 完整相位、平行腔往返及 dtmm 同质有限束对照通过；P1 完成局部光斑/楔角/ROI/源模式及一维精确倾斜面核查，但未宣称完整二维返回链通过。
- P2 确认旧高折射率 RF 与物理熔石英参考界面不可直接混用；v008 谱仪代理不接受 200 nm，不能替代严格 ILS。P3 仅在全波段理想平行腔下搜索与复核，未认证真实系统 D_h 上界或覆盖率。
- 中间 API 失败、独立参照截断错误与 D_h 统计口径修正均保留，最终可引用文件由 run03/audit.json 指定；跨文件审计、输入哈希及脚本编译检查通过。

## 2026-10-02 三维计算光路展示

- 新增 [[04_Experiments/OpenSource_3D_Traced_Optical_Path_20261002]] 和独立 PNG/SVG 图，直接使用 v008 保存的逐面反射/折射/衍射交点，不导入机械 CAD 或把光束实体作为传播计算。
- 重新核对谱仪局部到整机的刚体变换、23 个入射状态的连续连接；原始 JSON 未修改。明确图仅为既有几何处方，未展示整机相干叠加或声称覆盖 200 nm。

## 2026-10-02 二维倾斜腔与理想返回成像验证

- 按用户注释启动真实仿真，在独立目录新增二维矢量角谱倾斜反射、RF 多程相干反馈、理想 pupil、倍率及 ROI 能流观测；新增 [[04_Experiments/OpenSource_2D_Tilt_Relay_Validation_20261002]]。
- 原严格 TMM/ILS/固定角度五参数反演保留；新数值依赖 FINUFFT 2.4.1 仅安装于隔离验证环境。未启动商用软件或覆盖用户调研页。
- 基础对照通过；全波段留出检查暴露硬边光斑的空间/频域采样问题。保留失败分支与加密结果，小 pupil 和未过门槛的 ROI 不进入反演。
- 新增明确独立的 1 mm 平滑边缘光斑条件，先通过空间与插值检查再配对反演；未以该条件冒充原硬边配置通过。
- 单独输出源/参考差分、RF 假设薄层、ILS 和源角分布敏感性；不声称取得真实不确定度分布、全局 D_h 或实验高度精度认证。

## 2026-10-09 光谱网页内核升级

- 按用户授权新增独立网页版本`optical_spectrum_web_20261009`，连续圆pupil与细谱节点进入实际forward；旧版8765保留，新版8766。
- 开放N/W、pupil及ROI径向/圆周点数、几何谱节点间隔、数值抽查方式和输出间隔，内部0.002 nm与严格ILS保留。
- 原模块回归、偏移ROI/离焦显式求和和实际400–402 nm二维异步任务通过；参数、数值检查与CSV/JSON/NPZ已验证。完整适用范围见[[05_CodeNotes/Optical_Spectrum_Web_Continuous_Pupil_20261009]]，不扩大成全波段或真实系统认证。

## 2026-10-09 五ROI布局与统一forward

- 按用户授权新增独立多ROI网页8767；默认200 μm直径、500 μm对向中心距的十字五ROI。各ROI间隙随共享L₀与βx/βy变化，不强制相同。
- 单次腔传播/连续pupil角谱变换共享，五ROI分别计算能流与严格仪器输出；界面新增布局图、间隙表与五谱叠加，导出保留通道及位置。
- 与五次单ROI接收比较、400–402 nm五通道扩展抽样检查和导出验证通过。原8766用户全波段任务保留运行；未做多ROI联合反演或宣称测角精度。详见[[04_Experiments/OpenSource_MultiROI_Shared_Field_20261009]]。

## 2026-10-09 已知膜层多ROI反演第一步

- 按用户授权在独立版本启动已知膜层、未知L₀及两个倾角的无噪声试验，不使用生成真值作为主搜索初值；保留网页forward代码及原运行结果。
- 采用三个分离谱窗口、有限近似候选搜索和实际空间残差修正，另外比较固定粗测L与已知正确L的oracle对照；不将近似模型成功等同于空间模型认证。
- 结果及数值门槛范围记录于[[04_Experiments/OpenSource_MultiROI_KnownFilm_Inversion_20261009]]；不扩大为真实测角精度、未知膜层反演或全bounds精确唯一性结论。

## 2026-10-09 连续200–600 nm多ROI反演启动

- 按用户确认的新一轮口径，实际启动独立连续全谱版本，输出0.02 nm、每ROI20,001点；内部0.002 nm及原严格ILS保留，不用三窗口代替正式拟合。
- 增加643节点断点保存、输入/代码哈希防混用、分块全谱Gram重建和完成后独立结果报告。已有实际空间节点及进度证据；当前是运行中，不是已完成反演。
- 计划先通过数值抽查，再完成全谱非真值初值搜索、候选空间迭代、固定L/oracle对照和竞争候选。仍为无噪声单案例，不声称已复现噪声统计或实际测角精度。
- 启动配置和执行入口见[[04_Experiments/OpenSource_MultiROI_KnownFilm_FullBand_20261009]]；原三窗口与网页代码未改。

## 2026-10-10 全波段任务缓存索引修正并恢复

- 经用户明确授权修正200/200.0等JSON缓存键差异，恢复已生成全谱任务；未重跑原643节点，未修改物理模型、ILS、采样或门槛。
- 保留修复前runner、失败状态和原manifest；独立修复审计验证原观测、节点及元数据哈希不变，恢复观测差为0，物理配置或其他runner变更仍被拒绝。
- 实际日志确认缓存命中并保留observations.npz，恢复进入数值检查；后续全波段反演尚未完成，最新进度及结果见[[04_Experiments/OpenSource_MultiROI_KnownFilm_FullBand_20261009]]。

## 2026-10-10独立后台再次启动全谱反演

- 经用户授权再次启动；原runner/物理设置不变，原643节点和全谱观测复用。旧搜索未落盘，因此重做候选搜索，不宣称已经完成反演。
- 增加独立进程监督启动器，保存心跳、stderr及退出码；14:38左右实际进入新一轮全谱粗扫描。上一轮退出触发原因仍未确证，未将其强行归因于超时或内存。
- 恢复完成后报告跟进；执行及证据见[[04_Experiments/OpenSource_MultiROI_KnownFilm_FullBand_20261009]]。


## 2026-10-09 倾斜腔与平行光谱值对照

- 按用户更正改为比较光谱值，不比较峰位；对附件 CSV 的10,001个对应采样点计算 `spectrum - parallel_tmm`，记录有符号均值、MAE、RMSE及最大绝对差值至[[组会汇报/notes]]第13节。
- 原始 CSV 未修改；差值是无量纲光谱值，不以nm表示。


## 2026-10-09 增大倾角的光谱对照

- 将βx=βy=0.005°新结果与原倾角结果在共同200–400 nm区间比较，记录差值统计、几何量级及参数/模型口径至[[组会汇报/notes]]第13.1节。
- 标明本次pupil加密检查1.1361×10⁻²未通过2×10⁻⁵门槛；结果仅作探索性对照，不据此确认定量物理效应。


## 2026-10-10 STACK_simu GPU 新对话指南

- 新增 [[05_CodeNotes/STACK_simu_GPU_Acceleration_New_Chat_Runbook]]，作为新对话理解和执行现有 GPU 加速流程的独立入口。
- 按实际文件梳理正式物理源、`v10_gpu`/`v12_optimizer`/`v16_optimizer` 可复用基础层、V18 当前 runner、环境脚本和 Slurm 入口。
- 固化 login-node/compute-node 边界、1-case smoke 后再 50-case production、5090→4090 pending fallback、结果回收和 closure/哈希验收要求。
- 明确 V18 是当前 strict TMM GPU 正式基线，V19/V20 为暂停的方法验证；未修改 `work/` 中代码、数据或结果。

## 2026-10-10 五 ROI 二维相干腔 GPU 迁移

- 按用户明确代码任务建立独立 `multi_roi_gpu_20261010`，不修改正在运行的 CPU 物理源、反演或原数据。
- 完成本地 NumPy 适配器小波段/倾斜节点/有限和 NUFFT/严格 ILS/批量代理检查；该通过不冒充 CUDA 认证。
- 用户授权远程 GPU 后，显式白名单部署到 Paratera 新工作区。登录节点临时盘和持久配额问题改用计算节点隔离环境，不清理既有文件。
- gpu_5090 单GPU闭合验证作业1686466已启动；资格结果、精度和加速比仍待真实结果。参见 [[04_Experiments/OpenSource_MultiROI_GPU_Backend_20261010]]。

## 2026-10-11 五ROI GPU兼容修复与CUDA通过

- 保留1686466的tuple输入失败证据，只修复独立GPU适配器ufunc输入转换；CPU源哈希保持不变，本地回归05通过。
- 1686812因首节点长时间无输出主动取消并保留日志；加入阶段计时、定时调用栈后，1686832完成资格验证，gpu_qualified与inverse_qualified均为true。
- 完整五ROI 200–600nm输出最大差4.8661e-13，整谱GPU耗时162.795秒；预热后非零倾斜节点配对约快19.7–22.4倍，不冒充完整反演加速比。
- 正式反演1686841已提交，独立结果/检查点，不读取生成真值初始化；保留原搜索和空间修正算法。资格JSON和原始日志已回收至multi_roi_gpu_build_20261010。

## 2026-10-11 网页GPU与腔长倾角反演接入

- 用户授权按方案实现后，新建optical_spectrum_web_gpu_20261011（8768），保留原8767及所有冻结CPU/GPU物理代码。
- 新增服务器SSH/Slurm任务桥接、基线资格限制、持久任务/回执、取消及恢复监控；五ROI观测/波长/参数合同与初始化真值隔离。
- 页面新增CPU/GPU选择、基线加载、当前光谱/NPZ反演、联合参数和残差图及1686841已完成存档。
- 7项API回归和JS语法通过，实际网页GPU光谱1687518运行中恢复同一任务编号；浏览器自动预览连接超时，未声称视觉验收通过。
- 文档见 [[05_CodeNotes/Optical_Web_GPU_Inversion_20261011]]。
- 网页GPU光谱1687518已完成，实际计算115.655秒，整段五通道对CPU最大差4.8650e-13；下载NPZ再导入精确一致，保留CPU HTTP快速计算通过，最终8项API回归通过。新网页提交的完整反演未重复跑一遍，已明确和底层1686841认证区分。

## 2026-10-11 TMM-only反演路线

- 用户要求采用快速TMM反演，新增独立run_tmm_inverse.py，复用TMM/局部间隙/ROI平均/严格ILS；运行期间明确禁止调用完整空间模型。
- 同一观测、501点搜索及14起点的GPU/CPU对照作业1688228已提交，未降低波段、门槛或减少初值来夸大加速。
- 记录已知膜层小倾斜名义算例的代理拟合gap偏差约0.002074nm，仅作为单算例事实，不扩展为全bounds或实验精度认证；见 [[04_Experiments/MultiROI_TMM_Only_Inversion_20261011]]。

## 2026-10-11 网页TMM-only接入与GPU实测报告

- 8768版本新增默认TMM-only/原空间修正路线选择，当前五ROI及NPZ上传均接入独立runner；CPU与旧版本保留，被资格绑定的五个GPU核心文件未修改。
- 回收1688228 GPU完整预测、残差、搜索及manifest，独立核对连续200–600nm五通道各20001点和残差定义；解算18.066秒、初始化151.133秒、总入口169.461秒。中心gap偏差0.002074nm，RMSE2.42947e-5；14起点8个收敛，未掩盖未收敛记录。
- 生成五通道全段/局部残差和拟合图，原始数据留在work；11项网页回归通过，实测存档可读取。网页真实TMM任务1688301已提交，当前排队，CPU同模型计时仍在运行，不提前报告两项验收成功或CPU/GPU速度比。
- 后续1688301已完成：真实网页提交/回收及三种下载核对通过，五通道各20001点；解算17.287秒、初始化84.301秒、入口101.864秒。更新报告及网页说明；浏览器视觉验收仍未完成，CPU同模型对照等待最终summary。
- 最终1688228 CPU/GPU对照COMPLETED，回收两后端完整文件及Slurm日志；CPU解算1312.968秒/入口1316.061秒，同模型GPU解算加速72.676倍、入口约7.766倍，预测谱最大差1.48215e-13。已补全报告，不把单例参数偏差当作实验精度。

## 2026-10-11 GPU其他配置探索模式

- 用户允许其他配置并标未验证。8768新增GPU探索模式和独立前向入口，不改资格绑定核心；保留基线模式及反演限制。
- 单/五ROI、波段和采样输出按实际参数构造，JSON/NPZ/CSV携带未验证标记；保留Nyquist、参数/ROI和保守显存检查。GPU探索暂不执行加密抽查，明确记录而非误报passed。
- 16项接口回归通过；误选Nyquist拒绝测试参数造成任务1689002提交，已取消并修正测试、隔离提交，无有效仿真结果声明。另提交正式窄谱探索烟雾任务gpu_88f21f0203b24460a6d8982adfcd6ab8，完成状态及审计另记录。
- 最终17项接口回归通过，资格CPU/GPU核心哈希未变。真实探索任务1689012完成并回收，单ROI窄谱1×51点，修改参数/坐标及三种格式未验证标记核对通过；独立CPU比较最大差1.55431e-15，未自动升格为配置资格。探索NPZ进入基线反演被拒绝；证据explore_live_audit.json，浏览器视觉验收仍未完成。

## 2026-10-11 组会notes补充GPU验证结果

- 在`组会汇报/notes.md`新增第15节：资格整谱CPU/GPU差4.8661e-13，完整空间修正反演866.386秒及联合/固定L/竞争候选结果，TMM-only同模型解算72.676倍和总入口7.766倍计时，以及网页实测与探索配置边界。
- 数据按原始qualification/summary/audit JSON核对；说明faulthandler定时调用栈不是Slurm超时，完整反演没有同工作量CPU计时、无噪声恢复不是实验精度。保留历史章节，调整开头的时间口径避免早期状态被误当成当前状态；同步sources索引，不修改work原始数据。

## 2026-10-11 网页允许探索光谱TMM反演

- 按用户页面批注，将当前8768结果1689194整理到`组会汇报/notes.md`第15.5节；原始JSON/NPZ核对五ROI整谱及残差闭合，记录L偏差0.008669nm、RMSE1.5527e-4、解算10.951秒/入口71.610秒、7/14起点收敛和βy触上界。与1689113未知膜厚试算明确区分；仍标探索，不当作实验精度。

- 用户要求取消探索光谱的统一反演禁用；8768当前谱及NPZ入口新增独立探索TMM路线，自动保留实际膜厚/仪器/ROI设置及未验证标记，不突破原完整空间修正资格。
- 五ROI求L与两个倾角；单ROI只求L，零倾角为显式假设而非测量。反演初始化不读生成几何；拟合结果NPZ拒绝再作为原始观测，保留原始输入。
- 20项接口回归和JS语法通过、核心资格哈希不变，服务已重启。真实探索反演1689166已完成，1×51点预测/残差与JSON/NPZ/CSV未验证标记审计通过；单点CPU/GPU差3.33067e-16。计算21.839秒/初始化67.860秒/入口89.744秒，窄谱烟雾非精度认证；七参数未知膜厚分支独立，不提前并入此网页路线。

## 2026-10-12 修复弱路径归一化并续跑第三阶段

- 用户要求继续验证。1692241在波长offset采样门槛失败，1692243因DependencyNeverSatisfied未运行；新独立stable_sampling版本保存失败量级/位置，并真正重建0.001→0.0005→0.00025 nm内部TMM/源QE/ILS网格，不只抽稀同一数组，维持1e-6门槛。资格1692385已提交，生产仍需afterok；尚无数值通过声明。

- 原1689638在interior_B空间初始化失败，非反演不收敛；保留原结果。独立新版本改为逐次反射/透射归一化，最后乘回同一累计尺度，不删路径或降低原保护阈值。原失败波长缩小网格CPU闭合差3.0531e-16；三次像素采样多项式检查1.1102e-16。
- 提交单GPU资格1692241及依赖其成功的续跑1692243；两者初查PENDING。CPU/GPU、直接空间留出点、旧成功整谱、共同波长注入采样门槛通过后才放行生产。暂不宣称GPU修复或第三阶段完成，见[[04_Experiments/MultiROI_Path_Normalization_Fix_20261012]]。

## 2026-10-13 网页执行位置选择修复

- 应用户要求对当前光谱生成模型做代码级完整范围审查，新增[[组会汇报/notes]]第16节并更新页首时间口径。区分测量区二维矢量波动传播与整机逐器件传播，说明有限光斑/相干角谱/多程TMM/连续pupil/多ROI/名义仪器响应及实际源、RF实体、材料光学常数、镜组、谱仪内部、噪声漂移等缺项。明确部分n/k为常数或简化公式，以及第三阶段4/6设计点空间门槛未通过、GPU高倾角实跑仍未认证；本次只更新知识层，未改物理代码或新增数值仿真。

- 16:55后最终核对1696589：COMPLETED、退出码0，RTX5090实际GPU生成，墙钟2分15秒，谱计算118.3336秒；五ROI×20001点、200–600nm及0.02°/0.05°实际参数和全谱有限性通过，网页API明确返回remote_gpu。独立入口SHA256闭合，未自动改CPU；结果已回收。更新[[05_CodeNotes/Optical_Web_Backend_Selection_Fix_20261013]]，保留unverified标记并结束本次跟进。

- 用户明确要求选择CPU就CPU、选择GPU就GPU，不按倾角自动切换。修复8768前端强制CPU分支；两后端大倾角GPU请求走独立每任务上传的探索入口，原冻结共享GPU代码不改。8769此前运行进程加载旧提交代码，1695950失败于远程±0.005°validator；新版服务重启并更新静态脚本版本。
- 通过8769实际API用原βx0.02°/βy0.05°、200–600nm五ROI配置提交1696589；远程上传入口SHA256与本地一致。最终状态见[[05_CodeNotes/Optical_Web_Backend_Selection_Fix_20261013]]。保留旧失败记录。

## 2026-10-12 第三阶段完成状态补报

- 实查Slurm与产物：资格1692385、生产1692389均COMPLETED（退出码0）；生产51分19秒，12次干净盲反演＋14次扰动盲反演＋1次匹配控制完成。六点仅interior_A/zero_tilt通过空间联合加密门槛，另四点未通过，不能宣称整阶段数值认证通过。
- 回收摘要、数值检查和原始日志，新增[[04_Experiments/MultiROI_Stage3_Results_20261012]]；旧阶段计划与修复页补充最终状态，保留失败历史。未提交新任务。波长比例误差可在低RMSE下产生约0.1 nm L偏差，ROI误差可被几何参数吸收；扰动结果为假设敏感性测试，非实验精度。

## 2026-10-11 开启共享未知膜厚阶段

- 第三阶段经用户授权启动，补充包括噪声、共同波长误差和ROI位置误差。独立`multi_roi_stage3_20261011`保持第二阶段内核不变；六设计点、双seed盲搜索、TMM匹配控制及七种假设扰动。远程单GPU1689638已提交，初查PENDING；未提前声明数值结果。详见[[04_Experiments/MultiROI_Stage3_Blind_Perturbations_20261011]]。
- 新8769网页1689279已完成并通过端到端审计：五ROI×20001点、七参数、预测/残差及JSON/NPZ/CSV下载闭合；计算50.871秒、总入口71.203秒。仍仅原无噪声单例，不代表全bounds认证。

- 后续1689113实际COMPLETED，CPU/GPU回调及七参数有限预算恢复通过，回收整谱/summary/候选并核对残差闭合；更新试算报告，不当作实验精度或全局唯一性认证。
- 用户要求新开网页，新增独立8769版本及结果目录，不改8768；七参数入口冻结原内核、不传生成参数初始化、仅允许原五ROI全波段仪器配置。7项接口与JS语法通过，真实网页任务1689279已提交，完整运行/回收审计待核对。已在浏览器打开新标签，初步确认七参数控件与进度显示，最终结果显示另核对。

- 用户确认可进入膜层未知阶段；明确此前为已知四层膜厚，只拟合L及倾角。本轮新增独立七参数TMM-only分支，材料n,k和仪器仍固定、膜厚五ROI共享，保留旧代码/数据/网页。
- 本地非名义参数批量TMM对原标量闭合最大差4.4408921e-16；不是GPU通过声明。远程提交1689113：先做七参数CPU/GPU光谱/目标/Jacobian资格，失败即停止，通过后才运行40代56总体DE及最多12起点局部试算。
- 原空间观测五通道连续200–600nm各20001点；仅读取观测，不读取生成真值或上一阶段恢复结果初始化。报告[[04_Experiments/MultiROI_UnknownFilm_Pilot_20261011]]记录bounds、初始化、严格ILS、输出和不确定性边界；当前是有限预算单例试算，不是全局唯一性或实验精度认证。
## 2026-10-13 网页GPU可用资源优先

- 8768／8769新增可用优先、仅5090、仅4090三种策略，全生成／反演／NPZ入口传递；不切CPU，运行中不换卡。等待转交须原作业确认取消，保留作业历史与提交回执。
- 修正4090每卡6核配额；新设备增加作业内缩减波段迁移检查，不修改冻结物理核或冒用5090资格。接口／资源选择／竞态模拟／语法及集群提交预检查通过；真实4090数值实跑待验证。见[[05_CodeNotes/Optical_Web_GPU_Resource_Policy_20261013]]。

## 2026-10-17 系统完善0–1独立执行

- 按用户条件授权开始0–1，保存独立源码/原始冻结来源/输入/提交回执与完整日志；四候选资源核查，HP test-only拒绝，使用空闲普通5090；run01新目录不删除历史资料。
- 1707779实际排队14秒、运行18秒，作业内存储探针/依赖安装成功，source_bridge worker模块路径缺失导致退出；保留失败，独立v2修复，不将其归因CUDA/数值门槛，不热改运行中代码。
- v2 1707783于20:50:46提交、20:51:01开始RUNNING，实际排队15秒；全部已部署源hash核对通过，第一版旧作业终态已确认，未并行重复同算例。
- 已本地保存Cu/TiO₂公开n,k（CC0、固定上游commit/hash）、明确PSS/HSQ/SOC及仪器数据缺口；整理低NA OAP/限瞳和UV多模光纤/狭缝候选，发现1024像素全带读出与0.02nm分辨率不相容。仅尺寸可行性，不称整机仿真或实测精度。
- 新阶段页、复现说明、逐文件分析索引及sources同步；0–1未通过前不签发阶段2–6结果。见[[04_Experiments/System_Realism_Stage01_20261017]]。

## 2026-10-14 恢复未执行的第三阶段扩展

- 明确此前28组／V18计划没有提交，本次实际建立20固定seed LHS＋8挑战点、56无扰动盲反演、40 V18类型／等级双seed和7原压力场景，连续200–600 nm五ROI×20001点；β保持用户指定±0.05°，不扩±0.2°。
- 原1700962在PENDING取消并确认后，独立修正版1700973实际提交；远程导入与冻结哈希核对通过。数值资格、完整光谱、回调和误差结果仍待计算，未宣称通过。
- 修正V18组合spec_limit超过总轴规格时的处理：保留拒绝记录、同seed流补抽、条件化分布明示，最多32次，不裁剪／不放宽门槛。旧代码、数据及六点报告保留，持续结果页[[04_Experiments/MultiROI_Stage3_Results]]。

## 2026-10-14 网页GPU改为1小时申请

- 按用户要求，8768／8769所有新GPU任务改 `01:00:00`；网页提示60分钟，API版本／walltime字段同步，生成、反演、上传路由及脚本合同测试通过。
- 已确认仍PENDING的网页1701027原位缩短为1小时，控制器TimeLimit核对成功，无取消／重复提交。旧提交脚本保留历史，物理／反演模型不变；28组批次1700973本次未更改。
- 超时保留原产物／日志，不宣称所有网页入口已具备自动断点续跑。见[[05_CodeNotes/Optical_Web_GPU_Resource_Policy_20261013]]。
## 2026-10-14 第三阶段扩展开始实跑

- 1700973于北京时间13:56:40开始RUNNING，节点wqd10nbl09g4、RTX5090；设备检查通过，当前qualifying_callbacks，新回调资格与参数结果尚待产生。没有更换任务、修改运行代码或降低门槛。详见[[04_Experiments/MultiROI_Stage3_Results]]。

## 2026-10-14 第三阶段扩展失败和存储阻塞

- 1700973在14:15:01 FAILED(1:0)，18分21秒；最后进度LHS_04节点61／643，无完整异常栈，非TIMEOUT且Slurm未报OOM。前三配置双seed产物保留并回收，未当作整批完成。
- 独立v3准备了逐配置进程隔离、节点前显存诊断与1小时短作业，但远程mkdir直接报Disk quota exceeded，故未提交。核实/vast个人1GB配额已用约1027MB，/data仅剩约3.2MB。需可用存储或明确缓存清理授权，不自行删除原始数据与结果。详见[[04_Experiments/MultiROI_Stage3_Results]]。


## 2026-10-15 多 ROI 与 DWS 测角精度比较

- 只读核对 TMM-only GPU summary/audit 与第三阶段既有结果，查阅 DWS 原始论文，新增[[03_Methods/DWS_vs_MultiROI_Angle_Precision_20261015]]。区分无噪声单例真值偏差、角度噪声谱密度、重复性与绝对准确度；1e-8° 为约 0.1745 nrad，500 μm ROI 基线对应约 0.0873 pm 差分腔长。
- 建议以同一被测量、积分时间、频段和独立角度参考开展同步比对；本轮未运行新仿真或本机 DWS 测量，不宣称哪一方法已获得更高真实精度。
## 2026-10-17 21:17 系统完善阶段0–1进展及后台授权

### 2026-10-18 00:04后heartbeat：冻结版第二块续跑

00:09:03确认1708056 RUNNING，00:08:27提交、00:08:52启动，排队25秒、节点wqd10nbj03g1。目录12个Python语法通过、实际部署4文件hash未改，bootstrap节点写入正常；资源不完整按UNKNOWN，无迁移或重复提，仍不签发科学资格。

1707897终态22:52:12 COMPLETED(0:0)，排队8秒、运行51分55秒，内部3100秒截止，large_tilt:3072未完成而非科学失败。终态完整回收45秒超时，独立130秒辅助取得12.1MB tar，普通路径WinError206后独立安全长路径解包成功；科学谱与643/518有效cache节点逐文件读回验证通过。原回执/失败目录保留；终态/continuation/hash/四分区权限复核后用同冻结核唯一续提1708056，独立chunk002回执，首次权限SSH255未走到提交。新增6个本地辅助并同步逐文件索引/复现/sources/当前任务页，不热改运行核、不删除、不放宽门槛，0–1未整体放行。

### 21:28后heartbeat核验与后续补充

### 21:38后heartbeat：补充块结束，仪器检查唯一续提

### 21:58后heartbeat：仪器网格通过，完整空间网格审计续提

22:28 heartbeat：1707897仍RUNNING，大倾角2048完整谱已完成并从222737快照本地验证（5×20001有限/精确轴/hash、17留出最大2.79976e-7通过）；3072为62/643，未有完整网格配对判定，不报告整体资格。新增本地verify_results.py及相应索引/复现/sources，不改远端冻结代码、无重提/删除。

22:18 heartbeat：1707897 RUNNING 17分47秒，大倾角2048网格486/643节点，stderr空，未发现执行失败，未重提/迁移。完整回收gateway无响应，保留错误；独立新增本地collect_science.py轻量回收成功（221804非原子快照），只含进度和日志，不宣布科学资格。同步辅助代码索引/复现/sources，运行冻结文件hash仍一致，无删除。

22:00:58复核1707897 RUNNING，22:00:09提交、22:00:17启动，排队8秒，节点wqd10nbj02g1；新4个Python语法、实际部署4文件hash检查通过，未迁移或重复提交，数值检查尚未完成。

1707885于21:57:29 COMPLETED(0:0)，排队12分41秒、运行3分43秒，终态215748快照回收，两组四级内部网格全谱读回通过；.002→.00025累计最大8.49367e-6，低于2e-5，不推及全部几何/材料。保存本地verify_results.py、新fullgrid独立审计及入口，确认终态与新旧hash后唯一提交1707897（单GPU/8CPU/1h），六点2048/3072完整谱对照；首查资源不完整拒绝，第二次公共无空闲、HP拒绝，仅保留一等待副本。不改旧核、不删资料，阶段0–1仍未整体放行。逐文件索引、sources、报告、复现入口已同步。

21:42:12 pending_resources.py实跑1707885 PENDING Priority，公共分区无空闲、HP权限仍拒绝，不提交第二副本。新增只读辅助及11个Python语法/部署hash校验记录同步到逐文件索引与复现页；源码未热改。

1707860于21:38:28 COMPLETED(0:0)，排队28秒、运行7分48秒；18项回收读回通过，六点3072→3584最大2.47657e-6、12→16返回最大2.50189e-10，均低于原2e-5，但只为采样资格，不改旧失败。新增本地verify_refinement.py及独立仪器网格代码，实际唯一提交1707885（1GPU/8CPU/1h）。无空闲首版拒绝、上传SSH255、恢复资源表不完整均留证，后续完整hash/权限复核后才提交；不重复提、不改旧冻结源码。阶段0–1未放行、2–6未执行。代码索引、sources和复现入口已同步。

21:31:30复核1707860 RUNNING，21:30:12提交、21:30:40启动，实际排队28秒；首查网关无响应UNKNOWN，第二次只读查询成功，无重复提交。新4个Python语法、3个实际部署文件hash检查通过，数值结果待回收。

1707783 21:26:35完成，排队15秒、运行35分34秒。终态回收science_20261017_212734，两组全谱及42个空间数组读回检查通过；joint→fine的大倾角2.83387e-5、上边界2.14748e-5超过2e-5，不放行0–1/2–6。旧终态和全部hash确认后，独立补充版本提交1707860（单5090/8CPU/1小时），查四分区及有界test-only，HP仍拒绝；检查更细网格及返回次数，不改物理/门槛，不改运行代码，未删除文件。辅助代码和证据已本地保存、同步逐文件索引和复现入口。

- 1707783实时核实RUNNING；interior_A完整全谱重放与留出检查通过，zero_tilt 516/643，其他资格未完成，不提前执行2–6。
- 保留材料代理原始表及失败收集器，完成独立CPU膜层参考诊断和被动PMMA拟合探索；拟合偏差及200nm以下覆盖未合格，不把拟合成功当科学资格。
- 用户批准后台跟进，活动heartbeat 0-6，每10分钟无变化静默、报告交付后停止；首次创建因缺destination被拒，改destination=thread后成功，未创建重复任务。26个Python语法、部署源未改和原始Cu/TiO₂哈希检查通过。


2026-10-20：应用户要求，经浏览器访问 ChatGPT 分享链接（web.fetch 被 robots.txt 拒绝），展开全部381处折叠后导出完整对话976条（用户595条含自动化 heartbeat、ChatGPT 381条），保存为 wiki/01_Projects/chatgpt_review_20261020_开源系统设计.md。对话结尾状态：旧账号阶段2累计106/150组、3530模式缓存；云主机111.14.140.117(RTX4090) SSH认证已解决，云端仿真尚未启动。另核实该主机配置：Ubuntu22.04.5/10 vCPU/52GB/24GB系统盘剩24G+独立20GB数据盘/mnt/stack_simu_data，未装Lumerical。


- 2026-10-21：保留原五 ROI 模型及观测，新增三路光纤 DWS 条件模型；完成本地单点、扫描、随机传播和四小时合成漂移。见 [[04_Experiments/DWS_ThreeFiber_vs_MultiROI_Simulation_20261021]]；结果不是实机精度认证。


- 2026-10-21：按用户 0.1°附近及三根光纤 120°等角分布要求，新增高角 DWS 相位整周/连续解缠、纤位和光斑横移敏感性，与原五 ROI 冻结 TMM proxy 作局部条件比较；报告 [[04_Experiments/DWS_ThreeFiber_vs_MultiROI_HighAngle_20261021]]。高角完整空间资格和实机精度未验证。

- 2026-10-21 06:15一次性检查：实际继续OAP真实反射修正，不以改图替代物理。独立v3修正主分支后，更强逐面检查发现1→2/2→3/10→11空参考段仍含负路径；保留all_segments_01失败。独立v4移动空参考面并保持实际光学面/光源焦点，geometry_04因未同步EPD参考面而外缘遮挡失败；v5同步参考面EPD（实际D1圆孔不变），geometry_05及三个波长各49光线的全部相邻传播段/光程通过。原模型、旧图、失败和已有全谱/反演均保留。
- 最终v5原生POP：fields_06三个波长双偏振、1024/2048共12算例实际完成325.844秒，fields_07实际OAP空间步长减半的400nm x/4096单点完成149.422秒。完整ZBF/NPZ数组/轴/波长/折射率及哈希、原生功率和峰值闭合均通过；基线RF复场差2.50–2.52%，真实空间加密单点OAP/RF差1.64%/1.79%，仍未通过1e−3完整复场门，不降低门槛，不自动扩大全谱或反演。
- 所有实际代码本地保存在 `work/02_analysis_code/oap_real_reflection_field_20261021_v1/`；逐文件索引/sources同步，`delivery_01/delivery_manifest.json`、小型源/输入/Corning目录冻结、环境DLL哈希和逐算例原生数据均保存。新增打包检查独立v2，原打包v1按运行清单字节保留；数值使用模块未改。没有删除文件，没有新GPU生产作业，未关闭用户原有OpticStudio窗口。
- 本轮报告 [[04_Experiments/OAP_Real_Reflection_Field_Validation_20261021]] 已交付：几何/数组功率=true、采样=false；原生图见native_layout_03。一次性检查06-15-oap已通过应用工具确认PAUSED，不新建周期跟进；检查总跨度少于1小时。仍需后续独立版本解决采样/窗口/硬边传播，不能将本轮描述为整机或全光场验证通过。

- 2026-10-21 10:17起：用户明确要求“放宽门槛并且按照之前流程重算全谱和进行反演”。另建 `oap_corrected_fullband_inverse_20261021_v1`，将复场工程继续门1e−3→3%，原采样/窗口/有限源资格失败不改写；使用geometry_05真实正向模型，禁止原虚传播谱/Gram代替重算或旧恢复值作初值。
- 实际本地启动93波长双偏振原生POP，精确同最终模型的六锚点复用并核SHA；新物理RF右手坐标/原生x与Ex转换后按波长核chief。首次缺FINUFFT失败保留，独立mapping环境补齐，不改原生或全局环境。新代码、配置、依赖冻结、提交包和逐次SSH回执均本地保存，逐文件索引/sources同步。
- 10:32云端唯一tmux流启动；10:36新原生场离轴双偏振CPU/GPU核对通过，谱差2.07e−13、归一化Gram差2.03e−13、探测器差8.33e−16，开始新GH3/5节点及锚点GH7。当前运行，不预填完成/参数精度；完整状态与最终结果见 [[04_Experiments/OAP_Corrected_Fullband_Inverse_20261021]]。本地等待最迟11:17，不以重连重置，不自动取消/重提，不创建周期任务。
- 本地原生179算例后，Windows原子替换状态JSON报WinError5；finally错误台账已落盘，原生与映射进程均确认退出1。保留失败并独立新增native_series_v2.py/pack_watch_v3.py，只读核缓存SHA后补7算例与缺失映射；云端原worker不中断、不重提、数值源不热改。原失败不能归为CUDA根因，11:17整体等待起点不变。恢复台账native_resume02/pack_resume02另存，完整结果待实际读回。
- 最终映射v3因receipt路径覆盖状态字典失败，确认退出并保留日志；独立v4一次索引两轮成功回执、跳过90场，只补最后3波长，pack_resume03实际93波长完成。native_resume02补7算例81.172秒退出0。云端原worker共189组节点完成，GH3/GH5连续五ROI200–600nm×20001点、GH7三锚点和独立近似盲反演实际完成，11:11:21同机时钟退出0，总38分33.5秒，没有GPU重复提交。
- 完整回收至collection_20261021_111120；372原生ZBF/186算例/93注册场有限性、功率及哈希通过。readback_01新增检查误将电子计数绝对误差与谱比1e−9混比而失败，保留；独立readback_v2保持谱比门，测得谱比误差8.88e−16、计数相对误差约1e−15，readback_02通过并绘图。后验L偏差−0.0496645nm、四膜厚最大偏差0.0402462nm、RMSE1.64729496e−4，非实验精度/唯一性。
- GH5留出1.95005e−5按原2e−5通过，GH3留出2.65804e−5和GH3→5全带4.66335e−4/GH5→7锚点未通过；原采样/窗口失败保留。完整代码、恢复版本、环境/部署/回收/候选/图与失败本地保存，逐文件索引/sources同步；报告 [[04_Experiments/OAP_Corrected_Fullband_Inverse_20261021]]。未创建周期任务，旧06-15-oap保持PAUSED，未关机释放实例。

- 2026-10-21：用户要求立即交付此前未执行的独立NA—中心角验证，不再设置预约。新建na_incidence_validation_20261021_v1，使用原名义TMM与仪器、精确3D方向/立体角权重。云端GPU/盘UUID与空GPU核实后独立部署，共享flock，不取消旧任务、不动原系统。
- v1建目录因数据根root所有权失败，明确目标sudo建目录/chown后上传核SHA；数值先导发现新适配margin单位误乘1000造成材料NaN，退出1。原失败源码/日志/归档82a48c7591566d694e74caa74e3426abadbb5b9f328b054879b14b7f43364e97完整保留，不采用其结果。
- v2独立修复单位并加范围/有限性断言，冻结部署11文件，nohup PID81956；CPU/GPU严格全轴、法向s/p、12返回有限和及原仪器闭合通过后继续36全谱/12已知膜腔长反演。5项本地几何metadata测试通过。运行中源未热改；本地后处理独立保存。资格边界：均匀平行样品/理想全角收集/无噪声，不是实际NA=.0125接收系统或全参数精度；完成与数值见实际回收。

- v2最终退出0/240.9698秒，36谱/12拟合完整回收与逐轴/形状/有限性核对通过；36角度收敛最大2.43486e−7，CPU/GPU2.06501e−14。NA.005/chief.1°单角已知膜L偏差−.62690939nm，NA.02为−10.0241424nm；匹配恢复至数值舍入水平，非实验精度。四控制非加性交互NA.005/.1°最大5.35094e−5。
- 再独立启动na_incidence_joint_inverse_20261021_v1，继承同一四组已验收谱，不上传当前生成真值/旧拟合。五未知参数GPU总体/中心差分B11/两个局部盆地，CPU/GPU谱差1.98175e−14、Jacobian相对4.91299e−11、角度细化2.63123e−14通过；8拟合退出0/240.8502秒，完整回收并后验评分。NA.005/chief.1°单角联合L偏差−.62654006nm、最大膜厚偏差.000333556nm；匹配RMSE1.36508e−14。所有DE预算触顶状态保留，不称全局唯一。
- 两个成功阶段归档SHA分别9739a2445e814c0d3eda7890cb71b99bfbca7c9d457f7d74666d5d9f022a9ca7、38049054e4e891ddf4487ac7fac86c4d4c7e744f3b87e7685af285803c6484b0。实际代码/config/仪器/环境/输入/seed/候选/CSV/NPZ/图/复现与失败全本地保存，索引/sources同步；未创建预约/周期任务，未改旧系统或取消他人进程，未释放云实例。完整结果 [[04_Experiments/NA_Incidence_Validation_Results_20261021]]。

- 2026-10-21 11:28起用户授权迁移8769前向与七参数近似反演，并追加网页可编辑七参数候选范围。独立web_cloud_oap v1本地19接口通过，GPU忙拒绝部署/无目录提交失败全部保留；未启动v1科学任务。v2独立修复共享GPU等待与生产资格门，36源冻结，不热改旧运行/旧科学代码；单任务含等待3500s/本地监测3600s，此轮整体等待最迟12:28，不因重连重置。
- v2唯一核对任务cloud_aa29ce31b1d04290b58ab94844374bb0在他人任务结束后11:49:58启动GPU、11:51:02退出0，63.54秒。离轴双偏振CPU/GPU2.07e−13、既有节点全谱GPU重建2.30e−13、独立参考臂不依赖未知参数1.27e−16、探测器8.33e−16通过；完整输出本地回收并SHA核对、匹配冻结源后晋级。不是本轮新样品全谱生成或科学采样资格。
- 本地新服务PID21164/8769已启动，真实浏览器14上下限输入可见，提交L[99.5,100.5]的独立新seed近似反演；请求已记录相同范围，GPU共享锁等待他人任务不打断。原8769启动文件独立备份后改到v2；wiki逐文件索引/sources与历史报告新入口同步。实际生产端到端验收状态以下方终态补记为准。
- 静态检查发现原粗扫固定零倾角在用户范围排除0°时会越界；另建v3，保留原v2正在等待/运行的含0°测试不改。v2测试98.29秒完成并回收后，自身PID21164停止，启动v3 PID13872；未停止他人会话。v3独立36源部署/19接口与GPU资格63.76秒通过，资格ID4492b10d…；旧启动入口备份后指向v3。
- v3真实网页全部七范围改为L99.5–100.5、βx.0002–.0012/βy.0001–.0011、四膜25–35/5–15/35–45/35–45；独立新seed反演cloud_53e5ff03e20a445ba33674f6bd6b4f6a实际GPU74.23秒结束并完整本地回收。delivery_audit_01核solver清单/56初始总体/501扫描端点/全部DE及7局部候选不越界，5×20001有限谱/残差闭合0，RMSE1.64729e−4；不是实测精度。接着仅提交一个新参数400–402nm生成测试，实际终态与最终审计另记，不冒称新200–600全谱已重算。
- v3新生成cloud_50145f36ce9e4095bafb337677fa26a2实际12:02:51至12:04:47云端退出0（115.11秒），L100.123μm/HSQ31.2nm/400–402nm，5波长11新GH节点（含400nm GH7）→五ROI×101谱，完整本地回收、所有节点/谱有限与SHA通过，严格ILS裁剪探测闭合2.22e−16。网页实际显示100.123/400–402/114.5s，未用旧默认谱替代（同带最大差.27311）。本轮不重复完整200–600新样品全谱。
- 最终后处理因输出记录name与文件循环name冲突而AssertionError，保留audit_name_collision_02失败/旧helper；独立delivery_audit_v2仅修作用域后读同数组，delivery_audit_02同时核新生成/动态全参数范围反演通过，没有物理重算或降门。两张真实网页截图本地保存，候选范围恢复历史默认，当前服务保留窄带新谱；逐文件索引/说明/sources已同步，seal_handoff核当前ready/无活动网页任务及36冻结部署源不变。未创建定时、删除旧结果、关机或取消他人任务；此轮结束早于12:28等待上限。
- 2026-10-21用户要求名义高斯源区域的带权采样图，补充要求论文样式。独立source_weighted_sampling_illustration_v1读取已保存GH5 25点/权重与名义FWHM，绘制(a)亮度/半峰轮廓/权重面积、(b)单源点下游复场的中心方向与其他角谱分量。右图角度人为夸张并明确标记，不伪称实算发散角；非实测EQ99X图。figure_01底部图例重叠，保留，独立v2仅修版面输出figure_02 PNG400dpi与SVG，已实际读图检查。三脚本/输入输出哈希与复现说明本地保存，逐文件索引/sources同步；无光学传播/FFT/TMM/GPU任务，无旧数据删除或网页修改。

- 2026-10-23 用户明确要求计算Zemax输出光束在RF–样品腔前的中心方向、NA95及工作距离内束径，执行GPU技能。独立oap_incident_collimation_v1部署CRLF失败；v2缺空inputs目录补建后唯一PID471037先导因CuPy divide(where=)接口退出1，完整失败保留。独立v3仅用safe denominator保持相同方程，约86秒完成15个1.6mm当前输入场诊断；单独解析Gaussian/零发散平面波控制通过。初次SSH启动响应超时后确认实际运行，未重复启动。原生400nm1024→2048角RMS差约41.6%、200nm GH5→7 NA95差约−5.65%，因此没有把先导值当最终准直证明。
- 同轮独立v4用保存原生双偏振场在云RTX4090完成精确矢量NUFFT到3.2mm RF窗口，先同512²物理坐标核CPU/GPU与保存复场L2=4.938e−13，再同源分布加密到GH15，200nm另GH21（441源位置）；无新Zemax、全谱或反演，不改网页/原光学模型/旧结果，不热改运行源。唯一nohup PID473747，数值PID473758，云端23:13:03–23:20:38约455秒，退出0/16诊断案例。source_snapshot/inputs/code清单与所有实际源码、配置、依赖、输入路径/SHA/回执/环境/日志均本地保存。
- v4大归档回收reset、随后22端口超时，保留原回执及partial_01完整成员恢复。按用户“一分钟以后检查”等待后连接恢复、主机同一且退出0；核部分文件与远端前缀SHA后按16MiB块续传，没有重算或重置原等待时限。最终723,544,155字节归档SHA017867837fa77feac5836193da917152ba86de28fc60df02bf7f257a98b33634通过，全部返回数组/有限性/源表/原输入身份核对通过，传播功率漂移最大2.565e−14。论文式PNG/SVG已实际读图检查，未用拟合波束替换原生场。
- 主结果为空气侧中心X角−0.005702°/.099994°/.115951°，NA95约.0010665/.0016605/.0024055；RF处D4σ约1.04–1.17mm，100μm内最大束径相对变化绝对值.008132%，仅支持短腔内近似准直工程判断，不代表零NA平面波。200nm GH15→21仍差1.72%；同GH5分析窗1.6→3.2mm使NA95分别+4.24/+22.17/+40.59%，所以当前1.6mm窗口不能用于完整光束角谱认证。原生场/窗口/离轴有限源资格仍false，不降门槛、不宣称实验精度。详见[[04_Experiments/OAP_Incident_Collimation_20261023]]；逐文件索引/sources同步，无删除、定时、取消他人作业或实例释放。

- 优化根目录 `AGENTS.md`：明确写入授权边界、长任务状态恢复、L1-L4 验证等级、GPU 远程任务恢复检查和三类索引文件的职责。
- 新增 `wiki/01_Projects/Active_Tasks.md` 与 `TASK_STATE_TEMPLATE.md`，用于跨会话恢复长期研究任务；未登记具体活动任务，不改变现有计算或代码。

- 2026-10-23 按用户要求将`wiki/01_Projects/TASK_STATE_TEMPLATE.md`由空模板填写为真实光路→光谱→腔长/薄膜联合反演的当前长期任务状态，保留原文件名；登记Active_Tasks并同步sources。以实际准直CSV/交付manifest和已完成全谱/网页报告为依据，区分主线进行中与准直子任务完成、网页1.6mm/GH5与独立3.2mm高阶诊断、L1–L4验证及未通过项。记录具体下一步建议与恢复顺序，不把旧账号/旧分支“当前”条目当实时状态。本次只更新四份Markdown，未改代码/数据、未查询远端或提交新计算。
- 2026-10-25：`gh7_fq_01`退出0并完成93个GH7节点及200–600nm五ROI全谱；GH3→GH5与GH5→GH7最大差分别4.66335e-4、2.01781e-4，均未过2e-5积分门。`m0_fq_01`退出0/364.26秒，F0/GH5、FQ/GH7各两次独立seed搜索已完整回收并审查；第二seed RMSE分别0.08039、0.09127，远高于第一seed约1.6e-4；全局DE均达到40代上限。逐文件归档及后处理脚本已本地保存，更新阶段A/B/C报告、状态、sources与代码索引。数值资格仍不支持积分收敛或M0稳定性；FW/FG完整波段缺原生对照，不插值补齐。详见[[04_Experiments/OAP_Input_Uncertainty_Transfer_20261025]]与[[01_Projects/OAP_Input_Uncertainty_Transfer_TASK_STATE]]。

- 2026-10-25：按用户要求继续数值敏感性分析，不因GH5→GH7未过既有积分门而停算。建立独立oap_input_uncertainty_transfer_20261025_v3，只增加GH9源积分阶数和两组新M0 seed，保留3300/3500秒限额、不改门槛；当前记录准备状态。当前设备为RTX4090、持久盘UUID匹配，但GPU UUID已不同于此前回执，详见实验报告。

- 2026-10-25 OAP入射场敏感性续作：修复独立v3 GH9预检审计计数和CPU/GPU单点对照阶数（两侧均GH9）；保留首次远端审计语法失败与首次nohup因日志目录不存在未启动的经历。预检通过93原生场与GH3/5/7各93缓存身份；仅启动单GPU GH9有界作业，首块77/93后按3300秒软预算退出75并写continuation，已取回回执。确认锁释放后续块`gh9_fq_02`现运行；未启动反演或更改门槛。

- GH9全谱已完成93/93节点、shape `[5,20001]`且有限；GH7→9最大差1.37025e-4，数值门槛2e-5未通过，按用户要求继续数值敏感性反演。首次M0 seed 2026102503因v3遗漏M0后端根目录读取的3个固定校准文件而退出1，保留错误回执；已从F0复制三项到独立v3 `data/`、登记SHA并加入口身份校验，未改M0科学模型，等待新run ID重跑。

- GH9-M0后端接线的两次启动失败均保留：01误缺固定输入文件，02把instrument.json当作known配置，二者均在拟合前退出1。新v4隔离版本修正为读取并校验F0 known.json，绑定本地校准副本与GH9观测SHA；同一GPU身份/数据盘通过静态预检，准备重跑未进入优化的两个seed。

- GH9 M0 v4：启动前5项输入哈希、known配置无未知参数键、与F0 known文件cmp一致、代码哈希、RTX4090/GPU UUID、持久盘UUID及共享锁检查均通过。`gh9_inverse_03`现运行；首seed 2026102503已进入7个局部候选步骤（中途RMSE约0.08–0.10，尚非终值），第二seed待跑。之前两次初始化失败和本次无目录的未启动shell尝试均保留。


## 2026-10-25 入射场数值敏感性续作：GH9全谱与M0双seed完成

- 按用户指示，即便FQ收敛门槛未过仍继续至第二种新增积分设置GH9（81源位置）全谱和M0双seed反演；未放宽2e-5门槛。GH9块1 77/93退出75并续跑，块2 93/93退出0；有限谱、节点SHA、CPU/GPU smoke和闭合通过，但GH3→5/GH5→7/GH7→9最大差仍分别4.663e-4/2.018e-4/1.370e-4，积分收敛不通过。
- M0 v4两个新seed退出0，但DE均40代上限，RMSE约0.0812/0.0803、最大残差约0.213；记录为高残差的数值敏感性结果，不是稳定反演。v3 M0接线两次失败、v4未启动shell尝试和本地审计一次输入路径失败均保留并注明。
- v5本地后处理审计运行成功，生成逐ROI谱差、seed汇总、GH9残差、两图和SHA manifest；更新实验报告、TASK_STATE、代码索引与sources。FW/FG全波段仍缺匹配的原生更大窗口/更密网格场，不插值伪造。
- 远端只读复核无相关活动进程、RTX4090空闲且身份/盘匹配，未重复提交。详情及数字见`wiki/04_Experiments/OAP_Input_Uncertainty_Transfer_20261025.md`。


- 2026-10-26 M0搜索策略任务：阶段A本地后验审计通过（六组观测身份/数组残差闭合一致；GH7 seed2501对GH9观测交叉RMSE 1.5455485e-4，三角不等式上界检查通过）。保留初始化/去重策略试验计划；云机别名解析到36.103.199.179但SSH 22超时，未能读取远端进程/GPU/数据盘，未上传或提交B/C。报告、任务状态和代码索引已更新；数值门槛未降低，连接恢复后按原预算续行。

- 2026-10-26 用户要求暂时停止M0搜索策略任务，待其后续明确启动。当前本任务没有提交GPU作业；因SSH超时，远端其他进程状态未能核实。相关自动化配置检查结果为已暂停/未找到本任务单独活动调度；任务状态页已标为人工暂停，不自动续跑。

- 2026-10-26：M0搜索策略敏感性阶段B/C在GPU-cloud4090恢复并完成8组，单GPU串行总墙钟601.136秒。v2因缺`LD_LIBRARY_PATH`在qualification前失败，日志原样保留；新v3只加入既有CUDA库路径，资格与数组审计通过。八组DE均达40代上限未收敛，最佳局部RMSE约1.54–1.65e−4；同观测同seed下profile/去重策略及两个搜索seed的最佳局部参数高度一致。完整范围与FW/FG缺项见实验报告，不宣称全局唯一或实验精度。新增本地v4数组审计、v5差值分析；更新代码索引、sources与TASK_STATE。

- 2026-10-26：按用户决定结束GH划分及相关数值误差分析分支，保留全部现有仿真结论、差解和未通过资格。更新`wiki/组会汇报/notes_1028.md`：补齐GH阶数/源位置对照、GH3→5→7→9全谱差、GH5/7/9当前S_both七参数偏差及残差；核实βx=+0.0008°、βy=+0.0006°，区分网页保存GH5与独立GH9，明确约0.04 nm仅为本名义无噪声算例量级。GH9已有结果留存，不重复算；不新增GH15、不自动改网页。同步任务状态与sources；未运行仿真、未访问远端、未修改科学代码或原始数据，既有其他改动保留。

- 2026-10-26：用户要求后续默认角度采用0.01°量级并交Executor重算；将名义腔体生成默认定为βx=+0.01°/βy=+0.02°，写入AGENTS长期规则，保留所有历史小角度结果。新建`TASK_OAP_TILT_DEFAULT_20261026_01.md`与独立状态页，固定GH5、一个全谱及两个新seed的同M0盲反演，明确入腔场可核验复用但旧样品Gram/观测不可复用、真值不作初值、单GPU预算和本地复现交付。同步notes_1028第8节、Active_Tasks与sources；已有第7节Tukey内容保留、不在本轮执行。当前为本地任务准备，无远端查询或新科学计算，不恢复已结束的GH误差研究。
- 同日交接：按用户明确授权，将新倾角任务书及SHA发送至现有`STACK | Executor`；接口回执成功，快照确认新turn `01a1777d-51d4-74f0-a5c5-661822cf0c47`处于inProgress。任务状态和组会笔记记录为“已交接，远端科学执行待实际回执”，不把会话active当作GPU运行证明；未重复启动旧任务。

- 2026-10-26：按用户要求在`wiki/组会汇报/notes_1028.md`第7节保留Tukey迭代重加权用于光谱拟合的待办说明，包含波长点权重、标准化残差及模型遗漏风险。未验证其对项目是否有帮助，未实现/运行拟合、未改反演模型或结果；论文信息取自用户提供的Paper阅读对话，未独立核验。同步更新`sources.md`。


- 2026-10-26：恢复`TASK_OAP_TILT_DEFAULT_20261026_01`。确认v1仅有本地预检、无云端运行；因前向`source_bridge`与M0来源桥名称歧义及动态观测哈希入口不匹配，保留v1并创建独立v2。v2改为显式载入冻结前向桥、M0 provenance模块改名、run级SHA输入清单，未改科学公式或搜索边界。24个Python AST、6个JSON、36包清单项与37条sha校验通过，导入接口分离测试通过，计划节点数93。GPU-cloud4090只读检查身份/盘/GPU/锁匹配且空闲，v2目录不存在；尚未上传或启动，未产生科学结果。下一步为云端静态输入复核后唯一启动块1；资源上限不变。

- 2026-10-26：恢复并核对`TASK_OAP_TILT_DEFAULT_20261026_01`实际状态。GPU-cloud4090机器ID、持久盘UUID及RTX 4090 UUID与冻结记录一致；未重提任务，确认既有v2块1 PID 98376正在运行。远端进度76/93原生GH5节点（约1054秒），400 nm中心模式CPU/GPU及探测器闭合smoke通过；全谱和盲反演尚未完成。更新任务状态与preflight快照，继续只监控当前进程。

- 2026-10-26：`TASK_OAP_TILT_DEFAULT_20261026_01`在GPU-cloud4090完成块1，βx=+0.01°/βy=+0.02°，GH5全谱93/93节点、五ROI×20001点及两个指定M0 seed均完成，worker计时1464.884秒、退出码0；因此没有启动只适用于退出75续跑的块2。完整239个输出/日志文件、32,046,373字节回收到本地，逐文件SHA与远端全匹配。400 nm实现smoke和M0回调闭合通过，但fullband holdout（201.113 nm最大差3.897699e-5）、原生采样/窗口资格未通过；有限源收敛未评估，实际设备未获资格。两个seed落入近同局部解，DE均40代上限、`success=false`。新增只读后处理包`oap_tilt_default_20261026_postprocess_v1`并输出analysis_01/02；更新实验报告、notes_1028、状态页、代码索引与sources。本条为无噪声条件算例，不代表实验精度或全局唯一解；未改网页/旧代码/旧结果/门槛，也未关闭云实例。


- 2026-10-26：按用户要求将默认倾角M0反演的DE上限从40改为60代做收敛检查；保留v2，建立独立v3及双seed新run，输入/seed/其他优化设置不变，v2候选未用作初值。GPU-cloud4090单RTX4090串行运行212.57秒、退出码0，36个远端输出文件SHA全部匹配；NPZ五ROI×20001有限性、残差闭合通过。两seed均`success=false`、`nit=60`，最后收敛指标2.01297e-8/1.86372e-8大于tol=1e-8；全局MSE下降但不等于收敛，局部最佳RMSE约9.1063e-4且拟合成功。报告、独立TASK_STATE、运行包及审计代码已保存并索引；没有自动提高代数或修改科学门槛。


- 2026-10-27 02:18：恢复执行`TASK_RECEIVER_ROI_INTEGRATION_20261027_01`，复核02:00交接与额度/进程后，P1 v3因`KeyError spatial`、P1 v2因CuPy scalar到NumPy隐式转换而退出（分别6.43秒、34.55秒，exit=1）。两次失败和首次传输/入口行尾问题均保留；远端GPU最后0 MiB、无Python进程、锁可用。P1控制未通过，停止P2/全谱/反演，因任务书修复次数和v1-v3版本上限到达而记录阻塞；详见TASK_STATE与issue页。

- 2026-10-27：按用户上传的紫色标题/粉色分隔线配色，制作接收端A（单头像面顺序测量）与B（五路独立支路、同步采集）论文风格两页示意PPT。每页包含结构图和方法流程，采用可编辑原生形状；B四楔片仅标为候选，并注明分支示意不代表真实排布。完成PNG预览人工检查和PPTX包/版面/Artifact Tool导入校验。未运行光学仿真、Zemax或反演，未改变接收端任务阻塞状态。代码和成品路径见sources。

- 2026-10-27：针对“B方案五路如何分光”不清楚的反馈，保留v1-v3并新增v4三页可编辑PPT：B总览框明确“四级依次反射取光、末级透射余光为第5路”，新增一页沿主光路逐片展示W1-W4及五路公式R1、T1R2、T1T2R3、T1T2T3R4、T1T2T3T4。说明R/T随波长和s/p偏振变化，不能假定等功率，B0等功率1/5只作理想上限对照；B1仍是候选，后表面鬼像和机械布局未验证。三页预览检查及PPTX包/版面/Artifact Tool导入校验通过；未打开原生PowerPoint或运行光学仿真。代码、复现说明和成品见receiver_roi_AB_diagrams_20261027_v4索引。


- 2026-10-27：接收端A/B任务v4在GPU-cloud4090启动block_03，远端包29项SHA/size、shell语法检查通过；约30.3秒后P1入口因`NameError: rotation is not defined`退出码1。无P1成功报告/continuation，P2未启动；失败日志/identity/runtime/exit/failure回执已回收到本地。4090结束后空闲。v4冻结代码保留不热改，更新TASK_STATE、代码索引、sources及issue页；数值/科学资格均未验证。


- 2026-10-27：按原一次修复授权建立receiver v4r1，只补`rotation`导入。发现并修复SHA/shell换行门禁后，远端29文件哈希/大小、sha256sum和bash语法通过；block_04约0.55秒后在P1前因包版本校验仍硬编码v4退出1。没有P1/P2/科学输出；回收完整回执，4090空闲。四块预算与修复权限用尽，未再修改/提交；TASK_STATE、逐文件代码索引、sources和issue页已更新。

## 2026-10-27 接收端同步结构 B1/B2 示意图 v8

按用户补充结构制作四页可编辑PPT：保留单头顺序采集A，并分别画出B1共用像面五位置取样与B2四级分光复制整场、五支路独立成像后选取不同ROI。B2加入用户给出的名义倍率、坐标和50 μm芯径换算。v6/v7保留，v8输出已完成人工逐页检查；finalizer包、布局、表格、导入检查通过。没有运行Zemax，实际反射坐标、器件参数、机械装配与串扰未验证。相关交付见`wiki/sources.md`及设计页补充。
- 2026-10-27：将接收端B方案澄清同步至`wiki/组会汇报/notes_1028.md`：分别说明B1共用像面五位置取样与B2整场分到五支路、各支路独立成像后取不同ROI，并标注近轴坐标/倍率/芯径假设及尚未验证的光学、功率和机械问题；引用既有v8示意PPT和设计页，未新增仿真或宣称工程验证。


- 2026-10-28：按用户要求继续接收端ROI加速，不受固定修复次数限制。以v4r17为实际执行基线；在A_D47节点270.875 nm NPZ/JSON/SHA及continuation提交后，精确PID 644650收到SIGTERM，block_25 exit143，未完成下一节点未纳入结果；随后确认GPU空闲、锁释放。独立v4r18_accel_v1本地24测试/manifest通过并上传；block_26在光学对照前因`load_native`四值返回误解包为三值而exit1，原始日志/身份/环境已回收，标记为接口失败。v2独立修复并新增测试，本地25测试/哈希/AST通过，云端SHA和bash语法通过；block_27于00:59:05+08单卡运行比较，尚未收到实际对照终态。没有宣称GPU等价、缓存可复用、全谱或P4完成。详情见`wiki/01_Projects/Receiver_ROI_Acceleration_20261028.md`与任务状态。


- 2026-10-28：接收端ROI重复变换优化继续。v2 GPU block_27因比较脚本把receiver_power_polar()五元素数组当字典而在比较报告前失败，原回执已回收；修复后独立v3 block_28在RTX4090运行139.209秒、exit0，24/24模式通过。最大Gram相对差8.62e-16、直接闭合相对误差1.60e-14；v4r17 A_D47 256.5nm历史节点Gram差1.47e-16、reference差3.41e-16、phase差0。共享Jones时52行变换本地一般/优化耗时均值约3.4–3.7；B1保持260行、约1.01，非全谱总加速率。v3缓存索引准备第一次因selection目标父目录缺失失败，无索引/无光学计算；独立v4修复目录创建、SHA/版本/缓存波长与有限性检查，32个本地测试和37文件manifest通过。v3冻结包与v4代码均已保存在本地、失败记录保留；v4尚未上传/运行，完整谱与P4盲反演仍未完成。详情见任务状态、代码索引与版本结果页。


- 2026-10-28：接收端ROI加速v4恢复。云主机身份/盘/GPU核验一致；v4本地32项测试、37文件冻结及远端逐文件校验通过。修正一次启动前检查命令的shell引用/工作目录错误后，缓存导入器成功只读校验并索引r17 A_D47的117个节点（199–271.5nm），索引SHA `bbc5712aef59fe040542a1d446a4cc967f80cefc726f1f4293520611c641dd59`；旧r17保持只读。随后唯一启动block_29 A_D47 spectrum（PID 675693，01:22:47 +08）；启动后4090约4930MiB/100%，作业进行中。完整谱、其余选定case和P4仍未完成；终态/节点/哈希检查后再续行。

- 2026-10-28：block_29按3300秒软预算正常暂停（exit75），A_D47 continuation 385/644节点至439.000nm；导入117个旧节点、生成268个新节点。回收节点、selection/cache index和作业回执到本地。新增只读审计脚本逐项核验385个NPZ/JSON对、哈希、签名、数组形状/精度/有限性及partial状态，全部通过；无完整谱/holdout结果。原冻结v4包未改，GPU/锁空闲。下一块block_30继续A_D47，任务未完成。

- 2026-10-28：block_29软预算暂停后，回收节点/日志/旧缓存并逐385节点本地审计通过。按预检后启动唯一block_30（A_D47谱续算），2026-10-28 02:23:06 +08，PID 697755，复用同冻结v4包；检查时4090约8696MiB/94%，运行中。无并行作业、未改代码，等待终态后再续。

- 2026-10-28 04:55：automation-2实际检查原接收端任务。Executor真实turn因usage limit失败，本次不主动续行/重试，等待下次两小时检查。04:57云端身份/盘/GPU核验通过，block_30于03:18:32正常exit0，A_D47 complete、644节点、报告5×20001点，8holdout最大3.90549e-6（原门槛2e-5）。已回收block_30回执及最终NPZ/report/continuation，三份SHA与远端一致；本次不运行科学模型或最终NPZ逐数组审计。GPU空闲、锁释放，B0/A_Yp和P4尚未完成，不暂停heartbeat、不创建新预约。见`wiki/06_Issues/Receiver_ROI_2h_Check_20261028_0455.md`。

- 2026-10-28 06:59：automation-2核实当前额度允许（5小时/周已用10%/60%）、旧Executor额度错误终态及云端空闲断点；身份/持久盘/GPU正确，A_D47三份最终产物SHA与已回收件一致，B0/A_Yp无目录。向原Executor发送一次绑定本task_id、v4r18_accel_v4、准确状态/本地回收路径的续行请求，回读新turn `01a17f97-9707-70c3-a441-94a7587e577f` active/inProgress。不重算A_D47，不重置/付费/切模型账户；后续GPU启动与科学结果尚待实际证据。详细去重回执见`wiki/06_Issues/Receiver_ROI_2h_Check_20261028_0659.md`，任务未交付，原heartbeat不暂停、不增建。
- 2026-10-28：block_30已exit0，A_D47 continuation complete 644/644，完整谱5×20001与8个holdout已收回。本地新增只读审计脚本逐节点验证NPZ/JSON、哈希、签名、Gram/reference类型/形状/有限性、最终光谱与门槛，644/644通过；holdout max_abs_R=3.905490342903661e-6 < 2e-5。谱SHA256=`89a3a05e7fcdb35b79254113b0f8bcd149436d7cfec32912526d1d4736261d8c`。随后云机身份/盘/GPU、进程、锁和断点预检通过，唯一block_31于07:05:50 +08启动B0；PID 786977，v4冻结包manifest SHA=`84d77c498b11146f37a2f49a9a90cdbec01aa825cb7b757943c3be381692b276`。当前B0计算中，P3其余案例和P4尚未完成。
- 2026-10-28：B0 block_31按3300秒软预算exit75，continuation paused_soft_budget 283/644至375.250nm；本地回收节点/回执，新增只读审计283/283通过，报告及哈希登记在v4结果目录。断点/selection/冻结包SHA和GPU锁核验通过后，block_32于08:04 +08启动B0续算，PID 809750；当前单卡运行中，未运行A_Yp/P4。

- 2026-10-28 08:58：automation-2核指定Executor同一turn仍active/inProgress、无额度/执行错误，已识别block_32正常暂停并回收。08:59云端身份/持久盘/GPU及冻结包SHA一致，block_32起止08:04:00–08:59:09、exit75、stderr空；B0检查点539/644至535.250nm，GPU空闲、锁释放。读取本地A_D47完整审计passed及B0 block_31的283/283审计passed，未重复计算/审计、未向活跃Executor发续行，派发和启动数0。539节点回收审计及后续启动由同一Executor继续；B0/A_Yp/P4和最终交付未完成，原heartbeat保留，无新预约。

- 2026-10-28 09:00：B0 block_32在3300秒软预算正常暂停（08:04:00–08:59:09 +08，exit75），continuation 539/644至535.250nm。本地回收累计539个节点与运行回执，新增只读审计脚本通过539/539，报告位于v4结果lock_32/block_32_integrity_report.json。身份/包版本不变，PID退出、GPU空闲、共享锁可取；B0仍有105节点，后续从此断点续算，不重算已完成节点。A_Yp/P4尚未开始，任务未完成。

- 2026-10-28 09:06：block_32完成回收，B0累计539/644节点的本地只读审计通过；软预算exit75不是失败。预检期间SSH一次超时，TCP/SSH恢复后重新核验云机、持久盘、GPU、包SHA、断点、锁和无活动进程才启动block_33。09:05:41 +08唯一续算块启动，初查542/644、GPU92%、锁由本任务持有；后续等待终态，未运行A_Yp或P4。

- 2026-10-28 09:30：B0 block_33从539/644断点续算到644/644，09:27:50 +08 exit0。全谱/continuation/report和节点数据已回收，8个holdout最大3.134231946311239e-6低于2e-5；本地只读审计644/644通过，谱SHA=`fa9863d91e6bcf56e1261ee66e1c03dceef30a4c0b24fe05f1d4c728e08cce03`。GPU释放；A_Yp/P4未完成，继续执行。

- 2026-10-28 09:36：B0全谱及holdout本地审计已通过后，校验selection为A_D47/B0/A_Yp；云端身份、包哈希、完整断点、无A_Yp旧进程和GPU锁均通过，block_34于09:34:47 +08启动A_Yp，初查3/644，单卡运行中。

- 2026-10-28 10:58：automation-2核原Executor仍active/inProgress、无错误；10:59:59云端实查A_Yp block_35准确PID865586运行约24分40秒，399/644至447.750nm，stderr空、未有终态。身份/盘/GPU UUID、v4 manifest和缓存导入索引SHA不变，RTX4090约8696MiB/95%，共享锁由本任务持有、盘余4.1GB。读取本地block_34的284/284审计passed，不重跑/不打断/不派发（各0次）。A_Yp/P4/最终交付未完成，保持原Executor继续和原heartbeat，正常状态不另通知。


- 2026-10-28：建立8769可编辑参数独立v4，不覆盖v3。开放五ROI独立坐标/直径、接收NA、离焦、瞳和ROI积分点、GH有限源阶数及尺寸、几何节点、波段、ILS、输出采样；反演候选范围和预算可设。7项本地参数契约测试、页面静态检查通过。原生512²/1.6mm场、OAP/材料和仪器校准仍绑定现有数据，缺少匹配包时不开放数值伪切换。PowerShell代理路径曾返回502；绕过代理直连确认8769为v3且网页任务列表为空。云RTX4090正执行另一项接收端计算，因此没有部署v4或启动GPU任务。详见`wiki/01_Projects/TASK_WEB_PARAMETER_CONTROLS_20261028.md`。

- 2026-10-28：按用户“先规划、我来审核”新增`TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01`草案。B1明确为共用像面五位置直接取样，排除旧代码同名楔片分光；先核芯径/外径/倍率与实体间隙，再用原生反射、衍射PSF/必要POP、非序列局部装配验证200/400/600nm的坐标、通量和串扰，区分非相干标定与腔体相干场。400/440μm、倍率2为待审核假设，局部数值预算不当工程精度指标。仅新增任务Markdown及索引，未派发Executor、未运行Zemax/GPU/仿真、未改现有模型/网页/运行任务。

- 2026-10-28 12:54：automation-2原任务验收。读取三份P3审计通过，P4 v5六组complete/exit0、六组summary/continuation/谱18项SHA与封存审计一致，18个冻结包文件SHA无差异；DE6/6仍在60代未收敛，M_R独立全带标定缺失按任务书明确不支持。发现Executor将修复不限误解为DE1000代，已启动p6_v1的A_D47单块；Research单次范围纠正，Executor承认无明确授权、当前块自然收尾后不再增组/续块，未强杀/重启。原定结果和报告已交付本对话，automation-2通过原生工具置PAUSED并view/本地配置回读确认；未创建新预约。详细检查、源码/结果/哈希及回执见`wiki/06_Issues/Receiver_ROI_2h_Check_20261028_1254.md`，暂停预约不等于停止运行中云进程。

- 2026-10-31：用户明确五路同步优先、三路备选后，要求200–600 nm/FWHM≤0.04 nm自主方案与预算核查。新增`wiki/04_Experiments/Multichannel_Spectrometer_Design_Budget_20261031.md`并同步sources、旧可行性页入口：五纤Echelle＋单大面阵概念案、400→50 μm入口NA/通量条件、约76级/全场最小间距未验证、标准25×50 mm光栅无法容纳约88 mm足迹。公开标价仅核小件，明确US$330的具体OAP为400–2000 nm不合格、相机/大件仍询价；110–260万元为未报价工程估算而非成交/含税总价。未运行科学代码/仿真、连接云端、联系厂商或派发任务，现有ILS/P1不改。

- 2026-11-01：按用户要求以现成原图解释阶梯光栅＋棱镜的宽带高分辨率获取过程，联网核论文原理图、厂商级次图、实际仪器五纤局部帧及ESO/Shelyak提取说明；设计报告第9节原样嵌入远程图片并注明来源/图号/许可与适用边界，三个图片URL HEAD均200。未自绘、下载修改图像、运行仿真/科学代码、连接云端或启动新任务；多纤实际例子不冒称本项目指标已通过。同步sources。

- 2026-11-01：用户要求先审核Zemax多光纤Echelle＋交叉色散棱镜方案，再交Executor；新增独立`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`任务书/状态并同步sources。明确此次目标0.020 nm取代此前0.04 nm讨论，400 μm完整芯面与低NA0.00625是假设而非实测、NA0.02/0.10/0.22另给接受损失、约0.1倍真实反射缩像、单块8k/9 μm名义面阵、统一实体结构/探测器多级次、有限芯原生PSF/像元积分与串扰/覆盖放行。核Ansys官方grating线密度0.079 lines/μm、多配置及效率限制；无任务科学代码/模型运行、远端、采购、旧B1阶段恢复或Executor派发，等待用户审核。

- 2026-11-01 14:27 +08：用户直接批准多纤Echelle任务三项条件并要求遇问题自行修正持续推进。任务书/状态已登记完整P0–P4本地执行权限和不放宽目标/保留失败/独立版本边界。派发前核原Executor旧B1 P1 turn completed、列表notLoaded；另一Executor (2) active不干预，本机未见OpticStudio或本任务版本目录。准备仅向原thread派发一次，不把旧结果或消息送达当本任务执行通过；后续回执另存。

- 2026-11-01 14:28起：向既有`STACK | Executor`实际发送一次`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`，工具返回原threadId；新turn `01a195cb-d0b0-70d3-85b0-078375e30978` inProgress/error=null，已明确接收并执行规则/进程/原生API及材料资料前置核查。Research回执`wiki/01_Projects/Multifiber_Echelle_Zemax_Dispatch_20261101.md`与状态/sources同步。尚无本任务原生模型/光谱或数值资格，未创建新会话/定时/远端任务，不干预另一Executor。

- 2026-11-01 14:36–14:39：用户报告Executor误答旧B1 P0。Research回读同一turn确认其先写新Echelle v1并通过API探针，contextCompaction之后改答旧任务、14:33:17 completed，当前idle且无OpticStudio；不是只有历史窗口误读，也不是光学失败。新任务6代码/6探针日志保留，配置/入口/API JSON三项SHA记录。新增问题审计与独立EXECUTION_ANCHOR，纠正过时运行状态，要求恢复/阶段/最终任务身份复核及独立版本入口硬校验/无追迹负测试。14:39:40向同一已停Executor单次纠正续行，未新建会话/副本/预约，不以旧B1产物验收；校验实现/恢复执行需后续证据，不预称全局机制生效。

- 2026-11-01 14:40–14:41：纠正turn `01a195d5-ceb4-78c3-99a9-b12922e07d3e`已明确恢复Echelle；独立v2入口身份校验已保存，Research读回无追迹测试2/2通过：正确ID配置返回0、旧B1/错误路径组合返回2且无科学输出。当前支持入口组合负例被拒绝，不是所有分支全覆盖，也不能自动防止助手纯文本串线；任务专用恢复锚点/结束前核对仍保留。问题页/sources已同步，科学计算继续由Executor执行。

- 同次SHA复核补充：v2身份测试后原生入口源码已有变化，登记821d1b...与当前a09444...不同；不能把旧2/2外推为当前版本通过。静态校验仍在connect之前；已给Executor一条针对实际新差异的核验请求，要求冻结当前入口/保留旧测试/另存新正负测试与SHA后继续。未由Research运行科学脚本。

- 2026-10-28 13:25—13:29：用户批准B1共用像面任务仅P0，并选择400/440 μm、倍率约2为主方案、50 μm为备用。Research更新任务书第8节及独立状态，向既有Executor `01a169a0-5a23-78b1-8f42-4a0560789ec4`发送一次P0请求，工具返回送达；接收方当前另有active任务，不打断运行。P0限定本地尺寸/装配条件与API最小无追迹检查，P1及后续光学仿真未授权；未由Research运行科学代码、远程命令或新增定时。交付后独立复算间距、核来源/哈希，分别判断P0交付、裸纤名义几何、完整装配与API条件。

- 2026-10-28：接收端P6独立收敛跟进完成。正式P4 v5的六次DE仍按原60代上限判为0/6收敛；独立P6 cap=1000的六组在220–252代满足同一DE停止条件，最优局部拟合6/6成功。五组v4加P6 v1原A_D47/seed1；v2因漏冻结源文件、v3因漏模型/仪器输入在拟合前失败，均保留。一次把本地专用预检误在云端调用，未进入拟合；正确云端静态检查和本地预检通过。六组全谱/continuation/summary完整性通过，回收文件云端—本地SHA 144/144匹配；GPU空闲、无P6活动进程。报告、状态、Active Tasks、sources及代码索引已分别更新。P6只支持这六组无噪声条件M0的优化器停止结论，不代表全局最优、唯一性、实验精度、M_R或L4科学有效性。

- 2026-10-28 14:18—14:20：用户确认B1 P0通过并批准下一阶段。Research读取实际P0清单/报告/20行几何/API记录，核6代码+12结果+5来源+5知识页共28项SHA与manifest一致（manifest SHA=`06991a9eacb6de0fdb4e77c48fd038deb444a4373029434076d50750fc4b4fe0`），未重启API或仿真。保留裸纤60 μm名义间隙、未知涂层/支架/扇出及P0复现说明启动措辞问题。更新任务书第9节和状态后，向idle的原Executor发送一次P1真实反射与共同坐标任务；仅本地原生几何模型/追迹，独立p1_v1代码/模型/结果目录，不扩展PSF/POP/串扰/全谱/反演/GPU/网页，不自动进入P2。P0封存文件不改写，可变wiki更新不冒称仍匹配历史SHA。

- 2026-10-28：完成`TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01`获批P1并交Research审查。独立保留v41–v53修复链；v44名义双OAP模型保存/重开回读通过，v45原生追迹覆盖200/400/600 nm、110场点×9瞳射线及五端全部10对间距，反射/正向传播/共同像面几何核验通过；v46导出OpticStudio原生布局。v53纠正输入NA坐标与ROI单位派生，最终倍率约2.00044、映射ROI约400.088×400.087 μm、像方有限射线NA约0.006277，五端最小裸包层名义净距+59.766 μm。清单37项缺失0，manifest SHA256=`cabc014debcb303201f6fea9d0dac674951449437e73040b96cc14b91b16535b`；复现说明、结果、索引已更新。名义裸纤间隙不等于实物装配；产品镀膜/支架/扇出等未知，未做P2 PSF/POP/串扰、全谱或反演。状态停在Research审查，不自动进入P2。详见`wiki/04_Experiments/B1_Shared_Image_Zemax_20261028.md`及v53交付目录。

- 2026-10-29：按用户要求调研“一台谱仪＋面阵同步接收多根ROI光纤”。原厂资料支持线形出纤、多轨同步读取；明确每纤通常为多行谱带，不是裸CCD每行天然可分光。新增`B1_Multifiber_Imaging_Spectrometer_Survey_20261029.md`，区分成熟多纤成像技术与尚未确认的五路200–600 nm/0.02 nm组合指标、Echelle第二维占用、400 μm缩像与出纤NA/通光及高阶重叠。更新sources；未更改ILS/网页/P1模型，未执行科学代码/云端/新Executor任务或联系厂商。若干厂商PDF只能核搜索索引条目，访问限制在报告明示。

- 2026-10-29：按用户批注要求在上述完整报告第1节插入论文样式连接示意图。使用本机既有Matplotlib绘制四分图：共用像面取样、独立纤芯重排、单级成像谱仪/面阵、多行谱带提取；白底紫粉细线，附非等比例/非Zemax/非科学数据及指标未验证声明。保留v1初稿，v2调整纤芯连线防止被误读为合束；PNG视觉检查通过，SVG保留文字/矢量。完整代码/配置/命令/依赖/输出SHA及visual_review本地保存，逐文件代码索引/sources同步；未运行光学仿真、远程、反演或变更ILS/P1模型。

- 2026-10-29：完成薄膜计量方法定向综述，新增`wiki/02_Literature/Thin_Film_Metrology_Methods_Review_20261029.md`并同步sources。以当前参考面/五ROI光谱干涉方法为对象，对照单层、少层纳米膜、DBR/EUV/晶体超晶格/3D NAND，核原始论文、BAM参考程序、NMIJ约10 nm层证书、厂商精度与速度脚注、采购及使用收费记录；明确最接近的已有技术为光谱分辨白光干涉。区分重复性/准确度/不确定度、平均周期/逐层厚度、采集/解算/整片吞吐、预算/成交/小时费。没有新增科研代码或启动计算、远程任务、仿真、实验或网页改版；访问受限的全文和未取得的可比报价如实登记，不以调研结论替代项目实测资格。

- 2026-10-31：用户追问200–600 nm/0.04 nm商用品与自主设计难度。查询原厂现行ARYELLE400宽带CCD Setup3（192–930 nm，R15000）及发布记录，按标称R推算600nm线宽0.04nm，明确单通道已有候选而五纤全组合尚未确认；旧2014同名Setup3 ICCD不得混用。新增`Spectrometer_200_600_004nm_Feasibility_20261031.md`并回链原调研，说明单级2万横向像素预算不约束二维Echelle、UV/入口NA/五轨/像差/装调与校准等自主难点，建议先OEM询证和格式设计。仅调研/Markdown更新，无科学代码、仿真、GPU/SSH、厂家联系或新Executor任务，未更改原ILS。

- 2026-11-02：用户在P0通过后明确要求继续B1 P1。复核既有P1封存manifest所列37项文件，当前大小与SHA256全部匹配；OpticStudio进程检查为空。Research只读复审支持本机名义双OAP真实反射、正向传播、固定共用像面与有限射线映射等P1限定范围。发现v53派生JSON内部版本字段误标v47，新增独立v54元数据更正脚本与副本，不覆盖v53、不重跑OpticStudio；脚本验证其他字段逐项一致，输入SHA=`1a95e70420227f5ee7fa3e56055980d27032edb106d8f0a0e0422e0754e0ecad`，更正输出SHA=`bbaa406e5b3c4398bb77c44bdf05086fb634d97196f45be25bad93bb43091898`。同步更新B1状态、实验报告、代码索引和sources。产品机械/涂层等仍未知，P2 PSF/POP、串扰、耦合与全谱均未做；停在P1，未进入P2。


- 2026-11-02：按“Executor contextCompaction 后回答旧 P1”确认结果，未重查线程串线、未重跑v43、未启动P0–P4。只读回读v43 continuation/result/checkpoint及进程状态：脚本声明完成、15行物理审计+15色散、200/400/600nm，但全部仍有损失，科学资格未通过；OS退出码未保存，当前匹配进程未发现。用官方`create_thread`新建持久Executor `01a19a64-0bd6-7472-a729-713d98ce8b5d`，不fork；Research `01a169a0-33d7-76f2-92bc-8b0b8b22c591`和旧Executor `01a169a0-5a23-78b1-8f42-4a0560789ec4`保留。新增按任务绑定与严格task/request/thread/report路径信封；旧答复保留但标为`invalid_output`，正确任务线程/状态哈希在派发、接收、缓存和最终验收复核；支持App Server已记录的`contextCompaction`事件边界检查。官方原生直接发送无法被本地协调器拦截，明确要求走共享outbox的prepare-task→原生发送→request_id collect。37项离线测试全过；没有新科研计算。详情见`wiki/06_Issues/Executor_ContextCompaction_Task_Crossover_Repair_20261102.md`。

- 2026-11-02：协作修复摘要已由官方 send_message_to_thread 发送至原 Research 线程；工具返回目标 ID 相符，read_thread 回读到新 turn `01a19a6c-4fdb-7531-9a80-ccb965660abc`（当时 inProgress，含派发工具输出）。绑定中已留 handoff 回执。这里只证明已送达该线程，不宣称 Research 已完成审查；未派发 Echelle 科研请求。

- 2026-11-02：向Research补发39/39最终测试数（37/37为中间记录）及任务包SHA正负测试结果；官方线程回读turn `01a19a6e-661c-7323-afbd-b36c465c45c8` completed，Research确认仅为协作修复、不触发科研计算。任务绑定的STATE及12个任务包文件SHA全部复核匹配。


## 2026-11-02 双 Agent MCP 桥第二阶段

新增项目级本地 STDIO 桥和最小工具；模拟任务产生独立 request_id 并写入调度器受理记录，重复提交去重且不可派发。Research 桌面指定线程实际未发现工具，验收未完成，原因待查；未发送 Executor 任务或执行科研仿真。详见 `wiki/01_Projects/Agent_Collaboration/MCP_Bridge_TASK_STATE_20261102.md`。

- 2026-11-02：实现常驻双会话调度器试验版，7 项模拟测试通过；真实只读任务完成任务生成与执行报告，因证据字段缺失暂停，未完成审查。队列授权来源未能独立核验，服务停止；详见 `wiki/01_Projects/Agent_Collaboration/Resident_Scheduler_TASK_STATE_20261102.md`。

- 2026-11-02：`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`在P0前置门后已历经P1并继续P2。v60本机OpticStudio原生计算五路×37个完整400 μm圆芯等面积源点（185个Huygens PSF），400 nm/56级，128²瞳、256²像面、0.5 μm像面步长、非归一化；185/185完成、errors=0、应用关闭。初步投影LSF 0.007820–0.008275 nm，明确未做充分收敛，不能称全带指标通过。v60 manifest清单564项仅`local_run.log`因Tee在manifest后追加而哈希不同；185个原生PSF NPZ全部匹配，保留原件。v61像元积分审计在读取数据前因ROOT少一级失败并保留JSON；v62独立修复后复核185个NPZ，0.5→0.25 μm像元积分五路满足FWHM绝对/相对变化与功率变化限。v63仅将同一哈希固定计算引擎的瞳采样128²→256²，另存模型/结果，185/185完成、errors=0、应用关闭；五路FWHM变化2.13e-6–4.13e-6 nm、相对0.0233%–0.0521%，原始面积积分功率变化0.4317%–0.4746%，通过对应门槛。控制台有一条`FRU__delta_init(): Attempt to start when running!`提示，未见计算错误但根因未查。v62与v63 manifest当前自核均缺失0/哈希不符0；P2仍待原生像面采样/窗口、源空间节点加密、波长差分和代表波段/全带。报告、TASK_STATE、逐文件索引及sources已同步。

- 2026-11-02续：v64按每路v63边缘行/列占比最高场点做10个原生Huygens像面网格/窗口分析（256²瞳、512²像面，0.25 μm同窗与0.5 μm扩大窗），10/10成功、errors=0、manifest32项完整。v65核对v63/v64来源595项SHA全匹配并比较原生网格，因每个源点按两设置重复列出，v66核验五组完全相同后保留五个唯一场点。五场点同窗像面加密积分强度差≤0.0000755%、峰值最大差0.152%；扩大窗口新增捕获强度0.3896%–0.3963%，低于任务书功率变化1%限。仅为五个边缘场点筛查，不等于185源点完整芯收敛或全芯FWHM通过。v64控制台亦记录非致命但未解释的`FRU__delta_init(): Attempt to start when running!`提示。所有旧版本/输出保留；报告、状态、索引、sources同步。

- 2026-11-02续：P2源节点积分对照启动。v67误用缺少pythonnet的Anaconda解释器，在OpticStudio连接前退出，失败回执保留；依REPRO另建v68，使用现有POP_V2环境。v68在写入本条时已完成158/455个91节点/纤芯原生Huygens点，errors=0，单一OpticStudio进程仍运行。37与91点集不嵌套，后续结果只能解释为两种离散积分设置对照。

- 2026-11-02续：v68已于20:10:11 +08完成455/455个400 nm/56级原生Huygens场点，errors=0、数组有限、OpticStudio自有应用关闭。v69只读比较保留但有v60/v63节点标签混写；v70独立更正并审计v63（37点、256²瞳）对v68（91点、256²瞳），核对源清单563与1373项均全匹配、640个场点数据及固定探测器像素格点，输出清单2项匹配。五路功率变化−0.00193%至−0.00285%，投影FWHM变化−0.00020033至+0.00023423 nm；纤路3相对变化+2.99445%接近3%限，像素图相对L1差异7.21%–9.77%。非嵌套源点集使该结果仅为单色有限积分设置敏感性比较，不宣称源积分收敛或全带资格。v70代码/复现说明与结果另存，SHA写入交付manifest；TASK_STATE、实验报告、代码索引和sources已同步。
- 2026-11-02续：P2 v71 181节点/纤芯原生Huygens于20:20:50 +08启动，运行前未发现OpticStudio进程，固定400 nm/56级、五路完整400 μm芯、256²瞳、256²/0.5 μm像面及9 μm非归一化像元积分；905个场点。20:23:20 +08检查为6/905、errors=0，Python PID 25332/OpticStudio PID 1848仍在运行。代码和复现说明SHA记录于P2报告；当前不重复提交，需待完整结果后审计。
- 2026-11-02 21:46 +08：按用户要求暂时挂起v71；Python PID 25332和OpticStudio PID 1848仍存活，未终止。检查点286/905、errors=0，286个Huygens NPZ数组有限（256×256），尚无全批像元积分/LSF或交付清单。任务状态页与实验报告已追加暂停快照；不得按旧的“运行中”记录恢复或重提任务，恢复前须现场复核。


- 2026-11-02续：新增Echelle Python处方复核v5。只读解析固定v20/v57/v71 UTF-16 ZMX，按坐标断点重建12面姿态；与v20原生面位姿最大差6.36e-13 mm。独立几何传播五条400 nm/m=56中心线，v20逐面交点最大差2.16e-12 mm、段方向差3.33e-15 rad；基于共享上游R1→R2命中弦线种子传播当前v57处方，五路终端detector-local位置最大差1.54e-12 mm。v57/v71活动面0–36相同，辅助面37–38孔径略有差别。方向字段首轮按全局方向解释的失败结果已独立保留；最终只用交点坐标种子。结论限于L2几何复核，不是独立源面起始、完整芯PSF/像元积分LSF或200–600 nm分辨率资格。详细输入/哈希/代码见v5报告与manifest。

- 2026-11-02续：新增独立Python v6从纤芯面/NA真实任务源出发的有限几何复核与全部75个舍入工作级次的低/中/高+交接扫描。重建源数组与v43三锚点逐项一致；90条原生代表光线逐面最大误差9.14e-12 mm且首损失类别逐条一致。375条精确中心/芯边/NA锥边界测试中320条到达终端面，55条NA边界光线与P2实体相交（200/400/600 nm为24/16/15）。级次扫描1865条主光线均投影在面阵内，1221条未预测到提前碰撞；其余相机镜面或探测器面遮挡警报，需确认真实有效面/机械语义。覆盖与全带FWHM均判INCONCLUSIVE，未运行衍射/PSF批次；v71未触碰。代码、报告、输入/产物哈希清单见v6目录；索引与sources已同步。

- 2026-11-03：独立Python v7完成真实v57出口瞳单点FFT/像元窗口原型（f1/n21、400 nm/m56），保留zero/actual OPD的2048²复场/强度、9–101窗口及21² direct-RS对照。actual OPD 101²窗口捕获99.9725%栅格Parseval归一功率、边缘环0.00587%，局部色散LSF FWHM 0.0022045 nm；FFT与16k样点direct-RS图RMS差0.1874%，误差尚未闭合。该结果不证明400µm整芯或200–600nm全带；验收仍INCONCLUSIVE。脚本/数据SHA、复现和下一步见v7 checkpoint。


- 2026-11-03：新增独立v75后处理恢复。未重跑Huygens；校验v71导入552点/1656个来源文件、v72剩余353点、905/905总场及5路像元响应。终验manifest 3800条记录SHA/大小匹配0项失败，905个唯一256² PSF NPZ全部成功解码且为有限正积分。五路400 nm/m56投影LSF 0.007861–0.008082 nm；91节点v68对照最大功率变化0.00207%、最大FWHM变化0.0000860 nm/1.067%；局部色散差分稳定。源节点集非嵌套，严格全芯积分收敛未证明，结论不扩展为全带。保留控制台`FRU__delta_init(): Attempt to start when running!`提示，API关闭且报告errors=0，提示根因未知。v71/v72未覆盖、v73/v74失败回执保留。


- 2026-11-03：v57固定模型几何标定已完成0.25nm PCHIP校准 + 0.125nm直接中点留出，375分支、17,508点。等效波长残差max 5.001e-5nm/RMS3.879e-6nm；二维像素残差max0.4501px主要沿跨色散轴，色散分量max0.04693px。规则和SHA见v7 `CHECKPOINT_v57_fixed_calibration_0p25nm_20261103.md`。它仅验证中心线几何映射；f1/400nm/m56、37源点实际波前PSF非相干整芯运行PID24300已启动，BelowNormal，结果未完成。

- 2026-11-03续：v57整芯PSF低采样原型完成f1/400nm/m56：v60实际37源点各自32×64瞳、2048² FFT、0.5µm像元积分后按等面积权重非相干叠加。固定51²全局探测器窗捕获99.6847%模拟Parseval功率，色散FWHM 0.0079171nm，41→51窗改变量0.000162nm。该值只对一个纤路/λ/order局部有效；芯面面积求积、瞳样本、亚像元和全带仍未收敛。128²瞳整芯尝试137 CPU秒未完成首源点，回执已保存并停止自有PID24300；后续用可逐点checkpoint的低采样筛查。输入/产物SHA在v7复现说明和manifest。

- 2026-11-03续：v57局部数值误差维度已分离：f1/400nm/m56/N37，瞳32×64→64×64令FWHM变化−2.935e−6nm；像面subpixel0.5→1.0µm变化−3.377e−6nm；源面积节点37→91→181为0.00791712→0.00796906→0.00794980nm（非嵌套差值，不是误差界）。排查并保留v2 checkpoint文件名漏掉subpixel导致的0.5/1.0µm碰撞；22/37的部分1µm结果作废留档，0.5µm基线由聚合JSON/NPZ恢复，数组37/37相同但ZIP字节哈希不同，修复runner v3改为参数隔离目录。全带候选调度739条转移bracket合并为722窗口。有限芯交接主光线筛查PID9832在BelowNormal运行；阶段检查4750/6606任务完成，结果仍不含NA/衍射/LSF/效率/实体，不能作全带PASS。详情、哈希和复现见v7 checkpoint/reproduction。

- 2026-11-03续：v57全带有限源交接几何screen v1发现并保留输入坐标缺陷（误将绝对源节点field_x/y再减offset，退化为中心点），该版本不用于结论；修复v2按绝对坐标重跑。校核v60五路各37节点最大半径0.198644mm、中心基准0.2mm芯半径内。v2完成6,606任务/37,830条chief射线，耗时30.94s；全带交接中心线有效侧739样点中5个代表芯点最小接收率0.432。50个最小面阵余量的全37节点目标级次接收率0.432–0.730，记录的m±1几何并集50/50覆盖37节点，但不含级次效率/真实指派，覆盖结论仍条件性。相关复现和失败记录见v7。

- 2026-11-03续：v57全带候选几何屏幕由v2绝对源节点坐标修正后完成，源点半径0.02325–0.19864mm覆盖在名义0.2mm盘内，权重均为1/37；739个有效交接侧五节点样本最小接收率0.432。50个最低中心线余量样点，单级接收率0.432–0.730，所测相邻级次几何并集37/37，但无级次效率/真实分配。f5/365.5nm/m60整芯N37首LSF运行完成，51²窗捕获95.447%、FWHM 0.038348nm（窗未收敛），保留为高风险但未判FAIL；v4失败因Windows路径超限，v5短路径修复。现以v6扩大到101²、PID11212持续运行，检查点18/37。

- 2026-11-03续：窗口扩展v6复核发现PATCH配置保留51，虽枚举到101²但超出数组切片，61–101结果无效，保留而不采用。修正v7将真实像元数组及嵌套窗口设为101²，f5/365.5/m60、37芯节点运行PID20852，检查点6/37，约29 CPU秒、252MB，BelowNormal。

- 2026-11-03续：识别原pupil FFT像元窗口未按8192²全局像元索引裁剪；未掩膜PSF/LSF结果降级为诊断，完整28节点PID20852已SHA固化并停止。active mask边界控制[-1,0,8191,8192]→[F,T,T,F]通过。f5/365.5/m60从51²和101²原始图做mask；fiber-center中心索引x=8194，101²有效区域48×101；Parseval接收功率窗81/101仅44.687/44.899%，FWHM 0.018000/0.018007nm，说明局部有效像元窗内宽度收敛但单阶阵列外损失约55.1%。同λm61全芯有效像元PSF检查PID22728进行中；全带验收仍不定。

- 2026-11-03续：修正v57 m60整芯结果的功率归一化混读与chief字段单位错名。0.448993735是101²局部窗/Parseval，不是局部绝对功率；绝对局部功率0.205942758小于全8192²阵列交集0.206654851，且37/37源节点满足子集关系。顶层`chief_detector_xy_mm`实际是µm，source_meta中的`chief_xy_mm`才是mm；fiber-center chief x=36.883148mm在阵列外2.128px，node21 x=36.862003mm在内0.222px。进一步完成m61/m62全阵列N37/FFT4096：三阶111个源点局部窗功率均不超过全阵列；全阵列/Parseval分别为m60 45.0546%、m61/62近100%。物理fiber-center 0.25nm PCHIP+0.0625nm独立留点三阶本地提取，m60/61/62宽度0.01800/0.02253/0.02864nm；条件性等权合成0.02500nm、归一分支平均0.02215nm。此提取仍是N37/32×64局部原型，不代表全带资格；m62 64×64 pupil加密PID17188 BelowNormal运行中。完整哈希和口径见v7 checkpoint/reproduction。

- 2026-11-03续：m62/f5/365.5nm整芯出口瞳径向采样N37、NPHI=64做NR32/64/128序列。每节点accepted_fraction恒1，但Parseval加权总量0.470489/0.452999/0.456541；FWHM分别0.028605/0.046995/0.075601nm（NR128在51窗0.063341、81/101窗0.075601nm），随瞳径向网格及窗口均未收敛。NR128的101²窗只捕获97.568%、尾环0.7185%，因此三阶联合分辨率仍无可判定值。继续NR256×64，PID26872 BelowNormal。结果SHA及限制见`CHECKPOINT_v57_center_array_and_three_order_extraction_20261103.md`。

- 2026-11-03续：m62/F5/365.5nm的N37径向瞳加密NR256×64已完成（PID26872退出，37/37源点）。Parseval为0.519215，101²窗捕获95.0203%，窗边界能量1.5353%，窗FWHM 0.069471nm；NR128→256的FWHM变化−0.00613nm，Parseval变化+13.7%，仍未收敛，不能作阈值结论。JSON SHA `8BEAE958B29541D8E3B94796464ED65554A810F4BF18CD833C362FF7660446F1`；完整表和复现命令在v7 checkpoint/reproduction。下一步转向复瞳重建/实际倾斜面积分与有限芯/全带自适应，不停止任务。

- 2026-11-03续：新增`v57_center_tilted_RS_fixed_pixels_v1.py`，绑定fiber5物理中心而非node21，拟合源角到出瞳映射、OPD及解析Jacobian，直接在倾斜探测器像素子点执行分块RS积分；全局索引active mask不归一化。脚本静态编译通过，尚未运行；现有拟合留出误差约OPD P95 1.35e−6nm，映射坐标P95约1e−9µm，但真实像元LSF误差仍待数值验证。NR128×128方位采样诊断运行中PID22324 BelowNormal。

- 2026-11-03续：NPHI128归因任务只完成8/37节点后按主agent建议停止，保留逐节点NPZ、stdout及哈希清单；明确不作为聚合/收敛证据。转向真实倾斜探测面二维像元面积积分RS烟雾验证。

- 2026-11-03续：真实倾斜探测器fiber5物理中心/m61/365.5nm固定像元RS原型v3完成3/21/51/101²窗口。51/101²投影FWHM 0.083582/0.165882nm，边缘能量7.33%/3.97%；二维峰相对chief像素从21窗(−2,−8)漂至51窗(+11,−19)、101窗(−14,−50)，大窗仍峰在跨色散边界，未收敛，不能据此判FWHM FAIL。OPD holdout P95约1.19e−6nm、映射坐标P95约1.21e−9µm。v1/v2代码错误及错误日志已分别保存manifest，无输出。新v4固定ray fit128×64并将传播积分独立加密至128×512，21²运行PID13788 BelowNormal，用于排查alias。完整哈希/表见v7 checkpoint。

- 2026-11-03续：v57倾斜面phase audit完成（12 targets, 6 grids）；局部相位<π必要网格全目标下界约NR519/NPHI2119，现有格仍欠采样。修正RS obliquity定义后，理想圆瞳v6二维像元Airy控制通过局部交叉（总patch功率误差约9e−5，LSF宽度差≤0.002µm）。真实v57中心9µm像素积分256×1024→1024×4096仍下降约94%，峰子点漂移；该结果明确未收敛，无FWHM结论。完整复现与哈希见v7 checkpoint/reproduction。


- 2026-11-03 v57 Python阶段检查：完成739 handoff midpoint/端点直接追迹、9轮边界二分和Top50 0.025nm局部加密；全阶m37–111在2663采样点逐点筛查，几何best-case及branch candidate schedule子集均无采样gap，但不含效率、NA连续性和实体遮挡。node1/node19倾斜面RS profile跨芯宽度差0.00464nm，未达0.001nm；局部3×3像素面积3×3→5×5总窗积分差0.0218%，最弱单像元峰归一差6.02%。node19像元面积层仍运行；不作为整芯/全带验收。

- 2026-11-03: Added v57 LSF estimator discrepancy audit. Same-node direct line FWHM and 1D binned line estimates differ by ~0.031–0.032 nm; since estimators are not equivalent, no FWHM acceptance claim is made. Started low-priority v57 finite-source/NA handoff-edge direct geometry screen (PID 28500).
- 2026-11-03: Saved node1 nsub3/5/7/9 direct square-pixel quadrature checkpoint summary (`.../node01_partial_summary.json`, SHA256 `863008A72807281A5D42B2ED125A25B2DB63AAC6C37C6AC19485C10E01CF6419`). It reports five representative pixels only; no extracted LSF/FWHM.
- 2026-11-03: Diagnosed 0.031–0.032 nm raw-versus-1D-binned FWHM discrepancy as a nearest half-height crossing switch on jagged/multi-lobed saved profiles; pixel-center offsets <4 µm are not the explanation. Crossing audit saved under `.../v57_lsf_sampling_definition_audit_v1/half_crossing_oscillation_audit.json` (SHA256 `73D4906ECAE43B256B326803FF53D183C262CB9FDDA60569F02182B0467F45A5`). No acceptance claim.
- 2026-11-03: Prepared and syntax-checked a separate exact NA boundary ray screen because the main 2×8 equal-area angular quadrature uses interior points and omits rho=1. It is deliberately queued after current runs to avoid CPU contention; no numerical output yet.
- 2026-11-03: PID26780 completed representative pixel-area integration normally; summary SHA256 `DD4D9B675A5728B1942C4D1EEB19243A77758AD1764C69DDF5A04F10A2F73BC7`. Per-pixel nsub convergence saved for nodes 1/19; still no extracted LSF/FWHM.
- 2026-11-03: Prepared a checkpointable 2 nm full-band screen across 5 fibers, 37 source nodes, and all saved candidate schedule orders (2,239 order samples; 1,325,488 ray traces at NA=0.00625 with 16 angular nodes). Syntax passed; numerical run is queued until current and exact rho=1 checks complete. It is a risk screen, not full-band proof.
- 2026-11-03: Reconciled full-band runner scope with taskbook P2/P4: P2 stability is ≤0.0005 nm and ≤3%; prepared branch candidate-order union is geometry screening only, not P4 condition A or B. Condition A needs independent calibrated/frozen ideal order assignment; condition B needs all reachable nonzero-weight orders.
- 2026-11-03: Full-band candidate-grid runner uses append-only per-order JSONL with a small atomic checkpoint replacement every ten order samples to avoid repeated full-checkpoint rewrites; stdout is retained by the run harness.
- 2026-11-03：完成 v57 实体遮挡资料核查并新增 `wiki/06_Issues/V57_Physical_Occlusion_Modelability_20261103.md`。任务书的 160 mm 等边截面/140 mm 棱长/约120 mm通光是可优化的设计种子；固定 v57 处方表没有实体顶点/侧壁，Python 光线模型仍为 `BODIES={}`。检索到的 free_space_v003–v008 CAD 未能绑定到此 Echelle v57，故不移用。现有几何只属清口径裁切；棱镜边界和支架/背体遮挡仍待实际实体数据或明确的假设包络模型。
- 2026-11-03：在核实脚本SHA、输出目录空且不存在同名活动实例后启动 v57 rho=1 精确 NA 边界补样，PID 23024 / BelowNormal；结果日志与断点位于独立 `v57_core_na_direction_boundary_screen_v1/`。这补测中心与8个 rho=1 方位角，不重复 fullband runner 的16个内部方向；仍是有限角度风险筛查。

- 2026-11-03：新增v57 full-core direct tilted-RS pixel-integrated extraction v1/v2。v1因右半高交点插值索引错误失败，错误保留；v2更正并编译通过，启动F5/365.5nm/m61、37芯点、NR8×NPHI32、11×11 ROI、3×3像元面积积分低采样烟测（PID 3572 BelowNormal）。该档未解析线型，不能作FWHM结论；高采样/扩大ROI/固定提取收敛及全带仍待完成。

- 2026-11-03：v57 F5/365.5nm/m61直RS全芯像元积分v2完成37/37低档节点，但六点PCHIP中心留出偏差153.278µm且11×11 ROI无左半高交点，结果明确invalid，仅保留诊断。v3改为0.125nm校准网格并排除目标波长，16×32瞳/15×15 ROI/sub3低中档已启动PID19044；此阶段未完成LSF收敛/全带验证。

- 2026-11-03：v3全芯37点完成但15×15 ROI边缘功率24.1%，profile未包住两侧半高，定位校准留点偏差降至0.391µm，仍不能判线宽。按要求固定同一sensor映射/像元原点，扩大31×31并将瞳采样升至NR32×64；v4 PID5732 BelowNormal运行中，每节点检查点独立记录。

- 2026-11-03：v4 37点/31² ROI/32×64瞳/sub3完成；F5/365.5/m61候选提取FWHM 0.05095nm，ROI边缘能量12.84%，故不能作FAIL或通过判定。v5固定参数扩大至51²，仅用于窗口收敛，已编译并即将启动。

- 2026-11-03：fullband candidate grid 2239/2239 rows完成。独立聚合v2校验1005/1005 fiber-λ组，16个内部NA方向的候选级次并集最低接收率1.0、无有限样点union gap；最低单branch接收率0.5出现在级次交接。所有数据仍仅clear-aperture/detector几何筛查，不是P4 A/B、连续NA或实体遮挡/物理效率证明。输入JSONL SHA 34C07805F5CD5EB3652EB656657189879FD9CF38EA8620C968728F1ECAB1B527；聚合输出v2 SHA见v2 summary。

- 2026-11-03：v5 37/37完成；51² ROI边缘功率7.462%，profile FWHM 450.548µm（0.08278nm），峰位+178.94µm，仍受窗口截断，明确不作FAIL。按要求固定其他参数、扩大101²开启v6 PID23808 BelowNormal，逐节点断点。

- 2026-11-03：完成v77受控规模吞吐小批：单实例5中心场337.2s；双OpticStudio实例各5场、总墙钟637.6s。continuation errors=0，输出和哈希核验完成；CPU秒只有运行中快照。因单/双实例CPU核数阶段及宿主负载不同，1.06×仅为表观比，不据此认定并行加速。记录FRU__delta_init关机警告，保留旧manifest并新增最终哈希清单、复现附记和实验报告。

- 2026-11-03：v6全芯p101 37/37完成；ROI边缘功率3.8968%，半高交点−454.172/+446.930µm接近ROI边界，表观901.102µm不可作有效FWHM。固定中心启动p201（PID21408，NR32×64/sub3，独立目录），窗口合格后才做瞳收敛。

- 2026-11-03：v6 p201全芯37/37完成，边缘功率1.9675%、半高接近±904.5µm窗边，宽度约0.3311nm但被截断无效。p101/p201逐节点重叠像元完全一致；p101区域仅占p201积分的25.2032%，新增区域占74.7968%。≤1%边缘功率是本次诊断门槛，不是任务书条文；任务书规定数值加密时总接受功率变化≤1%。启动p401 PID27076 BelowNormal。


- 2026-11-03：独立完成v6 node_01 chunk-size核验；26个像素在RS图像点块16/32/64下最大相对误差2.05e−16，耗时约0.0444/0.0448/0.0428 s，仅为小样一致性，不作为全图性能/科学收敛证明。结果 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_chunk_consistency_audit_v1/result.json` SHA `511ABEA007D030BCE916D541DCD30F102C1AA07FC294B09A731837449A154663`。
- 2026-11-03：p101/p201 ROI投影复核确认共同中心101×101地图bitwise一致。固定同样101色散列，仅变跨色散行数时投影宽度约904µm，但行边缘功率与累积能量仍未闭合；方形ROI由p101至p201的表观宽度约901→1802µm，半高靠近ROI边缘，是窗口截断而非有效仪器FWHM。任务书没有指定固定cross-dispersion aperture；候选须由独立标定冻结并在留点检验。审计结果 SHA `5EDF411AC45AD405E14BA73F1947199385BFC5478AB47534BA201B82E8FCDC64`。
- 2026-11-03：启动主NA=0.00625 handoff/边缘/低余量有限rho×phi加密，PID26332 BelowNormal，30/1492组阶段检查点；PID27076 v6 p401持续运行，node_06/37。两者独立输出；NA网格不是连续角度证明，且clear apertures only、BODIES={}。

- 2026-11-03：新增stress-NA gap分层重聚合。两套finite-screen一致105个gap key，全是NA0.02/0.10/0.22压力情景；主NA0.00625在已采样候选级union无gap。NA=.02 interior16均值接受13.084%（0–18.75%），首损以C OAP/R1/R2为主；NA=.1/.22记录首损均在R1。rho=1压力场景均1/9，只接受中心方向。结果为已存数据重聚合，不涉及真实实体/效率。summary SHA `2A2104AE67CFC306FF0EEF5C5D7807D5F9CF979551C9465AE975B28CDD875B14`。

- 2026-11-03：为直接检验handoff波长与角度交互，另起主NA v2 runner PID13100 BelowNormal，独立输出目录；对unique 722个fiber/λ中点任务使用0.125nm wavelength subdivision、嵌套8等面积径向×32方位内点网格和rho=1×64方向边界，候选order及邻阶直接追迹；尚在运行，有限离散点不能界定连续NA/波长。脚本SHA256 `7D5F976138ED16897D9CA0749B430EDFF4DE59F4E142DBF1D145CA63285244B4`。

- 2026-11-03：启动v57直接RS GPU迁移支路。确认PID27076 v6 p401、PID26332主NA v1、PID13100交接中点v2仍由CPU侧运行，均未停止/重启/覆盖；v6 p401日志本次读到7/37。新建隔离的NumPy/CuPy float64/complex128 direct-RS kernel和v7 backend runner；静态编译及“反向撤销仅有的dispatch/输出隔离改动后与v6源文本完全一致”检查通过。未运行GPU/物理仿真。指定云主机公钥连接TCP/22超时；本地known_hosts的ED25519记录SHA256 `6JOIwht78qHRylGb9bQ7lcTzoNYZL96cS+iQraatO0w`仅是旧信任记录，不代表在线校验。GPU/driver/runtime/持久盘/计费不可核实，故阻止提交；代码/输入SHA和probe记录在`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/`。

- 2026-11-03：新增独立v3局部严格嵌套采样器，保留v1/v2同波长方向父点并插入u=rho²区间与方位角子点，rho=1边界另行加密，另留独立holdout。静态编译、父点包含与area-weight和为1检查通过；未启动追迹，待当前v1/v2阶段数据足以冻结critical candidates后运行。脚本SHA `1118A41E89231CA107726541A32BDF332CD5AFACFB8945E3F97AF90B6309925D`。

- 2026-11-03 margin单位审计：查明v1/v2/初始v3的`edge_margin_px`误将mm乘1000后除以以mm表示的像元距，绝对像素余量放大1000倍；状态bit与margin排序不变。由saved detector_xy_mm重算，v1/v2固定快照均state-vs-xy mismatch=0；factor=1000命中全部候选坐标记录。正确v1/v2最小candidate-union余量分别69.15885/124.27683px；有限网格union均1.0。v3 f1/200nm/full37 pilot weighted samples全1.0，rho1父→子最小margin 62.47658→61.91126px、holdout 66.31811px。旧输出保留并附erratum；没有改动活动v1/v2代码/JSONL。单位审计summary SHA `3EF407D3D815774EC433D11050EE7147D923D1FC907850D735D77BFBCBEA2037`，脚本SHA `A34D34BBABE923CB3141790955ADC70F9B42A011A28252421F61D5A6B7A99873`。
- 2026-11-03：独立修正margin单位的v3 runner PID8120 BelowNormal运行中，输出隔离于`v57_primary_na_local_nested_v3_marginfix/`；当前不能据此外推连续NA/全带。

- 2026-11-03：整理独立提取标定候选规则。任务书P3无数值cross-dispersion宽度；已有p101/p201 ROI审计不同条带只累计7.72–50.17%裁剪ROI功率，且色散半高靠窗口边界，故±450µm未验证。写入`MULTIFIBER_ECHELLE_FIXED_EXTRACTION_RULE_V1.md`，定义独立校准/PCHIP/固定半宽/重叠partition/holdout的可复现候选流程；明确99% capture是本次工程候选目标而非任务书阈值。

- 2026-11-03：修正margin单位的v3 pilot完成一组f1/200nm/full37、order111。v1/v2父、嵌套子、独立holdout与rho1方向有限样本全部接收；rho1最小正确margin从62.4766px到61.9113px，holdout 66.3181px；共同父点重追 margin差=0、state flips=0，仅重复射线一致性。结果SHA `7D570B049E8B3CB9D9D9EB89E10CCFBB7804084F757660CA7C6948648397D120`，sampling SHA `F11EE869BB475961B472F563AD03F98694031D12368865DFDEA80C84FAF74986`；不是连续NA/全带结论。

- 2026-11-03：从v1/v2当前只读快照选择最多8个边缘/交接/低margin候选，新增独立输出的v3 marginfix multigroup runner；语法检查通过，PID16828 BelowNormal启动，输出stdout/stderr独立保存，初次检查尚无组checkpoint。未接触活动v1/v2/p401进程。

- 2026-11-03：v3 multigroup完成2/8组，首组与旧pilot结果行逐字节相同（重复复核），第二组为同fiber/λ的sentinel5补充。两组candidate-order finite sample union均100%；共同父点margin最大变化0px、状态翻转0。当前仅fiber1/200nm，组3–8仍是低端候选；下一批改为五纤×两端/handoff/正确低余量分层。

- 2026-11-03：保存并执行fixed-byte-prefix候选selector，生成21个分层候选；prefix为v1 1018行/330,498,530B、v2 334行/296,821,793B并记录SHA。当前缺fiber5两端及fiber4 600nm，标记不完整；手动handoff sentinel5还需升级full37。仅完成候选整理，不运行新追迹。

- 2026-11-03：selector v1审计发现no-detector方向可能被coverage分母遗漏，v2虽已修正但写出`-Infinity`非标准JSON；两版manifest保留为诊断。v3用相同的固定byte-prefix和SHA重算，21个候选，严格JSON解析通过；明确fiber4缺600nm、fiber5缺两端，不能作为完整五纤端点清单。

- 2026-11-03：准备selector v4，弥补未识别v1 `top50_minimum` role；静态编译通过。新高段runner已静态编译，并用旧partial manifest完成无trace测试：f1–f3现有9个400–600nm候选均恢复为37芯节点、面积权重和1；runner将排除首批已完成键。未启动高段追迹，等待当前v3八组结束及新manifest。


## 2026-11-03 Python验证进度
- v3多组几何筛查首批8/8完成；v4 selector冻结32个候选，缺fiber5@600nm；highband promoted-full37独立runner PID10156启动。详情、哈希和局限见 `01_Projects/Multifiber_Echelle_Zemax_TASK_STATE.md`。

- 11:24后检查：highband PID10156仍在首组计算，约109.6 CPU秒/99MB，sampling points已落盘；p401进展19/37，v1/v2分别1420/1492、480/722。

- v1 1492组完成，summary/JSONL哈希已登记；v2至500/722，p401为19/37，highband首组仍在计算。

- selector v5固定v1完整1492行与v2完整512行前缀，35组选项包含五纤双端；f5-v2 promoted-full37独立任务PID24680启动。

- highband v4首组[f1,600nm,full37]已保存，assigned m37有限方向均在阵，最小rho1-child margin约1206.106px；f5-v2 PID24680启动，以v5清单补齐fiber5覆盖样本。

- 分辨率提取核验：已有physics_and_signal_definition候选固定窗定义，但W数值与冻结manifest未产出；p401 ROI投影FWHM为无效验收指标，目前无P3固定提取作业。

- f5-v2首组[f5,600nm,full37/m37]已落盘，有限角样点均接受，rho1-child最低余量1215.280px；确认当前命令只选4组，低端另需恢复执行。

- 固定提取响应分支启动：calibration plan 25条名义fiber-λ记录、1478 handoff侧点、794 holdouts；f5/400nm/m56全37源、101²、3×3像元、64×128瞳响应pilot PID17240运行。

- 固定孔径标定pilot落盘首个源节点：f5/400nm/m56，1/37；checkpoint SHA `609CF9018F5606D26C9B99830B3B45154DCB7925D6B1D483D77077EE913BFC23`。101² ROI边缘能量3.78%，显示现窗仍不足以冻结W；继续同一响应组，不把单节点投影宽度当LSF验收。

- 101² pilot边缘拆分显示cross-dispersion上下边累计约1.97%能量，因此启动独立201² v2全芯响应PID21112；用于扩窗截断核查，不覆盖101²输出。

- 新增参数化固定提取标定response v3，供后续逐点扩展到名义λ、handoff与holdout；当前仅语法验证，尚未运行，避免与v1/v2抢占CPU。

- v1窄窗pilot已到3/37；node3投影FWHM无效（无双侧半高交点），edge fraction约3.8%。保留invalid raw；W90将由完整2D强度cross-dispersion积分求取。

- 长运行检查：v1 checkpoint保持3/37但PID17240 CPU增长、stderr空；v2 201² PID21112 CPU增长、stderr空，尚无首节点；两个作业均保留运行，避免重复计算。

- v1窄窗响应pilot更新至4/37；不同源点投影FWHM从0.1685到6.10µm且一个无交点，边界仍约3.8%，仅作诊断；不作为冻结W/FWHM。

- v1窄窗pilot更新至5/37（checkpoint SHA `BE7A199453F8E2EF022A2BAF923927F83A701411B6A158531C4ABB30467858DE`）；继续保留节点级差异/invalid，不作为提取FWHM。

- handoff angular refinement v2 722/722完成。candidate-order finite-grid union的interior/rho1均无样点gap；该证据不扩展到连续角度、物理遮挡或效率。最终聚合曾占约2.27GB RSS，原因是全JSONL读入列表，进程正常退出并释放。

- handoff audit v1被正式标invalid：误读legacy edge_margin_px，余量值放大1000倍；v1原件保留、禁止引用。audit v2从detector_xy_mm重算并保存正确摘要；v1/v2内部径向网格并非严格嵌套，只有rho1精确共享点复算一致；不据此声称连续覆盖。

- 2026-11-03 margin pairing erratum：重新扫描v1/v2 JSONL完整key `(fiber, λ, source_mode)`，1492/722组的精确交集为0；旧audit-v2 `same_fiber_wavelength_keys=4`只比较缩减key，paired Δmargin不能作为level convergence，已新增KEY_MATCH_ERRATUM并同步TASK_STATE。旧margin字段因×1000仍invalid，正确边缘余量从detector_xy_mm按36.864mm/0.009mm重新派生。
- 2026-11-03 true nested v3：runner及REPRODUCTION新版本保存并通过py_compile；validate-only扫描父数据与输入索引通过，方向集合23径向×64角/ rho1×128、父点索引64/256及32/64断言通过，rho²径向面积权重和=1。PID9424 BelowNormal启动，独立JSONL/checkpoint目录，当前组级计算进行中；不作连续λ/NA结论。

- 2026-11-03 nested v3早期结果：PID9424落盘2/722组，第1组f1@200.125/m111 assigned有限样点全接收；v2 exact-key replay 4800 ray comparisons为0 state flip，max correct-margin差8.50e−11px。另发现加权接收率因浮点求和有约6e−15超1，整数raw计数严格100%；后续汇总需clip并保留原始输出。同期p401到26/37；highband 8组；fixed-aperture v1 10/37、v2 2/37；f5-high PID24680退出后4行结果需核终态产物。
- exact-key pairing erratum：完整key v1/v2交集为0；4个相同fiber/λ的跨source_mode行不得称exact pair。v1父方向以同fiber/λ、共同5节点的补充分析另行运行并明确full37 vs sentinel5差异，不修改活动nested runner。


- 2026-11-03：启动全阶v57全芯2nm主NA几何筛查，独立runner PID5452 BelowNormal；已完成runner语法检查、3样本smoke和首checkpoint 2,275/75,375。保留candidate全芯扫描原始结果并按精确键复用，避免重跑2,239行。有限采样结果仅作几何筛查，不包含实体遮挡/级次效率/连续域证明。

## 2026-11-03 Yun、Joo 2018全文补充（独立文献任务）

- 根据用户新提供的Zotero本地PDF核读16页，渲染查看光路/结果表/讨论三页；原PDF只读，SHA256 `92d4d6040a90f80b511a992d7bf60a86e4f65da16654b31293413cca53d5cea0`。
- 更新逐篇综述已有SI06由摘要A到全文F，补顺序椭偏→干涉的输入传递、CRM差±0.8 nm、四层重复性0.45–0.88 nm、Table 1最大参考差8 nm、设计50 nm台阶测49 nm的证据边界；新增§25并同步时间表、先行工作判断、来源和本任务状态。仍16类76项，不重复计数。
- 不把“联合/at once”写成单帧实时全参数盲解；完整时间、成本和不确定度仍缺证。只做文献读取与文档检查，未修改原PDF、科研代码或其他任务，不连接远端、不运行仿真。

- 2026-11-03：全阶全芯主NA 2nm扫描更新至2,500/75,375 order样本，含2,239条精确键复用candidate样本及261条新算，约1.48M射线；PID5452仍运行，JSONL SHA256 `5FD39C6E35A3CD0FF9699AB297B1E7FF0BF2627AD4CDE7EBAB51EA655B6130ED`。nested v3当前9/722，仍为sentinel5预筛。v1-v3共同键audit新v2只匹配f1@200.125，source_mode不匹配，不能作full37收敛证据。

- 2026-11-03：确认all-order v1最小边缘余量字段单位混合（上游clear-aperture mm和detector px）；原活动脚本/输出保留，coverage bitmask有效但margin字段标invalid。另对v16 finite-body hull与v57面表逐面匹配/刚体残差审计，v16→v57最佳单刚体拟合RMS 327.189mm、max 604.502mm，拒绝直接移植；v57实体厚度/外形/安装仍缺。


## 2026-11-03 — v57 input binding and current CPU checkpoint

- Ran read-only surface/material binding audit (L1): all 12 V57 surfaces match the V53 table within 4.91e-10 mm position and 4.99e-13 rotation-element error; glass catalog SHA matches; declared SUPRASIL_1_2A range includes 200–600 nm. Script SHA `ce8e9c740d1db2b7d6d745c66c9147b31bf5c008bfb7fd0878c85f8395002e8f`, result SHA `f22f291025c9c1f7f8962ef20b23405d4482ec338c898dfba8b4532f42c7be25`.
- Refreshed live processes without interruption: all-order 2nm screen at 3,250/75,375 order samples and 1,924,000 rays; fixed-aperture response v1 at 14/37 source nodes and v2 at 3/37. v2 201² ROI node1 has 1.943% edge fraction, so W90 is not frozen.
- Next coverage layer (1nm candidate schedule) is sized at 4,481 keys / 2,652,752 rays, but is not yet running; it remains scheduled after the active all-order coarse screen identifies risk regions. Finite-grid coverage remains conditional and does not include physical prism/mount occlusion or order efficiency.


## 2026-11-03 — candidate envelope runner prepared

- Prepared and imported the 1 nm schedule-driven full-core runner in prepare-only mode. It defines 4,481 assigned order keys plus adjacent-order sensitivity, 8,421 unique keys/4,985,232 ray traces total. Manifest SHA `2E7F8D49A60E9A9FC4A95DFA5905A529479869ED060E8D918CD31C9FA58FF706`; runner SHA `A6A2A80CC9DCDA44B2DB0493837EE300F27F0852710B07CB0FC3D54DDACB62BE`. No additional ray-trace workload was started. The 1 nm layer remains scheduled behind the active all-order 2 nm screen and will be compared with its noncandidate-order hits.


- 为避免改写活动扫描状态文件，新增只读身份sidecar：全阶run checkpoint 3,550/75,375、sidecar SHA `5F820A48D97D95D848FBF772F7E4509FB1ED116FFD0979CFC0C25C982B624C43`，绑定v57 ZMX SHA DDCBBE…9F9AEEB及V53 table/处方/material audit。该文件为当前进程快照，不是最终运行总结。


## 2026-11-03 — exception and envelope layers prepared

- Partial read-only audit found 151 all-order exception groups in 4,016 rows; all groups currently show 592/592 directions caught as exception. Existing independently sampled errors are nonpropagating grating orders, not array clipping; new re-trace classifier is prepared but gated until full scan completion.
- Prepared 1 nm v2 risk envelope that will bind the final all-order JSONL SHA and carry accepted noncandidate/exception orders from adjacent 2 nm samples into 1 nm, retaining order roles and per-ray detector XY. Static compilation passed; no additional ray tracing started. Code SHA `078CA1EB7FF2F18E590E38A0FAEB254545245D102D5A4350CA7DF8BF6C55E27B`.
- Handoff v3 had 18 JSONL rows vs last 15-group checkpoint due to five-group checkpoint interval; process remains active.


### 2026-11-03 v57 1 nm risk-envelope runner v3 exception correction

- Preserved v2 unchanged as an invalid, unrun draft: its exception handler returned before initializing `recovered_exception`, so a non-`ok` status could raise `NameError`; the original catch did not retry or distinguish nonpropagating grating orders.
- Added `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v3.py` (SHA256 `A907BF9ED885593369484334088082B40D83AB0A911D1EF421DE0B7222B43307`) and `REPRODUCTION_v57_candidate_envelope_fullcore_primaryNA_1nm_v3.md`. New output directory is `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v3/`; no manifest or trace data has been generated.
- v3 initializes retry state, retries each caught propagation exception once, maps repeated `ValueError: nonpropagating grating order` to `nonpropagating_order` / `grating_equation_nonpropagating`, and keeps other repeated exceptions as unresolved `exception`. Summary counts these classes independently. New adjacent-order records carry both risk/exception provenance arrays.
- `py_compile` passed. Mock tests passed for repeated nonpropagating and unclassified exceptions and synthetic task-expansion provenance. No numerical simulation, manifest generation, or active-process operation was performed. L1 static validation only; v3 still must wait for complete/hash-consistent 2 nm all-order inputs before manifest preparation.


## 2026-11-03 — independent full-band scan recovery

- Preserved the 2 nm all-order scan after a transient `PermissionError` at the JSONL append; verified 4,644 unique keys and resumed from persisted rows under PID 26816 with separate resume logs. At 12:41 +08 the checkpoint reached 4,900/75,375; not a coverage conclusion.
- Read-only exception preflight over 4,837 rows found 389 groups with 592/592 legacy exception rays and no duplicate/malformed keys; full retrace classification remains gated on scan completion.
- The corrected 1 nm risk-envelope v3 remains unrun until the full 2 nm scan and hashes pass. Numerical full-band coverage and extracted-FWHM conclusion remain pending.


## 2026-11-03 — corrected 1 nm area-weight aggregation

- The V60 node table has 37 equal-area weights summing to 1 per fiber. V3 used `37*16` as the denominator for area-weighted union fractions, understating them by about 37x. V3 is preserved; new v4 uses `sum(area_weight)*n_directions` and validates the weights.
- V4 code SHA256 `DBDE2420CC5FDE37A6B9714146C1B339749BB44B0BD1CDD4BA534ADD6782614B`; static compilation passed. No manifest or ray simulation was run because the parent 2 nm all-order scan is still incomplete.


## 2026-11-03 — early complete-pair geometry audit

- Saved a reusable read-only audit script (`audit_v57_allorder_completed_pairs_v1.py`, SHA256 `3536F477861DA8567B2D5954CC819BC8EC27C6FF4DA816D25FBAF9DA91EC52F9`) and timestamped snapshot. It found 58 complete 2 nm cells for fiber 1 from 200 to 314 nm; area-weighted finite-grid union fraction was 1.0 for each. The live-file snapshot was unstable and did not pass the final scan/hash gate, so this is diagnostic only.
- Correct area-weight normalization uses the source weight sum times the 16 angular samples. This calculation is separate from the active all-order runner, whose aggregate denominator was checked and is correct.


## 2026-11-03 — all-order scan continuation update

- The recovered process PID 26816 reached 6,575/75,375 order samples at 12:48 +08; stderr remained empty.
- Read-only preflight saw 6,550 rows, 1,137 full 592-ray exception groups, zero duplicate/malformed keys. Classification is still pending scan completion.


## 2026-11-03 — partial exception retrace started

- Added `audit_v57_partial_allorder_exceptions_v1.py` (SHA256 `517DB24A448269759837476AC09620D7D4B6199FE80CBCF477043D9F78C81FCC`) with frozen source prefix snapshot `64FED7216940D7A75FE80E905AE44A7C4F5781EFA4FA9D32D67754C874EC4AC3`. It retraces each persisted exception group at 37 core nodes ×16 directions in a separate output directory; the input scan was still appending, so this is only partial diagnostic evidence.
- At 12:50 +08 the partial retrace reached 180/1,293 groups; main 2 nm scan reached 7,000/75,375. Full exception classification after scan completion remains required.


## 2026-11-03 — partial exception retrace verified

- Frozen-prefix classifier completed 1,293/1,293 groups and 765,456 retraces; all were `nonpropagating_order`, unresolved/mixed 0. Independent row/key/ray-count and checkpoint-hash audit passed. The source snapshot was unstable because the main scan was live; final full-scan hash-bound exception classification remains mandatory. Summary SHA256 `F41FDAB6FF6EED0D2348ADAFD2CD0D925AD0FD2E68A09B7C4BC2FA10CB4FEB05`.
- Main 2 nm scan reached 7,900/75,375 at 12:54 +08.


## 2026-11-03 — fixed-aperture FWHM crossing correction

- Found a sign error in the legacy right half-height interpolation on the increasing `profile_x_um` axis; this created false reversed-crossing nulls and incorrect widths. Recomputed from saved NPZ profiles with a corrected crossing formula.
- On common nodes 1–6, partial-core FWHM was 20.5534 um (p101) versus 25.7931 um (p201), delta 0.0011453 nm at the 400 nm dispersion anchor; ROI edge power was about 3.78% versus 1.98%. This exceeds taskbook numerical stability limits and is not a final extraction result. Audit JSON SHA256 `8562B15B31CD486C87E476DBC5FFA47577ECBEE8161E2E64B009619AB99D3224`.


## 2026-11-03 — corrected full-core cross-strip audit

- Preserved earlier ROI audit and recomputed the right half-height crossings using the correct interpolation sign. The p101/p201 common 101×101 image area is bitwise identical at f5/365.5 nm/order61/full37-core nodes. Corrected FWHM for 31/51/101/151/201 cross-strip rows is 907.997/907.466/906.530/906.124/905.986 µm; intersections remain near the ±454.5 µm dispersion crop boundaries, with only 7.72–50.17% of p201 crop power retained. This remains crop/operator sensitivity evidence, not the frozen extraction LSF or a converged worst-case. Result SHA256 `3140C4729373BF0A25D0631F29BC6E153F7F7080DC4EC20E1910C43A2A9F817B`.


## 2026-11-03 — partial p401 profile gives strong local resolution warning

- Added hash-bound post-processing to area-weight 31 completed v60 core nodes from the stable p401 checkpoint after verifying each NPZ profile/weight matches the checkpoint. The corrected candidate projection has FWHM 3602.762 µm = 0.661937 nm (local dispersion 5442.7586 µm/nm); target spatial width is 108.855 µm. Crossings are near the ±1.8 mm crop edges; weighted edge power is 0.9947%. Missing nodes carry 16.2% of source area weight, and the operator is not frozen/full detector; retain as a strong local warning, not final acceptance. Output SHA256 `56DCB40B457E3EB32CD44D563D2F8CFBE97D6647592A92B50035294C06782EDF`.
- The 2 nm all-order finite-grid scan remains active at 10,200/75,375 samples and the p401 runner remains active at 31/37 nodes; no process was restarted.


## 2026-11-03 — frozen stable prefix of all-order coverage

- Added an immutable-prefix snapshotter and coverage auditor. It froze 11,260 complete JSONL rows (unique keys; no duplicates, malformed rows, or partial tail) and a stable checkpoint with 11,250 rows; the checkpoint therefore trails the data by 10 rows and its rolling hash does not bind the copied JSONL.
- The snapshot contains 124 complete fiber1 wavelength pairs from 200 to 446 nm at 2 nm spacing. Across m37–m111 and the 37-core × 16-direction sample, every completed pair has union coverage 1.0 and no sampled direction gaps. This is a stable partial prefix only; it does not cover fibers2–5, continuous wavelength/NA, physical bodies, efficiency, diffraction, or LSF. Audit SHA256 `CCF67222A20400CCAEA7463C96F122ECA0EE47603CBBB4AE7788EFE0442E7CDF`.


## 2026-11-03 — nested p401/p201 map and node-32 partial LSF

- Verified the p401 central 201×201 pixel maps are bitwise identical to completed p201 maps across 32 shared core nodes. The larger map contains 3.97977× the p201 integrated power; p401 border power is 0.99463%. The p201 crop therefore misses substantial local response. This does not establish full-detector capture because p401 remains a local crop.
- Recomputed the p401 area-weighted projected profile at 32/37 nodes: 0.6619783 nm versus 0.6619368 nm at 31/37 (delta 0.0000415 nm). Five nodes remain; this partial change is not a convergence bound. Audit SHA256 `DB0BDA70FE6AD4A96D6FE7E658C2042D10A235CA2DA27D46EA4BBC4380731B83`; node32 profile SHA256 `22F7B9A360E6D9DF2F3D2F0EEE1CFB68E29F1CEE3F6D9B9D96636CABE4ACCBE`.


## 2026-11-03 — p101/p201 calibration snapshot remains crop-sensitive

- Stable read of p101(25/37 nodes) and p201(8/37) calibration runs; common nodes 1–8 carry only 21.62% source area. Corrected area-weighted FWHM is 27.1705µm (0.00593884nm) versus 32.2509µm (0.00704929nm), delta 0.00111044nm / 18.70%. Edge power 3.764% versus 1.991%. This fails width-stability criteria and cannot support PASS despite sub-0.020nm local partial widths. Audit SHA256 `395B7689EF7B37C459E4FFFF8DC0D17B7684E7C79396B1C473ECCD90DFF4E23A`.


## 2026-11-03 — prepared fiber1 1 nm partial-parent pilot

- Added a separate fiber1-only 1 nm runner gated on all 15,075 fiber1 coarse keys in an immutable snapshot. It includes schedule orders, 2 nm noncandidate hits, exception orders, and adjacent orders; it preserves the final five-fiber v4 runner and output.
- Pilot v1 was not run; static review found incompatible parent-provenance field names. Preserved v1 and created v2 with corrected aliases; `py_compile` passed. No manifest or ray tracing yet. The active 2 nm scan had not completed fiber1 at this checkpoint, so pilot stays gated.


## 2026-11-03 — p401 partial source-node stability snapshot at 33 nodes

- The 33/37-node area-weighted candidate projection is 0.66195027 nm; edge power 0.99469%; uncomputed source weight 10.81%. Partial widths at 31/32/33 nodes span 0.00004153 nm. This is not a convergence error bound because source integration is incomplete and pupil/pixel/window errors remain. Result SHA256 `821246995E0233F42E3322EF42FA740C063512A154BF540338DD1CBE4CC195FB`.


## 2026-11-03 — stable-prefix v2 and corrected pilot gate

- The original snapshotter could not freeze a growing JSONL after ten attempts; those attempts were preserved. V2 captures a fixed byte prefix and verifies its hash at source after copying, while checking checkpoint stability. It produced a 15,252-row stable prefix with 179 complete fiber1 wavelength/order cells (200–556 nm, 2 nm spacing), all showing sampled union coverage 1.0. The snapshot checkpoint records 15,250 rows, two behind the captured prefix; full hash binding is false.
- Critical key audit: only 13,461 fiber1 rows exist in the snapshot, versus 15,075 required; the 558–600 nm tail is incomplete and fibers2–5 have only partial seed rows. Therefore do not run fiber1 1 nm pilot yet. Parent scan progressed to 15,325/75,375 (fiber1 at 560 nm) and remains active. Audit SHA256 `6F9EDF8F0B77AD3BAE9C00DCA4D5EA53E5D0D9D8C746AFF70B4875526B0BC447`.


## 2026-11-03 — launched corrected fiber1 1 nm risk pilot

- The stable v2 prefix contains all 15,075 fiber1 2 nm keys across 200–600 nm. Prepared pilot manifests v2/v3 were not run: review found wrong source-role attribution and reuse of the last wavelength's schedule-order set in adjacent expansion. An independent audit caught 638 missing keys, 361 extras, and 822 role mismatches in v3; preserved as failure evidence.
- Corrected v4 recomputes assigned orders per wavelength and assigns hit/exception roles only from their matching parent evidence. Independent reconstruction passed: 20,819 expected and actual tasks, no missing/extra keys or role mismatches. Manifest SHA256 `DB89397222445197871E8EE4723D15866E3BBF2F4F2E46CF30A4CA8CCCC8B04D`; audit SHA256 `75D230117687F05B381F67B90C4E9ECA51121FE22BB4FFDDE6B1137B5922083B`.
- Started v4 in a separate output directory. First 25/20,819 tasks completed in 18.1 s (fiber1, 206 nm, order 106); allorder five-fiber parent scan remained independently active. No resolution/continuous-domain claim.


## 2026-11-03 — v4 pilot reached first 400 tasks

- Fiber1 1 nm pilot session 6209 reached 400/20,819 tasks. Persisted checkpoint SHA256 `AAB399049D0D2BAC79EA8A3E758F461243C3FE86AD262F10DC05B9DF96E578FB`; stderr empty. At the observed ~85.6 MB JSONL size for 400 tasks, a rough unchanged-size projection is about 4.4 GB; D drive had ~324 GB free. Parent allorder scan was at 18,275/75,375 and p401 at 34/37; all kept running.


## 2026-11-03 — pilot 前缀完整性核验

- v4 fiber1 1nm pilot session 6209持续运行，最新记录检查点950/20,819；父级2nm全阶扫描仍活动。
- 新建并运行前缀审计v3，固定前750行：750唯一键，37芯×16方向齐全，role/mask/source-weight/margin核对无差异，前缀读取前后哈希一致，status PASS。产物及SHA见`wiki/sources.md`。
- 审计纠错记录：v1运行期NameError；v2未纳入合法`aperture_clip`状态而报FAIL；均未改写，v3修正并验证负孔径余量。
- 该检查不升级科学结论：仍无全五纤维连续域coverage误差界，亦无全带固定提取FWHM收敛结果。


## 2026-11-03 — 1200-row live-prefix audit

- Fiber1 1 nm pilot session 6209仍运行，检查点1350/20819；五纤维2 nm parent扫描19800/75375。
- 新audit v5固定检查前1200行；并发追加期间checkpoint增长但两端已完成数均覆盖前缀，前缀自身哈希稳定，结构/掩膜/余量/权重核验PASS。
- v3因checkpoint字节变化报FAIL、v4运行期NameError均保留；v5修正并通过。结果及sha见wiki/sources.md。
- 不构成连续波长覆盖误差界或分辨率验收。


## 2026-11-03 — ongoing geometry and RS checkpoint

- Fiber1 1 nm pilot: 1750/20819; five-fiber 2 nm parent: 20475/75375 (12121200/44622000 estimated rays), current fiber 2 at 300.0 nm/order 56. Both processes remain live.
- f5/365.5 nm/m61 direct tilted-RS p401 anchor is 35/37 nodes. Latest source-node projection FWHM 3589.482 µm; do not classify because full-core profile and numerical convergence are unfinished.
- No fullband coverage or FWHM PASS/FAIL conclusion yet.


## 2026-11-03 — assigned-order coverage refinement

- Stable 2,000-row pilot prefix yielded 94 complete fiber1 wavelengths, 200–293 nm. Union over schedule candidate orders is 100% on the finite 37-node x 16-direction grid; individual orders are not all complete (222.0 nm m99 53.04%; 229 nm m96 68.75%).
- Completed 219–231 nm at 0.25 nm: 171/171 order-wavelength cases; union remains 100% at sampled points, but m97 at 226.5 nm is 50%, rising to 85.64% at 226.75 and 100% at 227.0. This is an adaptive refinement trigger, not a final classification.
- Started 0.0625 nm refinement over 226.4375–229.5625 nm; checkpoint currently 110/180. Fullband parent and 1 nm pilot continue independently.
- Scope limits and hashes are recorded in `wiki/sources.md`.


## 2026-11-03 — full-core RS anchor and edge-root checks

- f5/365.5 nm/m61 RS p401 finished all 37 nodes. Area-integrated candidate FWHM is 3588.658 µm (0.659345 nm), but crossings are ~0.9 and 19.4 µm from the ROI edges; p101/p201/p401 width scales with the crop. Record as censored/window-sensitive, not final FWHM.
- 0.0625 nm refinement found last sampled active-array boundaries m97=226.94844649 nm and m96=229.28638746 nm; each root bracket ≤7.45e-9 nm and threshold-neighbor all-ray checks were performed. Scope is fixed 37x16 sampling only.
- Started independent node19 pupil convergence diagnostic at nr64/nphi128/p401/GL3; process PID 19744 live at last check.
- Complete artifacts and limits are listed in `wiki/sources.md`; full-band task remains active.


## 2026-11-03 — live scan checkpoint revalidated

- 1 nm pilot: 5525/20819; 2 nm all-order parent: 28175/75375 at fiber 2, 510.0 nm/order 102. Both remained live.
- High-pupil selected-node diagnostic PID 19744 remained live at last check; no completed node artifact yet.
- No process restarted; task remains active.


## 2026-11-03 — 16→32 NA-angle nested refinement

- Rechecked order handoff boundaries using 32 directions (radial order 2, azimuth 16) nested over the original 16-direction grid. All eight selected cases completed; coverage values matched the 16-direction grid.
- Bisection maxima remained m97=226.94844648987055 nm and m96=229.28638745844364 nm, with ≤7.45e−9 nm brackets. At each threshold−1e−7 nm 1183/1184 rays were inside; threshold+1e−7 nm 1184/1184 were inside.
- This supports only the discrete 37-node nested 32-direction sample. Full-band parent, fiber1 1 nm pilot, and node19 high-pupil RS remain active.


## 2026-11-03 — 5000-task prefix and coverage audit

- Structural prefix audit PASS at 5000 rows. Coverage aggregator found 161 complete fiber1 wavelength groups from 200 to 360 nm; candidate-order union minimum=1.0, while 32 of 472 individual order samples are below 1.0. Worst is 222 nm/m99 at 53.0405% with −5.96372 mm minimum active-array margin; other candidate orders at that wavelength retain full sampled coverage.
- This is discrete geometry evidence only; order selection/efficiency and continuous-domain bounds remain unresolved.
- 1 nm pilot 6000/20819; 2 nm parent 29275/75375; both still active.


## 2026-11-03 14:38 +08：全阶扫描稳定前缀更新

使用既有v2快照审计器新增31484行不可变前缀证据；fiber1全201个2nm点和fiber2前200点覆盖到598nm的离散采样全阶并集均无阵列缺口。checkpoint为31475条、快照多9条且滚动哈希未绑定快照末端，因此保留为稳定前缀而非完整扫结论。全带连续覆盖与固定提取FWHM仍未验收。父扫描、fiber1 1nm pilot及node19高采样RS进程在14:38均存活。详见TASK_STATE和sources.md。


## 2026-11-03 14:40 +08：fiber2全带离散几何扫描

新增2nm全阶扫描稳定前缀审计。fiber1、fiber2各自200–600nm 201点均完成；fiber3完成最初五点。离散全阶几何并集无采样阵列缺口。稳定快照比checkpoint多19条，未满足父扫描最终哈希门控；不能代表连续全带覆盖或分辨率验收。父级扫描、fiber1 1nm pilot和node19 RS诊断仍活跃。详见TASK_STATE和sources.md。


## 2026-11-03 14:43 +08：全阶稳定前缀扩展到fiber3

审计新增的不可变父级前缀共32526条、416个完整光纤/波长对，fiber3推进到226nm；已完成对仍保持200–600nm全201个2nm节点。全部样本有限网格的clear-aperture全阶并集覆盖100%。checkpoint只记录32525条，且扫描仅覆盖前3根光纤的部分范围，未完成最终哈希门控；连续域及分辨率验证尚未达到。


## 2026-11-03 14:47 +08：node19 pupil-grid refinement

完成同一source node19的32×64→64×128瞳积分配对审计，p401/GL3/固定投影算子下FWHM变化+0.00153866nm，未达到0.0005nm绝对稳定阈值；边缘功率仍约1%，因此仍有窗口敏感性。已保存审计代码、复现说明和哈希结果。启动128×256进一步加密。当前2nm五纤维父扫和fiber1 1nm pilot仍在运行；覆盖及最终LSF未完成。


## 2026-11-03 14:50 +08：2nm覆盖稳定前缀更新

父级2nm全阶扫描的不可变稳定前缀扩展到33917行、435个完整光纤/波长对；fiber3已到264nm。fiber1和fiber2全带离散节点均完成，几何并集暂未见采样缺口。扫描仍只到fiber3中段，checkpoint与快照末尾不绑定；未得连续波段覆盖和分辨率结论。node19 128×256瞳网格加密仍在运行。


## 2026-11-03 14:52 +08：父级稳定前缀覆盖检查

不可变父扫描前缀扩大到34283行，440个完整光纤/波长对；fiber3覆盖至274nm。fiber1/2全带离散点无几何并集缺口。checkpoint与快照差8行，整体扫描仍未完成；该筛查不含连续域界和线型验收。128×256 pupil node19诊断仍运行。


## 2026-11-03 14:55 +08：全阶稳定前缀到fiber3 290nm

快照审计扩展至34818条，448个完整光纤/波长对，fiber3当前到290nm；fiber1/2全带2nm离散点并集覆盖仍为100%。checkpoint比快照少18条，扫描未完成；连续域接收和FWHM验收仍未判定。node19高瞳网格诊断继续运行。


## 2026-11-03 14:57 +08：2nm稳定前缀覆盖增量

最新稳定前缀35142行、452个完整fiber-λ组合；fiber3已到298nm，fiber1/2的201点全波段离散几何并集未见缺口。checkpoint仍少17行；fiber4/5与fiber3后半未扫，不能作连续覆盖结论。node19 128×256高采样计算继续运行。

- 2026-11-03：只读核验任务绑定v57 Zemax文件SHA-256与记录一致，新增可编辑SVG元件顺序示意、生成源码和复现说明。脚本核对SURF注释、光栅与SUPRASIL材料记录；SVG XML解析通过。原始ZMX未修改；示意明确不按真实全局布局比例，不宣称五路物理独立纤维/全带/成像质量。


## 2026-11-03 15:04 +08：全阶几何扫描稳定前缀推进

新增稳定快照36380行；fiber1/2各覆盖完整200–600nm 2nm网格，fiber3覆盖200–332nm。当前完整对的离散全阶并集仍未见方向缺口，最小覆盖1.0。checkpoint仅计36375项且与整个快照哈希不匹配；父扫描、fiber1 1nm风险pilot和node19高采样传播均仍运行。结果不证明连续波段接收或≤0.020nm的提取FWHM。


## 2026-11-03 15:11 +08：稳定前缀扩至fiber3 374nm

父级2nm全阶扫描新增稳定审计：fiber1/2全带离散点及fiber3至374nm，490个完整对的几何并集仍无离散采样缺口。fiber3余段与fiber4/5未完成；自适应v3首个分片仍在计算；node19高采样传播未产生新节点输出。当前数据不能判定连续带宽或最终FWHM。

## 2026-11-03 15:19 +08 — v57有限几何最差点与v4 lineage续跑
- 固定前缀覆盖范围f1/f2全带、f3至332nm；有限37芯×16方向×75阶联合几何样点未见gap，不能外推到连续域或真实光学接收。
- 由schedule坐标重算：f1@215.5/m102 0.5159px，f2@373/m61 0.3532px，f3当前前缀最紧@274.25/m80 1.7919px。交接局部下一层含左右/四分点/中点、邻阶、全37芯及嵌套角样本/留点。
- v3首组m101是m102邻阶敏感性，37节点全零接受mask与all-order 216nm/m101 row相符；v3只在落盘后因flush参数用错异常退出。已用精确任务/输入/schema核验在独立v4 lineage导入，来源和执行runner hash分别保留；v4代码/manifest/lineage/复现说明路径与SHA见TASK_STATE。
- v4 PID16340 BelowNormal，导入1/78，CPU约62s，尚待后续新组checkpoint。既有PID26816/11580/26872未操作；128×256 node19任务仍无输出文件，不能作为完成/收敛证据。

## 2026-11-03 15:24 +08 — v4首批相邻阶联合核验
- 稳定读取v4的3条完整group行，以同fiber/波长/芯节点/方向做m±1掩码并集。f1@215.5目标101/102/103中仅101/102可用，child finite union 27065/54464=49.69%，当前与assigned m102相同；f2@373目标60/61/62中仅m60可用，m60自身100%，assigned m61及handoff联合结果待新组。不能将部分阶并集当实际信号或接收PASS。
- 分析代码`audit_v57_v4_handoff_order_union_v1.py` SHA256 `394496E3ED88DBF5233F1EE0629F8697462E6AF3E86DC0A2922D72034126C688`；结果SHA256 `DEADA00A58FBA0E4AFBA91A9D3CAF96EDCD61B3D63E7E42B2D3872D0D49E96CD`。复现说明已落盘。



## 2026-11-03 15:27 +08：全阶稳定前缀至fiber3 460nm

新增稳定前缀41051行；f1/f2覆盖完整2nm网格，f3到460nm。已完成对的离散全阶几何并集仍为100%、无采样缺口；f3高波段和f4/f5仍待扫描。node19高采样及本地CPU主扫描继续，GPU主机身份已通过、RTX4090在线，GPU子任务正在准备隔离环境和小ROI对照，尚未开始GPU计算。

## 2026-11-03 15:35 +08 — f1@215.5 handoff 同ray并集
- f1@215.5：assigned m102有限child采样49.69%，m101为0，m103为100%；三邻阶OR并集100%，包括独立holdout和rho1。只能说明该有限样点集的邻阶落阵补偿，不包含效率/实际order分配/信号混合，不能代表全带接收。
- f2@373还缺assigned m61/m62；f3@274.25还缺assigned m80及转换orders82–84。
- v4稳定JSONL前缀5行SHA `20D435ED0940FBE79917E9F90D2D96A01DBC179B772EE54581C63787CB813E82`；审计SHA `973B0CF8B313EDC22637724C625ED2EAD70A0A847DCAFD43A0CA85FC5968EE01`。PID27472 BelowNormal分片02仍跑。

## 2026-11-03 15:40 +08 — f2@373/m61逐rayhandoff对照
- 新增f2 assigned m61组：child 26813/54464=49.2307%，holdout interior48.7120%，min array margin−130.206px；m60为100%，m60+m61有限网格并集100%，m62缺。实际效率/级次分配未被建模；这是geometry-only风险筛查。
- v4当前稳定group前缀6行SHA `F3F0A2276C2B037C38D160B51FD20A5E4A9164A33E8EAA83FB5B3EC4FBE7FA56`；审计JSON SHA `EC8CE5BDFF1F8DFA872114D516BABA6350D576D9A684A7BBAD9DA17122F9B7CB`。PID27472继续BelowNormal运行。



## 2026-11-03 15:36 +08：全阶稳定前缀至fiber3 512nm

本次快照42925行，checkpoint与稳定prefix行哈希完全吻合。f1/f2离散全带、f3至512nm均无已抽样全阶并集缺口；仍属有限几何覆盖，主扫尚未完成，缺少f4/f5、连续域界和最终提取FWHM。GPU远程主机已验明身份，隔离pip准备中，未开始GPU算例。


## 2026-11-03 checkpoint-bound prefix纠偏
- stable snapshot attempt_02有44356行，而checkpoint绑定44350行且有对应prefix SHA。按checkpoint截取后44,350行SHA精确匹配，明确排除6条未绑定尾行；原快照不改。
- 重算578个完整fiber-λ的离散37芯×16方向any-order union无样本缺口：f1/f2全波段、f3到550nm；这只是2nm有限几何并集。
- v1 builder因最终多余flush异常退出，完整复制文件保留且hash正确；新v2 builder修复，独立finalizer实跑输出审计。未声称builder v2已生产该现有prefix。
- v4 shard03仍活跃于11/78组；handoff audit更新至11行。原PID26816/11580/26872均继续。


## 2026-11-03 第二个checkpoint-bound全阶前缀
- 新快照原始46589行里，checkpoint仅绑定46575行。新bound prefix以行数+hash截断，14条尾行排除，SHA与checkpoint精确相符。
- 609个完整fiber-λ组合：f1–f3全带离散点，f4仅200–210nm六点，f5无完整波长点。已完成点有限芯/NA的离散any-order几何并集无gap。
- 此前边界/级次handoff仍需预定工作阶和更密连续验证；这份前缀不覆盖整个五纤带宽，也不包含效率、实体遮挡和固定LSF。

- 2026-11-03：按反馈重制v57真实光学模型图。只读哈希核验ZMX后，用独立OpticStudio 2024 R1 ZOS-API实例读取39面global matrix；对中心场作400nm/m56参考、200nm/m111、600nm/m37三组少量逐面主光线追迹。三组均在12面success=1/error=0/vignette=0抵达探测器，400nm终点与既有保存主光线差0mm，最大曲面方程残差9.12e-14mm。输出可编辑三维等轴投影SVG及PNG，明确限于单个中心场几何光线/绘图级次，不是全芯PSF/全带资格；ZMX未改。


## 2026-11-03 v4 shard03完成
- 12个新group顺序执行结束，v4累计19/78；groups/checkpoint SHA匹配、19唯一组、37节点与5层方向schema均通过，无stderr。
- f1/f2选定handoff窗口有邻阶几何mask互补；f3左侧m80部分接受、m81全落阵，有限union补齐。此证据不含物理级次效率、连续NA/波长界、实体遮挡、衍射或固定提取。
- node19/128×256单点RS仍无落盘结果；其他活动计算继续运行。


## 2026-11-03 第三份checkpoint-bound快照审计
- 按checkpoint精确保留49725行，排除8行未绑定尾部，前缀hash与checkpoint一致。
- 653完整pair：f1/f2/f3全带；f4仅200–298nm，f5未开始。有限37芯节点×16NA方向×任意级次集合无离散gap。
- 不构成五纤全带/连续域或真实衍射接收结论，后续v4原冻结批次完结后再吸收新前缀。


## 2026-11-03 — GPU p401 FWHM资格审计
- 核验f5/365.5nm/m61 p401结果与CPU/GPU闭合文件哈希。结果0.659345nm只是401²方形ROI投影bin诊断；profile宽度随ROI放大而扩大，且没有任务书所要求的W90固定矩形提取，故不作局部FAIL/PASS。详见`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/CHECKPOINT_gpu_p401_extraction_eligibility_audit_20261103.md`。


## 2026-11-03 固定提取校准计划状态
- 复核计划清单为25个名义标定点、1478个级次交接两侧点及794个留出点；当前响应作业仅覆盖f5/400nm/m56一锚点且进度26/37芯节点，尚未生成全标定集W90。p601由独立GPU代理运行，本线程未重复启动。


## 2026-11-03 p601同步状态勘误
- GPU代理无法获取p601本地checkpoint/result；SSH配置缺失、连接超时、一次只读重试被认证拒绝，按约束不再重试。此前远端进度仅作为未验证状态。p101/p201中央裁剪能量约25.2%，支持方窗结果受ROI影响，不能替代W90。


## 2026-11-03 第四份checkpoint-bound全阶快照
- 独立按checkpoint 53050行重算哈希并匹配；排除15行未绑定尾部。699完整fiber-λ组：f1–f3全带、f4至390nm、f5未覆盖。有限37芯×16方向all-order几何并集零离散缺口；不构成连续域、效率/实体遮挡或FWHM验收。p601远端数据未同步，记录为unverified。

- 2026-11-03：新增并执行独立cross-dispersion EE90方法试算工具，输入为同一f5/m61/365.5nm的CPU p101/p201/p401与已同步GPU p401 37芯面积积分图；使用9um方像元内均匀功率假设的几何分数重叠，中心线采用ROI中心近似（不是校准PCHIP）。候选W90分别817.341/1627.135/3245.726/3245.726 um；p101/p201相对GPU p401总图能量为6.33%/25.13%，p401外周像元功率占比0.9956%。ROI扩展时W90近似按ROI增大而增大，未显示收敛；结果仅单锚点method pilot，不冻结W、不判FWHM。代码SHA `8032779723E6E4D53F5CBF8F27198C385502A2C5A758DD8E031D0A647F46D1E0`，结果SHA `3E88E0072BDEB9E6F9AE769BC439ACFF1EE6767E851F89FDA0411C914779840E`。p601仍未同步；本轮两次有界SSH尝试结果为首次TCP超时、一次公钥认证拒绝，无远端命令执行，未重提任务。
## 2026-11-03 v57 实际光学模型图 v59
- 只读复核绑定 Zemax 文件 SHA-256 为 `ddcbbed83efc1656b5edc7170bdbbaa61c306c23f2a4b44ac659d04e98f9aeeb`；开始时未发现 OpticStudio/Zemax 进程。未启动/干扰仿真，未改写 ZMX 或旧版 v58 图。
- 新版以 ZMX 的 CURV/CONI/CLAP/SQAP/OBDC 和 v58 已保存的 ZOS-API 全局坐标/中心场逐面光线生成 3D 曲面布局；绘出12个面、3个离散案例（每案12面成功、error=0、vignette=0）。最大射线-处方曲面残差 `9.120e-14 mm`。
- 新增 v59 PNG、SVG、几何/光线审计、复现说明和 manifest。该图仅是离散中心场路径/处方几何展示，不证明连续全带、PSF、通量、LSF或分辨率；棱镜侧壁/支架/探测器像元/光栅微结构未据模型定义而补画。


## 2026-11-03 固定提取W90计算方法与GPU支线更正
- 新增固定operator manifest及流式批处理器；p101单锚点真实运行成功并由每branch records/checkpoint/summary保存。operator规则要求每fiber/order分支单独以所有calibration响应的`max(W90_i)`冻结W，当前仅有一个锚点，所以状态仍PILOT_ONLY。
- p101的W90=`811.4871626830443 µm`只达到101×101有限像元图内总功率的90%；外缘像元占比3.7655%只是ROI边缘诊断，不能上界ROI外能量。当前同锚点p201 CPU任务仍在跑，最新只读检查28/37；无匹配p401响应，禁止宣称W90收敛。
- FWHM交点公式审计发现旧保存runner的右侧交点分母符号反向。正确下降交点须用`y[r]-y[r+1]`。已从原始profile重算旧ROI投影并记录数值；这些仍不是固定提取接受结果。独立流式分析器用正确公式，但其单锚点局部线性色散profile仅候选。
- 代码、结果及复现边界见`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_fixed_extraction_operator_and_W90_pilot.md`和同目录`CHECKPOINT.md`。p601未同步且本轮不作SSH重试；全带calibration/holdout未完成。

- 新增`compare_nested_roi_w90_v1.py`（SHA256 `4AF0C98FDB0070D53D5E9EB0EE8503F052D7F60174C11E50FC22E1C86F22ED19`）以对兼容的同锚点嵌套ROI计算裁图W90/捕获功率/外圈功率/共同区差异；源码编译通过但尚未运行，避免以没有PCHIP中心坐标的旧f5/m61图给固定提取校准结论。
## 2026-11-03 v60 Zemax 实际曲面与面序尺寸图
- 复核 v59：它确由 ZMX 处方/已保存逐面光线生成真实几何曲面图，但图内缺少逐面类型与尺寸/间距说明，故按最新反馈另存 v60；未改写 v59 或原始 ZMX。
- v60 在真实 3D 曲面/面片和保存光路上标出 S3…S36 面序及传播箭头，右侧列出每面的 ZMX 类型、角色/材料、处方曲率/孔径尺寸、相邻全局框架原点欧氏间距；间距明确不是光程。图内注明棱镜侧壁等处方未定义内容不补画。
- 12个面、3条离散中心场光线（共36个命中）逐点核对；全部 success=1/error=0/vignette=0；最大命中-曲面方程残差 `9.120e-14 mm`。仅几何/光路图，不作连续全带或像质验收。无 OpticStudio 运行。


## 2026-11-03 v4 同ray相邻级次联合复核
- 新增并运行 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v4_handoff_union_v1.py`，用checkpoint groups_sha256绑定输入，校验mask bit_count后逐芯节点、逐角采样对m79/m80/m81做OR；输出 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v4_handoff_union_f3_274p1875_v1/result.json`。
- f3@274.1875nm，37个源芯节点上五种角采样层的m79∪m80∪m81有限几何分数均为1.0；各层单阶m79=0、m80=0.375–0.4641、m81=1.0。最小探测器边缘余量：m79 -5759.59 px，m80 -854.94 px，m81 +3056.11 px。
- 该结果仅检验所列波长/级次及已采样射线的几何mask，不能推出级次效率、实际通量/光学接收、连续波长或FWHM；不得作为全带通过。源码SHA256 `47032F67AB901E9CDAD04A3B813D133FF6C9873EBB52572833159B4BD4389AE8`，输出SHA256 `2AD2C27D363B40F9C39AB6A067C72CA68EA85611FEE2554E3BBDEDF6BFCF20F4`；复现见 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_v4_handoff_union_v1.md`。


## 2026-11-03 17:06 all-order scan snapshot v2
- Stable live capture and checkpoint-bound prefix rebuilt from current PID26816 output. Capture: 59,602 complete JSONL rows; checkpoint binds 59,600, and two unbound tail rows were excluded. Prefix has 59,600 unique keys, no malformed/duplicate rows.
- Coverage advanced from prior bound prefix 57,050 rows / 753 complete pairs to 59,600 rows / 788 complete pairs. Newly completed f4 band now reaches 568nm (185 points); f1-f3 remain full 200-600nm; f5 has no complete pairs yet.
- Finite any-order geometric union remains 1.0 minimum with zero sampled direction gaps among completed pairs. This is not assigned-order/efficiency/throughput coverage and has no continuous wavelength/NA error bound; no FWHM inference.
- Finalizer SHA is maintained in the code index; snapshot and finalizer manifests bind file/checkpoint hashes.


## 2026-11-03 固定提取p101/p201共同像元审计（partial）
- 新增并运行 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_nested_roi_pixel_maps_v1.py`，使用checkpoint内嵌图与NPZ逐节点一致性门控，且分析期间checkpoint哈希保持不变。输入：f5/400nm/m56、同一中心/像元映射、ROI 101²与201²。
- p101完整37芯节点；p201提交30/37节点；共同306,030像元差异最大值绝对=0、相对=0。按源芯面积权重聚合的p201总图能量中，25.3068%位于中央p101 ROI，74.6932%位于p101外环；边缘像元平均占比分别p101 3.7705%、p201 1.9969%。
- p101/p201中心映射一致；巨大的外环份额表明101²窗口明显截取能量。该指标不约束201²之外能量，也不是W90/FWHM收敛证据。p201完整37节点后须另存final审计；本partial结果保留不覆盖。


## 2026-11-03 自适应细化f1级次交接点
- 在checkpoint绑定的adaptive v4组上分析f1@215.3125nm/m101–103。五层角样本37芯的相邻级次同ray并集均为100%；m102单阶范围26.58%–38.22%，m101=0%，m103=100%。
- 结果仅该波长/三阶次的有限几何采样mask，不证明接收通量/连续谱段/效率或FWHM；结果文件已登记于sources.md。

## 2026-11-03 重复partial ROI诊断登记
- Duplicate partial diagnostic (kept, not canonical): `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p101_p201_nested_roi_pixel_maps_v1.py` SHA256 `178A6C24163EBC7DDBD4CC1F8294975EC6BB9A25F7A8D1376D17C3B0427EC503`; output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_p101_p201_nested_roi_pixel_audit_v1/partial30_20261103.json` SHA256 `BF5C189C914BF5A3B112EF04403D464ADB538B68F13DEBA8B0765E1E09930FAB`. Confirms same 30-node zero pixel mismatch and ~74.69% outer-ring share; retained as duplicate, canonical remains `audit_nested_roi_pixel_maps_v1.py`.


## 2026-11-03 f5全阶扫描低端检查点审计
- 新增并运行 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_live_f5_allorder_checkpoint_prefix_v1.py`：按启动时checkpoint的61,225行读取活跃append-only JSONL，前缀SHA与checkpoint吻合；检查过程中checkpoint未改变，源节点权重表hash也匹配。输出 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result.json`。
- f5下端首6个完整波长为200–210nm（2nm步长），每个包含order37–111共75阶；37芯×16方向any-order几何并集面积权重分数均1.0，采样方向缺口均0。其余f5波长组未完成，不作推断。
- 这是有限样点几何；不代表指定级次/效率、连续全带、实体挡光、固定提取或FWHM。


## 2026-11-03 f5全阶扫描继续推进至216nm
- 对最新live checkpoint启动时绑定的61,400行前缀执行f5增量审计，前缀SHA256 `708FB6389CEAA04FFFBB5CC8F21AC1DF44A11BA0EED56DEC48FB665196DDD7BA`与当时checkpoint一致；扫描期间checkpoint随后推进，旧前缀仍经哈希验证。
- f5完整波长组增至9个：200–216nm、2nm间距，每个含75阶次。37芯×16角方向any-order几何并集均为1，gap=0。该证据仅为低端有限采样，未完成剩余全带，且无连续域误差/效率/遮挡/FWHM界。结果见`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_61400.json`，SHA256 `09ED8FACA8FE0AAB9427939F646D719E1357DD9A991239286F61556D4EF5B181`。


## 2026-11-03 f5检查点绑定前缀增至222nm
- `audit_live_f5_allorder_checkpoint_prefix_v1.py`再次从启动checkpoint读取61,625行；精确前缀SHA256 `A4975E77BAC0E6440136BF7F325E82A8C931876AD00FEDB02A725A69AC76CE16`，run期间live checkpoint推进，但已捕获prefix与启动checkpoint绑定。
- f5完整波长点增至12个：200–222nm，每2nm一个；各点75阶次的37芯×16方向any-order几何union=1、采样gap=0。仍为低端离散几何筛查，不能代替全带连续域、效率/遮挡或FWHM证据。输出：`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_03.json`，SHA256 `0EFEDDF0C6C90BD4879F0E94D0464E76493C42BE7AEBDAA8CF991650142D5ADD`。


## 2026-11-03 f5全阶扫描增量审计至252nm（checkpoint-bound）
- 使用既有脚本 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_live_f5_allorder_checkpoint_prefix_v1.py`，对活跃run在审计启动时checkpoint绑定的62,725行JSONL前缀执行审计；运行期间live checkpoint推进，但前缀SHA与启动checkpoint内记录一致。结果 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_04.json`，SHA256 `DDDE33B9DCAA32D4E8A35819196C96D6B48B1E8A15E91C71E298DBB630FF7C7A`；输入前缀SHA256 `4DB8DC19A29FB25A6AE2F0F31A0293A3EF6F18E5875682077AFC6301E171E252`，启动/结束checkpoint SHA256 `89719C0D2784B96651FF2782B6C0986E73396BBC982368CAB2CED68BFEB6D94B` / `FD767B47FCC159385FA528AAD328E3F288FF187EB05AA11B3086BEA90F6F1CF1`。脚本SHA256 `AA923DD2BB0B83A58A70848EF3269A401969E503A4F3C6CB8BFD18D37BCCFA08`。
- f5有27个完整离散波长点，200–252nm、2nm步长；每点含37–111共75阶、37芯×16方向。任意级次几何并集面积权重分数最小值 `1.0000000000000016`，采样方向gap最大值0；重复/坏行均0。
- 结果仅支持该有限离散网格上的任意级次几何可达性，不含级次效率、实体遮挡、连续波长/NA误差界或固定提取FWHM，不能作为全带验收。


## 2026-11-03 17:24 checkpoint-bound 62,500-row audit
- Preserved stable prefix and verified exact checkpoint hash, 4 post-checkpoint rows excluded, zero duplicates/malformed rows. The complete-pair audit covers f1–f4 at 201 wavelengths each (200–600nm) and f5 at 24 wavelengths through 246nm.
- f5-only incremental audit bound a later 62,725-row prefix and extended complete low-end evidence to 252nm. Both audits remain finite 2nm any-order geometric sampling; they do not establish efficiency, continuous-band coverage or extracted FWHM.
- Live all-order run advanced to 62,850/75,375 at 17:24:26; adaptive v4 53/78; p201 31/37. Active processes verified.


## 2026-11-03 17:26 — active run verification
- All-order checkpoint advanced to 63,175/75,375. Adaptive v4 shard06 ended as configured at 55/78 after 12 groups with empty stderr; a checked resume was requested. p201 remains 31/37 while its process is active; no duplicate/restart was issued.


## 2026-11-03 17:29 — f5 incremental audit and v4 shard07
- New exact-prefix f5 audit at 63,550 rows extends complete low-end any-order geometry points to 276nm. Captured prefix hash matched; scan advanced during audit.
- Resumed v4 after checkpoint/groups hash matched and shard06 normal completion; PID1000 now processing shard07 with new logs, no previously completed group recomputed.
- All-order scan reached 63,625/75,375 (f5@280nm/m47); p201 remains 31/37 with its CPU process active.


## 2026-11-03 17:30 — p201 node32 saved
- Verified checkpoint and NPZ count both 32/37; node32 and checkpoint hashes recorded in `sources.md`. PID21112 remained active. No restart; the remaining five source nodes are still required before the response-level ROI convergence comparison.


## 2026-11-03 17:33 — f5 scan audit incremental_06
- The exact checkpoint-bound f5 prefix advanced to 64,275 rows and 49 complete wavelength groups through 296nm. No sampled any-order union gaps at the 2nm/37-core/16-direction finite grid.
- At 17:33:55 the parent scan was 64,400/75,375, v4 refinement 59/78, p201 32/37 with its process active.


## 2026-11-03 17:35 — checkpoint-bound f5 audit incremental_07
- Captured prefix 64,550 rows; f5 complete geometric wavelength groups reach 302nm (52 points, 2nm interval). The all-order scan advanced during audit; prefix hash still matched the captured checkpoint.
- At 17:35:32 the parent scan stood at 64,600/75,375, adaptive v4 at 60/78, p201 at 32/37.


## 2026-11-03 17:37 — checkpoint-bound f5 audit incremental_08
- Exact checkpoint-bound prefix contains 64,900 rows and 57 complete f5 wavelength groups through 312nm. All 37-core × 16-direction sampled any-order unions equal 1 with zero sampled gap directions.
- At 17:37:38 parent scan advanced to 64,950/75,375; v4 62/78; p201 32/37.


## 2026-11-03 17:41 checkpoint-bound f5 audit incremental_09
- Captured and hashed a new 65,500-row checkpoint-bound prefix. The complete f5 finite-grid audit reaches 330nm (66 points, 2nm interval) with 75 orders per point, union minimum 1.0000000000000016 and zero sampled gaps, malformed rows, or duplicates.
- Live run advanced to 65,575/75,375; p201 response reached 33/37; monitored Python processes responded and accumulated CPU time. Continuous coverage and converged extracted FWHM remain unverified.


## 2026-11-03 17:42 verified live continuation
- All-order scan advanced to 65,800/75,375 (f5@340nm/order51); fixed-aperture response remains 33/37. Relevant Python processes were responsive and accumulated CPU time. No rerun or restart was performed.


## 2026-11-03 direct-RS p401 profile audit
- The saved node19 p401 profiles were reprocessed with the corrected falling-edge interpolation. The apparent nr64x128-to-nr128x256 width change is -12.152 um, but both half-height crossings sit at the fixed crop edges; peak shift is -1269 um and captured intensity changes by -74.93%. This is a window-limited selected-node diagnostic, not numerical convergence or acceptance FWHM.
- Result SHA256 `877891F745A3EC402FD01007BD6E35827700F0C61AE552D0817035431A227ADA`; no optical run was restarted. Full-core, frozen extraction, and full-band convergence remain pending.


## 2026-11-03 17:49 verified live progress
- All-order scan advanced to 67,150/75,375; p201 remains 33/37 and nested v3 reached 310/722. All four checked worker PIDs responded and accumulated CPU time. Direct-RS p401 offline profile review found the sampled width window-limited, so no high-grid rerun was started.


## 2026-11-03 17:56 checkpoint-bound f5 audit incremental_10
- Captured 68,625 rows; f5 complete sampled wavelength groups reach 416nm (109 points at 2nm). The finite any-order geometry union remains 1.0000000000000016 with zero sampled gaps, duplicates, or malformed rows.
- During review the live scan advanced to 68,700/75,375; p201 remained 34/37 and the f1 1nm pilot 20,125/20,819. Full-band continuous coverage and extracted-FWHM convergence remain unverified.


## 2026-11-03 fixed-extraction full-core p101/p201 ROI diagnostic
- p201 f5/400nm/m56 NR64×128/GL3 completed 37/37 (result SHA `CD19DDE08BD17CD6324AF5D493CE1567ACF68D06C58861E250520638FBF2FCE1`). Existing p101 map is the same physical/model anchor and identical central pixel map; only ROI differs. Calibrated-center W90 is 811.4872µm at p101 and 1629.9941µm at p201, each relative to that finite ROI's own total. p101 holds 25.3249% of p201 finite-map power; p201 perimeter pixel share 1.9969%; common 101² map error zero. p201 outside energy remains unbounded, so this is ROI-truncation evidence, not W90 convergence or resolution acceptance. Full result SHA `BC3655FF3C9C17022DDBFD3D7B58A431ED9C51AE8591FC6C4ECD4B456D18EB1F`.
- Existing GPU same-host p401 closure is 365.5nm/m61 at 32×64, not the 400nm/m56 target. It supports the direct-RS kernel as a speed-up route (measured ~47.3×, pixel/profile closure errors 5.37e-10/3.58e-11); FWHM closure discarded due wrong right-crossing formula. Exact target GPU run remains blocked by SSH auth; do not reuse old anchor output for acceptance.


## 2026-11-03 Same-anchor GPU closure runner prepared
- A single strict host-key-checked SSH attempt to `ubuntu@36.103.199.179:22` with the designated public-key identity returned `Permission denied (publickey,password)`; no remote command ran, no remote job was queried or submitted. Current GPU/driver/disk/process state is therefore unknown.
- Added isolated f5/400nm/m56 parameterized CPU/GPU direct-RS runner and same-anchor pixel/profile comparator; both pass static syntax compilation. They bind the operator-manifest SHA and write only to a new GPU-migration result root. No simulation was run. Historical ~47.3× speedup applies only to the different 365.5nm/m61 anchor.
- Existing p101→p201 ROI audit demonstrates severe finite-window dependence (W90 811.487→1629.994 µm; only 25.325% of p201 finite-map power in p101), not convergence. Next: restore SSH authorization, read-only verify remote persistent storage and running jobs, then same-node p401 CPU/GPU closure before any expanded GPU work.

## 2026-11-03 same-anchor f5/400nm/m56 p401 CPU/GPU closure
- Read-only remote checks confirmed the pinned host identity, RTX4090 availability and no prior optical job. Mounted data volume remains 20GB with 3,018,424,320 bytes free; claimed 50GB expansion has not appeared. No resize or deletion was attempted.
- CPU node19 completed in 298.0s; GPU node19 in 7.7s. Pixel/profile closure passed (relative errors 1.53e-17 / 2.13e-13), ROI integrated-energy relative difference 0, speed ratio 38.7x. Evidence snapshot includes raw NPZ, checkpoint, results, logs, comparison and manifest.
- This is backend semantic closure only; no W90 outside the cropped ROI, fixed-extraction full-band FWHM or acceptance conclusion follows. Next, launch an isolated GPU full37 same-anchor batch by resuming the verified node19 checkpoint; preserve all old 365.5nm/m61 outputs.

## 2026-11-03 same-anchor full37 GPU and nominal scout
- Corrected full37 GPU PID175725 completed f5/400nm/m56, NR32×64, p401, GL3, 37/37 in 307.4s. Raw snapshot has 37 NPZs (44,986,199B); result SHA `07618A85748EB72D52414F63280BB5E4DFC1B669EF8075203842969F7FFB2C65`, checkpoint SHA `56223b066d73f62b62db01425f049455664d3dcc4b2356b491fd094ea525320c`.
- Hash/schema reconstruction passed: NPZs match remote SHA list and checkpoint values; 37-core weighted map/profile relative peak errors 1.32e-16/4.70e-13; node19 CPU/GPU pixel/profile errors 1.53e-17/5.11e-14. Result remains `not_acceptance=true`.
- Approximate-center W90 diagnostics p101/p201/p401=811.49/1629.99/3248.27µm; p101/p201 captured 1.60%/6.33% of p401 finite map; p401 perimeter share 0.997%. Grid mismatch and finite ROI prevent convergence claim.
- Prepared 13-row p201 nominal GPU scout (f5 all five nominal wavelengths/active orders plus f1–f4 at 400nm/m56): NR64×128, GL3, 37 nodes. Estimated ≤616MB including margin, ~66.6min at measured ~307s/row; disk reserve gate is 2GB. Screening only; handoff/edge/worst-point refinement and ROI closure remain.


### 2026-11-03 — v57 nominal GPU scout v2 restart
- Read-only check found v1 orchestrator had completed row1 f5/400nm/m56 (37/37) then failed row2 f5/200nm/m110 after `KeyError: 'xy'`. The target chief ray at 200nm was valid; 12 of 96 calibration samples at 194.0–195.375nm clipped at P3_exit.
- Added isolated v2 runner/orchestrator; invalid calibration ray samples are filtered and recorded, with minimum side counts and continuity checks. Propagation and pixel formulas were not changed. Local/remote SHA and AST checks passed; schedule validation confirmed v1 row1 reuse and only row2 retry.
- Resume PID7480 launched; at 21:18:25 +08 row2 had 7/37 nodes, free disk 2,820,476,928B (>2,000,000,000B). v1 row1 output and failure evidence remain unchanged. p201 nominal scout is not full-band/ROI-converged acceptance.


### 2026-11-03 21:21 +08 — GPU scout resume checkpoint
- v2 row2 f5/200nm/m110 completed 37/37 in 182.65s, result SHA256 `014DE3FA1EDC96DE45D239A33CDE760A75291F8E05D339DA23816EF4C605A1D6`. The calibrated chief-ray metadata records 84 valid points (36 left, 48 right) and 12 rejected P3_exit clips; the invalid samples were excluded.
- v2 manifest now has two rows (v1 row1 carried forward and v2 row2); row3 f5/200nm/m111 started and was 1/37 at 21:21:03. Available data disk: 2,800,041,984 bytes. The p201 scout remains screening-only.


### 2026-11-04 — p3201 complete and p3201 nested audit v8
- Remote `COMPLETE_37_37`; node37 NPZ SHA256 `2881A7D8D3603D27DAB65887E1DAB5421E4CFFB49496E109C52650DC36076F07`, final result SHA256 `544EAB068026E5CAD59E8118DFDCCBB7899177F458D4C56BC566BCE52F23C980`, checkpoint SHA256 `CCEB92E273A8412D2D4D31DD57442D1419FE501103F1370FA2FD0D0CAC406653`. p3201 result/checkpoint remain remote raw outputs; all 37 node files were audited there.
- Audit v8 verified nine ROI levels, 9×37 node NPZ hashes, runner/operator/response identity, complete p2401→p3201 parent chain, and exact adjacent virtual/active shared crops (0 mismatches). Audit result SHA256 `8B1CFCE36945359A011B3FC463DA4E8A3684CE27BE5C2CF7A858E1F6919FBFEA`, copied locally and hash-matched.
- p2401→p3201 added ring is 43.7336% of p3201 ROI power; W90 grows 19.568→26.084mm; pilot fixed-aperture profile FWHM grows 0.742166→0.989301nm; p3201 ROI perimeter fraction 0.1249%, active-array loss 72.7402%. No ROI closure/tail bound; status `PILOT_NOT_ACCEPTANCE`; no PASS/FAIL for full band.
- GPU idle after completion; `/dev/vdb` 50GiB total, 25,029,914,624B available. Full-band calibration/holdout remains pending.


### 2026-11-04 04:45 UTC — production-patch branch-stream closure
- Read-only remote audit: host `cvm-para-ubuntu-20261020195904`, RTX4090, data filesystem `/dev/vdb` 50 GiB with ~25.0GB free; no prior p3201 or other v57 process active.
- Explicitly synchronized only producer, reducer, f5/m56/400nm context and operator manifest to a new isolated remote closure directory after confirming target paths absent; source/model/backend/ZMX hashes matched local.
- Ran f5/m56/400nm node19 on 201×201 patch, NR64×Nphi128, GL3×3: CPU 261.9s, GPU 12.7s. Full-map max relative CPU/GPU difference `1.22e-16`; W90, EE90, profile and FWHM deltas were zero at reported precision.
- Ran full 37-node GPU producer for the same response in 236.3s; all 37 node hashes, hash-set and checkpoint bindings passed. Relative max pixel error against prior CPU p201 common global pixels `1.654e-10`; independent profile/FWHM recomputation matched saved outputs. Response-specific W90 `1629.610µm`, pilot FWHM `0.01171893nm`; width is not frozen because this is only 1/5 f5/m56 calibration rows and only p201.
- Local audit result: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_p201_semantic_closure_v1/gpu_full37_artifacts/independent_audit.json`, SHA256 `D48F0F41B43DAEC162640986A215800E63DAE29C205A4C090E4E19CA0A7B91D0`. Preserved remote raw response map, profile, response and checkpoint under the isolated output path.
- Next: complete remaining f5/m56 calibration rows at 391.5, 391.75, 406.25 and 406.5nm, then calculate `W_branch=max_i W90_i`; evaluate holdout midpoints only with frozen W. Extend next to edge-margin/handoff branches. No full-band PASS/FAIL claim.


### 2026-11-04 05:14 UTC — resumed GPU edge diagnostic after host restart
- Verified host identity via pinned SSH host keys and key authentication; RTX4090 idle; `/dev/vdb` ext4 50GiB total, about24GiB free. No prior job was running; p3201 persisted with 37 node files and 37 checkpoint entries (checkpoint SHA `CCEB92E273A8412D2D4D31DD57442D1419FE501103F1370FA2FD0D0CAC406653`).
- Started the isolated legacy active-crop CPU node19 baseline at p401 for f5/m56/391.5nm (PID386259); at 05:24 UTC it was active, elapsed 2:22, CPU≈102%, no checkpoint yet. Next are virtual CPU/GPU node19 closures, then full37 only after comparison passes. No acceptance claim.

### 2026-11-04 — virtual patch backend closure
Node19 implementation gate passed for virtual detector-pixel handling: exact legacy active-crop equality; virtual CPU/GPU normalized max difference `5.165e-16`, RMS `6.332e-17`; active/off-detector power partition closes. Started isolated f5/m56/391.5nm full37 GPU run (p401, NR64×Nphi128, GL3), PIDs 401043/401045, initial checkpoint 3/37. Scientific/full-band acceptance remains pending. See Python Validation task state and REPRO v3.

Full37 progress update (UTC 05:40): wrapper PID401043 and runner PID401045 remain active; checkpoint 10/37 SHA256 `81EC6E6A6BFDE1C7E18CBA7633EDDF47C2C3EA5E4B3E1D5E4FEDDFC7C5B89031DA`. Node10 map SHA `5DCC738FFE692680CE4815062F593A2653F93F281A17BFD915650F0D108F0A47`, accumulator SHA `AEB5490C07494664680B1C2E39A5CB8DAAF1F83B625E35A1EA0CD73F8BF17D24`; elapsed 195.4s, GPU 100%/964MiB, disk 50GiB total/24GiB free. Initial measured ETA about 9 minutes. Current manifest SHA256 `BAA30568F252980E8529FA4457F2BE61E46FB7406FFDF48F0B99B60F0F924857`; REPRO v3 updated with this progress.

Full37 progress update (UTC 05:43): same wrapper/runner PIDs 401043/401045 active; 16/37 nodes complete. Node16 map SHA256 `F750555A0C4A9DC4E63F5821C3D0CDAFEA1D90D401BDF8543B749D6295DA7598`, accumulator SHA256 `C1A5345A2C2068C62D0E5614A8065EBC87621E2CEF6CA3E8F6942A78D5D3F61E`; checkpoint SHA256 `35B050FF0952CF11BFBAC94E8E26699EC09AACBFC59319110AFA5F4D37100BBA`. Elapsed 312.1s; GPU 100%/964MiB, data disk remains 50GiB total/24GiB free; estimated 7 minutes remain.

Full37 progress update (UTC 05:45): PIDs 401043/401045 active; checkpoint 22/37 SHA256 `B6D0B7A21D620C09D2416FB308D2C5C8D1E5D314BDCA564CB5A9A06D60D837B6`. Node22 map SHA256 `703921773FAC6E304AAA2B8949447ED3B32F5AA3B9D30E5F21A6E0238C57B89A`, accumulator SHA256 `B3347CE7AC6516450614019B6D2015F4E8DA33771A83BB68805866541F4EFF5F`; elapsed 428.7s. GPU 100%/964MiB, 50GiB disk with 24GiB free, estimated 5 minutes remain.

Full37 progress update (UTC 05:49): wrapper/runner PIDs 401043/401045 active, checkpoint 27/37 SHA256 `B8276E6944D5885B670C849C83FAE341A5C31ACAF6FCEB1CFEF2A5347B6D0ADC`. Node27 map SHA256 `6F209A51A838B41139AA46C79E571B6BE8AAA620775FBDD89042611A414EBDA1`, accumulator SHA256 `698CB0AD5FCF49B97E95ACAD040B6B408B11BE0BF1884C4A7F59232D73B2E32D`; elapsed 525.9s. GPU 100%/964MiB, disk 50GiB/24GiB free; estimated 3 minutes remain.

Full37 progress update (UTC 05:51): wrapper/runner PIDs 401043/401045 active; checkpoint 32/37 SHA256 `C6417A98795CB68EEEF0211722B41A46277A2647187716CE4BDD38B781D56E03`. Node32 map SHA256 `227A02FC02F614FFCF50ECBF42DF88678BDF4DF19E41FB487394A50D64640DD7`, accumulator SHA256 `7A69B28F9246FA063B19351E5732BB4BAA6FD4AC05F3F5C6300511860E5323CB`; elapsed 623.0s. GPU 100%/964MiB, disk 50GiB/24GiB free; estimated 2 minutes remain.

### 2026-11-04 — p401 virtual full37 complete; p601 nested run active
- p401 full37 completed 37/37 and local artifact audit passed. Local bundle: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p401_v1/full37_gpu_artifacts/`. Response SHA `E333A179F1AF83F32F216D804BFA60824A0661BF678898CF71926B746145363B`; checkpoint SHA `6F47FB5DCB6F5798FE75CE960F28ECE63D66EB8D39FE3FD30266E1DCB8C70CE8`; profile SHA `FB548E36319A48A2EC6DE1AB94EDA72F0BB73F0ACA24951EDED269176589DB7D`; virtual map SHA `44CCA587FD79CAFEF45A5589799FCEDE1C6357663EE873741A81567AF1062C09`; node-hash-set `8956C455814A41532F1554C66BF0D3C0DC82AC8E3B0C2303141E86E650AFE00C`.
- Independent audit `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p401_v1/full37_gpu_artifacts/integrity_audit_v1.json`, SHA `554050DC4C5DE39605CD4D54AA566A296D113E85C5FD78C73BC48A626FC3E896`, verified 37/37 node IDs, response/profile/map bindings, node hash-set and active/off energy recomputation. Active fraction 0.294854, off-array 0.705146, power closure residual 0; W90 3239.47µm, ROI perimeter fraction 0.009974.
- This remains one calibration row. `fixed_width_um` is not frozen; emitted active FWHM 0.154933nm is not a scientific resolution value: 119 active x columns span 1071µm, while profile FWHM is 1071.767µm and captured fraction 0.26535. Prior p201 remapped width 0.02390394nm was 169.462µm within 19 active columns (171µm). Both are detector/window-limited edge profiles. Virtual profile FWHM is 3.615mm with dispersion-map extrapolation flag.
- Started nested p601 same model/context: PIDs 407447/407449, output `.../virtual_patch_f5m56_391p5_p601_v1/full37_gpu/`, log `.../virtual_patch_f5m56_391p5_p601_v1/logs/full37_gpu.log`; checkpoint 4/37 SHA `10267D9488433ACCF80B98DBC64B6FAEAD81457E7A6231D3EEDA63B473376766`, node4 SHA `2D98C55A40C5E091223A828DA50F5EDC8D16A214703EE02A50F75CBD93BE007D`, accumulator SHA `72939CE5C0549E1CE7508F4F73A24CB629890CF9755A39C5C4277CDDC90BFC74`. GPU 100%/950MiB, 50GiB disk/~24GiB free; current expected remaining ~23min.
- p601 manifest `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p601_full37_manifest_v1.json`, SHA `096B200EBBD68D200193EA1D7E8E5DAF29C37CDAB3B16CF70DD526F2A629F480`; REPRO `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_virtual_patch_f5m56_391p5_p601_v1.md`, SHA `DEDEE9D4CD4FA1705B8E3280FB9BBFAB7BB1EA47C87B23246487FC3872CE756D`.
- Official schedule: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_extraction_calibration_plan_v1/manifest.json` SHA `4B152241907DF6B0AA8E629855C3446632733738A4F76C2199223D5C239EEF78`; it lists 391.5 as f5/m56 handoff-left calibration, 391.75 right calibration, 391.625 holdout. Candidate schedule SHA `C2AC8D7A91204F66690E14E74CAEEF4EAB5F9DDE918F09D6812ECA460E797238` says 391.5 m56 is outside active array (edge margin -0.707975mm), 391.75 inside, and `orders_changing=[56]`. No m57/m58 substitute is assigned by this schedule.

P601 checkpoint update UTC 05:58: wrapper/runner PIDs 407447/407449 active; 7/37 nodes complete; checkpoint SHA256 `1FDF22962CA7D08FE6EA3E1E8C5A74A317FA8D8917419E020493D6BD38CC0D85`; node7 map SHA256 `1FDD4643F1127F614BC3F1685FB7DA3C7CF05961B7D84E05BF344508CE50F517`; accumulator SHA256 `A753ABCDEA554AF22BB9F290CDF1B66A1AAA68AB626A548224E256630B39AE2F`; elapsed 289.5s. GPU 100%/1088MiB, 50GiB disk/~24GiB free; estimated ~21 minutes remain.

P601 checkpoint update UTC 06:19: same PIDs 407447/407449 active; 9/37 nodes complete; checkpoint SHA256 `BB2C51075E8DBE8967C4188CA76869619DEF31A545ED61420DB120784066FC62`; node9 map SHA256 `8D7822FB448EC43A8F73AB6CB56C230AFD961C079515315E2398998571D5461D`; accumulator SHA256 `E511433AE4DEFC875B29FB146F92F7C3918211F338FACC8B03C4C7EBF4D482EE`; elapsed 371.9s. GPU 100%/1088MiB, disk 50GiB/~24GiB free; current estimated remaining ~19 minutes.

P601 checkpoint update UTC 06:22: PIDs 407447/407449 active; 12/37 nodes complete. Checkpoint SHA256 `91B0A439DE6AABC0079746175DB89B6CDF1FCE699BFB9C5BD944B688F2994BFB`; node12 map SHA256 `79A7FA1BB1A40E901A49A44FF7EB370111AB0F014E8693E11959E76DE73A726E`; accumulator SHA256 `9FDFD6FBE719B2EA7EF7C38322CB8B57BAD12CACD2EF523A08EE3EC700D8EEB8`; elapsed 495.4s. GPU 100%/1088MiB; data disk 50GiB/24GiB free; ETA about 17min.

P601 checkpoint update UTC 06:25: same PIDs 407447/407449 active; 15/37 complete. Checkpoint SHA256 `2252E441924B0C59BF0A78F1942D8FA2F4786699CFB1AB1FB94597F0C9137985`; node15 map SHA256 `5167B9173C0149D0AC1506468097809A38068DD7A105F5190A8BD87724F019CE`; accumulator SHA256 `DF31978B70AED5488AFAD3109D8FDE5CD0496A51AE3A0442D36B4365B96AC800`; elapsed 618.9s. GPU 100%/1088MiB, disk 50GiB/~24GiB free; ETA ~15min.

P601 checkpoint update UTC 06:28: same PIDs 407447/407449 active; checkpoint 18/37 SHA256 `C2A4C6E3C69A14C068E0A85FE9BE31E84C9DDA102A247132CBBAF60634C2E7EC`; node18 map SHA256 `7AA7E58BFC6BDA078D635D06BB1069E6CDF5F08BCB9B9EACB6FB6AC324C31DDD`; accumulator SHA256 `F839BA54B6333AF2ED803A4B57B6CB130DE385E7FBDD46D80DDCDB7A37395BCF`; elapsed 742.5s. CPU ~103%, GPU showed 0% at this instant with 1088MiB retained; disk 50GiB/~24GiB free. Keep observing same PID; ETA ~13min.

P601 checkpoint update UTC 06:33: same PIDs 407447/407449 active; 22/37 complete. Checkpoint SHA256 `7E77D993D089693F308D015DE9724E14E0377AD4DD2A12D8D48A6604942593DD`; node22 map SHA256 `6FD983D134263DD40349670A3664C98E7C311AA63BE01EE43E199E16D6B66226`; accumulator SHA256 `B6F64FF00482831F0D0A3D43D9040DC880CA5673B4EAF1B9226058031B1DFBB6`; elapsed 907.3s. GPU 88%/1088MiB, disk 50GiB/~24GiB free; ETA ~11min.

P601 checkpoint update UTC 06:36: PIDs 407447/407449 active; 25/37 complete. Checkpoint SHA256 `2D283909906E9FC91DF16F462892D4E583EFE62FED748B9FA1A98D814D31907A`; node25 map SHA256 `9216F7A977A9FE3DAE953B1FD0287D0037417BAA4BFBCBA25F70B0A7AB1493BB`; accumulator SHA256 `01B11BA40432DE6F30D27430A90217508FD904EAC1544460C1E8133ED335D430`; elapsed 1031.0s. GPU 100%/1088MiB, disk 50GiB/~24GiB free; ETA ~8min.

P601 checkpoint update UTC 06:40: PIDs 407447/407449 active; 27/37 complete. Checkpoint SHA256 `7D2C3BD68D8A3E45323964D51602A5CE34BD2FCE0DCC177BF4FF2727D3EFEBB0`; node27 map SHA256 `D58F6068616BB2478AFAC65328AADC5D47B86579CD2370266F6B0F82DA6F1D4E`; accumulator SHA256 `C9B65EDDD52703AC3CC7398B252CF09BC5C8C6FA46BBD40E116F501B97B8D9E6`; elapsed 1113.4s. GPU 100%/1088MiB, disk 50GiB/~24GiB free; ETA ~7min.

## 2026-11-18 冻结阶梯光栅光谱仪本轮方法

依据用户指令，仅wiki归档，无新科研仿真、无work修改。新增冻结总结、方法页、哈希清单与项目索引；更新项目状态、知识库索引、输出索引、Active_Tasks冻结区及sources/log。当前结论：五纤有限几何2px门槛通过；红端收敛线宽0.0501–0.0530nm，0.04nm目标未达标。[[01_Projects/Optiland_MAROONX_Unsliced_Reference_20261116/FROZEN_METHOD_REPORT_20261118]]为本轮阅读入口；停止自动推进，后续需用户另行授权新版本。


## 2026-11-22 OAP 全谱联合 Fisher 信息估计

- 核验 GH5、反演输入和归档观测，复算原七参数 Jacobian，完成 Fisher 联合估计、Schur 补、波段和 ROI 消融及噪声敏感性检查。预测、原奇异值和半步长一致性通过 L2。见 [[04_Experiments/OAP_Fisher_20261122]]。


## 2026-11-22 五 ROI 对称差分倾角初始化

- 新增七参数反演 v3 入口，先用对称差分试探倾角，再按全谱联合求解。原批次八个候选的单步初始化均通过双残差判据。最佳历史候选的完整 CPU 开关对照通过 L2，最终 RMSE 一致，前向候选 105 → 96。见 `work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/REPRO_ROI_DIFFERENCE_INIT_20261122.md`。


## 2026-11-24 OAP 准直 NA 审计

- 核对真实反射修正版 ZMX 哈希与处方、49 条归档原生几何光线并重算三波长角功率分位，L2 数值审计完成。独立原生加载因当前 ZOS-API 许可状态 Unknown、无主光学系统而未完成。见 [[04_Experiments/OAP_Collimation_NA_Audit_20261124]]。

- 2026-11-24：新建五路共用迈克耳孙 FTS 基线；核93份映射场哈希并执行理想单色与400 nm 单源模式 RF 控制。系统回程、光纤与端到端仍未完成，详见 `wiki/01_Projects/Michelson_5ROI_20261124/TASK_STATE.md`。

- 2026-11-24：五路迈克耳孙项目续算回程几何和400 nm主支波场；发现取光片一级鬼像较强，传播相位仍需检验，系统未完成。详见 `wiki/01_Projects/Michelson_5ROI_20261124/TASK_STATE.md`。

- 2026-11-24：五路迈克耳孙任务完成Optiland几何、固定P1相位与鬼像局部控制；实际波场耦合和系统验收未完成。详见 `wiki/01_Projects/Michelson_5ROI_20261124/TASK_STATE.md`。

- 2026-11-24：五路迈克耳孙续算ZoomFFT、数值鬼像界、实体反射镜候选与P1原型；实际物面和纤端尚未连接，详见 `wiki/01_Projects/Michelson_5ROI_20261124/TASK_STATE.md`。

- 2026-11-24：五路FTS统一布局续算，发现旧回程碰撞并建立折转候选；完成400nm单模式工作级场，快速模型尚未过预算，详见 `wiki/01_Projects/Michelson_5ROI_20261124/TASK_STATE.md`。

- 2026-11-24：完成 400 nm 中心 13 路低秩 Gram 对照，发现 200 nm 离轴 P0 截窗及 600 nm 频谱支持问题，建立 16 mm 主支算子和本机逐模式可恢复批次；状态及限制见 `wiki/01_Projects/Michelson_5ROI_20261124/TASK_STATE.md`。

- 2026-11-24：200nm 离轴九节点样品/PEC 复交叉局部门通过；修正支持的600nm中心快慢比对完成；建立并验证双频直接和的FTS共同扫描合成算法，均不表示全链验证通过。

- 2026-11-25：按用户新阶段顺序安全停止本地全源Gram控制器，当前子任务自然完成并保留；先独立验证FTS单色全带线型，不连接远程GPU。详见 `wiki/01_Projects/Michelson_5ROI_20261124/TASK_STATE.md`。

- 2026-11-25：按阶段顺序暂停全源样品批次；完成阶段1的91节点受控FTS单线、实际源有限锚点、独立双线及数值审计。控制输入局部L2，完整物理系统全带未取得资格，等待设计审核。

- 2026-11-25 阶段一补图：Optiland原生两臂和最终折转/校正中继、固定纤芯叠加、5通道保存谱与干涉图；图/输入哈希 `work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_optiland_native_final_04/figure_manifest.json`、`work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_review_spectra_interferograms_03/report.json`，报告 `wiki/04_Experiments/Michelson_FTS_Stage1_20261125.md`。中心光线相对保存几何交点最大6.86e-13 mm，双线DC+AC相对总峰值差1.14e-7；真实范围及历史上游限制不变。阶段二用户暂停，本次无新GPU提交；一次只读SSH状态核验超时，最后有限smoke是否退出未获当前证据。

- 2026-11-25 按要求改为单张连续三维光路图：`work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_optical_continuous_3d_04/`，基于 Optiland 实际顺序实体面、连续追迹和表面网格统一渲染；P1两臂差1.22e-13 mm，接续追迹对中继点≤1.17e-12 mm，与原几何≤6.86e-13 mm。阶段二继续暂停，未进行远程检查或计算。

## 2026-11-25 第二阶段恢复：GPU全带生产运行中

用户已明确恢复阶段二并授权既有GPU。严格SSH核验同主机、RTX4090 `GPU-bccc87f0-7909-edcf-5855-2c46c541b0eb`、驱动525.105.17、持久盘UUID `f6a39a1f-2c71-43c1-af42-23c865183f5d`，启动前无计算进程/会话，可用磁盘23GB；不改计费、不关机。新实例合成双精度ZoomFFT/NUFFT误差2.373e-14/2.293e-12、退出0。既有4模式×双偏振样品与PEC Gram CPU/GPU最大相对L2 2.848e-10；q截断扩展只限定200/400/600离轴代表模式，非全模式保证。

独立生产控制器 `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/gpu_production_controller_v1.py` SHA256 `8590469908f32f93beb0f425a133319ff02f41c9c06bac15e04ae1bf57b4b448`。199nm两模式先导24.68s、2/2双偏振合格，其中Jones10.21s；正式作业 `m5roi_gpu_fullband_01`（控制PID 4970，现场重新核实），日志 `logs/gpu_fullband_production_01.log`，账本及检查点 `output/gpu_fullband_01/`，每波长Jones独立保存。首检199nm已完成17/25模式，其余运行中；初估数小时而非已完成。控制器固定13路径、双偏振、GH5，5/9/17/33节点自适应，逐模式检查点及失败隔离；保留q<=0.006数值截断、主镜13mm数值瞳及不含鬼像。存在可安全复用的先导GPU检查点；历史CPU候选尚未满足所有相同检查条件，未盲目复用。按需续跑前核验tmux、PID、锁、manifest、日志及检查点，禁止重复提交。

完整节点、样品与PEC谱、跨波长插值及相位、五路FFT、噪声和最终验收尚未完成。候选 `gpu_aggregate_node_v1.py` 仅静态语法检查，未执行或验证。输入身份、命令、路径、边界见 `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/REPRODUCE.md`。原上游未收敛门保持冻结；用户明确不允许关机释放。

阶段二增量：199/200/201.113nm各25模式×2偏振已完成且控制器未记录失败；唯一生产会话 `m5roi_gpu_fullband_01` 继续。199/200nm的33点去相位汇总闭合1.88e-15/8.98e-15，199nm另与独立CPU逐模式加权直接求和对照，最大差/通道臂A 2.51e-15。独立加密频率网格和直接积分已完成合成控制，范围和数据见 `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/REPRODUCE.md`；真实数据全带频率加密、8个波长留出、实际连续谱及FFT仍未完成。生产粗略速度约每波长两分钟、数小时级，运行中不得重复提交。

阶段二下游：CPU批聚合实测5节点，199nm对GPU相符；归档回收199nm已核50偏振哈希。201.113nm独立留出四邻点比值最大差4.79372e-4，旧2e-5门失败；保留作为局部实际证据。200nm硬切与199.854027nm名义权重守护的实际UV控制、2x/4x网格与直接积分见 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/uv_boundary_compare_01/report.json`，守护降低边缘误差，但不解决插值留出。全带CuPy恢复候选和验收/作图入口已保存，CPU 5节点小带执行，GPU后处理和93节点尚未执行；生产GPU持续，不重复提交。完整命令及局限见 `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/REPRODUCE.md`。

阶段二依赖等待作业已授权启动：远端 tmux `m5roi_postdep_05`、控制PID 21859（重查为准），实时状态 `output/postproduction_dependency_01/state.json`、依赖manifest `dependency_manifest_v6.json`、日志 `logs/postproduction_dependency_05.log`。等待中的主生产只有一个GPU进程；先导结束不触发生产完成。真实199nm 50偏振checkpoint哈希/形状/自适应门和逻辑自检通过。生产完成后依次执行93节点检查、小带CPU/GPU对照、CPU全带汇总、两种边界GPU恢复/8留出/直接积分、SVG/质量台账；失败保留并停审或标注工程候选，完整流程尚未执行。历史上游不收敛及201nm留出失败仍有效。完整路径和恢复入口见 `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/REPRODUCE.md`。

阶段二正式工程计算及回收：93波长×25双偏振模式、13路径完成，93聚合节点与93模式tar均已哈希核对；189项逐波长/控制日志哈希匹配。依赖v6路径变量错误保留并以v7续行，未重跑生产；hard/guard全谱、PEC干涉/FFT与五路图均保存。8留出仅201.113nm失败，最大比值差6.025e-4；guard 2x/4x最大1.368e-4、4x/8x最大9.516e-5，均在599.970nm。保留原失败与工程限制，非精确L3；详见 `wiki/04_Experiments/Michelson_FTS_Stage2_20261125.md` 和 `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/REPRODUCE.md`。完整可回收资料与SHA索引 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/final_integrity_01/manifest.json`。

阶段二交付最终核验：93聚合与93模式归档及189日志哈希已核对；4x/8x守护带全带最差9.516e-5、距600nm约0.030nm，两端各去2nm最大约1.456e-5。五路实际图已目检；完整最终报告 `wiki/04_Experiments/Michelson_FTS_Stage2_20261125.md`，最新661项文件清单 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/final_integrity_02/manifest.json`。用户要求的工程结果已保存，原留出门未通过和硬件不确定性保留，不能声称精确/硬件L3。

最终补齐并哈希核对小带CPU/GPU恢复对照数组、原始谱控制和后处理阶段日志；最终SHA清单 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/final_integrity_03/manifest.json` 含684项，替代先前快照；阶段二报告中的路径已同步。

阶段二补充旧未卷积接收对照：旧raw_sample/raw_reference与新物理臂A/PEC单独比较，各芯最大差0.00122–0.00269，受不同接收路径和旧回程不完整限制，不作为精度验证。最终报告已更新，最新691项完整清单 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/final_integrity_04/manifest.json` 替代此前快照。

- 2026-11-27：新增五路 FTS 盲观测核查，七参数反演尚未完成，详见 `wiki/01_Projects/FTS_5ROI_Inverse_20261127/TASK_STATE.md`。

- 2026-11-27：补充五路点频盲拟合与封存后评分；有限OPD复前向和独立全空间控制仍未完成。

- 2026-11-27：五路反演补充全原生格拟合及PEC-only有限扫描2×/4×控制，整体仍受空间因子化和上游未收敛限制。

- 2026-11-29：完成固定样品臂 Optiland 几何模型与本机复演。保留旧中继对照，原五物点在三个锚点的腔口、后板首返与参考光通过进芯检查。装配与验证见 `wiki/01_Projects/Michelson_Sample_Arm_Optiland_20261128/报告.md`。


- 2026-11-29：已准备新样品合楔角 0.01° 的五路 FTS 正向批次，独立冻结 βx=0.008°、βy=0.006°，本地核验传输清单和启动脚本；等待用户配置新 GPU，未连接或提交。详见 `wiki/01_Projects/Michelson_5ROI_Tilt001_20261129/TASK_STATE.md`。


- 2026-11-30：五 ROI 条纹隔离任务完成四波长单色及名义宽带两回波模型、数值对照和噪声示例；保留初版错误与修正，未改变上游未收敛状态。实际装置验收待条件补齐，详情见 `wiki/01_Projects/Michelson_Five_ROI_Fringe_20261130/报告.md`。


- 2026-11-30：0.01° 样品合楔角的五路全谱 93/93 波长完成，核对 14,477 个本地回收文件。补充与 0.001° 基线的光谱和干涉图对比。报告 wiki/04_Experiments/Michelson_FTS_Tilt001_Fullband_20261130.md。

- 2026-11-30：固定样品臂第二阶段复谱独立审核，见 `wiki/01_Projects/Michelson_Five_ROI_Spectrum_20261130/log.md`。

- 2026-11-30：已对 0.01° 样品五路全谱进行单参数腔长解算。主结果 99.999947010 µm，完成裁剪波段和积分网格对照。见 wiki/04_Experiments/Michelson_FTS_Tilt001_Gap_Inversion_20261130.md。

- 2026-11-30：按用户澄清完成 0.01° 五路全谱七参数联合解算、封存评分与裁剪敏感性分析，报告 wiki/04_Experiments/Michelson_FTS_Tilt001_Joint_Inversion_20261130.md。

- 2026-11-30 在 `wiki/01_Projects/Michelson_Five_ROI_Fringe_20261130/报告.md` 加入单色四对照折线图，逐项核对四波长的五芯极值与表中 ROI。

- 2026-11-30 修订固定样品臂五 ROI 的报告、图注和阶段验收记录。样品条纹、回波 SNR、复谱与噪声预算限于腔口和背板首返两路径。单色线宽及双线检查由标准单反射器独立给出。见 `wiki/01_Projects/Michelson_Sample_Arm_Optiland_20261128/验证规划.md`。


- 2026-11-30：13路径新固定臂第一阶段名义受控门槛通过并经主审确认；上游未收敛状态不变，第二阶段启动。

- 2026-12-14：完成多波长相移干涉 `_v4`（L2 数值与几何前置验证）：(1) 建立先封存后求解的 `30` 组跨腔长（`50/100/500 µm` 偏离窗中心 `±2–8 µm`）、跨膜厚、跨倾角（`±0.015°`）严格独立盲评与 `2×2` 先验/底噪消融，新 `ROI 0` 粗扫使全样本跳纹率降至 `0.0%`（收敛率 `100.0%`），实证 `A10` 被高统计信噪比淹没回 `A00` 而 `A11` 将严苛率提升至 `36.7%–43.3%`；(2) 完成 `100 µm` 中腔 PZT 二次滞回与对数蠕变及 `±1–2 pm` 波长漂移复合扫描（`460` 组任务），确立闭环 PZT 滞回 $\le 0.5\%$、蠕变 $\le 1.0\ \mathrm{nm}$ 与复合波长 $\le \pm 1\ \mathrm{pm}$ 采购红线；(3) 在 `Optiland 0.6.1` 中完成方案 B1/B2/B3 三维实体追迹、角谱衍射与原对偶三维凸包净空核查，证实 B1 需 $z_{\mathrm{gap}} \le 0.363\ \mathrm{mm}$ 与 $\theta_{\mathrm{PD}} \ge 3^\circ$ 防鬼像，直通 `+X` 撞击 `OAP4→BS2`，全反射折返 `B2_OAP_16x/24x` 零色差实现 `100.0%` 自接收、`0/20,000` 串扰并通过全部 `6` 项三维凸包门禁。报告见 `wiki/04_Experiments/Sparse_Wavelength_L3Precheck_BlindAndOptiland_20261214_v4.md`。

- 2026-12-16：完成"多波长相移干涉"原理专题 PPT（5 页，清华紫色学术模板，可编辑 .pptx + 配套讲稿 + 逐页预览自检）：涵盖方案总览与端到端信号流、单波长四步 PZT 相移 GLS 复振幅解调、8 参 13 路径前向模型与四大解耦机制、_v4 三级盲反演流水线、L2 数值验证结论与硬件红线。全部数字与公式口径取自冻结报告 _v2/_v3/_v4，未引入新数值结论，未修改任何冻结文件。产物位于 `C:/Users/wuxianzhi/.orca/bots/ppt/output/多波长相移干涉原理专题_20261216/`。


<!-- sparse_wavelength_vis400_k8_20261216_v1 -->
- 2026-12-16 多波长相移干涉 400–600 nm、K=8、100 µm 专项完成 M1–M4 数值验证。报告 wiki/04_Experiments/Sparse_Wavelength_Vis400_600_K8_20261216_v1.md。

- 2026-12-16：应 sasage 要求，多波长相移干涉 专题 PPT 追加第 6–7 页"噪声与模型失配预算分解"：第一档 6 类直接击穿腔长 <1.0 nm 几何预算项（波长系统/随机偏移、线宽与线型失配、重度模型失配 B1b+E2 Tier2、无监测 RIN/散斑、开环/大滞回 PZT），第二档 4 类仅击穿四膜厚预算项与 2 类预算内对照（E1 探测噪声、ΔZ_arm+共模温漂），并标注该清单汇总 _v1–_v4、不含 _v5 双臂两窗差模温漂 5.60 nm 色散项。数据全部取自 owner 提供的 Excel 预算分解工作簿（Sheet03/04/05），deck 更新为 7 页并通过逐页预览自检。


<!-- verification_b_c24_interactive_web_20261216_v1 -->
- 2026-12-16 完成多波长相移干涉 _v5 C24 交互单文件，含冻结毫米坐标三维光路、五管接收和四步相移演示。冻结对象逐字段一致，177 项源文件生成前后 SHA-256 一致。Chromium 直接打开和不透明来源 allow-scripts 嵌入共六组视口通过，未实测 Google Sites。产物与复现见 work/02_analysis_code/verification_b_c24_interactive_web_20261216_v1/REPRODUCE.md。
