# 接收端A/B整合 v4r1 复现说明

任务 `TASK_RECEIVER_ROI_INTEGRATION_20261027_01`。v4r1 独立于 v1-v3；本地源码、配置及部署入口先冻结。

- 代码：`work/02_analysis_code/receiver_roi_integration_20261027_v4r1/`。
- 输出：`work/04_results_and_datasets/receiver_roi_integration_20261027_v4r1/run_20261027_01/`。
- 原生场只读：`/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1/data`；由原manifest逐文件校验。
- 固定环境：`/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/environment`；不安装或升级。
- 执行入口：`bash code/launch_receiver.sh block_04 p1p2`；仅在P1通过且P2软预算暂停后续行：`bash code/launch_receiver.sh block_04 p2`。
- 单GPU全局锁 `/mnt/stack_simu_data/.stack_simu_gpu.lock`；单块软预算3300秒、硬限3500秒；最多剩block_03/04，累计14000秒账本不重置。
- `receiver_package_manifest.json`与LF `receiver_package.sha256`绑定实际包。
- P3接收器全谱入口和P4的M0/M_R专用入口尚未冻结；旧finalizer/反演脚本不作为其替代。


Repair note: this independent v4r1 adds the missing `rotation` import discovered in v4 block_03. No other scientific code or settings changed. It consumes the final authorized block_04; no further code version or retry is implied.
