# OAP 入射场数值不确定性传递 — 复现说明

## 当前版本和范围

- 本地代码版本：`work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v1/`
- 本地结果目录：`work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v1/`
- 对照基线 F0：`oap_corrected_fullband_inverse_20261021_v1`，1.6 mm、512×512、GH5，200–600 nm、0.02 nm、五 ROI。
- M0：冻结七参数 TMM + 局部楔角 + 均匀圆形 ROI 近似反演；保留相同参数边界、残差、损失、DE 40 代、56 个体、局部 `max_nfev=100`、停止规则。
- 阶段 B 先做有限源积分阶数 GH5→GH7。窗口和网格不变；不把 3.2 mm/1024² 的三个锚点插值成全谱。
- 阶段 C 使用固定旧独立参考校准；F0/GH5 与 GH7 各两个新搜索种子 `2026102501`、`2026102502`。真值、原始 Gram、旧拟合不进入反演。
- 本比较是数值设置敏感性，不是实测光源统计误差、实验置信区间、全局唯一性证明或实验精度认证。

## 冻结来源

独立版本从 `work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/` 原样复制代码、`frozen/`、`frozen_snapshot/`、`frozen_forward_manifest/` 和仪器输入。其原始 `code.sha256` 覆盖这些冻结文件；本版本另增 `code/run_gh7_fq.py`、`code/run_inverse_set.py`、`code/run_inverse_fresh_m0.py` 与两个入口脚本。入口和新增 Python 文件的本版哈希在 `task_code.sha256`。

FQ 使用已有云端原生场目录和 `inputs_initial_01.json`：

`/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1/data/`

它列出 93 个字段文件及各自哈希。新版本只写到独立远端目录；对原 F0 的 GH3/GH5 与三个 GH7 锚点缓存建立只读目录符号链接，并逐项校验缓存身份和数组哈希。不会覆盖旧代码、旧缓存或旧全谱。

## 云端环境与限制

- SSH：`ssh -F C:\Users\wuxianzhi\paratera_config GPU-cloud4090`
- GPU：启动前校验当前注册 RTX 4090 UUID；同一时刻只允许一个 GPU 进程。
- 远端环境：`/mnt/stack_simu_data/STACK_simu/commercial_optical_train_cloud_20261020_v5/.venv_gpu_v2/`，Python 3.10；CuPy/cuFINUFFT 与完整环境哈希以远端校验文件和回收回执为准。
- 持久盘：启动前核验 UUID `f6a39a1f-2c71-43c1-af42-23c865183f5d`。入口使用共享 `flock` 锁、源码/环境哈希检查和 3500 秒硬限；Python 每块软预算 3300 秒，节点完成后才续跑。
- 禁止 Slurm、并行重复、清理旧目录或更改原运行中代码。若额度/硬限中断，保留日志和节点缓存，确认进程退出后用不同 run ID 从同一版本续跑。

## 执行命令

代码目录同步完成并核对新增文件哈希后，单独运行：

```bash
bash code/launch_fq.sh gh7_fq_01
```

只有 `output/continuation.json` 显示 GH7 仍有缺失节点、前一个进程已退出且共享 GPU 锁空闲时，才以新 run ID（如 `gh7_fq_02`）继续。全谱完成后，才运行两观测×双 seed 的 M0：

```bash
bash code/launch_inverse.sh m0_fq_01
```

反演入口先复核已完成的相同 observation hash/seed，完成项跳过，未完成的旧目录保留，并用新目录续跑。

## 结果验证

1. FQ：93 个 GH7 原生节点（包含 85 个全谱节点和 8 个独立 holdout）完整；每个 `complete.json` 记录输入和结果 SHA256。仅载入原 GH3/GH5 相同身份缓存，其他节点用 GH7 独立计算。
2. FQ 全谱：五 ROI、200–600 nm、20001 点；保存样品/参考原始功率、仪器处理功率、全谱与节点 Gram。沿用 `fullband_report.json` 的 holdout、有限性和 detector closure 检查；未通过项按原门槛记录，不降低门槛。
3. 反演：四次运行分别保存新 seed、bounds、观测 SHA、初始总体、DE/local 候选、进度、残差谱、汇总和完整日志。
4. 结果封存后再读取生成配置中的名义样品参数评分。先封存候选/全谱哈希，不向 GPU 或反演输入真值。
5. FW 全谱与 FG 高采样对照尚需满足原生数据资格；没有同波段/同像素间距的独立原生输入时不得用插值或补零替代。

## 已核验 / 未核验

2026-10-25 本轮已只读确认云端基线进程已退出、单卡空闲、持久盘 UUID 一致，基线代码和 v2 环境 hash 校验通过。新增脚本正在做语法和路径核验；此状态不代表 GH7 计算或阶段 C 已运行。
