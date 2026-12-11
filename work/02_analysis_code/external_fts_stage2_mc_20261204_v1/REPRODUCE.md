# 外置五路 FTS 第二阶段蒙特卡洛仿真复现说明

## 1. 运行环境与依赖

- 结果清单 `work/04_results_and_datasets/external_fts_stage2_mc_20261204_v1/stage2_manifest.json` 记录运行模式为 `full`，平台为 `Windows-11-10.0.26100-SP0`。
- Python 3.12.4（Anaconda，AMD64），NumPy 1.26.4，SciPy 1.13.1，Matplotlib 3.8.4。

## 2. 只读冻结输入与随机种子

- 基线拟合与评分文件为 `work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_de_03/fit.json` 和 `work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_de_03/score.json`。
- 辐射工作点文件为 `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261204_v1/radiometric_stage2_workpoint.json`。
- `stage2_runner.py` 从噪声生成器获取批次工况，并将工况规格随检查点保存。随机种子由噪声生成器按工况管理，运行命令没有独立的种子参数。
- 运行脚本通过导入获取观测数据、几何、仪器配置及 EQ-99X 辐亮度数据。恢复普通检查点时，脚本核对工况规格与输入及源码指纹。恢复有限模型审计时，脚本核对源检查点的 SHA-256。

## 3. 执行命令（从仓库根目录按顺序执行）

历史执行使用以下命令。`--workers 6 --resume` 来自执行记录，结果清单未保存这些 CLI 参数。`zero` 分支直接生成 `zero.json`，其计算不使用进程池或检查点恢复。

```powershell
$codeDir = "work/02_analysis_code/external_fts_stage2_mc_20261204_v1"
$env:OPENBLAS_NUM_THREADS = "1"
$env:OMP_NUM_THREADS = "1"
$env:MKL_NUM_THREADS = "1"

python "$codeDir/stage2_runner.py" --batch zero --workers 6 --resume
python "$codeDir/stage2_runner.py" --batch smoke --workers 6 --resume
python "$codeDir/stage2_runner.py" --batch mc1 --workers 6 --resume
python "$codeDir/stage2_runner.py" --batch mc2 --workers 6 --resume
python "$codeDir/stage2_runner.py" --batch mc3 --workers 6 --resume
python "$codeDir/stage2_runner.py" --batch mc4 --workers 6 --resume
python "$codeDir/stage2_runner.py" --batch finite_audit --workers 6 --resume
python "$codeDir/stage2_score_and_report.py"
```

## 4. 输出目录与校验状态

- 结果目录为 `work/04_results_and_datasets/external_fts_stage2_mc_20261204_v1/`。
- `stage2_summary.json` 包含 294 个检查点（290 个正式 MC 检查点和 4 个 smoke 检查点）。另有 4 个独立的 `finite_audit` 文件。清单的 `checkpoints_sha256` 逐文件记录普通检查点和审计文件，两类合计 298 项。
- 历史运行达到 **L2 数值验证**，范围包括零噪声腔长闭合和四个工况的有限模型审计。运行脚本要求 OLS 与 WLS 的零噪声绝对腔长偏差均小于 $0.05\,\mathrm{nm}$。本次文档交付仅核对清单、运行接口及文档内容。

## 5. 清单记录的 SHA-256

下表引用历史运行清单。参考文件路径已转换为仓库相对路径。

| 类别 | 仓库相对路径 | SHA-256 |
| --- | --- | --- |
| 代码 | `work/02_analysis_code/external_fts_stage2_mc_20261204_v1/stage2_noise_generator.py` | `eabba5ee5718c5b2098f6193ce1fafabd27f4953b795ff754bd10c7bf7ccf2fb` |
| 代码 | `work/02_analysis_code/external_fts_stage2_mc_20261204_v1/stage2_blind_solver.py` | `8f4e72f231126e53ad78c4d7c0242c78aa3a4e935f24c6bea862ccf247446975` |
| 代码 | `work/02_analysis_code/external_fts_stage2_mc_20261204_v1/stage2_runner.py` | `bbd6c0f437268c8667a3fe3bdbbbda5bcdb10b8e79068e4fbfa4136188267b65` |
| 代码 | `work/02_analysis_code/external_fts_stage2_mc_20261204_v1/stage2_score_and_report.py` | `6deaab1793e6d9d74eb279760e91fddca1a6b3370843eef029c66ae13e8d3f7a` |
| 参考 | `work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_de_03/fit.json` | `094dced219e4b34b9ee1d46fa0fe206c26de9fa7aa2822071abb23c50ade2c19` |
| 参考 | `work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_de_03/score.json` | `463f887c391357c2043110b5f86f1cbbc18dc46fb0eb49c8695ced3488633247` |
| 输出 | `work/04_results_and_datasets/external_fts_stage2_mc_20261204_v1/pre_score_sealed_hashes.json` | `b0fe503525b74c87acd8d86e4efb48930e843f72b629652885d1964db7032fcf` |
| 输出 | `work/04_results_and_datasets/external_fts_stage2_mc_20261204_v1/stage2_all_cases.csv` | `649225ec16e995c485b25ae59eb5d97c9f3f991a3bb47cfd77ddfd20c11c710c` |
| 输出 | `work/04_results_and_datasets/external_fts_stage2_mc_20261204_v1/stage2_summary.json` | `ec215a9e96f3df5258b5823a70413afc9a9562712545e547a17572fd71745abd` |
| 输出 | `work/04_results_and_datasets/external_fts_stage2_mc_20261204_v1/figures/mc1_top6_errors.png` | `1f385450b4b4340f317cad4d6526656b950099b5c832ced9851a250cf7be84c8` |
| 输出 | `work/04_results_and_datasets/external_fts_stage2_mc_20261204_v1/figures/mc2_combined_power_tiers.png` | `939d2542eeb214fec953dadfc72c56c8a5f4dd9db0baaeb73abc7796b21cc3c1` |
| 输出 | `work/04_results_and_datasets/external_fts_stage2_mc_20261204_v1/figures/mc3_reference_strategy.png` | `7a2fbde0499916b8f8e8ab25ee8e340f3212fcd894322ea1dba17de6d9b36152` |
| 输出 | `work/04_results_and_datasets/external_fts_stage2_mc_20261204_v1/figures/mc4_zpd_estimators.png` | `53a5c99d9627fbaabdd391627f11e122a0d03329e7bc290204c91ea7cfdacd95` |
