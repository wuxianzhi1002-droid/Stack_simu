# 接收端A/B整合 v4r4 复现说明

任务 `TASK_RECEIVER_ROI_INTEGRATION_20261027_01`。本版本独立于v1-v4r1，保留所有失败包与回执。

- 本地代码包：`work/02_analysis_code/receiver_roi_integration_20261027_v4r4/`
- 本地输出：`work/04_results_and_datasets/receiver_roi_integration_20261027_v4r4/run_20261027_01/`
- 版本单一来源：`receiver_package_identity.json`。代码先读该文件，将`package_version`与manifest版本核对；报告、continuation和P2续块记录使用已校验版本。
- 云端根目录：`/mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261027_v4r4`；原生场及环境沿用已核验只读路径。
- 运行示例：`bash code/launch_receiver.sh block_08 p1p2`。P1全部门槛通过后才执行P2。软预算3300秒、单块硬限3500秒、共享GPU锁。
- P2跨块续行须使用新的递增block号及`p2`阶段；入口验证前一块存在终态回执，且P1报告/continuation哈希与当前包一致。
- 代码包冻结后不热改；变更须复制到新独立版本。旧v4/v4r1失败材料不覆盖。

本版本解决的是包版本字符串不一致导致的前置拒绝，不改变光学方程、数据、ILS、优化器或科学门槛。是否通过P1/P2以云端实际报告为准。

修正：复场已按固定接收轴去载波，FFT频率本身是相对频率；孔径与像面离焦使用相对频率，矢量功率计算只加回一次轴频率。P1报告保存逐ROI功率/比值。

修正记录：v4r3在复场处理时遗留两个旧频率变量名，block_07在P1阶段触发NameError；v4r4把Jones变换后相同的绝对波矢网格传入通量计算，新增残留变量名静态测试。
