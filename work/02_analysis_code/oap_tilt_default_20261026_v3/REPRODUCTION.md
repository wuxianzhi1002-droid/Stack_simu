# TASK_OAP_TILT_DE60_20261026_01 — 独立反演验证 v3

## 目的和唯一改变

复核 v2 的两个 M0 搜索是否仅因 40 代上限而退出。对同一份 GH5 五ROI观测、同一 M0、同一边界、同一损失/差分设置和同一 seed，以新的确定性初始群体从头运行；只把 SciPy differential_evolution 的 `maxiter` 从 40 改为 60。不是从 v2 第40代状态续算，也不使用 v2 候选/恢复参数作初值。

## 文件与输入

- 代码包：`work/02_analysis_code/oap_tilt_default_20261026_v3/`（由 v2 完整复制；关键改动仅 `code/run_inverse_strategy.py` 和 `code/run_inverse_pair.py`；全文件哈希见 `package_manifest.json`、`package.sha256`）。
- 结果：`work/04_results_and_datasets/oap_tilt_default_20261026_v3/run_20261026_01/`。
- 复用 GH5 观测 SHA256 `13a7e3aba3f78ff6e6f28b4d01601a74778930ab5d2081698289a4c7598c55e0`；known-only 配置 SHA256 `1722b48397f22a5941a6f73de3a018a6c444ee4c08ec7c5b943b2dfba33136c8`；输入清单在本次 run 中更新了绝对路径，其他来源身份和哈希保持不变。
- 生成值隔离；优化器不读取生成参数、raw sample/Gram 或 v2 恢复结果。

## 固定搜索设置

两个 seed：2026102601、2026102602；每 seed 新建 bounds-uniform 56×7 初始群体；`S_both`，deferred/vectorized，`tol=1e-8`，`atol=0`，无 polish；只改 `maxiter=60`。局部候选、去重、最多12候选及严格局部拟合的设置沿用 v2。每 seed 顺序执行，不并行。

## 云端环境和运行边界

云根目录 `/mnt/stack_simu_data/STACK_simu/oap_tilt_default_20261026_v3/`；输入位于 `runs/run_20261026_01/output/`；输出和每 seed 日志位于 `runs/run_20261026_01/output/inverse/`、`block_01/`。只使用 `GPU-cloud4090` 单张 RTX4090；沿用已冻结环境 `/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/environment/`，不安装升级依赖。单块软预算3300秒，硬限3500秒；脚本有 GPU 锁、身份/盘/GPU检查，超时保留现场，不自动重跑。

## 本地 PowerShell 复现/核查

从仓库根目录：

```powershell
scp -F C:\Users\wuxianzhi\paratera_config -r work/02_analysis_code/oap_tilt_default_20261026_v3 GPU-cloud4090:/mnt/stack_simu_data/STACK_simu/
ssh -F C:\Users\wuxianzhi\paratera_config GPU-cloud4090 "cd /mnt/stack_simu_data/STACK_simu/oap_tilt_default_20261026_v3 && sha256sum -c package.sha256"
scp -F C:\Users\wuxianzhi\paratera_config -r work/04_results_and_datasets/oap_tilt_default_20261026_v3/run_20261026_01/output/observations_GH5.npz work/04_results_and_datasets/oap_tilt_default_20261026_v3/run_20261026_01/output/known_GH5.json work/04_results_and_datasets/oap_tilt_default_20261026_v3/run_20261026_01/output/task_input_manifest.json GPU-cloud4090:/mnt/stack_simu_data/STACK_simu/oap_tilt_default_20261026_v3/runs/run_20261026_01/output/
ssh -F C:\Users\wuxianzhi\paratera_config GPU-cloud4090 "mkdir -p /mnt/stack_simu_data/STACK_simu/oap_tilt_default_20261026_v3/runs/run_20261026_01/block_01"
ssh -F C:\Users\wuxianzhi\paratera_config GPU-cloud4090 "bash /mnt/stack_simu_data/STACK_simu/oap_tilt_default_20261026_v3/code/launch_de60.sh"
```

上面启动命令只执行一个有界块；不得在存在 `launcher.started` 且无 `launcher.exit_code` 时重复启动。结果状态须核对 pair continuation、两个 summary、DE trace、候选及输出哈希。

## 收敛判定

逐 seed 报告 SciPy DE `success/message/nit`、最后收敛度、目标函数变化和局部拟合状态。`success=true` 仅表示在本 M0 与数值容差下达到 DE 停止准则；`success=false` 且 `nit=60` 表示延长至60代仍未满足，不把局部 least-squares 成功当作全局 DE 收敛。
