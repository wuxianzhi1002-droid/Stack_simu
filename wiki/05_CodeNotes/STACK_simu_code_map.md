---
type: code_note
status: draft
created: 2026-07-03
updated: 2026-09-08
sources:
  - ../../work/
tags:
  - code-map
  - simulation
---

# STACK_simu Code Map

> 2026-10-14补充：本页保留历史主线和结果地图；`work/02_analysis_code/`完整逐文件功能、接口及当前空间/GPU/网页主线见 [分析代码功能索引](Analysis_Code_Function_Index.md)。新增或实质修改该目录代码时须同步更新新索引。

## 一句话结论

仓库采用 `work + wiki` 分层：`work/` 保留研究资产，`wiki/` 负责知识入口。本页只标记当前仍值得进入阅读链的代码和结果目录。

## 主目录

| 路径 | 说明 |
|---|---|
| `../../work/01_simulation_models/01_Lumerical_Workflow/` | Lumerical/StackRT 主流程、主脚本、噪声生成与仿真输出 |
| `../../work/01_simulation_models/02_Zemax_Workflow/` | Zemax 自动化与相关资产 |
| `../../work/01_simulation_models/03_MATLAB_Validation/` | MATLAB 或跨工具验证数据 |
| `../../work/02_analysis_code/` | 独立分析、对比、反演与后处理脚本 |
| `../../work/03_ml_inverse_modeling/ML try/` | ML 数据集、训练脚本、模型与训练输出 |
| `../../work/04_results_and_datasets/` | 实验与仿真结果目录、报告和 manifest |
| `../../work/05_reference_materials/03_Common_Docs/` | 参考资料和非 Markdown 附件 |
| `../../work/06_environment/04_Environment_Config/` | 环境说明 |

## 关键实验链

### v7 物理噪声链

| 路径 | 职责 |
|---|---|
| `../../work/01_simulation_models/01_Lumerical_Workflow/noise_config_v7.json` | 统一噪声与采样配置 |
| `../../work/01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | TMM、潜变量和测量链 |
| `../../work/01_simulation_models/01_Lumerical_Workflow/main_dynamic_v7.py` | 生成 StackRT/TMM、NPZ、truth 与 dashboard |
| `../../work/02_analysis_code/tmm_noise_inversion_v7.py` | 独立 TMM 反演 |

### v8 单帧静态六参数反演

| 路径 | 职责 |
|---|---|
| `../../work/01_simulation_models/01_Lumerical_Workflow/main_v8.py` | 生成 `static_stackrt_v8` |
| `../../work/02_analysis_code/tmm_joint_inversion_v8.py` | 六参数单帧反演 |
| `../../work/02_analysis_code/tmm_compare_L_P_MAP.py` | `L_theta / P_fixed / P_theta_MAP` 参数化对比 |
| `../../work/01_simulation_models/01_Lumerical_Workflow/problem.txt` | 需求与高优先级问题说明 |
| `../../work/01_simulation_models/01_Lumerical_Workflow/prompt.txt` | 任务边界与实现提示 |

### v9 长腔与带宽对比

| 路径 | 职责 |
|---|---|
| `../../work/01_simulation_models/01_Lumerical_Workflow/main_v9.py` | 生成 `static_stackrt_v9` 数据集与噪声 case |
| `../../work/02_analysis_code/tmm_joint_inversion_v9.py` | 对 `estimated_calibrated_wavelengths` 做六参数反演 |
| `../../work/02_analysis_code/compare_fit_bandwidth_v9.py` | 固定中心波段宽度对比 |
| `../../work/04_results_and_datasets/tmm_joint_inversion_v9_20260817_182044/` | v9 正式首轮统计 |
| `../../work/04_results_and_datasets/tmm_fit_bandwidth_comparison_v9_20260826_122414/` | 20-320 nm 窗口对比报告 |

说明：

- `2026-08-17/19` 那条 v9 主线按“长腔诊断页”管理
- `2026-08-26` 带宽对比使用的是 `Air=100.0` 数据集，不应混入 `1 mm` 长腔主结论

### v10 与 GPU 迁移

| 路径 | 职责 |
|---|---|
| `../../work/01_simulation_models/01_Lumerical_Workflow/main_v10.py` | 生成 reported axis、true pixel center、QE 与 Gaussian ILS 相关数据 |
| `../../work/02_analysis_code/tmm_joint_inversion_v10.py` | formal V10 反演入口 |
| `../../work/02_analysis_code/gpu_acc/` | GPU 迁移项目目录，含阶段 README、freeze manifest、集群脚本与结果 |
| `../../work/02_analysis_code/gpu_acc/v10_gpu/` | GPU backend、Jacobian、optimizer adapter 与测试 |
| `../../work/02_analysis_code/gpu_acc/cluster_runs/` | 各阶段 Slurm 作业输出、summary 与诊断文件 |

#### `gpu_acc` 阶段入口

| 文件 | 作用 |
|---|---|
| `PHASE0_PHASE1_README.md` | strict TMM 数值闭环与集群入口 |
| `PHASE2_README.md` | strict ILS / spectrometer response |
| `PHASE3_README.md` | 六参数 B=13 batch Jacobian |
| `PHASE3_IDENTIFIABILITY_README.md` | Air-Angle 可辨识性诊断 |
| `PHASE4_README.md` | 单 NPZ GPU local optimizer 集成 |
| `PHASE5_README.md` | formal V10 本地拟合 GPU 集成 |

## 当前阅读建议

1. 先看 `main_v8.py -> tmm_joint_inversion_v8.py -> TMM_Static_Single_Frame_V8_20260812`
2. 再看 `main_v9.py -> tmm_joint_inversion_v9.py -> TMM_Static_Single_Frame_V9_20260817`
3. 如果关注性能迁移，再看 `main_v10.py -> tmm_joint_inversion_v10.py -> gpu_acc/* -> V10_GPU_Acceleration_Requirements_20260826`

### v13–v15 nuisance、宽波段与双角度

| 路径 | 职责 |
|---|---|
| `../../work/02_analysis_code/gpu_acc/v13_optimizer/` | 单 nuisance MAP、16 帧数据与联合拟合 |
| `../../work/02_analysis_code/gpu_acc/v14_stage1/` | 宽波段 Stage 1 数据、信息量与五档波段运行 |
| `../../work/02_analysis_code/gpu_acc/v15_optimizer/` | EQ-99X 光谱代理、Stage 1/3、多角度与分析 |
| `../../work/04_results_and_datasets/v15_eq99x_remote_collected/` | V15 远端正式结果、日志与哈希审计 |

建议阅读顺序：`v13_optimizer -> v14_stage1 -> v15_optimizer -> TMM_Joint_Inversion_V13_V15_Progress_20260905`。

### V16 非零角度与信息窗口

| 路径 | 职责 |
|---|---|
| `../../work/02_analysis_code/gpu_acc/v16_optimizer/angle_design.py` | 排除 0° 后的双角组合鲁棒优化 |
| `../../work/02_analysis_code/gpu_acc/v16_optimizer/multiangle_runner.py` | 220–580/200–800 nm 单角与双角 GPU 联合反演 |
| `../../work/02_analysis_code/gpu_acc/v16_optimizer/longwave_information.py` | 固定 0.02° 的长波嵌套窗口探索 |
| `../../work/02_analysis_code/gpu_acc/v16_optimizer/equal_bandwidth_v15_angles.py` | 使用 V15 逐 NPZ 固定测量角的等带宽信息分析 |
| `../../work/04_results_and_datasets/v16_eq99x_nonzero_stage3_remote_collected/` | V16 Stage 3 正式结果、日志与哈希 |
| `../../work/04_results_and_datasets/v16_stage1c_equal_bandwidth_v15_angles_gpu_job1559816_20260906/` | 等带宽正式信息结果与审计 |

建议阅读顺序：`v16_optimizer/angle_design.py -> multiangle_runner.py -> equal_bandwidth_v15_angles.py -> TMM_Joint_Inversion_V16_Nonzero_Angle_Band_Information_20260906`。

### V17–V18 当前单角度主线

完整版本配置见 [[03_Methods/Simulation/TMM_StackRT_V1_V18_Configuration_Overview_20260908]]。

| 路径 | 职责 |
|---|---|
| `../../work/02_analysis_code/gpu_acc/v17_optimizer/` | 200–600 nm、combined typical、50 对消融 |
| `../../work/02_analysis_code/gpu_acc/v18_optimizer/` | combined_in_spec、探测器协方差、GPU 反演和冻结清单 |
| `../../work/04_results_and_datasets/v18_combined_in_spec_50_gpu_job1566102_20260907/results/` | V18 job 1566102 正式结果 |

V17 是 typical 历史基线，V18 是当前 in_spec 基线。V18 无 `main_v18.py`，由 `main_v15.py` 的 EQ-99X/StackRT 合同封装生成。
