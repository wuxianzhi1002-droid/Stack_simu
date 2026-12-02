---
type: experiment
status: draft
created: 2026-10-14
updated: 2026-10-17
sources:
  - ../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/submission.json
  - ../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/design.json
  - ../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/freeze_manifest.json
tags: [multi-ROI, GPU, blind-inverse, V18, perturbation]
---

# 第三阶段：扩展盲反演与 V18 噪声验证

## 当前状态

### 2026-10-17 用户授权数据维护后的恢复约束

16:41:44独立复查确认本轮5,950个清单目标均已清理、剩余0；/vast个人配额用量降至467 MiB／1024 MiB。当前存储压力已缓解，不再沿用旧的“/vast仍超额”作为现状；但没有因此自动提交第三阶段续跑，仍须履行下面的恢复/审核要求。

用户已明确授权清理V18及以前历史数据、确认失败结果和网页残余。1700973的整个失败结果目录（含前三配置、双seed和部分节点）先完整回收到本地 `../../work/04_results_and_datasets/storage_maintenance_20261017_161540/remote_data_backup.tar`，目标文件大小/SHA256已全部核验；实际远端清理回执在同目录 `deletion_journal.jsonl`。本地数据未删除。

**后续v3恢复不得直接假定旧远端PRIOR目录还存在。** 必须从上述归档取回同算例缓存并核对哈希、审核恢复路径/冻结版本后再续跑；需要改路径代码时建立新版本，不热改。此次仅维护存储，没有新增反演结果，也未改变原失败原因未知、无噪声恢复非实验精度和有限搜索非唯一性认证的结论。

`/data/run01/scxl838` 的300 GiB视角已通过登录节点实际写入/fsync/读回，GPU节点验证作业1707459仍待运行报告。新路径不是已迁移的生产输出路径，尚不能以登录节点测试代替GPU可达性或保留政策确认。更早的“尚未授权/尚未删除”段落仅是历史记录，以本节及维护回执为最新状态。

### 2026-10-15 存储恢复的具体候选

再次核实 /vast 与 /data 配额仍不足，无运行中作业，v3 尚未提交。历史远程文件 `/vast/scxl838/v18_combined_in_spec_50_20260907/v18_in_spec_data_20260907.tar`（253561344 字节，约 241.8 MiB）已完整备份至 `../../work/04_results_and_datasets/remote_storage_recovery_20261015/v18_in_spec_data_20260907.tar`；远近端 SHA256 均为 `91dfe77384a558b00fcdeda1d0b63b2fcf082c613d9b1988c0b4ac7403ba0523`。待用户确认仅删除该远程归档副本；未删除任何文件，不动解包数据、当前结果、代码或冻结依赖。释放后仍须按块核查空间，不能据此断言全部噪声批次容量充足。

### 2026-10-14 14:15失败与存储阻塞

1700973于北京时间14:15:01 FAILED、退出码1:0，墙钟18分21秒。最后持久化进度是LHS_04第61／643节点（236.5 nm）；stdout尾部停在第40节点（223.375 nm），stderr仅CUDA模块加载提示，没有完整Python异常栈。前三配置及双seed产物已经存在，尚未作为完整28组验证结果交付。

Slurm未记录TIMEOUT／OUT_OF_MEMORY；batch峰值主机RSS约3.8GB、分配内存约94.5GB，不支持“主机内存超限”的判断。确切原退出原因仍需进一步证据，不能把无异常栈直接认定为CUDA错误。

续跑版本已在独立`multi_roi_stage3_expanded_20261014_v3`准备：一组一个新的CUDA进程、逐节点显存诊断、最多1小时短作业、已完成数据复核及部分节点缓存复制恢复；物理／七参数反演／正式噪声内核哈希与v2一致。但**尚未提交**：远程mkdir明确失败`Disk quota exceeded`。`quota -s`核实/vast个人硬配额1024MB、已用约1027MB；/data文件系统显示1GB且仅剩约3.2MB。不能通过降低模型精度解决存储不足。

原目录和全部日志保留，正在只读回收本地。需要增加存储配额／指定有足够容量的挂载路径，或由用户明确授权清理可再生缓存；未自行删除原始数据、结果或冻结依赖。存储阻塞未解除前，不重复提交、不宣称续跑已经开始。

2026-10-14 **13:56:40（北京时间）**：Slurm1700973由PENDING转为RUNNING，节点wqd10nbl09g4，实际设备为NVIDIA GeForce RTX5090；设备门槛通过（与原资格运行时一致，复用存档设备资格）。13:58核对progress为`qualifying_callbacks`，正在执行新七参数CPU/GPU回调资格，尚无资格结果或新参数恢复结果。设备放行不等于新回调资格／当前配置收敛认证通过。

2026-10-14修正版远程作业 **1700973 已实际提交**，不是仅有计划。远程导入和冻结文件哈希核对通过，数值结果尚未产生；排队／运行状态以Slurm和输出progress.json为准。提交允许 `gpu_5090,gpu_4090` 两个分区，仍仅申请一张GPU与6个CPU核，设备迁移和新七参数回调门槛通过才开始生产。

初版1700962在PENDING状态取消，并确认CANCELLED后才提交1700973。两版目录与提交记录保留；不修改运行中的科学代码。

此前承诺的批次未在2026-10-13执行，因此原“次日早上结果”的交付承诺未兑现；本次重新建立批次并提交，不把历史六点结果冒充新结果。

## 无扰动首批

20组固定设计seed20261014的Latin hypercube＋8组挑战点，28组各用搜索seed2026101401、2026101402独立盲反演，共56次。挑战点包括零倾角、原interior_A／B、上下边界附近、同向／反向大倾角和精确边界。

| 参数 | 范围 |
|---|---|
| 原点L₀ | 95–105 μm |
| βx、βy | 各−0.05°至+0.05° |
| HSQ | 20–40 nm |
| PSS | 1–20 nm |
| SOC、TiO₂ | 各30–50 nm |

生成：归一化完整二维倾斜腔＋空间返回／pupil＋五ROI积分＋原严格ILS。连续200–600 nm，0.02 nm输出，每ROI20001点，五ROI十字中心距500 μm、ROI直径200 μm、光斑直径1 mm。基础N512/W1.6 mm、pupil128×512、ROI24×96、谱节点0.625 nm。保留旧模型定义，不用新增拟合复杂度掩盖独立信息不足。

反演：七参数TMM＋局部楔形圆盘ROI平均，56候选、40代批量DE＋最多12局部起点，每起点最多100 nfev，严格ILS、GPU残差及中心差分Jacobian。仅扩大要求的β搜索bounds，其余优化设置、尺度和物理差分步长不变；有限搜索不是全局唯一性认证。

独立反演进程仅接收观测NPZ、去除全部七个待估参数的已知仪器设置、独立搜索seed。无生成配置／真值输入，也不读取前一组恢复结果作为起点。中断后可跳过已经完整完成的同算例输出，但不能用该结果初始化其他反演。

## 数值检查和逐配置输出

- GPU迁移检查和七参数CPU/GPU光谱、目标、Jacobian、标量TMM闭合在计算节点执行；资格失败不得冒称生产通过。
- 每组在200、251.553117647、400、600 nm检查N512→1024、pupil128×512→256×1024、ROI24×96→48×192，门槛仍2e-5。失败明确标探索结果；不通过改变门槛来通过验证。
- generation.json／observations.npz／数值检查／生成耗时；两seed的恢复值、单位明确的七参数误差、全谱RMSE／最大残差、整段预测／残差NPZ、优化器状态／触边／竞争候选／耗时／失败阶段；另输出两seed差异。
- 执行异常最多保留三个独立尝试目录，不读取失败拟合的参数作为下一次初值。单配置失败保存证据后继续其他配置，不抹去失败。

## V18 噪声扩展

在无扰动首批之后执行。四等级typical／in_spec／spec_limit／out_of_spec_stress × 十类型angle／source_center_drift／source_power／axis_offset／axis_scale／thermal_drift／absolute_accuracy／material／detector／combined，共40配置，各两搜索seed。原Gaussianσ=1e-4／1e-3、三种旧波长压力测试、ROI位置／尺度误差和旧组合场景另行保留，共7配置、14次反演；不得与V18等级合并统计。

等级上限和幅值抽样区间复用[[../03_Methods/Simulation/V10_V17_Noise_Level_Definitions_20260907|V18等级定义]]及冻结formal_noise_v10.py。材料n／k直接改变生成场的膜层光学常数；源中心／功率改变样品源谱，不改变报告轴；波长误差在隐藏像素中心注入，report−true符号不变，样品／参考共同波长映射；探测器使用原光电子→Poisson／读出／暗电流／PRNU／非线性／16位量化／饱和／独立暗场扣除计数流程，非简单Gaussian替代。

当前真实入射角固定0.1°，angle／combined反演采用独立测量角误差σ=0.01°；它不是β，也不使用旧angle_max_deg代替σ。五ROI共享源／波长扰动，每ROI独立探测器计数，ROI内样品／参考／暗场共用PRNU。此相关结构为明确仿真假设，非实际仪器统计。

原V18生成器会拒绝非stress情况下总轴误差超过0.05 nm的realization；spec_limit组合可能触发。修正版保留拒绝记录并沿同一seed的随机流补抽，最多32次，不裁剪误差或放宽规格。接受分布因此是**条件于原规格验收的抽样**，需与未条件化幅值区间区别；不是真实残差ensemble。每类型／等级当前只有一个噪声实现，两搜索seed不等于两个噪声实现，不能由此声称统计覆盖或实验精度。

扰动接收在真实内部网格0.002→0.001→0.0005→0.00025 nm检查，差异≤1e-6才放行；不直接移动0.02 nm输出谱模拟波长误差。

## 执行证据与结果位置

- [提交记录](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/submission.json)
- [28组设计配置](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/design.json)
- [冻结清单](../../work/02_analysis_code/multi_roi_stage3_expanded_20261014_v2/freeze_manifest.json)
- 远程：`/vast/scxl838/multi_roi_gpu_20261010_v01/work/04_results_and_datasets/multi_roi_stage3_expanded_1700973/`
- 本地回收：`../../work/04_results_and_datasets/multi_roi_stage3_expanded_1700973/`
- [历史六设计点已完成结果](MultiROI_Stage3_Results_20261012.md)：保留原始结果，不与新28配置／更大β范围混淆。

## 主要结果

待计算；尚无新的参数恢复、误差或耗时结论。不能把提交成功、导入／抽样检查通过当作数值认证。
