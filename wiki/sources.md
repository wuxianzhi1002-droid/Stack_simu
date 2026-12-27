# Sources

## 2026-12-27 · 405–905 nm 多波长相移干涉 Optiland 0.6.1 三维光机、公差与第二层接口 `v2`（独立 L2 终审附条件通过：`visnir_405_905_optiland_3d_20261225_v2`）

- **状态说明：** 经 `光学仿真审核专家` 独立只读 L2 终审（条目 53）裁决**附条件通过（限本机 CPU、冻结代理模型与列明工况）**；放行受限第二层名义算子闭合与隔离敏感度研究，完整端到端含空间混合/鬼像/绝对功率链联算及 GPU/Colab 等价性待补齐对应门禁。原 `v1`（47 项，SHA-256 `f217a11c...`，条目 51 驳回）完整只读留档。**冻结 Wiki 原代快照说明：** 登记本条目前已完成全树只读验真（`2026-12-27T02:22:11Z` 退出 `0`，原代 `wiki/sources.md` SHA-256 `c8dd928c...` 已记入 `runtime_environment_lock.json`），本次登记不改动 `work/` 下任何封存文件。
- [正式 L2 评估报告（主控撰写，含条目 53 全部披露与放行门禁）](04_Experiments/VisNIR_405_905_Optiland_3D_Optomechanical_20261227_Report.md)
- 代码与统一只读验真入口：`work/02_analysis_code/visnir_405_905_optiland_3d_20261225_v2/`（首轮 21 份 `.py` + `REPRODUCE.md` + `provenance_followup/` 5 份补遗脚本，0 `__pycache__`；统一只读验真入口 `provenance_followup/seal_followup.py verify`）；数据、55 键契约 `optical_transfer_contract_405_905_v2.{npz,json}`、首轮清单（`manifest_sha256.json`，136 项，自身 SHA-256 `ca2e90e129c22db30019f6ac050032759d2ef64263f1687291db1521fe73dbf6`）、补遗清单（`provenance_followup/followup_manifest_sha256.json`，140 项，自身 SHA-256 `74238709d272e91c2c1ba15976ee6b0e4eca14d87b48cc86e635334e40e33674`）、`PROVENANCE_REPORT.md`、`BLOCKER_CHECKS.md` 与 5 幅 300 dpi 图件位于 `work/04_results_and_datasets/visnir_405_905_optiland_3d_20261225_v2/`。

## 2026-12-25 · 多波长相移干涉联合压力（Tier-2）10 因素双向消融归因（`visnir_tier2_noise_ablation_20261225_v1`）

- **状态说明：** 经科研仿真主控独立内审通过（L2 合成模型双向扰动消融，`n=48`，2,496 份观测 / 4,992 套拟合；`G_anchor` 与 `G_replay` 最大差 `0.0`，上游 5,946 项零变更，104 组评分重算 0 偏差；尚未送交 `光学仿真审核专家` 外部审计）。
- [正式报告整合章节（§2.2 完整 15 项噪声清单与 §3.5 十因素双向归因）](04_Experiments/VisNIR_Grating_vs_Eight_Laser_Screening_20261223_Report.md)
- 代码与复现入口：`work/02_analysis_code/visnir_tier2_noise_ablation_20261225_v1/`（8 份 `.py` 脚本与 `REPRODUCE.md`，0 `__pycache__`）；数据、自检与 3 幅 300 dpi 图件位于 `work/04_results_and_datasets/visnir_tier2_noise_ablation_20261225_v1/`（含 `registered_design.json`、`case_scores.csv`、`combination_summary.csv`、`interaction_and_top3.json`、`air_split_paired.csv`、`G_anchor_observe.json`、`G_anchor_solve.json`、`G_replay.json`、`RESULTS.md` 及 `manifest_sha256.json` 7,640 项，自身 SHA-256 `2fa73a27752eebc49d429b14517fc77c4ac3b880f52aae6e7c6d4b8055e0ae0b`）。

## 2026-12-23 · 多波长相移干涉 阶段 B v2（正式 L2 验收通过，附末端舍入补验局部例外）：4L PMMA 零紫外双路线 `n=48` 工程筛选（`visnir_stage_b_screening_20261223_v2`）

- **状态说明：** 经 `光学仿真审核专家` 独立只读终审（条目 45）裁决**通过正式 L2（限冻结模型内 `n=48` 双路线工程筛选）**，签认末端 $2\times 2$ 协方差矩阵尺度舍入补验（`verify_roundoff_recovery.ps1`，仓外独立复验退出码 `0`；原冻结清洁入口登记退出码 `1`）为本版局部例外，彻底关闭事项 43 全部实质阻断项。
- [正式 L2 筛选报告（按新版 report_guidelines 重构整合版）](04_Experiments/VisNIR_Grating_vs_Eight_Laser_Screening_20261223_Report.md)（已完整整合原 `VisNIR_vs_5aK8_StageB_Screening_20261223_v2.md` 与 `VisNIR_vs_5aK8_StageB_Screening_20261223_v2_L2_Acceptance_And_Errata.md` 全部结论及事项 45 四项勘误；该两份旧报告已于 2026-12-23 经 sasage 确认［事项 46 e290］逐文件删除，注：`work/` 下 5,946 项清单中旧报告路径已由本新版报告替代，`work/` 内其余数据/代码/图件零改动）。
- 代码与复现入口：`work/02_analysis_code/visnir_stage_b_screening_20261223_v2/`（11 份前置冻结 `.py` 脚本、`REPRODUCE.md` 及末端舍入恢复脚本 `verify_roundoff_recovery.ps1`，0 `__pycache__`）；数据、协议 `protocol_stage_b_exec_v3.json`、五份校准 CSV、UV 预算、`inputs/speckle_4d_factors.npz` 冻结 Cholesky 因子、私有逐例扰动库、双独立探针 `fits/isolation_probe_{tier0,stage_b}.json`、`replay_verification.json`、执行日志与 5 幅 300 dpi 图位于 `work/04_results_and_datasets/visnir_stage_b_screening_20261223_v2/`（`scientific_frozen_inputs.json` 核验 6,013 项基线含四版历史清单 `942 / 473 / 396 / 4,079` 零增删改；`manifest_sha256.json` 封存 5,946 项产物，自身 SHA-256 `9b7bcd30793ca445c28f040060a4b5b7eb04a2399c73ff57a826cc6b453fff73`）。

## 2026-12-23 · 多波长相移干涉 阶段 B（降级登记，含独立终审勘误）：4L PMMA 零紫外双路线 `n=48` 工程筛选参考（`visnir_stage_b_screening_20261222_v1`）

- **状态说明：** 经 `光学仿真审核专家` 独立终审（条目 43）驳回正式 L2 验收；经 sasage 拍板（条目 36 e269）保留全部 4,079 项原始封存文件零改动，附终审勘误降级登记为“限定模型内 `n=48` 工程筛选参考”，结项后直接转向台架硬件标定与 L3 实测。
- [2026-12-22 封存筛选及 12-23 降级历史评估（按新版 report_guidelines 重构整合版）](04_Experiments/VisNIR_Grating_vs_Eight_Laser_Screening_20261222_Historical_Assessment.md)（已完整整合原 `VisNIR_vs_5aK8_StageB_Screening_20261222_v1.md` 与 `VisNIR_vs_5aK8_StageB_Screening_20261222_v1_Audit_Errata_20261223.md`；该两份旧文件已于 2026-12-23 经 sasage 确认［事项 46 e290］逐文件删除，注：`work/` 下 4,079 项清单与 `v2` 科学快照中对应旧报告/勘误路径已由本新版报告替代，`work/` 内其余文件零改动）。
- 代码目录 `work/02_analysis_code/visnir_stage_b_screening_20261222_v1/`（8 份脚本 + `REPRODUCE.md`，0 `__pycache__`）；数据、可执行输入包、四进程封存链与 5 幅 300 dpi 图目录 `work/04_results_and_datasets/visnir_stage_b_screening_20261222_v1/`（含 `protocol_stage_b_exec_v2.json` SHA-256 `40aeb97f...`、`inputs/inputs_manifest.json` SHA-256 `60b6e85a...`、`truth_commitment_pre_obs.json` SHA-256 `89471b7d...`、`scientific_frozen_inputs.json` 1,929 项科学基线零变更、`manifest_sha256.json` 4,079 项产物自身 SHA-256 `f1488d8bdb9602566a2d471c66d19178a91e477378bf40241ecae188e158afe4`）。

## 2026-12-22 · 多波长相移干涉 阶段 A-v2：零紫外样品面预算、校准核闭合、三角色隔离与阶段 B 冻结协议

- [阶段 A-v2 签字报告](04_Experiments/VisNIR_ZeroUV_Tier0_V2_Signoff_20261222.md)，代码 `work/02_analysis_code/visnir_zero_uv_tier0_v2_20261222/`（16 份脚本 + `REPRODUCE.md`），数据、协议与 4 幅 300 dpi 图 `work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/`（含 `protocol_stage_b_frozen.json` SHA-256 `d1020176e20ccbab5f93fae85d874662a2fc16d605c14c4bdf0201fb065f2156`、`scientific_frozen_inputs.json` 1,532 项基线零变更、`manifest_sha256.json` 396 项产物自身 SHA-256 `30401131ec9a3b6cf8108e60888640318b6628b86a1b5c7746d9eae53b7aab72`；条目 41 独立复审附条件评议后由 sasage 特批带 3 项补丁并入阶段 B 合并终审）。

## 2026-12-21 · 多波长相移干涉 阶段 A：严格零紫外（`≥405/413 nm`）整改、统一子集重选与 4L PMMA 双路线 Tier-0 数值验证

- [阶段 A 实验报告与 20261221_v1 勘误](04_Experiments/VisNIR_ZeroUV_Tier0_Remediation_20261221_v1.md)，代码 `work/02_analysis_code/visnir_zero_uv_tier0_remediation_20261221_v1/`（含 `REPRODUCE.md`），数据与 4 幅 300 dpi 图 `work/04_results_and_datasets/visnir_zero_uv_tier0_remediation_20261221_v1/`（`scientific_frozen_inputs.json` 分列 123 项只读科学输入与 3 项共享登记前后 0 变更，`manifest_sha256.json` 封存 473 项产物，自身 SHA-256 `89e6bf80daebfa14c7a93ea9587e61cb1ca277ec4588f7556ade4c29bf61d1ba`）。外部公开规格参考：WHO UV 分类、Edmund Optics #62-974 400 nm 长通滤光片、Coherent OBIS LX/LS、Roithner（SPL445-50-3 / RLT635-30MGS / S83500MG / RLT850-50MGS）、ams OSRAM PLT5 520DB_P、AeroDIODE 905LD-1、Ondax PowerLocker VBG、CNI 稳频激光及 Hamamatsu S1337-16BQ。

## 2026-12-21 · 多波长相移干涉 定向 L2 复核（宽狭缝 Vis-NIR/Pure-NIR + 先验宽度扫描 + 商用 CW 激光网格）

- [实验报告](04_Experiments/VisNIR_WideSlit_PriorSweep_CommercialLaser_20261221_v1.md)，代码 `work/02_analysis_code/visnir_prior_commercial_laser_20261221_v1/`（含 `REPRODUCE.md`），数据与 4 幅 300 dpi 图 `work/04_results_and_datasets/visnir_prior_commercial_laser_20261221_v1/`（`frozen_input_hashes.json` 历史 118 项含 3 项共享登记；`manifest_sha256.json` 942 项封存原样保留不变；独立审稿与口径勘误见上条 [阶段 A 报告 §7](04_Experiments/VisNIR_ZeroUV_Tier0_Remediation_20261221_v1.md)）。

## 2026-12-16 · 多波长相移干涉 PMMA 新基准、跨配方迁移、近红外、BARC 九参及光源架构（并行 A/B 线 + BARC 专项）

- **并行 A 线（任务 1 跨膜厚 10 波长依赖 & 任务 3 近红外/跨波段可行性）**：[实验报告](04_Experiments/PMMA_Wavelength_Transfer_And_NIR_Feasibility_20261216_v1.md)，代码 `work/02_analysis_code/pmma_wavelength_transfer_and_nir_20261216_v1/`（含 `REPRODUCE.md`），数据与 4 幅 320 dpi 图 `work/04_results_and_datasets/pmma_wavelength_transfer_and_nir_20261216_v1/`（`frozen_input_hashes.json` 核验 27,283 项零改动，`manifest_sha256.json` 封存 980 项）。核心外部材料与器件来源：Sultanova et al. (2009) PMMA Sellmeier、Chang et al. (2006) PMMA UV 薄膜光谱、Corning HPFS 7980 2025 数据手册、Johnson & Christy (1972) Cu 光学常数、Siefke et al. (2016) ALD TiO₂、DeVore (1951) Rutile TiO₂、Hamamatsu S1337-16BQ / G12180-003A 及 Energetiq EQ-99X 数据表；已同步更新 `wiki/02_Literature/Materials/Material_References.md` 第 7 节。
- **PMMA+BARC 5 层膜 9 参数对比版**：[实验报告](04_Experiments/PMMA_BARC_9Param_Comparison_20261216_v1.md)，代码 `work/02_analysis_code/pmma_barc_9p_compare_20261216_v1/`（含 `REPRODUCE.md`），数据与 3 幅 300 dpi 图 `work/04_results_and_datasets/pmma_barc_9p_compare_20261216_v1/`（`frozen_input_hashes.json` 核验 115 项零改动及 v4 盲集封存，`manifest_sha256.json` 封存 574 项）；BARC 5 振子 K-K Lorentz 参考模型（背景来源 EPO §0051 与美国专利椭偏示例）已并入 `wiki/02_Literature/Materials/Material_References.md` 第 8 节。
- **并行 B 线（任务 4 SLD+光谱仪+PZT & 任务 5 多路单波长窄带源合束）**：[实验报告](04_Experiments/MultiWavelength_SLD_Spectrometer_vs_Combiner_20261216_v1.md)，代码 `work/02_analysis_code/multiwavelength_source_arch_20261216_v1/`（含 `REPRODUCE.md`），数据与 4 幅 300 dpi 图 `work/04_results_and_datasets/multiwavelength_source_arch_20261216_v1/`（`frozen_input_hashes.json` 核验 159 项零改动，`manifest_sha256.json` 封存 35 项）。

## 2026-12-15 · 多波长相移干涉 v5 补算

[报告](04_Experiments/Sparse_Wavelength_TwoArm_Optiland_Opt250_20261215_v5.md) 的补算部分使用 `work/02_analysis_code/sparse_wavelength_twoarm_optiland_20261215_v5/` 中的逐射线介质面模型和冻结 v3 两套名义膜系，`work/04_results_and_datasets/sparse_wavelength_twoarm_optiland_20261215_v5/supp_before.json` 保存复算前 376 项输入。采用 `final_flux_*.csv`、`supp_p95.json`、`supp_return.csv`、`supp_mechanical.json` 核实通量、组合姿态、回返与机械净空。历史主光线表和调试分芯表不作为验收依据。

## 2026-12-15 · 多波长相移干涉 Opt250 双臂 v5

- [实验报告](04_Experiments/Sparse_Wavelength_TwoArm_Optiland_Opt250_20261215_v5.md)。代码 `work/02_analysis_code/sparse_wavelength_twoarm_optiland_20261215_v5/`，输出 `work/04_results_and_datasets/sparse_wavelength_twoarm_optiland_20261215_v5/`。冻结来源逐文件指纹见 `work/04_results_and_datasets/sparse_wavelength_twoarm_optiland_20261215_v5/frozen_input_hashes.json`。
- `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2/m1_8p_band_selection.json` 提供 K10，配套 `common_baseline.py` 提供十三路径八参模型。外置 FTS 20261208 v2 的追迹基元、三维凸包和照明几何作为起点，v3 的 `spectral_transfer_v3.npz` 提供端口对照。[Corning HPFS 数据手册](https://www.corning.com/media/worldwide/csm/documents/HPFS_Product_Brochure_All_Grades_2025_11.pdf#page=4) 提供热光系数。

- 多波长相移干涉（`_v1–_v4`）与外置五路 FTS（`_v2`）全工况噪声误差矩阵 Excel 导出（`_20261215_v1`，2026-12-15）：`work/02_analysis_code/sparse_wavelength_error_matrix_export_20261215_v1/`（`export_error_matrix_workbook.py`、`REPRODUCE.md`），只读引用 `30` 项冻结 CSV/JSON 与结构参考模板（`noise_and_fit_error_matrix_5.xlsx`、外置 FTS `_v2`、`sparse_wavelength_phase_shift_*` `_v1–_v4`）；产物目录 `work/04_results_and_datasets/sparse_wavelength_error_matrix_export_20261215_v1/` 含 `VerificationB_and_FTS_Noise_Error_Matrix_20261215_v1.xlsx`（7 个 Sheet，SHA-256 `3fb5dc99d1a8e37b005d727ca22b142fb7bab9c6f78df952ba69c891085d133d`）、`frozen_input_hashes.json`（SHA-256 `976aaedb45b0597e03d40c7c3d667d63c6098bb5df92c753ed788ed285182342`）与 `manifest_sha256.json`（SHA-256 `b73c7afb069d71d3a63fd00a6fdf505a3a9c81b72762342adb27f5b67992d93c`）。

- 多波长相移干涉 `_v3` `0.05 nm` 黄金线宽离散光源硬件可行性与容差全耦合核算（`_20261211_v3`，2026-12-11）：`work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v3/`（`common_baseline.py`、`lineshape_and_forward_v3.py`、`m1_h1_eq99x_pareto.py`、`m2_tolerance_and_lineshape.py`、`m3_h2_rin_speckle.py`、`m4_hardware_matrix.py`、`generate_figures_and_manifest_v3.py`、`REPRODUCE.md`），只读引用 `60` 项冻结输入（含 `_v1`、`_v2` 全套代码/结果/图件/报告及上游冻结契约）；产物目录 `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/` 含 `frozen_input_hashes.json`、`manifest_sha256.json`（SHA-256 `63a71c4e0aae62e067574b05f6bcb42a7228c17a00d77e2c46e152ce1dafbe10`）、`m1_h1_pareto_summary.json`/`m1_h1_crlb_grid.csv`/`m1_h1_mc_cases.csv`、`m2_tolerance_summary.json`/`m2_tolerance_all_cases.csv`/`m2_rf_etalon_suppression.csv`、`m3_h2_rin_speckle_summary.json`/`m3_h2_mc_cases.csv`/`m3_mmf_speckle_modes.csv`、`m4_hardware_decision_matrix.json`/`m4_hardware_decision_matrix.csv`/`m4_nuv300_cases.csv` 与 `figures/` 下 4 幅 PNG；正式报告见 `wiki/04_Experiments/Sparse_Wavelength_Hardware_Feasibility_20261211_v3.md`（SHA-256 `a92bfd248f2abc6d5e42af4bcb6d7fe751dab2acfd0055d2df1f788379cb6ba0`）。

- 多波长相移干涉 `_v2` 未知参考臂零位 8 参数与 `0.05 nm` 有限线宽 RF 窗全耦合压力测试（`_20261211_v2`，2026-12-11）：`work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v2/`（`common_baseline.py`、`inversion_8p.py`、`m1_8p_crlb_band_selection.py`、`m2_dz_arm_ablation_and_check.py`、`m3_8p_coupled_mc.py`、`m4_8p_multicavity.py`、`generate_figures_and_manifest.py`、`REPRODUCE.md`），只读引用 `35` 项冻结输入（含 `_v1` 依赖与 `_v1` 自身代码/结果/报告、`_v3` `spectral_transfer_v3.npz`、Stage 2 `_v2` 汇总、`fit.json`/`score.json` 及第一阶段物理/噪声定义）；产物目录 `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2/` 含 `frozen_input_hashes.json`（35 项冻结文件）、`manifest_sha256.json`（SHA-256 `a2868b7edafed6fc40bf520ef7c8402de04433bd2516bd90af031c82fceea412`）、`m1_8p_band_selection.json`/`m1_8p_crlb_comparison.csv`、`m2_consistency_and_ablation.json`/`m2_dz_arm_ablation.csv`、`m3_8p_mc_summary.json`/`m3_8p_mc_all_cases.csv`、`m4_8p_multicavity_summary.json`/`m4_8p_multicavity_cases.csv` 与 `figures/` 下 4 幅 PNG；正式报告见 `wiki/04_Experiments/Sparse_Wavelength_PhaseShift_8Param_Coupled_20261211_v2.md`（SHA-256 `ee0178190327eff5876cef51f3345b1eb36053918f45e2b81dc7ea985e8bd0c5`）。

- 多波长相移干涉 最优稀疏离散波段 + 四步压电相移非线性盲反演预研（`_20261211_v1`，2026-12-11）：`work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v1/`（`common_baseline.py`、`m1_band_selection_crlb.py`、`m2_rf_etalon_coherence.py`、`m3_phase_shift_inversion.py`、`m4_multi_cavity_adaptivity.py`、`generate_figures_and_manifest.py`、`REPRODUCE.md`），只读引用 `_v3` `spectral_transfer_v3.npz`、Stage 2 `_v2` 汇总、`fit.json`/`score.json` 与第一阶段物理/噪声定义；产物目录 `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v1/` 含 `frozen_input_hashes.json`（24 项冻结文件）、`manifest_sha256.json`（SHA-256 `b33930e24645847c1f4dbc5ee1b9bc3c233715fb94c445877d9058de01ae2f96`）、`m1_band_selection_results.json`/`m1_crlb_comparison.csv`、`m2_coherence_sweep.csv`/`m2_thermal_drift_bias.json`、`m3_zero_noise_closure.json`/`m3_mc_summary.json`/`m3_mc_all_cases.csv`、`m4_multi_cavity_summary.json`/`m4_multi_cavity_cases.csv` 与 `figures/` 下 4 幅 PNG；正式报告见 `wiki/04_Experiments/Sparse_Wavelength_PhaseShift_Feasibility_20261211_v1.md`（SHA-256 `248cf0ebfa523d4f744a3f6b91441d1c873e3de9643723f23b05d951946a2ca0`）。

- 外置五路 FTS 第二阶段（`_20261208_v2`）OLS 分档位独立重绘图（2026-12-09）：`work/02_analysis_code/external_fts_stage2_mc_20261208_v2/plot_figures_ols_by_tier.py`（SHA-256 `8cd52b47a77055c2690a40bbc214d912a97fd0cd47eb55841f253819e3c6d57f`）与 `REPRODUCE_ols_by_tier.md`；只读复用 `stage2_summary.json`，输出至 `work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2/figures/ols_by_tier/` 下 `7` 幅 PNG（`mc1_top6_errors_ols_tier1/2.png`、`mc2_combined_power_ols_tier0/1/2.png`、`mc3_reference_strategy_ols_tier1.png`、`mc4_zpd_estimators_ols_tier1.png`），保留原封存 `4` 幅图与 `stage2_score_and_report.py` 未改动。

- 外置五路 FTS 第一阶段竖版帕累托图重绘（2026-12-09）：`work/02_analysis_code/external_fts_noise_budget_20261203_v1/plot_pareto_vertical.py`（SHA-256 `a6b2776fbfad95dd781bb7fa2ebfca08698c17d49dee391d23ea1d5ece8e6262`）与 `REPRODUCE_pareto_vertical.md`；只读复用 `stage1_bias_sweep.csv`、`stage1_random_ranking.csv` 与 `stage1_detector_grid.csv`，输出 `work/04_results_and_datasets/external_fts_noise_budget_20261203_v1/figures/pareto_error_budget_vertical.png`（SHA-256 `ec2424d184d93ec834ff3ac041b1e23b7c140f50ff54ef5fcc7343c33c44cab6`），保留原始 `pareto_error_budget.png` 与 `generate_stage1_report.py` 未覆盖。

- 外置五路 FTS 第二阶段非线性盲反演重算（`_20261208_v2`）：`work/02_analysis_code/external_fts_stage2_mc_20261208_v2/`（`instrument_calibration.py`、`spectral_acquisition.py`、`monitor.py`、`stage2_noise_generator.py`、`stage2_blind_solver.py`、`stage2_runner.py`、`finite_audit.py`、`stage2_score_and_report.py`、`verify_inputs.py`、`REPRODUCE.md`），只读引用 `_v3` 谱域契约 `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v3/spectral_transfer_v3.npz`（SHA-256 `6c45b86e4904c374c9b25f76c91e6346bb2e3a0f4d62c9c9b47f206200f41e8e`）、`_v3` 工作点 JSON 及冻结基线 `fit.json`/`score.json`；产物目录 `work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2/` 含 `pre_score_sealed_hashes.json`（SHA-256 `aca442e6a0afdeb271d5f377ac726ed600b4e3ed80735a59f0ce6ba3d1595f85`）、`stage2_summary.json`（SHA-256 `ca3f07f0d5421c81bad7707f93ec84ff6a62f9286a0a6e381a148aab7e38a87d`）、`stage2_manifest.json`（SHA-256 `d5601f36e8e604026a6db8d51df98d7048507b004370321f3463ea9a03ca12b1`）、`stage2_all_cases.csv`、`instrument_frequency_calibration.npz`、`zero.json`、`benchmark.json`、`smoke.json`、`checkpoints/`（314 项）、`finite_audit/`（4 项）与 `figures/` 下 4 幅 PNG；正式报告见 `wiki/01_Projects/External_FTS_FullChain_Noise_Plan_20261203/第二阶段非线性盲反演报告_v2.md`（SHA-256 `b08cbad1ebc7993dc0133757d66f58100913fe9d89e46197463127f72008d0a1`）。

- FTS 入射准直判据（Jacquinot 发散半角）与 OAP4 出口准直度方法页：`wiki/03_Methods/FTS_Collimation_Jacquinot_Limit_20261208.md`（SHA-256 `dc78d6dcf71d3f235494fd505c7bda3f656ea4e236ca062a26990a3d00bb00e8`）与配图 `wiki/03_Methods/FTS_Collimation_Jacquinot_Limit_20261208.png`（SHA-256 `6c7edcf213044391d13f27c360fd367b63804086db00134afa926833f44c606b`）；基于冻结 `_v2` 追迹脚本与实测汇总 `work/02_analysis_code/external_fts_high_throughput_optiland_20261208_v2/return_fts_relay_optiland.py`、`work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/return_fts_verification.json` 只读复算，并关联第二阶段波数标定脚本 `work/02_analysis_code/external_fts_stage2_mc_20261208_v2/instrument_calibration.py` 与 `_v2` 报告 `wiki/01_Projects/External_FTS_HighThroughput_Design_20261204/高通量外置FTS光路设计验证报告_v2.md`。

- 高通量外置五路 FTS 辐射桥偏振/界面口径修正与分端口谱域接口（v3）：`work/02_analysis_code/external_fts_high_throughput_optiland_20261208_v3/`（`polarized_paths.py`、`relay_transfer.py`、`spectral_contract.py`、`radiometric_noise_bridge_v3.py`、`verify_v3.py`、`REPRODUCE.md`），只读复用 `_v2` 几何与射线记录；产物目录 `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v3/` 含 `spectral_transfer_v3.npz`（SHA-256 `6c45b86e4904c374c9b25f76c91e6346bb2e3a0f4d62c9c9b47f206200f41e8e`）、`radiometric_stage2_workpoint_v3.json/csv`、`v3_verification_manifest.json` 与 `figures/` 下 2 幅 PNG；勘误已同步至 `wiki/01_Projects/External_FTS_HighThroughput_Design_20261204/高通量外置FTS光路设计验证报告_v2.md`。

- 高通量外置五路 FTS 无碰撞三维光路重构（v2）：`work/02_analysis_code/external_fts_high_throughput_optiland_20261208_v2/`（13 个文件：`audit_v1.py`、`optiland_primitives.py`、`kohler_illuminator_optiland.py`、`return_fts_relay_optiland.py`、`geometry_solids.py`、`mechanical_audit.py`、`verify_beam_envelopes.py`、`plot_layout.py`、`run_optics.py`、`radiometric_noise_bridge.py`、`finalize_verification.py`、`REPRODUCE.md`、`TASK_STATE.md`）；只读复用冻结 `_v1` JSON、EQ-99X 辐亮度表、C79-80 折射率节点及第一阶段伴随 DFT 模块；结果目录 `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/` 含 `v1_read_only_audit.json`、`mechanical_clearance_audit.json`、`beam_envelope_trace_hits.json`、`verification_summary.json`、`kohler_verification.json`、`return_fts_verification.json`、`radiometric_stage2_workpoint.json/csv`、`figures/` 下 4 幅 PNG、`REPRODUCE.md` 及校验清单 `design_verification_manifest.json`（SHA-256 `1bf89266f1f2e68890572c93d594fd8ca4f5e5e7aabce7394921a3c368cc5e48`，覆盖 30 个本版文件与 115 个冻结输入）；正式报告见 `wiki/01_Projects/External_FTS_HighThroughput_Design_20261204/高通量外置FTS光路设计验证报告_v2.md`。

- 外置五路 FTS 第二阶段非线性盲反演：`work/02_analysis_code/external_fts_stage2_mc_20261204_v1/`（`stage2_noise_generator.py`、`stage2_blind_solver.py`、`stage2_runner.py`、`stage2_score_and_report.py`、`REPRODUCE.md`），只读引用 `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261204_v1/radiometric_stage2_workpoint.json` 与 `work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_de_03/fit.json`、`score.json`；产出、封存哈希与 4 幅汇总图见 `work/04_results_and_datasets/external_fts_stage2_mc_20261204_v1/stage2_manifest.json`、`pre_score_sealed_hashes.json`、`stage2_summary.json`、`stage2_all_cases.csv`、`finite_audit/` 与 `figures/`；正式报告见 `wiki/01_Projects/External_FTS_FullChain_Noise_Plan_20261203/第二阶段非线性盲反演报告.md`。

- 高通量外置五路 FTS 光路设计验证：`work/02_analysis_code/external_fts_high_throughput_optiland_20261204_v1/`（`optiland_primitives.py`、`kohler_illuminator_optiland.py`、`return_fts_relay_optiland.py`、`radiometric_noise_bridge.py`、`REPRODUCE.md`）、结果与校验清单 `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261204_v1/design_verification_manifest.json`（含 `kohler_verification.json`、`kohler_sample_rays_400nm.npz`、`return_fts_verification.json`、`return_spot_data.npz`、`radiometric_stage2_workpoint.json/csv` 与 `figures/` 下 4 幅 PNG 及其 SHA-256），以及正式报告 `wiki/01_Projects/External_FTS_HighThroughput_Design_20261204/高通量外置FTS光路设计验证报告.md`。

- 外置五路 FTS 全链路含噪误差预算第一阶段：`work/02_analysis_code/external_fts_noise_budget_20261203_v1/`（`physics_chain.py`、`stage1_bias_sweep.py`、`stage1_random_covariance.py`、`generate_stage1_report.py`、`REPRODUCE.md`）、结果与校验清单 `work/04_results_and_datasets/external_fts_noise_budget_20261203_v1/stage1_manifest.json`（含 `stage1_zero_injection.json`、`stage1_covariance_audit.json`、`stage1_bias_sweep.csv`、`stage1_bias_sweep.json`、`stage1_unit_sensitivity.csv`、`stage1_zpd_estimators.csv`、`stage1_detector_grid.csv`、`stage1_cross_scheme_50ke.json`、`stage1_random_ranking.csv` 与 `figures/` 下 4 幅 PNG 及其 SHA-256），以及第一阶段报告 `wiki/01_Projects/External_FTS_FullChain_Noise_Plan_20261203/第一阶段误差预算报告.md`。

- 外置五路 FTS 全链路含噪误差分析规划（v2 补充来源）：补充核验 `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/guard_filon_correction_v1.py`、`work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/REPRODUCE_DE_v3.md`、`work/02_analysis_code/michelson_5roi_gpu_20261125_v1/p0_operator_gpu_v2.py`、`work/02_analysis_code/michelson_5roi_gpu_20261125_v1/fast_relay_operator_gpu_v4.py`、`work/02_analysis_code/michelson_5roi_20261124_v1/optiland_reflective_relay_v3.py` 及 `work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/`；核实 `EQ-99X_datasheet_digitized_220_580nm_5nm.csv` 实际波长覆盖为 200–800 nm。

- 外置五路 FTS 全链路含噪误差分析规划：`wiki/01_Projects/External_FTS_FullChain_Noise_Plan_20261203/规划方案.md`；复用冻结数据 `work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/collected_01/output/guard_filon_correction_01/data.npz`、反演基线 `work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/fit_seven_de_v3.py`、FTS 矢量传递脚本 `work/02_analysis_code/michelson_5roi_20261124_v1/vector_fts_transfer_multi_v2.py`、EQ-99X 光源表 `wiki/02_Literature/Materials/EQ-99X_datasheet_digitized_220_580nm_5nm.csv`、复合方案对比摘要 `work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1/common_workpoint_summary.json`，并参考既有误差规范 `V10_V17_Noise_Level_Definitions_20260907.md`、`physical_spectral_noise_pipeline_v7.md`、`MultiROI_Stage3_Blind_Perturbations_20261011.md` 与 `OAP_Fisher_20261122.md`。

- ABCD_Coupling_20261202：`work/04_results_and_datasets/michelson_abcd_coupling_20261202_v1/source_hashes.json` 保存固定几何、源谱、原生复场元数据和参考臂来源；状态与限制见 `wiki/01_Projects/Michelson_ABCD_Coupling_20261202/进展.md`。

- 三组RF复FFT盲反演：`work/04_results_and_datasets/michelson_rf_blind_inverse_20261201_v1/`；输入与代码哈希见 `provenance.json` 和 `input_manifest.json`，评分前封存哈希位于 `run_v2/pre_score_sealed_hashes.json`。

- RF窗对照正式报告：`wiki/01_Projects/Michelson_RF_Wedge_Compare_20261201/RF窗对照仿真报告.md`；源、代码和几何哈希见新结果目录的 `provenance_final.json`。

- RF 窗对照任务：`work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1/`，共同源和新腔角几何，状态为进行中。

- EQ-99X 固定样品臂 13 路 v4：`work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1/corrected_v4/` 保存修正传播核、统一源强度/复场、离散线型及噪声诊断；`wiki/01_Projects/Michelson_EQ99X_13Paths_20261130/两阶段验收报告_v4.md` 记录适用边界。

- 0.01° 五路七参数差分进化及局部最小二乘的正式复算与仪器响应见 wiki/04_Experiments/Michelson_FTS_Tilt001_Joint_Inversion_20261130.md，种群演化、局部候选、谱线和评分保存在 work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_de_03/。

- 0.01° 五路七参数初值独立性复核见 wiki/04_Experiments/Michelson_FTS_Tilt001_Multistart_Check_20261201.md，64 组起点、全带拟合、评分和新版图见 work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_multistart_02/。

## 2026-11-09 光刻胶绝对测高与掠入射调平专项调研

- `wiki/02_Literature/Photoresist_Absolute_Height_Grazing_Incidence_Review_20261109.md`：曝光前独立测量，胶顶面相对RF下表面的距离/姿态；17项核心证据（8项论文/研究、3项厂商资料、6个专利族），七问卡、补偿前后口径、需求分档、成本/时间及参考传递比较。建议继续但收窄主张；非新仿真/实验或工业领先资格。
- 关键原始来源：ASML 2014 SEC EX-99.6、2018 IWAPS UVLS-2；ASML US20100233600A1/US6924884B2/US7248337B2/US20220244651A1；Nikon JOSAA `10.1364/JOSAA.26.000010`可见摘要/表、US20140293278A1同族及官方S635E技术页；SMEE CN110376846A同族。精确URL/图段及访问限制见报告P01–P09/P14，不用专利数字作量产规格。
- 国内原文：`10.3788/AOS201636.0812001`（理论—实验差不等于绝对精度）、`10.3788/AOS201636.0512002`（重复性/线性与采样率分开）、`10.3788/AOS202242.0412002`（Table 4工艺匹配标定后的残差，已目视核表）；数字光栅修复`10.3390/mi16121326`区分人工遮罩均值与68nm最坏值。高NA需求支撑来自imec 2026机构摘要`10.1117/1.JMM.25.2.021208`，未取得全文。
- 本地重读：Ghim 2017原文（报告§10登记路径/SHA，顶面剖面对照曾去零位）；用户Zotero的Yun/Joo 2018原文（椭偏膜层→干涉几何，设计值非高度真值）。原PDF原位保留；不新增分析代码或修改其索引。
- 原矩阵/笔记及两份PDF前后SHA一致；旧分析副本本轮出现外部并发修改，`ef022…`变为`ee6c02…`，未写入/回滚，§2.1所引定义重读一致。身份细节和未取得来源见新报告§10；不能声称所有旧文件哈希不变。
- `wiki/01_Projects/Photoresist_Absolute_Height_Review_TASK_STATE_20261109.md`：本轮独立任务、起始哈希、文献/静态验收及停止边界；不恢复任何旧GPU或仿真任务。

## 2026-11-06 文献目的与应用逐篇分析副本

- `wiki/02_Literature/Thin_Film_Metrology_Purpose_Application_Analysis_20261106.md`：原76主体研究＋CA01/CA02/BG01共79张七问卡，逐项区分论文既有记录、本轮原始来源核对、推理与缺证；含需求覆盖、简化替代B0/B1/B2/B3/H、可验证改进及继续/收窄/调整条件。原矩阵不改，不宣称重读全部79篇全文。
- `wiki/02_Literature/Thin_Film_Metrology_Research_Matrix_20261101.md`：副本基础，起始/交付复核SHA256 `7d4015ce5571fab2df23adb2dae22f67eaa2ccf4edc8f9abf6b0e6f97d69db98`；原始题录、A/F/S、数值与页码追溯入口。`wiki/02_Literature/Local_Ref_Papers_Review_20261102.md`提供14文件既有审查记录，不冒充本轮全部重读。
- 本轮原始来源补核：SR06 DOI `10.1364/OL.44.005418`作者摘要，CC04清华论文摘要，XR02/OD01 NIST作者机构页；直接补读SI05/SI06/SR08/OD05本地页及OD05渲染，具体路径/SHA/页码见副本§23.1。当前源页不能取得的内容标缺证，不升级全文范围。
- `wiki/组会汇报/notes_1028.md`：本轮比较所用五ROI/已知膜系七参、前向与M0差异及历史算例定义；不是当前实机性能或部署状态检查。未冻结的精度/速度/材料范围保留待定。
- `wiki/01_Projects/Thin_Film_Metrology_Purpose_Application_TASK_STATE_20261106.md`：本轮独立文献任务状态、原件哈希、79卡验收、剩余证据和停止边界；不恢复历史科研运行。

## 2026-11-02 本地ref_papers全文审查与综述补充

- `wiki/02_Literature/ref_papers/`：用户提供14份PDF、142页；逐文件身份/原始SHA与相关证据页见本次审查记录。全部原位保留，14/14 SHA前后未变，没有迁移/改写/删除原论文。该目录不构成其他科研任务授权。
- `wiki/02_Literature/Local_Ref_Papers_Review_20261102.md`：14文件分类、哈希、证据页、实际pypdf读取/Poppler渲染命令、环境版本及限制；记录Zhang 2022 Fig.12与正文内部数值冲突、Volkov正式可见页与隐藏旧文本的区别。
- `wiki/02_Literature/Thin_Film_Metrology_Research_Matrix_20261101.md`：保留原66条与用户排版，新增SI08/SR08/SE06/CC06–09/OC05/OD04–05共10主体条，现16类76项；SI05重复只补全文证据，CA01/02两篇波长标定支撑另列，Marois 2018仅方法背景。补完整标准不确定度与重复性区别、成像SE耗时和工业VTS；不是76次独立膜厚实物验证。
- `wiki/01_Projects/Thin_Film_Metrology_Review_TASK_STATE.md`：本轮范围/完成与静态核查。仅文献/文档更新，无Zemax、GPU、SSH、网页、科研模型计算或分析代码修改；无项目数值/实物资格提升。

## 2026-11-02：仅恢复多光纤Echelle任务，v41断点核查

- `wiki/01_Projects/Multifiber_Echelle_Zemax_TASK_STATE.md`及`Multifiber_Echelle_Zemax_EXECUTION_ANCHOR.md`：登记用户排除B1、精确任务/报告ID、内部唯一Executor `/root/echelle_executor_resume` 与v41实际断点；不按其他聊天的最近任务恢复。
- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v41/`：已使用的原生三Biconic代表完整芯重放代码、配置和REPRODUCTION.md；源码/配置SHA本轮独立核对匹配报告。
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v41/`：continuation、native_biconic_replay.json、surface_table.json与9个代表波长完整芯NPZ；本轮核JSON/continuation SHA，未重跑或重审所有NPZ。`work/01_simulation_models/multifiber_echelle_zemax_20261101_v41/native_clear_fixed_three_biconic_echelle.zmx` SHA与报告一致。只能支持已有几何重放/保存重开证据，最终全带FWHM/串扰/提取仍未通过；新v42物理审计和后续原生LSF正在接续。

## 2026-11-01 15:08 Echelle恢复核查

- 16:10补充：v32–v38代码/结果/相应模型保存于同版本02/04/01路径，逐文件见索引。v32/v33首阻挡与实际矩形余量修复、v35/v36固定姿态/差分尺度继续三镜优化，尚无最终资格；v34 `full_field_pupil_gate.json`实测25field×7源瞳全通过及少量原生Huygens NPZ/CFG/text，200nm欠采样诊断不当PSF通过；v37/v38为本机Biconic双曲率面接口/原生sag反射小门，不是整机验证。新增证据不在旧v29阶段194件清单内，后续另封存。

- 15:58补充：v30是真实STANDARD sag分支的三镜几何种子（约1.195μm代表最差RMS，不是线宽/原生资格）；v31原生Huygens/瞳门探针因实际chief偏向母面顶点而失败，`huygens_pupil_probe.json`明确psf_cases为空，错误瞳PSF未运行。后续继续原生瞳定义及固定三镜重放，所有输入/失败与复现本地保存；两者不在v29先前194件阶段清单内，须后续另封，不回写旧清单。

- 15:53补充：`wiki/04_Experiments/Multifiber_Echelle_Zemax_20261101.md`为当前精确TASK_ID/REPORT_ID的阶段报告草稿，不是旧B1。`..._v29/p0_p1_stage_manifest.json`封存194件本地代码/模型/结果及报告快照；Research逐项独立核全部匹配、task_complete=false。v26联合Camera输入/方向与瞳CSV已原生端点验证；v27/v28镜组种子未原生验证，原厂TMA来源SHA与视场限制明确；v30继续修真实STANDARD曲面分支。当前仍无全带0.020nm/五路/三路资格，不混同完整性与科研有效性。

- 15:45补充：`work/02_analysis_code/multifiber_echelle_zemax_20261101_v25/`及同名04结果为封存v20固定模型的代表完整芯/瞳与1nm多级次格式原生扫描，包含finite_source_*.npz、format_block_*.npz、checkpoint、覆盖/接受CSV与排除级次留出审计。当前390nm运行中、无执行错误；代表多mm像斑暴露单OAP像质失败，不是已完成PSF/全带分辨率资格。后续v26仅先少量瞳/像差诊断，优化后必须重核实际新几何，不能把旧格式数组当新镜组结果。

- 15:40补充：v18仍碰撞的布局候选保留；v19离面向量/有限体预筛由v20固定原生结构重放，原生模型SHA已独立匹配。v21物理审计CSV/JSON仅支持代表工作主光线45/45真实到达及定律闭合；其独立conical fixture失败单列，后由v23/v24独立修正并落盘六例方向门通过。全部代码/模型/结果位于对应版本02/01/04目录，逐文件见索引。v22为本机PSF接口元数据，不是PSF结果；当前v25有限源/瞳与后续全带尚在进行，不授0.020nm资格。

- 15:32补充：v15–v16独立几何修复代码/输入/README均留本地，v15接口错误与v16原生运行分别记录；`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v17/`为`..._v17/diagnose_native_geometry.py`对v16原生逐面数据的物理诊断：逐段反射/Snell/光栅和OPL、真实有限实体碰撞CSV、表面CSV和布局图。查出工作级碰撞及负传播，当前P1不合格；图由原生端点绘制用于诊断，不声称是Zemax原生界面布局导出或合格设计。v18修复继续，数值/科学资格未放行。

- 15:27补充：`.../multifiber_echelle_zemax_20261101_v11/`与`..._v12/`代码/结果为本地向量方向候选搜索，前者邻级比较代理有误保留，后者改为不同波长相同光栅角启发筛选，不是原生资格。`work/02_analysis_code/multifiber_echelle_zemax_20261101_v13/`实际构建并运行固定原生全结构，模型在同名01目录，逐面光线/实体棱镜顶点/姿态表/45配置同几何SHA/continuation在同名04目录；有裁光与实体遮挡风险，未通过P1。v14代码/结果仅对上述原生数组做共同探测坐标后处理；v15修真实布局进行中。逐文件接口/验证级别见代码索引。

- 15:16补充：`work/02_analysis_code/multifiber_echelle_zemax_20261101_v8/`、`..._v9/`、`..._v10/`为无历史Executor实际接续代码/配置/复现说明；逐文件职责见代码索引。对应结果/原生模型在同版本04/01目录。v8坐标失败保留；v9棱镜200/400/600nm与独立Snell局部闭合；v10修正完整源面/NA旋转并使用有限原生OAP孔径，已保存relay_report/source_and_na/NPZ/continuation和模型。37/91名义样本接受1.0及40.00–40.21μm像宽只支持有限采样中继诊断，高NA欠采样/全谱格式/衍射/最终0.020nm尚未通过，不拿程序95%布尔改写门槛。
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v8/p0_native_report.json`保存材料目录原文/来源SHA：MISC/F_SILICA下限210nm、CAF2下限230nm，拒绝外推；已有HERAEUS/SUPRASIL_1_2A范围184.95–2325.9nm。全石英候选是任务允许设计优化，不声称原三材料种子已经通过。

- 当前TASK_ID为`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`；下节旧B1新增P0复核系Executor压缩后串线所写，保留证据，但不是本轮用户任务或Echelle进度。执行归属及复发证据见`wiki/06_Issues/Echelle_Executor_Task_Mismatch_20261101.md`与本任务状态。
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v6/p0_native_grating_trace.json`：6例单光栅原生测试成功、无errors，SHA=`cd310cc1274c3689798d7d60580e875b6f503bbe4fb2a8e0497bc35e3d2ac5e0`；入口SHA与本版本身份测试登记值一致。仅局部光栅方向/单位核验，不是谱仪资格。
- `work/01_simulation_models/multifiber_echelle_zemax_20261101_v6/p0_native_reflective_grating_79lpm.zmx`：原生单光栅模型，独立复算SHA=`6e0e1c965bf1e2fa4bcdbe6807a6a76b159b5a218f872094e06cd82c5f9408c0`与结果登记一致。v7为未运行复制件且仍指v6输出，不可直接覆盖运行。

## 2026-11-01 B1共用像面P0当前复核

- `work/02_analysis_code/b1_shared_image_zemax_20261101_p0_v2/p0_recheck.py`：按当前授权的G1主方案与G0备用方案重建尺寸来源/10对几何表，并对本机OpticStudio API做自有实例、无模型无追迹许可探针；本机POP_V2 Python 3.11.15，执行约9.4秒。
- `work/02_analysis_code/b1_shared_image_zemax_20261101_p0_v2/REPRODUCTION.md`：精确命令、环境、输入/输出和停止边界。
- `work/04_results_and_datasets/b1_shared_image_zemax_20261101_p0_v2/`：P0输入、来源表、两方案共20行间距/有符号间隙、当前环境/API回执、摘要、执行日志和manifest。manifest SHA256=`49a468d33227aecbc5c375f49c02307c1599d7ce961c7d3218fe4a392bd3e768`；封存时14项逐项存在且SHA匹配。其状态页输入哈希对应更新前快照，后续状态页修改已在报告中披露。G1 400/440 μm为用户设计假设，G0 125 μm外径为旧笔记未证实假设；涂层/支架/胶层/扇出等未知。
- `wiki/04_Experiments/B1_Shared_Image_Zemax_20261028.md`、`wiki/01_Projects/B1_Shared_Image_Zemax_TASK_STATE.md`：记录本次P0复核；2026-11-02用户续行后，既有P1交付已完成Research复核，见下方续行记录。
- `wiki/05_CodeNotes/Analysis_Code_Function_Index.md`：逐文件登记v2入口及复现说明。API许可有效只是本机条件证据，不是光学或装配验证。

## 2026-11-01 薄膜计量逐篇文献扩展

- `wiki/02_Literature/Thin_Film_Metrology_Research_Matrix_20261101.md`：16类66个唯一原始研究条目的逐篇对照，每类3–7项；应用/样品、精度定义、采集与计算时间、原始论文入口、A/F/仿真/题录边界，附类内比较、对象分组、产品/工业用途、公开成本和本项目定位。XP01仅核题录、未填数字；未取得全文或时间/报价者明确留缺。不是66项独立实物验证，也非穷尽式系统综述。
- `wiki/02_Literature/Thin_Film_Metrology_Methods_Review_20261029.md`：保留原概览，新增逐篇扩展入口，修正“常规共焦双峰法”与“共焦＋反射率模型化纳米膜测厚”的边界；不覆盖历史论文/实验数据。
- `wiki/01_Projects/Thin_Film_Metrology_Review_TASK_STATE.md`：本轮文献任务范围、66项分类、静态检查和未核证事项。只改上述知识页与来源/日志；未运行仿真、访问云机、改8769或创建分析代码。

## 2026-10-28 B1共用像面Zemax P0

- `work/02_analysis_code/b1_shared_image_zemax_20261028_v1/p0_geometry.py`：按任务书G1/G0设计输入生成五端10对像面距离/芯径和名义裸包层间隙、包络及近轴NA表；Python标准库本地执行。
- `work/02_analysis_code/b1_shared_image_zemax_20261028_v1/p0_environment.py`：本机OpticStudio注册/文件/进程/许可端口条件记录脚本；只读，不启动程序。
- `work/02_analysis_code/b1_shared_image_zemax_20261028_v1/p0_api_probe.py`：自有独立OpticStudio standalone无追迹API/许可探针；读取许可与空系统模式，仅关闭自身实例。
- `work/02_analysis_code/b1_shared_image_zemax_20261028_v1/seal_manifest.py`、`REPRODUCTION.md`：P0交付SHA封存和本地复现命令/范围说明。
- `work/04_results_and_datasets/b1_shared_image_zemax_20261028_v1/`：P0输入、尺寸来源CSV、20行几何/净间隙、环境/API回执、摘要、执行日志、失败尝试记录及delivery manifest。G1的400/440 μm是用户批准的设计假设；G0的125 μm外径仍是未证实的名义假设。没有产品、涂层、固定座、胶层、去涂层长度、扇出/弯曲尺寸来源。
- `wiki/04_Experiments/B1_Shared_Image_Zemax_20261028.md`、`wiki/01_Projects/B1_Shared_Image_Zemax_TASK_STATE.md`：P0结果与分级边界；此条最初登记时P1未开始，后续P1已按用户授权完成，现等待Research审查。API许可通过不代表光学设计或装配通过。

## 2026-10-28 B1共用像面Zemax P1

- `work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v44/b1_shared_image_nominal_two_oap_v44.zmx`：OpticStudio原生名义双OAP反射模型，已保存并由新自有API实例重开回读；SHA256=`e39dbf1aff03fe3cc09974c367bf66bcf7bf0bce1dc16c57da2e3064c937d88`。不是厂商CAD/实物镜头模型。
- `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v42/`、`..._p1_v43/`、`..._p1_v44/`、`..._p1_v45/`、`..._p1_v46/`：依次为原生OAP符号/焦面扫描、固定共用像面模型构建、三波长全场逐段追迹及OpticStudio原生布局导出；各版本及失败尝试保留。
- `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v47/`至`..._p1_v53/`：NA、足迹、倍率和ROI派生后处理的逐版修复。v53为最终校正脚本；仅读取v44–v46封存结果，不再执行光线追迹。
- `work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v44/`、`..._p1_v45/`、`..._p1_v46/`：模型构建/保存重开回执、完整三波长几何光线CSV/JSON及OpticStudio原生布局PNG/报告。
- `work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v53/`：校正派生指标、逐场NA表、失败与修正记录、结果说明和`delivery_manifest.json`；清单37项、缺项0，SHA256=`cabc014debcb303201f6fea9d0dac674951449437e73040b96cc14b91b16535b`。复现命令、解释器和输入哈希见`work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v53/REPRODUCTION.md`。
- `wiki/04_Experiments/B1_Shared_Image_Zemax_20261028.md`、`wiki/01_Projects/B1_Shared_Image_Zemax_TASK_STATE.md`：P1实际结果、复现入口、名义间隙与装配未知项及Research复核结论。几何追迹通过不等于衍射、耦合、实物装配或实验精度通过；未授权/未执行P2。

## 2026-11-02 B1 P1续行与元数据校正

- `work/02_analysis_code/b1_shared_image_zemax_20261102_p1_v54/correct_metadata.py`：只读v53派生指标、修正副本的内部版本标签，并验证除版本与校正说明外全部JSON字段相同；本机Python标准库运行成功，不启动OpticStudio。
- `work/02_analysis_code/b1_shared_image_zemax_20261102_p1_v54/REPRODUCTION.md`：记录命令、环境、输入/输出哈希及修正边界。
- `work/04_results_and_datasets/b1_shared_image_zemax_20261102_p1_v54/`：更正后`p1_derived_metrics.json` SHA256=`bbaa406e5b3c4398bb77c44bdf05086fb634d97196f45be25bad93bb43091898`；`metadata_correction_receipt.json`记录原v53输入SHA、结果SHA和逐字段一致性。v53原清单37项仍全部匹配，没有覆盖历史证据。
- Research只读复核P1反射/正向传播/共同像面/有限射线证据；当前交付支持P1限定几何结论，不支持真实装配、PSF/POP、串扰、光纤耦合或全谱资格。任务状态及细节见B1报告和状态页；P2仍未授权。

## 2026-10-28 接收端 P4 v5 与独立 P6 收敛跟进

- `work/02_analysis_code/receiver_roi_integration_20261028_p4_postfit_v1/score_p4_results.py`：P4封存结果真值评分、五ROI残差及seed差汇总；本地Python 3.12.4/NumPy1.26.4实跑，生成JSON/CSV。不是模型或拟合器。
- `work/02_analysis_code/receiver_roi_integration_20261028_p4_postfit_v1/REPRODUCTION.md`：评分脚本的输入哈希、真值隔离次序、复现命令和输出。
- `work/04_results_and_datasets/receiver_roi_integration_20261028_p4_v5/postfit_score.json`、`postfit_score.csv`：A_D47/B0/A_Yp×双seed六份已封存反演的评分和残差摘要；全部DE在60代上限未收敛。
- `work/04_results_and_datasets/receiver_roi_integration_20261028_p4_v5/`：P4 v5正式结果与完整性审计；六份完整反演输出均保留。
- `work/02_analysis_code/receiver_roi_integration_20261028_p6_v1/`、`..._p6_v2/`、`..._p6_v3/`、`..._p6_v4/`：独立P6 1000代收敛跟进代码版本。v1/v4有拟合结果；v2漏冻结源文件、v3漏必需模型/仪器输入，在拟合前失败，版本与失败证据均保留。v4 manifest SHA256=`e78a2d23f51051b72b501545b264768293cd8d0196e366f3f8625d660e204ba3`。
- `work/04_results_and_datasets/receiver_roi_integration_20261028_p6_v1/run_20261028_02/`及`..._p6_v4/run_20261028_05/`：P6六组拟合、receipt、continuation、候选、联合光谱和摘要。DE在220–252代收敛6/6；与正式P4六组分开保存。
- `work/04_results_and_datasets/receiver_roi_integration_20261028_p6_v2/run_20261028_03/README.md`、`..._p6_v3/README.md`：两次打包失败说明，均未进入科学拟合。
- `work/04_results_and_datasets/receiver_roi_integration_20261028_p6_v4/run_20261028_05/p6_convergence_integrity_summary.json`、`.csv`：六组结果及完整性汇总，有限性/5×20001/continuation与数组哈希检查通过；云端到本地144/144文件SHA匹配。
- `work/02_analysis_code/receiver_roi_integration_20261028_p6_postrun_v1/audit_convergence_runs.py`：只读核查P6拟合摘要、断点、数组形状/有限性和哈希；不运行模型。
- `wiki/04_Experiments/Receiver_ROI_Integration_20261027.md`及`wiki/01_Projects/Receiver_ROI_Integration_TASK_STATE.md`：正式P4与独立P6结果、失败尝试和资格边界。

## 2026-10-28 接收端全谱续算

- `work/02_analysis_code/receiver_roi_integration_20261028_accel_v4_postrun_audit/verify_A_Yp_block35.py`：A_Yp block_35检查点审计脚本，实跑540/540通过；报告和输入回收节点位于对应结果块目录。
- `work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_35/`：A_Yp block_35软预算中断回执、540节点、检查点与审计报告；不是完整谱。
- 同目录`block_36/`：A_Yp从540/644恢复的唯一GPU块，11:36 +08仍在运行。

## 2026-10-28 接收端全谱续算

- `work/02_analysis_code/receiver_roi_integration_20261028_accel_v4_postrun_audit/verify_A_Yp_block34.py`：block_34回收节点的SHA/身份/NPZ结构审计脚本；执行通过284/284，报告在对应v4结果块目录。
- `work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_34/`：A_Yp block_34 exit75软预算检查点、284节点、远端回执及通过的本地审计；非完整全谱。
- 同目录`block_35/`：A_Yp从284节点恢复的block_35启动记录；10:36:08 +08的远端检查为287/644、单GPU运行中，终态待核。


## 2026-10-28 接收端全谱加速

- `wiki/01_Projects/Receiver_ROI_Integration_TASK_STATE.md`检查与恢复节：每2小时同对话跟进 `automation-2` 已创建并经工具/配置回读ACTIVE；覆盖加速及原全谱/反演交付，额度不足等下一次2小时检查，不沿用已取消运维上限。原02:00/06:00仍PAUSED；首次实际触发尚待后续回执。

- `wiki/01_Projects/Receiver_ROI_Acceleration_20261028.md`：用户授权去重复计算、节点边界停旧/测新/恢复。依据冻结v4r16源码，优先共用Jones支路260→52变换批量及同波长返回场共享，旧节点显式只读导入；局部工作量分析不是已实测总加速。原科学矩阵及精度保持。

## 2026-10-27 接收端A/B设计与执行任务

- 当前规则更新：`wiki/01_Projects/TASK_RECEIVER_ROI_INTEGRATION_20261027_01.md`页首及`Receiver_ROI_Integration_TASK_STATE.md`取消原修复次数、版本编号、4块/14000秒自动停机条件；旧v4续行页明确标为已被覆盖的历史。依据本Research会话反馈及Executor当前turn中的用户直接指令“任务没完成就不要停止！修改次数不做限制！”。保留科学范围/门槛与分块单GPU保护；22:03已核Executor在v4r2准备block_05，非科学通过。

- `wiki/01_Projects/Receiver_ROI_V4_Resume_20261027.md`：用户明确继续后的一次独立v4修复授权、原预算继承和分阶段验收要求；补充GPU矩阵/变量/日志及P1成功判定的静态风险。原任务书/状态同步；尚未以授权或派发证明新计算成功。

- `wiki/06_Issues/Receiver_ROI_0600_Check_20261027.md`：06:00实际审查；v2/v3当前42/36文件及8项回收SHA核对，两个P1实现错误、v3前置清单历史绑定/回收缺口、未执行全谱反演。06:02云端空闲；未自动扩大修复范围，06:00预约已PAUSED，02:00原状态未改。不是最终科学报告。

- `wiki/06_Issues/Receiver_ROI_0200_Check_20261027.md`：02:00实际检查回执；记录Executor误回旧DE60、本任务P0与未冻结草稿、旧task_id清单不匹配、02:06云端空闲及目录不存在，区分任务交接失败与额度耗尽。02:09新turn已实际确认正确任务并恢复预检；02:00预约PAUSED，06:00保持ACTIVE。Research本轮未执行科学计算，不将续行回执当数值通过。

- 派发及预约回执保存在上述TASK_STATE末节：指定Executor已进入本任务P0；`02-00-a-b`、`06-00-a-b`两次检查为ACTIVE/一次，目标是本Research会话，不替换旧任务预约。创建/配置回读不是实际触发证明；任务书和方案派发时SHA均已记录。

- `wiki/04_Experiments/Receiver_ROI_Design_20261027.md`：单头顺序采集与宏观五支路同步的尺寸/接口、功率/空间权重问题及待验证边界；属于工程设计，不是仿真完成报告。
- `wiki/01_Projects/TASK_RECEIVER_ROI_INTEGRATION_20261027_01.md`、`wiki/01_Projects/Receiver_ROI_Integration_TASK_STATE.md`：绑定现有Executor、有界GPU执行/本地复现要求及02:00/06:00恢复检查；ILS不改、噪声与GH研究不执行。
- 本次静态依据：`work/02_analysis_code/oap_tilt_default_20261026_v3/code/receiver_port.py`、`power_contract.py`、`cloud_runtime.py`、`config.json`、`data/known.json`、`data/instrument.json`和既有v2/v3任务状态；旧源码/结果均未改。未来实际新增代码由Executor交付时逐文件写入代码功能索引，不预登记为执行通过。


- 2026-10-24组会说明 `组会汇报/notes_1028.md`：汇总EQ-99X名义有限源采样、OAP原生场到光谱生成流程，以及独立准直诊断的200/400/600nm NA95；复用既有论文式GH5示意图。补充保存源码中前向逐源模式与七参数近似反演的入射场处理差异，并注明网页结论来自本地发布源码静态检查。明确区分8769正式全谱基线与独立OAP诊断，未新增计算、网页改动或实测资格结论。原始证据见 `04_Experiments/OAP_Corrected_Fullband_Inverse_20261021.md`、`04_Experiments/OAP_Incident_Collimation_20261023.md`、`05_CodeNotes/Optical_Web_Cloud_OAP_8769_20261021.md` 和 `05_CodeNotes/Source_Weighted_Sampling_Illustration_20261021.md`。

## 2026-10-24 双持久 Agent 协作系统

- `work/06_environment/codex_dual_agent/orchestrator.py`：官方App Server调度、父节点核验、同节点双fork、结构化交接、授权/路径检查、去重和缓存恢复；L1/L2及真实只读闭环，完全无人值守桌面集成未通过。
- `work/06_environment/codex_dual_agent/rpc.py`：标准库stdio JSON-RPC、事件与脱敏日志；不自动审批，不使用shellCommand旁路。
- `work/06_environment/codex_dual_agent/config.json`、`readonly_grant_0001.json`：真实父/子身份、模型/推理等级、限额及四文件只读授权；不授权科研目录写入或云主机连接。
- `work/06_environment/codex_dual_agent/start.ps1`：UTF-8本地入口；`REPRODUCTION.md`为同目录环境、命令、恢复、验证与限制说明。
- `work/06_environment/codex_dual_agent/mock_tests.py`：30项模拟及本地安全回归测试，涵盖未知操作不重放、两轮修正上限、进程锁、拒绝自动审批及缓存终结；夹具与失败记录保留。
- `work/06_environment/codex_dual_agent/probe.py`：实际环境与官方接口探测；`protocol_0_153_4/`、`protocol_0_163_0/`为对应官方CLI生成的协议，不是手工仿造会话。
- `work/06_environment/codex_dual_agent/desktop_bind.py`：官方项目关联；`native_handoff.py`为桌面writer占用时经真实原生工具派发/回读的受支持接力，需要Codex工具会话，不是后台原生消息服务。
- `work/06_environment/codex_dual_agent/repair_usage.py`：一次性继承token累计量误计修复；`repair_role_settings.py`记录受支持设置探测被拒绝的失败；`snapshot_versions.py`保存实际使用历史源码，初版SHA精确匹配。
- `work/06_environment/codex_dual_agent/acceptance.py`：最终20项身份/隔离/模型/原父turn与科研源码/结果/模型哈希保护回读；`seal_delivery.py`生成系统代码、配置、文档及测试封存清单，不复制研究大数据。
- `work/06_environment/codex_dual_agent/runtime/`：本系统状态、真实thread/turn回执、原始回复和失败；`evidence/`：模拟结果、官方RPC日志、desktop_visibility.json、acceptance.json；`versions/`与delivery_manifest.json：本地可复现版本。以上日志含研究内容，仅本地保存，未新增Codex内部数据库操作。
- 知识入口：[实施状态](01_Projects/Agent_Collaboration/TASK_STATE.md)、[交付报告](01_Projects/Agent_Collaboration/DELIVERY_20261024.md)、[任务](01_Projects/Agent_Collaboration/TASK_0001.md)、[执行报告](01_Projects/Agent_Collaboration/REPORT_0001.md)、[独立审查](01_Projects/Agent_Collaboration/REVIEW_0001.md)。本轮不修改work/02_analysis_code，无需新增科研分析代码索引条目。

- 2026-10-21论文式有限源采样示意：`../work/02_analysis_code/source_weighted_sampling_illustration_20261021_v1/`三代码逐文件索引；同名04_results/figure_02保存PNG400dpi/SVG/manifest/小型源副本/验证。左图实际读取修正OAP 400nm JSON的GH5共25位置权重（和≈1），叠加名义100×180μm高斯；右图光场角谱箭头明确角度夸张示意，不当真实发散角/NA或Zemax结果。figure_01图例重叠保留、独立v2修版面后实际读图检查；只本地绘图，无光学重算/GPU提交/原科学文件修改。说明见[采样与角谱图](05_CodeNotes/Source_Weighted_Sampling_Illustration_20261021.md)。

- 8769 v3最终验收：同名results下`delivery_audit_02.json`核新生成cloud_50145f36ce9e4095bafb337677fa26a2（L100.123/HSQ31.2、400–402nm、5×101、11新GH节点、115.11秒/闭合2.22e−16）与自定义全部七范围反演cloud_53e5ff03e20a445ba33674f6bd6b4f6a（5×20001/74.23秒/所有候选不越界/残差闭合0），两者全部原始产物本地回收并核SHA；`audit_name_collision_02`保留审计命名变量失败，独立delivery_audit_v2.py修复后仅读原数组。ui_proof_01/ui_proof_defaults_02.jpg保存真实网页，默认范围恢复；`handoff_01/manifest.json`封存代码与文档。新生成验收是窄带，不冒称新样品完整全带已重算；科学场/有限源未收敛仍false，完整报告见[8769说明](05_CodeNotes/Optical_Web_Cloud_OAP_8769_20261021.md)。

- 同轮最终独立v3：`../work/02_analysis_code/optical_spectrum_web_cloud_oap_20261021_v3/`与同名04_results目录，原科学源/输入不变，明确修复粗扫零倾角在不含0°范围时越界；v2等待/运行任务原样终态后切换自身服务。v3核对cloud_4492b10dcf7f4bf28747389c6ab26f58通过并完整回收；真实网页七参数全部改范围→cloud_53e5ff03e20a445ba33674f6bd6b4f6a GPU74.23秒完成，delivery_audit_01核全部初值/501端点/DE/局部7候选均在用户范围、完整5×20001与残差闭合0。当前8769服务为v3；新生成测试与最终审计另见报告终态补记，不把工程/近似结果当实测精度。

- 2026-10-21 8769修正OAP云GPU迁移与可编辑七参数范围：`../work/02_analysis_code/optical_spectrum_web_cloud_oap_20261021_v1/`保留部署前GPU忙拒绝/无远端目录失败；独立`..._v2/`为当前服务，36文件冻结上传，原生93场输入仅按SHA引用。`../work/04_results_and_datasets/optical_spectrum_web_cloud_oap_20261021_v2/qualification_collection_01/`完整回收核对任务cloud_aa29ce31b1d04290b58ab94844374bb0，GPU63.54秒、CPU/GPU2.07e−13、既有节点全谱GPU重建2.30e−13；不是新样品全谱重算或科学收敛资格。新任务请求/实际上下限/初始化/候选/NPZ/逐次SSH回执本地保存；旧启动文件单独备份在launcher_backup，旧科学源保留。说明见[网页内核与范围说明](05_CodeNotes/Optical_Web_Cloud_OAP_8769_20261021.md)。

- 2026-10-21独立NA06:15未执行只读排查：[问题记录](06_Issues/NA_0615_Scheduled_Start_Not_Verified_20261021.md)。原创建callId日志确认为北京时间01:41:44成功；当前SQLite codex-dev.db的automations/automation_runs按06-15-na过滤均0行，目录不存在、当前线程无执行turn/项目无对应产物。原因未定位，不归因用户关机/网络或COUNT规则，不以view卡片渲染成功当存在/运行证明；未修改数据库/应用/科学源或创建新GPU任务。

- 2026-10-21 10:16原阶段2实际结果：`../work/04_results_and_datasets/system_realism_stage2_cloud_20261020_v1/collection_20261020172611_20261021T021312Z/`完整46,330,210 B归档SHA f1d8aceac9fdc1e1efa046e6e1182c0726466f45f3aec7735d12262dd765a023，原两数组读回通过122组5232cache；unpacked/physical_summary/actual_sample_reference_ratio.csv共610行并实际读回，summary.json含两组200nm/f203.2/D1的9阶收敛通过/实际功率比和相对点源差。新后处理summarize_collection.py已本地保存/执行，不执行物理模型；目录7静态测试及34源hash保留。本块预算正常退出、GPU空闲，9阶剩28组，不冒称全谱/实验精度；独立NA模块未找到可核验执行产物，不混入另一OAP06:15分支结果。

- 2026-10-21 OAP“透过去”诊断：`../work/02_analysis_code/zemax_native_layout_20261021_v1/diagnose_reflection.py`、`diagnose_reflection_v2.py`、`audit_physical_propagation.py`及同名results/reflection_diagnostic_01、02。原输入SHA474342c7…7034与观察副本均未改；原生逐面2×49射线/MIRROR奇偶/全局向量/原生光程证实镜后虚传播，主光线真实有向距离−50mm，反射定律误差≤7.351e-16。撤回原图作为真实光路验证及“仅箭头歧义”解释；原全谱/反演仅保留原模型数值身份，不支持真实光路。尚未修模/重算，详见[问题记录](06_Issues/OAP_Virtual_Propagation_Diagnosis_20261021.md)。

- 2026-10-21实际Zemax源→OAP原生可视化：`../work/02_analysis_code/zemax_native_layout_20261021_v1/`5代码与同名04_results目录；原native_initial_01/400.000000nm_x/nominal.zmx SHA474342c7…7034逐字节保留，03保存原1mm入瞳显示副本、另行22.86mm观察副本、4张原生3D PNG及两组49原生射线，delivery_audit实际通过17面光学定义/实体孔径与SHA、图/射线读回。01二维布局拒绝/02自动参考面半口径guard失败均保留，独立v3修复，不外部建网格/不拟合。有效点源几何不等于真实EQ99X内部/完整有限源ensemble/原功率/实验精度，详见[原生模型说明](05_CodeNotes/Zemax_Native_OAP_Visualization_20261021.md)。

- 2026-10-21照明NA—中心入射倾角只读实现核查：[独立评估](04_Experiments/NA_Central_Incidence_Assessment_20261021.md)。实际源为stage2_modes_run_v1/config.json+mode_run.py、stage2_modes_v1/mode_tables.py、open_optics_tilt_relay_20261002/spatial.py、stage2_ports_v1/receiver_port.py+power_contract.py、stage2_incident_v1/incident_port.py、commercial_spectrum_inverse_20261021_v1/inverse_backend_v2.py+run_inverse_v2.py；用户粘贴附件已完整读。发现当前含多方向/非零chief/矢量s-p/多返回/ROI接收共同作用，但.0125为接收NA，chief固定.1°，没有独立NA×中心角扫描/匹配反演误差矩阵；zero_tilt不等法向入射且A/zero膜厚腔长不同。仅分析/建议，不启动新科学或修改源/配置，不以静态实现当精度验证。

- 2026-10-21 01:27用户明确启动原阶段2GPU：同名cloud代码新增resume_cloud_v3.py/resume_guard_v3.sh/test_resume_v3.py/collect_resume_v3.py四独立运维文件；原科学/旧运维不改。`../work/04_results_and_datasets/system_realism_stage2_cloud_20261020_v1/resume_003_manifest.json`14308项源码/输入/旧缓存/环境hash，前驱117组4666cache验收；cloud_run_003.receipt.json实际run20261020172611、01:26:52 GPU100%/PID7752、小CPU/GPU max3.1864e-13通过。static_tests_20261020T172622Z含33文件hash，4新安全+7原静态测试通过。单GPU/3560s硬限、01:22至02:22等待锚点，无定时/自动后续块；collector仅AST待终态执行，不当全谱/真实OAP/实验精度。

- 2026-10-21商用 GH5 工程参考谱首次七参数近似盲反演：`../work/02_analysis_code/commercial_spectrum_inverse_20261021_v1/`（15文件逐项索引）与同名04_results目录；`collection_20261021_012001/output/run01/` 保存完整manifest/qualification/初值/DE/8局部候选/summary/联合谱，`readback_01/` 完整数组/CSV精确读回及图。单4090退出0、模型总115秒，L差−0.00993962nm、膜厚max差0.0337584nm、RMSE1.64403e-4/max残差7.85513e-4；严格仪器及CPU/GPU/Jacobian闭合通过，原源积分收敛仍false，非实机精度或唯一性。全部代码/输入/冻结源/环境freeze/hash/原始SSH回执/失败版本保留，详见[实验报告](04_Experiments/Commercial_Spectrum_Inverse_20261021.md)。

- 2026-10-21 01:12原阶段2进度实查/终态读回：`../work/04_results_and_datasets/system_realism_stage2_cloud_20261020_v1/collection_20261020144402_20261020T171047Z/`，41,357,953 B/SHA256 9d24e024d2dce10956eafdd86276620cce983cd5e05dd5f96d0697d066f20acb；unpacked/migration_readback.json、mode_readback.json实际通过117/150、4666cache。run/guard退出0、3100s正常预算结束；GPU实查空闲，无新提交。7阶27/30、9阶0/30，新增5组7对5阶max≤3.972e-6过2e-5，不当最终模式收敛；旧112组CSV未冒充117组导出。

- 2026-10-20 22:46原阶段2终态验收与续算：`../work/04_results_and_datasets/system_realism_stage2_cloud_20261020_v1/collection_20261020124417_20261020T143827Z/`归档35,771,705 B/SHA fbed671534f2666aaef7e659272da4b3b016109a0f3470ea002e0add8aafdf77；原读回112组4098cache，unpacked/physical_results有560行真实功率比CSV。`resume_002_manifest.json`核12,590项、`cloud_run_002.receipt.json`实际云run20261020144402（无Slurm），22:45:45GPU95%/4106远端cache尚非全本地验收。新增resume_cloud_v2.py/resume_guard_v2.sh/test_resume_v2.py/collect_resume_v2.py四文件逐项索引；原25文件不改，原模型complex128/阈值/3100s软预算不变，共享锁与3560s硬上限，无定时或自动续块；原新运行CPU/GPU及全尺寸闭合已过，终态全数组读回尚待。

- 2026-10-20 21:20原阶段2只读耗时估计：同名cloud代码estimate_remaining.py与results/readonly_eta_20261020T132030929944Z、eta_20261020T132032Z.json，精确原模式key元数据9660总/3915已有/5745剩余，当前新385模式/2111.4s，5.484s/个→8.752纯GPU小时；当前块约989s。q9未实测，±25%仅规划范围，不包含其他任务/排队/额外收敛，未提交或改配置。

- 2026-10-20 20:55原阶段2云端新增组实际交付：同名cloud results/checkpoint_20261020T125411Z/unpacked/由32,067,695B只读闭合组档案安全解包，原audit/analyze通过107/150、3612闭合组依赖cache、Gram重建1.053e-15、535行实际物理CSV/JSON/图。新A/f152.4/D1/600/q7中心比0.2942593271690406，7对5阶max5.74266e-6过2e-5，9阶未完成；非终态/全谱/OAP/实验精度。原云运行仍在下一zero组，远端全部cache计数与闭合组回收集合不同，不当丢失或全部已验收。

## 2026-10-20 20:46 原阶段2新云数值实际启动

- `../work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/`24完整本地文件：用户许可精确数据盘初始化、原10863种子/4路径与云ID归一AST、独立原Python/23科学库/私有CUDA12.0、真实小CPU/GPU与原尺寸控制、原150组单GPUnohup接续、固定1h前台等待、终态和闭合组collector。全部逐文件见[分析索引](05_CodeNotes/Analysis_Code_Function_Index.md)，[实际复现](05_CodeNotes/Stage2_Cloud_Reproduction_20261020.md)。
- 同名results/cloud_manifest.json、transfer_manifest.json、derived_sources、environment_artifacts官方元数据/SHA、static_tests_20261020T124900Z（7纯本地门禁）、cloud_run_001.receipt.json（20261020124417/父16771/非Slurm）实际保存。独立盘初始化经用户许可，仅vdb，不动系统盘。
- foreground_status_20261020T124549888068Z实际新GPU控制：小CPU方程paths3.1873e-13/Gram2.0323e-13；200先导6.3191e-16、400/600原尺寸max3.6529e-15，全≤1e-9。原106组/3530cache接续，新progress为本云ID；新整组以数组读回为准，非9阶/全谱/真实OAP/实机精度。等待固定北京时间21:32:04止，不重连重置，不取消/重启/自动化。
- 环境引导来源为micromamba官方安装说明 https://github.com/mamba-org/mamba/blob/main/docs/source/installation/micromamba-installation.rst ，实际2.9.0档案核官方Conda-forge SHA；五CUDA12.0轮核官方PyPI SHA，原科学库未升级。全部版本/URL/hash在environment_artifacts保留。

## 2026-10-20 商用全谱转直连云主机 v5

- 21:58本轮终态：`../work/04_results_and_datasets/commercial_optical_train_cloud_20261020_v5/fullband_20261020_2158_utf8_collection/`包含GH3/GH5全谱NPZ、CSV、原始功率/节点Gram/设备/环境/完整日志，退出0；同级`fullband_20261020_2158_utf8_readback.json`全数组/CSV通过、GH5独立holdout8.614e-6＜2e-5，但GH3→5全带4.629e-4、5→7三锚点3.738e-5至8.949e-5，有限源收敛false，非实验精度。`fullband_figure_01/`为保存数组后处理图，未CPU物理重算。
- `smoke_20261020_2048_collection/`及`smoke_20261020_2048_readback.json`：实际4090单点CPU/GPU1.871e-14，完整数组门禁通过；原全谱ASCII异常在`fullband_20261020_2048_failure_v2/`。新本地`run_utf8_v1.sh/resume_utf8.py/reconcile_qualification.py`保留独立UTF8启动与CRLF/LF资格序列化核查，原科学/输入不变；`plot_fullband.py/audit_handoff.py`逐文件索引同步。[本轮完整结果及边界](05_CodeNotes/Commercial_Fullband_Cloud_Reproduction_20261020.md)。

- 当前真实回执`../work/04_results_and_datasets/commercial_optical_train_cloud_20261020_v5/workflow_20261020_2048_confirmed.json`：会话commercial-20261020_2048存活、WAITING_FOR_EXISTING_GPU pid16771，保留已有GPU仿真；新任务GPU尚未开算。工作流SHA2dbaf99d…、完整环境freeze599454de…，单点完整数组门禁通过才自动全谱。新增7个队列/顺序控制文件及本地inventory均逐文件登记；无循环重提/自动化后台检查器。等待/组合GPU各1h，完整源/输入/失败/日志保留。

- [本地完整入口](../work/02_analysis_code/commercial_optical_train_cloud_20261020_v5/)与[实际证据](../work/04_results_and_datasets/commercial_optical_train_cloud_20261020_v5/)：189节点/93元数据完整读回通过、数学AST等价、503MB/517成员离线包读回；新云初始化保护拒绝重复格式化，随后实核已挂载新盘UUID f6a39a1f-2c71-43c1-af42-23c865183f5d/19GB可用。实际GPU资格与全谱须新回执验证，不借用旧5090结论。[复现](05_CodeNotes/Commercial_Fullband_Cloud_Reproduction_20261020.md)、[逐文件索引](05_CodeNotes/Analysis_Code_Function_Index.md)。
- `../work/06_environment/04_Environment_Config/rented_gpu_host_20261020_v1/`：probe.py/probe_existing_keys.py/disk_environment.py/old_job_readonly.py/prepare_disk.py/prepare_disk.sh/ssh_config；原111云公钥/磁盘探针、授权旧20GB盘初始化与fstab备份、旧1718321只读控制器证据。属于历史运维配置，当前入口改用用户的GPU-cloud4090别名；原盘UUID与新盘区分，不重复格式化，不存秘密。原111云20GB初始化成功；不能把它冒称当前36云盘。

- 2026-10-20 20:22新别名GPU-cloud4090→36.103.199.179启动前置：同名cloud代码新增probe_alias_v3.py/cloud_ops.py/inspect_cloud_storage.py（逐文件已索引）。fresh_cloud_inventory_20261020T122008361779Z真实4090/23028MiB/驱动525.105.17、无GPU进程；新实例vdb未见fs/挂载，不能沿用旧111机数据盘。后3次storage_runtime_readonly_* SSH255/端口timeout，未上传/安装/格式化/启动；用户开机/公网IP/SSH可用性待核。原106组/3530cache不变，非新科学失败。[实际复现](05_CodeNotes/Stage2_Cloud_Reproduction_20261020.md)。

- 2026-10-20 17:14云SSH认证已解决：用户给定密钥路径/IdentitiesOnly由 `../work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/probe_with_shared_key.py` 保存实际入口，原失败保留；同名results/probe_20261020T091421Z实查SSH0、RTX4090/24GB空闲、独立20GB vdb数据盘、Python3.10.12。非新GPU科学闭合，未上传或启动，停机/释放持久与计费规则另向用户确认。

## 2026-10-20 原阶段2转直连云GPU：认证前置失败

- `../work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/probe.py`、`probe_host.sh`：固定新云目标、公钥专用/严格已知主机只读探针与原始流记录；逐文件状态见[分析索引](05_CodeNotes/Analysis_Code_Function_Index.md)。
- 同名results/`probe_20261020T090718Z/`：实际SSH255/公钥拒绝；远端脚本未执行，无上传/安装/GPU任务。新技能唯一ubuntu@111.14.140.117覆盖旧集群，未连接旧账号。旧106组/3530cache保留，云GPU闭合未执行；[实际失败与复现](05_CodeNotes/Stage2_Cloud_Reproduction_20261020.md)。

## 2026-10-20 原阶段2实际106组与scxm685接续

- 最终当前记录：`../work/04_results_and_datasets/system_realism_stage2_scxm685_migration_20261020_v1/attempt_outcome_20261020_v1.json`（26源hash/环境/原106组/控制器前置/无新回执）。当前实际GPU入口为node_prepare_v6.py、remote_batch_node_v6.sbatch、run_node_v6.py；原v3等为保留历史。压缩包5文件hash/静态检查通过；10864文件/路径AST及GPU闭合将于计算节点执行，本轮未运行。16:50/53/55控制器连续DOWN，队列/资源查询124，不真实提交、不回退，等待原起点不重置；需平台恢复调度。v4/v5部分部署/被替代助手与全部失败保留，逐文件索引/实际复现同步。

- 同名迁移目录新增`node_environment_v3.py`/`build_node_environment_v3.sh`/`remote_batch_node_v3.sbatch`/`run_node_v3.py`/`test_node_v3.py`，当前共18本地文件（含保留失败入口）。两个共享盘Python创建均超时保留；独立临时盘原3.11.17/23科学库安装、pip check/import与环境打包实际通过，环境归档SHA256514103fbdf66525797e254af015808dd8a4496a6c4748b87ba4ba435921f8d70。新实际batch为node_v3，不再用旧固定prefix入口；8本地门禁通过，真实GPU科学资格以新回执/控制/完整数组为准。

- `../work/02_analysis_code/system_realism_stage2_scxm685_migration_20261020_v1/offline_python.py`、`recover_environment_v2.py`：原600秒conda SIGTERM未退出、本地680秒UNKNOWN后仅核实停止本项目安装器，原失败/缓存保留；26个旧Python精确官方包/SHA实际下载核验/46MB归档，独立离线创建/原23科学轮安装，不改物理源码。新增两文件使本地接续文件共13，安装/GPU资格以实际后续日志为准。

- `../work/04_results_and_datasets/system_realism_stage2_account_migration_20261020_v1/collection_277286_20261020_155819_352787/unpacked/`：277286成功终态完整30,728,136B包，migration_readback/mode_readback实际通过；3530精确cache、106/150组及physical_results/actual_sample_reference_ratio.csv的530行真实物理值。16组7对5阶最大7.090793004205231e-6，9阶未完成，不称最终模式收敛。
- `../work/02_analysis_code/system_realism_stage2_scxm685_migration_20261020_v1/`：11新本地文件/配置/入口；精确新账号资源/配额探针、旧账号只读完整回收、三路径AST等同迁移/离线环境、15本地门禁、持久回执及一小时等待。对应同名results保存全部原始流/包/输入/hash/环境/失败；[逐文件索引](05_CodeNotes/Analysis_Code_Function_Index.md)、[实际复现](05_CodeNotes/Stage2_Scxm685_Reproduction_20261020.md)。用户已明确批准gpu_5090覆盖技能错误gpu名；不冒认新GPU运行/通过。

## 2026-10-20 商用全谱再次提交：新scxm685实际资源

- 同名v4结果的`batch_submission_001.json`：真实全谱首块1718321，旧1718308终态/完整数组与189输入/hash/环境/队列空/精确干跑通过后串行提交；1GPU8CPU1h、软预算3180s、FINALIZE=0，非全谱已完成。原解包自然完成后才核完整hash，未重叠恢复；首次状态SSH255为UNKNOWN未重提，随后成功核实16:27:19提交、PENDING Priority、Start未知。delivery_audit实际通过32文件AST/索引/冻结及附加hash并记录正式回执。
- `../work/02_analysis_code/commercial_optical_train_fullband_20261020_v4_scxm685/`：独立本地32文件，含8份逐字科学/配置保存副本、资源/完整NPZ读回、打包审计、独立快盘环境、唯一提交/回收及正式首块输入/提交；6+6+7项纯本地门禁实际通过（网络0/真实job0）。逐文件见[分析索引](05_CodeNotes/Analysis_Code_Function_Index.md)，[复现](05_CodeNotes/Commercial_Fullband_Scxm685_Reproduction_20261020.md)。未修改v2/v3科学代码/参数/门槛或热改运行代码。
- 同名`../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v4_scxm685/`：身份/300GB个人区/四实际分区公共通过及HP拒绝、SSH255 UNKNOWN、原600s安装超时、初稿/最终包/hash均保留；独立fastenv实际完成安装/搬移导入、41文件/44成员hash通过。真实smoke_submission.json作业1718308已终态回收且smoke_readback通过（排队3s/运行104s），非全谱资格。93λ输入189文件/1.512GB上传返回0、远端tarhash通过；原解包仍活跃时不重叠，完整hash/首块实际回执另验。[工程页](04_Experiments/Commercial_Engineering_Fullband_20261020.md)。
- `../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v3_scvk030/smoke_job_277248/`：旧277248 COMPLETED0:0完整NPZ/设备/日志，排队2350秒/运行142秒；v4的previous_smoke_readback及verifier_control_277248核完整数组/功率/原门槛通过，400nm/GH3比值差1.86517e-14，不代表完整全谱/新环境资格或实验精度。

## 2026-10-20 原阶段2等待上限1小时

- `../work/02_analysis_code/system_realism_stage2_account_migration_20261020_v1/foreground_wait_1h.py`、`test_wait_1h.py`、`retire_waiter_12h.ps1`：版本化本地等待、15项纯本地mock门禁和精确单进程替换。原UTC起点保留，3600秒到时停止本地等待、不重启/重复提交或取消GPU；不改科学配置/冻结包。逐文件见[分析索引](05_CodeNotes/Analysis_Code_Function_Index.md)。
- 同名`../work/04_results_and_datasets/system_realism_stage2_account_migration_20261020_v1/waiter_1h_replacement_20261020.json`、`foreground_wait_1h_*/`、`wait_policy_tests_20261020_v1/`：原起点/截止/命令、实际队列只读证据、测试环境/hash/计数，旧12h源码与记录保留。[实际复现](05_CodeNotes/Stage2_New_Account_Reproduction_20261020.md)。不是新GPU物理验算结果。

- 2026-10-20 14:04新账号迁移完成、原模式串行等候：environment实际安装23科学依赖、pip check和导入通过；原95组/2519cache及7815文件hash不变，新GPU数值尚未执行。原续提因同账号已有277248/commercial-v3-smoke/PENDING(Priority)在sbatch前停止、无本轮新回执；该任务属于另一商用光路研究，不取消/改优先级。deferred_foreground.py实际本地前台等候队列空后再原守卫接续，无定时器、最多12小时；源码/原始其他job状态/本轮失败/机器状态migration_ready_and_deferred.json、复现及逐文件索引同步。

- 2026-10-20 14:01原阶段2新环境实际就绪：迁移包7815文件hash通过；23固定科学库离线安装、pip check及导入实际通过，Python3.11.17，额外setuptools80.9.0恢复旧prysm需要的pkg_resources，不改科学源。全部网络超时/旧SFTP-SSH失败/CRLF清单失败/遗留导入失败与独立修复版本保留；390,932,480B离线归档及官方SHA元数据在同名results/offline_environment_v2/v3/v4、offline_environment_finish_v5与legacy_import_finish_v6。11本地门禁通过，start_foreground_v2已实际前台启动，实时旧终态/无副本守卫未豁免，无定时任务；尚未取得新GPU通过证据前不称已计算/资格通过。逐文件索引及[本地复现](05_CodeNotes/Stage2_New_Account_Reproduction_20261020.md)同步。

- 2026-10-20 13:57实际新账号提交：`../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v3_scvk030/smoke_submission.json`为真实277248，gpu/n50r5、1GPU/8CPU/1h；13:57:08实查PENDING Priority、无Start。environment_02_install.json退出0、固定八依赖/pip check/导入/环境hash通过；不是GPU数值资格或完整全谱。原在线环境最终返回尚未知，日志保留，不使用该环境运行新作业。默认政策及本地源码索引已同步。

- 2026-10-20 用户最新决定“以后都使用新账号gpu”：根AGENTS与GPU技能/模板/helper已更新为Paratera-scvk030、scvk030@NC-N50R5、gpu/n50r5、1GPU/8CPU/1h，无旧账号自动回退。`../work/04_results_and_datasets/commercial_fullband_remote_resume_20261020_v1/policy_before_new_default.zip`与`policy_after_new_default.zip`分别保存8/9个公开文件和hash；8项纯mock策略测试、技能格式/新配置验证实际通过，非真实GPU资格。
- `../work/02_analysis_code/commercial_optical_train_fullband_20261020_v3_scvk030/`19个本地源码/配置/入口；v2科学6文件逐字保存、runtime仅snapshot路径AST变化，本地早前77源码ZIP恢复7依赖，旧网络失败保留。新账号实际29文件部署hash通过；初始包仅400nm/GH3对照，93λ全谱场仍本地，未重算光场。新增离线8wheel/hash与独立环境入口避免覆盖在线安装。实际ready/新job/科学状态分别看同名results的environment_02_install、smoke_submission、回收数组；不把test-only标识/2128年异常远期估计当真实作业或可靠ETA。详见[工程页](04_Experiments/Commercial_Engineering_Fullband_20261020.md)。

- 2026-10-20用户授权新账号续算原阶段2：`../work/02_analysis_code/system_realism_stage2_account_migration_20261020_v1/`9本地入口/辅助已保存，逐文件功能索引同步；同名results记录原95组/2519cache及7815白名单文件/24,212,854B完整包，SHA256 71e5c089082b6a513e2bc8c666e9e1198b455eb73349e030b433a32ac024330f。6本地门禁通过，三个账号路径派生源AST等同，原源码/配置/缓存键不改；上传及全部远端hash通过，Python3.11.17/pip可用，环境核心依赖安装仍在进行，尚无新GPU数值资格/真实job。第一WinError206打包失败及部分payload保留，独立build_v2修复；[完整复现与边界](05_CodeNotes/Stage2_New_Account_Reproduction_20261020.md)。不混同另一商用全谱研究，不新建定时任务。

- 2026-10-20 13:31商用全谱恢复核对：`../work/02_analysis_code/commercial_fullband_remote_resume_20261020_v1/`4个本地标准库/SSH只读辅助与同名results保存全部命令/stdout/stderr；原scxl838仍MaxSubmit=0、四候选test-only拒绝、旧15文件部署hash一致；新scvk030@NC-N50R5可登录/MaxSubmit16但仅gpu分区、0可调度卡，run目录显示300GB。不是原四分区权限已恢复，不自动迁移/新提交；[工程参考页](04_Experiments/Commercial_Engineering_Fullband_20261020.md)记录用户资源路线选择待确认。新quota命令不存在、/vast不存在、初始网络超时均保留，不冒充已完成新账户环境/科学验证。

- 2026-10-20 13:18新账号当前资格通过：同一别名ln07/scvk030，mgt05 UP、用户队列空、n50r5关联MaxSubmitJobs=16；实际gpu分区单GPU/8CPU/1h test-only退出0，无真实job。原四5090/4090分区在新集群无效；1g干跑用户组拒绝，底层空闲节点不可当作授权资源。平台1卡空闲与邻近授权节点全忙快照不同，不保证即时启动；277223干跑编号/2103日期不当真实job或ETA。两新增环境脚本及两轮原始命令/日志/hash见`../work/04_results_and_datasets/remote_account_switch_20261020_v2/probe_20261020_131726_971431/`、`probe_20261020_131753_281297/`及readiness_20261020_1318.json；[复现](05_CodeNotes/Paratera_Scvk030_Switch_20261020.md)已更正此前故障为历史。无科学/运行环境验证、无数据迁移；环境脚本不纳入分析代码索引。

- 2026-10-20 11:57节点核对：用户手工会话报告ln08；本轮新`paratera_scvk030_20261020_v2/route_probe.py`两次exec及一次交互TTY实际均ln07/scvk030，Munge错误仅本轮ln07实测，不扩张ln08/集群全局。原始三连接输出/完整命令/环境/hash在`../work/04_results_and_datasets/remote_account_switch_20261020_v2/routing_20261020_115620_469924/`；网关分流机制未确认，无远端写入或提交。环境脚本不纳入分析代码索引，知识入口[连接验证](05_CodeNotes/Paratera_Scvk030_Switch_20261020.md)同步更正固定节点口径。

- 2026-10-20 11:51–11:53新账号实际核查：用户确认的`Paratera-scvk030`与独立密钥已公钥登录成功，实际ln07/scvk030；`../work/06_environment/04_Environment_Config/paratera_scvk030_20261020_v2/`保存probe.py及三只读/干跑shell脚本，原始证据在`../work/04_results_and_datasets/remote_account_switch_20261020_v2/`，account_readiness.json明确认证成功但调度UNKNOWN。补载profile/原生Slurm复核及四有界test-only均报缺少Munge socket/Protocol authentication error；非余额或分区权限结论，无真实job/远端写入/环境安装。旧科学manifest2b7dca79e84dae407dc03944410471ab036f7a5acbaa591aef7ba4219314bad6保持，旧95组与缓存不改；旧依赖从新账号不可读。实际复现/失败边界见[新账号连接验证](05_CodeNotes/Paratera_Scvk030_Switch_20261020.md)，环境脚本不纳入分析代码索引。11:05旧密钥候选失败是历史，不再代表当前SSH认证状态。

- 2026-10-20 11:05新远端账号候选：用户指定`scvk030@NC-N50R5`，独立环境配置`../work/06_environment/04_Environment_Config/paratera_scvk030_20261020_v1/ssh_config`与只读probe.py已保存；沿用旧中卫网关仅作候选，待用户提供新平台完整SSH入口。实际OpenSSH配置解析通过，但原公钥BatchMode登录返回255/Permission denied (password,publickey)，尚未登录/上传/迁移或提交，不称已切换。证据`../work/04_results_and_datasets/remote_account_switch_20261020_v1/probe_20261020_110532_142647/`包含公开解析字段、原始stderr、命令/环境/源码和配置hash；旧全局SSH配置hash210f67eedc4552f68b6da0c0411b7fea921b7709f8417abfb4ffac6381104eba保持不变，原科学manifest2b7dca79e84dae407dc03944410471ab036f7a5acbaa591aef7ba4219314bad6不变。环境文件依目录规则不纳入分析代码索引。不得保存密码/私钥内容，需交互本机认证或平台授权公钥后再核新集群分区/路径/环境/缓存兼容。

## 2026-10-20 新商用工程参考：不再等待真实参数

09:47实际完成：同名results的 `preparation_audit_01/preparation_audit.json`通过93λ/186偏振、186原生RF hash、全部2×2×512×512 complex128有限性/权重/实际API中心几何及仪器轴检查；`source_freeze_01/`77文件ZIP逐字节读回通过。全谱/GPU闭合/有限源收敛仍false；`execution_observations.json`保存退出0后FRU诊断观察，不当CUDA根因或完整原始控制台日志。

- `../work/02_analysis_code/commercial_optical_train_fullband_20261020_v2/`：29个本地源码/配置/入口，逐文件登记[索引](05_CodeNotes/Analysis_Code_Function_Index.md)；实际中心双偏振POP、有限源近似/Jones表、原始功率、单点CPU参考、GPU/ILS草案与非提交账户诊断。不混同旧阶段2数据。
- `../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v2/native_initial_01/`与`packed_initial_01/`：93λ/186偏振原生计划，ZBF/ZMX/CFG、RF复场/模式表/hash；完成以series/fields及preparation_audit_01为准，非连续五ROI光谱。
- 同目录`cpu_smoke_01/`与`instrument_01/`：400nm/GH3 CPU约140.60秒、五ROI原始功率比，原源/QE/完整ILS与200147内部点。GPU闭合和全谱留出/GH/空间未执行。
- `smoke_deployment.*`实际上传冻结包，未真实提交；`account_file_test_*.stderr`、`account_snapshot_*`实际确认公共AssocMaxSubmitJobLimit/MaxSubmit=0、HP账户无效及队列空。不推断欠费/不改账户/不称排队。
- [工程参考输入、边界与复现](04_Experiments/Commercial_Engineering_Fullband_20261020.md)：用户批准后不再等待真实参数；普通铝镜/透明C79/高斯源/平移不变离轴衍射/理想接收端是近似，非整机验证。没有静默CPU生产回退。

- 2026-10-20 09:20恢复验算实际完成：`../work/04_results_and_datasets/system_realism_stage2_modes_run_20261019_v1/unpacked_20261020_091822_447384/mode_readback.json`为95组/2519精确cache原程序核验通过；同目录physical_results/actual_sample_reference_ratio.csv含475行真实物理值。五组7对5阶最大差4.08042906696604e-6，9阶尚未，非全谱/实机资格。续块失败证据`mode_ops_v1/chunk005_attempt001.json`=PRECHECK_FAILED；`modes_run_v1/association_submit_limit_20261020_*`原始stdout与命令确认MaxSubmitJobs=0(0)，当前队列为空，不推断欠费等上游原因，无新科学job。恢复代码/8新+10原测试/前台失败已保存，须管理员恢复账户提交上限。

- 2026-10-20 09:18阶段2旧模式验算恢复：`../work/02_analysis_code/system_realism_stage2_recovery_20261020_v1/`三本地代码，8新运维+10原门禁通过，仅压缩/长时限回收运维修复，不改原7科学文件/积分与2e-5和1e-9门槛。完整包`modes_run_v1/full_archive_1716673_20261020_091641_941877.tar.gz`21533850字节，SHA256 95cbaffa81ce434993a185c03bd25e04e88eb9eeba02b3abcbf7f7626db602c0；远端确认95/150、COMPLETED0:0、无活跃job，正在本地原程序验算。命令/源码hash/归档/失败/前台记录在对应results，逐文件索引同步；不把旧理想端口数据当新商用实际光路全谱资格。

## 2026-10-20 新商用照明光路实际连接与功率修复

- `../work/02_analysis_code/commercial_optical_train_fullband_20261020_v1/`：26个本地文件，实际ZOS新几何/材料/单次光阑/真实平板折射、RF复场旋转、独立C79腔和五ROI控制；逐文件输入输出/版本/验证见[索引](05_CodeNotes/Analysis_Code_Function_Index.md)。未改旧CPU/GPU/网页，无远程提交。
- `../work/05_reference_materials/commercial_optical_train_20261020_v1/collection_01/catalog_sources.json`：官方OAP/窗口/EQ99X/POP HTML、安装CORNING目录实际C79-80记录和哈希；不是工厂DUV镀膜复参数。早期代码PARTS的OAP URL误写已在审计说明，实际归档/使用链接正确。
- `../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v1/ray_audit_02/`：199/200/400/600/601nm实际ZMX、光线、全局RF坐标、固定400nm一次性机械装调。ray_audit_01的F_SILICA 200nm范围失败保留。
- 同结果目录`split_single_stop_04/05`：实际OAP/玻璃POP、配置、原始ZBF和正确单次孔径输入；`cavity_single_stop_04/05/06`为三波长x模式基线、上游扩大窗、RF加密。不是全谱或EQ99X ensemble。
- `audit_03/delivery_audit.json`与`nominal_RF_fields.png`：实际24个NPZ读回，RF加密最大2.37214e-6、上游扩大窗1.07359e-6，低于原2e-5；严格同网格重复截边差7.05881e-5不能放行，旧7.06018e-5混合网格变化不作纯归因。`reproduction_01/`完整新API导出→腔组合实跑，另6份NPZ有限，三点x数组全等/比值差0；`source_freeze_05`保存45个实际小型源码/模型副本/hash。全谱/模式/实际DUV/理想接收端未放行。详见[实际结果与复现](04_Experiments/Commercial_Optical_Train_20261020.md)。

## 2026-10-20 外部复场文件→8769实际光谱核

- `../work/02_analysis_code/external_beam_spectrum_bridge_20261020_v1/`：17个本地配置/源码/入口。严格RF文件格式、明确ZBF→RF控制耦合、逐波长Zemax导出、原web核/固定五ROI/原始功率/严格ILS、本地直接文件入口、测试、幅值/相位复核和完整复现；逐文件状态及依赖见[索引](05_CodeNotes/Analysis_Code_Function_Index.md)。旧模型/网页/远程作业不改。
- `../work/04_results_and_datasets/external_beam_spectrum_bridge_20261020_v1/native_series_01/`及`reproduction_02/native/`：两轮15个实际ZBF、逐λ模型/配置、来源及hash，不用三波长插值编造全谱场。原生I.0/高斯点模式是合成控制非EQ99X实测源。
- 同名results下`local_run_02/rf_fields`、`field_bundle_manifest.json`是真正可读的RF复场输入；`multi_roi_external.npz/result.json/spectrum.csv/external_beam_spectrum.png`是实际输出。五ROI/400–402nm/101点，6独立谱留出7.241929278478665e-12<2e-5；N256/单模式不等于生产资格。
- `file_replay_01/`和`audit_02/delivery_audit.json`实际审计通过；独立文件重算谱最大差0、严格仪器读回差0、幅值1/2使原始功率严格1/4、只改相位改变比值2.3899413885913878e-4。`reproduction_01`复用原始ZBF与`reproduction_02`全新Zemax导出的自动入口均实际完成，逐进程stdout/stderr及最后九项audit pass=true保留。
- `local_run_01`旧guard拒绝、`audit_01`UTF8/GBK前置失败保留；只在新独立版本固定已审查web hash并检查9项科学/helper AST对冻结snapshot相同，不关闭/热改原GPU guard。当前8769本轮只读连接拒绝，未声称网页在线通过。
- [外部光场输入合同、真实结果与复现](04_Experiments/External_Beam_File_To_Web_Spectrum_20261020.md)：强调裸光线缺相位不能唯一重建、当前单模式限制及理想中继/未镀膜单界面控制假设；真实OAP/RF注册、源窗、镀膜、全谱/多模式/空间收敛仍未资格。原OAP/低NA/API和notes入口同步。

## 2026-10-19 商用OAP原厂模型与EQ-99X局部实际验证

- `../work/05_reference_materials/commercial_oap_20261019_v1/`：collection_01厂商HTML/实际下载端点；models_01官方ZMX/ZAR/URL/hash；support_01两DUV型号原厂PDF图纸/理论强度反射曲线，原件只读。#25-469 D25.4/EFL203.2、#25-468同径EFL101.6均190–900nm；#37-269的250–700nm不作200–600nm候选。非旧项目ZMX/非机械STEP替代光学模型。
- `../work/02_analysis_code/commercial_oap_validation_20261019_v1/`：26个本地代码/入口及所有失败变体；原厂抓取/导入、反向几何、偏振POP、独立圆孔/尺寸匹配、复现与实际读回审计，逐文件状态见[分析代码索引](05_CodeNotes/Analysis_Code_Function_Index.md)。依赖此前保存的connect_probe.py/zbf_reader.py与本机OpticStudio，不复制环境、不提交GPU。
- `../work/04_results_and_datasets/commercial_oap_validation_20261019_v1/`：import_01六官方聚焦控制、freeform_03六内部反向几何、pop_lossless_02/03八理想反射偏振功率、matching_01独立圆孔/匹配图实际通过；replay_01已独立执行，audit_02/delivery_audit.json实际24对ZBF复数组全等及完整hash清单。失败/原生警告不删除；真实口径、EQ99X辐亮度/窗、商品复镀膜、RF绝对相位及完整光路仍false。
- [商用OAP与EQ-99X验证/本地复现](04_Experiments/Commercial_OAP_EQ99X_Validation_20261019.md)：纠正旧报告ideal MIRROR措辞，空镀膜MIRROR是默认n=0.7−7i厚Al；0.961724W不作为商品DUV效率，I.0只作R1控制。源角宽和圆孔衍射分开，203.2mm是起始候选非采购结论。原低NA/API/自由空间入口同步，不更改其他任务冻结核。

- 2026-10-19 20:43继续前台计算：`../work/02_analysis_code/system_realism_stage2_foreground_20261019_v1/continue_run.py`及test_continue.py，10门禁测试实际通过并运行，等待1715988当前块；完整验收后才原入口唯一续块，无定时/无并发科学副本，未知提交只协调、不取消。第二不可变checkpoint_20261019_204228_705641实际38组/188精确mode/8个扩展源结果本地读回；200nm/D1的A工况中央变化f101.6为+0.00032023860098467916、f203.2为+0.00006662072824836773；zero相应-0.00035525167797595403/-0.00009657315693845092。仅GH3未完成求积收敛，不给最终最优f结论；CSV与归档/SHA/环境实际保存。

- 2026-10-19首批扩展源实际读回：modes_analysis_v2/checkpoint_20261019_203505_398161/unpacked/checkpoint_readback.json及physical_results/actual_sample_reference_ratio.csv，32完整组/92精确mode通过；f203.2/D1/200nm，A点源0.31569807068920985→GH3扩展0.3157646914174582，zero0.23037003410671303→0.23027346094977458，仅3阶待模式收敛。独立`../work/02_analysis_code/system_realism_stage2_modes_analysis_20261019_v3/replay_readback.py`仅修本地长路径；第一SSH255/空归档及第二普通路径FileNotFoundError原始失败保留，非GPU光学失败，科学文件不改。

- 2026-10-19运行中实际数据读回：`../work/02_analysis_code/system_realism_stage2_modes_analysis_20261019_v2/collect_and_analyze.py`；只收已关闭group及其不可变精确mode cache/配置/hash，不收正在写入的部分cache、不提交作业。输出同名results/checkpoint_*下原始归档/逐ROI物理CSV/比值与模式差/独立审计；3阶中间输出不冒认收敛，终态仍完整验收。原7科学文件和1715988不中断/不热改，逐文件索引已同步。

## 2026-10-19 Zemax POP实际连接、复场和独立重跑

- `../work/02_analysis_code/zemax_pop_validation_20261019_v1/`：11本地源码/入口；连接、三波长双偏振、ZBF解析、相位/功率转换、复现与审计，逐文件功能/依赖/状态已同步[代码索引](05_CodeNotes/Analysis_Code_Function_Index.md)。
- `../work/04_results_and_datasets/zemax_pop_validation_20261019_v1/`：连接许可通过；pop_01/pop_02/readback_01失败保留；pop_03/readback_02/delivery_01及独立replay_20261019_01六例通过，18对ZBF逐字节一致，原始日志/replay_comparison.json/final_audit.json保留。真实源/整系统资格false，无GPU提交。
- [本机接口验证与复现](04_Experiments/Zemax_POP_Interface_Validation_20261019.md)：记录中文参数/BEAMFILES修正、共轭、网格点功率→SI换算，以及近束腰空气/绝对piston/RF边界限制；不以接口成功代替OAP/多模式/全谱验收。

- 2026-10-19 20:21实际继续物理仿真：`../work/02_analysis_code/system_realism_stage2_modes_run_20261019_v1/`7文件、mode_ops_v1五运维文件及modes_analysis_v1/analyze.py均本地保存；模式5测试/运维8测试/冻结先导验收证据/远端部署和三依赖hash通过，唯一新1715988 RUNNING。回执科学同名results/submission_chunk_001.json；manifest 2b7dca79e84dae407dc03944410471ab036f7a5acbaa591aef7ba4219314bad6，前台等待日志与精确cache保留。不建定时任务，原所有源/结果/失败不改，逐文件索引已同步。物理比较/失败原因须来自真实验收结果CSV，未算全谱不推断。

- 2026-10-19 19:27阶段2先导实际交付：v2/full_archive_1714087_20261019_192725.tar完整307200字节，SHA256 6d866415ce0671b926766cfb10867afab9ef65308c30fbe3bb6a083ac80cbeb7；安全解包下pilot_readback.json/delivery_audit.json两份实际本地验收6/6通过。新本地独立`../work/02_analysis_code/system_realism_stage2_pilot_readback_20261019_v1/verify_delivery.py`保存精确输入/字段类型/十四源码/三位置设备/全部证据hash审计，代码索引同步。job实际13:54:06 COMPLETED0:0/3分44秒、RTX5090，Gram最大差6.106226635438361e-16；有限三波长非全谱/模式/OAP/生产。用户要求只等待输出，0-6已删除、不自动新提。结果/复现见Stage2_GPU_Pilot_Results_20261019。

- 2026-10-19阶段2环境失败与新版本：v1/full_archive_1714013_20261019_130214.tar完整30720字节，SHA256 4250181bbee9dd85c6067e0a8db30ae0373cfdab37ad460745346c235f89131e，安全解包和新failure_readback.json实际通过cudaErrorNoDevice/0科学点环境失败读回；不是科学验收。`../work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v2/`10文件+4原样依赖、8本地测试/14部署hash通过，manifest 4b0f8d616890c706f6fe0a14ade5141ae89dc89d55ed4fb01c42c2692fd21e6d。独立submit_ops_v4四文件/8安全测试及旧终态/完整失败/四权限/hash后唯一提交1714087，当前PENDING，不称运行或修复成功。原输入/三核逐字节等同，新增不改可见性设备诊断，暂时避开失败分配节点；根因未确认。完整逐文件/复现见Stage2_GPU_Pilot_v2_Recovery_20261019。

- 2026-10-19 12:48阶段2唯一实际启动：`../work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v1/submission_pilot_001.json`、status/queue/logs_20261019_1248*，1714013 RUNNING，12:48:10→12:48:21、gpu_5090/8CPU/1h/wqd10nbj01g1；原十二文件hash不变。提交完整证据在submit_ops_v3同名results/attempt_001*与远端submit_ops_20261019_v3/attempt_001，当前平台表完整/四test-only/全hash/无副本通过；原生备用未用于本次成功提交。当前尚无GPU光学结果验收，阶段0剩余暂延后、不chunk010，旧全部失败和cache保留。

- 2026-10-19阶段2运维v3：`../work/02_analysis_code/system_realism_stage2_submit_ops_20261019_v3/`四文件及同名results/attempt_*；原生Slurm四分区逐节点记录原始日志在pilot_v1/native_four_partition_nodes_*，平台包装器只读源码/空表诊断在diagnose_child_metadata_*。v3严格原生GRES备用读取/四候选test-only/旧请求协调/持久回执保留全部科学门槛，8本地安全测试实际通过，未修改科学十二文件或旧v2。资源物理空闲不当账号权限/启动承诺。

- 2026-10-19阶段2运维修复：`../work/02_analysis_code/system_realism_stage2_submit_ops_20261019_v2/`的submit_once.py/remote_preflight.py/原样partition_policy.py/test_submit_ops.py/diagnose_session.py，执行证据同名results/attempt_*及原pilot_v1/diagnose_*。本地6项元数据测试、精确12文件/前驱两报告hash通过；一次SSH内仍完整四候选/权限/依赖hash/唯一副本/持久UNKNOWN门槛。attempt_001/002资源表不完整前置拒绝、无sbatch，不是科学失败或GPU结果。详细复现/逐文件索引同步，科学v1/v5未改。

- 2026-10-19 12:30前驱本地验收：`../work/04_results_and_datasets/system_realism_nominal_qualification_20261019_v5/full_archive_1713766_20261019_123004.tar`（76492800字节，SHA256 7af3be7783b3dccd3a2eb2787a38f0c6c17a145652fc6210d17211588ddbf841）及unpacked_20261019_123004/local_verification/readback.json、cache_readback.json实际通过；large_tilt:roi新增，累计12/30，8×643完整+122窗口部分节点。原作业11:49:21已COMPLETED0:0，剩余阶段0暂延后，下一科学job优先阶段2而非chunk010。

- 2026-10-19用户启动阶段2：`../work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v1/`8新文件与4原样端口依赖，结果同名preflight_20261019_v1/deployment_manifest.json/deployment.tar及全部操作日志；5本地测试/AST/A与zero基线通过，12文件实际远端hash通过，manifest dda3691bca2aa23eed9f0613fd2daffe696739498a0db77213f7c7d067391c0c。尚无sbatch/job/GPU结果，现1713766结束验收后优先先导而非v5 chunk010；新Stage2_GPU_Pilot_Reproduction_20261019与逐文件索引同步。

- 2026-10-19 11:12阶段2RF场：`../work/02_analysis_code/system_realism_stage2_incident_20261019_v1/`三文件及同名results/contracts_20261019_v1/incident_manifest.json、测试日志、tiny_control_fields.npz；6本地代数控制及微型NPZ实际读回通过，旧场复制/介质横向基/孔径前相对功率/载波网格绑定，非腔/NUFFT/GPU/OAP资格，完整hash/复现与逐文件索引同步。
- 2026-10-19 11:09：v5/status_20261019_110932_294238及对应queue/progress原始日志，1713766 RUNNING（14分20秒），大倾角ROI288/643至378.375nm，先前UNKNOWN已更新，无重提/迁移，累计11/30。

- 2026-10-19 11:02阶段2模式表：`../work/02_analysis_code/system_realism_stage2_modes_20261019_v1/`三文件，同名results/metadata_20261019_v1的mode_tables.json/mode_manifest.json/测试日志；20表1640行、6本地解析结构测试/JSON实际读回通过，只有假设高斯源/临时傍轴方向元数据，非光场/通量/GPU资格；原design/ports/v5未改。
- 2026-10-19 11:02：v5/status_20261019_110214_401703.stderr等原始日志，SSH255/server not responding；当前1713766/chunk009状态UNKNOWN，最近sacct成功为RUNNING，未重提或迁移。

- 2026-10-19阶段2端口：`../work/02_analysis_code/system_realism_stage2_ports_20261019_v1/`四文件及同名results/contracts_20261019_1055/contract_manifest.json、tests.stderr/stdout。固定接收轴/未归一化Gram与参考/模式原始功率合成合同，8项本地微型有限和/代数测试通过；仅本地接口，不是GPU/全谱资格，不改原design与v5。逐文件索引及Stage2_Illumination_Design_Reproduction_20261019同步。
- 2026-10-19 10:57：v5/submission_chunk_009.json与全部前置/状态日志，唯一1713766 RUNNING，10:55:43→10:55:44，5090/8CPU/1h/wqd10nbj01g3，同冻结manifest不变。
- 2026-10-19 10:55：v5/full_archive_1713603_20261019_105031.tar及unpacked_20261019_105031两验收报告，68894720字节/SHA256 6e9a8b0d4351583ab6ab98843cbf08f861da8d0d0289c70ca4c9dbf89cad98bd；large_tilt:pupil新增通过，累计11/30，7×643完整+144 ROI部分节点完整性通过。

## 2026-10-19 真实源低NA与Zemax API可行性审查

- [[04_Experiments/Low_NA_Zemax_API_Feasibility_20261019]]：据当前低NA页、阶段2design.json/manifest、notes第16节及spatial.py/interfaces.py/backend.py/source_bridge.py/continuous_receiver.py静态读取，汇总200–600nm、EQ-99X、5单因素方案、逐模式固定接收轴/原始功率合同与API接入。不将设计准备或文件存在当光学资格。
- 用户参考文本路径来自本次附件元数据：`C:/Users/wuxianzhi/.codex/attachments/3aca7cb5-70d2-42dc-a818-0ee31924e3df/已粘贴的文本.txt`；仅作待核实参考。纠正其旧波段、GaussianWaist不代表真实源、所链接示例未实现ZBF电场矩阵读取等边界。
- 本轮重读Energetiq原厂产品/FAQ、Ansys POP/API/ZBF与Lumerical zbfread、ZOSPy维护者文档；各直接URL和适用范围保存于可行性页。明确非偏振平均复数据置零、主光线坐标/介质内波长/pilot参考相位、POP近似及模式求和/ILS顺序。
- 只读发现 `D:/Program Files/Ansys Zemax OpticStudio 2024 R1.00/` 的OpticStudio.exe（FileVersion23.12.05）与ZOS-API DLL；未验证许可/API连接，未生成ZBF或修改work/提交GPU，不代表后续阶段已放行。

- 2026-10-19阶段2并行设计：`../work/02_analysis_code/system_realism_stage2_design_20261019_v1/`三文件及同名results/preflight_20261019_v1/design_manifest.json、structural_tests.log。用户授权阶段0期间立即设计，5单因素/3–9阶模式/固定接收轴/原始功率求和合同，4结构测试实际通过，GPU未执行；复现页Stage2_Illumination_Design_Reproduction_20261019，原厂产品/FAQ本轮公开重查。

- 2026-10-19 09:58：v5/submission_chunk_008.json及完整前置/hash/状态日志，1713603 RUNNING，09:57:20→09:57:32，5090/8CPU/1h/wqd10nbj04g1；累计10/30，同冻结源继续大倾角146节点。

- 2026-10-19 09:57：v5/unpacked_20261019_095503及两读回报告，61112320字节包SHA256 dbb7b909e08704bd6abdacf3ec7c93b4ce587017c2675db31fe18e116bdf62e2；zero_tilt返回/仪器新增通过，两固定点五项齐，累计10/30；146大倾角部分节点仅完整性通过。

- 2026-10-19 08:58：v5/submission_chunk_007.json及全部前置/hash/status原始证据，1713435 RUNNING、08:57:02→08:57:16，5090/8CPU/1h/wqd10nah09g1；累计8/30，同冻结版本返回142节点续算。

- 2026-10-19 08:57：v5/unpacked_20261019_085502及两个读回报告，47667200字节包SHA256 c456557d5234d6f4895f697d7c70cbe1fa19c22973a3a3aa3c860b25338ae37b；zero_tilt:window全谱通过，累计8/30，142返回部分节点仅完整性通过。

- 2026-10-19 08:07：`../work/02_analysis_code/system_realism_nominal_qualification_20261019_v5/inspect_progress.py`及同名results/inspect_progress原始日志，1713387 RUNNING，窗口原精确根315节点仍在、其余4根643，小闭合日志通过；回调2/643不据此判丢缓存/重算，当前累计7/30。

- 2026-10-19 07:59：v5/submission_chunk_006.json及四分区/权限/旧终态无副本/hash/状态原始日志，1713387 PENDING(Priority)、07:59:03提交，累计7/30；同冻结版本继续窗口315节点，不称运行。

- 2026-10-19 07:56：v5/unpacked_20261019_075459及两个本地读回报告，40837120字节包SHA256 bb2e4c7feff71ec42e4f90dbcc4b0654c9882f2377fa2c9049d4d829210f00c1；zero_tilt:roi全谱通过，累计7/30，315窗口部分节点仅完整性通过。

- 2026-10-19 06:56：v5/submission_chunk_005.json及旧终态/无副本/四分区/权限/依赖和部署hash/状态原始证据；1713351 RUNNING，06:55:36→06:55:41，累计6/30，四文件/hash未改。

- 2026-10-19 06:48：v5同名results两次previous_terminal SSH255原始日志，chunk005回执不存在，未到sbatch；当前无已确认新job，旧1713338已完成，下一轮协调回执后重做完整续块前置。

- 2026-10-19 06:47：v5/unpacked_20261019_064545及两本地读回报告，34273280字节包SHA256 f3e92c71ba5994b60a871c7be8e93b18be4890796e60b2f8e042bf35eaea7219；zero_tilt:pupil全谱差2.4091839634365897e-14通过，累计6/30；431个ROI部分节点完整性通过，整体资格未放行。

- 2026-10-19 05:54：v5结果`submission_chunk_004.json`及旧终态/四分区/权限/hash/submit/status原始证据，1713338 RUNNING、05:53:31→05:53:52；当前回执替代已完成chunk003，累计5/30，四冻结hash不变。

- 2026-10-19 05:52：v5/unpacked_20261019_055035完整25978880字节包及readback.json/cache_readback.json，SHA256 e6cab6d499fb8a9e7c1e190df4a769eed322b15ab0f7c69a8d55e28e79115222；A:returns差3.68691743801719e-11、instrument累积8.493709148404971e-6通过，累计5/30。新本地`../work/02_analysis_code/system_realism_nominal_qualification_20261019_v5/verify_partial_cache_v2.py`修复元数据模板选择，实际验收2×643及379部分节点，旧文件/失败保留。

- 2026-10-19 04:52：v5同名结果status/queue/progress最新查询确认1713314 RUNNING，04:44:55→04:45:18，返回449/643至479nm；取代前次UNKNOWN，累计3/30不变。

- 2026-10-19 04:45：v5结果`submission_chunk_003.json`、续块前置/四分区/test-only/依赖与部署hash/submit及status原始记录，唯一1713314已提交、状态查询SSH255记UNKNOWN；原冻结manifest不变，禁止重提有效回执。

- 2026-10-19 04:42：`../work/04_results_and_datasets/system_realism_nominal_qualification_20261019_v5/unpacked_20261019_044224/`及两个local_verification报告；完整13905920字节包SHA256 865cc343bd567f5d8e73d143ccacb4be284f4929475d90adc859e291f9cb6f1d。A:window完整谱/643节点资格通过，最大差1.6621837239938486e-10；395返回部分节点完整性通过，累计3/30，整体未放行。

- 2026-10-19 03:44：v5结果`submission_chunk_002.json`及四分区/权限/依赖/部署hash/状态证据；唯一1713284 RUNNING，03:44:11→03:44:20，原manifest不变，接465节点续块。1713218已COMPLETED完整回收，不再当当前运行。

- 2026-10-19 03:42：`../work/04_results_and_datasets/system_realism_nominal_qualification_20261019_v5/unpacked_20261019_034225/`及两个local_verification报告、chunk_timeout.json、worker日志；完整4556800字节tar SHA256 880fcdde67c048f044de1c5d5fa81c4cf6d9c8a26fd4d1fbb285f715be187133。1713218 COMPLETED，0完整谱/465窗口节点实际验收，小GPU闭合通过，完整资格待续块。

- 2026-10-19 02:52：v5同名results最新status/queue/progress原始stdout/stderr/JSON，1713218 RUNNING、A:window 51/643节点（230.25nm）；远端进度非完整本地科学验收，累计2/30。

- 2026-10-19 02:45：`../work/04_results_and_datasets/system_realism_nominal_qualification_20261019_v5/submission_chunk_001.json`及部署/四分区/权限/hash/状态日志；1713218 RUNNING，02:44:33→02:44:53，四文件manifest 5e1399efaa670ec071bf49f216b0ef05d3164e1b742134ae26f557a81fc7b8c6，GPU闭合与窗口资格尚待结果。

- 2026-10-19 02:42：v4结果`unpacked_20261019_024223/`完整51200字节包（SHA256 82cf8cc47c9e747b33e296715db8d4ebcb775ac5073b97e2a0c94e0a524aa0bf），小GPU闭合/1节点通过、第二节点预分配OOM；两个本地verify报告保留。新`../work/02_analysis_code/system_realism_nominal_qualification_20261019_v5/`六文件逐项索引，惰性路径实现尚待GPU验证，不借旧部分cache。

- 2026-10-19 02:32：`../work/04_results_and_datasets/system_realism_nominal_qualification_20261019_v4/status_20261019_023225_174179.json`及同名stdout/stderr，1713185查询SSH255/server not responding；当前UNKNOWN，不是终态或重复提交依据。

- 2026-10-19 02:24：v4同名results/submission_chunk_001.json、deployment_manifest.json（e9ac60040686e52acfc204857d013643432b74c8423e452f1c94aafa02dacecb）及所有前置/部署/状态原始stdout/stderr/JSON，唯一1713185 PENDING、02:23:49提交；接口恢复但流式GPU闭合/完整窗口仍未验证，旧v3两已通过项不重算。

- 2026-10-19 02:18：`../work/04_results_and_datasets/system_realism_nominal_qualification_20261019_v3/unpacked_20261019_021312/`完整15646720字节包，SHA256 f862715eb0a00fc03dfb7535df43f7b5a2b3cc950b5e42264af10999a776ba83；两完整谱/2×643 cache读回通过，ROI加密差1.2839729279789935e-13。window.stderr.log明确CuPy OOM，旧失败保留。新v4流式内存版四部署文件和两个本地验收工具逐项索引，尚不称窗口/整体通过。

- 2026-10-19 01:24：v3结果`../work/04_results_and_datasets/system_realism_nominal_qualification_20261019_v3/unpacked_20261019_012223/`，完整包8007680字节/SHA256 1280efdc06f2480e9f83f4717338cce13f5aa72f04de8cedb0434a8ced17b4c7；local_verification/readback.json及cache_readback.json实际本地验收首项pupil完整谱、643节点和ROI部分17节点。新增本地verify_partial_cache.py索引同步；当前submission_chunk_002.json为1712995 RUNNING，旧1712866 COMPLETED。数值单项通过不等于整体资格。

- 2026-10-19 00:29：`../work/02_analysis_code/system_realism_nominal_qualification_20261019_v3/`及同名结果/当前submission_chunk_001.json，1712866 RUNNING、00:29:17→00:29:19；manifest aeffae168a11fc07cae3f6957cddb9c0a493874ec950cc3836dfa34e221fdeab。v2完整30720字节失败包与unpacked_20261019_002748/output/interior_A_pupil.stderr.log明确AttributeError Plan遗漏；不抹除失败、不改数值门槛。

- 2026-10-19 00:27：新`../work/02_analysis_code/system_realism_nominal_qualification_20261019_v2/`及同名results/submission_chunk_001.json、manifest e8a0dac08491f9da456307a9022e3e3a4b2f52d2032c68251c44d6c593380474：1712863 PENDING，00:26:53提交。v1失败完整证据`../work/04_results_and_datasets/system_realism_nominal_qualification_20261019_v1/unpacked_20261019_002435/output/interior_A_pupil.stderr.log`及首节点保留；cuFINUFFT setpts失败不冒充物理或材料失败，v2分批变换不降门槛。

- 2026-10-19实际运行证据：`../work/04_results_and_datasets/system_realism_nominal_qualification_20261019_v1/submission_chunk_001.json`、deployment_manifest.json/部署hash、status/queue/progress原始stdout/stderr及操作JSON：1712859 RUNNING，00:20:35提交/00:20:42启动，gpu_5090/8CPU/1h；无新数值通过结论。verify_results.py为新增本地读回工具，不热改三文件冻结包。

- 2026-10-19：用户最新授权跳过材料改进、沿用原名义设置并继续数值补验和阶段2–6。`../work/02_analysis_code/system_realism_nominal_qualification_20261019_v1/`及同名results为新独立版本，逐文件索引/主报告/复现入口同步；材料豁免不是通过。低NA初始结构与验证合同见`04_Experiments/Low_NA_Illumination_Design_20261019.md`；本轮重查[EQ-99X原厂](https://www.energetiq.com/eq99x-high-brightness-broadband-light-source)源尺寸/NA及[FAQ](https://www.energetiq.com/faq)窗材料限制，不虚构OAP处方或镀膜相位。

- 2026-10-18 09:24：[MicroChemicals原厂光刻胶光学参数说明](https://www.microchemicals.com/dokumente/application_notes/photoresists_optical_parameters.pdf)第1页文本：Cauchy适用区为可见区，不能推入吸收区；仅用于排除无依据深紫外外推，未导入常数或执行科学代码。详见系统完善0–1主报告。

- 2026-10-18 08:24：`../work/02_analysis_code/system_realism_stage01_20261017_v2/audit.py`及`../work/04_results_and_datasets/system_realism_stage01_20261017_v2/science_20261017_212734/local_verification/spatial_readback.json`重读用于主报告资格账本：六点四波长的瞳面/ROI/窗口证据，不冒充新材料全谱资格；无新仿真或源修改。

- 2026-10-18 08:16：[Roychowdhury2020登记PDF入口](https://pubs.aip.org/avs/sss/article-pdf/doi/10.1116/1.5095422/13833915/016002_1_online.pdf)实际重定向出版社CDN article-minimal/366983，标注购买可用、Content-Type text/html；只核对公开摘要，未取得原文/补充参数，不以聚合站OPEN ACCESS标签推断许可。

- 2026-10-18 08:06：`../work/04_results_and_datasets/system_realism_material_review_20261018_v1/crossref_roychowdhury.response`、publisher_roychowdhury.response、roychowdhury_access.json及同名分析目录probe_roychowdhury.py：DOI10.1116/1.5095422出版社登记摘要/公开PDF链接；Crossref200、AIP正文403实际回执，不含可用数值常数，未完成材料资格。[登记接口](https://api.crossref.org/works/10.1116/1.5095422)。

- 2026-10-18 07:56：`../work/04_results_and_datasets/system_realism_material_review_20261018_v1/chen_lee_2000.pdf`、page_6.png、source_review_manifest.json、render日志及同名分析目录review_chen.py：机构原文972495字节，SHA256 b2f9d459ac805186f9f97264be9b0494fd8b1c89425cb8520cc0a5a7a2e12d2c，实际下载/渲染/视觉审读；仅候选证据，不是数字化光学常数或材料资格，第三方论文许可不推定CC0。

- 2026-10-18 07:47：Chen/Lee2000，DOI10.1295/polymj.32.67，[出版社](https://www.nature.com/articles/pj200012)、[机构全文](https://scholars.lib.ntu.edu.tw/server/api/core/bitstreams/0f396a23-f969-4adb-8e78-56115c01a793/content)：原始材料候选，纯MMA样品E与190–900nm研究；仅文本审读，尚无机器可读n/k或定量误差、未导入仿真。193nm论文DOI10.1364/OE.16.020955正文访问失败，未取常数。

- 2026-10-18 07:37：`../work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/unpacked_20261018_073503/`及full_archive_1708536_20261018_073503.tar/元数据/日志：fullgrid终态，84,613,120字节，SHA256 baaf0603d527d3f8fe4ce5c23cbf94c1e62c4f5ba669214093c901243d0be76a；12组完整谱、6配对和12×643缓存本地读回通过，pending为空，不再续块。整体0–1未放行，材料等资格另行处理。

- 2026-10-18 07:08：`../work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/unpacked_20261018_070436/`及full_archive_1708488_20261018_070436.tar/元数据/日志：第七块完整终态，82,001,920字节、SHA256 34f6cea4ff324ba34967925b8c7fbdfcd91c61b56a34fa02bd82e8d8835bc989；十一组谱/五配对/十一组643节点及最后456节点读回通过。submission_chunk_008.json记录唯一后继1708536，不覆盖旧证据。

- 2026-10-18 06:45：`../work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/science_20261018_064433/local_verification/fullgrid_readback.json`：十一组完整谱/五配对核验，新增lower_edge:2048留出最大差2.0956798912896701e-7通过；3072尚缺，整体资格未放行。

- 2026-10-18 06:25：`../work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/science_20261018_062435/local_verification/fullgrid_readback.json`：十组完整谱/五配对本地核验，新增zero_tilt配对差1.761360068353035e-6通过原2e-5，3072留出最大差2.2027804413848884e-8；运行中非原子快照，整体0–1未放行。

- 2026-10-18 06:07：`../work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/unpacked_20261018_060444/`及full_archive_1708384_20261018_060444.tar/配套元数据：第六块完整终态全谱/缓存/日志，69,498,880字节，SHA256 a93ffac585c127e3e55c46372af3b08dee671056690ebb845fcdf5b6d34f4b07；9组谱/4配对及zero_tilt:3072的621节点本地核验。submission_chunk_007.json为唯一后继1708488回执，固定输出/冻结核不变。

- 2026-10-18 05:35：`../work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/science_20261018_053444/local_verification/fullgrid_readback.json`：九组完整谱/四配对本地核验，新增zero_tilt:2048留出最大差2.2040845704118794e-8；运行中非原子快照，不代表整体放行。

- 2026-10-18 05:07：`../work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/unpacked_20261018_050433/`、full_archive_1708343_20261018_050433.tar及配套元数据/日志：第五块完整终态，58,142,720字节，SHA256 84f32cce876e538ea703bb25ad883b035fe945dac65798be08b42d54af776a0e，八组全谱/四配对与643×8/177缓存读回通过。submission_chunk_006.json为当前唯一续块1708384回执，不覆盖历史。

- 2026-10-18 04:55：`../work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/science_20261018_045439/`及local_verification/fullgrid_readback.json：八组完整谱/四配对本地核验，新增interior_B全谱网格差6.7592334570543144e-6通过原2e-5；运行中非原子快照，未整体放行0–1。

- 2026-10-18 04:25：`../work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/science_20261018_042442/`及local_verification/fullgrid_readback.json，运行中非原子快照七组全谱读回，新增interior_B:2048留出通过、尚无该算例3072配对；整体资格未放行。

- 2026-10-18 04:08：同名fullgrid结果目录`submission_chunk_005.json`及时间戳前置/权限/提交日志：完整回收第四块后唯一续提1708343，单GPU一小时，同冻结源/固定output；04:08:10 PENDING/Priority。失败SSH证据保留，无重复副本。

- 2026-10-18 04:05：`../work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/unpacked_20261018_040453/`及`full_archive_1708259_20261018_040453.tar`：第四块完整终态，全谱/候选元数据/日志/缓存回收；46,561,280字节，SHA256 69d5de143327a02a394bcadc41c45fb906c24a1bf1f474006cde33310c87d1aa，六组完整谱/三配对及interior_B:2048的434节点通过本地读回，整体未放行。

- 2026-10-18 03:45：`../work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/science_20261018_034434/local_verification/fullgrid_readback.json`：1708259运行中非原子科学快照，六组完整谱/三组全谱配对本地读回；新增interior_A差3.518761202192522e-6通过原2e-5，不代表阶段0–1整体放行。

- 2026-10-18 03:06：`../work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/submission_chunk_004.json`及v2/continuation时间戳日志：完整前置成功后唯一续提1708259；当前状态PENDING(Priority)，不重跑已有回执。`../work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/probe_scheduler_alternatives.py`与alternative_scheduler元数据为只读备选查询证据，逐文件索引已登记。

- 2026-10-18 02:55：`../work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/resume_chunk_v2.py`与`probe_scheduler.py`、同名结果目录v2_previous_terminal/v2_active_jobs/scheduler_probe时间戳日志：仅运维接口诊断，活跃列表30秒超时124；未续提，未改冻结科学源。逐文件索引和复现状态已同步。

- 2026-10-18 02:45：`../work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/full_archive_1708188_20261018_024458.tar`、配套JSON/stderr及`unpacked_20261018_024458/local_verification/`：第三块完整终态日志/缓存/五组全谱，SHA256 95948a686d9866506a0edb76df824ff7fa8811d0ab5ffcc765d32923fe053fe6；5/12任务完成，未签发阶段资格。

- 2026-10-18 02:25：`../work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/science_20261018_022459/`及local_verification/fullgrid_readback.json：1708188运行中非原子科学快照，4组完整谱读回通过、2组全谱空间配对通过；新增upper_edge差9.632587524621705e-6，未整体放行0–1。

## 2026-10-18 第三块与首个全谱空间配对

- `../work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/download_archive.py`：独立完整归档下载入口，实际使用，逐文件功能见分析索引；不修改冻结GPU核。
- `../work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/unpacked_20261018_014510/`：1708056终态3组完整全谱、643/643/643/273节点缓存及local_verification；首个large_tilt全谱网格差1.104918868743976e-5通过2e-5，阶段0仍未整体通过。
- 同结果目录 `full_archive_1708056_20261018_014510.tar`、配套json/stderr、`submission_chunk_003.json`：完整归档hash与唯一续块1708188；查询必须指定新回执，历史回执不覆盖。

## 2026-10-17 20:32 HP权限再次检查

- `../work/04_results_and_datasets/hp_access_recheck_20261017/README.md`、check.py及时间戳子目录report.json/原始输出/remote_check.py：只读账户与分区查询、默认/专用HP账户两种无提交试检，1GPU/1小时；均有超时，没有实际提交/取消/迁移。
- gpu_5090对照通过；hp_5090默认和hp5090账户均返回slurm_job_submit_lua/Unspecified error，内部原因未确认；hp_4090默认和hp4090账户均为账户/分区组合无效。现场可见gpu_5090空闲10、hp_5090空闲17，两类4090为0，空闲数不是账号可提交证明或启动保证。QOS关联查询为gpugpu,normal，未据此单独断言平台根因。

## 2026-10-17 四分区资源选择规则与技能同步

- `../work/04_results_and_datasets/four_partition_policy_20261017/README.md`：用户指定gpu_5090、hp_5090、gpu_4090、hp_4090同时候选、可用/账号门槛、单副本转交、重启和复现说明。前后项目源码 `before/`/`after_final/`、安装技能 `skill_before/`/`skill_after/`、完整哈希manifest、测试命令/日志均本地保存。
- `../work/02_analysis_code/multi_roi_gpu_20261010/web_gpu_policy.py`、新增 `test_four_partition_policy.py`、两网页remote_tasks/app/static：实际策略及入口已更新；9项新选择测试、5项技能helper、7项查询worker、5项归档回归、两网页资源路由/GET、技能与配置校验通过。受保护科学函数AST不变，无新光学资格。
- 真实只读集群分区/账户证据与 `live_policy_report.json`：公共gpu_5090无提交试检成功，hp_5090当时7卡空闲但试检返回slurm_job_submit_lua/Unspecified error；hp_4090试检报告账户/分区组合无效。已纳入候选但未认证HP可运行，需当前账号/平台规则解决。未取消/重提1707459或创建新的真实作业。
- 外部安装位置为 `C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation/`；技能实际更新SKILL、operations引用、示例、模板、gpu_sim.py与partition_policy.py，完整前后副本保存在本项目交付目录。项目AGENTS.md同步持久化规则；技能旧两分区固定等待不再作为当前默认。

## 2026-10-17 用户授权远端数据维护与网页本地留存

- 最终结果：同目录 `REPORT.md`、`delivery_report.json`、`postcheck.json`：16:41:44独立核对5,950个目标剩余0；/vast个人quota467 MiB／1024 MiB，home约0.843 GiB、SSD约0.983 GiB可用，run01约298.628 GiB可用。GPU验证1707459仍PENDING，完整可用性未认证。
- `../work/04_results_and_datasets/storage_maintenance_20261017_161540/README.md`：授权范围、保护对象、恢复路径和复现说明；清理前完整本地 `remote_data_backup.tar`（2,547,978,240字节），`backup_verified.json` 对5,950个目标文件（2,537,866,489逻辑字节）逐文件大小/SHA256闭合。实际清理回执见 `deletion_journal.jsonl`，最终剩余/配额核对见 `postcheck.json`；不以清单文件存在冒充全部删除完成。
- 同目录 `manifest.json`、`audit_remote_v2.py`、`manage.py`、`delete_one_session_v2.py`、`continue_serial.py`：完整范围与单文件请求/回执流程；没有递归删除或目录删除。备份包含失败作业1700973的部分进度，续跑前需恢复，见 [[04_Experiments/MultiROI_Stage3_Results]] 的最新存储说明。
- `login_storage_report.json`、`storage_probe.sbatch`、`storage_submission.json`、`storage_validation_report.json`：300 GiB候选 `/data/run01/scxl838` 登录节点实际1 MiB写入/fsync/读回已通过；GPU作业1707459申请4090/1分钟，是否真正通过以GPU报告和跨节点读回为准，排队不视为认证；保留政策未知。
- `../work/02_analysis_code/multi_roi_gpu_20261010/web_remote_retention_v1.py`：新增终态job完整本地归档/哈希校验后逐文件清理。两个网页已接入；同目录测试5项、查询/worker测试7项通过，路由资源测试10/16条与GET通过；`retention_smoke_report.json`仅两个专用测试文件真实远程往返通过，无新物理仿真。前后源码快照、哈希和环境保存在 `web_delivery_manifest.json`。

## 2026-10-17 系统真实性完善计划（待用户批准）

- [[04_Experiments/System_Realism_Upgrade_Plan_20261017]]：以 notes.md 第16节、MultiROI_Stage3_Results_20261012.md 及实际材料/空间/接收接口为依据的阶段0–6计划；当前仅计划，没有新仿真结果或执行授权。
- 方法/资料参考：[Energetiq EQ-99X官方资料](https://www.energetiq.com/eq99x-high-brightness-broadband-light-source)、[LightTrans扩展部分相干源说明](https://www.lighttrans.com/newsletter-area/modeling-of-spatially-extended-partially-coherent-source.html)、[EMVA1288 4.0 Linear](https://www.emva.org/wp-content/uploads/EMVA1288Linear_4.0Release.pdf)。用于输入需求和建模边界，不是当前样品材料、仪器或噪声的实测标定。

## 2026-10-17 远端存储只读盘点

- `../work/04_results_and_datasets/remote_storage_inventory_20261017_160513/REPORT.md`：四处目录的占用、当前项目细分、大文件清单、清理风险与备份状态，供用户评判，非删除授权。
- 同目录 `inventory.json`、`extra_storage.json` 与原始 stdout/stderr：主盘点集群时间 16:06:46+08:00；/vast quota 1024 MiB 使用约1027 MiB，home 1 GiB仅余3.15 MiB，SSD 1 GiB可用0；另查 run01 路径 df 显示300 GiB总量、约298.63 GiB可用，不能把 home 的满额泛化到全部路径。未验证写入、计算节点可达性及保留政策。
- `remote_inventory.py`、`collect.py`、`extra_storage.py`、`report.py`：标准库/OpenSSH 的只读清点与本地报告代码。没有远端写入、删除、移动或作业提交。指定历史 tar 本地备份与当前远端哈希再次一致；其他数据未逐文件核验备份。

## 2026-10-17 网页 SSH 查询内核升级

- `../work/02_analysis_code/multi_roi_gpu_20261010/web_ssh_status_v2.py`：共享单连接、有界、实时查询桥接，输入受控作业号/路径，输出 Slurm 状态、进度、日志和实际时长；查询失败标为未知，不重提/取消任务。
- `../work/02_analysis_code/multi_roi_gpu_20261010/test_web_ssh_status_v2.py`：7 项离线回归全部通过，覆盖两网页 worker；无真实 SSH 或新数值任务。
- `../work/02_analysis_code/optical_spectrum_web_gpu_20261011/`、`../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/`：remote_tasks.py 与 app.py 已接入新模块，端口 8768/8769。原资源策略和科学输入/输出、提交脚本保持不变；离线接口验证通过，用户真实端到端测试待执行。
- `../work/04_results_and_datasets/web_ssh_upgrade_20261017/README.md`：启动与复现测试说明；before/after 源码快照、delivery_manifest.json、changes.patch、verify_api.py、freeze_delivery.py 与测试日志。全部代码本地留存，未修改远端环境或科学门槛。

## 2026-10-16 SSH 查询延迟分段证据与有界查询入口

- `../work/04_results_and_datasets/ssh_status_diagnostics_20261016_v1/README.md`：事实、推断边界、旧脚本缺陷和复现命令。
- 同目录 `diagnose.py`、`*_minimal.events.jsonl`、`*_staged_status.events.jsonl`、`diagnosis.json`：带单调时间的真实 SSH/Slurm 分段诊断，仅只读命令。
- 同目录 `check_fast.py` 与 `query_1706366_*/result.json`：单连接实时、30 秒总上限的新查询入口及独立运行证据；标准库/OpenSSH 依赖，既有回执为输入，不更改远程作业。已实跑返回完成与 PASS，不等于消除了平台会话延迟。

## 2026-10-16 4090 实投与 5090 已完成证据

- `../work/04_results_and_datasets/gpu_availability_probe_20261016_1554/v3_4090/`：单卡一分钟 gpu_4090 检查脚本、提交和只读查询入口、1706366 提交回执与原始排队状态。提交成功；查询时仍排队，不构成 4090 CUDA 验证。
- 同批次 `v2/job.stdout.log`、`v2/job.stderr.log` 与 22 点查询日志：1705862 已完成，实际排队 45 分 47 秒；RTX5090 CUDA 显存往返检查 PASS。详情与动态预计时间见同批次 README。

## 2026-10-16 GPU 可用性与排队实测

- `../work/04_results_and_datasets/gpu_availability_probe_20261016_1554/README.md`：诊断范围、复查命令、等待预估与存储限制。
- 包内原版及 `v2/probe.sbatch`、`v2/submit.py`、`v2/check.py`：本地保留的失败与修正版本、提交/只读状态查询入口；`v2/submission.json` 和 `v2/status_*.stdout.log` 为作业 1705862 的实际回执与原始队列证据。已提交但尚未运行，不构成物理/性能或 CUDA 运行资格验证。

## 2026-10-15 FFT / NUFFT 图的独立复现包

- `../work/04_results_and_datasets/temp_reproduction_fft_nufft_20261015_112130/README.md`：复现范围、实测对照、运行命令、原始来源和限制。
- `../work/04_results_and_datasets/temp_reproduction_fft_nufft_20261015_112130/reproduce.py`：重新执行原源码快照，仅调整输入输出路径；验证输入哈希、9 组数组、6 算例数值与图片，输出比较和运行清单。已在本地验证通过。
- 包内 `code/analyze_original.py` 是原分析入口未修改快照；`inputs/` 是输入副本，`reference/` 是历史对照，`results/` 才是本次重新生成结果。PNG 与频谱 NPZ 均与历史文件哈希相同；未重跑上游正向仿真。

## 2026-10-15 可复现交付规则

- `../AGENTS.md`：新增“本地代码保存与可复现交付（必须）”，约束任务代码、配置、运行与提交入口的本地留存及复现说明；保留现有权限边界与索引同步要求。

## 2026-10-15 远程存储恢复备份

- `../work/04_results_and_datasets/remote_storage_recovery_20261015/v18_in_spec_data_20260907.tar`：历史 V18 数据归档的完整本地备份，253561344 字节；与远程同名文件 SHA256 一致：`91dfe77384a558b00fcdeda1d0b63b2fcf082c613d9b1988c0b4ac7403ba0523`。远程原件尚未删除；不代表第三阶段新增数值结果。

## 2026-10-14 分析代码全量功能索引

| 路径 | 类型 | 用途 | 维护／验证口径 |
|---|---|---|---|
| `../work/02_analysis_code/` | 研究、网页、部署脚本及第三方示例 | 490个源文件、39分组；逐文件功能、关键接口、依赖、文件线索及源码摘要见 [[05_CodeNotes/Analysis_Code_Function_Index]] | 静态清点完整覆盖；不重新运行仿真、不认证历史环境或全范围精度。排除环境/缓存/编译产物；未来新增或实质修改时同步维护 |
| `../AGENTS.md` | 项目维护规则 | 分析代码索引同步交付约束 | 不等于文件系统自动监控 |

本页专门记录 `../work/` 中的重要来源路径。Obsidian Vault 不复制大型数据或仿真输出，只记录路径、用途和知识页入口。

## 2026-07-16 动态 StackRT 多档噪声生成 v4

| 路径 | 类型 | 用途 | 状态 |
|---|---|---|---|
| `../work/01_simulation_models/01_Lumerical_Workflow/main_dynamic_v4.py` | 仿真代码 | 生成 clean/low/medium/high 四档折射率、角度、波长、调制幅值和测量噪声动态 NPZ | 代码与 mock 保存链路已验证；真实 Lumerical 运行待会话恢复 |
| `../work/04_results_and_datasets/dynamic_stackrt_lockin_v4/` | 计划输出目录 | 保存按噪声等级命名的 NPZ、锁相图、动态图和 realization JSON | 尚未生成；不得视为已有正式数据 |

## 当前核心来源

| 路径                                                    | 类型    | 用途                                           | 知识页                                                          |
| ----------------------------------------------------- | ----- | -------------------------------------------- | ------------------------------------------------------------ |
| `../work/01_simulation_models/01_Lumerical_Workflow/` | 仿真与代码 | Lumerical/stackrt 工作流、主脚本、FSP 工程和 stackrt 结果 | [[05_CodeNotes/STACK_simu_code_map]]                         |
| `../work/01_simulation_models/02_Zemax_Workflow/`     | 仿真与代码 | Zemax 自动化、资产安装、调试脚本和最终系统文件                   | [[05_CodeNotes/STACK_simu_code_map]]                         |
| `../work/01_simulation_models/03_MATLAB_Validation/`  | 验证数据  | MATLAB 或跨工具验证数据                              | [[05_CodeNotes/STACK_simu_code_map]]                         |
| `../work/02_analysis_code/stackrt_zemax_compare.py`   | 代码    | stackrt 与 Zemax 对比脚本                         | [[05_CodeNotes/STACK_simu_code_map]]                         |
| `../work/03_ml_inverse_modeling/ML try/`              | 机器学习  | 光谱特征数据集、Residual MLP、CNN、训练结果和模型文件           | [[05_CodeNotes/STACK_simu_code_map]]                         |
| `../work/04_results_and_datasets/results/`            | 输出    | 根目录结果图、CSV、FSP 和对比输出                         | [[04_Experiments/Simulation_Reports/Root_Simulation_Report]] |
| `../work/04_results_and_datasets/0614/`               | 输出    | 2026-06-14 前后历史实验结果                          | [[04_Experiments/Legacy_0614/仿真结果与代码总结]]                     |
| `../work/05_reference_materials/03_Common_Docs/`      | 参考材料  | 原始共同说明、材料表和非 Markdown 附件                     | [[02_Literature/Materials/Common_Material_References]]       |
| `../work/06_environment/04_Environment_Config/`       | 环境说明  | conda/pip 环境配置记录                             | [[05_CodeNotes/STACK_simu_code_map]]                         |
| `../work/99_legacy_misc/新建文件夹/`                       | 遗留代码  | 恢复、FFT、裁剪等历史脚本                               | [[05_CodeNotes/STACK_simu_code_map]]                         |
| `01_Projects/Lumerical_Automation_Summary.md`         | 知识页   | Lumerical 自动化工作总结，已放入 wiki                   | [[01_Projects/Lumerical_Automation_Summary]]                 |

## 2026-07-14 高度调制锁相与联合反演

| 路径 | 类型 | 用途 | 知识页 |
|---|---|---|---|
| `../work/01_simulation_models/01_Lumerical_Workflow/main_dynamic_v2.py` | 仿真与信号处理代码 | 生成 StackRT 动态光谱，并提取 1f/2f/3f 的 `X/Y/R/phase` 与 `dIdL_1f` | [[04_Experiments/Simulation_Reports/Height_Modulated_Lockin_Joint_Inversion_Progress_20260714]] |
| `../work/02_analysis_code/tmm_joint_inversion_lockin_v2.py` | 反演代码 | 使用匹配 StackRT 约定的 TMM 执行 I-only、D-only、joint 多起点反演 | [[04_Experiments/Simulation_Reports/Height_Modulated_Lockin_Joint_Inversion_Progress_20260714]] |
| `../work/04_results_and_datasets/dynamic_stackrt_lockin_v2/dynamic_spectra_20260714_161153.npz` | 原始仿真输出 | 新膜栈 `30/10/40/40 nm`、`A=5 nm` 的最终同步动态光谱与锁相数据 | [[04_Experiments/Simulation_Reports/Height_Modulated_Lockin_Joint_Inversion_Progress_20260714]] |
| `../work/04_results_and_datasets/dynamic_stackrt_lockin_v2/single_spectrum_compare_tmm_stackrt/` | 前向验证结果 | 验证 StackRT 与独立 TMM 的单光谱数值约定和闭环误差 | [[04_Experiments/Simulation_Reports/Dynamic_StackRT_TMM_Single_Spectrum_20260713]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_lockin_v2_20260714_152135/` | 小幅值反演结果 | 旧膜栈、`A=1 nm` 的理想小信号三组对照基准 | [[04_Experiments/Simulation_Reports/Height_Modulated_Lockin_Joint_Inversion_Progress_20260714]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_lockin_v2_20260714_165223/` | 最终反演结果 | 新膜栈、`A=5 nm`、幅值口径修正后的 I/D/joint 对照与 multistart 诊断 | [[04_Experiments/Simulation_Reports/Height_Modulated_Lockin_Joint_Inversion_Progress_20260714]] |

## 2026-07-15 无真值起点联合反演 v3

| 路径 | 类型 | 用途 | 知识页 |
|---|---|---|---|
| `../work/02_analysis_code/tmm_joint_inversion_lockin_v3.py` | 反演代码 | 有限幅值 TMM 观测模型、每模式独立差分进化和 32 起点局部精修；真值仅用于拟合后评估 | [[TMM_Joint_Inversion_Lockin_v3_20260715]] |
| `wiki/04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_Lockin_v3_20260715.md` | 存档知识页 | 原 `tmm_joint_inversion_lockin_v3_20260715_112455/` 目录当前缺失；本页保留已核对结论与后续验证计划 | [[TMM_Joint_Inversion_Lockin_v3_20260715]] |

## 2026-07-13 动态 StackRT 单光谱对比

| 路径 | 类型 | 用途 | 知识页 |
|---|---|---|---|
| `../work/01_simulation_models/01_Lumerical_Workflow/main_dynamic_v2.py` | 仿真代码 | 生成 1 mm 空气腔正弦调制的 StackRT 动态反射率序列 | [[04_Experiments/Simulation_Reports/Dynamic_StackRT_TMM_Single_Spectrum_20260713]] |
| `../work/04_results_and_datasets/dynamic_stackrt_lockin_v2/dynamic_spectra_20260708_112955.npz` | 原始仿真输出 | 提供 `t=0`、`L=1000 µm` 的 StackRT 首帧光谱；NPZ 仅保存在 work | [[04_Experiments/Simulation_Reports/Dynamic_StackRT_TMM_Single_Spectrum_20260713]] |
| `../work/04_results_and_datasets/dynamic_stackrt_lockin_v2/single_spectrum_compare_tmm_stackrt/` | 对比结果 | 保存 TMM 复现脚本、CSV/NPZ、误差摘要和对比图 | [[04_Experiments/Simulation_Reports/Dynamic_StackRT_TMM_Single_Spectrum_20260713]] |

## 2026-07-06 增量来源

| 路径 | 类型 | 用途 | 知识页 |
|---|---|---|---|
| `../work/03_ml_inverse_modeling/ML try/Residual MLP/train_residual_mlp_simple_pca_label_uncertainty_v2.py` | 代码 | 人工标签不确定度扫描训练入口，比较 `1.0-3.0 nm` 误差带下的 `more_feature + PCA100` 表现 | [[05_CodeNotes/ML_CodeNotes/Residual_MLP_README]] |
| `../work/03_ml_inverse_modeling/ML try/Residual MLP/residual_mlp_simple_pca_label_uncertainty_v2_20260704_180311/` | 训练输出 | 2026-07-04 标签不确定度扫描结果目录，含 `metrics.json`、汇总表和图像 | [[04_Experiments/ML_Runs/residual_mlp_simple_pca_label_uncertainty_v2_20260704_180311]] |

## 移动状态

- 主要研究资产已按内容移动到 `../work/01_simulation_models/`、`../work/03_ml_inverse_modeling/`、`../work/04_results_and_datasets/` 等目录。
- `work/` 中的知识型 Markdown 已迁移到 `wiki/`；AppleDouble 元数据已改为 `.appledouble` 扩展名。
- 旧分类空壳目录已集中移动到 `../work/99_legacy_misc/empty_legacy_placeholders/`。

## 后续登记规则

新增重要来源时，记录：

- 路径
- 类型：代码、数据、仿真工程、论文、报告、输出、环境说明
- 生成或获得日期
- 对应知识页
- 可信度或状态：草稿、已验证、过时、待复核

## 2026-07-09 ????

| ?? | ?? | ?? | ??? |
|---|---|---|---|
| `../work/02_analysis_code/tmm_inverse_validation_robust.py` | ?? | ???? TMM ????????????????????????????? | [[TMM_StackRT_Inverse_Validation_20260707_20260708]] |
| `../work/02_analysis_code/stackrt_vs_tmm_inverse_validation.py` | ?? | StackRT ???? TMM ????????????? | [[TMM_StackRT_Inverse_Validation_20260707_20260708]] |
| `../work/02_analysis_code/stackrt_vs_tmm_inverse_validation_v2.py` | ?? | ? StackRT ? `Cu` ?????? TMM ??????? mismatch ?? | [[TMM_StackRT_Inverse_Validation_20260707_20260708]] |
| `../work/04_results_and_datasets/tmm_inverse_validation_20260707_153155/` | ???? | ?? forward model ?? TMM ?????? | [[TMM_StackRT_Inverse_Validation_20260707_20260708]] |
| `../work/04_results_and_datasets/tmm_inverse_validation_robust_20260707_203937/` | ???? | ?? realistic ???? robust TMM ???? | [[TMM_StackRT_Inverse_Validation_20260707_20260708]] |
| `../work/04_results_and_datasets/stackrt_vs_tmm_inverse_validation_v2_20260708_021808/` | ???? | ?? `Cu` ?? StackRT vs TMM mismatch ???? | [[TMM_StackRT_Inverse_Validation_20260707_20260708]] |
| `../work/03_ml_inverse_modeling/ML try/Residual MLP/train_residual_mlp_simple_pca_label_uncertainty_v4.py` | ?? | `?10 nm` ????????????????????? | [[04_Experiments/ML_Runs/residual_mlp_simple_pca_label_uncertainty_v4_20260707_011244]] |
| `../work/03_ml_inverse_modeling/ML try/Residual MLP/residual_mlp_simple_pca_label_uncertainty_v4_20260707_011244/` | ???? | `label_uncertainty_v4` ????????????? | [[04_Experiments/ML_Runs/residual_mlp_simple_pca_label_uncertainty_v4_20260707_011244]] |

## 2026-07-12 ????

| ?? | ?? | ?? | ??? |
|---|---|---|---|
| `../work/03_ml_inverse_modeling/ML try/Residual MLP/train_residual_mlp_simple_pca_label_uncertainty_v3.py` | ?? | ? `1.0-3.0 nm` ????????? `uniform_pm` ??? `gaussian_sigma_nm` ????? `more_feature + PCA100` ??? | [[05_CodeNotes/ML_CodeNotes/Residual_MLP_README]] |
| `../work/03_ml_inverse_modeling/ML try/Residual MLP/residual_mlp_simple_pca_label_uncertainty_v3_20260706_160929/` | ???? | 2026-07-06 ???????????????? `metrics.json`?`summary_report.md`?`uncertainty_mae_comparison.csv` ??? | [[04_Experiments/ML_Runs/residual_mlp_simple_pca_label_uncertainty_v3_20260706_160929]] |

## 2026-07-09 ??????

| ??? | ?? | ????? | ?? |
|---|---|---|---|

## 2026-07-09 悉识科技资料

| 路径 | 类型 | 用途 | 知识页 |
|---|---|---|---|
| `02_Literature/悉识科技资料/Acuitik_Products_v2.6_Chinese.pdf` | 厂商产品手册 | NanoSense/NS-20/NS-Micro/NS-HR/EllipSense 的原理、规格和性能口径 | [[03_Methods/Acuitik_NanoSense_measurement_assessment]] |
| `02_Literature/悉识科技资料/回复清华大学的问询.md` | 厂商问询回复 | 多层膜 `~0.5 nm` 精度适用条件、校准和模型约束说明 | [[03_Methods/Acuitik_NanoSense_measurement_assessment]] |
| `02_Literature/悉识科技资料/案例1.pdf` | 应用案例 | 玻璃基底单层/多层膜测量结果，用于判断复杂 stack 风险 | [[03_Methods/Acuitik_NanoSense_measurement_assessment]] |
| `02_Literature/悉识科技资料/案例2.pdf` | 应用案例 | NS-Micro 对 PI-Si 微区膜厚测量的流程、光斑和结果 | [[03_Methods/Acuitik_NanoSense_measurement_assessment]] |

## 2026-07-17 锁相联合反演噪声对比

| 路径 | 类型 | 用途 | 知识页 |
|---|---|---|---|
| `../work/04_results_and_datasets/tmm_joint_inversion_lockin_v3_20260717_152324/` | clean 反演结果 | 无噪声闭环基线 | [[TMM_Joint_Inversion_Noise_Comparison_20260717]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_lockin_v3_20260717_152530/` | low 反演结果 | 低噪声误差对比 | [[TMM_Joint_Inversion_Noise_Comparison_20260717]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_lockin_v3_20260717_154420/` | medium 反演结果 | 中噪声误差对比 | [[TMM_Joint_Inversion_Noise_Comparison_20260717]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_lockin_v3_20260717_161806/` | high 反演结果 | 高噪声误差对比 | [[TMM_Joint_Inversion_Noise_Comparison_20260717]] |
## 2026-07-17 V5 动态噪声消融与角度联合反演

| 路径 | 类型 | 用途 | 知识页 |
|---|---|---|---|
| `../work/01_simulation_models/01_Lumerical_Workflow/main_dynamic_v5.py` | 仿真代码 | 生成含角度、波长、材料、幅值、探测器与组合扰动的 StackRT 动态数据 | [[TMM_Joint_Inversion_V5_Noise_Ablation_20260717]] |
| `../work/02_analysis_code/tmm_joint_inversion_lockin_v4.py` | 反演代码 | 在联合反演中加入 `Angle` 参数并匹配 V5 数据格式 | [[TMM_Joint_Inversion_V5_Noise_Ablation_20260717]] |
| `../work/04_results_and_datasets/dynamic_stackrt_lockin_v5/` | 动态仿真输出 | 保存 V5 各噪声因子/等级的 NPZ、锁相图和 realization JSON | [[TMM_Joint_Inversion_V5_Noise_Ablation_20260717]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_lockin_v4_20260717_182843/` | 消融分析结果 | 汇总单次 realization 下的厚度误差、主导噪声项和优化诊断 | [[TMM_Joint_Inversion_V5_Noise_Ablation_20260717]] |

## 2026-07-17 高速静态光谱反演基准 v1

| 路径 | 类型 | 用途 | 知识页 |
|---|---|---|---|
| `../work/04_results_and_datasets/high_speed_static_spectral_inversion_v1/README.md` | 项目说明 | 记录独立静态光谱反演基准的结构、命令入口和边界条件 | [[04_Experiments/Simulation_Reports/High_Speed_Static_Spectral_Inversion_v1_20260717]] |
| `../work/04_results_and_datasets/high_speed_static_spectral_inversion_v1/report/global_optimizer_comparison.md` | 基准报告 | 汇总多算法精度、Air 阶次命中率和在线延迟统计 | [[04_Experiments/Simulation_Reports/High_Speed_Static_Spectral_Inversion_v1_20260717]] |


## 2026-07-20 V5 I-only 噪声矩阵导出

| 路径 | 类型 | 用途 | 知识页 |
|---|---|---|---|
| `../work/02_analysis_code/tmm_joint_inversion_lockin_v4.py` | 反演代码 | 同一套 V5 反演器在 `I-only` 模式下复跑 19 个噪声 case | [[TMM_Joint_Inversion_V5_I_Only_Noise_Matrix_20260720]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_lockin_v4_20260718_165706/` | joint 结果目录 | 作为 2026-07-18 `joint` 基线，对照 2026-07-20 的 `I-only` 版本 | [[TMM_Joint_Inversion_V5_I_Only_Noise_Matrix_20260720]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_lockin_v4_20260720_222609/` | I-only 结果目录 | 保存 `batch_fit_results.csv`、两张热图和 `noise_and_fit_error_matrix_3.xlsx` | [[TMM_Joint_Inversion_V5_I_Only_Noise_Matrix_20260720]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_lockin_v4_20260720_215149/` | I-only 表格导出目录 | 保存 `noise_and_fit_error_matrix_2.xlsx` 等补充导出文件 | [[TMM_Joint_Inversion_V5_I_Only_Noise_Matrix_20260720]] |


## 2026-07-21 静态 I-only 噪声矩阵 v6

| 路径 | 类型 | 用途 | 知识页 |
|---|---|---|---|
| `../work/01_simulation_models/01_Lumerical_Workflow/main_dynamic_v6.py` | 仿真代码 | 生成 `static_stackrt_v6` 所需的静态 StackRT 光谱、16 个噪声 case 和 realization 元数据 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_I_Only_Noise_Matrix_v6_20260721]] |
| `../work/02_analysis_code/tmm_joint_inversion_lockin_v6.py` | 反演代码 | 针对静态 `I(lambda)` 加 `Angle` 参数执行 `I-only` 反演批处理与矩阵导出 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_I_Only_Noise_Matrix_v6_20260721]] |
| `../work/04_results_and_datasets/static_stackrt_v6/` | 静态仿真输出 | 保存 16 个噪声 case 的 `npz`、dashboard 和 `inversion_manifest.json` | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_I_Only_Noise_Matrix_v6_20260721]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_lockin_v6_20260721_164459/` | I-only 反演结果 | 保存 `batch_fit_results.csv`、`batch_summary.json` 和 `noise_and_fit_error_matrix_4/5.xlsx` | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_I_Only_Noise_Matrix_v6_20260721]] |

## 2026-07-22 高速静态光谱反演基准 v2

| 路径 | 类型 | 用途 | 知识页 |
|---|---|---|---|
| `../work/04_results_and_datasets/high_speed_static_spectral_inversion_v2/README.md` | 项目说明 | 说明 v2 基准的参数维度、搜索空间、运行入口和目标速度口径 | [[04_Experiments/Simulation_Reports/High_Speed_Static_Spectral_Inversion_v2_20260722]] |
| `../work/04_results_and_datasets/high_speed_static_spectral_inversion_v2/report/global_optimizer_comparison.md` | 基准报告 | 汇总 smoke case 下 CMA-ES 与其他全局优化候选的速度对比 | [[04_Experiments/Simulation_Reports/High_Speed_Static_Spectral_Inversion_v2_20260722]] |
| `../work/04_results_and_datasets/high_speed_static_spectral_inversion_v2/benchmark_runs/v2_cma_ipop_verified/` | 验证输出 | 保存已核验的 CMA-ES smoke 结果、`algorithm_summary.csv` 和 `benchmark_metadata.json` | [[04_Experiments/Simulation_Reports/High_Speed_Static_Spectral_Inversion_v2_20260722]] |

## 2026-08-02 知识库例行巡检

- 本轮巡检 `work/` 与 `wiki/`，继续保持 `work/` 只读；确认 `2026-07-30T06:01:55Z` 之后没有新增或更新的 Markdown、README、report、manifest、summary 等说明性来源文件。
- 当前最新活跃来源仍以 `high_speed_static_spectral_inversion_v2/`、`static_stackrt_v6/`、`tmm_joint_inversion_lockin_v6_20260721_164459/` 为主；`tmm_joint_inversion_lockin_v3_20260715_112455/` 继续仅按知识页存档口径处理，不恢复为活跃 `work/` 来源。
- wiki 巡检结果：本地图片嵌入核对 `1` 项，失效 `0`；显式记录的已知缺失来源仍仅限 v3 历史结果目录，其余本轮未发现需要立即修复的新失效引用。

## 2026-08-05 知识库例行巡检

- 本轮巡检 `work/` 与 `wiki/`，继续保持 `work/` 只读；确认自 `2026-08-02T06:01:55Z` 之后没有新增 README、report、manifest、summary、说明性 Markdown 或需要新建知识页的结果说明文件。
- 当前最新活跃来源仍以 `high_speed_static_spectral_inversion_v2/`、`static_stackrt_v6/`、`tmm_joint_inversion_lockin_v6_20260721_164459/` 为主；`tmm_joint_inversion_lockin_v3_20260715_112455/` 继续仅按知识页存档口径处理，不恢复为活跃 `work/` 来源。
- 本轮核验：新增说明性来源 `0`；精确核对当前活跃来源 `3/3` 存在；已知显式缺失来源仍仅 `tmm_joint_inversion_lockin_v3_20260715_112455/` 这一项；wiki 本地图片嵌入失效 `0`。

## 2026-08-08 v7 物理光谱噪声链

| 路径 | 类型 | 用途 |
|---|---|---|
| ../work/01_simulation_models/01_Lumerical_Workflow/noise_config_v7.json | 配置 | 统一采集、噪声和拟合参数 |
| ../work/01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py | 核心代码 | TMM、潜变量和测量链 |
| ../work/01_simulation_models/01_Lumerical_Workflow/main_dynamic_v7.py | 生成代码 | StackRT/TMM、NPZ、truth 和 dashboard |
| ../work/02_analysis_code/tmm_noise_inversion_v7.py | 反演代码 | 三种拟合模式和真值隔离 |
| ../work/04_results_and_datasets/noise_monte_carlo_v7_20260808_125149/ | 正式结果 | 360 次 Monte Carlo |
| ../work/04_results_and_datasets/noise_sensitivity_v7_20260808_130101/ | 正式结果 | 235 次灵敏度 |
| ../work/04_results_and_datasets/reference_comparison_v7_20260808_130835/ | 正式结果 | 100 次参考对照 |

三个 runner 的中文报告模板及全部既有 v7 报告已修复为 UTF-8。正式数值证据以 CSV、manifest、truth JSONL 和 NPZ 为准。

## 2026-08-12 v8 单帧静态六参数反演

| 路径 | 类型 | 用途 | 知识页 |
|---|---|---|---|
| `../work/01_simulation_models/01_Lumerical_Workflow/main_v8.py` | 仿真代码 | 生成 `static_stackrt_v8` 单帧静态光谱与噪声 case | [[TMM_Static_Single_Frame_V8_20260812]] |
| `../work/01_simulation_models/01_Lumerical_Workflow/problem.txt` | 说明文件 | 记录 v7/v8 物理噪声链与拟合重构需求 | [[03_Methods/Simulation/physical_spectral_noise_pipeline_v7]] |
| `../work/01_simulation_models/01_Lumerical_Workflow/prompt.txt` | 说明文件 | 记录任务拆解、方法边界与实现提示 | [[03_Methods/Simulation/physical_spectral_noise_pipeline_v7]] |
| `../work/02_analysis_code/tmm_joint_inversion_v8.py` | 反演代码 | 执行 `Air + 4 层膜厚 + Angle` 六参数单帧反演 | [[TMM_Static_Single_Frame_V8_20260812]] |
| `../work/02_analysis_code/tmm_compare_L_P_MAP.py` | 对比代码 | 比较 `L_theta`、`P_fixed`、`P_theta_MAP` 三种参数化 | [[TMM_Static_Single_Frame_V8_20260812]] |
| `../work/04_results_and_datasets/static_stackrt_v8_20260811_142049/` | 静态仿真输出 | 提供 `L/P/MAP` 参数化对比所用输入数据 | [[TMM_Static_Single_Frame_V8_20260812]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_lockin_v8_20260811_144205/` | 反演结果 | 首轮 v8 统计，目录口径显示 `811/811` 成功 | [[TMM_Static_Single_Frame_V8_20260812]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_lockin_v8_20260812_094452/` | 反演结果 | 复核后 v8 统计，按更严格收敛口径保留 `796/811` | [[TMM_Static_Single_Frame_V8_20260812]] |
| `../work/04_results_and_datasets/tmm_compare_L_P_MAP_v1_final_20260812_113857/` | 参数化对比结果 | 汇总 `L/P/MAP` 的成功率、误差与耗时 | [[TMM_Static_Single_Frame_V8_20260812]] |

## 2026-08-12 知识回流摘要

- 本轮巡检 `work/` 与 `wiki/`，继续保持 `work/` 只读；新增说明性来源集中在 v8 单帧静态六参数反演以及 `L/P/MAP` 参数化对比。
- 已新增知识页 `TMM_Static_Single_Frame_V8_20260812`，明确把 v8 记为“参数化与口径诊断页”，而不是正式精度基线。
- `problem.txt`、`prompt.txt` 与 `tmm_compare_L_P_MAP_latest.txt` 共同指出三项高优先级问题：`fit.stride=5`、反演端缺 `ILS`、`theta_deg` 定义变化。

## 2026-08-15 知识库例行巡检

- 本轮确认自 `2026-08-12T14:00:55+08:00` 之后，`work/` 中没有新增 README、report、manifest、summary、说明性 Markdown 或新的结果说明页需要回流。
- 复核 v8 相关来源路径时，发现知识层里沿用了旧脚本名 `tmm_joint_inversion_lockin_v8.py`；当前 `work/02_analysis_code/` 中实际存在的是 `tmm_joint_inversion_v8.py`，本轮已统一修正 wiki 引用。
- 本轮未发现需要立即修复的本地图片死链；显式活跃来源仍以 v2、v6、v7、v8 及其对应知识页为主。

## 2026-08-18 v9 单帧静态六参数反演

| 路径 | 类型 | 用途 | 知识页 |
|---|---|---|---|
| `../work/01_simulation_models/01_Lumerical_Workflow/main_v9.py` | 仿真代码 | 生成 `static_stackrt_v9` 单帧静态长腔光谱与噪声 case | [[TMM_Static_Single_Frame_V9_20260817]] |
| `../work/02_analysis_code/tmm_joint_inversion_v9.py` | 反演代码 | 执行 `1 mm Air + 4 层膜厚 + Angle` 六参数单帧反演 | [[TMM_Static_Single_Frame_V9_20260817]] |
| `../work/04_results_and_datasets/static_stackrt_v9_20260817_175345/` | 静态仿真输出 | 提供 v9 正式批量反演所用输入数据 | [[TMM_Static_Single_Frame_V9_20260817]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_v9_20260817_182044/` | 反演结果 | 汇总 `901` 条单帧谱在 `1 mm` 腔上的正式统计 | [[TMM_Static_Single_Frame_V9_20260817]] |
| `../work/04_results_and_datasets/v8_v9_result_comparison_20260818/` | 结果对比报告 | 解释 `v8` 与 `v9` 的结构性差异、可比性边界与误差来源 | [[TMM_Static_Single_Frame_V9_20260817]] |

## 2026-08-18 知识回流摘要

- 本轮巡检 `work/` 与 `wiki/`，继续保持 `work/` 只读；确认自 `2026-08-15` 之后新增的说明性来源集中在 v9 单帧静态长腔反演和 `v8/v9` 结构性对比报告。
- 已新增知识页 `TMM_Static_Single_Frame_V9_20260817`，把 `v9` 记为“长腔 + 校正轴建模”的诊断页，而不是直接视为对 `v8` 的单数字升级结论。
- 本轮核验：新增说明性来源 `5`；wiki 本地图片嵌入核对 `16` 项、失效 `0`；显式 Markdown 路径引用未发现新的失效项。

## 2026-08-18 v9 噪声等级设置依据

| 路径 | 类型 | 用途 | 知识页 |
|---|---|---|---|
| `../work/01_simulation_models/01_Lumerical_Workflow/main_v9.py` | 仿真代码 | 提供 v9 当前 low/medium/high 噪声值、80%–100% 幅度抽样及噪声作用位置 | [[03_Methods/Simulation/V9_Noise_Level_Selection_Basis_20260818]] |
| `../work/01_simulation_models/01_Lumerical_Workflow/prompt.txt` | 需求说明 | 记录物理噪声 pipeline、可调等级和 Monte Carlo 的原始目标 | [[03_Methods/Simulation/V9_Noise_Level_Selection_Basis_20260818]] |
| `../work/04_results_and_datasets/static_stackrt_v9_20260817_175345/simulation_manifest.json` | 数据清单 | 固化正式 v9 数据集实际采用的噪声等级和 hard limit | [[03_Methods/Simulation/V9_Noise_Level_Selection_Basis_20260818]] |
| `../work/04_results_and_datasets/v8_v9_result_comparison_20260818/v8_v9_detailed_comparison_report.md` | 对比报告 | 提供 1 mm 腔对 calibration residual 的实测敏感度背景 | [[03_Methods/Simulation/V9_Noise_Level_Selection_Basis_20260818]] |

## 2026-08-18 光谱仪分辨率与准确度对比

| 路径 | 类型 | 用途 | 知识页 |
|---|---|---|---|
| `../work/01_simulation_models/01_Lumerical_Workflow/main_v9.py` | 仿真代码 | 提供当前 450–580 nm、1 mm 腔及 V9 波长误差口径 | [[03_Methods/Simulation/Spectrometer_Resolution_Accuracy_Comparison_20260818]] |
| Yokogawa、Thorlabs、Avantes、Ocean Optics、Hamamatsu、Bristol、Anritsu 官方产品页和数据表 | 厂家规格 | 对比分辨率、波长准确度、覆盖波段及光源适用类型 | [[03_Methods/Simulation/Spectrometer_Resolution_Accuracy_Comparison_20260818]] |

## 2026-08-21 v9 follow-up 修复链

| 路径 | 类型 | 用途 | 知识页 |
|---|---|---|---|
| `../work/04_results_and_datasets/static_stackrt_v9_20260819_121305/` | 静态仿真输出 | 提供 301 条单帧谱、噪声清单和 `Air=100.0` 的 manifest 口径，供后续三轮 v9 反演复核 | [[TMM_Static_Single_Frame_V9_20260817]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_v9_20260819_122421/analysis_report.md` | 诊断报告 | 第一轮 follow-up，暴露 `~9e5 nm` 级 Air 偏差和全局 boundary 命中，适合作为合同/单位失配证据 | [[TMM_Static_Single_Frame_V9_20260817]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_v9_20260819_133311/analysis_report.md` | 诊断报告 | 第二轮 follow-up，误差显著回落到 `10-100 nm` 量级，但 clean 与多类 case 仍不稳定 | [[TMM_Static_Single_Frame_V9_20260817]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_v9_20260819_142454/analysis_report.md` | 诊断报告 | 第三轮 follow-up，clean 与 axis/thermal case 基本修回，但 `combined`、`absolute_accuracy` 与长运行时仍是主要风险 | [[TMM_Static_Single_Frame_V9_20260817]] |

## 2026-08-21 知识回流摘要

- 本轮巡检 `work/` 与 `wiki/`，继续保持 `work/` 只读；确认自 `2026-08-18` 之后新增的说明性来源集中在 `static_stackrt_v9_20260819_121305/` 及其对应的三轮 `tmm_joint_inversion_v9_20260819_*` 分析报告。
- 本轮未发现新的显式 `../work/...` 文件死链，也未发现新的 wiki 本地图片死链；显式失效计数均为 `0`。
- 已把 `2026-08-19` 这批结果登记为 `v9` follow-up 修复链，而不是单独的新实验家族；当前最可信的收敛点是 `tmm_joint_inversion_v9_20260819_142454/`，但是否升级为正式参考结果仍待人工确认。

## 2026-08-24 ???????

- ???? `work/` ? `wiki/`????? `work/` ?????? `2026-08-21` ?????? README?report?manifest?summary ???? Markdown ????????
- ?????????? v8?v9 follow-up?v7 ????????
- ????????????? `16` ???? `0`?????????????????
- ?????????????
  - `static_stackrt_v9_20260819_121305/simulation_manifest.json` ? `Air=100.0` ??`1 mm` ?? v9???????
  - `tmm_joint_inversion_v9_20260819_142454/` ??????? v9 ????
  - ????????? UTF-8 ??

## 2026-08-26 V10 GPU ????

| ?? | ?? | ?? | ??? |
|---|---|---|---|
| `../work/01_simulation_models/01_Lumerical_Workflow/main_v10.py` | ???? | ?? V10 ? reported axis?true pixel center?QE ? Gaussian ILS ???? | [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]] |
| `../work/02_analysis_code/tmm_joint_inversion_v10.py` | ???? | formal V10 ??????? `full_ils` / `fast_no_ils` ?? | [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]] |
| `../work/04_results_and_datasets/static_stackrt_v10_20260825_232804/simulation_manifest.json` | ???? | ?? V10 ????????? `Air=100.0` ?? | [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]] |

## 2026-08-26 V9 ????????????

| ?? | ?? | ?? | ??? |
|---|---|---|---|
| `../work/01_simulation_models/01_Lumerical_Workflow/main_v9.py` | ???? | ???????? `Air=100.0` v9 ???? | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Fit_Bandwidth_Comparison_V9_20260826]] |
| `../work/04_results_and_datasets/static_stackrt_v9_20260826_111637/simulation_manifest.json` | ???? | ?? 11 ? realization ? `Air=100.0` ?????? | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Fit_Bandwidth_Comparison_V9_20260826]] |
| `../work/04_results_and_datasets/tmm_fit_bandwidth_comparison_v9_20260826_122414/analysis_report.md` | ???? | ?????? Air?film?Angle ????? RMSE ?? | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Fit_Bandwidth_Comparison_V9_20260826]] |
| `../work/04_results_and_datasets/tmm_fit_bandwidth_comparison_v9_20260826_122414/analysis_manifest.json` | ???? | ????????????? `source_files_modified=false` | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Fit_Bandwidth_Comparison_V9_20260826]] |

## 2026-08-30 V10 GPU ??????

| ?? | ?? | ?? | ??? |
|---|---|---|---|
| `../work/02_analysis_code/gpu_acc/PHASE0_PHASE1_README.md` | ???? | strict TMM ???????????? | [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]] |
| `../work/02_analysis_code/gpu_acc/PHASE2_README.md` | ???? | strict ILS / spectrometer response GPU ??? | [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]] |
| `../work/02_analysis_code/gpu_acc/PHASE3_README.md` | ???? | ??? B=13 batch Jacobian | [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]] |
| `../work/02_analysis_code/gpu_acc/PHASE3_IDENTIFIABILITY_README.md` | ???? | Air-Angle ????? near-zero angle sweep ?? | [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]] |
| `../work/02_analysis_code/gpu_acc/PHASE4_README.md` | ???? | ? NPZ GPU local optimizer ?? | [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]] |
| `../work/02_analysis_code/gpu_acc/PHASE5_README.md` | ???? | formal V10 local-fit GPU ?? | [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]] |
| `../work/02_analysis_code/gpu_acc/PHASE3_DIAGNOSTICS_FREEZE_MANIFEST.json` | ???? | ?? Phase 4 ??? Phase 3 ? response/Jacobian/diagnostics ?? | [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]] |
| `../work/02_analysis_code/gpu_acc/PHASE5_FREEZE_MANIFEST.json` | ???? | ?? Phase 5 formal V10 GPU ????? hash ? stop rule | [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]] |
| `../work/02_analysis_code/gpu_acc/cluster_runs/1482539/phase4_result_summary.md` | ???? | ?? Phase 4 ? NPZ `FAIL`?`16.54x` warm speedup ????? | [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]] |
| `../work/02_analysis_code/gpu_acc/cluster_runs/1484628/phase5_10npz_summary.md` | ???? | ?? Phase 5 ?? 10 ? NPZ `PASS` ? `39.89x` ???? | [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]] |
| `../work/02_analysis_code/gpu_acc/cluster_runs/1490550/phase6_401npz_summary.md` | ???? | ?? Phase 6 ?? `401/401` ???`380/401` ??? `21/401` formal non-convergence | [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]] |
| `../work/02_analysis_code/gpu_acc/cluster_runs/1485000/phase6_case46_cpu_gpu_diagnostic.json` | ???? | ?? case46 ? GPU-only convergence difference | [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]] |

## 2026-09-01 V12 StackRT 固定角度 GPU

| 来源 | 类型 | 用途 | 对应页面 |
|---|---|---|---|
| `../work/01_simulation_models/01_Lumerical_Workflow/main_v12.py` | 数据生成代码 | 独立测角 `b=a+e`，clean=0 deg，非 clean=0.1–0.2 deg | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V12_StackRT_Fixed_Angle_20260901]] |
| `../work/02_analysis_code/tmm_joint_inversion_v12.py` | CPU 解算代码 | Angle 固定、五参数 strict full-ILS、边界软惩罚与候选排序 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V12_StackRT_Fixed_Angle_20260901]] |
| `../work/02_analysis_code/gpu_acc/v12_optimizer/` | GPU 解算代码 | CuPy B=40 global、B=11 local、六参数诊断 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V12_StackRT_Fixed_Angle_20260901]] |
| `../work/04_results_and_datasets/static_stackrt_v12_20260901_010407/simulation_manifest.json` | StackRT 数据清单 | API backend、401 NPZ、450–580 nm、无失败 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V12_StackRT_Fixed_Angle_20260901]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_v12_stackrt_450_580_gpu_job1525880_20260901/results/v12_fixed_angle_gpu_results.json` | 正式 GPU 结果 | job 1525880，401/401 closure PASS | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V12_StackRT_Fixed_Angle_20260901]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_v12_stackrt_450_580_gpu_job1525880_20260901/results/v12_stackrt_450_580_analysis.json` | 分析结果 | 边界、条件数、误差传播、分组及 TMM 工程对照 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V12_StackRT_Fixed_Angle_20260901]] |

## 2026-09-05 V13–V15 nuisance、宽波段与双角度

| 来源 | 类型 | 用途 | 对应页面 |
|---|---|---|---|
| `../work/02_analysis_code/gpu_acc/v13_optimizer/` | GPU 解算代码 | 单 nuisance MAP 与 16 帧对比 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V13_V15_Progress_20260905]] |
| `../work/02_analysis_code/gpu_acc/v14_stage1/` | GPU 解算代码 | 220–580 至 200–800 nm 波段消融 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V13_V15_Progress_20260905]] |
| `../work/02_analysis_code/gpu_acc/v15_optimizer/` | GPU 解算代码 | EQ-99X、宽波段与双角度 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V13_V15_Progress_20260905]] |
| `../work/04_results_and_datasets/tmm_joint_inversion_v13_multiframe_gpu_job1546142_20260904/results/v13_multiframe_summary.md` | 结果摘要 | 单帧、平均谱、联合 16 帧对比 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V13_V15_Progress_20260905]] |
| `../work/04_results_and_datasets/tmm_band_sensitivity_v14_stage1_220_580_to_200_800_20260904/v14_stage1_analysis.md` | 结果分析 | V14 五档嵌套波段配对比较 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V13_V15_Progress_20260905]] |
| `../work/04_results_and_datasets/v15_eq99x_stage1_stage3_analysis_20260905_1325/v15_eq99x_stage1_stage3_analysis_zh.md` | 综合分析 | V15 Stage 1/3、200–800 与双角度结论 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V13_V15_Progress_20260905]] |

审计说明：本轮从活跃来源表移除了 3 条当前工作树中不存在的 V9/V10 文件引用；Acuitik 的 3 个失效图片嵌入改为历史缺失说明，没有恢复或修改 `work/`。

## 2026-09-06 V16 非零多角度与等带宽信息量

| 来源 | 类型 | 用途 | 对应页面 |
|---|---|---|---|
| `../work/02_analysis_code/gpu_acc/v16_optimizer/` | GPU 代码 | 非零角设计、双角联合反演、长波与等带宽 Jacobian 信息分析 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V16_Nonzero_Angle_Band_Information_20260906]] |
| `../work/04_results_and_datasets/v16_eq99x_stage3_nonzero_angle_design_20260905_235007/v16_stage3_angle_design.md` | 角度设计 | 0.02°–0.20° 网格、45 对组合、9 个扰动场景 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V16_Nonzero_Angle_Band_Information_20260906]] |
| `../work/04_results_and_datasets/v16_eq99x_nonzero_stage3_remote_collected/` | 正式 GPU 结果 | jobs 1558779/1558780，两个波段单角/双角对照 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V16_Nonzero_Angle_Band_Information_20260906]] |
| `../work/04_results_and_datasets/v16_eq99x_nonzero_stage3_longwave_analysis_20260906_1130/v16_stage3_longwave_analysis_zh.md` | 综合分析 | V16 Stage 3 与长波信息结论 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V16_Nonzero_Angle_Band_Information_20260906]] |
| `../work/04_results_and_datasets/v16_stage1b_longwave_information_gpu_job1559755_20260906/results/v16_stage1b_longwave_information_results.json` | 探索性结果 | 固定 0.02° 的 300–800 至 600–800 嵌套窗口 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V16_Nonzero_Angle_Band_Information_20260906]] |
| `../work/04_results_and_datasets/v16_stage1c_equal_bandwidth_v15_angles_gpu_job1559816_20260906/results/v16_stage1c_equal_bandwidth_v15_angles_analysis_zh.md` | 正式信息分析 | V15 逐 NPZ 固定角、五个 200 nm 等带宽窗口 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V16_Nonzero_Angle_Band_Information_20260906]] |

## 2026-09-06 V17 单角度 combined typical 消融

| 来源 | 类型 | 用途 | 对应页面 |
|---|---|---|---|
| `../work/01_simulation_models/01_Lumerical_Workflow/main_v15.py` | 正式生成基线 | EQ-99X、单角度独立测量合同与 StackRT 数据生成 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V17_200_600_Single_Angle_Ablation_20260906]] |
| `../work/02_analysis_code/gpu_acc/v17_optimizer/` | V17 代码 | combined typical 配对消融与 200–600 nm GPU 反演 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V17_200_600_Single_Angle_Ablation_20260906]] |
| `../work/04_results_and_datasets/v17_combined_typical_ablation_gpu_job1560960_20260906/results/v17_ablation_analysis_zh.md` | 正式消融结果 | 100 例 paired ablation 的 Air 与膜厚主导项分析 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V17_200_600_Single_Angle_Ablation_20260906]] |
| `../work/04_results_and_datasets/v17_combined_typical_ablation_50pairs_gpu_job1561252_20260906/results/v17_ablation_50pairs_analysis_zh.md` | 50 对正式消融结果 | 500 次拟合合并分析与主导项区间复核 | [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V17_200_600_Single_Angle_Ablation_20260906]] |

## 2026-09-07 V10–V17 误差等级统一定义

| 来源 | 类型 | 用途 | 对应页面 |
|---|---|---|---|
| `../work/01_simulation_models/01_Lumerical_Workflow/main_v10.py` | 物理噪声内核 | 四档 NOISE_LEVELS、幅值抽样、波长轴误差分解 | [[03_Methods/Simulation/V10_V17_Noise_Level_Definitions_20260907]] |
| `../work/01_simulation_models/01_Lumerical_Workflow/main_v15.py` | V17 数据生成入口 | EQ-99X、独立测角及 V10 噪声内核封装 | [[03_Methods/Simulation/V10_V17_Noise_Level_Definitions_20260907]] |
| `../work/04_results_and_datasets/static_stackrt_v17_joint_calibration_angle_50pairs_20260907_010532/simulation_manifest.json` | 正式配置清单 | V17 reduced combined typical 的标定残差与测角设置 | [[03_Methods/Simulation/V10_V17_Noise_Level_Definitions_20260907]] |

## 2026-09-08 V1–V18 配置总览与 V18 combined in_spec

| 来源 | 类型 | 用途 | 对应页面 |
|---|---|---|---|
| `../work/01_simulation_models/01_Lumerical_Workflow/` | 生成代码 | V1–V15 生成器入口 | [[03_Methods/Simulation/TMM_StackRT_V1_V18_Configuration_Overview_20260908]] |
| `../work/02_analysis_code/` | CPU 解算 | lock-in V2–V6、静态 V8–V12 | [[03_Methods/Simulation/TMM_StackRT_V1_V18_Configuration_Overview_20260908]] |
| `../work/02_analysis_code/gpu_acc/` | GPU 代码 | V9 GPU 至 V18 optimizer | [[03_Methods/Simulation/TMM_StackRT_V1_V18_Configuration_Overview_20260908]] |
| `../work/02_analysis_code/gpu_acc/v18_optimizer/V18_FREEZE_MANIFEST.json` | 冻结清单 | V18 合同与哈希 | [[03_Methods/Simulation/TMM_StackRT_V1_V18_Configuration_Overview_20260908]] |
| `../work/04_results_and_datasets/v18_combined_in_spec_50_gpu_job1566102_20260907/results/v18_combined_in_spec_results.json` | 正式结果 | V18 配置、统计、closure | [[CURRENT_SIMULATION_TASK]] |

V7 历史源码当前不存在，只按知识页记录，不列为可直接复现来源。

## 2026-09-12 当前项目上下文、wavelength nuisance 与角度结论

| 来源 | 用途 | 对应知识页 |
|---|---|---|
| `../work/04_results_and_datasets/v18_combined_in_spec_50_gpu_job1566102_20260907/results/v18_combined_in_spec_results.json` | V18 combined in_spec 50-realization 基线 | [[CURRENT_SIMULATION_TASK]] |
| `../work/04_results_and_datasets/v19_wavelength_nuisance_50_gpu_job1569717_20260908/results/v19_wavelength_nuisance_analysis_zh.md` | baseline/profile/oracle wavelength 配对结果与过拟合诊断 | [[CURRENT_SIMULATION_TASK]] |
| `../work/04_results_and_datasets/v20_independent_pool_marginalized_50_gpu_job1572914_20260909/results/v20_independent_pool_analysis_zh.md` | 独立 residual pool 方法验证与 ESS 限制 | [[CURRENT_SIMULATION_TASK]] |
| `../work/04_results_and_datasets/static_stackrt_v18_angle_sweep_200_600_in_spec_50_20260911_121512/analysis/v18_angle_sweep_analysis_zh.md` | 0.1°–1.5° measured-angle 扫描 | [[CURRENT_SIMULATION_TASK]] |
| `../work/04_results_and_datasets/static_stackrt_v18_angle_sweep_200_600_in_spec_50_20260911_121512/oracle_angle/analysis/v18_oracle_angle_comparison_zh.md` | true-angle 对照，区分光学灵敏度与测角误差传播 | [[CURRENT_SIMULATION_TASK]] |
| `../work/02_analysis_code/gpu_acc/v18_optimizer/`、`v19_optimizer/`、`v20_optimizer/` | 当前基线与 wavelength nuisance GPU 实现 | [[CURRENT_SIMULATION_TASK]] |

## 2026-09-14 相对倾斜与标准谱标定验证

用户明确要求执行新的仿真／算法验证，故以下脚本与诊断结果新增于独立 work 路径；原 CURRENT 基线及 V18–V20 未覆盖。报告区分项目事实、文献事实、新计算与推断，不将局部近似验证作为真实系统精度。

| 来源 | 用途 | 对应知识页 |
|---|---|---|
| `../work/02_analysis_code/metrology_validation_20260914.py` | 低参考反射率平行 TMM、楔形空间平均、50 组标准谱标定及材料局部诊断 | [[04_Experiments/Simulation_Reports/Metrology_Tilt_Reference_Calibration_Validation_20260914]] |
| `../work/02_analysis_code/metrology_wedge_fits_20260914.py` | 20 组相对倾斜／测角偏差／ROI 中心偏移非线性控制 | 同上 |
| `../work/02_analysis_code/metrology_information_20260914.py` | 已知／未知标准光程、联合材料参数、几何高度与已知变化量预算 | 同上 |
| `../work/02_analysis_code/metrology_transfer_budget_20260914.py` | 7 种确定性剩余波长误差／通道漂移的结构投影 | 同上 |
| `../work/04_results_and_datasets/metrology_validation_20260914_full50/` | 220 个模式级结构拟合、50 组材料局部诊断、标定曲线、图像、数值检查及哈希 manifest | 同上 |
| `../work/04_results_and_datasets/metrology_validation_20260914_wedgefits/` | 楔形拟合逐例 JSON／CSV、Jacobian 检查及 manifest | 同上 |
| `../work/04_results_and_datasets/metrology_validation_20260914_information/`、`metrology_validation_20260914_transfer/` | 局部可辨识性、环境外的几何／尺度／漂移误差预算 | 同上 |

## 2026-09-15 无绝对标准样品的三层高度可辨识性验证

本轮按用户明确要求新增代码与仿真输出，保留 CURRENT 基线和原 TMM/ILS 源文件。不使用标准薄膜样品；结果为有界不确定度下的反例与有限预算搜索，不是新生产精度基线。

| 来源 | 用途 | 对应知识页 |
|---|---|---|
| `../work/02_analysis_code/height_identifiability_20260915/` | 同一 strict TMM/ILS 平台、CPU 批量闭合、全 bounds 搜索、双端反例、条件 profile 检查与审计 | [[04_Experiments/Simulation_Reports/Height_Identifiability_Validation_20260915]] |
| `../work/04_results_and_datasets/height_identifiability_20260915_inputs/` | 输入光谱轴、探测器 sigma、明示参数范围、网格误差与 GPU 调度记录 | 同上 |
| `../work/04_results_and_datasets/height_identifiability_20260915_cpu_full/`、`height_identifiability_20260915_geometry_search/` | 16 次全局搜索、37,064 组候选、局部 SVD 与预算停止记录 | 同上 |
| `../work/04_results_and_datasets/height_identifiability_20260915_structure_guarded/`、`height_identifiability_20260915_material_guarded/`、`height_identifiability_20260915_composite_guarded/` | 三档网格均通过的最终参数对及每对 20,001 点全谱残差 | 同上 |
| `../work/04_results_and_datasets/height_identifiability_20260915_gauge_curve/` | 8.981324 nm 连续同谱高度曲线与 51 点直接复核 | 同上 |
| `../work/04_results_and_datasets/height_identifiability_20260915_report/` | 最终三层参数表、36 条反例／候选索引、70 次覆盖检查、图像与完整审计入口 | 同上 |

特别保留失败门槛：材料单谱网格加密检查未通过预设 rho<0.1；最终反例另外通过三档网格 rho≤2。第二层 10 次覆盖检查仅 4 次有效、第三层 10 次仅 8 次有效；不以筛选后的覆盖比例认证 95% 区间。几何模型为局部平行腔强度平均，不是完整有限孔径楔形光场。

## 2026-09-16 100 μm 参考腔实验光学架构设计

本轮为实验系统设计研究与标量预算核算，不是新的生产仿真或样机性能认证；原模型、CURRENT 和历史数据保持不变。

| 来源 | 用途 | 对应知识页 |
|---|---|---|
| `CURRENT_SIMULATION_TASK.md`、`04_Experiments/Simulation_Reports/Height_Identifiability_Validation_20260915.md` | 当前基线及无标准 wafer 的几何/波长退化；不重新推导已完成工作 | [[04_Experiments/Optical_Architecture_Design_20260916]] |
| `../work/02_analysis_code/tmm_joint_inversion_v10.py`、`../work/02_analysis_code/height_identifiability_20260915/model.py` | 核对 nref=5.8284、参考介质内角度、原 TMM/ILS 合同 | 同上 |
| Thurner 博士论文及实际系统论文、attocube 专利、EQ-99X、ZYGO、NIST、UV 光纤实验和光谱仪原始资料 | 真实器件/头型/标定方法证据；每项链接和适用边界保存在设计报告 | 同上 |
| `04_Experiments/Optical_Architecture_Calculations_20260916.md` | 源尺寸—角谱、楔形、FSR/ILS、反射率、Gaussian 回耦、气体/机械/通量/RSS 的可执行标量复算及保护哈希 | [[04_Experiments/Optical_Architecture_Calculations_20260916]] |

推荐自由空间 reference-flat 首代 MVP；明确旧 50% 抽象参考与裸熔石英不同、0.1° 必须区分参考介质内/真实腔内、局部平行度不能由台面姿态独立认证。光纤传输可行性与全带单模参考腔可行性分开；所有纳米误差预算均为验收目标，非已达性能。

## 2026-09-21 自由空间参数化机械设计：阶段一

| 来源 | 用途 | 对应知识页 |
|---|---|---|
| `04_Experiments/Optical_Architecture_Design_20260916.md` 及用户本轮澄清 | 自由空间基线；300 mm 整片仅局部测量；独立 10–100 Pa 目标；暂不设计硅片装夹装卸 | [[04_Experiments/FreeSpace_CAD_v001_Stage01_Requirements_20260921]] |
| `../work/01_simulation_models/04_Mechanical_CAD/free_space_v001/stage01/parameters.json` | 区分已确认、报告目标、骨架暂定值和未知几何；非实体模型 | 同上 |
| `../work/01_simulation_models/04_Mechanical_CAD/free_space_v001/stage01/unresolved_parameters.csv` | 33 项未知参数、证据需求及设计影响；不是采购规格 | 同上 |

## 2026-09-22 自由空间机械设计：阶段二标准器件候选

| 来源 | 用途 | 对应知识页 |
|---|---|---|
| 用户最新约束：单点无XY、相对RF高度、理想名义装配、后续装配文件 | 收窄选型范围；不覆盖v001和原报告 | [[04_Experiments/FreeSpace_CAD_v002_Stage02_Selection_20260922]] |
| `../work/01_simulation_models/04_Mechanical_CAD/free_space_v002/stage02/component_sources.csv` | 官方来源、候选比较、接口尺寸、行程/载荷/口径、证据和采购风险；非采购放行 | 同上 |
| 同目录 `parameters.json`、`unresolved_parameters.csv`、`verification.json` | 名义参数、21项未知、已执行表格检查与标量核算；未做实体/追迹/碰撞 | 同上 |
| 同目录 `evidence/` 四份厂家PDF | EQ-99X当前规格、Newport OAP背孔与UPA2图、LTB旧版PDF配置冲突证据；原厂STEP未取得 | 同上 |

## 2026-09-22 自由空间机械设计：阶段四参数化实体

| 来源 | 用途 | 对应知识页 |
|---|---|---|
| `../work/01_simulation_models/04_Mechanical_CAD/free_space_v003/stage04/` | CadQuery 参数、独立自制件模块、商业代理/官方STEP载入接口、坐标装配与复现入口 | [[04_Experiments/FreeSpace_CAD_v003_Stage04_Modeling_20260922]] |
| 同目录 `outputs/20260922T032941Z_f99f41/` | 最终62实例总装/9实体测量头AP214 STEP、GLB、局部STEP、接口清单、验证与预览；不属于加工放行 | 同上 |
| 同构建 `validation.json`、`unit_test_results.txt`、`assembly_manifest.json` | 7测试通过、名义代理零干涉、STEP回读与参数回归证据；不代表真实接口或真空/光学认证 | 同上 |
| 同构建 `unresolved_parameters.csv`、`unresolved_interfaces.json` | 21项历史待确认加18项代理参数；商业基准、密封和自由空间入口仍未闭合 | 同上 |

## 2026-09-22 v004 STEP 光路辅助实体

| 来源 | 用途 | 对应知识页 |
|---|---|---|
| `../work/01_simulation_models/04_Mechanical_CAD/free_space_v004/stage04_beam_paths/` | 保留 v003 名义装配，新增绿色入射/红色 wafer 返回中心线和方向箭头；可重复导出 | [[04_Experiments/FreeSpace_CAD_v004_BeamPaths_20260922]] |
| 同目录 `outputs/20260922T090859Z_718bd9/` | 完整87实体、展示76实体、纯光路25实体STEP，回读检查及节点清单；不代表完整宽带光束追迹 | 同上 |

## 2026-09-22 v005 光束状态与光谱仪内部功能模型

| 来源 | 用途 | 对应知识页 |
|---|---|---|
| `../work/01_simulation_models/04_Mechanical_CAD/free_space_v005/beam_states/` | 外部OAP/界面几何光线、光束凸包与接收接受锥；厂家拓扑约束的谱仪内部代理 | [[04_Experiments/FreeSpace_CAD_v005_BeamStates_Spectrometer_20260922]] |
| 同目录 `outputs/20260922T100225Z_03e240/` | 完整262实体及纯光学212实体STEP、7测试、61条外部样本、12条内部示例谱线；不作厂家内部CAD或全带光学认证 | 同上 |
| 阶段二 `evidence/LTB_ARYELLE400.pdf`、LTB当前Setup 3页面、US20230349832A1、Malitson 1963 | 区分公开拓扑/CCD感光区、同家族双程棱镜、材料模型及自定内部处方 | 同上 |

## 2026-09-22 v006：修正谱仪传播几何与显示

| 来源 | 用途 | 对应知识页 |
|---|---|---|
| `../work/01_simulation_models/04_Mechanical_CAD/free_space_v006/corrected_optics/` | 真实球面交点反射、连续外部输入、有限实体遮挡检查、高对比度双 STEP 构建 | [[04_Experiments/FreeSpace_CAD_v006_Corrected_Spectrometer_20260922]] |
| 同目录 `outputs/20260922T123159Z_c851ea/` | 最终355/305实体STEP及回读、288射线、14,976段-实体检查、10测试与预览；仍非厂家处方或制造放行 | 同上 |
| v005旧输出与源码 | 保留历史；已确认内部布局/镜面/CCD成像错误，修正结论以v006报告为准，旧版检查不能视为光路正确性认证 | 同上 |

## 2026-09-22 v007：入口45°反射与90°折转

| 来源 | 用途 | 对应知识页 |
|---|---|---|
| `../work/01_simulation_models/04_Mechanical_CAD/free_space_v007/fold45_layout/` | 入口直角折转、后续组件刚体重排、实际曲面追迹及跨整机检查 | [[04_Experiments/FreeSpace_CAD_v007_Fold45_Layout_20260922]] |
| 同目录 `outputs/20260922T152209Z_242940/` | 最终355/305实体STEP，12项测试、276条通光谱线、有限入口光阑裁剪审计、局部与整机接口 | 同上 |

## 2026-09-22 v008：1 mm 束包络、纯光学版光源与元件名称

| 来源 | 用途 | 对应知识页 |
|---|---|---|
| `../work/01_simulation_models/04_Mechanical_CAD/free_space_v008/beam_envelope_1mm/` | 参数化1 mm照明孔径、有限源样本、闭合束包络、O01–O18部件名称与光源保留 | [[04_Experiments/FreeSpace_CAD_v008_1mm_Bundle_Source_Names_20260922]] |
| 同目录 `outputs/20260922T155327Z_5c8d73/` | 最终451/402实体STEP、中文名称图、光束截面图、15项测试及几何验证；光斑定义和有限源展宽有明确限制 | 同上 |


## 2026-09-27 VirtualLab 自动化纠错

| 来源 | 用途 | 对应知识页 |
|---|---|---|
| `../work/02_analysis_code/virtuallab_logo_control_20260926/` | 原始 Logo 对照脚本、运行快照、批处理/API 失败证据及纯英文路径诊断变体 | [[05_CodeNotes/VirtualLab_Verified_Status_and_Next_Test_20260926]] |
| `../work/02_analysis_code/virtuallab_logo_control_20260926/variants/` | 用户另存工程的参数试验副本及 GUI 导出的基线/扰动 Ex 振幅 CSV | [[05_CodeNotes/VirtualLab_Verified_Status_and_Next_Test_20260926]] |
| `C:\Users\wuxianzhi\Documents\VirtualLab_batch_diagnostic_20260927\runs\20260927T101511_500959800_batch/` | Trial 工具箱弹窗处理后，主窗口初始化空引用与无结果输出的独立证据 | 同上 |
| `C:\Users\wuxianzhi\Documents\VirtualLab_batch_diagnostic_20260927\official_export/` | GUI 生成的 `system.os`、`parameters.xml`、`sample_batch.bat`；本机标准批处理编号与参数 | [[05_CodeNotes/VirtualLab_Verified_Status_and_Next_Test_20260926]] 第 13 节 |
| `../work/02_analysis_code/virtuallab_logo_control_20260926/probe_vendor_batch_20260927.py` 与同目录 `runs/20260927T183337_vendor_batch/`、`runs/20260927T183846_vendor_batch/` | 厂商原命令的两次受控运行、进程隔离和无结果证据 | 同上 |
| `../work/02_analysis_code/virtuallab_logo_control_20260926/runs/20260927T184649_vendor_batch/` | 厂商标准命令处理 Trial 工具箱窗口后复现主窗口初始化空引用的日志与无输出记录 | [[05_CodeNotes/VirtualLab_Verified_Status_and_Next_Test_20260926]] 第 13.3 节 |

## 2026-09-28 VirtualLab 手动建模需求

| 来源 | 用途 | 对应知识页 |
|---|---|---|
| `../work/01_simulation_models/04_Mechanical_CAD/free_space_v008/beam_envelope_1mm/outputs/20260922T155327Z_5c8d73/` | 当前 1 mm 孔径、RF 厚度、OAP 焦距、谱仪坐标/法线；区分名义 CAD 与物理处方 | [[04_Experiments/VirtualLab_Manual_Model_Requirements_20260928]] |
| `../work/02_analysis_code/tmm_joint_inversion_v10.py` 与 `height_identifiability_20260915/model.py` | 提取层序、名义 n/k、结构 bounds 与初始厚度；不恢复旧版 Angle 自由拟合 | 同上 |
| `../work/02_analysis_code/virtuallab_logo_control_20260926/variants/` 及已更新状态报告 | GUI 参数控制、数值导出、单位/自动采样问题的建模验收约束 | 同上 |

## 2026-09-30 开源光学系统首轮调研

| 来源 | 用途 | 对应知识页 |
|---|---|---|
| `CURRENT_SIMULATION_TASK.md` 与 `04_Experiments/VirtualLab_Manual_Model_Requirements_20260928.md` | 保留现有物理、参数和失败经验；新流程不依赖商用光学软件 | [[04_Experiments/OpenSource_Optical_System_Survey_20260930]] |
| `../work/01_simulation_models/04_Mechanical_CAD/free_space_v008/beam_envelope_1mm/outputs/20260922T155327Z_5c8d73/` | 后续开源几何层的既有参数与接口来源；本轮只引用，不修改 | 同上 |
| Optiland、prysm、HCIPy、dtmm 等官方文档/源码/发布信息 | 15 个候选的能力边界、相近示例、版本许可风险和三种组合；外部链接与快照见报告 | 同上 |

## 2026-09-30 开源模块配套与跨尺度研究补充

| 来源 | 用途 | 对应知识页 |
|---|---|---|
| [Chromatix 作者仓库](https://github.com/chromatix-team/chromatix)、[传播核锁定源码](https://github.com/chromatix-team/chromatix/blob/ce1482906fc663298613bb252bbf425e3be59839/src/chromatix/functional/propagation.py)、[2026 论文](https://doi.org/10.1038/s41592-026-03121-x) | 新增波动层候选 D；区分多波长/变采样传播和本项目双向腔；记录显式 complex64 分支，未做运行判定 | [[04_Experiments/OpenSource_Optical_System_Survey_20260930]] 第 14–18 节 |
| [Poke/GBD 2024 作者全文](https://arxiv.org/html/2404.12454v1)、[SAS 作者代码](https://github.com/bionanoimaging/Scalable-Angular-Spectrum-Method-SAS)、[WOFRY 部分相干论文](https://journals.iucr.org/s/issues/2022/06/00/ay5600/) | 几何—波动混合、尺度变换和模式传播的原始研究证据；与本项目的映射明确为推断 | 同上 |
| [xrt](https://xrt.readthedocs.io/)、[TMMax](https://github.com/bahremsd/tmmax)、[TORCWA](https://github.com/kch3782/torcwa)、[FMMAX](https://github.com/invrs-io/fmmax)、[JAX 平台表](https://docs.jax.dev/en/latest/installation.html#supported-platforms) | 补足候选配套、开源/归档状态、Windows GPU 限制和局部 EM 的使用边界 | 同上 |
| 报告第 17 节中的 2025–2026 多重散射原始论文 | 前沿研究背景；未确认运行包的成果不纳入可直接使用的依赖 | 同上 |

## 2026-10-02 开源主线 A 验证

| 来源 | 用途及维护状态 | 对应知识页 |
| `../work/02_analysis_code/multi_roi_stage3_stable_sampling_20261012/` | 保留路径修复；保存各阶段误差诊断，重新计算内部波长/TMM/源QE/ILS网格检查共同波长注入；资格1692385待核验 | [[04_Experiments/MultiROI_Path_Normalization_Fix_20261012]] |
| `../work/02_analysis_code/multi_roi_stage3_stable_20261012/` | 原CPU/GPU内核保留；逐次路径归一化、直接场资格、共同波长三次采样差分、afterok续跑。资格1692241/生产1692243待核对 | [[04_Experiments/MultiROI_Path_Normalization_Fix_20261012]] |
| `../work/02_analysis_code/multi_roi_stage3_20261011/` | 六设计点跨样本盲反演、严格ILS、双seed、TMM匹配控制、假设性噪声/共同波长/ROI位置扰动；1689638已提交，结果待核验 | [[04_Experiments/MultiROI_Stage3_Blind_Perturbations_20261011]] |
|---|---|---|
| `../work/02_analysis_code/open_optics_validation_20261002/` | 独立适配核、P0/P1 测试、P2/P3 条件诊断、严格全波段模型与审计脚本；不替代正式反演 | [[04_Experiments/OpenSource_Mainline_A_Validation_20261002]] |
| `../work/04_results_and_datasets/open_optics_validation_20261002_run03/audit.json` | 最终文件哈希、跨文件核查、各阶段放行范围、被取代中间结果索引 | 同上 |
| `../work/04_results_and_datasets/open_optics_validation_20261002_run03/fullband_limit.json` 与 `fullband_spectra.npz` | 正确材料/标定的理想平行腔：严格 ILS 复核、非线性高度参数对、局部覆盖及旧 RF 模型失配；非整机精度结论 | 同上 |
| `../work/04_results_and_datasets/open_optics_validation_20261002_run01/`、`open_optics_validation_20261002_run02/` | 保留 P1/P2、OAP、倾斜面和谱仪结果及中间失败；以最终 audit 指定版本为准，不全部作为最终结论引用 | 同上 |
| `../work/06_environment/open_optics_validation_20261001/` | 单独 venv，system-site-packages 基础依赖继承；新增 tmm/prysm/HCIPy/dtmm/Optiland，未改动正式环境包 | 同上 |

## 2026-10-02 三维计算光路展示

| 来源 | 用途及维护状态 | 对应知识页 |
|---|---|---|
| `../work/02_analysis_code/open_optics_validation_20261002/plot_traced_system.py` | 从既有光线交点生成科学图，核查坐标衔接；不是整机波动求解器 | [[04_Experiments/OpenSource_3D_Traced_Optical_Path_20261002]] |
| `../work/04_results_and_datasets/open_optics_ray_diagram_20261002/` | 整机/局部 PNG、SVG、源数据哈希和连接审计 | 同上 |

## 2026-10-08 连续 pupil 与谱节点精度验证

| 来源 | 用途及维护状态 | 对应知识页 |
|---|---|---|
| `../work/02_analysis_code/open_optics_accuracy_20261008/` | 独立连续圆pupil、矢量ROI积分、空间/窗口和全波段节点加密验证；不覆盖旧核或网页 | [[04_Experiments/OpenSource_Pupil_Spectral_Accuracy_20261008]] |
| `../work/04_results_and_datasets/open_optics_accuracy_20261008_run01/` | 分项失败与加密结果、严格仪器光谱、直接求和和源文件保护审计；非全bounds/反演认证 | 同上 |

## 2026-10-08 光谱参数网页

| 来源 | 用途及维护状态 | 对应知识页 |
|---|---|---|
| `../work/02_analysis_code/optical_spectrum_web_20261008/` | 隔离的本地网页、二维/平行模型适配、启动与验证脚本；不修改正式反演 | [[04_Experiments/OpenSource_Spectrum_Web_20261008]] |
| `../work/04_results_and_datasets/optical_spectrum_web_20261008/` | 网页实际计算光谱、适配与下载审计、截图；抽样检查不构成全bounds认证 | 同上 |

## 2026-10-08 光谱频谱后处理

| 来源 | 用途及维护状态 | 对应知识页 |
|---|---|---|
| ../work/02_analysis_code/spectral_fft_nufft_20261008/analyze.py | 复现等q FFT并比较原始q加权FINUFFT type3；只读既有光谱，无新forward或反演 | [[组会汇报/notes]] 第11节 |
| ../work/04_results_and_datasets/spectral_fft_nufft_20261008_run01/ | 摘要JSON、频谱NPZ、PNG/SVG图；包含直接求和与余弦控制，不认证全bounds高度精度 | 同上 |

## 2026-10-07 组会讨论摘要

- [[组会汇报/notes]]：汇总下述二维验证的生成/局部拟合结果，以及 ROI 能流、相干路径和实际光源讨论；代码与数据仍为只读引用，不代表新增仿真。
- [[组会汇报/notes]] 第15节：2026-10-11 GPU资格1686832、完整空间修正反演1686841及TMM-only同模型CPU/GPU计时1688228；记录原始证据、初始化/解算时间口径与认证边界，不新增仿真、不改原数据。
- 主要定义来自 `../work/02_analysis_code/open_optics_tilt_relay_20261002/spatial.py`、`paired.py`；结果来自 `../work/04_results_and_datasets/open_optics_tilt_relay_20261002_run01/` 的 `smooth_paired.json`、`sensitivity.json` 和 `source_quadrature.json`。完整维护边界见下表。

## 2026-10-02 二维倾斜腔与理想返回成像

| 来源 | 用途及维护状态 | 对应知识页 |
|---|---|---|
| `../work/02_analysis_code/open_optics_tilt_relay_20261002/` | 新的隔离二维矢量倾斜腔、理想 pupil/ROI、严格 ILS 配对验证与复现入口；不替代正式 TMM/反演 | [[04_Experiments/OpenSource_2D_Tilt_Relay_Validation_20261002]] |
| `../work/04_results_and_datasets/open_optics_tilt_relay_20261002_run01/gates.json`、`extra_checks.json` | 独立直接求和、平行角谱 TMM、倾斜局部偏振和相位/能流检查 | 同上 |
| 同目录 `spectral_gate.json`、`spectral_gate_factored.json`、`spectral_gate512.json`、`pupil_refine.json` | 原硬边光斑的数值失败及分条件放行；不能把所有文件解释成“通过” | 同上 |
| 同目录 `smooth_spatial_gate.json`、`smooth_spectral_gate.json` | 独立平滑边缘光斑假设的验证；不是修复/替代原硬边配置的证据 | 同上 |
| 同目录 `paired.json`、`smooth_paired.json`、`sensitivity.json` 及对应 NPZ | 仅通过自身门槛的配置进入全波段配对；保留整段谱、残差、参数及源/薄层/ILS 条件敏感性 | 同上 |
| 同目录 `audit.json` | 最终文件哈希、保护文件核对、分支放行范围；不是全局高度可辨识性/覆盖认证 | 同上 |

## 2026-10-09 光谱网页连续 pupil 内核

| 来源 | 用途及维护状态 | 对应知识页 |
|---|---|---|
| `../work/02_analysis_code/optical_spectrum_web_20261009/` | 独立新版网页与连续pupil适配核；开放N/W、pupil/ROI积分密度和几何谱节点；旧版保留 | [[05_CodeNotes/Optical_Spectrum_Web_Continuous_Pupil_20261009]] |
| `../work/04_results_and_datasets/optical_spectrum_web_20261009/adapter_verification.json` | 显式求和、原连续核与严格TMM回归、400–402 nm异步任务及导出验证；不是全波段认证 | 同上 |

## 2026-10-09 五ROI共享场仿真

| 来源 | 用途及维护状态 | 对应知识页 |
|---|---|---|
| `../work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/` | 单次腔传播与连续pupil变换，五ROI独立能流/光谱；网页8767，原8766任务不中断 | [[04_Experiments/OpenSource_MultiROI_Shared_Field_20261009]] |
| `../work/04_results_and_datasets/optical_spectrum_web_multi_roi_20261009/multi_roi_verification.json` | 单ROI回归、布局边界、五通道400–402 nm抽查、导出验证；不认证联合反演或角度精度 | 同上 |

## 2026-10-09 已知膜层五ROI联合反演

| 来源 | 用途及维护状态 | 对应知识页 |
|---|---|---|
| `../work/02_analysis_code/multi_roi_known_film_inverse_20261009/` | 独立已知膜层反演试验：有限近似全bounds候选搜索、实际候选空间残差迭代及固定L对照；不修改网页forward | [[04_Experiments/OpenSource_MultiROI_KnownFilm_Inversion_20261009]] |
| `../work/04_results_and_datasets/multi_roi_known_film_inverse_20261009_run01/` | 三个分离谱窗口的五ROI观测、联合/固定L/oracle结果、候选级次与数值留出检查；无噪声，不认证统计测角精度或精确全局唯一性 | 同上 |

## 2026-10-09 已知膜层五ROI连续全波段任务

| 来源 | 用途及维护状态 | 对应知识页 |
|---|---|---|
| `../work/02_analysis_code/multi_roi_known_film_fullband_20261009/` | 连续200–600 nm已知膜层反演入口、逐节点断点和完成后报告生成；原三窗口代码保留 | [[04_Experiments/OpenSource_MultiROI_KnownFilm_FullBand_20261009]] |
| `../work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/` | 已实际启动；progress.json/run.log记录执行，summary.json存在并completed后才代表全流程结束；无随机噪声单案例 | 同上 |
| `../work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/cache_index_repair_20261010.json` | 2026-10-10缓存索引修复审计：复用643节点/完整观测，原数据与manifest哈希不变；仅许可记录的新runner哈希 | 同上 |


## 2026-10-09 倾斜腔与平行光谱值对照

| 来源 | 用途及维护状态 | 对应知识页 |
|---|---|---|
| `D:/Users/wuxianzhi/Downloads/20261009T115916_bbe49759.csv` | 倾斜腔 `spectrum` 与 `parallel_tmm` 逐点差异统计；原始 CSV 只读，MAE/RMSE/最大绝对差值见记录 | [[组会汇报/notes]] 第13节 |


## 2026-10-09 增大倾角的光谱对照

| 来源 | 用途及维护状态 | 对应知识页 |
|---|---|---|
| `../work/04_results_and_datasets/optical_spectrum_web_20261009/20261009T220518_cfda5405/result.json`、同目录CSV | βx=βy=0.005°探索性空间谱及采样检查；pupil加密未通过门槛，不作为定量收敛结果 | [[组会汇报/notes]] 第13.1节 |


## 2026-10-10 STACK_simu GPU 新对话操作指南

| 来源 | 用途及维护状态 | 对应知识页 |
|---|---|---|
| `../work/02_analysis_code/gpu_acc/v18_optimizer/` | 当前五参数 fixed-angle strict TMM GPU 正式入口、数据生成辅助与噪声协方差 | [[05_CodeNotes/STACK_simu_GPU_Acceleration_New_Chat_Runbook]] |
| `../work/02_analysis_code/gpu_acc/run_v18_combined_in_spec_50.sh` | 1/50-case Slurm 计算节点入口；支持 gpu_5090/gpu_4090 并强制输入审计 | 同上 |
| `../work/02_analysis_code/gpu_acc/v18_optimizer/V18_FREEZE_MANIFEST.json` | V18 配置、正式依赖哈希与角度扩展合同 | 同上 |
| `../work/02_analysis_code/gpu_acc/v10_gpu/`、`v12_optimizer/`、`v16_optimizer/` | 可复用 CuPy TMM、spectrometer、Jacobian、fixed-angle global/local 与 EQ-99X 基础模块 | 同上 |
| `../work/02_analysis_code/gpu_acc/cluster_modules.sh`、`setup_cluster_env.sh`、`requirements-cuda12x.txt` | CUDA 12.8、Miniforge、tmm5090 和集群环境检查 | 同上 |

## 2026-10-10 五 ROI 二维空间 GPU 后端

| 来源 | 用途及维护状态 | 对应知识页 |
|---|---|---|
| `../work/02_analysis_code/multi_roi_gpu_20261010/` | 独立 CuPy/cuFINUFFT 空间腔、连续 pupil/ROI、GPU 谱重建/ILS、原策略反演与严格启动门槛；1686832 CUDA前向及回调通过，1686841正式反演已完成 | [[04_Experiments/OpenSource_MultiROI_GPU_Backend_20261010]] |
| `../work/04_results_and_datasets/multi_roi_gpu_build_20261010/cpu_adapter_selftest_04.json` | 本地小波段适配器与有限和检查证据；不是 GPU 运行或物理收敛认证 | 同上 |
| `../work/04_results_and_datasets/multi_roi_gpu_build_20261010/remote_submission_1686466.json` | 单GPU远程资格任务、工作区及原始日志/结果定位；首个启动失败任务保留 | 同上 |
| `../work/04_results_and_datasets/multi_roi_gpu_build_20261010/qualification_1686832.json` | 实际RTX5090资格通过；整谱/节点/回调闭合与计时，非实验精度或完整反演加速认证 | 同上 |
| `../work/04_results_and_datasets/multi_roi_gpu_build_20261010/remote_1686832_stdout.log`、`remote_1686832_stderr.log` | 原始资格日志，含阶段计时与定时调用栈；诊断Timeout不是任务失败 | 同上 |
| `../work/02_analysis_code/optical_spectrum_web_gpu_20261011/` | 独立8768网页：保留CPU，新增远程GPU提交/进度/取消/下载及已知膜层联合反演；原模型不变 | [[05_CodeNotes/Optical_Web_GPU_Inversion_20261011]] |
| `../work/04_results_and_datasets/multi_roi_gpu_build_20261010/inverse_1686841/` | 已完成GPU正式反演，完整拟合/残差与配置；可在网页明确以存档形式查看 | 同上 |
| `../work/04_results_and_datasets/optical_spectrum_web_gpu_20261011/live_audit.json` | 网页GPU1687518实际整谱提交/回收、CPU对照、NPZ再导入及保留CPU接口验收；浏览器视觉验收未完成 | 同上 |
| `../work/02_analysis_code/multi_roi_gpu_20261010/run_tmm_inverse.py`、`remote_tmm.sbatch` | 独立TMM-only快速反演及同节点GPU/CPU计时，禁止空间forward；作业1688228 | [[04_Experiments/MultiROI_TMM_Only_Inversion_20261011]] |
| `../work/04_results_and_datasets/tmm_only_1688228/gpu/`、`cpu/`、`audit.json`、`tmm_residuals.png`、`tmm_spectrum_zoom.png` | CPU/GPU完整TMM计时、预测/残差/搜索及审计图表；解算加速72.676倍、预测差1.48215e-13 | [[04_Experiments/MultiROI_TMM_Only_Inversion_20261011]] |
| `../work/02_analysis_code/optical_spectrum_web_gpu_20261011/audit_tmm.py`、`test_live_tmm.py` | TMM结果审计及实际网页TMM任务提交；1688301验收状态以job.json为准 | [[05_CodeNotes/Optical_Web_GPU_Inversion_20261011]] |
| `../work/02_analysis_code/optical_spectrum_web_gpu_20261011/audit_live_tmm.py`、`../work/04_results_and_datasets/optical_spectrum_web_gpu_20261011/tmm_live_audit.json` | 网页1688301真实提交/回收及五通道NPZ/CSV/JSON核对通过，非视觉验收 | [[04_Experiments/MultiROI_TMM_Only_Inversion_20261011]] |
| `../work/02_analysis_code/multi_roi_gpu_20261010/run_gpu_explore.py`、`explore_contract.py` | GPU探索前向独立入口，保持核心哈希/runtime检查但允许其他合法配置，输出始终未验证；有Nyquist/显存策略 | [[05_CodeNotes/Optical_Web_GPU_Inversion_20261011]] |
| `../work/02_analysis_code/optical_spectrum_web_gpu_20261011/test_explore_live.py`、`../work/04_results_and_datasets/optical_spectrum_web_gpu_20261011/explore_live_receipt.json` | 改膜厚/光斑/ROI/NA/波段等配置的真实窄谱提交及回收/导出审计，非全配置资格 | [[05_CodeNotes/Optical_Web_GPU_Inversion_20261011]] |
| `../work/04_results_and_datasets/optical_spectrum_web_gpu_20261011/explore_live_audit.json`、`gpu_88f21f0203b24460a6d8982adfcd6ab8/` | 1689012单ROI探索提交/回收/参数及导出标记通过，CPU烟雾差1.55431e-15；始终未验证，未做收敛认证 | [[05_CodeNotes/Optical_Web_GPU_Inversion_20261011]] |

## 2026-10-11 探索光谱网页反演

- `../work/04_results_and_datasets/optical_spectrum_web_gpu_20261011/gpu_aea33af72b7c4c8295b9220391b450fa/`：用户8768当前算例1689194，已知膜厚、倾斜0.003°/0.005°；实际提交/summary/全部起点/完整预测残差，βy触及上界，不是角度精度认证。见[[组会汇报/notes]]第15.5节。

- `../work/02_analysis_code/multi_roi_gpu_20261010/run_tmm_explore_inverse.py`：独立探索配置TMM反演入口，原资格核心不改；对应[[05_CodeNotes/Optical_Web_GPU_Inversion_20261011]]。
- `../work/02_analysis_code/optical_spectrum_web_gpu_20261011/test_explore_inverse_live.py`、`audit_explore_inverse_live.py`、`../work/04_results_and_datasets/optical_spectrum_web_gpu_20261011/explore_inverse_live_receipt.json`、`explore_inverse_live_audit.json`：1689166原探索谱→TMM反演真实提交/回收/残差及三种格式未验证标记审计通过，非可辨识性或实验精度认证。

## 2026-10-13 网页执行位置选择修复

- `../work/02_analysis_code/open_optics_tilt_relay_20261002/spatial.py`、`../work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/continuous_receiver.py`及`simulator.py`、`../work/02_analysis_code/open_optics_validation_20261002/interfaces.py`、`../work/02_analysis_code/gpu_acc/v16_optimizer/eq99x_spectrometer.py`：2026-10-13重新核对当前空间传播、有限光斑、材料n/k、理想接收和谱响应的实际实现；现模型不含逐器件OAP/分光镜/RF上表面/实际光谱仪传播。完整范围说明见[[组会汇报/notes]]第16节。

- `../work/02_analysis_code/multi_roi_gpu_20261010/run_gpu_explore.py`及两网页提交适配：独立作业入口支持±0.2°，共享冻结GPU源码不改；CPU/GPU执行位置按用户所选，详见[[05_CodeNotes/Optical_Web_Backend_Selection_Fix_20261013]]。
- `../work/04_results_and_datasets/optical_spectrum_web_unknown_film_20261011/gpu_088bf3b86b424ac0bf48b8de8f58b533/`：1696589实际GPU复跑已COMPLETED/退出码0，输入与失败1695950相同；完整光谱、manifest、summary、原始日志已回收，五ROI×20001点及全谱有限性通过，保持unverified探索标签。

## 2026-10-12 第三阶段最终结果核对

- `../work/04_results_and_datasets/multi_roi_stage3_stable_1692389/`：已回收最终summary、progress、manifest、回调资格、12次干净/14次扰动摘要、六点数值检查和原始日志；完整观测/拟合NPZ仍在远程。整批COMPLETED，但六点中四点空间门槛未通过，见[[04_Experiments/MultiROI_Stage3_Results_20261012]]。
- `../work/04_results_and_datasets/stable_path_smoke_1692385/`：修复资格passed=true、作业COMPLETED；归一化路径闭合、CPU/GPU闭合、谱留出点及加密波长差分检查记录和原始日志。

## 2026-10-11 共享未知膜厚第二阶段

- `../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/`：独立8769未知膜厚网页v2，原8768保留；七参数JSON/NPZ入口、进度/残差/七参数输出、存档及原始观测加载，见[[05_CodeNotes/Optical_Web_UnknownFilm_20261011]]。
- `../work/02_analysis_code/multi_roi_unknown_film_20261011/run_web.py`：验证冻结七参数内核哈希后调用原试算，不传生成参数初始化；实际网页任务1689279运行状态以独立job.json为准。
- `../work/04_results_and_datasets/multi_roi_unknown_film_1689113/`：原七参数已完成资格/summary/全部候选及五ROI整段预测/残差，本地回收文件只读核对，未覆盖原观测。

| 来源 | 用途及维护状态 | 对应知识页 |
|---|---|---|
| `../work/02_analysis_code/multi_roi_unknown_film_20261011/unknown_backend.py`、`run_stage2.py`、`remote_stage2.sbatch` | 独立七参数可变膜厚TMM/GPU适配、CPU/GPU新回调资格、有限预算DE＋多起点局部反演；1689113已提交，未提前认定通过 | [[04_Experiments/MultiROI_UnknownFilm_Pilot_20261011]] |
| `../work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/observations.npz` | 原完整空间模型五ROI全波段观测，第二阶段只读谱、不读生成真值初始化；原文件保留 | 同上 |
## 2026-10-13 网页GPU资源调度

- `../work/02_analysis_code/multi_roi_gpu_20261010/web_gpu_policy.py`：可用资源选择、PENDING状态过滤取消与单副本转交；不改变物理模型。
- `../work/02_analysis_code/multi_roi_gpu_20261010/web_device_gate.py`：冻结源核对及新设备缩减波段迁移检查，保留原5090资格；非当前配置全谱收敛认证。
- `../work/02_analysis_code/multi_roi_gpu_20261010/test_web_resource_policy.py`：两页离线API、上传、资源组合及取消竞态合同测试；见[[05_CodeNotes/Optical_Web_GPU_Resource_Policy_20261013]]。

## 2026-10-17 系统完善0–1执行与公开输入

- `../work/02_analysis_code/system_realism_stage01_20261017_v1/`：冻结来源取回/隔离审计/1小时提交/回收及接口恢复历史；1707779因模块导入退出，未通过数值资格。
- `../work/04_results_and_datasets/system_realism_stage01_20261017_v1/`：原始147文件快照、源码manifest、部署hash、1707779回执/完整日志/存储probe；原始五项CPU哈希核验通过。
- `../work/02_analysis_code/system_realism_stage01_20261017_v2/` 与对应结果目录：仅修复worker模块路径的独立版本，不修改历史物理核；状态须看实际回执和完整输出。
- `../work/02_analysis_code/system_realism_inputs_20261017_v1/`：材料获取与尺寸可行性脚本；对应 `../work/04_results_and_datasets/system_realism_inputs_20261017_v1/` 保存CC0原始YAML、nm CSV、commit/hash/来源及计算JSON。Cu/TiO₂文献输入不等于本样品材料。
- 知识入口：[[04_Experiments/System_Realism_Stage01_20261017]]、[[05_CodeNotes/System_Realism_Reproduction_20261017]]、[[04_Experiments/System_Realism_Upgrade_Plan_20261017]]；逐文件接口/验证状态同步Analysis_Code_Function_Index。

## 2026-10-14 第三阶段扩展批次实际提交

- `../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/`：独立28组设计、宽倾角完整二维生成适配、七参数真值隔离反演、V18正式误差及计数适配、原七压力场景保留、提交和回收工具；详见[[04_Experiments/MultiROI_Stage3_Results]]。
- `submission.json`、`design.json`、`freeze_manifest.json`：1700973实际提交、20 LHS＋8挑战点、双seed、40噪声类型／等级和冻结代码证据；提交不等于数值结果。
- `../work/02_analysis_code/multi_roi_stage3_expanded_20261014/`：1700962初版快照保留，等待阶段确认取消后由独立v2替代，未热改运行中的代码。

## 2026-10-14 网页60分钟时限

- `../work/02_analysis_code/optical_spectrum_web_gpu_20261011/remote_tasks.py`、`../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/remote_tasks.py`：所有新网页GPU脚本时限1小时；app资源策略API和页面提示同步，合同测试检查时限。见[[05_CodeNotes/Optical_Web_GPU_Resource_Policy_20261013]]。

## 2026-10-14 第三阶段失败恢复准备

- `../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v3/`：独立进程／显存诊断／1小时续跑编排，采样合同检查通过，原科学内核保留；因远程个人存储配额满尚未提交，无新job号。
- `../work/04_results_and_datasets/multi_roi_stage3_expanded_1700973/`：原失败批次已完成／部分节点与日志的只读本地回收；原远程目录仍保留，见[[04_Experiments/MultiROI_Stage3_Results]]。


## 2026-10-15 多 ROI 与 DWS 倾角精度调研

| 来源 | 用途及维护状态 | 对应知识页 |
|---|---|---|
| `../work/04_results_and_datasets/tmm_only_1688228/gpu/summary.json`、`../work/04_results_and_datasets/tmm_only_1688228/audit.json` | 已核对无噪声单例倾角真值偏差、光谱残差及 CPU/GPU 闭合；非实验精度或置信区间 | [[03_Methods/DWS_vs_MultiROI_Angle_Precision_20261015]] |
| `../work/04_results_and_datasets/multi_roi_stage3_stable_1692389/` | 已核对既有六点空间加密与 ROI 坐标扰动的结论；四点未过数值门槛 | [[03_Methods/DWS_vs_MultiROI_Angle_Precision_20261015]] |
## 2026-10-17 系统真实性：补充来源与已执行检查

- `../work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/job_1707897_20261018_000556.tar`及`unpacked_20261018_000556/local_verification/`：1707897终态完整归档、安全长路径解包、完整谱/643及518个有效缓存节点读回证据。原45秒超时、WinError206保留。
- 同目录 `submission_chunk_002.json`：当前唯一续块1708056，原submission.json不覆盖；辅助代码resume_chunk.py/chunk_ops.py/collect_chunk_science.py/collect_full.py/unpack_longpaths.py/verify_cache.py位于同名02代码目录，逐文件接口及验证状态见分析代码索引，均不改变冻结科学核。

- `../work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/verify_results.py`与`../work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/science_20261017_222737/local_verification/fullgrid_readback.json`：首个2048大倾角完整谱读回、17留出通过；没有3072全谱配对结论，不赋stage0资格。

- `../work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/collect_science.py`：部署后本地轻量回收辅助；结果 `../work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/science_20261017_221804/` 是运行中非原子进度/日志快照，尚无完整NPZ/科学判定。原完整回收gateway超时证据保留。

- `../work/04_results_and_datasets/system_realism_stage0_instrument_20261017_v1/collected_20261017_215748/`：1707885终态两组完整谱、日志；local_verification/instrument_readback.json逐级及累计差均通过2e-5，仅固定baseline几何仪器资格。
- `../work/02_analysis_code/system_realism_stage0_instrument_20261017_v1/verify_results.py`：本地验证入口；`../work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/`：新完整空间网格审计与提交/查询本地源码；同名04结果目录含1707897唯一回执及部署hash。代码逐文件索引/复现入口已同步，科学数值资格待执行。

- `../work/02_analysis_code/system_realism_stage0_instrument_20261017_v1/pending_resources.py`及同名结果下带时间戳的pending_resources stdout/stderr：21:42:12有界只读四分区/1707885等待状态检查，无迁移或重复提交。

- `../work/04_results_and_datasets/system_realism_stage0_refinement_20261017_v1/collected_20261017_213830/`：1707860终态18项/完整日志；local_verification/refinement_readback.json六点加密和返回检查通过，只属指定波长采样。
- `../work/02_analysis_code/system_realism_stage0_instrument_20261017_v1/`：内部网格审计、本地实际部署及恢复脚本；同名04结果目录包含部署hash、失败记录和1707885唯一回执。仅同几何仪器资格，不代表阶段0–1通过；逐文件索引及复现说明已同步。

- `../work/04_results_and_datasets/system_realism_stage01_20261017_v2/science_20261017_212734/`：1707783终态后科学产物和最终日志；两全谱、42空间数组已读回验证，采样4过2未过。
- `../work/02_analysis_code/system_realism_stage0_refinement_20261017_v1/`：audit.py、remote_batch.sbatch、deploy.py实际部署版本；job_ops.py、verify_previous.py本地辅助，逐文件索引已补齐。对应结果目录deployment_manifest/submission记录1707860、原始snapshot依赖和校验；未完成数值资格。

- `../work/02_analysis_code/system_realism_stage01_20261017_v2/collect_results_v2.py`及`verify_and_plot_replay.py`：运行中非原子科学快照回收、完整NPZ验证；结果`system_realism_stage01_20261017_v2/science_20261017_211146/`，首个基线重放通过，不代表阶段0全部资格。
- `../work/04_results_and_datasets/system_realism_inputs_20261017_v1/proxy_materials_manifest.json`：PMMA作者表固定提交d36bae83cf7687a243147e44bb78e9ff2e49a8d6；taC/SiO₂公开数据库提交c5c2f188e848453def5970e347399d653df2ffc2。具名代理不是原材料身份确认；PMMA未重标CC0。
- 同目录 `material_reference_audit.json/.npz`、`PMMA_passive_fit.json/.npz`：本地CPU参考/预处理，非整机或实验精度；PMMA边缘及拟合未放行。代码来源与执行限制见[阶段记录](04_Experiments/System_Realism_Stage01_20261017.md)及[复现说明](05_CodeNotes/System_Realism_Reproduction_20261017.md)。


- `01_Projects/chatgpt_review_20261020_开源系统设计.md`：2026-10-20 从 ChatGPT 分享链接 https://chatgpt.com/s/cx_6ad73d14ebb881919c6043d3f86a1058 导出的完整对话原文（976条，约1.6MB；含大量自动化 heartbeat 消息）。覆盖项目技术审查（测角/波长标定误差瓶颈）、CadQuery 参数化 CAD、VirtualLab Fusion 试用、开源光学包(prysm/HCIPy)验证、多 ROI/2D 倾斜仿真、GPU 集群迁移(scxl838→scvk030→scxm685)及云主机 111.14.140.117 迁移交接。原始对话文本，未做事实核验。


### 2026-10-21 三路光纤 DWS 对比来源

| 路径 | 用途 | 状态 |
|---|---|---|
| `../work/02_analysis_code/dws_multiroi_comparison_20261021_v1/` | 三路 DWS 条件模型和原五 ROI 局部比较代码 | 本地已执行；原模型未修改 |
| `../work/04_results_and_datasets/dws_multiroi_comparison_20261021_v1/` | comparison.json 与 scan_drift.json 原始输出 | 条件仿真，不是实测 |
| `../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v4_scxm685/frozen_dependencies_01/frozen_snapshot/` | 与旧 ROI 输出匹配的冻结 CPU 源码 | 原哈希门通过；只读 |


### 2026-10-21 0.1° DWS/五 ROI 仿真

| 路径 | 用途 | 状态 |
|---|---|---|
| `../work/02_analysis_code/dws_multiroi_high_angle_20261021_v1/` | 无波前曲率初版，保留历史 | 本地已执行；不作为最终耦合解释 |
| `../work/02_analysis_code/dws_multiroi_high_angle_20261021_v2/` | 匹配波前曲率、三纤相位解缠和五 ROI 高角 TMM 探索 | 本地已执行；未通过高角完整空间资格 |
| `../work/04_results_and_datasets/dws_multiroi_high_angle_20261021_v2/` | results.json、derivative_check.json 原始结果 | 本地已生成；条件仿真 |

### 2026-10-21 OAP真实反射修正与06:15原生光场续查

| 路径 | 用途与身份 | 状态/维护 |
|---|---|---|
| `../work/02_analysis_code/oap_real_reflection_field_20261021_v1/` | 独立模型v1–v5、几何/原生POP/布局/读回/复现审计代码，逐文件见分析索引 | 完整本地保存；执行版本不热改，未执行辅助入口单独注明 |
| `../work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/geometry_05/` | 当前最终真实反射及空参考面全正向版本，ZMX/原生光线/报告 | 独立文件，原模型未覆盖；RF只作固定400nm机械居中 |
| `../work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/all_segments_03/` | 三波长各49光线全部相邻段/光程/共线闭合的原生证据 | 实际通过；all_segments_01严格失败仍保留 |
| `../work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/fields_06/` | 最终模型200/400/600nm、x/y偏振、1024/2048原生ZBF/NPZ/CFG/文本/逐算例记录 | 实际12算例完成；字段完整性、功率闭合与采样资格分开判定 |
| `../work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/fields_07/` | 最终模型400nm x/4096、1.2mm输入计算窗，核真实OAP输出空间步长 | 独立计算对照；不等同于全谱或有限源ensemble |
| `../work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/native_layout_03/` | 最终原生布局、科学模型/显示副本、扩大几何入瞳观察副本 | 原生导出并读图核查；观察副本不参与科学放行 |
| `../work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/reference_invariance_01/` | 空参考面改动前后实际物理光线和原生复场不变的独立读回 | 已执行，复场约1e−9量级变化；非采样认证 |
| `../work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/delivery_01/` | 最终门槛汇总、源码/小型原始输入及Corning目录冻结、环境DLL哈希 | 按最终delivery_manifest.json核实；冻结副本标明源身份，不复制整个环境 |

报告：[[04_Experiments/OAP_Real_Reflection_Field_Validation_20261021]]。原 `commercial_optical_train_fullband_20261020_v2/native_initial_01/400.000000nm_x/nominal.zmx` 及失败模型/旧全谱/旧反演未删除或覆盖；旧全谱/反演没有因本次修复而自动恢复物理资格。

### 2026-10-21 用户批准放宽继续门：修正OAP全谱和近似反演

| 路径 | 用途与身份 | 状态/维护 |
|---|---|---|
| `../work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/` | 新原生波长流、物理坐标移植、GPU前向/反演及回收读回完整本地代码 | 逐文件索引已同步；冻结运行源不热改；不是覆盖旧模型 |
| `../work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/authorization.json` | 用户授权、3%工程门、本地10:17→11:17等待上限与最终ZMX哈希 | 只放宽继续计算门，旧科学失败保留 |
| `../work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/native_run01/` | 93波长双偏振实际原生ZMX/CFG/ZBF/逐算例记录 | 运行状态以series.json为准；六锚点复用同一最终模型，不复用旧谱 |
| `../work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data/` | 新注册复场/坐标/源权重、原探测器冻结校准 | 分离前向生成设置与反演已知输入；不可变逐文件上传/哈希 |
| `../work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/` | 实际部署代码/原依赖/仪器，保留来源身份 | code.sha256+deployment_01.json；本地先留存再上传 |
| `../work/06_environment/oap_frame_map_20261021_v1/` | 独立FINUFFT2.5.1映射环境，继承既有Anaconda包 | 安装回执保存在结果目录，不复制环境至wiki |

报告 [[04_Experiments/OAP_Corrected_Fullband_Inverse_20261021]]。云端新目录同名，tmux `oap-fullband-20261021`，共享锁/单GPU/3500秒硬限；原生和云节点并行流处理，正常运行不重复提交。最终完成与精度结论须由完整回收和数组读回确认。

最终已完成并回收：`native_resume02`/`pack_resume03`为完整恢复台账，原WinError5/v3变量冲突失败保留；`collection_20261021_111120`含189节点、GH3/GH5完整NPZ/CSV、GH7锚点、完整反演候选/初值/日志；`delivery_01`原生372ZBF审计/小型源冻结，`readback_02`最终完整数组核对/后验参数/图，`readback_01`单位混比失败保留。腔长偏差−0.0496645nm、膜厚最大差0.0402462nm、RMSE1.64729e−4仅为本次无噪声工程近似结果；原严格场/窗口/有限源资格仍未通过。

### 独立NA—中心角筛查（2026-10-21）

| 来源 | 用途 | 状态/限制 |
| --- | --- | --- |
| `../work/02_analysis_code/na_incidence_validation_20261021_v1/` | 初版独立模块、部署修复与v2生成脚本 | margin单位错误先导失败，保留，不用作结论 |
| `../work/04_results_and_datasets/na_incidence_validation_20261021_v1/` | 原失败日志/输入/完整归档 | 不删除、不把NaN或退出当科学通过 |
| `../work/02_analysis_code/na_incidence_validation_20261021_v2/` | 修正版独立3D角度TMM、全谱扫描/已知膜腔长反演/后处理 | 不改既有系统；本地metadata5测试通过；光学以实际回收为准 |
| `../work/04_results_and_datasets/na_incidence_validation_20261021_v2/` | 冻结bundle/逐文件SHA、唯一nohup回执、逐次SSH日志与结果 | 理想全角收集/无噪声/均匀平行样品，不是整机或全参数精度 |

复现入口[[05_CodeNotes/NA_Incidence_Validation_Reproduction_20261021]]；逐文件功能与资格边界见分析代码索引。

最终实际状态：validation_v2已36谱/12已知膜拟合完整回收，逐数组核对通过；另`../work/02_analysis_code/na_incidence_joint_inverse_20261021_v1/`及同名results/bundle为独立五未知参数补验的完整实际代码/配置/观测/原依赖，8拟合完整回收与后验评分通过。主要交付CSV为validation_v2/gap_bias.csv、four_control_coupling.csv与joint_inverse/joint_parameter_errors.csv；报告[[04_Experiments/NA_Incidence_Validation_Results_20261021]]。原始v1错误/成功后两阶段全部DE预算状态保留，仍无实验精度/真实接收/唯一性认证。

### OAP 入腔准直指标诊断（2026-10-23）

| 来源 | 用途与维护状态 |
| --- | --- |
| `../work/02_analysis_code/oap_incident_collimation_20261023_v1/`、`..._v2/` | 首次CRLF/空输入目录/CuPy接口错误及逐版本修复；失败完整保留，不采用其科学输出 |
| `../work/02_analysis_code/oap_incident_collimation_20261023_v3/` | 当前1.6mm入腔场的矢量角功率/玻璃-空气界面/GH3–7/补零/100μm传播；独立解析控制与回收审计代码，已实际运行 |
| `../work/04_results_and_datasets/oap_incident_collimation_20261023_v3/` | 15案例完整NPZ/JSON、原生400nm1024/2048角指标、解析控制、失败回收及哈希；readback_01图/CSV |
| `../work/02_analysis_code/oap_incident_collimation_20261023_v4/` | 原生双偏振场的GPU精确映射到3.2mm RF平面、GH15/GH21加密，控制/部署/回收/绘图/封存完整本地代码；逐文件索引同步 |
| `../work/04_results_and_datasets/oap_incident_collimation_20261023_v4/` | 10原输入SHA、冻结运行源、唯一PID、完整生成入腔场/模式角CDF/传播图与指标；退出0，回收与最终完整性见delivery_manifest |
| `../work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/fields_06/` | 3波长原生x/y偏振场与400nm采样对照；保留、不改原始ZBF与模型 |
| `../work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data/` | 当前正式1.6mm RF场/名义源模式元数据；本次未改网页/原全谱/反演 |

主结论、半角/NA95/二阶矩直径口径、未通过的原生场与完整离轴有限源资格、窗口/积分敏感性与复现命令见 [[04_Experiments/OAP_Incident_Collimation_20261023]]。本次是保存工程场诊断，不等于真实装置准直认证或新的全谱资格。

- 2026-10-23 AGENTS 长任务治理优化：`AGENTS.md` 新增任务状态恢复、验证等级、GPU 任务恢复和索引职责；`wiki/01_Projects/Active_Tasks.md` 与 `TASK_STATE_TEMPLATE.md` 为可复用状态入口。

### 当前长期任务状态（2026-10-23更新）

- `wiki/01_Projects/TASK_STATE_TEMPLATE.md`：按用户要求由空模板填写为“真实光路输入、宽带光谱生成与腔长/薄膜联合反演”状态记录。长期目标、已完成证据、未完成的数值检查、用户决策、建议顺序与恢复入口；不构成新运行授权。
- `wiki/01_Projects/Active_Tasks.md`：登记上述实际状态入口，避免仅有模板却没有可恢复任务。
- 本次依据实际准直主表/交付manifest、工程全谱与8769版本说明更新；只编辑知识层，没有新计算/远端查询/网页或输入修改。代码/数据来源继续由各实验报告与逐文件索引负责，不在状态页复制完整日志。
# 2026-10-25 入射场数值不确定性传递验证（进行中）

| 路径 | 用途与身份 | 状态/维护 |
|---|---|---|
| `../work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v1/` | FQ有限源积分GH5→GH7独立驱动、fresh-seed M0反演入口、冻结快照与复现说明 | 本地代码/输入哈希校验通过；`gh7_fq_01`和`m0_fq_01`均退出0；科学资格见实验报告 |
| `../work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v2/audit_delivered_results.py` | 回收后只读参数评分与每ROI residual 汇总 | 本地运行成功，输出`analysis_01/inverse_audit.json`；不调用光学模型 |
| `../work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v1/collection_01/` | GH7完整全谱、逐节点缓存、四组M0候选/残差/日志及归档 | 两项远端任务均已回收；积分收敛失败、每个输入的第二seed高残差 |
| `../work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v1/analysis_01/` | 每seed七参数偏差、逐ROI residual摘要及四组M0全谱残差图 | 真值仅用于候选封存后评分；本地后处理生成，不替代原NPZ |
| `../wiki/04_Experiments/OAP_Input_Uncertainty_Transfer_20261025.md` | 阶段A/B/C结果、数值资格和复现边界 | GH有限源全谱收敛和M0搜索稳定性未过；FW/FG全波段原生输入缺失 |
| `../wiki/01_Projects/OAP_Input_Uncertainty_Transfer_TASK_STATE.md` | 阶段A/B/C状态、冻结口径、续跑与未通过资格 | 随实际回执更新；不以启动成功代替数值/科学资格 |

远端FQ作业`gh7_fq_01`退出0（00:16:32–00:56:32），GH7全谱shape `[5,20001]`，全谱积分收敛未通过。RTX4090单卡`m0_fq_01`退出0、364.26秒；F0/GH5与GH7各两个新seed的完整候选、观测、预测和residual均已回收。两个第二seed RMSE分别为0.08039与0.09127，远高于对应第一seed约1.6e-4，表明本次搜索不稳定。详见实验报告；结果不代表正式网页更新或实验光源资格。

| ../work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v3/ | GH9（81源位置）全谱生成、逐节点断点续跑、GH3/5/7/9对照、同一M0两新seed反演的独立代码 | 本地代码/哈希清单已建；截至登记时未同步云端、未运行，科学资格待结果复核 |
| ../work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v3/ | GH9版本任务回执与新增全谱/候选结果（独立归档） | 已建立run_register.json，当前仅记录准备状态；无新计算结果 |

| work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v3/data/ | GH9 M0复现所需仪器定义/内部轴响应/固定参考校准副本及SHA清单 | 来自同F0输入；共3文件，逐文件哈希记录；非真值/样品参数 |

| work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v4/ | 独立GH9全谱输入下的M0反演修复包，绑定F0 known/仪器/参考校准与v3观测 | 本地版本和5输入SHA清单已建；远端静态/身份预检通过，反演待运行 |
| work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v4/ | v4 M0双seed反演日志、候选、残差与报告 | 建立独立登记；未提交反演 |


- 2026-10-25 入射场数值不确定性传递续作：
  - `work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v3/`：GH9有限源全谱生成、续跑与审计代码；保留GH9 FQ修正版本。
  - `work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v3/`：GH9分块回执、continuation、93节点全谱、逐节点缓存及完整归档；整包SHA见实验报告。
  - `work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v4/`：M0输入修复版代码、known/仪器/参考校准和GH9观测的复现副本及SHA。
  - `work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v4/`：GH9两seed M0候选、残差、日志、失败尝试与完整回收包。
  - `work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v5/`：本地只读后处理审计与REPRODUCTION说明。
  - `work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v5/analysis_01/`：GH9全谱谱差、反演参数偏差、逐ROI残差表、图和SHA manifest。
  - `wiki/04_Experiments/OAP_Input_Uncertainty_Transfer_20261025.md`、`wiki/01_Projects/OAP_Input_Uncertainty_Transfer_TASK_STATE.md`：最终续作结论、门槛失败与FW/FG剩余输入。

- 2026-10-26 M0搜索策略敏感性（暂停时历史记录）：`work/02_analysis_code/oap_m0_search_stability_20261026_v1/`保存阶段A审计代码与复现说明；`work/04_results_and_datasets/oap_m0_search_stability_20261026_v1/audit_01/`保存历史数组审计JSON/CSV和逐输入SHA清单。当时阶段B/C尚未同步或提交；后续恢复执行记录见本节末尾新增来源条目。详见`wiki/01_Projects/OAP_Input_Uncertainty_Transfer_TASK_STATE.md`及`wiki/04_Experiments/OAP_Input_Uncertainty_Transfer_20261025.md`。

- 2026-10-26 M0搜索策略敏感性恢复运行：v2启动失败包/回执`work/02_analysis_code/oap_m0_search_stability_20261026_v2/`与`work/04_results_and_datasets/oap_m0_search_stability_20261026_v2/run_20261026_01/`；v3实际运行包及8组完整输出`work/02_analysis_code/oap_m0_search_stability_20261026_v3/`、`work/04_results_and_datasets/oap_m0_search_stability_20261026_v3/run_20261026_02/`；v4数组审计和v5策略差值代码分别位于`work/02_analysis_code/oap_m0_search_stability_20261026_v4/`、`work/02_analysis_code/oap_m0_search_stability_20261026_v5/`，结果在v3结果目录`analysis_01/`、`analysis_02/`。详见`wiki/04_Experiments/OAP_Input_Uncertainty_Transfer_20261025.md`和项目TASK_STATE。

### 2026-10-26 GH对照组会归档与用户结束决定

- `wiki/组会汇报/notes_1028.md`第6节：GH3/5/7/9/15源位置数与采用状态、已完成的全谱差、GH5/7/9七参数偏差及RMSE；修正旧笔记“没有GH7全带”的过时表述。保持GH5网页基线与独立GH9/高阶准直诊断分离。
- 评分来源：`work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v5/analysis_01/gh9_transfer_audit.json`提供名义生成值及谱差；`work/04_results_and_datasets/oap_m0_search_stability_20261026_v3/analysis_01/inverse_strategy_audit.json`和`analysis_02/strategy_delta_summary.json`提供新搜索的封存参数/残差及双seed一致性。只复用既有输出，不新增科学代码或计算。
- `wiki/01_Projects/OAP_Input_Uncertainty_Transfer_TASK_STATE.md`最新状态：用户接受本条件算例约0.04 nm量级表现，结束GH及相关数值误差分析分支；保留历史未通过门槛与FW/FG未完成记录，不自动补算、不新增GH15、不切换网页。

### 2026-10-26 新默认腔体倾角与Executor重算任务

- `AGENTS.md`“后续名义算例的默认腔体倾角”：新名义生成默认βx=+0.01°/βy=+0.02°，仅指腔体倾斜；不改历史配置/结果，不把真值用于盲反演初值，不自动发布网页。
- `wiki/01_Projects/TASK_OAP_TILT_DEFAULT_20261026_01.md`：新任务的输入、允许写入目录、固定GH5与原生入腔场、两新seed、单GPU有界执行/回收/验证要求；不是已执行结果。
- `wiki/01_Projects/OAP_Tilt_Default_TASK_STATE.md`：本任务恢复入口；当前v2块1与两个指定seed均已执行完成，详细回执和资格限制见独立实验报告。v1保留、未运行。
- `wiki/组会汇报/notes_1028.md`第8节保留默认倾角决定，第9节记录新全谱/反演结果；第6节旧小角度结论不覆盖。原生场/窗口/积分资格没有改判。

## 2026-10-26 Tukey稳健拟合的光谱对应（保留任务）

- `wiki/组会汇报/notes_1028.md`第7节：归档用户提供的论文讨论、像素到波长采样点的对应、标准化残差及Tukey迭代重加权的一般思路，并记录离群点与模型遗漏的区别。仅为后续任务；未验证本项目收益、未修改或运行反演代码。论文信息按用户提供的Paper阅读对话记录，未在本次独立核验。


## 2026-10-26 默认倾角全谱与盲反演 v2（运行完成；资格缺项保留）

- `work/02_analysis_code/oap_tilt_default_20261026_v2/`：冻结生产包；修复前向桥/M0来源桥同名歧义及新观测SHA接线，M0公式与搜索边界未改。package manifest SHA256=`408e1406638d9ddf7da8dec8e99925c18942a979368ceb52ed6f7e13bd18618e`，冻结前向代码指纹=`87d1a5a72cdf3abfe1fd1886b95409ac8c0462db5aaba8dd7cff450a0ac947ef`。
- `work/04_results_and_datasets/oap_tilt_default_20261026_v2/run_20261026_01/cloud_run_20261026_01/`：单块云端全谱、两seed候选、日志和回执；退出码0，完整239文件逐文件SHA均与云端一致。`analysis_02/verification_summary.json`、`roi_residual_metrics.csv`为本地后处理结果。
- `work/02_analysis_code/oap_tilt_default_20261026_postprocess_v1/`：独立只读回收审计脚本与复现说明；不运行光学模型或优化器，不改变冻结v2包。
- `wiki/04_Experiments/OAP_Tilt_Default_Fullband_Inverse_20261026.md`为实验报告；`wiki/01_Projects/OAP_Tilt_Default_TASK_STATE.md`记录执行完成与数值资格缺项。全谱holdout、原生场采样及窗口资格未通过；有限源收敛未评估，实际设备未获资格。两个seed局部拟合成功但DE到代数上限。


## OAP 默认倾角 DE60 收敛检查（2026-10-26）

| 路径 | 用途与身份 | 状态/维护 |
|---|---|---|
| `../work/02_analysis_code/oap_tilt_default_20261026_v3/` | v2冻结M0的独立代码版本；GH5观测复用，DE maxiter由40改60，双seed重新从相同规则的fresh初始群体启动 | 本地完整保存，包哈希与云端核验通过；DE两seed均达到60代上限，未收敛；未重新生成全谱 |
| `../work/04_results_and_datasets/oap_tilt_default_20261026_v3/run_20261026_01/` | 两个seed完整DE轨迹/候选/预测与残差、日志、输入、回收SHA和分析 | 退出码0；36个远端文件SHA逐项匹配；本地NPZ尺寸、有限性及残差闭合核查通过 |
| `../work/02_analysis_code/oap_tilt_de60_audit_20261026_v1/`、`../work/02_analysis_code/oap_tilt_de60_audit_20261026_v2/`、`../work/02_analysis_code/oap_tilt_de60_audit_20261026_v3/` | 回收SHA及收敛对照、v2/v3目标值/末代收敛指标、输出数组残差闭合检查 | 本地只读分析代码和复现说明；见实验报告和各包SHA |
| `04_Experiments/OAP_Tilt_DE60_Convergence_20261026.md` | 40→60代对照结果与解释边界 | 两seed仍未达到DE停止条件；没有更改全谱/设备资格 |
| `01_Projects/OAP_Tilt_DE60_TASK_STATE.md` | 本次follow-up任务状态 | 检查已完成；无自动继续任务 |


## 2026-10-27 接收端P1执行阻塞

- `work/02_analysis_code/receiver_roi_integration_20261027_v1/`：原草稿保留；其旧`package_manifest.json`仍指向DE60，不可运行。
- `work/02_analysis_code/receiver_roi_integration_20261027_v2/`：P1接口修复尝试；任务专用manifest绑定receiver task。逐文件SHA上传通过，但P1在Jones矩阵CuPy scalar构造处退出。
- `work/02_analysis_code/receiver_roi_integration_20261027_v3/`：早期P1尝试；保留配置键错误和行尾/校验失败记录。
- `work/04_results_and_datasets/receiver_roi_integration_20261027_v1/run_20261027_01/block_01/`、`.../receiver_roi_integration_20261027_v2/run_20261027_01/block_02/`：回收两次P1失败stdout/stderr、failure、身份/环境/退出状态和SHA。未产生P1通过、P2、全谱或反演。
- `wiki/06_Issues/Receiver_ROI_P1_Interface_Blocker_20261027.md`：修复次数限制与后续缺项。


## 接收端 A/B 论文风格示意图（2026-10-27）

| 路径 | 用途与状态 |
|---|---|
| `work/02_analysis_code/receiver_roi_AB_diagrams_20261027_v1/create_deck.mjs` | 第一版可编辑示意图生成脚本，保留作修订历史；按预览检查发现标签过挤，未作为最终交付。 |
| `work/02_analysis_code/receiver_roi_AB_diagrams_20261027_v2/create_deck.mjs`、`REPRODUCTION.md`、`package_manifest.json`、`package.sha256` | 两页 PPTX 生成入口、复现命令与源码哈希；Native PowerPoint 运行未验证。 |
| `work/04_results_and_datasets/receiver_roi_AB_diagrams_20261027_v2/Receiver_ROI_AB_Diagrams_20261027_v2.pptx` | A顺序测量与B五路同步采集各一页；每页含结构和方法图，全部图形可编辑。仅为设计示意。 |
| `work/04_results_and_datasets/receiver_roi_AB_diagrams_20261027_v2/delivery_manifest.json` | 成品SHA、页面数、校验摘要及科学边界。 |

## 接收端 A/B 示意图 v4（B1五路分光解释）

- work/02_analysis_code/receiver_roi_AB_diagrams_20261027_v4/：本地生成代码、复现命令、依赖与源码哈希；由v2派生，v1-v3保留。
- work/04_results_and_datasets/receiver_roi_AB_diagrams_20261027_v4/Receiver_ROI_AB_Diagrams_20261027_v4.pptx：三页可编辑PPT，新增“四片楔片逐级反射取出四路、末级透射余光为第五路”细节页，并列出功率递推式。
- 同目录delivery_manifest.json记录成品哈希和验证边界。该图是候选设计解释，不是Zemax或实体资格结果。


## 接收端A/B整合 v4（2026-10-27，P1入口失败）

- `work/02_analysis_code/receiver_roi_integration_20261027_v4/`：独立冻结源码、配置、数据副本、运行入口与复现说明；清单/逐文件SHA通过。
- `work/04_results_and_datasets/receiver_roi_integration_20261027_v4/run_20261027_01/block_03/`：云端block_03失败回执及本地回收材料。`run_p1_p2.py`缺少`rotation`导入，入口退出1；无P1通过、P2/全谱/反演结果。
- `wiki/06_Issues/Receiver_ROI_V4_Block03_NameError_20261027.md`：执行事实、证据路径和未验证边界。


## 接收端整合 v4r1（2026-10-27，block_04在P1前失败）

- `work/02_analysis_code/receiver_roi_integration_20261027_v4r1/`：一次授权修复的独立包，唯一科学代码改动为补`rotation`导入；逐文件manifest/SHA。程序仍硬编码v4版本门控，导致运行在P1之前退出。
- `work/04_results_and_datasets/receiver_roi_integration_20261027_v4r1/run_20261027_01/block_04/`：原始云端退出日志、failure.json、身份、环境、SHA和时间回执。
- `wiki/06_Issues/Receiver_ROI_V4r1_Block04_PackageGate_20261027.md`：证据与资格边界。

- `wiki/04_Experiments/Receiver_ROI_Integration_20261027.md`：receiver A/B任务报告。v4 P1遗漏rotation导入，v4r1一次修复后被仍硬编码的包版本门控拒绝；无P1/P2/光谱/反演结果。

## 2026-10-27 接收端 B1/B2 两种同步结构示意图 v8

- `../../work/02_analysis_code/receiver_roi_AB_diagrams_20261027_v8/create_deck.mjs`：本地PPT生成源码；基于Artifact Tool原生可编辑对象。
- `../../work/02_analysis_code/receiver_roi_AB_diagrams_20261027_v8/REPRODUCTION.md`、`package_manifest.json`、`package.sha256`：复现命令、逐文件SHA与验证边界。
- `../../work/04_results_and_datasets/receiver_roi_AB_diagrams_20261027_v8/Receiver_ROI_AB_Diagrams_20261027_v8.pptx`：四页成品，含A顺序采集、B1共用像面五位置取样、B2全视场复制后五支路分别选点；输出哈希记录于delivery_manifest.json。
- 相关设计页：`wiki/04_Experiments/Receiver_ROI_Design_20261027.md`的“方案澄清补充”。
- 验证：四页PNG人工检查；finalizer包完整性、布局（0 findings / 0 warnings）、原生表格和Artifact Tool导入检查通过；未做PowerPoint原生打开或Zemax数值验证。v4级联草稿与v7中间稿均保留，v8为本次成品。
- `wiki/组会汇报/notes_1028.md`：补充接收端B1共用像面取样与B2全视场分路、各支路选取不同ROI的结构区别及近轴坐标/尺寸假设；不表示Zemax或实物验证通过。


## 2026-10-28 接收端ROI积分加速

- `work/02_analysis_code/receiver_roi_integration_20261028_accel_v1/`：实际v4r17基线的独立冻结包，A/B0等五路Jones完全相同时合并系数变换、B1通用回退；含GPU比较入口、节点边界停止、旧节点只读导入脚本、manifest及复现说明。v1/block_26的接口解包失败保留，不含通过的GPU光学对照。
- `work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v1/run_20261028_01/block_26/`：v1首次GPU比较在光学计算前exit 1的远端原始stderr/身份/环境/SHA/时间回执，本地SHA manifest为同目录`block_26_manifest.json`。
- `work/02_analysis_code/receiver_roi_integration_20261028_accel_v2/`：独立修复包，只修复`load_native`四值返回误解包并新增回归测试；本地25项测试、Python AST、包哈希，远端36项hash及shell语法通过。版本身份`v4r18_accel_v2`，manifest SHA256 `22eecea18656fa3cf0b9a1cf9bc11183fe4c1014a84290e39d8c58f3f64ea2b8`。云端block_27状态需按当前continuation/launcher回执确认。
- `work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v2/`：v2比较运行与后续复现结果目录，目前仅README，比较未验收。
- r17基线`work/02_analysis_code/receiver_roi_integration_20261027_v4r17/`和`work/04_results_and_datasets/receiver_roi_integration_20261027_v4r17/`原样保留；block_25仅在完整节点270.875nm后对精确PID 644650 SIGTERM，退出143，未完成节点不使用。


## 2026-10-28 接收端ROI加速 v3/v4

- work/02_analysis_code/receiver_roi_integration_20261028_accel_v3/：与云端block_28实际运行代码一致的冻结包，manifest 18e1572e596d8d1d4e4594eabfc4cdc1cd99d7f6d3c049260aea3271525e7b76;包含A/B0相同Jones 260→52变换、B1原算法回退、compare入口、节点边界stop/cache续行、逐文件哈希与复现命令。v3本地冻结副本由远端快照取回核验。GPU比较通过，不表示全谱/P4完成。
- work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v3/：block_28完整报告与逐文件清单、身份/环境/退出日志、失败回执和远端冻结包归档；比较24/24通过，具体精度及局部计时见README和run_20261028_02/block_28/receiver_accel_compare.json。
- work/02_analysis_code/receiver_roi_integration_20261028_accel_v4/：从v3后续缓存修复独立形成，manifest 84d77c498b11146f37a2f49a9a90cdbec01aa825cb7b757943c3be381692b276；修复selection目标目录创建和SHA确认、动态包版本检查及缓存数组/波长身份验证，32项本地测试通过，尚待远端验证。
- work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/：v4只读缓存索引（117个A_D47节点）与selection副本已回收，随后用于block_29及全谱/P4回执；block_29当前运行中，尚无完成谱。

- work/02_analysis_code/receiver_roi_integration_20261028_accel_v4_postrun_audit/verify_block_29.py：本地只读审计block_29已回收光谱节点的continuation覆盖、NPZ/JSON身份、哈希及数组完整性；不是光谱生成器。
- work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/cache_import/：云端只读导入索引、selection副本及r17 A_D47 117节点源缓存副本；来源文件保持独立。
- work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/：block_29云端回执及A_D47生成节点的本地副本；385节点完整性审计通过。2026-10-28 04:55补核block_30正常完成644节点，见下项；旧385节点continuation保留。
- work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_30/：本次回收真实起止/exit0、stdout/stderr、身份/环境/包检查及`recovered_spectrum_A_D47/{full_spectrum.npz,spectrum_report.json,continuation.json}`。报告5×20001点、8holdout最大3.90549e-6；最终三文件远端/本地SHA一致，最终数组及全部644缓存独立审计待续。对应检查页：`wiki/06_Issues/Receiver_ROI_2h_Check_20261028_0455.md`。
- work/02_analysis_code/receiver_roi_integration_20261028_accel_v4_postrun_audit/verify_full_A_D47_block30.py：A_D47最终五路全谱及644个节点的本地只读完整性审计；未运行光学模型。
- work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_30/recovered_spectrum_A_D47/full_spectrum.npz：A_D47最终五ROI×20001全谱，block_30 exit0；holdout max_abs_R=3.905490342903661e-6，门槛2e-5；SHA256 89a3a05e7fcdb35b79254113b0f8bcd149436d7cfec32912526d1d4736261d8c。
- work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_30/recovered_spectrum_A_D47/full_A_D47_integrity_report.json：644节点及谱数组本地审计通过；来源数527新生成、117个经验证的历史缓存节点。
- work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_31/：B0全谱单卡运行回执的后续回收位置；2026-10-28 07:05:50 +08启动，使用RTX4090和冻结v4包。
- work/02_analysis_code/receiver_roi_integration_20261028_accel_v4_postrun_audit/verify_B0_block31.py：B0 block_31回收节点的本地只读审计脚本；283/283通过。
- work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_31/：B0 block_31回执及283个节点副本（199.000–375.250 nm）；软预算exit75，数据完整性报告通过。
- work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_32/：B0同冻结版本续算回执及539个累计节点副本；2026-10-28 08:04:00–08:59:09 +08，exit75，539/644，完整性审计通过。当前续算见block_33。

- work/02_analysis_code/receiver_roi_integration_20261028_accel_v4_postrun_audit/verify_B0_block32.py：B0 block_32累计539节点的本地只读完整性审计脚本；539/539通过，不运行科学模型。SHA256 7c560f87e9e75c0e095c9970b0ac3b6bb2c3252ae22b9aae507e0c8789109a65。
- work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_32/：B0 block_32软预算终态、远端身份/运行时/包校验回执及累计节点副本；exit75，539/644至535.250nm。
- work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_32/block_32_integrity_report.json：本地539节点审计通过报告；continuation SHA256 c034a75eb863cf4a4de64cd0a14dd0d834a1a1eb0f03415e2232e8b7a1ef81e3。

- work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_33/：B0续算回执、完整谱和累计644节点本地副本；2026-10-28 09:05:41–09:27:50 +08，exit0，holdout及本地审计通过。

- work/02_analysis_code/receiver_roi_integration_20261028_accel_v4_postrun_audit/verify_full_B0_block33.py：本地只读审计B0全谱与644个节点、holdout、原始/探测器样品参考数组和哈希；644/644通过。
- work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_33/recovered_spectrum_B0/full_spectrum.npz：B0五ROI×20001全谱，200–600nm，SHA256 `fa9863d91e6bcf56e1261ee66e1c03dceef30a4c0b24fe05f1d4c728e08cce03`；8个holdout max_abs_R=`3.134231946311239e-6 < 2e-5`。
- work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_33/block_33_full_B0_integrity_report.json：本地完整节点与全谱审计通过报告。

- work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_34/ 与 `block_34_nohup.log`：A_Yp按selection A_bad于2026-10-28 09:34:47 +08在RTX4090启动，当前进程PID 843319；使用冻结v4包。


## 2026-10-28 8769 可编辑参数 v4

- `work/02_analysis_code/optical_spectrum_web_cloud_oap_20261028_v4/`：独立本地 v4 源码、表单、参数契约测试、复现说明与任务状态；`work/02_analysis_code/optical_spectrum_web_cloud_oap_20261028_v3/` 保留。v4 本地静态/契约检查已做；未部署，绕过系统代理后确认当前8769为v3、网页任务列表为空；云GPU正被其他已运行任务占用。
- `work/04_results_and_datasets/optical_spectrum_web_cloud_oap_20261028_v4/`：v4 任务结果预留目录；本轮未生成光谱/GPU结果。
- `wiki/05_CodeNotes/Analysis_Code_Function_Index.md`：逐文件接口/验证等级。
- `wiki/01_Projects/TASK_WEB_PARAMETER_CONTROLS_20261028.md`：范围、状态、限制和恢复步骤。

- `wiki/01_Projects/TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01.md`：用户审核用B1共用像面五位置直接取样局部Zemax任务草案；区别于旧代码楔片分光B1。列尺寸/倍率预检、原生反射成像、衍射/通道响应、耦合与装配误差、资格边界及本地交付目录；400/440μm与倍率2仅名义待审候选。未派发、未执行、未修改现有计算/网页。

- `wiki/06_Issues/Receiver_ROI_2h_Check_20261028_1254.md`：原接收端三份P3/六组P4的Research验收、准确本地代码/结果入口、逐组输出SHA复核、M_R未实现理由、误加代P6的真实进程/范围纠正及automation-2暂停回读。M0已交付不等于DE收敛或实物资格；未合并越界计算。

- `wiki/01_Projects/TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01.md`、`wiki/01_Projects/B1_Shared_Image_Zemax_TASK_STATE.md`：2026-10-28用户批准仅执行P0，400/440 μm、|M|约2为主方案，50 μm为备用。第8节为实际派发的P0输入/输出/边界/验收说明，已向原Executor发送，不等于已执行；P1—P4仍未授权，代码和结果路径目前为交付约定而非已存在证据。

- 2026-10-28 14:20更新上述B1入口：P0已交付并核manifest及28项SHA一致，主方案名义裸纤净间隙60 μm和API许可证据通过，实物装配未确认。用户新批准提交P1，第9节为原生真实反射/固定共用像面坐标验证授权；已发原Executor，P2—P4未授权。独立`b1_shared_image_zemax_20261028_p1_v1/`三个work目录为约定交付位置，目前不当作已存在结果；P0原始清单不改写。

- `wiki/04_Experiments/B1_Multifiber_Imaging_Spectrometer_Survey_20261029.md`：一台成像光谱仪/面阵同步五根ROI光纤的原厂资料调研，列CP140五六通道、IsoPlane多轨演示、Kymera读出/光栅取舍、PoliSpectra低分辨边界及多纤Echelle实例；区分多行谱带、全带高分辨/级次排布、400 μm芯径与出纤NA/狭缝通光、校准/串扰。无代码/仿真/云端/采购或Executor新任务，不更改既有ILS/P1模型；外部原始链接和访问限制见页内。

- `work/02_analysis_code/b1_multifiber_connection_figure_20261029_v1/`、`..._v2/`：连接说明图的完整Matplotlib源码及JSON配置，v1草稿保留，v2避免纤芯连线歧义。逐文件索引与复现说明见`wiki/05_CodeNotes/B1_Multifiber_Connection_Figure_20261029.md`。
- `work/04_results_and_datasets/b1_multifiber_connection_figure_20261029_v2/`：报告图1正式PNG（4800×2550/300dpi）、文本可编辑SVG、渲染manifest和视觉检查记录；v1初稿同名v1目录保留。说明图非Zemax/非实测/非科学仿真，不改变既有宽带/分辨率未验证结论。

## 2026-10-29 薄膜计量方法、工业应用、成本与实时性综述

- `wiki/02_Literature/Thin_Film_Metrology_Methods_Review_20261029.md`：面向参考平面辅助宽带光谱干涉/五ROI七参数方法的定向文献调研；比较SR、SE、光谱分辨白光干涉、CSI/PSI、色散共焦、低相干测厚、XRR/HRXRD/EUV、OCD、皮秒超声、AFM/触针、截面电子显微及XRF/XPS，另述QCM。逐项记录单层/少层/周期膜的样品、精度指标类型、工业产品、采集/解算速率、具名采购金额与2026使用费用；外部原始链接、检索式和访问限制在页内。文献审查不升级项目仿真/实物资格；未执行科学计算、GPU/SSH或变更网页。

- `wiki/04_Experiments/Spectrometer_200_600_004nm_Feasibility_20261031.md`：200–600 nm同次覆盖、FWHM≤0.04 nm的补充调查与自行设计难度。核LTB当前宽带CCD配置/R15000并明确单通道候选与五纤组合未确认的区别；记录旧新Setup3命名冲突、2万横向像素预算的适用范围、Echelle/OEM多纤路线和真实装调/UV/标定难点。原报告新增补充入口，现有ILS/代码/模型不改，未派发/运行新任务；原厂链接及访问限制见正文。

- `wiki/04_Experiments/Multichannel_Spectrometer_Design_Budget_20261031.md`：按用户五路优先/三路备用、每路200–600 nm同曝光且FWHM≤0.04 nm编写的概念设计与成本核查；列Echelle/交叉色散/大面阵、入口通光、近Littrow手算、二维格式未验证边界、三路/两波段臂备选、供应商公开小件价格与110–260万元未报价工程预留的区别，以及D0–D3放行条件。无新增代码、仿真、远端、采购或Executor派发；不改变固定ILS/P1模型。外部来源逐项在正文链接。

- 2026-11-01补充上述设计报告第9节：原样链接arXiv:2401.00105v2 Figure 1交叉色散原理、Andor Figure 2级次布局及MAROON-X实际五纤局部帧，附作者/图号/来源、提取流程与适用边界。图片URL可访问，不下载或重绘；MAROON-X的五纤并非五个独立样品ROI，也不证明200–600 nm指标。新增ESO/Shelyak原始提取与标定参考，无科学代码或仿真执行。

- `wiki/01_Projects/TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01.md`、`wiki/01_Projects/Multifiber_Echelle_Zemax_TASK_STATE.md`：用户审核用独立Zemax任务方案；五路400 μm完整芯面优先/三路备用，每路200–600 nm、最终FWHM≤0.020 nm。规定低NA0.00625名义输入与高NA损失对照、原生约0.1倍缩像/有限口径Echelle/三棱镜/反射成像/固定名义8k面阵、同一全局探测器多级次、原生有限芯PSF与像元积分、串扰/覆盖/能量权重/数值资格及实际参数表交付。当前仅方案，待用户审核，未派发/运行；工作目录和结果报告只是约定位置，非已存在证据。Ansys官方方法来源在任务书第10节。

- 2026-11-01 14:27 +08更新：用户已批准上述多纤Echelle任务的三项假设和P0–P4执行，授权范围内自主定位修复/优化继续；任务书/状态已登记，拟向既有`STACK | Executor`派发。前条“待审核/未授权运行”仅为初稿历史，不代表最新授权；实际启动、版本与结果须看后续回执，批准本身不是执行证据。

- `wiki/01_Projects/Multifiber_Echelle_Zemax_Dispatch_20261101.md`：Research实际单次派发与接收回执；原Executor新turn `01a195cb-d0b0-70d3-85b0-078375e30978`于14:28:44 +08开始，active/inProgress，已明确接收本TASK_ID并执行本地进程/规则/API/材料前置核查；不把其旧B1 P1完成状态或消息送达等同本任务原生仿真/资格通过。

- `wiki/06_Issues/Echelle_Executor_Task_Mismatch_20261101.md`：核实新Echelle turn在上下文压缩之后改答旧B1 P0、14:33:17错误停止的证据；列实际新任务代码/探针及3项SHA，区分会话结束与科研完成，不把时间关联冒称已查清软件内部根因。
- `wiki/01_Projects/Multifiber_Echelle_Zemax_EXECUTION_ANCHOR.md`：本任务专用恢复入口，绑定唯一TASK_ID/REPORT_ID/状态/结果命名空间与实际断点；规定恢复/阶段/最终答复复核，以及待Executor实现的正确/错误ID入口校验。不是已安装全局防错机制。14:39已向确认停止的同一会话发一次纠正续行，详见派发回执。

- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v2/p0_task_identity_guard_test.json`：14:40:48 +08入口身份无追迹两例测试，正确配置返回0、旧B1/错误路径组合返回2，2/2通过，无光栅科研输出；只核本次入口防错，不代表全局回复防错或科学资格。源码/配置与登记SHA见问题审计页；逐代码文件索引由Executor本任务交付同步。

# 多光纤Echelle P2 Huygens原生响应与采样对照（2026-11-02）

- `wiki/01_Projects/TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01.md`：用户授权、阶段门槛、固定五路/完整400 μm芯/面阵/波段/线宽条件。
- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v60/`：五路37节点原生Huygens与复现说明；输入源数据/模型身份和限制记录在v60报告。
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/full_core_huygens_400nm.json`、`continuation.json`、`delivery_manifest.json`、185组`.npz/.txt/.CFG`、五路像元响应；400 nm/56级，所有场点完成。manifest唯一当前差异为日志在Tee追加最终行后变化，原件保留；185个PSF NPZ逐文件核对一致。
- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v61/`与`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v61/preflight_failure.json`：路径层级错误的只读预处理失败记录；没有读取PSF或启动OpticStudio。
- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v62/`、`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v62/pixel_integration_convergence.json`：0.5→0.25 μm像元中点面积积分对照；五路该单项数值门通过。
- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v63/`、同版本01模型、04结果、`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v63_console.log`：冻结v60引擎只改变瞳采样128→256，五路完整37节点Huygens均成功；五路FWHM变化2.13e-6–4.13e-6 nm、功率变化0.4317%–0.4746%，通过这两项既定门槛。
- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v64/`、相应01/04目录及外置控制台：每路一个最差边缘场点，原生比较512²像面下0.25 μm（保持128 μm窗口）和0.5 μm（扩大256 μm窗口），10/10完成，manifest完整。
- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v65/`、`..._v66/`及同版本结果目录：只读图像网格/窗口比较和去重审计；595/595输入哈希匹配，五组重复行一致。加密采样强度变化≤0.000076%；窗口扩大新增捕获强度0.390%–0.396%（仅五个最差边缘场点）。
- 以上是单波长/单级次下的局部数值收敛证据，不是全带覆盖或最终分辨率资格；像面采样、窗口扩大、源节点加密、波长差分和全带尚待验证。阶段报告：`wiki/04_Experiments/Multifiber_Echelle_Zemax_20261101.md`。


## 2026-11-02 Executor contextCompaction 串线修复

- `work/06_environment/codex_dual_agent/task_identity.py`、`orchestrator.py`、`native_handoff.py`、`mock_tests.py`、`task_identity_tests.py`、`task_identity_acceptance.py`：共享身份信封和task绑定、接收与最终验收检查；版本化副本/哈希及复现步骤见`work/06_environment/codex_dual_agent/versions/task_identity_fix_20261102_v1/`。离线39项通过，不含实时GPU或科研计算。
- `work/06_environment/codex_dual_agent/runtime/bindings/TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01.json`：保留 Research 原线程、旧 Executor 历史，新 Executor `01a19a64-0bd6-7472-a729-713d98ce8b5d`、请求/报告身份与v43真实检查点；task state SHA固定，非科研结果。
- `work/06_environment/codex_dual_agent/evidence/task_identity_fix_20261102_v1/acceptance.json`：39项离线测试摘要；`test_console.txt`为逐项记录。
- `wiki/06_Issues/Executor_ContextCompaction_Task_Crossover_Repair_20261102.md`：已确认的正确线程/旧内容串线结论、最小修复、派发边界、v43断点与验证局限。官方事件接口说明：<https://learn.chatgpt.com/docs/app-server>。


## 2026-11-02 双 Agent MCP 桥（第二阶段）

- `work/06_environment/codex_dual_agent/REPRODUCTION_MCP_BRIDGE.md`：代码、配置、模拟输入、命令和桌面发现失败边界。
- `work/06_environment/codex_dual_agent/evidence/mcp_bridge_20261102/`：MCP 交互、模拟任务入库、Research 桌面验证回执。

## 2026-11-02 常驻双对话调度器试验

- `work/06_environment/codex_dual_agent/resident_v1_20261102/REPRODUCTION.md`：独立版本、任务身份、测试和未完成验收的证据边界。

### 2026-11-02 多光纤Echelle P2源节点加密

- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v67/`及同名模型/结果目录：91节点源积分入口；v67在OpticStudio连接前因解释器缺pythonnet失败，回执保留。
- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v68/`及同名模型/结果目录：按复现说明使用POP_V2启动；2026-11-02 20:10:11 +08完成455/455原生Huygens场点，errors=0、OpticStudio自有应用关闭。
- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v69/`及同名结果目录：v63/v68只读37/91节点对照初版；报告中的节点版本标签误记v60，保留且由v70更正，不作为最终审计依据。
- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v70/`及`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v70/`：v63（37节点、256²瞳）对v68（91节点、256²瞳）的只读审计；两输入manifest实查563/563与1373/1373匹配，Huygens 640场有限/权重/坐标检查通过，固定探测器格点一致；输出清单2项匹配。结果为五路单色设置敏感性，不是严格收敛或全带资格。
- 依据：任务书P2完整芯源积分与收敛要求、v67/v68/v70 `REPRODUCTION.md`及对应`full_core_huygens_400nm.json`、`continuation.json`、v70审计JSON/CSV。37/91节点集不嵌套；v70脚本和输出SHA记录在本地delivery manifest及报告中。
- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v71/run_181node_core_huygens_400nm.py`及同名REPRODUCTION/模型/结果目录：在现有固定本机Zemax模型上采用181个等面积源节点/纤芯，计算905个400 nm/56级原生Huygens PSF。2026-11-02 20:20:50 +08启动；2026-11-02 20:23:20 +08状态为6/905、errors=0，Python/OpticStudio进程仍在运行，未完成结果审计。
- v71来源和路径依据：v43完整芯源包、v53固定几何、v55源瞳门、v57固定模型/场偏移、v59图轴门、v63 37节点同256²瞳比较数据。运行命令/输入/验收限制见v71 `REPRODUCTION.md`；完成后继续更新此条和清单状态。
- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v71/`及同名模型/结果目录：2026-11-02 21:46 +08按用户要求暂时挂起v71；Python PID 25332 / OpticStudio PID 1848仍存活。continuation 286/905、errors=0，286个256² NPZ数组有限；纤路1完成181点、纤路2完成105点，尚未生成完整像元积分/LSF及delivery manifest。详见实验报告与任务状态页新增暂停记录。


## 2026-11-02 多光纤 Echelle Python 处方复核 v5

- `work/01_simulation_models/multifiber_echelle_zemax_20261101_v20/native_conical_echelle_fixed_finite_prisms.zmx`、`..._v57/v55_huygens_field_shift_validation.zmx`、`..._v71/fixed_v57_181node_full_core_400nm_order56.zmx`：固定处方文本，供只读解析坐标断点、曲面、光栅和口径。
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v20/native_p1_seed_report.json`、`surface_table.json`：原生12面姿态与五条纤芯中心射线的逐面位置/方向；几何复核基准。
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v57/field_shift_validation.json`：五路中心场 detector-local chief-ray 终端坐标。
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v71/continuation.json`：当前181节点续算报告及保存内容边界；没有逐面光线数组。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v5/REPRODUCTION.md`、`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v5/validation_report.md`：代码复现方式、指标和限制。
- 坐标断点旋转约定参考 Ansys Optics 官方说明：[Rotation Matrix and Tilt About X/Y/Z in OpticStudio](https://optics.ansys.com/hc/en-us/articles/42661777200403-Rotation-Matrix-and-Tilt-About-X-Y-Z-in-OpticStudio)。官方文档说明默认 intrinsic X→Y→Z 旋转和顺序标志；本地复算以保存的 v20 原生位姿独立核对。

## 2026-11-02 多光纤 Echelle Python 独立处方复核 v6

- `work/01_simulation_models/multifiber_echelle_zemax_20261101_v41/native_clear_fixed_three_biconic_echelle.zmx`、`work/02_analysis_code/multifiber_echelle_zemax_20261101_v41/config_p1.json`、v41 `surface_table.json` 与 `native_biconic_replay.json`：固定处方、源配置、面位姿/口径及材料参数。
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v43/native_physical_bundle_{200,400,600}nm.npz`、`biconic_physics_and_dispersion.json`：三锚点原生源方向、逐面坐标和损失标记；只作少量程序校核。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v6/validation_report.md`、`source_to_detector_validation.json`、`order_branch_scan.json`、`manifest.json`：独立几何证据、全工作级次有限扫描、SHA-256输入/产物清单与验证限制。

- v7 Python diffraction prototype: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_pupil_fft_fullwindow.py` plus `REPRODUCTION_v57_pupil_fft_fullwindow.md`; result evidence at `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/CHECKPOINT_v57_pupil_fft_fullwindow_20261103.md` and associated JSON/NPZ. Bound to frozen v57 ZMX SHA DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB, v53 surface-table SHA 66A10D25B4E2BFB9087C9F9C5E86A0F0724CD7A2DD57FB1413787C96CC8ED6E5, and v60 source-node table SHA D5361BD4C55CE2196FE7C1D7AD1BE982CA6A0E6817215D4DABC3542D7DC0980B.


## 2026-11-03 多光纤 Echelle v75 后处理恢复

- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v75/audit_and_rebuild.py`、`REPRODUCTION.md`：只读审计v71/v72已完成数据、复用保存的模型计算400 nm/m56局部主光线色散，并重建五路像元LSF；不重跑Huygens。
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v75/reconstructed_report.json`、`continuation.json`、`delivery_manifest.json`、`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v75_console.log`：905场点身份/内容、色散/LSF指标、3800条哈希清单及运行提示。
- v71/v72结果与两版失败回执v73/v74作为历史输入/失败证据保留；v75仅适用400 nm、m56锚点，非独立Python全带验收或最终全带结论。


## 2026-11-03 v57几何标定与整芯FFT原型

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_geometry_refined_0p25nm.json`：v57固定处方五路中心线/工作级次在0.25nm采样的几何源；不含完整芯/NA/实体边界。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_calibration_0p25nm_holdout_0p125.json`及`CHECKPOINT_v57_fixed_calibration_0p25nm_20261103.md`：375条分支PCHIP几何标定及17,508个0.125nm独立直接追迹留点，明确色散与跨色散误差。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_calibration_0p25nm_holdout.md`：命令、环境、输入及L1/L2/L3范围。
- 新增`v57_fullcore_psf_fft_convergence_400nm.py`：首个每源点独立波前/PSF并非相干累加的400nm全芯原型；完成状态随后记入v7检查点。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_psf_fft_400nm_f01_m56_N37_nr32x64_sub0.5.json`, `.npz`, `manifest_v57_fullcore_f01_400nm_m56_N37_nr32x64.json`：37点全芯有限求和图、逐源像素结果、窗口能量/LSF指标及逐点SHA；仅f1/400nm/m56的32×64瞳原型。复现：`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_fullcore_psf_fft_400nm.md`。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_lsf_candidate_schedule_20261103.json` — 固定v57中心线几何的全带交接/低余量候选表，739 bracket、722合并纤路-波长窗；SHA-256 `C2AC8D7A91204F66690E14E74CAEEF4EAB5F9DDE918F09D6812ECA460E797238`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/CHECKPOINT_v57_fixed_calibration_0p25nm_20261103.md` — v7固定波长映射、芯/瞳/像元局部敏感度、命名碰撞审计和全带候选筛查检查点。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_finite_core_handoff_screen_v1.py` — 全带候选交接窗的有限源点主光线筛查代码；运行态和输出见v7结果目录日志/JSON。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_finite_core_handoff_screen.md` — 全带几何筛查复现说明，含v1坐标逻辑失败、v2修正、输入/输出哈希及数值边界。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_finite_core_handoff_screen_v2_absolute_nodes.json` — 固定v57、全带交接窗口及最低中心线余量的有限源chief-ray筛查输出，SHA-256 `8B0736FF8B58C2ABC88629E8A3ACC5C217D346B9C50AAFD3FE0AF93D73388FC7`。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/corepsf_masked_v8_v2/f5_365p5_m60_N37_p32x64_sub0p5_w101/result.json` — f5/365.5nm/m60，37节点/101²有效面阵mask后局部LSF；SHA-256 `AF25CAF28BC4D1FFC3769D7EDAA0B585C960B9A7597B6FA820E078FEA40DCF93`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/corepsf_band_v5/f5_365.5_m60_N37_p32x64_s0.5_w101/checkpoint_invalid_unmasked_pixel_pipeline.json` — 中断的28节点未掩膜图/进程清单，作为错误管线回执保留，不作科学结果。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_finite_core_handoff_screen.md` — 有限芯几何筛查、窗口mask后处理和相应证据边界。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/CHECKPOINT_v57_center_array_and_three_order_extraction_20261103.md` — m60–62物理纤芯中心绑定、局部与整8192²面阵功率集合审计、固定三阶提取口径和剩余误差界。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v7_three_order_array_audit_v1/summary.json` / `per_node.csv` — m60–62、365.5nm、N37/32×64瞳的111项逐源局部窗/整阵列功率比较。汇总SHA `BBE1F7135A644421F1EB3153C2C492CC0F06ECB20AC70DAF7379ADD4989BE5E8`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_m60m61m62_fibercenter_fixed_2d_extraction_N37_v2.json` — 三阶PCHIP、固定二维窗口和9µm原生谱样本局部提取；SHA `D5A29603FD3419D93629F0B17223FB18C8D2A647FA0F19471BFC456985F88CE5`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_center_array_three_order_extraction_20261103.md` — 可复现命令、环境、哈希和L1/L2/L3边界。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/corepsf_masked_band_v1/f5_365.5_m62_N37_p64x64_s0.5_w101/result.json` — m62固定N37，径向瞳64×64、101²窗口结果；SHA `424C50B8F746D33009452614D73639AD3F87A25C46BFA18ADD99D108CD34D627`。Parseval0.452999，窗口FWHM约0.046995nm，显示对p32显著变化。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/corepsf_masked_band_v1/f5_365.5_m62_N37_p128x64_s0.5_w101/result.json` — m62径向瞳128×64；SHA `375F18E32D1F2C110F5E6655BC4B9EB08E68A8B4103BC88B7DDF29B0CEC7A8F3`。Parseval0.456541，101²窗口捕获97.568%、FWHM0.075601nm；仍未收敛。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/corepsf_masked_band_v1/f5_365.5_m62_N37_p256x64_s0.5_w101/result.json` — m62 radial pupil NR256×64, N37, 0.5µm subpixel masked-pixel map; SHA `8BEAE958B29541D8E3B94796464ED65554A810F4BF18CD833C362FF7660446F1`; Parseval 0.519215, 101² capture 95.0203%, FWHM 0.069471nm. Still strongly nonconverged versus NR128.
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/CHECKPOINT_v57_center_array_and_three_order_extraction_20261103.md` — NR32/64/128/256 m62 pupil sequence; shows >0.001nm instability, no FWHM verdict.

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_center_tilted_RS_fixed_pixels_v1.py` — 新增独立的物理纤芯中心/实际倾斜面RS/像元面积积分原型脚本；静态编译通过，待数值运行与误差收敛验证。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/corepsf_masked_band_v1/f5_365.5_m62_N37_p128x128_s0.5_w101/partial_interrupted_manifest.json` — 8/37 source nodes of m62 NPHI128 diagnostic, intentionally stopped; SHA `19466100487BFB67B59C64569BB9835166B5044C6E299926052C7E4A36DFB5B9`; explicitly not an aggregate result.

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/tilted_RS_fixed_pixel_v3/f5_c_365.5nm_m61_fit64x128_patch101_sub3.json` / `.npz` — 实际倾斜sensor、fiber5物理中心、m61局部图；FWHM0.16588nm、边缘能量3.9745%，窗/瞳未收敛；JSON SHA `DC5BF9235B56F095594947423DD1562E2DB2C4407CCB27C53FB8A008134AD6DA`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/tilted_RS_fixed_pixel_v1/failed_run_manifest.json` 与 `.../tilted_RS_fixed_pixel_v2/failed_run_manifest.json` — 两版真实倾斜像元脚本失败记录，无科学输出。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_center_tilted_RS_fixed_pixels_v3.py` — 真实倾斜面分块RS及固定像元积分原型，多个patch级别已运行但未收敛。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/phase_sampling_audit_v1/result.json` — v57 m61/f5/365.5nm actual detector target phase-gradient sampling audit; 72 records, necessary condition only; SHA `CECA2987778959A651332FD8E5D8C5DB27A5DAF0DA8D934937DF597B64D242E3`.
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/tilted_detector_airy_control_v6/result.json` — corrected source-normal RS ideal tilted-plane Airy/pixel-integral control; SHA `7415DE1C37FF4656A5BCA0F7EBCFFA695BBCA165EC86451B42DC878DE8975DDE`. Earlier receiver-normal kernel controls v3–v5 are invalid for comparison with v5 and are retained only as diagnostic artifacts.
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_center_pixel_phase_convergence_v2/result.json` — actual v57 single-pixel phase/pupil convergence, strongly nonconverged, no FWHM claim; SHA `CBF5562C68B5F28BAFA73361A680F7645B08876AE5A6247D4917D06D4AA6E3D3`.
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/CHECKPOINT_v57_center_array_and_three_order_extraction_20261103.md` — v7 checkpoint updated with phase, control and actual pixel convergence evidence.

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_handoff_midpoint_top50_fine_recheck_v1/`：739个固定v57 handoff括区的midpoint/端点直追、二分结果及Top50 margin局部加密。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_all_order_handoff_coverage_recheck_v1/`：handoff左右/中点、200–220nm密网格及Top50候选点的m37–111直接几何追迹。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_schedule_coverage_postprocess_v1/`：将all-order追迹限制到既有branch-segment candidate orders的几何筛选。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_handoff_allorder_pixelarea_20261103.md`：本阶段代码、环境、命令、SHA及诊断适用边界。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_lsf_sampling_definition_audit_v1/README.md` — v57 RS line-profile versus 1D 9 µm bin sensitivity; estimator mismatch audit, diagnostic only.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_core_na_handoff_edge_screen_v1.py` — source-core + NA geometry screen, handoff, band-edge, and low-margin samples; running as PID 28500; finite angular sample only.
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_lsf_sampling_definition_audit_v1/half_crossing_oscillation_audit.json` — raw versus binned profile half-height crossing multiplicity at nodes 1/19.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_core_na_direction_boundary_screen_v1.py` — exact NA disk-boundary direction sample runner, prepared as a separate checkpointed stage.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_core_na_direction_boundary_screen_v1.md` — reproduction scope and commands for that stage.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullband_core_na_candidate_grid_v1.py` — prepared full-band 2 nm source-core/NA/candidate-order geometry screen; 2,239 candidate-order samples.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_fullband_core_na_candidate_grid_v1.md` — run scope and reproduction instructions.
- `wiki/06_Issues/V57_Physical_Occlusion_Modelability_20261103.md` — v57实体遮挡输入核查；关联任务书、固定处方/表、Python `BODIES={}`模型和机械CAD文件检索范围；clear-aperture-only不构成实体遮挡通过。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_core_na_direction_boundary_screen_v1/` — 2026-11-03启动的v57精确 rho=1 NA圆周方向补样（PID 23024，BelowNormal）；独立于内部16方向 fullband screen，边界有限采样不是连续NA证明。

- work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v2.py 与 REPRODUCTION_v57_fullcore_direct_tilted_RS_extract_v2.md — 独立单支路有限芯面像元积分直RS锚点，阶段性诊断，参数化结果目录见 work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v2/。

- work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_fullcore_direct_tilted_RS_extract_v3.md — 0.125nm独立校准留点、全芯直RS像元面积积分v3复现说明；v2标定失效审计位于其结果目录。

- work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_fullcore_direct_tilted_RS_extract_v4.md — 31×31 ROI/NR32×64全芯像元积分RS锚点复现说明；参数目录与当前PID记于Echelle任务状态。

- work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_fullcore_direct_tilted_RS_extract_v5.md — 同输入扩大ROI至51²的窗口收敛比较复现说明。

- work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_aggregate_v57_fullband_candidate_union_v2.md — 独立重算全带候选order几何union及条件限制；输出包含逐路/波长/级次acceptance。

- work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_fullcore_direct_tilted_RS_extract_v6.md — 101²固定ROI的直RS全芯像元积分复现说明。

- work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_fullcore_direct_tilted_RS_extract_v1.md — 首版交点索引错误失败记录与复现命令。
- work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_aggregate_v57_fullband_candidate_union_v1.md — 第一版部分快照/余量字段范围限制，完整复核见v2。

- work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v77_serial/continuation.json、complete_run_manifest_final.json及同目录输出 — v77串行400 nm/order56五路中心场吞吐记录、输出完整性复核。
- work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v77_parallel_a/continuation.json、complete_run_manifest_final.json — 双实例A记录。
- work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v77_parallel_b/continuation.json、complete_run_manifest_final.json — 双实例B记录。
- work/02_analysis_code/multifiber_echelle_zemax_20261101_v77_serial/REPRODUCTION_FINAL_ADDENDUM.md及parallel_a/parallel_b同名附记 — 运行后吞吐、CPU快照、警告与结果资格说明。
- wiki/04_Experiments/OpticStudio_Parallel_Huygens_Throughput_20261103.md — 串行/双实例实测对比、资源阶段限制、全带成本场景估算与后续分层建议。

- work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p101_s3/result.json — v6全芯p101完成数据及固定ROI截断指标；不用于有效FWHM验收。
- work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_fullcore_direct_tilted_RS_extract_v6_p101_checkpoint.md — v6 p101阶段复现与结论边界。

- wiki/01_Projects/TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01.md §6 — 数值加密后总接受功率变化≤1%的任务书门槛；没有明确规定最外像元边缘占比。
- work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_roi_overlap_audit_v1/result.json — v6 p101/p201固定中心重叠像元逐点一致性及扩窗总功率占比审计。
- work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_v57_fullcore_roi_overlap_v1.md — ROI重叠审计复现、输入与门槛适用范围。


## 2026-11-03 Python验证续核
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_primary_na_handoff_angular_refine_v1.md` — 主方案NA=0.00625交接两侧、波段端点、最低余量的有限rho×phi筛查；记录schedule/source/model哈希，状态仍为几何筛查。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_angular_refine_v1/checkpoint.json` — 独立append-only运行检查点；运行PID26332，初始30/1492组；clear apertures only、BODIES={}。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_chunk_consistency_audit_v1/result.json` — 26个node_01固定像素在RS query chunk16/32/64下误差和耗时；SHA256 `511ABEA007D030BCE916D541DCD30F102C1AA07FC294B09A731837449A154663`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_roi_profile_projection_audit_v1/result.json` — p101/p201重叠像素和固定色散列/cross-strip窗口审计；SHA256 `5EDF411AC45AD405E14BA73F1947199385BFC5478AB47534BA201B82E8FCDC64`。
- `wiki/01_Projects/TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01.md` §P2/§P3/§6/§7 — 要求9µm二维像元面积积分、独立标定的冻结提取窗和波长解、数值稳定性门槛；未指定固定跨色散行数/µm aperture。§P3串扰1e−3是初始筛选建议，不应冒充正式固定窗。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_v57_fullcore_chunk_consistency_v1.md`、`REPRODUCTION_audit_v57_roi_profile_projection_v1.md`、`REPRODUCTION_aggregate_v57_stress_na_loss_v1.md` — Python验收支路的分块一致性、ROI投影、压力NA首损汇总复现说明。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_stress_na_loss_summary_v1/summary.json` — 按NA分层的压力情景汇总，SHA256 `2A2104AE67CFC306FF0EEF5C5D7807D5F9CF979551C9465AE975B28CDD875B14`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_midpoints_angular_refine_v2.py`与同目录`REPRODUCTION_v57_primary_na_handoff_midpoints_angular_refine_v2.md` — 每个0.25nm handoff bracket中点加密到0.125nm、嵌套8×32角网格及rho=1×64独立边界。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_stress_na_loss_summary_v1/summary.json` — stress NA失光分层结果；脚本`aggregate_v57_stress_na_loss_v1.py`、复现说明同目录。


- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_direct_rs_backend_v1.py`、`v57_fullcore_direct_tilted_RS_extract_v7_backend.py`、`REPRODUCTION_v57_fullcore_direct_tilted_RS_extract_v7_backend.md` — 新增直接RS NumPy/CuPy隔离后端；来源SHA/远端SSH只读探针与阻塞状态见`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6.py`及`wavefront_huygens_pilot.py` — GPU迁移源代码；冻结SHA分别为`0A42837A4FE82740685D4C63A7A4951CDF3D9CC5B539358C78B2F3D152095440`和`86185C05D663A81310759ADC57128D90531C92DD63DD706AE038784810EAE915`。
- 主机`ubuntu@36.103.199.179:22`：显式共享key、公钥认证和严格主机密钥策略下TCP连接超时，未取得当前在线主机指纹、GPU、驱动、持久盘或计费属性；不提交GPU计算。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3.py`：v57主NA关键点局部严格父子采样器；当前仅静态/网格构造检查，未执行。读取v1/v2阶段JSONL和冻结candidate schedule/v60 source table；SHA `1118A41E89231CA107726541A32BDF332CD5AFACFB8945E3F97AF90B6309925D`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_primary_na_local_nested_v3.md`：v3运行命令、输入绑定、角度/径向父子规则及验证层级。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_margin_units_v1.py`：由detector_xy_mm独立派生活动阵列margin；已读v1/v2固定快照SHA见summary，审计脚本SHA `A34D34BBABE923CB3141790955ADC70F9B42A011A28252421F61D5A6B7A99873`，summary SHA `3EF407D3D815774EC433D11050EE7147D923D1FC907850D735D77BFBCBEA2037`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_angular_refine_v1/MARGIN_UNIT_ERRATUM.md`、`v57_primary_na_handoff_midpoints_angular_refine_v2/MARGIN_UNIT_ERRATUM.md`、`v57_primary_na_local_nested_v3/MARGIN_UNIT_ERRATUM.md`：说明旧edge_margin_px字段×1000错误，原JSONL/状态字段保留。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix.py`：独立修正后的v3追迹脚本，SHA `1DC31A388F0EEDCFFDBC4D7E052AAFD70F0655AC8F97F366CBEDA809CA4D5FB0`。

- `wiki/01_Projects/MULTIFIBER_ECHELLE_FIXED_EXTRACTION_RULE_V1.md`：基于任务书P3与p101/p201条带审计提出的候选固定提取/独立留点规则；不是任务书数值规范，当前未冻结数值cross-dispersion aperture。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_multigroup.py` 与同目录复现说明：v1/v2活动快照驱动的8组主NA局部nested复核；脚本SHA `CFF7BF063C0354F40146047844BE4FB07D3AE98E1849910F13CD15362D9075C6`。结果独立写入 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_multigroup/`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v1.py`、复现说明与 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v1/candidate_selection_manifest.json`：基于固定字节前缀的后续nested追迹分层候选清单；manifest SHA `199341B73333A3DAB1693D58F31BA2FE309F913573D8BFB4FE0E14E944145A63`，输入prefix SHA及缺失覆盖在manifest内。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v3.py`与复现说明：修正coverage分母遗漏无探测器交点方向及JSON非标准`-Infinity`；基于fixed-prefix生成的partial候选manifest SHA `86B3A9AD89BF9D271B959273A76B953118465A03C8E62F012D449B90180C6390`，输入prefix hashes/缺边情况在manifest。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v4.py`、`v57_primary_na_local_nested_v3_marginfix_stratified_highband_v1.py`及各自复现说明：供首批完成后更新固定prefix候选并将高段/交接组提升到full37的隔离路线；高段runner已对partial manifest做无trace数据/权重检查，尚未启动。


## 2026-11-03 Python验证新证据
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_multigroup/`：首批8组局部几何输出；groups.jsonl SHA256 `d4771ee3c374b33d58c225c4554cec6baa7d881b15e6b7844a73ac42d0ebc61b`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v4/candidate_selection_manifest.json`：32项有限样本候选；SHA256 `06CF99D05FCA9D3617B7875EC5A61618D3E2ABF138B46F1F4674759BED346F52`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_stratified_highband_v1.py`：fiber1–4、λ≥400nm候选提升为完整37芯节点；启动PID10156，尚待首组checkpoint。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v5/candidate_selection_manifest.json`：v1/v2固定prefix下35组，五纤两端存在；manifest SHA256 `1AF1097CF8DD87E98DD3DEAA128930843D1CD1EFC1C4B7DAFD3405CF863CB434`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_f5_v2/`：v5驱动的f5 promoted-full37独立追迹批次，PID24680运行中。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_stratified_highband_v1/groups.jsonl`：首组f1@600nm/m37/full37，SHA256 `3F60FEF980AC25C4604F61DB06118B2C41BE948F254D59F8327462DBF4FF04EA`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_primary_na_v3_stratified_selector_v5.md`：selector v5固定prefix哈希与执行命令。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_f5_v2.py`：基于v5的f5 full37 runner，SHA256 `812F67775840478302ECD3F9085910EFFC29BEF20CB13BD5FD12E86586E7FDDA`。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_f5_v2/groups.jsonl`：f5@600nm/m37首组，SHA256 `0B41A420495037EA111C1772A9482B4AEA59B84507D7CF502A37D3A983C23819`。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_extraction_calibration_plan_v1/manifest.json`：从schedule hash生成的名义/交接/留出响应计划，SHA256 `4B152241907DF6B0AA8E629855C3446632733738A4F76C2199223D5C239EEF78`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v1/`：首个f5/400nm/m56全37像素面积响应pilot，PID17240运行中。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_w90_from_pixel_map_v1.py`：像素图cross-dispersion W90候选诊断脚本；SHA256 `FF2A5589600DBF253F0F57D64430451FFD1C55B73DDE41B0C3CF45A1F74D4543`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v1/f5_400nm_m56_nr64_np128_p101_s3/checkpoint.json`：首个全芯标定响应pilot的第1节点检查点，SHA256 `609CF9018F5606D26C9B99830B3B45154DCB7925D6B1D483D77077EE913BFC23`；结果只作ROI/拟合诊断。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2.py`：201×201全芯fixed-aperture候选响应runner，SHA256 `0A762BB9B51F91A663E6837CA14EBE44314171F562F2FD761AD008EFBAE072F6`；复现说明`REPRODUCTION_v57_fixed_aperture_calibration_response_v2.md`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/`：宽窗校准响应输出及逐节点checkpoint，PID21112运行中。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v3.py`：参数化校准response runner，SHA256 `49DC44008BCE071BEA18F579D0793608C75174BF2C2E21FC2A1689FC691B9B29`；不活动、不覆盖v1/v2。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_fixed_aperture_calibration_response_v3.md`：v3输入参数顺序、manifest绑定检查、命令与输出约定。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_midpoints_angular_refine_v2/summary.json`：722组有限采样handoff覆盖统计，SHA256 `2BA6EF88F5BED69A6E79D078603CD5256EEA6CA8B8740C827DC99D942A6DEA41`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_midpoints_angular_refine_v2/groups.jsonl`：该批逐组原始追迹，SHA256 `DA8CD6BC149DF30879229680A6797721ADD657F3D157AFDC1313552C03C9E084`。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_handoff_v1_v2_margin_comparison_audit_v1/INVALIDATION.md`：明确保留但禁止引用的旧margin审计原因。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_handoff_v1_v2_margin_comparison_audit_v2.py`：使用探测器XY重算像素余量的审计脚本，SHA256 `0C2C6A05A7ACA3299C842E33ACD40A63F3992CE004D0F3E655A3ED500C474859`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_handoff_v1_v2_margin_comparison_audit_v2/summary.json`：修正后的v1/v2同波长有限网格margin对照，SHA256 `C737D67B204B08E9F10C1F373B08410A567B12F2621C63C4BA67F6E36CE89135`。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_handoff_v1_v2_margin_comparison_audit_v2/KEY_MATCH_ERRATUM.md`：完整key重核为v1/v2精确交集0；旧same-fiber/wavelength四项不能作paired refinement；raw `edge_margin_px`字段×1000错误，绝对margin应从detector_xy_mm重算。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_true_nested_v3.py` 与 `REPRODUCTION_v57_primary_na_handoff_true_nested_v3.md`：722个v2 frozen handoff groups上的真nested v3；父样点坐标断言、rho² Voronoi径向权重、独立Halton holdout、corrected detector margins、可恢复逐组写入；本轮PID9424运行。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_true_nested_v3/validate.log`：validate-only结果含722组、父点映射计数与权重和；未做光线追迹。


- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/checkpoint.json`：全阶全芯2nm几何筛查首检查点，2,275/75,375 order样本、44,622,000目标射线中的1,346,800条已覆盖，PID5452运行；逐order源数据为同目录`order_samples.jsonl`，当前checkpoint行哈希记于该文件。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_geometry_coarse_2nm.json`：2nm×75阶×5纤中心线输入网格；75,375样本中4,109到达探测器平面、2,239落在有效阵列，另有71,266条trace failure。它不等价于有限芯全域覆盖。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_core_na_candidate_grid_v1/summary.json`：已有2nm candidate schedule全芯37节点×16方向筛查，2,239 order样本/1,325,488射线；只覆盖schedule候选级次，不能代替全部m37–111。

## 2026-11-03 SI06：Yun、Joo 2018用户提供全文

- 外部只读来源：`C:/Users/wuxianzhi/Zotero/storage/JPC6ENX3/Yun和Joo - 2018 - Novel combined measurement system to characterize film structures by spectral interferometry and ell.pdf`；16页，SHA256 `92d4d6040a90f80b511a992d7bf60a86e4f65da16654b31293413cca53d5cea0`。DOI `10.1364/OE.26.034396`。PDF pp.3–7方法、pp.8–12实验/表1、pp.14–15限制；渲染核看pp.3、12、14。文件位于用户Zotero库，保留原位置，不复制到wiki。
- 用途：`wiki/02_Literature/Thin_Film_Metrology_Research_Matrix_20261101.md`既有SI06升级全文证据，新增§25及时间/先行工作边界；主体仍76项。分开记录单层参考差、四层重复性及商业SE比较差；不将文献结果当作本项目实物资格。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1.py` + `REPRODUCTION_v57_allorder_fullcore_primaryNA_2nm_v1.md`：全部75阶×201个2nm点×5纤、37芯节点×16主NA方向的全带几何screen runner及复现步骤；runner SHA256 `2AB76DAF8CB85CC3093A6522F801B570CB23573D1CDC738F6F4053533B5F4BF3`，复现SHA256 `9552AD083B6919039FD310C493FAF2DACA5621788CB58C11DA5A7E2DD712DDAD`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/order_samples.jsonl`：2,500/75,375进度checkpoint的逐order数据前缀，SHA256 `5FD39C6E35A3CD0FF9699AB297B1E7FF0BF2627AD4CDE7EBAB51EA655B6130ED`；进程PID5452仍运行，数据仍会追加。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_v1_v3_common_nodes_audit_v2.py` + `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_nested_v1_wavelength_mode_match_audit_v2/summary.json`：v1/v3已落盘前缀按fiber/λ的共同芯节点audit；当前匹配1组，仅作不同source_mode的有限几何比较。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/GEOMETRY_MARGIN_ERRATUM.md`：运行中v1余量字段单位混入勘误；接受mask仍有效但`min_edge_margin_px`不可用于排序。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v16_body_binding_audit_v1/summary.json`：v16/v57实体几何绑定审计；旧hull无法由同名面经单一刚体变换绑定到v57，v57机械外形/安装体未定义。
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v16/finite_bodies.json`：旧v16 3个160mm物理棱镜hull；仅作为被审计来源，禁止未经绑定转用于v57遮挡。


## 2026-11-03 v57 independent model binding

- `work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx` — frozen v57 sequential model; SHA256 `ddcbbed83efc1656b5edc7170bdbbaa61c306c23f2a4b44ac659d04e98f9aeeb`.
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53/surface_table.json` — named surface pose/source table; SHA256 `66a10d25b4e2bfb9087c9f9c5e86a0f0724cd7a2dd57fb1413787c96cc8ed6e5`.
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/input_binding.json` and `prescription_table_v57.json` — fixed task identity, surface order and derived v57 prescription; hashes recorded in `v57_surface_material_binding_audit_v1/summary.json`.
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v41/native_biconic_replay.json` — native SUPRASIL_1_2A coefficient/range record and catalog hash consumed by existing Python propagation code; it is a material-data provenance record, not proof that V41 geometry applies.
- Audit: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_surface_material_binding_audit_v1/summary.json` (SHA256 `f22f291025c9c1f7f8962ef20b23405d4482ec338c898dfba8b4532f42c7be25`); reproduction code and command listed in code index.


## 2026-11-03 candidate envelope preparation

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_lsf_candidate_schedule_20261103.json` — frozen branch/order assignment source for the prepared 1 nm screening set.
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v1/task_manifest.json` — 4,481 assigned keys plus adjacent-order sensitivity keys; finite 1 nm/16-direction geometry manifest only; SHA256 `2E7F8D49A60E9A9FC4A95DFA5905A529479869ED060E8D918CD31C9FA58FF706`.
- Runner SHA256 `A6A2A80CC9DCDA44B2DB0493837EE300F27F0852710B07CB0FC3D54DDACB62BE`; see corresponding reproduction note for validation status and run command.


- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/v57_allorder_run_input_binding_v1.json` — companion snapshot linking all-order runner/checkpoint hashes to frozen v57 ZMX, V53 surface table and material binding audit; SHA256 `5F820A48D97D95D848FBF772F7E4509FB1ED116FFD0979CFC0C25C982B624C43`. Snapshot hashes must be refreshed after active scan completion.


## 2026-11-03 all-order exception classification and risk-envelope preparation

- Active partial source: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/order_samples.jsonl`; exception `first_loss_counts` are legacy catch-all indicators, not physical clipping labels.
- Exception classification implementation: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_exceptions_v1.py` (SHA256 `056985F7A790B0F1D9975DF033B1B8B3D4C38DA3FF011CF9EA67675D834EADAD`); full result is gated until complete v1 JSONL/checkpoint/summary hashes agree. Partial preflight only; no conclusion yet.
- Prepared risk-enriched 1 nm runner: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v2.py` (SHA256 `078CA1EB7FF2F18E590E38A0FAEB254545245D102D5A4350CA7DF8BF6C55E27B`); waits for the complete all-order JSONL and includes hit noncandidate and exception orders plus neighbors.


### 2026-11-03 v57 1 nm risk-envelope runner v3 exception correction

- Preserved v2 unchanged as an invalid, unrun draft: its exception handler returned before initializing `recovered_exception`, so a non-`ok` status could raise `NameError`; the original catch did not retry or distinguish nonpropagating grating orders.
- Added `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v3.py` (SHA256 `A907BF9ED885593369484334088082B40D83AB0A911D1EF421DE0B7222B43307`) and `REPRODUCTION_v57_candidate_envelope_fullcore_primaryNA_1nm_v3.md`. New output directory is `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v3/`; no manifest or trace data has been generated.
- v3 initializes retry state, retries each caught propagation exception once, maps repeated `ValueError: nonpropagating grating order` to `nonpropagating_order` / `grating_equation_nonpropagating`, and keeps other repeated exceptions as unresolved `exception`. Summary counts these classes independently. New adjacent-order records carry both risk/exception provenance arrays.
- `py_compile` passed. Mock tests passed for repeated nonpropagating and unclassified exceptions and synthetic task-expansion provenance. No numerical simulation, manifest generation, or active-process operation was performed. L1 static validation only; v3 still must wait for complete/hash-consistent 2 nm all-order inputs before manifest preparation.


## Independent v57 full-band continuation (2026-11-03)

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/checkpoint.json` — current finite-grid all-order scan checkpoint.
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/resume_20261103_1239.stdout.log` and `resume_20261103_1239.stderr.log` — recovered-run output/error logs.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_exceptions_v1.py` — read-only exception preflight and gated full retrace classifier.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v3.py` — corrected 1 nm envelope runner, pending completed 2 nm input gate.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v4.py` — corrected area-weight-normalized 1 nm envelope; static compile only, pending parent 2 nm completion; SHA256 `DBDE2420CC5FDE37A6B9714146C1B339749BB44B0BD1CDD4BA534ADD6782614B`.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_completed_pairs_v1.py` — read-only completed-pair coverage audit; current timestamped snapshot is under the v57 2 nm result directory; code SHA256 `3536F477861DA8567B2D5954CC819BC8EC27C6FF4DA816D25FBAF9DA91EC52F9`.
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_partial_allorder_exceptions_v1.py` — frozen-prefix partial exception retrace; source snapshot manifest SHA256 `64FED7216940D7A75FE80E905AE44A7C4F5781EFA4FA9D32D67754C874EC4AC3`; output under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_exception_partial_classification_v1/`; final full-scan classification remains required.
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_exception_partial_classification_v1/summary.json` — 1,293 frozen-prefix exception groups retraced (765,456 rays), all nonpropagating; partial input snapshot is unstable/live and final complete-scan classification remains required; summary SHA256 `F41FDAB6FF6EED0D2348ADAFD2CD0D925AD0FD2E68A09B7C4BC2FA10CB4FEB05`.
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_fwhm_crossing_audit_v1/crossing_audit_20261103T125747.json` — FWHM half-crossing sign correction diagnostic for common 400 nm/fiber5/m56 nodes; SHA256 `8562B15B31CD486C87E476DBC5FFA47577ECBEE8161E2E64B009619AB99D3224`; partial core and ROI only.

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_roi_profile_projection_v5.py`、`REPRODUCTION_audit_v57_roi_profile_projection_v5.md` — v57 f5/365.5 nm/m61全芯p101/p201裁窗与条带剖面，修正递增色散坐标上的右半高插值；代码SHA256 `663FA29E52CF5B2574E74828ECFDA506888A877F7ED338A13A1EF2ED34314D0A`，复现SHA256 `9CA91057790099E86EF7554934DA11BB6B4B4912893AC2FA9F076257DF30E77C`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_roi_profile_projection_audit_v5/result.json` — corrected strip diagnostics, result SHA256 `3140C4729373BF0A25D0631F29BC6E153F7F7080DC4EC20E1910C43A2A9F817B`; near-edge crossings mean this is not a frozen or converged full-detector LSF.

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p401_partial_weighted_profile_v1.py` and `REPRODUCTION_audit_v57_p401_partial_weighted_profile_v1.md` — stable-checkpoint partial-core p401 profile audit with checkpoint/NPZ equality checks and area weighting; code SHA256 `C10ADAC2FC619C882D27B2E817616B5B00D72A7395D90E3D67F03E9712693DC4`, reproduction SHA256 `9528EAC1049C8B1C5D073A7AC38E0F0CDBF948CB08F180E73DF8E27B82D8069A`.
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_p401_partial_weighted_profile_audit_v1/partial_audit.json` — 31/37-core-node partial area-weighted candidate p401 projection result; FWHM 0.661937 nm at 365.5 nm, not a frozen extraction or final FAIL; SHA256 `56DCB40B457E3EB32CD44D563D2F8CFBE97D6647592A92B50035294C06782EDF`.

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_stable_prefix_v1.py`、`REPRODUCTION_audit_v57_allorder_stable_prefix_v1.md` — 稳定冻结追加中全阶JSONL前缀并只聚合完整fiber-wavelength格点；代码SHA256 `B833D66DDA0D2BBE2F10D52733023EFEE83AD372F7E57619D4F5AFC0C627C451`，复现SHA256 `1F3F60BC827945CF98B15A3101669A97C8BEEB4001C9546E57E0D4FECEBF0FDF`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_20261103T130838/attempt_04/coverage_audit.json` — 11,260行冻结快照；fiber1的124个完整200–446nm采样对，抽样全阶方向并集覆盖1.0且无抽样缺口；checkpoint落后10行、扫描不完整，非全带验收；SHA256 `CCF67222A20400CCAEA7463C96F122ECA0EE47603CBBB4AE7788EFE0442E7CDF`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p401_vs_p201_nested_map_v1.py`、`REPRODUCTION_audit_v57_p401_vs_p201_nested_map_v1.md` — p401扩窗与已完成p201的嵌套像元映射、逐芯bitwise中央重叠及积分功率比审计；代码SHA256 `754B8ABD539E0EE87075F223D8CD38835F7412E7D8D884E6B0A5E99B9247FF12`，复现SHA256 `B889C20C1FBF43614F09B47DCCF352FECBAAE18A5E9EB896148528A21AD1E611`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_p401_vs_p201_nested_map_audit_v1/nested_map_audit.json` — 32共同芯点中央201²响应逐元素相同，p401/p201积分功率比3.97977，p401边缘功率0.99463%；局部窗口诊断，非全探测面结论；SHA256 `DB0BDA70FE6AD4A96D6FE7E658C2042D10A235CA2DA27D46EA4BBC4380731B83`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_p401_partial_weighted_profile_audit_v1/partial_audit_node32.json` — p401 32/37节点面积加权候选FWHM 0.6619783nm；相对31节点快照变动0.0000415nm但不足以界定收敛；SHA256 `22F7B9A360E6D9DF2F3D2F0EEE1CFB68E29F1CEE3F6D9B9D96636CABE4ACCBE`。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_fwhm_crossing_audit_v1/crossing_audit_20261103T131251.json` — stable p101(25/37)/p201(8/37) partial calibration snapshot; common eight-node widths differ by 0.00111044 nm / 18.70%, edge power 3.764%/1.991%; not a frozen extraction acceptance result; SHA256 `395B7689EF7B37C459E4FFFF8DC0D17B7684E7C79396B1C473ECCD90DFF4E23A`.

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v2.py`、`REPRODUCTION_v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v2.md` — 从不可变完整fiber1 2nm前缀构建独立1nm、37芯×16方向、非候选/异常/邻阶几何pilot；静态编译通过，未运行；代码SHA256 `BB3CE1E2A48283200A4F2A26B24DBDCC9492E8CD1DD0DAF9216DF0BC28F3D3AF`，复现SHA256 `466D84D0DFD59DB866659B9DCB3B4CB505A85C70578860EBFA9CC776F9F0A7F5`。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_p401_partial_weighted_profile_audit_v1/partial_audit_node33.json` — 33/37芯候选401²投影，FWHM 0.66195027nm；31–33节点部分值极差0.00004153nm但非收敛界；SHA256 `821246995E0233F42E3322EF42FA740C063512A154BF540338DD1CBE4CC195FB`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_stable_prefix_v2.py`、`REPRODUCTION_audit_v57_allorder_stable_prefix_v2.md` — 固定字节前缀复制并回读校验，容许追加文件继续增长；代码SHA256 `12B9AD6A7CDD1D750A22112A7640290F8E7200613B8DAA3DC318E8C16B0A9560`，复现SHA256 `0EEDCBD2A97583C0065C82A6014F46F405642F939EE2206660B274B6C74A3F9B`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T132436/attempt_02/coverage_audit.json` — 15,252行稳定前缀；fiber1完整阶对179个、200–556nm无已采样方向缺口；其余fiber不完整，父checkpoint落后2行，非全带验收；SHA256 `6F9EDF8F0B77AD3BAE9C00DCA4D5EA53E5D0D9D8C746AFF70B4875526B0BC447`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4.py`、`REPRODUCTION_v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4.md` — fiber1全带1nm风险阶/异常阶/正确邻阶几何pilot；Python+NumPy；v4已启动，独立输出目录，代码SHA256 `AA8EC94F7B020A73512B751E18AF77464C52155B03A171E251E54EA001F3B702`，复现SHA256 `33286485EFDCE4FC8E46307C394963279E957ECA4AAE8BFF0C299A0E790E1204`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1pilot_manifest_roles_v3.py`、`REPRODUCTION_audit_v57_f1pilot_manifest_roles_v3.md` — 独立重建v4全401波长任务键与四类来源标签；通过20,819/20,819；代码SHA256 `C2384121D91754B9BA65E6D646F2E714F3F2553A5F5A895395DDFEA96F86F667`，复现SHA256 `E1065CE92EE1EBE8EFED11DFD8413D9FD165E1D63C31A4E84B6689C32494CA50`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/task_manifest.json`、`manifest_audit.json` — v4任务清单及独立角色/键核验，SHA256分别`DB89397222445197871E8EE4723D15866E3BBF2F4F2E46CF30A4CA8CCCC8B04D`、`75D230117687F05B381F67B90C4E9ECA51121FE22BB4FFDDE6B1137B5922083B`。v2/v3清单保留但不得执行。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1pilot_prefix_integrity_v3.py`、`REPRODUCTION_audit_v57_f1pilot_prefix_integrity_v3.md` — pilot前缀完整性审计，v3已运行通过；750条完整记录、有效孔径裁切分类、accepted mask与边界余量核对；代码SHA256 `F22F448809617BEEAB14DE468819AA0E934D5965C20756AE7EA93496B54FE1F2`，复现SHA256 `96DE121240781BE9E55941414CC7B62ABBA1D8B4918C0FD77D6DE9E4148F7AFD`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/prefix_audit_000750_v3.json` — 750/750 fiber1 pilot前缀完整性PASS；JSON SHA256 `ECF06A9BE972F87F02C7450166EC8F449CD5EF2947CA07BCD8A94E0815331302`；范围限离散几何结构核验。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1pilot_prefix_integrity_v5.py`、`REPRODUCTION_audit_v57_f1pilot_prefix_integrity_v5.md` — 支持扫描器并发追加时对固定行数前缀作manifest/几何完整性审计；1200条PASS；代码SHA256 `9EA9CD08C3D72B13131497243C1B7CAA06A7B576764CEDD64F339A8238DB1360`，复现SHA256 `F5CDB1EDF4D198C9993265829B13332A887437324E2418B08E7BF6C268300FA4`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/prefix_audit_001200_v5.json` — 1200行固定前缀、状态PASS，SHA256 `D27A5A4676F4862F5226AC78F2947AE2683DBD83EBA87BDDA02DBCBAA069C711`；仅结构/几何字段核验。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/completed_wavelength_coverage_002000_v2.json` — 稳定2,000行fiber1前缀中94个完整λ组（200–293nm）candidate-order联合覆盖均100%，但部分单阶边界不满；JSON SHA256 `DBB30EDA76619915E837621D947AD139C5FB723AA2DCFE42D7ED145362BE7C2C`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/refine_v57_f1_assigned_order_coverage_025nm_v1.py`、`REPRODUCTION_refine_v57_f1_assigned_order_coverage_025nm_v1.md` — fiber1 219–231nm加密任务，共171/171；代码SHA256 `7F40774BA2BF200C0311A0E20BEC997F58E5C1746949B0D4B98FD2D79A4C9BEE`，复现SHA256 `399F3B38CCA6000F0744AF1FB0BBC60E6F2BFF38C95CDD327A45E630288B72A9`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/adaptive_219_231nm_025nm_v1/coverage_audit_v2.json` — 检查任务键/输入hash通过；219–231nm采样点联合覆盖100%，最差单阶为226.5nm/m97=50%；SHA256 `69F6E11568EEF58AAEE6C141110BADD208964FDD9838E31D7121DE065AFCA431`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1_refinement_union_v2.py`、`REPRODUCTION_audit_v57_f1_refinement_union_v2.md` — 0.25nm refine逐阶与联合覆盖hash绑定复核；代码SHA256 `C53ED1B9064898FD15B3B2B90B68B3C804B93EC3BB281AF16A5EC3AFFD374011`，复现SHA256 `0D3D68FF12BD6F27B249F609BB27C79AA6701FDEBF21F911574864CE57436366`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/refine_v57_f1_assigned_order_coverage_00625nm_v2.py`、`REPRODUCTION_refine_v57_f1_assigned_order_coverage_00625nm_v2.md` — 正在加密fiber1 m97/m96单阶边界，226.4375–229.5625nm、0.0625nm；代码SHA256 `0A25AB891965213F0808E951AA9E120CE3C2A6592EB1DB53FD4176D0D13CFA13`，复现SHA256 `87AD9E4E19ADEDEEE54527B5D0FC605A72DD8348A8D47FDD131DEAF524FE664E`。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p401_s3/result.json` — f5/365.5nm/m61、37/37源节点的像元面积积分结果；FWHM 0.659345nm但交点接近401×401裁窗边缘，边缘功率0.9956%，因此仍是窗口敏感诊断；SHA256 `9A6CF791461A2855B5B21736B4C488A55DAA8B89252224012E6A06E8C3ECADFB`。同run p101/p201/p401宽度按ROI扩展而增长，不构成收敛。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1_refinement_union_00625_v1.py`、复现说明及`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/adaptive_226p4375_229p5625nm_00625_v2/coverage_audit.json` — 0.0625nm单阶/联合覆盖哈希审计通过51个λ组；代码SHA256 `5E38CAE12CF74AE69A8B4FF015F4429C7FAB5E0AF455B303DA308AF7C6FE8085`，复现SHA256 `434E62ED32A165E37B10ED2B42A571AD34A791FC4BB66D441353D82DFF5AEAB7`，结果SHA256 `9D0E64B365E4B5E4DD691B663268C56728C461973639F07C05C54A1EB1FAC5C5`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/root_v57_assigned_order_array_edge_v1.py`、`REPRODUCTION_root_v57_assigned_order_array_edge_v1.md`、`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/adaptive_226p4375_229p5625nm_00625_v2/edge_root_audit.json` — fiber1/m97、m96固定离散网格内完整入阵波长阈值分别226.94844649nm、229.28638746nm；二分括区7.45e−9nm，结果SHA256 `35D18E7C0EEA42153CB7EFD9B34EF5F3944EDB852D2B77900D3AA76609305A79`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_direct_tilted_RS_single_node_convergence_v1.py`、`REPRODUCTION_v57_direct_tilted_RS_single_node_convergence_v1.md` — node19 pupil/ROI单点收敛诊断，当前64×128瞳p401运行；代码SHA256 `0E9DD9B4A703E9D12D603DAD01AFEC135436A2420B6F7AD1EAE1B007BB1D9BD5`，复现SHA256 `1FC5BAC8CC3A7DC4CA91348105790BCC75E5771890163005D1660C83AADD28C4`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/refine_v57_assigned_order_angle32_v1.py`、复现说明及`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/adaptive_angle32_check_v1/summary.json` — fiber1 m97/m96阈值邻域，16→32嵌套角方向加密8/8通过；代码SHA256 `B7E708A70AAC1BF2151E75ECAFB7199E9145BAAAC7A236849948D18108A4B00C`，复现SHA256 `3B1966DB7F0991C4D1459FBF457BA28621C287C1D9C77FE3E8B386886E66E3CB`，summary SHA256 `75C295C113574CA038EEC1AF5807620B671A2149C66C7A2A5555E346E2F53281`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/root_v57_assigned_order_array_edge_angle32_v2.py`、复现说明及`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/adaptive_226p4375_229p5625nm_00625_v2/edge_root_audit_angle32.json` — 32方向×37芯嵌套网格根审计PASS，根阈值与16方向一致，阈值前/后1183/1184与1184/1184；代码SHA256 `AAE782AE5A5BEC7CC68573E02C4F3C4D23703D76106185B9405F6EDF9409F506`，复现SHA256 `068915F328D28FD637860E882A1554D3E5023DF5A1F4442C673E404533B897E8`，结果SHA256 `A6C59C91522CE50C2A15C46F69F0070C0DB7975184718E096759D9BA32B4012E`。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/prefix_audit_005000_v5.json` — pilot前5,000条记录完整性PASS，检查mask、margin、37芯×16方向、角色及稳定字节前缀；SHA256 `92B9F805BE9E89587699E6FD379B7A1ABD8BD551F894266C015090DD3F95F077`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/completed_wavelength_coverage_005000_v2.json` — fiber1 200–360nm的161个完整λ组，候选阶联合覆盖采样最小值100%；472个单阶样本中32个覆盖不足，最差222nm/m99=53.0405%；SHA256 `00C8B072F0557595DBF92F6A32C65FB0CBAF93AE29B374D6B78B33305A830D0D`。限离散37芯×16NA候选几何数据。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T143754/attempt_01/coverage_audit.json` — 31484行稳定前缀的覆盖审计；401个完整fiber/波长对（fiber1全201点、fiber2前200点），离散全阶并集最小覆盖1.0、采样方向缺口对数0；checkpoint只绑定31475条，故不是全扫完成结果。SHA256 `6C88CCE325C2BD5AA1BF420A2CB5E328A7F047DC017ECA8A46154F4AEB73B392`。
- 同目录`snapshot_manifest.json`和`checkpoint.json`记录稳定快照与来源检查点，SHA256分别为`6D3E7291EAE7AACED9FB69B08D112DFC0DD8BC716F5E2D81BACC3BD34380AB4F`、`16F697C3B5A8A42EDEDCD73D9C63C7BE3883FF91A5613741DDEBEEBE30D50564`；快照比checkpoint多9条完整追加记录。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T144001/attempt_01/coverage_audit.json` — 31894行稳定前缀的覆盖审计；fiber1和fiber2均完成200–600nm共201个2nm节点，fiber3完成200–208nm五点，407个完整对的37芯×16方向×75阶离散几何并集最小覆盖1.0且无采样方向缺口；checkpoint记录31875行，不能标作全扫描完成。SHA256 `481E8B53459D2784B10BAD3EAE1A1AA9897B466260D1507EDA27C5C54709BAC9`。
- 同目录`snapshot_manifest.json`与`checkpoint.json`分别SHA256 `CC32C88645A1B79BC6F99D20475643547249CCC23D731AC8B9C6FC2B48AEF190`、`92A3653CA29E6F5C9A4473D32D834836EDC648F718DFFF02673F95DD563D2045`，记录稳定前缀与非绑定checkpoint。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T144324/attempt_02/coverage_audit.json` — 32526行稳定前缀，fiber1/2全波段各201个2nm点，fiber3为200–226nm共14点；416个完整对的37芯×16方向×75阶几何并集最小覆盖1.0、采样缺口0。checkpoint记32525行，未绑定完整快照。SHA256 `BA0224C9523DD41DF2E89392CEBCA824FACD76AB4DBB3D4CDAD7FF2FF8007239`。
- 同目录`snapshot_manifest.json`和`checkpoint.json` SHA256分别为`B2B9935D077B0E004BA00F04B34E5515A4E91EE7A65737FC7B51D8E360A85F56`及`5B26FAC4D51B06F81A1C2EDF5448BCDFA4E5147EAB8014B86D23CB1C431CA9FD`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_node19_pupil_grid_refinement_v1.py`：配对比较同一F5/365.5nm/m61/node19在32×64与64×128瞳网格下的p401像元图和固定投影profile；检查坐标/面积权重一致，计算FWHM交点、归一化图差及ROI边缘功率。依赖NumPy+标准库；v1已`py_compile`并实际运行；0.00153866nm绝对变化超过taskbook 0.0005nm门槛，仅单节点候选算子，不是全芯/全带结论。代码SHA256 `26EF021D6F4EED198F9B7F6646FBF92EEC8BB4579B060A438FB0C6A2CBA5F13D`，复现说明SHA256 `CEA99869B90E6161DD4BBA5201152E90AD721D0B2AA31D58210E1AE873F1681D`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_node19_pupil_grid_comparison.json`：上述瞳积分配对审计结果，输出SHA256 `EC16EA40ECC839782A3DFE0BDA83E277EA86267274959FFF9930A0EE6CD3A7AB`。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T145029/attempt_01/coverage_audit.json` — 33917行稳定前缀，fiber1/2各全带201点、fiber3 200–264nm的33点；435个完整对的离散全阶并集最小覆盖1.0、方向缺口0；checkpoint记33900条、未绑定全快照。SHA256 `E42E9D903B0D4E1090AF5A9A2298F8C37D787AF1173D096124C26BD3D4A65CA4`。
- 同目录`snapshot_manifest.json`与`checkpoint.json` SHA256分别`A4B2CAEE359019ABE13D4CFEAE65E0B59938249EDCBB955E35062AE708A9903C`、`CB157A97EB56EA89A13F096E581C4E9AF71C31CF2019410E67E73F3CB5FE4995`。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T145215/attempt_02/coverage_audit.json` — 34283行稳定前缀，fiber1/2全波段201点，fiber3 200–274nm共38点；440个完整对的离散几何全阶并集最小覆盖1.0、采样缺口0；checkpoint记录34275行、不绑定末端8行。SHA256 `780FCDBE12CCE20EB06567F4190E9B73256D270DED87DA90B131AFF3BA6884F3`。
- 同目录`snapshot_manifest.json`与`checkpoint.json` SHA256为`C2A75BD71AE615BE8C52BA1D738CF46CB6445507B8F5382F1563B5B2944A4D39`与`8171B2333C09785FC99328F371842EA83A5F997CA39FFF1F7F627F4F56B0C6A0`。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T145518/attempt_01/coverage_audit.json` — 34818行稳定前缀，fiber1/2各全带201点，fiber3为200–290nm的46点；448个完整对的离散几何并集最小覆盖1.0且无方向缺口，checkpoint记34800条未绑定末尾18条。SHA256 `52DFE74E6EB00C7144F705F5B7C7AAE52FDBCA66DD7F6449071762658245A202`。
- 同目录`snapshot_manifest.json`和`checkpoint.json` SHA256 `8B347A9E0DF58528CDC113629E96C146EA21589D187FABCA56F1A9C106875D88`、`C416700105FA7DF7D3D449557408DEEDCD80798B211B47064C79D989CB994EDF`。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T145732/attempt_01/coverage_audit.json` — 35142行稳定前缀，fiber1/2全带201点，fiber3 200–298nm共50点；452个完整对的离散37芯×16方向全阶并集最小覆盖1.0、无采样缺口；checkpoint记录35125条而未绑定完整快照。SHA256 `F18E5894FB1F7894D85410132D8FDC0297BC1B451D8FD984899510C68B63E0CE`。
- 同目录`snapshot_manifest.json`与`checkpoint.json` SHA256分别`8E4F1CD749EB5580BE33F5B9E65043D2BE877E5D00F9D39B90BA710C67643756`、`6E7A8D19BB692019318D27D3053A6D92FFA82D812E6470DA4902C3C5A4A7FEFD`。

- work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx — 本次结构图的只读处方来源；SHA-256 `ddcbbed83efc1656b5edc7170bdbbaa61c306c23f2a4b44ac659d04e98f9aeeb`。
- work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v57/v57_optical_structure_schematic.svg — 依据上列处方绘制的可编辑元件顺序示意，不代表全局比例布局或成像资格。
- work/02_analysis_code/multifiber_echelle_zemax_20261101_v57_structure_diagram/draw_v57_optical_structure_svg.py 与同目录 `REPRODUCTION.md` — 输入哈希/关键处方项门控、SVG生成及边界说明。


- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T150402/attempt_02/coverage_audit.json` — 36380行稳定前缀，fiber1/2全带201点，fiber3 200–332nm共67点；469个完整对有限37芯×16方向全阶并集最小覆盖1.0、采样缺口0。checkpoint为36375项，哈希不绑定完整快照；不可作终态/连续域结论。SHA256 `E442A67B1046FF258423EEC7448F4F0234102E7C88D40BBF917487889D49A552`。
- 同目录`snapshot_manifest.json`与`checkpoint.json` SHA256分别为`E442A67B1046FF258423EEC7448F4F0234102E7C88D40BBF917487889D49A552`与`A7F4EEEA86728EA6B4909AD3119F0FF39C070D6B1B3A2030D4EB0B8C2693573C`。


- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T151136/attempt_01/coverage_audit.json` — 37907行稳定前缀，fiber1/2全带201个2nm点，fiber3为200–374nm共88点；490个完整对的有限37芯×16方向全阶几何并集最小覆盖1.0、采样缺口0。checkpoint记录37900项、哈希不绑定额外行；非终态/非连续域证据。SHA256 `20B9677AE0F218E77C979A54BC8468DF749FF1FAF70C610861DBB329D310E573`。
- 同目录`snapshot_manifest.json`与`checkpoint.json` SHA256分别为`C3BEB7563101934157E7A5EE57C6DBB468C842D9EB515A7C8636A5F6C58CE31A`及`F0D328F16F9BAD7048490B9DFAD98A486FAC6EAC351240F55C56BA59B7250363`。

## 2026-11-03 v57稳定前缀与自适应细化证据
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T150402/attempt_02/`：固定字节快照，支持f1/f2全200–600nm及f3至332nm的有限全阶几何并集复核；36,380行，快照audit SHA256 `E442A67B1046FF258423EEC7448F4F0234102E7C88D40BBF917487889D49A552`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_lsf_candidate_schedule_20261103.json`：冻结branch/handoff候选，SHA256 `C2AC8D7A91204F66690E14E74CAEEF4EAB5F9DDE918F09D6812ECA460E797238`。面阵余量须从detector_xy_mm按(36.864−max(|x|,|y|))/0.009重算；历史edge_margin_px字段不作依据。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_f1_f3_v3/groups.jsonl`：v3首组源记录SHA256 `4E6EDFA72E82FAF54B48B16C7D55A59EA042ACFA4A1C37E1D33C6007F1E84351`；f1@215.5nm/m101，作为相邻阶局部几何记录，非assigned工作阶验收。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_f1_f3_v4/imported_group_lineage.json`：逐字段记录v3源runner和v4执行runner、输入hash匹配及导入记录schema验证；SHA256 `25769CB6729FE201D75A36D91537D1B0CF2CDAD7C51825295DEB04D1FF2F4868`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_f1_f3_v4/selection_manifest.json`：78组选择，SHA256 `02B563D75A252415705023D7BB870CBACE473F0A55BD82F88E90438DA0E2B45B`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_prefix_adaptive_fullcore_refinement_v4.md`：运行命令、hash绑定、继承策略和适用范围。

## 2026-11-03 v4相邻阶掩码审计
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v4_handoff_order_union_audit_20261103T152344_replay.json`：3行稳定前缀、两组(f1@215.5与f2@373)逐节点逐方向相邻阶掩码并集；source prefix SHA256 `FD782E5EDB3F607A59016690D40A9F102F5E205BED24F2B1862B03F34BC5B9D8`，输出 SHA256 `DEADA00A58FBA0E4AFBA91A9D3CAF96EDCD61B3D63E7E42B2D3872D0D49E96CD`。f1仅m101/102已到，m103缺；child union 27065/54464=49.69%，m101零、m102 49.69%。f2@373仅m60已到，m60自身100%，assigned m61/m62尚缺。两者均为有限几何样本。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_v4_handoff_order_union_v1.py`与`REPRODUCTION_audit_v57_v4_handoff_order_union_v1.md`：稳定完整行前缀、SHA与同ray掩码并集复现。



- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T152738/attempt_01/coverage_audit.json` — 41051行稳定前缀；f1/f2全带各201个2nm节点，f3为200–460nm共131点；533个完整对的有限37芯×16方向全阶几何并集最小覆盖1.0、离散方向缺口0。checkpoint记录41050项，不绑定额外行；非终态且无连续域界。SHA256 `A3F761CFE0C5764E20AA513E1553B4C0447BCD4CC31EF75DD1C6D01937236440`。
- 同目录`snapshot_manifest.json`/`checkpoint.json` SHA256分别为`4A455954A5A2CEA01A02C2F8030BF3B791FBE61D79E98817DE1AE8BBA7098FAE`与`3BA0234C99BDD1BAC79FFDBEED6EE381166DD40463D5D8F285337EB0BEEB59DD`。

## 2026-11-03 v4 handoff 邻阶同ray续审
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v4_handoff_order_union_audit_20261103T153500.json`：5组完整行稳定前缀，source SHA256 `20D435ED0940FBE79917E9F90D2D96A01DBC179B772EE54581C63787CB813E82`，输出SHA256 `973B0CF8B313EDC22637724C625ED2EAD70A0A847DCAFD43A0CA85FC5968EE01`。f1@215.5/m102 assigned单阶child 49.6934%，m101 0、邻阶m103 100%，三阶有限采样几何并集100%；只属几何screen。f2@373 m61、f3@274.25 m80及多阶交接仍缺待算。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_f1_f3_v4/checkpoint.json`：5/78、last `[1,215.5,103]`；下一批仍运行。

## 2026-11-03 f2 handoff m61 邻阶对照
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v4_handoff_order_union_audit_20261103T154000.json`：6行稳定前缀SHA256 `F3F0A2276C2B037C38D160B51FD20A5E4A9164A33E8EAA83FB5B3EC4FBE7FA56`，输出SHA256 `EC8CE5BDFF1F8DFA872114D516BABA6350D576D9A684A7BBAD9DA17122F9B7CB`。f2@373/m61 assigned order child接受49.2307%，邻阶m60自身100%，二者几何并集当前离散样本100%；m62缺，不能解释为实际光谱级次衔接。



- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T153633/attempt_01/coverage_audit.json` — 42925行固定稳定前缀；f1/f2全带各201个2nm点、f3为200–512nm共157点，559个完整对的有限37芯×16方向全阶几何并集最小覆盖1.0、离散方向缺口0。该快照的行数和checkpoint哈希匹配，但扫描整体仍非全带/全五纤终态。SHA256 `837DE4F3A599B4447864B91A36FED3E83FD8D3479A0D213D09C9BA110FD4D493`。
- 同目录`snapshot_manifest.json`与`checkpoint.json` SHA256分别为`CF7EE243CD3065E087BCDC1AEB87FB23A91ACBA848CC48AAC719719EC755D12F`、`F8B666F0E134A2B785012AFBB46316917EB2DC3226DE98C4617F2E15B2054B95`。


## 2026-11-03 checkpoint-bound前缀复核
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/build_checkpoint_bound_allorder_prefix_v1.py` SHA256 `F075D1151E410E606444F8319D3E00818E37D6A41061A212254049B4864ECE18`：首轮复制44,350行后因已关闭句柄flush异常退出；故保留为失败版本。生成JSONL本身SHA与checkpoint相同。失败状态记录 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T154350_44350/build_attempt_v1_status.json`。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/build_checkpoint_bound_allorder_prefix_v2.py` SHA256 `B96A2DE6E971461C120D78AA2B25937396338F77CD9B2EFB3294665679197D89`：修复v1关闭句柄flush错误，静态编译通过；保留旧版，不覆盖。
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_existing_checkpoint_bound_prefix_v1.py` SHA256 `2DD149C53396EE743AF7DF4B580D8E8AD8C36BEBB0E34EDFC66921F3C2874C54`：独立核验现有前缀hash、行数、唯一键、全快照与manifest一致并生成coverage audit；py_compile及实际运行通过。复现说明 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_build_checkpoint_bound_allorder_prefix_v2.md` SHA256 `A8BA9D11BBACC0FCC0D21C2CEDCA36A6DF7159825D41016591552919F794BC03`。
- 输入 `.../stable_prefix_snapshot_v2_20261103T154350/attempt_02/`：44356行全文件SHA `2862674FBB652B9516A47F8EAD55155214DB60AA8A959F63333F0CBB4B7550B0`，checkpoint SHA `25FDBEC1FFD81D41DAB4151120400C6396027827C1533E29E837EAB2E9BE2AF8`，checkpoint绑定行hash `FC245CDA0F96EBE6905DB9455A8263A5A2C4D5867F0E50C121D7081BD16343BA`。输出prefix SHA相同；显式排除6条尾行。
- 输出 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T154350_44350/coverage_audit.json` SHA256 `212D5F747546385168733F160445E36D5320095AB8F336FE681A4DAD99A3A965`，`bound_prefix_manifest.json` SHA256 `8BA4CD03F46C05980530FC3856062E2F0B0AE29492FBDE16711DD078810F0292`。578个完整pair的37×16有限几何all-order union均无离散方向缺口，范围f1/2全200–600nm、f3到550nm；不包含f4/f5。


## 2026-11-03 第二份checkpoint-bound all-order prefix
- 输入快照 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T155559/attempt_01/`：全文件46589行SHA256 `0294634169873CD1FEE39AE854F600F98453B46910DC6CC78D0A29DCEFA40617`；checkpoint SHA256 `0DBDA1AF47EB2CFF61B8CADEDBC1F394BB0B377341B2716F8C1FDE16794B9409`，绑定46575行SHA `C254D28E607D0B5218C1B53B645708E6C5F3A34A8BC7B548544E82F702088181`；排除14行尾部。snapshot manifest SHA256 `FBF242B954DA7753717CF0D3ED83A00C6E67C713DE263F13539818115769B0B5`。
- 输出 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T155559_46575/coverage_audit.json` SHA256 `229BF57EA532A08D05D55A87BEE922D983826A04C300F92529786BBFBF6B9AC5`；609对完整：f1/f2/f3各201点全200–600nm，f4为200–210nm 6点，f5无完整点；当前有限37×16全阶union无离散缺口。manifest位于同目录。

- work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx — v58三维光学模型图的只读输入；任务绑定SHA-256已现场复核。
- work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58_structure_figure/native_geometry_and_rays_attempt3.json — OpticStudio ZOS-API导出的39面全球矩阵及200/400/600nm中心场代表光线逐面落点；原生顺序追迹成功。
- work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58_structure_figure/v57_native_global_layout_figure.svg — 依真实面姿态/CLAP-SQAP轮廓与追迹落点制作的可编辑3D等轴投影图；同目录PNG为预览。
- work/02_analysis_code/multifiber_echelle_zemax_20261101_v58_structure_figure/export_native_frames_and_chief_rays.py、render_v57_native_layout_svg.py、REPRODUCTION.md — 原生几何/光线导出、SVG绘图、环境和限制说明。


## 2026-11-03 v4 shard03与handoff逐ray union
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_f1_f3_v4/checkpoint.json`及`groups.jsonl`绑定SHA256 `7F5927E734C04AE5D229CE1D6E0D38A65F2827A9B262E9DDE6D6F0B6EC0AF0BC`；19/78组完整唯一，checkpoint SHA `A5B8A7D8B66B7429239A164A0205EF553AC1CBCDBAC36B90525C069559CBF6DD`。shard03 stdout SHA `230A7DBB9C6B50D764547B99346696C9CB55FE3AF2521C47CB4C65C49A759438`，stderr为空SHA `E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v4_handoff_order_union_audit_20261103T193000.json` SHA256 `CA5666A0A6C62D49FF915DC26A0C1E7637212F2B6210BABB94CE18C75F46D155`：19行稳定完整前缀；逐ray same-node OR，f1/f2当前handoff样点并集100%，f3@274.125和274.25有限m79–81并集100%，但目标m82–84未算；分阶接受比例与schedule-assigned m分开报告。


## 2026-11-03 第三份checkpoint-bound全阶前缀
- 输入 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T161357/attempt_02/`：49733行全文件SHA256 `9F6E907A07E4C6429411E722D0FC66BCE1D4346753C0D61A4D2454F4BC12D9A6`；checkpoint SHA256 `412840A3C258384A5F3669ED485631FAD096CE87E746C1F83E5F6C0E1FFB65E9`绑定49725行和SHA `EE410114F7B8BC18AFC769825CB51C3DB8E02580756A8C749D05F3480A8A393C`，排除8行尾部。snapshot manifest SHA256 `75FE29A6D6C17C1617E4F0189370FC3C0950388539A5BBDA57F4F7BFC077617D`。
- 输出 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T161357_49725/coverage_audit.json` SHA256 `5583562AC54227426F01C58B5BB6E3B553392A20535E573A4D130ABE86747616`；653个完整pair，f1–f3全带、f4到298nm、f5尚无完整pair；有限几何union 0 gap。


## v57 GPU p401 extraction eligibility audit
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/CHECKPOINT_gpu_p401_extraction_eligibility_audit_20261103.md` — read-only summary of fullcore p401 cropped response, CPU/GPU closure, W90/frozen operator mismatch and limits. Evidence result SHA `597FCC30D34FFC9E2036E261E81A78E122AA3EF08FD3A5061A92B50109CF6547`.


## Fixed-extraction calibration plan/status
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_extraction_calibration_plan_v1/manifest.json` — geometry-only plan: 25 nominal points, 1478 handoff-side points, 794 holdouts; not computed signal data. Active f5/400/m56 response pilot progress and limits are recorded in the 2026-11-03 task state entry.


## p601 status correction
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/CHECKPOINT_gpu_p401_extraction_eligibility_audit_20261103.md` records that p601 had no locally synced result; remote progress is unverified and no connection retries were made. It also records the p101/p201 central crop energy fraction as an ROI sensitivity diagnostic.


## Fourth checkpoint-bound all-order prefix
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T163147_53050/` — exact checkpoint-bound 53050-row immutable prefix; input full snapshot had 53065 rows, excluding 15 tail rows. Prefix SHA `1D15E0544EF100479E7A0A3669CD6A6293578597E0E1D974FFA2CF28499E8ED5`; audit SHA `A0B61EF16676CC2DC1408ECF55A14D0682A56E384A7A48BF92F81ED51C45F989`.

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/analyze_cross_dispersion_ee90_v1.py` 与同目录 `REPRODUCTION_analyze_cross_dispersion_ee90_v1.md` — 9um方像元面积重叠的cross-dispersion EE90候选工具；单锚点p101/p201/p401 CPU与p401 GPU输出见`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/w90_pilot_p401_roi_v1/result.json`，不冻结W。代码SHA `8032779723E6E4D53F5CBF8F27198C385502A2C5A758DD8E031D0A647F46D1E0`，结果SHA `3E88E0072BDEB9E6F9AE769BC439ACFF1EE6767E851F89FDA0411C914779840E`。
## 2026-11-03 Zemax v57 actual optical geometry figure
- `work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx` — original bound prescription, SHA-256 `ddcbbed83efc1656b5edc7170bdbbaa61c306c23f2a4b44ac659d04e98f9aeeb`; read-only source for the plotted surface prescription.
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58_structure_figure/native_geometry_and_rays_attempt3.json` — existing saved ZOS-API global frames and central-field ray intercepts, SHA-256 `e10eb17996b08976e9ca1555f46508a630fb35dfb16187960c762da7443b11d4`; no new ray trace was run.
- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v59_optical_model_render/` and `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v59_optical_model_render/` — v59 rendering source, reproduction notes, audit, PNG/SVG and artifact hashes.


## 2026-11-03 固定提取operator及W90流式pilot
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json` — SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`；规则状态`engineering_rule_pending_numeric_freeze`，1519 calibration rows、794 holdouts、375 branches。规则计划不代表响应已计算或W90已冻结。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v1/f5_400nm_m56_nr64_np128_p101_s3/result.json` — 37/37芯p101响应，SHA256 `E8984176D33E2B90F5BA17B099BDB8218A375145E8C4CF48CACFB3FE3D927A53`；单一f5/m56/400nm锚点。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/w90_pilot_calibrated_center_v3_stream/summary.json` — SHA256 `5F3002575C102B588AB43CE8F943FB7C9EF7BF99A4955B1937CB532297CBF7F4`；p101 W90=`811.4871626830443 µm`为**有限101×101像元图内部已捕获能量的90%**，周边像元比例`0.037654886658876924`且不界定ROI外损失；无p201/401同锚点对照，无收敛误差界，不能冻结branch W。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/fwhm_crossing_sign_audit_v1/result.json` — SHA256 `98F416066444547A4D4E5E4302FC04616F322E81CD029153845D3A28F52D7B89`；原右半高交点分母符号错误，重算p101/p201/p401 ROI投影FWHM分别0.1664107877/0.3317128877/0.6619364346nm；均非固定条带接受结果，旧值不可用作判据。
- 复现步骤、代码哈希和限制：`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_fixed_extraction_operator_and_W90_pilot.md`。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/compare_nested_roi_w90_v1.py` — 源码编译通过、未运行；等待同一f5/m56/400nm PCHIP中心line 201/401级响应，不能用f5/m61/365.5nm缺中心线的ROI图替代。
## 2026-11-03 Zemax v57 面序与尺寸光学模型图 v60
- `work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx` — 只读绑定处方，SHA-256 `ddcbbed83efc1656b5edc7170bdbbaa61c306c23f2a4b44ac659d04e98f9aeeb`。
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58_structure_figure/native_geometry_and_rays_attempt3.json` — 已保存 ZOS-API 全局面框架和中心场逐面光线数据，SHA-256 `e10eb17996b08976e9ca1555f46508a630fb35dfb16187960c762da7443b11d4`。
- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v60_face_sequence_geometry_figure/` 与 `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60_face_sequence_geometry_figure/` — v60 独立绘图源码、复现说明、审计和 PNG/SVG。

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v4_handoff_union_v1.py` 与 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_v4_handoff_union_v1.md` — 独立核验 v4 同波长相邻阶逐ray方向mask并集；输入绑定 v4 `groups.jsonl`/checkpoint。脚本 SHA256 `47032F67AB901E9CDAD04A3B813D133FF6C9873EBB52572833159B4BD4389AE8`，结果 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v4_handoff_union_f3_274p1875_v1/result.json` SHA256 `2AD2C27D363B40F9C39AB6A067C72CA68EA85611FEE2554E3BBDEDF6BFCF20F4`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v4_handoff_union_f3_274p1875_v1/result.json` — f3@274.1875nm、m79/80/81几何mask并集：child interior/rho1、holdout interior/rho1、legacy16均为100%；m80单阶分别44.01%、46.33%、42.86%、46.41%、37.50%，m79为0%、m81为100%。仅有限采样几何，不支持全带连续覆盖、级次效率、实体遮挡或FWHM结论。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T170550/attempt_03/` — immutable stable capture; checkpoint said 59,600 rows while capture had 59,602, so checkpoint-bound finalizer excluded two tail rows. Snapshot manifest SHA256 `C367FF53B7FDE2E6DE50FA607288D243EC1A0BB2DE25BF69D80AB4DB25D2F740`.
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T170550_59600/` — exact checkpoint-bound prefix, 59,600 rows; JSONL SHA256 `930BC9D31BF6CECA25877BCC18775FFD684EA19E0C87646B2E630C5CF9912FA4`; coverage audit SHA256 `333CCA8100BAC4C09A94C4F74AB1C31C91E55067FF0CDCC80277D6AEA441A568`. It reports 788 complete fiber-wavelength pairs (f1-f3 full 200-600nm, f4 to568nm, f5 none), zero finite-grid any-order sampled direction gaps. This is geometry-only and finite 2nm/37-node/16-direction sampling.

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_nested_roi_pixel_maps_v1.py` / `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_nested_roi_pixel_maps_v1.md` — 核验p101与p201嵌套ROI共同像元逐像元映射和外环能量，基于checkpoint提交节点。脚本SHA256 `373302DF24F71EE43B8C2F01FBBE49BD8DCE4BDFB088E80F6D236442585D4854`，结果SHA256 `E58C75CC011B460651AF46A96B7027EAA39428EC066F489A34068C366D9B7239`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_nested_roi_pixelmap_audit_v1/result.json` — f5/400nm/m56、p101/p201共同30节点。公共像元最大绝对/相对差均0；p201 201²内总能量中仅25.3068%落在p101中央101²，74.6932%在其外环。此比较证明中心区映射一致，但说明ROI对W90仍高度敏感；p201外部能量未知，不作FWHM验收。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v4_handoff_union_f1_215p3125_v1/result.json` — f1@215.3125nm/m101–103同ray局部交接审计，SHA256 `D48CA6566E494F07C913164BE4BF2969871061CAF8E6695F91CE7136D1171036`；五类角采样的37芯节点联合几何接受率均为100%。单阶m102为26.58%–38.22%，m101为0%，m103为100%。仅有限采样几何mask，不含效率/连续域/FWHM结论。

- Duplicate partial diagnostic (kept, not canonical): `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p101_p201_nested_roi_pixel_maps_v1.py` SHA256 `178A6C24163EBC7DDBD4CC1F8294975EC6BB9A25F7A8D1376D17C3B0427EC503`; output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_p101_p201_nested_roi_pixel_audit_v1/partial30_20261103.json` SHA256 `BF5C189C914BF5A3B112EF04403D464ADB538B68F13DEBA8B0765E1E09930FAB`. Confirms same 30-node zero pixel mismatch and ~74.69% outer-ring share; retained as duplicate, canonical remains `audit_nested_roi_pixel_maps_v1.py`.

- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_live_f5_allorder_checkpoint_prefix_v1.py` 与 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_live_f5_allorder_checkpoint_prefix_v1.md` — 从活跃全阶扫描精确读取checkpoint绑定前缀并审计指定fiber的complete wavelength/order geometry union；脚本SHA256 `AA923DD2BB0B83A58A70848EF3269A401969E503A4F3C6CB8BFD18D37BCCFA08`，复现SHA256 `F8665940F8841F6A0B5095B3010F488D9F00F42F010323C8FF18010D502666CB`。
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result.json` — 检查点A6ED60019D0D6CA9EDE528E9E2643BCA6E03884C6835A6527E8C8C70DFE0AA98绑定61,225行，前缀SHA256 `98F50DCAB82F56C10947CA858225F9ABF3189B75E600B385E3BCC0F322346588`。f5@200,202,204,206,208,210nm的75阶次有限几何并集均1.0，离散方向gap=0；结果SHA256 `97A3E73E34E8E547ACF41CACC17E186855091A8E28B298578A784C8AC0E894E5`。只限37芯/16方向/2nm离散any-order几何，无连续波长/角度误差界、效率/遮挡或FWHM结论。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_61400.json` — 后续检查点增量；精确绑定61,400行JSONL前缀SHA256 `708FB6389CEAA04FFFBB5CC8F21AC1DF44A11BA0EED56DEC48FB665196DDD7BA`，检查点启动hash `EE780E3ED3D8E0309E7BD36320084AB017839D21C6A3D3698D5AF74990B4B33A`，采样期间live checkpoint推进但所捕获行数/哈希保持绑定。f5完整200–216nm九个2nm节点，各75阶次任意级次几何并集=1、离散角gap=0；结果SHA256 `09ED8FACA8FE0AAB9427939F646D719E1357DD9A991239286F61556D4EF5B181`。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_03.json` — 61,625行 checkpoint-bound prefix（SHA256 `A4975E77BAC0E6440136BF7F325E82A8C931876AD00FEDB02A725A69AC76CE16`），采样期间live checkpoint推进但捕获前缀哈希绑定启动checkpoint。f5完整200–222nm共12个2nm点，每点75阶任意级次有限几何并集=1、离散方向gap=0；结果SHA256 `0EFEDDF0C6C90BD4879F0E94D0464E76493C42BE7AEBDAA8CF991650142D5ADD`。


## 2026-11-03 f5全阶扫描增量审计至252nm（checkpoint-bound）
- 使用既有脚本 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_live_f5_allorder_checkpoint_prefix_v1.py`，对活跃run在审计启动时checkpoint绑定的62,725行JSONL前缀执行审计；运行期间live checkpoint推进，但前缀SHA与启动checkpoint内记录一致。结果 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_04.json`，SHA256 `DDDE33B9DCAA32D4E8A35819196C96D6B48B1E8A15E91C71E298DBB630FF7C7A`；输入前缀SHA256 `4DB8DC19A29FB25A6AE2F0F31A0293A3EF6F18E5875682077AFC6301E171E252`，启动/结束checkpoint SHA256 `89719C0D2784B96651FF2782B6C0986E73396BBC982368CAB2CED68BFEB6D94B` / `FD767B47FCC159385FA528AAD328E3F288FF187EB05AA11B3086BEA90F6F1CF1`。脚本SHA256 `AA923DD2BB0B83A58A70848EF3269A401969E503A4F3C6CB8BFD18D37BCCFA08`。
- f5有27个完整离散波长点，200–252nm、2nm步长；每点含37–111共75阶、37芯×16方向。任意级次几何并集面积权重分数最小值 `1.0000000000000016`，采样方向gap最大值0；重复/坏行均0。
- 结果仅支持该有限离散网格上的任意级次几何可达性，不含级次效率、实体遮挡、连续波长/NA误差界或固定提取FWHM，不能作为全带验收。

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T172211_62500/` — preserved immutable prefix for checkpoint 62,500; 62,504-row snapshot, 4 tail rows excluded; 62,500-row prefix SHA256 `57484F149D646D45DEDD46B5846F85E56490A1DB20D623195A8D06F3D0A89A4E`; manifest/audit SHA256 `5D9E65FCC2BEB3F10170172A9DA205574F3ABA46CC758760E3D42C534F7DEE67` / `E77F253A58EA3F758051B2CF2D237C63EE5C25E9E974A83EF17F9F0C55D7F6C2`. 828 finite-grid complete pairs (f1–f4 full 200–600nm, f5 200–246nm); any-order geometric union only. Builder `build_checkpoint_bound_allorder_prefix_v2.py` SHA256 `B96A2DE6E971461C120D78AA2B25937396338F77CD9B2EFB3294665679197D89`; independent on-disk prefix SHA check matched checkpoint expectation.
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_04.json` — exact 62,725-row checkpoint-bound prefix SHA256 `4DB8DC19A29FB25A6AE2F0F31A0293A3EF6F18E5875682077AFC6301E171E252`; result SHA256 `DDDE33B9DCAA32D4E8A35819196C96D6B48B1E8A15E91C71E298DBB630FF7C7A`. f5 has 27 complete 2nm points 200–252nm; union min `1.0000000000000016`, zero sampled gaps, duplicates and malformed rows zero. Finite geometry only.

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_05.json` — 63,550-row checkpoint-bound JSONL prefix SHA256 `E807082465ECB1DFC296CBEC5C6D0E0FD21A45B2EFEDDCF82CF81F3B19AEF978`; result SHA256 `D129A33DB034246169ECF628ED2629589AFC00FC8CAF155607B95E411903EE2`. f5 39 complete points, 200–276nm, 2nm step, 75 orders per point; finite any-order geometry union minimum 1 and zero sampled gaps; zero malformed/duplicate rows.
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_f1_f3_v4/run_shard07.stdout.log` / `run_shard07.stderr.log` — same frozen v4 run resumed at 55/78 after shard06 normal 12-group completion and checkpoint/groups hash match; PID1000 launched with `--max-groups 12` at 17:28:16.

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3/node_32.npz` — p201 node32/37, 307,844 bytes, SHA256 `4717F4E9957EF697D10ECCDB98CA289609F09544734AA67DD2F620AFF773C5B7`; containing checkpoint SHA256 `A0BE28A94AB5B43CE70BE8B27D1B20E9504DB88564CE253D821DEF2A8A12EC08`. Single 400nm/m56 fixed-aperture response under construction; no final result or FWHM qualification.

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_06.json` — checkpoint-bound prefix 64,275 rows, prefix SHA256 `89A1D786E56065FA8CC2AFD1E315BF25EC07BD28443EEFA17A28A0EF982C8350`, result SHA256 `44541FF2C598F64E958D13958342BDF2C193D6D07A050E11B3CC04DA48EEA0BB`. f5 complete 2nm grid points 200–296nm (49), 75 orders each, finite any-order geometry union minimum `1.0000000000000016`, zero sampled gaps/duplicates/malformed rows.

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_07.json` — checkpoint-bound 64,550-row prefix SHA256 `9A323C8F871F2BD1DCDFE8C06FB612B58FD37A16DA66DB46AB8A0F4B9A269A06`, result SHA256 `556353BF0ABE75B7802DE6317AE3F6B04692B58837B90158B529679B394D6B28`. f5 52 complete wavelengths 200–302nm (2nm step), 75 orders each; union min 1.0000000000000016, zero sampled gaps, duplicates and malformed rows.

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_08.json` — 64,900-row checkpoint-bound prefix SHA256 `77E68112AA6907AE9AF5E9AABF013CC271B8B3B28AD4EB7FAD92648B98B8B2CB`; result SHA256 `D7920A89B44FE1503EE6BD10615C98344CF332E7380F7E01213C1F59B541F8C1`. f5 57 complete points 200–312nm, 2nm spacing, 75 orders each; finite any-order union minimum 1.0000000000000016, no sampled gaps/duplicates/malformed rows.


- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_09.json` is a checkpoint-bound f5 finite geometry audit: 65,500 rows, exact prefix SHA256 `3E383B76115EDC61BB616DDD3499E7F13B5987E1EC0D0614071CB2EC7CEBA88C`; captured checkpoint SHA256 `C46FB964A4AEE2FC8FF10756C8B277604865F33DC452B12B2206E4815230F532`, end checkpoint SHA256 `2F53E761C563C430355BDEA9E576C88782D4C36D31879BD781B91F9FD12D6B85`; output SHA256 `679E3908A68BC79E9154D91F0F837EC85D764E383CB76AEE7A1F5504F739873D`. It contains 66 complete f5 points, 200-330nm by 2nm, 75 orders each, min any-order union 1.0000000000000016, zero sampled gaps, malformed and duplicate rows. Finite sampled geometry only.
- At 17:41:06 the all-order run was 65,575/75,375 (checkpoint SHA256 `77539D52EE6F79C531F23AC338C147F995CBA390940DAE04F85AB0C2DCF29B4A`), f5@334nm/order43; the f5 fixed-aperture pilot advanced to node33/37 (checkpoint SHA256 `9994E50F6BE2FD93F278AF90028DBD3D61E07EB718692DE5DD1DE44CA935A68B`). Active process checks showed responsive Python processes with increasing CPU time. Neither item is final coverage or FWHM acceptance.


- Live continuation verification: all-order checkpoint `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/checkpoint.json` at 65,800/75,375, SHA256 `A06798284C007549CCF767FEF1B9B984C1BBBDE8BD3FB9E0661F398960335DEF`; p201 checkpoint at 33/37, SHA256 `9994E50F6BE2FD93F278AF90028DBD3D61E07EB718692DE5DD1DE44CA935A68B`. Python PIDs 26816, 21112, and 1000 were responsive and CPU-active at verification.


- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_direct_rs_p401_node19_profile_audit_v1/result.json` is the corrected offline profile audit (SHA256 `877891F745A3EC402FD01007BD6E35827700F0C61AE552D0817035431A227ADA`). It binds nr64x128/p401 and nr128x256/p401 node19 results (result SHAs `85842CBbE096E87DEFb94E1F4605E4D87F78A291D7362301B49DCB6C6B2321C` / `7C4FFF20941CB6463AC91DC54AD982830FC3D36F02A464C6B83148116EA2464A`). Corrected widths are 3601.0316 / 3588.8795 um, but crossings are at the +/-1804.5 um crop edges; peak shifts -1269 um and captured map integral changes -74.93%. This is an ROI-truncated selected-node diagnostic, not FWHM or pupil convergence.
- Reproduction source `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_direct_rs_p401_node19_profiles_v1.py` SHA256 `324DA38BD79DEA3B5240FA496CB31FEEFE2E509DE215E4A0E5745CC03944497C`; reproduction note is stored beside it. The script reads immutable saved results and does not alter ray-trace artifacts.


- Live continuation at 2026-11-03 17:49: all-order checkpoint 67,150/75,375 SHA256 `159719BDE07C9264185BD761C04C3C12C00AB4CD8FB956388BF508A90EB1490F`; p201 checkpoint 33/37 SHA256 `9994E50F6BE2FD93F278AF90028DBD3D61E07EB718692DE5DD1DE44CA935A68B`; nested-v3 checkpoint 310/722 SHA256 `4946DA2BA594584CF2EBA1F9B2E984261DDD7B9C4ADB756ED0D253E9A9523C16`. These are live progress records only; no full-band or FWHM acceptance.


- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_10.json` is the checkpoint-bound f5 finite-geometry audit for 68,625 rows. Captured/end checkpoint SHA256 `B90F76D1C3904D9D90E01A4F1C5F4894D22A9CC90B863738B389CCC8BF3A85C` / `624EE82A9FDCB9D4B52E757B7156306CB88C6A397AF02457C22717F3C6F2CF9F`; prefix/output SHA256 `201151D0E512E4396E1F5A38025582FBAB596349C4EA1C61B31FC7CCB21F10BE` / `4F6395C16BA8940851E63F112BB20811C2639932A519DC464F8418097A0DA2BD`. It covers 109 complete f5 wavelengths 200–416nm at 2nm, 75 orders each; finite any-order union minimum 1.0000000000000016, no sampled gaps/duplicates/malformed records. Scope is sampled geometry only.
- Live continuation 17:56:31: all-order checkpoint 68,700/75,375, p201 34/37, f1 1nm pilot 20,125/20,819. Workers active; no final full-band or FWHM result.

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/w90_roi_growth_f5_400nm_m56_p101_p201_v1/result.json` — SHA256 `BC3655FF3C9C17022DDBFD3D7B58A431ED9C51AE8591FC6C4ECD4B456D18EB1F`; full-core nested ROI diagnostic: W90 p101/p201=811.4872/1629.9941µm, captured fraction 25.3249%, common pixels identical; p201 remains finite, so no outside-ROI bound/convergence.
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/fullcore_p401_365p5nm_m61_nr32_np64_p401_s3_gpu/cpu_gpu_fullcore_comparison.json` — SHA256 `879B7A58A87CCF3DA7577457F7EB3269C11BC3369F479145546C3E6A867EAFAF`; same-host 37-node p401 CPU/GPU closure at f5/365.5nm/m61/32×64, pixel/profile errors 5.37e-10/3.58e-11 and measured elapsed-time speedup ~47.3×. Different anchor/grid and old FWHM crossing function; supports backend feasibility only.


- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_same_anchor_fullcore_gpu_closure_v1.py` (SHA256 `EC65364ECB566B3EBA83D3BAF6DF6C70C9E24AA818401F3780164E57D4608C11`) and `compare_same_anchor_fullcore_cpu_gpu_v1.py` (SHA256 `EFAF0B8D6001E107776128B31AA206802B56A95144F368E8CD2934D2A9B7687F`) — isolated preparation for exact f5/400nm/m56/p401 CPU/GPU pixel-map closure. Static syntax only; no new optical result. Operator manifest SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`.

### v57 same-anchor GPU closure evidence (2026-11-03)
- Runner/comparator/auditor and reproduction note: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/`; execution snapshot and raw node19 CPU/GPU outputs: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_p401_node19_closure_snapshot_v1/`. Remote host/run metadata and file hashes are bound in `job_manifest.json`; no secrets are recorded.
- Bound model inputs: v60 source-node table, frozen v57 wavefront model/ZMX and direct-RS backend; details and SHA256 values are in the snapshot manifest. This is a computational closure source, not full-band or FWHM acceptance evidence.

### v57 same-anchor full37 GPU result and nominal scout preparation (2026-11-03)
- Full37 raw GPU snapshot: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_p401_gpu_full37_v1/`; 37 node NPZs plus checkpoint/result/log/remote audit manifest. Result SHA256 `07618A85748EB72D52414F63280BB5E4DFC1B669EF8075203842969F7FFB2C65`; audit manifest SHA256 `828b077a338ae2b1e9f9fdd3b9463d40402301ccd9ec4022589a7336c2d92b3d`.
- Local auditor: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/verify_same_anchor_gpu_full37_snapshot_v1.py`; output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_p401_gpu_full37_v1/evidence/local_full37_verification.json`. Nominal plan source: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_extraction_calibration_plan_v1/manifest.json`.
- Scope is f5/400nm/m56 only; nested ROI suggests substantial truncation. This is not W90 freeze or resolution acceptance.


### v57 GPU nominal scout v2 repair and execution
- Local code and reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_fiber_batch_v2.py`, `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/run_v57_nominal_gpu_coarse_screen_v2.py`, `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_nominal_gpu_coarse_screen_v2.md`; SHA256 `BFD7DEEA0132C74C9CD31B41DF05A527656E31F822813DBA8D7894E2B4C5F347` / `4C1667935860BAF4952C6BEDE5E87CC376733821480591608C34C8A3F6BB02F6`.
- Remote v1 attempt record `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/v57_nominal_gpu_coarse_screen_v1_manifest.json`; v1 f5/400nm/m56 row retained. v1 row2 failed because chief-ray calibration attempted `['xy']` on an `aperture_clip` result at P3_exit.
- Remote v2 manifest/logs: `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/v57_nominal_gpu_coarse_screen_v2_manifest.json`, `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/v57_nominal_gpu_coarse_screen_20261103_run02/`. Field-only preflight found target status `ok`, 84 valid samples and 12 rejected P3_exit clips. At last read row2 was 7/37; GPU scout remains screening-only.


### 2026-11-03 21:21 +08 — GPU scout resume checkpoint
- v2 row2 f5/200nm/m110 completed 37/37 in 182.65s, result SHA256 `014DE3FA1EDC96DE45D239A33CDE760A75291F8E05D339DA23816EF4C605A1D6`. The calibrated chief-ray metadata records 84 valid points (36 left, 48 right) and 12 rejected P3_exit clips; the invalid samples were excluded.
- v2 manifest now has two rows (v1 row1 carried forward and v2 row2); row3 f5/200nm/m111 started and was 1/37 at 21:21:03. Available data disk: 2,800,041,984 bytes. The p201 scout remains screening-only.


- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fixed_aperture_nested_roi_v8_p3201.py` and `REPRODUCTION_v57_f5_200_m110_p3201_nested_roi_audit_v8.md`: p3201 nested ROI read-only audit procedure and exact reproduction record; consumes existing p401…p3201 response outputs, operator manifest and fixed extraction module.
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v12/run_manifest_p3201_v1.json`: p3201 37-node run provenance, per-checkpoint progress and final integrity-audit binding.
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_nested_roi_v8_p3201_20261104/audit_nested_roi_v8_p3201_result.json`: 9-level node/pixel/ROI metrics; single-anchor pilot, not full-band qualification.


### 2026-11-04 — branch-stream p201 CPU/GPU closure
- Reproduction and exact invocation: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_branch_stream_p201_fullpatch_cpu_gpu_closure_v1.md` (SHA256 `CB7C0A55CD2F080BFD1B4877F4000C433B7F8FEFF6DC17CCB7D5C3BE9DBD4E37`).
- Independent CPU/GPU node19 comparison: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_p201_semantic_closure_v1/node19_artifacts/cpu_gpu_node19_closure.json` (SHA256 `88A832D8FC4F32334B2438FC84EE9D2F588A949D93ADA743C636671FC662125F`).
- 37-node streamed GPU response audit: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_p201_semantic_closure_v1/gpu_full37_artifacts/independent_audit.json` (SHA256 `D48F0F41B43DAEC162640986A215800E63DAE29C205A4C090E4E19CA0A7B91D0`); binds remote response/checkpoint/profile/map and compares with CPU v2 p201 full-core reference.
- Governing operator context and manifest: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_branchctx_f5m56_v2/f5_m56_row0003.json` (SHA256 `FEEE59A7014C737EA4F76C62B45D2947D41445B038C269F3E8828FB92D40C209`) and `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json` (SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`). The 400nm row is one of five f5/m56 calibration responses; its W90 is not a frozen branch width.


- 2026-11-04 virtual-patch edge diagnostic: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_virtual_patch_response_producer_v1.py` (SHA256 `A45F036FBD8F461E8F3E0C0FAB9C1B08407BED8A8869DF28426F24A50AF7D83A`) retains global pixels beyond sensor edges and separates off-detector power after integration; numeric closure pending. Bound by `virtual_patch_f5m56_391p5_p401_node19_closure_manifest_v1.json` (SHA256 `471DF69B8FD7FF83061E4F38C9569A8C2EB4925B1F478C81DFCBE8C57023585D`) and `REPRODUCTION_virtual_patch_f5m56_391p5_p401_v1.md` (SHA256 `E31AF3AA6E586A5E825F1C8D8AFACFFCA16666377F31F42D3D9570F384B36D67`).

### 2026-11-04 Python virtual-patch closure
Source/code/result binding for the f5/m56/391.5nm p401 virtual-patch node19 closure and full37 continuation: producer and comparator are indexed in `wiki/05_CodeNotes/Analysis_Code_Function_Index.md`; compact stage outputs are retained at `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p401_v1/node19_artifacts/`. Comparison result SHA256 `AE7D179C12F4D38FF5B741411F5B5C55A8C6C4E622572A12D7885998A4CD2659`. Remote full37 job is bound by manifest and REPRO v3; it remains one calibration-row diagnostic.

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

## 2026-11-18 阶梯光栅本轮方法冻结来源

归档任务TASK_OPTILAND_MAROONX_UNSLICED_20261116_01。work来源根：`work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/`；最终数值审查`review/final_reference_audit_manifest_v1.json`等21项一致，补核静态及交互展示登记文件。wiki汇总：[[01_Projects/Optiland_MAROONX_Unsliced_Reference_20261116/FROZEN_METHOD_REPORT_20261118]]；逐项清单[[01_Projects/Optiland_MAROONX_Unsliced_Reference_20261116/FREEZE_MANIFEST_20261118]]。只登记当前候选，不借用旧M1/COMSOL/Zemax的资格结论。


## 2026-11-22 OAP 全谱联合 Fisher 信息估计

- `work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/collection_20261021_111120/` 提供 GH5、反演观测、最佳点、预测和参考通道校准。原模型与仪器校准见同批次 `bundle/`。计算及文件对应关系见 [[04_Experiments/OAP_Fisher_20261122_Reproduce]]。


## 2026-11-22 五 ROI 对称差分倾角初始化

- [[04_Experiments/OAP_Fisher_20261122]] 提供分轴差分的 Fisher 信息量。算法与复现说明保存于 `work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/`，使用该批次冻结模型和原局部候选进行开关对照。


## 2026-11-24 OAP 准直 NA 审计

- `work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/geometry_05/real_reflection.zmx` 为原工程，原角功率归档及复算见 [[04_Experiments/OAP_Collimation_NA_Audit_20261124]]。

- 五路共用迈克耳孙 FTS 的独立基线、模块控制与来源：`wiki/01_Projects/Michelson_5ROI_20261124/sources.md`。

- 五路迈克耳孙回程续算与候选P0局部证据：`wiki/01_Projects/Michelson_5ROI_20261124/TASK_STATE.md`。

- 五路迈克耳孙续算材料与元件来源和阶段证据：`wiki/01_Projects/Michelson_5ROI_20261124/sources.md`。

- 五路迈克耳孙ZoomFFT和反射镜局部证据：`wiki/01_Projects/Michelson_5ROI_20261124/sources.md`。

- 五路FTS折转布局、快速模型和分块控制证据：`wiki/01_Projects/Michelson_5ROI_20261124/sources.md`。

- 2026-11-24 五路 FTS：`work/02_analysis_code/michelson_5roi_20261124_v1/` 与 `work/04_results_and_datasets/michelson_5roi_20261124_v1/`：16 mm P0、实际近似光学 Gram、批次及独立检查；局部工程证据，历史上游未收敛。

- 2026-11-25 阶段1：`wiki/04_Experiments/Michelson_FTS_Stage1_20261125.md`，91个受控单色节点、实际场有限锚点、大角/双线/OPD及哈希证据；范围与上游未收敛限制见报告。

- 阶段一补图：`work/02_analysis_code/michelson_5roi_20261124_v1/goal1_optiland_native_figures_v4.py` 与 `goal1_review_spectra_interferograms_v4.py`，其输入和完整哈希见 `work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_optiland_native_final_04/figure_manifest.json` 与 `goal1_review_spectra_interferograms_03/report.json`；用于图形复现和数据溯源。

- 统一全光路渲染及核验来源：`work/02_analysis_code/michelson_5roi_20261124_v1/goal1_optical_continuous_3d_v5.py`；输入及图哈希、逐面追迹记录见 `work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_optical_continuous_3d_04/report.json`。

- 阶段二GPU生产脚本与运行：`work/02_analysis_code/michelson_5roi_gpu_20261125_v1/REPRODUCE.md`；冻结及代表对照 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/freeze_01/manifest.json`、`gram_cpu_gpu_audit_01/report.json`。

- 阶段二实际UV留出、源权重边缘与下游代码/哈希：`work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/holdout_201_local_02/report.json`、`uv_boundary_compare_01/report.json`；复现为 `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/REPRODUCE.md`。

- 阶段二后处理依赖作业启动快照/哈希：`work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/postproduction_setup_03/`；实际代码和复现 `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/REPRODUCE.md`。

- 阶段二全带工程结果及验证：`wiki/04_Experiments/Michelson_FTS_Stage2_20261125.md`；输出、模式归档和本地SHA清单 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/final_integrity_01/manifest.json`。

- 阶段二最终交付逐文件哈希 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/final_integrity_02/manifest.json`，661项。

- 阶段二最终完整SHA清单：`work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/final_integrity_03/manifest.json`，684项；替代先前清单快照。

- 阶段二最终完整SHA清单及旧raw对照：`work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/final_integrity_04/manifest.json`，691项；旧源 `work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/collection_20261021_111120/output/fullband_job_stream01/fullband_GH5.npz`。

- `wiki/01_Projects/FTS_5ROI_Inverse_20261127/`：五路盲反演观测核查与未完成状态。

- 固定样品臂 Optiland 名义装配沿用阶段一保存几何、原真实反射 ZMX 与冻结样品参数。新旧中继比较和各输入哈希见 `work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1/geometry.json`，论证见 `wiki/01_Projects/Michelson_Sample_Arm_Optiland_20261128/报告.md`。


- 样品 0.01° 五路全谱（2026-11-29）准备：用户确认的两轴楔角与就绪状态见 `wiki/01_Projects/Michelson_5ROI_Tilt001_20261129/TASK_STATE.md`；冻结入射场、名义几何及新负载哈希见 `work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/preflight_01/manifest.json`。


- 2026-11-30 五 ROI 条纹工程评价：固定样品臂 Optiland 和冻结 TMM/检测器情景的用途见 `wiki/01_Projects/Michelson_Five_ROI_Fringe_20261130/报告.md`；输入与代码 SHA-256 在 `work/04_results_and_datasets/michelson_five_roi_fringe_20261130_v1/source_sha256.json`。


- 0.01° 样品五路 200–600 nm 全谱输出与质量证据见 wiki/04_Experiments/Michelson_FTS_Tilt001_Fullband_20261130.md。回收清单及主结果在 work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/collected_01/，改善带边积分并保留 201.113 nm 留出失败。

- 固定样品臂第二阶段复谱来源：`wiki/01_Projects/Michelson_Five_ROI_Spectrum_20261130/sources.md`。

- 0.01° 楔角五路拟合的输入与数值验证在 wiki/04_Experiments/Michelson_FTS_Tilt001_Gap_Inversion_20261130.md，机器记录在 work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/gap_inverse_01/fit.json。

- 原版 0.01° 五路七参数结果、输入与验证见 wiki/04_Experiments/Michelson_FTS_Tilt001_Joint_Inversion_20261130.md 和 work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_01/fit.json。

- 固定样品臂单色对照图 `work/04_results_and_datasets/michelson_five_roi_fringe_20261130_v1/snr_v2/monochromatic_controls.png` 的可见度和光子数分别取自同目录 `monochromatic_results.csv` 和 `snr_photons.csv`，对应 `wiki/01_Projects/Michelson_Five_ROI_Fringe_20261130/报告.md` 的单色结果。


- 13路固定臂第一阶段来源：`wiki/01_Projects/Michelson_Sample_Arm_13Paths_20261130/第一阶段报告.md`，文件哈希在结果 `source_sha256.json`。

- 多波长相移干涉 `_v4` 跨膜厚/跨腔长盲评与 `OAP5` 方案 B `Optiland 0.6.1` 光机复核（2026-12-14）：隔离代码位于 `work/02_analysis_code/sparse_wavelength_phase_shift_20261214_v4/`，结果、盲评封存哈希 `blind_truth_sealed_hashes.json`、`89` 项只读冻结输入校验 `frozen_input_hashes.json` 与总清单 `manifest_sha256.json` 位于 `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/`，正式 L2 报告见 `wiki/04_Experiments/Sparse_Wavelength_L3Precheck_BlindAndOptiland_20261214_v4.md`。

- 多波长相移干涉 原理专题 PPT（2026-12-16）内容来源：`wiki/04_Experiments/Sparse_Wavelength_PhaseShift_8Param_Coupled_20261211_v2.md`（8 参必要性与 CRLB）、`wiki/04_Experiments/Sparse_Wavelength_Hardware_Feasibility_20261211_v3.md`（硬件路线与线型 Etalon 泄漏）、`wiki/04_Experiments/Sparse_Wavelength_L3Precheck_BlindAndOptiland_20261214_v4.md`（三级盲反演与 30 组盲评）；解调与求解器公式另核对 `work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v3/lineshape_and_forward_v3.py`、`common_baseline.py` 与 `sparse_wavelength_phase_shift_20261214_v4/blind_solver_v4.py`。示意图由交付目录 `make_figures.py` 依报告绘制，两张引用图自 _v2/_v4 结果目录只读复制。PPT、讲稿与预览在 `C:/Users/wuxianzhi/.orca/bots/ppt/output/多波长相移干涉原理专题_20261216/`。


<!-- sparse_wavelength_vis400_k8_20261216_v1 -->
- 多波长相移干涉 可见光专项使用 work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v3/common_baseline.py、work/02_analysis_code/sparse_wavelength_phase_shift_20261214_v4/blind_solver_v4.py、work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/blind_truth_table.json。完整冻结来源、封存与历史清单核对见 work/04_results_and_datasets/sparse_wavelength_vis400_k8_20261216_v1/frozen_input_hashes.json。

- 多波长相移干涉 专题 PPT 第 6–7 页（2026-12-16 追加）噪声/失配预算数据来源于 owner 提供的多波长相移干涉 Excel 预算分解工作簿（Sheet03/04/05，100 μm 8 参拟合），条目位置（行号区间）按工作簿原样标注；未新增或推算任何数值。


<!-- verification_b_c24_interactive_web_20261216_v1 -->
- 多波长相移干涉 C24 交互网页使用 work/04_results_and_datasets/sparse_wavelength_twoarm_optiland_20261215_v5/ 的 supp_mechanical.json（C24）、geometry.json、candidate.csv、supp_p95.json、supp_diff.csv 和 final_flux_1.csv，报告见 wiki/04_Experiments/Sparse_Wavelength_TwoArm_Optiland_Opt250_20261215_v5.md。相移系数的拟合、薄膜和材料来源见 work/02_analysis_code/verification_b_c24_interactive_web_20261216_v1/REPRODUCE.md。实测输入哈希与产物清单在 work/04_results_and_datasets/verification_b_c24_interactive_web_20261216_v1/。
