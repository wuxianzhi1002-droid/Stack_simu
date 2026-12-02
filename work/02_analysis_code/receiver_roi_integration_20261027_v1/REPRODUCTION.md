# 接收端A/B整合 v1 复现说明

任务：`TASK_RECEIVER_ROI_INTEGRATION_20261027_01`。所有正式数组、优化和光学计算在已核验的云端 RTX 4090 进行；本机只做源码静态检查、清单与哈希核对。

- 冻结源码：`work/02_analysis_code/receiver_roi_integration_20261027_v1/`。
- 结果：`work/04_results_and_datasets/receiver_roi_integration_20261027_v1/run_20261027_01/`。
- 原生输入只读引用：`/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1/data`；93条记录、186个场/元数据文件由清单标识。
- 固定环境：`/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/environment`；Python、NumPy、SciPy、CuPy、FINUFFT、CUFINUFFT的实际版本由每块 `runtime_versions.txt` 记录。
- 入口：`bash code/launch_receiver.sh block_01 p1` 或 `bash code/launch_receiver.sh block_02 p2`；每个唯一块先建立结果目录，再在一个tmux会话中启动。单GPU共享锁、3300秒软预算、3500秒硬限。
- 每次执行前先核对machine-id、GPU UUID、持久盘UUID以及运行/锁状态。
- 科学设置：GH5、25源位置、双偏振、原生复场；名义接收中继f2/f3=203.2/50.8 mm，倍率−0.25，输入瞳5.08 mm，像方NA0.05，50 μm纤芯；固定原ILS和仪器响应。B1采用裸熔石英界面名义Fresnel级联，未模拟楔角、后表面杂散和真实镀膜。
- 新模块和实际提交命令/哈希由 `receiver_package_manifest.json`、`receiver_package.sha256` 及结果目录的交付清单绑定。
