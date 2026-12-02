---
type: experiment
status: reviewed
created: 2026-10-19
updated: 2026-10-19
sources:
  - ../../work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v2/unpacked_20261019_192725/pilot_readback.json
  - ../../work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v2/unpacked_20261019_192725/delivery_audit.json
  - ../../work/02_analysis_code/system_realism_stage2_pilot_readback_20261019_v1/verify_delivery.py
tags: [stage2, GPU-pilot, finite-scope-pass, not-fullband-qualified]
---

# 阶段2 GPU先导结果：六点有限验证通过

## 一句话结论

job1714087于13:54:06 COMPLETED0:0，19:27完整回收并实际本地验收：**A/zero两个锚点×200/400/600nm共6/6点通过**。旧场关闭新增模块的Gram闭合最大6.106226635438361e-16、比值闭合最大4.440892098500626e-16，均小于原1e-9门槛。单离轴源两确定偏振的原始样品/参考功率和、固定接收轴、密轴合成探测控制及保存数据读回通过。仅签发本轮三波长有效理想RF端口先导，不是全谱/模式数收敛/真实OAP/生产或实验准确度认证。

用户最新要求“不用定时任务，等待输出即可”：本对话定时跟进0-6已实际删除；此次只回收、验收、交付当前作业，不自动提交后续科学任务。

## 实际作业、环境与文件

- 回执：`work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v2/submission_pilot_001.json`，唯一job1714087；没有本轮新增sbatch。
- 调度时间：13:07:37提交、13:50:22启动、13:54:06结束；排队42分45秒，作业3分44秒。主程序wall_seconds=195.4740553572774，含初始化/前向/主机控制与IO，不是纯GPU核计时，不提供未测CPU/GPU加速比。
- 分区gpu_5090、8CPU、单GPU/1h，实际节点wqd10nah11g1；设备实测NVIDIA GeForce RTX 5090，CuPy13.6.0、cuFINUFFT2.5.1、CUDA模块12.8，计算Python3.11.16；完整pip freeze在environment_1714087.txt。
- profile前、module后、venv后白名单分配元数据一致；后两设备探针及runtime均见1个可用GPU，未重写CUDA_VISIBLE_DEVICES或跨分配切卡。成功只是本节点本次分配可用，不证明旧1714013故障的节点/分配/环境根因。
- 完整归档`full_archive_1714087_20261019_192725.tar`，307200字节，SHA256 `6d866415ce0671b926766cfb10867afab9ef65308c30fbe3bb6a083ac80cbeb7`；解包`unpacked_20261019_192725`，所有原始Slurm日志/inputs/6个NPZ/runtime/环境/三位置设备记录保存。
- v2十四部署文件manifest SHA256 `4b0f8d616890c706f6fe0a14ade5141ae89dc89d55ed4fb01c42c2692fd21e6d`。本地完整源码/四原样依赖来源及先前失败见[恢复复现](../05_CodeNotes/Stage2_GPU_Pilot_v2_Recovery_20261019.md)。旧1714013失败全包和原v1/v5均保留，不覆盖。
- GPU峰值未测（null）；结束时内存池1578954752字节**不是峰值**。本轮不含全局搜索/局部拟合/盲反演，相关优化时间与唯一性不作声称。

## 六点关闭回归结果

| 锚点 | 波长nm | 原始/旧归一化Gram最大差 | 重建比值最大差 | 本地读回 |
| --- | ---: | ---: | ---: | --- |
| interior_A | 200 | 3.885780586188048e-16 | 4.440892098500626e-16 | 通过 |
| interior_A | 400 | 2.220446049250313e-16 | 4.440892098500626e-16 | 通过 |
| interior_A | 600 | 6.106226635438361e-16 | 3.885780586188048e-16 | 通过 |
| zero_tilt | 200 | 3.3306690738754696e-16 | 3.3306690738754696e-16 | 通过 |
| zero_tilt | 400 | 3.885780586188048e-16 | 2.7755575615628914e-16 | 通过 |
| zero_tilt | 600 | 2.7755575615628914e-16 | 3.3306690738754696e-16 | 通过 |

原始模式Gram/参考通量/载波/样品功率、两偏振各0.5加权和、功率和后比值，NPZ形状/dtype/有限性/Hermitian/hash均由原verify_pilot实际读回通过。接收方向固定(.1°,0°)，未随离轴源点转动；没有平均归一化模式比值。单源坐标是给定高斯的(+1σx,+1σy)，不是扩展源模式数收敛。

GPU小控制：LazyPaths路径相对闭合4.919401737756418e-16/Gram3.3306690738754696e-16；变换有限和1.334872904133263e-12/分批0。合成密轴探测单位参考对旧response最大差2.498001805406602e-16，参考线性算子相对差7.736827535431914e-16、非均匀参考有限。密轴控制是合成谱，不把三个光学点插值当物理全谱。

## 精确输入与验证层次

逐点inputs.json与冻结v2 config按JSON值和类型完全一致，actual grid=3072/window1.6mm、瞳512×2048、ROI96×384、5ROI/NA.0125/12返回、complex128/eps1e-12。runtime.read_only_baseline_configuration是后台初始化参考（其中grid512），不能把它误当逐点前向网格；实际cavity显式读取config，各点精确inputs已另行审计。

原verify_pilot生成pilot_readback.json，独立本地verify_delivery.py生成delivery_audit.json；后者进一步核对归档/十四冻结源、六点精确配置及类型、逐点输入/NPZ hash、三位置设备信息、环境/原始日志及未放行标记，均实际通过。没有重跑GPU或覆盖既有报告。

## 实际本地复现入口

项目根目录执行，以下输出现均已存在；验收脚本拒绝覆盖，不能为查询状态无谓重跑：

```powershell
python work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v2/ops.py collect --receipt work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v2/submission_pilot_001.json
python work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/unpack_longpaths.py --archive work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v2/full_archive_1714087_20261019_192725.tar --target work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v2/unpacked_20261019_192725
python work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v2/verify_pilot.py --snapshot work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v2/unpacked_20261019_192725
python work/02_analysis_code/system_realism_stage2_pilot_readback_20261019_v1/verify_delivery.py --snapshot work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v2/unpacked_20261019_192725
```

本地审计环境Python3.12.4/Windows11，原数值读回NumPy1.26.4，无新增随机输入/种子。本地审计源SHA256 `1f633888c812075e565d8b0690e5713f7173c2fda1367825a16809b464f8ea5f`，报告同时记录全部证据hash。

## 尚未完成与不确定性

fullband_qualified=false、mode_convergence_passed=false、real_OAP_validated=false、production_release=false。尚无3/5/7/9阶同源模式光学收敛、空间/有限孔径/偏振/全谱17留出及五单因素方案完整资格；也未推进后续3–6。本轮结果不改变阶段0累计12/30，剩余缓存/失败保留，不自动chunk010。

名义材料是用户豁免改进的输入，不是材料身份验证通过；理想RF/源坐标映射/孔径前相对通量与五UV多模光纤仍为批准设计假设。实际OAP处方/镀膜Jones/绝对源通量及输入不确定性未实测，不把数值一致等同实验精度或全参数唯一性认证。
