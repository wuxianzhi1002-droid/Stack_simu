---
type: project
status: reviewed
created: 2026-10-26
updated: 2026-10-26
tags: [task-state, OAP, cavity-tilt]
---

# 默认腔体倾角更新与独立全谱反演：任务状态

## 当前目标与状态

按授权生成腔体βx=+0.01°、βy=+0.02°的新名义GH5样品，生成200–600 nm五ROI全谱，并用同一M0七参数近似反演完成seed 2026102601和2026102602。**有界计算与本地回收已完成；全谱科学资格未通过，M0的DE全局搜索未收敛。**不能将“运行完成”表述成实验精度、全局最优、唯一解或实物设备已验证。

详细结果：[实验报告](../04_Experiments/OAP_Tilt_Default_Fullband_Inverse_20261026.md)。原任务书：`wiki/01_Projects/TASK_OAP_TILT_DEFAULT_20261026_01.md`。

## 已完成

- v1保留，未运行。接口复核发现同名前向桥/M0来源桥及新观测SHA接线风险；独立v2修复后冻结，未热改运行代码。
- v2代码包：`work/02_analysis_code/oap_tilt_default_20261026_v2/`；包manifest SHA256=`408e1406638d9ddf7da8dec8e99925c18942a979368ceb52ed6f7e13bd18618e`；冻结前向代码指纹=`87d1a5a72cdf3abfe1fd1886b95409ac8c0462db5aaba8dd7cff450a0ac947ef`。M0公式、边界、损失和优化器设置未改。
- 云端只启动块1；RTX4090、machine-id、持久盘UUID与冻结记录一致。命令`bash /mnt/stack_simu_data/STACK_simu/oap_tilt_default_20261026_v2/code/launch_remote.sh run_20261026_01 01`；2026-10-26 19:48:05开始、20:12:31结束，worker计时1464.884秒，退出码0，continuation=`completed`。块1完成后没有启动块2，因为块2只允许在退出75/有效续跑条件下启动。
- 新全谱完整：93/93原生节点，波长200–600 nm、0.02 nm、五ROI×20001；观测逐元素等于本次全谱输出，相关数组有限。
- 两个seed均完成、每个保留12个局部候选和完整轨迹/预测/残差；两次局部拟合成功并落到同一局部解，但DE均40代到上限、`success=false`。
- 400 nm中心GH5 CPU/GPU、Gram及探测器闭合检查通过；M0回调/TMM/Jacobian实施检查通过。详细数值见实验报告。
- 全谱holdout gate=false，最大绝对反射率差3.897699e-5（201.113 nm）；原生场采样和窗口资格=false；有限源积分收敛未评估；真实设备资格=false。旧门槛未改。
- 本地回收目录：`work/04_results_and_datasets/oap_tilt_default_20261026_v2/run_20261026_01/cloud_run_20261026_01/`。239个文件、32,046,373字节，与云端逐文件SHA256全匹配。后处理结果在同run的`analysis_02/`。
- 后处理代码另存：`work/02_analysis_code/oap_tilt_default_20261026_postprocess_v1/`，不属于v2运行包，不改变v2冻结哈希。

## 固定参数和输入隔离

生成值L=100 μm、βx=+0.01°、βy=+0.02°、膜厚30/10/40/40 nm；GH5，原生512²/1.6 mm场、五ROI、200–600 nm/20001点、严格ILS、接收NA=0.0125等基线固定。M0未知量为腔长、βx、βy及四膜厚，腔长bounds[95,105] μm、β各±0.05°、膜厚范围不变。参考校准SHA=`3e1870f80456ebb79b8b6b439f4a20eca3ba2126b25ede9f88de53593cd064ca`。

输入隔离回执记录：优化器未接收生成参数、样品raw/Gram或旧拟合值；两个seed都独立初始化；只使用本次新观测、known-only配置、仪器和固定参考校准。生成值仅在结果封存后用于评分。名义源/材料、OAP和传输近似见实验报告。

## 预算与禁止事项

最多两串行块，每块软预算3300秒、硬限3500秒，总限7000秒。本次块1在预算内以状态completed/退出码0结束，无须块2。不得自动增加seed、预算、GH阶数或其他新对照，不修改科学门槛，不重启运行。禁止修改8769网页或覆盖旧结果。

## 可复现路径和下一步

- 报告：[OAP_Tilt_Default_Fullband_Inverse_20261026.md](../04_Experiments/OAP_Tilt_Default_Fullband_Inverse_20261026.md)
- 生产代码及原运行说明：`work/02_analysis_code/oap_tilt_default_20261026_v2/`
- 云端回收输出/日志：`work/04_results_and_datasets/oap_tilt_default_20261026_v2/run_20261026_01/cloud_run_20261026_01/`
- 本地复核工具：`work/02_analysis_code/oap_tilt_default_20261026_postprocess_v1/`；运行命令及依赖见其`REPRODUCTION.md`。
- 本任务无自动续跑。若另行检查holdout失败或补做数值资格，须为新增范围建新版本并保留本结果。


## 后续DE60收敛检查（独立任务）

- 独立跟进任务[[OAP_Tilt_DE60_TASK_STATE]]已完成；同一观测、同seed fresh population，仅DE上限由40提高至60。两个seed仍未满足DE停止条件。v2结果和状态未改写；详见[[04_Experiments/OAP_Tilt_DE60_Convergence_20261026]]。
