# 0.01° 样品楔角五路全谱任务状态

## 2026-11-29 本地准备完成，等待用户确认新 GPU

- 用户已确认合楔角 0.01°，延用上一轮方向，βx=0.008°、βy=0.006°；固定入射波场、腔长 100 µm、四膜厚 30/10/40/40 nm、五路光学布局与 OPD 沿用。
- 完成隔离配置、分阶段启动器、先导数据核对脚本与输入/上传清单。现有 93 个入射场和配置的原哈希已复核。新批次将以 93×25×2 个偏振贡献、每贡献 13 路重算，旧样品模式或谱未被列为输入。
- 代码与执行说明见 `work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/REPRODUCE.md`。准备包为 `work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/preflight_01/`，清单 230 项、1,532,451,794 字节。首次本地核验仅为准备级 L1。未生成大归档、未连接或提交新 GPU、未启动物理仿真。
- 下一步等待用户给出可用的新实例信息；做身份、设备、环境、持久盘及作业只读核验，再按清单同步，先导核实新楔角的 P0 空间和角谱截断、扫描误差及耗时。生产及全带 FFT、守护端点、留出和回收审核均待执行。之前历史 OAP/GH 未收敛保留。旧样品/反演报告保持原案。


## 2026-11-29 新 GPU 身份和输入已核验

- 用户确认新 GPU 就绪并授权按 GPU 技能执行。使用用户当前 GPU-cloud4090 配置，严格 SSH 主机密钥验证通过。主机 jerry-gpu，单 RTX 4090 UUID GPU-f3ebf86e-7a2a-35a4-52a2-f0539bd3f00f，驱动 550.142，约 24 GiB。启动前无计算进程和 tmux 作业。
- 持久盘 /mnt/gpu-data，UUID ee60c01f-1b47-4dad-9b98-a05051dd40db，已由用户挂载并建立 /mnt/gpu-data/stack_simu，核验时约 19 GiB 可用。本次没有改 fstab、格式化或清理旧数据。
- 通过 deploy_payload_v1.py 向持久盘新根 /mnt/gpu-data/stack_simu/michelson_5roi_tilt001_20261129_v1 流式同步 230 项计 1,532,451,794 字节，目标 sha256sum -c 通过。在线环境 v1 的 PyPI 依赖解析失败，日志保留。改用离线 CUDA 12.4 环境，正在取固定版本 wheel 并按官方 PyPI SHA-256 核验；待环境完成后再启动先导。


## 2026-11-29 22:04 正式全谱运行中

- 新持久盘 v2 离线环境安装完毕，pip check 通过。依赖 freeze 文件 SHA-256 8d16c82e532fd1593dfa6a7d2add70e578c065477cee692453a35068bc5f632e。本地 deployment_01/ 含 freeze.txt、离线安装日志、在线失败日志、先导日志和数值检查。
- 22:01:53 起先导 m5roi_tilt001_pilot_v1，退出 0。ZoomFFT 相对 L2 差 2.37275e-14，cuFINUFFT 对直接求和 2.29349e-12。199/400/600 nm 新算例 9 模式、18 偏振通过检查点哈希和既有自适应扫描门，最大扫描误差 9.66319e-4。样品 P0 q>0.006 的最大采样能量比例 0.00361570，所存慢 OPD 点上最低调制度 0.960211，ZPD 最低 0.994345。先导小样本，不是全带资格。
- 22:03:49 启动正式会话 m5roi_tilt001_prod_v1，控制 PID 13759（恢复现场重查），入口 logs/payload_production.log/exit，账本 output/gpu_fullband_01/ledger.jsonl。现场唯一 GPU 状态 97% 利用率、约 4 GiB 显存，开始 199 nm。正式工作待监控，93 聚合、guard/hard/Filon 与回收没有完成。远端不重复提交、也不释放实例。


## 2026-11-30 完成并回收

- 正式 GPU 运行 93/93 波长、2,325 双偏振模式，4,650 检查点、每贡献 13 路，所有模式验收通过。主阶段 10,214.21 秒，完整链约 2 小时 59 分钟，01:03 UTC+8 退出 0。硬切、guard、原始样品光谱、4×/8× 和 Filon 主结果已回收。
- 14,477 文件本地与远端 SHA-256 全匹配，清单 SHA-256 7313c6bfed9fa7b6dd06e2609a81cfe74d4788643d73197507d002934d8cefb1。数据在 work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/collected_01/，同旧楔角对照在 comparison_02/，两张科学图已目检。正式报告 wiki/04_Experiments/Michelson_FTS_Tilt001_Fullband_20261130.md。
- Filon 4×/8× 五路最大差 5.265e-6，201.113 nm 的 ROI 4 留出误差 4.261e-4，未通过 2e-5。其余7点通过。历史 OAP/GH 源收敛状态保留，限定数值 L2。远端实例和数据未清理或释放。


## 2026-11-30 中心腔长解算完成

- 以当前 0.01° 算例 200–600 nm 五路主谱作单参数反演，固定双轴楔角和四膜厚。8× 有限扫描全带 99.999947010 µm，后验偏差 -0.05299 nm。裁剪 220–598 nm 对照 99.999969736 µm。使用本地已回收数据和独立 PEC 参考。
- 数值、曲线及机器结果见 wiki/04_Experiments/Michelson_FTS_Tilt001_Gap_Inversion_20261130.md 和 work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/gap_inverse_01/。限定模型局部 L2，201.113 nm 原留出失败以及候选空间模型近似仍保留。



## 2026-11-30 七参数联合解算完成

按用户澄清，用当前 0.01° 样品的五路全谱同时解腔长、双轴楔角和四层膜厚。8× 有限扫描全带腔长 99.99998016 µm，合楔角 0.01010854°，残差 RMS 0.001606。生成值只在封存后评分。完成 220–598 nm 裁剪及 4× 固定最终参数复算，限定局部 L2。报告 wiki/04_Experiments/Michelson_FTS_Tilt001_Joint_Inversion_20261130.md，可复现结果 work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_01/。


## 2026-12-01 七参数初值独立性复核完成

原版六个起点共用的 X 向倾角与仿真生成值相同。新版沿用五路全谱及原参数范围，用固定规则生成 64 组初值，封存后评分，起点各参数逐项核对。仅第 35 组到达低残差解并复现原全带七参数结果。适用范围为本仿真算例 L2，初值敏感性仍然存在。复核报告 wiki/04_Experiments/Michelson_FTS_Tilt001_Multistart_Check_20261201.md。

## 2026-12-01 差分进化和局部最小二乘复算完成

复用已保存的五路光谱及独立仪器和几何参数。56 个初值，40 代差分进化，12 组有界最小二乘。两组腔长粗扫候选找到低残差解。全带残差 0.001605996，两段参数复算一致，已完成 4×/8× 数值核对，限定当前算例 L2。产物 work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_de_03/，原报告 wiki/04_Experiments/Michelson_FTS_Tilt001_Joint_Inversion_20261130.md 已更新。通用步骤已整理为 cavity-angle-inversion skill。
