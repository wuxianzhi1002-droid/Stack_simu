# PMMA 波长迁移专项状态

- 目标为 M0、A1、A2、B 和 Etalon 的实跑、独立盲评分与 SHA-256 封存。工作树是 STACK_simu 主目录。
- 冻结边界在结果目录的 `frozen_input_hashes.json`，覆盖验证 B v1–v5、Vis400 K8、OAP 修正全带链、Stage 2 v2 及其祖先。Vis400 报告独立核查。
- M0 完成零噪声代数解调、同口径 CRLB、局部闭合、冻结盲搜和盲搜起点的精确积分复核。A1 完成 12 套 K10 和 72 组有向迁移。A2 完成 48 个观测与 96 个评分分支，A11 的两组几何均为 0/24。
- B 完成 16 套 K10、400 个封存观测和 800 个评分分支。全部分支完成拟合，几何门槛合计 0/800。完成材料与探测器来源审查、代理敏感性与 Etalon 的 96 组积分。
- 参数、种子、扰动开关与复现命令见 `REPRODUCE.md`。结果位于 `work/04_results_and_datasets/pmma_wavelength_transfer_and_nir_20261216_v1/`，报告位于 `wiki/04_Experiments/PMMA_Wavelength_Transfer_And_NIR_Feasibility_20261216_v1.md`。
- 验证级别为合成数据 L2 数值核查。项目专用 SOC/PSS、TiO₂ 相态、PMMA 外推区与 600 nm 以外的双臂传递仍待样品和整机实测。报告尾部列出主控可追加的共享知识条目。
- 最终冻结核查和文件完整性以 `frozen_input_hashes.json`、`vis400_report_sha256.json`、`delivery_selfcheck.json` 与 `manifest_sha256.json` 为准。

