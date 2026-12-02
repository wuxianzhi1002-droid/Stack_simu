---
type: method
status: reviewed
created: 2026-09-08
updated: 2026-09-08
sources:
  - ../../../work/01_simulation_models/01_Lumerical_Workflow/
  - ../../../work/02_analysis_code/
  - ../../../work/02_analysis_code/gpu_acc/
  - ../../../work/04_results_and_datasets/v18_combined_in_spec_50_gpu_job1566102_20260907/results/v18_combined_in_spec_results.json
tags: [TMM, StackRT, version-history, V1-V18, configuration]
---

# TMM / StackRT V1–V18 配置与版本演进总览

## 一句话结论

V1–V18 从动态锁相闭环演进为固定测量角、EQ-99X、strict full-ILS 的 GPU 静态反演；当前正式基线是 **V18：200–600 nm、combined_in_spec、真实角 0.1°–0.2°、独立测角 σ=0.01°、五参数固定角反演、50 realizations**。

## 阅读口径

- V1–V7 以动态/锁相和噪声链为主，V8 后以静态单帧、仪器响应和 GPU 研究为主。
- “Vx”不保证同时存在 `main_vx.py` 与 `tmm_*_vx.py`。V3、V11、V13、V14、V16、V18 中部分版本是解算器、优化器或专题实验分支。
- “历史映射”表示代码内无正式版本号，或实验版本与文件名不同；不据此虚构缺失代码。
- 同一版本的不同波段、噪声等级和样本规模必须分开统计。

## V1–V18 配置总表

| 版本 | 入口/性质 | 光谱与观测 | 角度、参数、噪声 | 解算与状态 |
|---|---|---|---|---|
| V1 | 历史映射 `main.py` | StackRT 静态，200–600 nm/0.02 nm，0°，FFT×8 | clean，无反演 | 正向基线；HSQ 赋值 50 nm、注释 40 nm，存在冲突 |
| V2 | `main_dynamic_v2.py` + lockin V2 | 生成 200–600、拟合 220–580 nm；A=5 nm、1 kHz、0.01 s、40 kHz、400 点 | Air+四膜层；I/D/joint | soft_l1、8 starts；真值起点/真值中心先验，仅作局部闭环 |
| V3 | V2 数据 + lockin V3 | 有限幅值时间均值+1f；global/local 为 8/16 相位点 | Air+四膜层；ideal/no-noise | 去真值起点，prior 默认关；DE population 80、32 starts、32/32 |
| V4 | `main_dynamic_v4.py` | 同 V2 动态配置 | clean/low/medium/high 高斯工程档 | 动态多档噪声生成分支 |
| V5 | `main_dynamic_v5.py` + 实际解算文件 lockin V4 | 动态 I+1f，200–600 nm | 六参数，Angle 0–0.1°；6 因素，clean+3 档=19 case | 消融和 I-only 复跑；每 case 单 realization |
| V6 | `main_dynamic_v6.py`（实际静态）+ lockin V6 | 静态 I-only，200–600 nm | 六参数；clean+5 因素×3 档=16 case | 确定性档位中心、正号；每档单例 |
| V7 | 物理噪声链历史存档，源码当前缺失 | 450–580 nm/0.02 nm；20 frames；光源、ILS、探测器、参考归一化 | cavity_only/cavity_angle/full_stack；角 0–0.1° | 18×20=360 MC；另有 sensitivity 235、reference 100；主要为 TMM cavity_only |
| V8 | `main_v8.py` + static V8 | 450–580 nm/0.02 nm，单帧，无 ILS | 六参数、Angle±0.1°；9 因素×3 档 | stride 5/global 4；DE 8×40、8 starts、600 nfev；L/P/MAP 诊断 |
| V9 | `main_v9.py` + static V9 | 当前 master 200–800 nm/0.02 nm、无 ILS；另有 450–580 长腔批次 | 六参数；当前代码 Air=100 µm；10 因素×3 档 | DE 8×40、8 starts、600 nfev；1 mm 与 100 µm 分支分开 |
| V10 | `main_v10.py` + static V10 + `v10_gpu` | reported 450–580/0.02；内部 0.002 nm；ILS FWHM 0.02 nm；QE/throughput | 六参数；四档误差；401 例 | strict full-ILS；DE 8×40、8 starts、600 nfev；380/401 成功，21 formal non-convergence；冻结 |
| V11 | `v11_optimizer`，无独立生成器 | 沿用 V10；450–580/220–580 比较 | 六参数；q=θ²、ranking/basin | strict GPU 研究，不回写 V10 |
| V12 | `main_v12.py` + CPU/GPU V12 | 450–580、220–580 StackRT；strict full-ILS | true 0.1–0.2°；固定独立测量角、五参数、无 MAP；σθ=0.01° 与 0.001° 两类 401 例 | DE 8×40、8 starts、600 nfev；边界 margin 2%、weight 0.05；GPU B40/B11 |
| V13 | `v13_optimizer` | 220–580 nm；16 帧 single/average/joint | 固定角 σθ=0.001°；五参数+单 nuisance MAP；typical、各 100 例 | offset σ/bound=0.001/0.003 nm；scale=5/15 ppm；source center=0.005/0.015 nm |
| V14 | `v14_stage1` | 通用 V12 仪器代理，master 200–800；五个嵌套波段 | 固定角 σθ=0.001°；五参数；typical 100 | strict GPU+信息矩阵；200–800 总体最佳；未用 EQ-99X |
| V15 | `main_v15.py` + `v15_optimizer` | 数字化 EQ-99X；Stage 1 五波段；Stage 3 为 220–580/200–800 | 固定角 σθ=0.001°、五参数；历史 0°/0.2° | typical 100 组；0° 方案被 V16 替代 |
| V16 | `v16_optimizer` | EQ-99X；两波段；长波嵌套及五个 200 nm 等带宽窗口 | 非零网格 0.02–0.20°，优选 0.02°/0.20°；另有 0.1°/0.2°、200–600 专项 | 双角改善信息矩阵但未稳定改善 Air；专项总 100 组，combined_typical 仅 10 对；已暂停 |
| V17 | `main_v15.py` + `v17_optimizer` | EQ-99X，200–600 nm；输出/内部 0.02/0.002 nm；ILS 0.02 nm | true U[0.1°,0.2°]；固定测量角 σθ=0.01°；五参数；combined typical | 10 场景×50 配对=500 fits；标定残差主导膜厚，测角与标定共同限制 Air；历史基线 |
| V18 | `main_v15.py` StackRT 封装 + `v18_optimizer` | EQ-99X，200–600 nm，20001 点；内部 0.002 nm、strict ILS；10组×16帧探测器对角协方差 | true U[0.1°,0.2°]；固定测量角 σθ=0.01°；五参数；combined_in_spec，50 例 | DE 8×40、8 starts、600 nfev；RTX 4090；50/50 terminated/closure PASS；当前基线 |

## 物理与参数口径

V2–V8 的典型真值为 Air=1000 µm、HSQ/PSS/SOC/TiO2=30/10/40/40 nm；V9 同时存在 1 mm 与 100 µm 分支；V10–V18 静态主线为 Air=100 µm、四膜层 30/10/40/40 nm。V8–V11 的 100 µm 六参数分支常用范围：Air 95–105 µm、HSQ 20–40 nm、PSS 1–20 nm、SOC/TiO2 30–50 nm、Angle −0.1°–0.1°。

V12 起采用方案 A：Angle 从 NPZ 读取独立测量值，在全局和局部前向评估中固定，仅拟合 Air 与四层膜厚。Air 输出是模型的几何空气层厚度，不是通过角度反算的等效长度。

## 优化器演进

| 阶段 | 全局/局部 | 正式前向模型 |
|---|---|---|
| V2–V3 | 8 个局部起点发展到 DE population 80 + 32 starts | 动态小信号到有限幅值均值+1f |
| V8–V10 CPU | DE 8×40；8 starts；600 nfev | V8/V9 无 ILS；V10 strict full-ILS |
| V10–V12 GPU | population-batched DE；GPU residual/Jacobian；SciPy 编排 | strict full-ILS |
| V13–V17 | 按专题加入 nuisance、多帧、双角、消融 | strict full-ILS |
| V18 | population 40（8×5）、40 iter、deferred；8 starts、600 nfev、gtol 1e-5 | strict full-ILS + in_spec detector diagonal covariance |

`fast_no_ils` 仅用于候选生成研究；正式局部拟合、最终排序和科学结果保持 0.002 nm 内部轴与 ILS。

## V18 当前权威配置和结果

| 项目 | 配置 |
|---|---|
| 波段/采样 | 200–600 nm；0.02 nm；20001 点 |
| 光源/仪器 | EQ-99X；0.002 nm 内部轴；Gaussian ILS FWHM 0.02 nm |
| 真值 | Air=100 µm；四膜层 30/10/40/40 nm |
| 角度 | true U[0.1°,0.2°]；独立测量 σ=0.01°；固定、不拟合、无 MAP |
| 噪声/样本 | combined_in_spec；幅值 0.80–1.00；r0–r49 |
| GPU/验收 | RTX 4090；strict global/local；50/50 terminated、50/50 closure、PASS |

V18 in_spec 上限：`n=0.0005`、`k=0.01`、source center `0.020 nm`、source power `0.003`、axis offset `0.003 nm`、axis scale `10 ppm`、thermal drift `0.003 nm`、calibration residual `0.018 nm`、detector multiplier `1.5`。旧内核 `angle_max_deg=0.01°` 仅作审计字段，独立测角由 σθ=0.01° 定义。

job `1566102`：Air 绝对误差均值/中位数/P95 为 **3.31296/2.83051/8.02880 nm**；膜厚 MAE 为 **3.56984/3.30066/6.45441 nm**；边界命中率 **34%**。这些值只代表 combined_in_spec 50 例，不与 V17 combined_typical 混合。

## 可用性、冲突和已替代决策

- 当前生成器：`main.py`、`main_dynamic_v2/v4/v5/v6.py`、`main_v8/v9/v10/v12/v15.py`；CPU 解算器有 lock-in V2/V3/V4/V6 和静态 V8/V9/V10/V12。
- V11、V13–V18 专题代码主要在 `gpu_acc/v*_optimizer/`；无同名 `main_vx.py` 不表示版本不存在。
- V7 四个历史源码入口当前均不存在，只能由知识页追溯，恢复前不能声称可直接复现。
- V1 是 `main.py` 的历史映射；V4/V5 实验版本与解算文件名不完全一致。
- V1 HSQ 注释/赋值、V2 20000/20001 点、V9 1 mm/100 µm 为保留冲突。
- 当前正式波段为 200–600 nm；0° 设计失效，多角度暂停；V12 后固定独立测量角，无 Angle MAP。
- V17 typical 是历史消融；2026-09-07 后默认 in_spec，V18 是首个正式 combined_in_spec 50 例批次。
- 不同等级、噪声类型、样本规模不得合并统计。

## 主要知识入口

- [[04_Experiments/Simulation_Reports/Height_Modulated_Lockin_Joint_Inversion_Progress_20260714]]
- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_Lockin_v3_20260715]]
- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V5_Noise_Ablation_20260717]]
- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_I_Only_Noise_Matrix_v6_20260721]]
- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Physical_Noise_Pipeline_v7_20260808]]
- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_Single_Frame_V8_20260812]]
- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_Single_Frame_V9_20260817]]
- [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]]
- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V12_StackRT_Fixed_Angle_20260901]]
- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V13_V15_Progress_20260905]]
- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V16_Nonzero_Angle_Band_Information_20260906]]
- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V17_200_600_Single_Angle_Ablation_20260906]]
- [[03_Methods/Simulation/V10_V17_Noise_Level_Definitions_20260907]]
- [[CURRENT_SIMULATION_TASK]]
