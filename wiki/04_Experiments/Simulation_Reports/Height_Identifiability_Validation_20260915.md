---
type: experiment
status: reviewed
created: 2026-09-15
updated: 2026-09-16
sources:
  - ../../../work/02_analysis_code/height_identifiability_20260915/
  - ../../../work/04_results_and_datasets/height_identifiability_20260915_inputs/
  - ../../../work/04_results_and_datasets/height_identifiability_20260915_cpu_sanity/
  - ../../../work/04_results_and_datasets/height_identifiability_20260915_numba_sanity/
  - ../../../work/04_results_and_datasets/height_identifiability_20260915_constructive/
  - ../../../work/04_results_and_datasets/height_identifiability_20260915_report/
  - ../../../work/04_results_and_datasets/height_identifiability_20260915_cpu_full/
  - ../../../work/04_results_and_datasets/height_identifiability_20260915_geometry_search/
tags:
  - identifiability
  - strict-TMM
  - absolute-height
  - wedge
  - bounded-uncertainty
---

# 三层高度可辨识性验证：结果、反例与未通过的门槛

## 状态与边界

用户明确要求实施新仿真。保留 `CURRENT_SIMULATION_TASK.md`、V10/V12/V18 源码和历史结果，新增独立脚本与输出。**本轮有限预算验证已完成**：16 次全局搜索、37064 组全局候选、三层可行参数对、70 次条件覆盖检查及结果审计。原先更大的综合批次被明确停止并替换为本报告列出的有限预算，不把它记为全部完成。

核心结论：当前 TMM＋ILS 平台值得保留作观测方式比较；但在本次允许的材料／波长／坐标误差范围内，已经能找到顶表面高度显著不同而光谱不可区分的状态。**第二层不能统一保证 ±1 nm/95%，第三层不能统一保证 ±3 nm/95%。** 第一层尚未证明全局唯一；第二、三层的名义 95% 区间覆盖率认证也未通过。

这不是 V18 combined_in_spec 精度重跑，不是标准样品校准，不使用真实 residual ensemble。主统计模型为独立 Gaussian 探测器误差，逐波长 sigma 继承 V18 detector_in_spec 10×16 帧组内方差估计，条件于该对角协方差。

## 被测量与参数口径

`Air_nm` 为固定横向坐标原点处 reference-flat 基准至顶表面的距离 $L_0$；顶表面高度的变化与 $L_0$ 变化符号相反。四层厚度保留原 bounds。$\alpha=0.1^\circ$ 仍是原 RefReflector 入射角；$\beta$ 是新增楔形局部间距斜率，两者绝不替代。

按当前层序，本轮顶表面是 **Air/HSQ 界面**。这里的绝对高度是相对指定 reference-flat、指定横向原点的高度；如果 reference-flat 在光刻机坐标系中的位置本身未知，不能自动声称获得光刻机坐标系绝对高度。本轮没有额外纳入这个机器坐标零点的不确定度。

第一层保留原 n_ref=5.8284、p 偏振、EQ-99X、原 QE、曝光比、光子权重、0.002 nm 内部网格、0.02 nm ILS 和 200–600 nm/0.02 nm 报告轴。没有静默切换为 n_ref=1.5 的低反射参考。

第二层加入有限带内的材料相对扰动（继承 in_spec 幅度）、0–2 nm HSQ/PSS 有效过渡层、offset/thermal、scale 和三个固定平滑高阶波长探针。过渡层替换相邻层各半厚度，保持总厚度不变。n/k 扰动不是任意函数，也不是已经测得的真实材料分布。

第三层是严格局部平行腔 TMM 的非相干空间强度积分，采用两半 ROI 可不等权的精确解析积分，保留所有腔内反射阶数。包含中心位置、宽度、权重不对称、随波长移动的中心、参考延迟及反射振幅误差。它不是完整有限孔径／走离／非局部多次反射的二维 Maxwell 求解。实际接收方式未明确前，不能把该条件模型当作完整实验几何。

特别地，beta 目前改变局部间距分布，并未同时追踪楔形中每条反射路径的入射角变化、横向走离及接收截断。空气折射率仍按基线固定为 1；本轮不据此判断真实光刻机环境为真空。材料 n/k 是有限带内误差探针，不是新建立的 Kramers–Kronig 一致色散模型。

### 本轮允许范围

| 参数组 | 范围／口径 | 来源类别 |
|---|---|---|
| Air／HSQ／PSS／SOC／TiO2 | 95000–105000／20–40／1–20／30–50／30–50 nm | 既有结构 bounds |
| 各膜 n、Cu n 的相对误差 | ±0.0005 | 继承 in_spec 幅度，作为硬边界探针 |
| 非零 k 的相对误差 | PSS、Cu 各 ±0.01；原 k=0 保持 0 | 同上 |
| HSQ/PSS 过渡层 | 0–2 nm，等介电常数混合，替换两侧各半厚度 | 新声明的界面压力范围 |
| 波长 offset+thermal／scale | ±0.006 nm／±10 ppm | 有界仪器误差探针 |
| 三个固定平滑残差形状 | 每个系数 ±0.006 nm；合成峰值≤0.018 nm | 确定性子类，不是真实 residual ensemble |
| 相对楔角 beta | 0.001°–0.1° | 新声明的几何压力范围 |
| ROI 中心／宽度／两半权重不对称 | ±2 μm／90–210 μm／±0.5 | 同上 |
| 色散性中心偏移 | ±0.5 μm，随波长线性变化 | 同上 |
| 参考延迟等效距离／反射振幅相对误差 | ±1 nm／±0.002 | 新声明的参考通道压力范围 |

只有结构 bounds 是本次用户明确认可的样品先验范围。新增几何与参考范围尚待真实测量确认，因此下述结论是**在这些明示范围内的可辨识性反证**，不是对实际仪器误差大小的测定。

## 可区分性定义

$$
\rho^2=\sum_{\lambda}
\left(\frac{F_a(\lambda)-F_b(\lambda)}{\sigma_{\lambda}}\right)^2
$$

本次构造性反例采用 $\rho\le 2$。

在已知两个候选、相同已知 Gaussian 协方差、等先验的理想二择一问题中，最优平均分类错误率为 $\Phi(-\rho/2)$。$\rho=2$ 时仍为 15.87%。这个判据不是“95% 相同”，也不是用单点 RMS 判断整个光谱。

找到的 $\Delta h$ 是全局最大不可区分跨度的**可验证下界**，不构成全局上界。有限搜索没有找到反例，不能宣布高度唯一。

95% 高度支持集另采用 profile likelihood 的 $\Delta\chi^2=3.84146$，并以独立探测器噪声复现实验检查真高度是否落入该集合。边界、退化与局部分支会破坏渐近近似，故要报告实际覆盖次数、无效／未收敛次数及条件性范围，而不只画局部 Fisher 椭球。

## 已通过的数值门槛

- 新平台与原完整 TMM＋ILS 最大绝对光谱差：1.3225e-12。
- 新增过渡层递推与独立特征矩阵：9.4758e-13。
- 楔形解析积分与 96 点 Gauss-Legendre 独立空间积分：1.5131e-12。
- CPU 批量编译后端与 NumPy 预测差≤1.23e-15，Jacobian 最大列相对差约 5.24e-6。
- 原 V10 SHA256：`d0c5076deef971a3cce169220e37072fa8dd61a24f6a21401707f6150474b321`。

CPU 加速仅将相同 Gaussian 卷积精确求值在插值所需的两个内部网格点，不删除 ILS，不使用粗网格。需通过数值闭合后使用。

### 资源与未通过的门槛

本地只有 CPU／集成显卡，未安装 CuPy。按照 GPU 技能的冻结模型与审计要求申请了 RTX5090、再回退 RTX4090；两项任务都一直排队，随后明确取消，实际 GPU 计算时间均为零。正式结果来自经过闭合的 CPU Numba 批量后端，不声称完成 GPU 科学验证。详见输入目录的 `gpu_operations.json`。

内部网格从 0.002 nm 加密为 0.001 nm 的单谱差异检查，structure／geometry 的 $\rho$ 分别为 0.0469／0.0553，material_axis 为 **0.8164，未通过预先声明的 $\rho<0.1$ 门槛**。这与原 0.002 nm 模型数值闭合是不同检查，不能相互抵销。因此仍保留用户规定的原网格搜索，但对最终参数对另外在 0.002／0.001／0.0005 nm 三档网格重新验证 $\rho\le 2$，不接受依赖插值伪差的反例。该检查不构成所有参数点的连续网格收敛证明。

## 已完成的独立构造性反例

详细参数、20001 点全谱残差与 whitened residual 均在 `height_identifiability_20260915_constructive/`。

| 条件 | $\Delta h$ (nm) | $\rho$ | 解释 |
|---|---:|---:|---|
| 纯波长尺度探针：±9.999 ppm，offset 与 scale 均在原规定范围 | 1.999800 | 0.186148 | 无标准样品；原材料色散和完整仪器响应仍保留，所以不是人为强行制造的完全尺度不变模型 |
| beta=0.003°，中心±2 μm | 0.209440 | <1e-8 | 同一个局部间距分布对应不同坐标原点高度 |
| beta=0.01°，中心±2 μm | 0.698132 | <1e-8 | 同上 |
| beta=0.03°，中心±2 μm | 2.094395 | 0 | 同上 |
| beta=0.1°，中心±2 μm | 6.981324 | <1e-8 | 同上 |
| 参考延迟等效±1 nm | 2.000000 | 0 | 仪器参考延迟与几何传播延迟同列 |
| beta=0.1°，中心±2 μm，参考延迟等效±1 nm | 8.981324 | <1e-8 | 两个退化方向同时存在 |

上述几何范围是明示的设计压力范围，不是实际仪器测量值。对于完全相同的两套观测，任何单一高度点估计至少在其中一套情形下误差不小于 $\Delta h/2$，不能将 $\Delta h$ 直接混称为单次测量标准差或 MAE。

### 加强后的非线性／组合反例

材料／界面／波长同时变化的双端非线性搜索达到 80 次迭代预算而未收敛。保留完整轨迹，随后对一个接近可行的轨迹参数对向中点收缩 1%，**直接重新计算**获得 $\Delta h=2.337089285\ \mathrm{nm}$，三档网格 $\rho=1.99458／1.88286／1.87179$。该结果是可行参数对下界，不是把未收敛的最优化结果当成最坏上界。

将该材料参数对与 beta=0.1°、中心位置±2 μm、参考延迟±1 nm 的精确坐标退化叠加，得到 **$\Delta h=11.318413382\ \mathrm{nm}$**。对于 ROI 宽度 200 μm，三档网格 $\rho=1.16065／1.16339／1.16344$，均通过。空间积分后的光谱距离是重新计算的，并非假定积分必然减小距离。

这两个高度差都远小于 400 nm 处一个完整传播条纹级次对应的约 200 nm；属于同级次内退化，不能归因于找错整条纹。

辅助几何双端 SLSQP 搜索长时间只产生不满足光谱门槛的远距离候选，已按预算停止，保留日志；没有把这些无效候选纳入最坏高度差。其后独立完成了几何层全 bounds 的非线性搜索与条件覆盖检查。

## 已验证的三层最坏高度差下界

这里“最坏”指目前找到的最大可行参数对，不是严格求得全局最大值。三层均保存全部 20001 点原始残差，而非只报告图上某一段或重新去除偏置后的残差。

| 层级 | 最大已验证 $\Delta h$ (nm) | 原网格 $\rho$ | 三档网格最大 $\rho$ | 400 nm 处是否跨整条纹 |
|---|---:|---:|---:|---|
| 仅结构 | 0.0460033 | 1.994108 | 1.994190 | 否 |
| 材料／界面／波长 | 2.3370893 | 1.994578 | 1.994578 | 否 |
| 再加几何／权重／参考 | 11.3184134 | 1.160648 | 1.163444 | 否 |

“否”采用显式的 400 nm 传播相位诊断；宽带问题不存在一个适用于所有波长、所有反射项的唯一整数级次标签。

### 对应结构参数对

单位均为 nm；表中保留的位数只用于辨认结果，完整双精度数值及全部 nuisance 参数以结果 JSON／CSV 为准。

| 参数 | 第一层 A / B | 第二层 A / B | 第三层 A / B |
|---|---|---|---|
| Air | 99905.497361 / 99905.543364 | 99998.954625 / 100001.291714 | 99994.463963 / 100005.782376 |
| HSQ | 30.127944 / 30.168462 | 31.652819 / 32.007417 | 31.652819 / 32.007417 |
| PSS | 1.095870 / 1.000240 | 11.861920 / 11.496668 | 11.861920 / 11.496668 |
| SOC | 30.000105 / 30.041876 | 41.804103 / 41.877957 | 41.804103 / 41.877957 |
| TiO2 | 30.010381 / 30.000026 | 35.382983 / 35.368445 | 35.382983 / 35.368445 |

第二层的关键波长参数为 offset A/B = +0.00444338/−0.00431247 nm、scale = +9.9/−9.9 ppm，材料与界面参数也同时变化。第三层继承同一材料／波长对，另取 beta A/B=0.1°/0.1°、ROI 中心=+2/−2 μm、宽度均为 200 μm、参考延迟=+1/−1 nm。

完整参数表：[worst_pair_parameters.csv](../../../work/04_results_and_datasets/height_identifiability_20260915_report/worst_pair_parameters.csv)。每个最终 JSON 都附有原始全谱文件路径：[largest_verified_witnesses.json](../../../work/04_results_and_datasets/height_identifiability_20260915_report/largest_verified_witnesses.json)。

直接查看全部波长残差：[第一层 CSV](../../../work/04_results_and_datasets/height_identifiability_20260915_structure_guarded/structure_trace_37_UNACCEPTED_grid_guarded_full_residual.csv)、[第二层 CSV](../../../work/04_results_and_datasets/height_identifiability_20260915_material_guarded/material_axis_trace_79_UNACCEPTED_grid_guarded_full_residual.csv)、[第三层 CSV](../../../work/04_results_and_datasets/height_identifiability_20260915_composite_guarded/combined_beta0.1_width200_grid_guarded_full_residual.csv)。前两者文件名继承了未通过的原始候选名称；后缀 `grid_guarded` 对应收缩后已通过三档网格验证的实际交付参数对，状态以 `guarded_witnesses.json` 为准。

## 物理解释：不是优化器排名

### 1. 相同空间观测不等于相同原点高度

本轮几何表达式包含

$$
L_{\mathrm{eff}}(x,\lambda)
= L_0+r_{\mathrm{ref}}
+1000\,[x_c+x_{\mathrm{chrom}}(\lambda)+x]\tan\beta
$$

固定 $\beta$ 时，令

$$
\Delta L_0=-\Delta r_{\mathrm{ref}}-1000\tan(\beta)\,\Delta x_c
$$

即可保持每个采样位置的有效间距不变，整个光谱也不变。由此得到的 8.981324 nm 完全同谱反例不需要材料误差、波长误差或复杂优化。它说明：测到加权区域的有效间距，并不等于知道固定坐标原点的顶表面高度。

### 2. 同一条纹级次内也会丢失绝对光程标尺

波长尺度与所有光学厚度近似同步缩放，能保持主要传播相位。保留原材料色散、source/QE 和 ILS 后，该对称性不再严格成立，但实际纯尺度参数对仍只有 $\rho\approx0.15\text{--}0.19$，却对应约 2 nm 高度差。因此失败不必表现为选错整条纹；显著降低 spectral RMSE 也不能补出缺少的独立标尺。

### 3. SVD 只负责指出方向

第一层最弱方向主要混合 PSS、HSQ、SOC 厚度；第二层最小奇异值主要对应 PSS n/k 与界面过渡层，并不自动等同于 Air 的最弱方向。第三层出现 Air–参考延迟、Air–ROI 中心等弱方向。有限差分误差会把真实坐标不变性抬成很小但非零的奇异值，因此不能用“矩阵数值满秩”宣布高度唯一。实际判断以完整非线性参数对为准。

### 4. 能排除哪些精度承诺

若两个允许状态的高度相差大于 $2\delta$，而最优二择一平均错误率大于 5%，就不存在在两个状态上都以至少 95% 概率保证高度误差 $\le\delta$ 的点估计器。否则按估计高度选最近状态就会产生一个错误率≤5%的分类器，与该统计下界矛盾。

据此，在本轮允许范围及共同 Gaussian 探测器协方差下：

- 第二层参数对排除了对整个允许族统一保证 **±1 nm、95%** 的能力；并不意味着 MAE=2.337 nm。
- 第三层参数对甚至排除了对整个允许族统一保证 **±3 nm、95%** 的能力；并不意味着 MAE=11.318 nm。
- 第一层没有发现超过这些门槛的反例，但有限搜索不能反向证明一定可达。

三档网格下这些结论均不改变。以上是本次仿真参数对导出的统计／物理推论，不是外部文献结论，也不是已验证的实验精度。

## 全范围搜索如何实施、覆盖到了哪里

1. 保留原结构 bounds，使用 fresh Latin-hypercube 初始化、population-batched / deferred DE，40 代；全局目标与局部目标都使用完整 strict TMM、source/QE、原网格和 ILS。
2. 每次全局搜索保留 4 个具有不同 Air 起点的候选，使用有界非线性 least-squares 精化，单候选最多 160 次函数评估。对 Gaussian 似然诊断采用白化二次残差；这不是把 V18 生产损失函数悄悄改成新的正式基线。
3. 第一层采用 4 个 LHS 结构锚点；对锚点 00 另将 95–105 μm 分成 10 个 1 μm 的初始化子区间。注意：局部精化仍允许回到完整原 bounds，因此这些结果不是每个子区间经过认证的最小值。
4. 第二、三层各采用锚点 00 进行全 active bounds 搜索，分别包含 18／25 个参数。另实施双端参数对优化、直接尺度反例、坐标等价反例及组合验证。
5. 4+10+1+1=16 次全局搜索，总计 **37064 组全局候选**；局部/Jacobian、端点和网格复核计算不包含在该计数内。每层初始化都覆盖整个 Air 区间，但这不意味着穷尽整个高维参数空间。

没有找到可接受的跨级次反例。作为对照，第二、三层有局部拟合落到距锚点约 231.604／201.912 nm 的另一传播级次附近，但 q 分别为 2.9230e7／2.2145e7，远超可行门槛 4。它们不能作为“高度模糊”的有效反例。

第二、三层各有部分局部搜索达到评估预算后才得到很小的光谱残差；**残差足够小能验证该参数点可行，但不能证明最优化已经收敛，更不能证明全局最坏值**。

完整记录：[global_basin_candidates.csv](../../../work/04_results_and_datasets/height_identifiability_20260915_report/global_basin_candidates.csv)、[height_domain_coverage.csv](../../../work/04_results_and_datasets/height_identifiability_20260915_report/height_domain_coverage.csv)。后者是按保存种子重建的实际首代 LHS 高度分箱计数，明确区分“访问过该高度区间”和“排除了区间内所有其他解”。

## 高度区间与覆盖检查

### 统计口径

固定一个设计锚点，按同一探测器 sigma 产生独立 Gaussian 噪声；每层复用相同噪声序列前缀。初始解来自前述独立全范围搜索到的无噪声光谱分支，**不是每次噪声 realization 都重新盲搜全部 bounds**。因此这是条件局部 profile 支持集检查。

判定真高度是否满足

$$
q_{\mathrm{profile}}(h_{\mathrm{true}})-q_{\min}\le 3.8414588
$$

必须同时检查优化器终止状态；若固定真高度拟合反而显著优于不限制高度的拟合，说明找到的 q_min 不可靠，该次无效，不因把负 LR 截断为 0 而算成功。

几何层在评估真高度时先使用已证明的精确坐标变换：若可通过 bounds 内的 ROI 中心与参考延迟变化把拟合 Air 移到真高度且保持全谱相同，则直接验证同谱成员关系；否则才进行固定高度拟合。该操作只用于覆盖评估，不把真高度提供给不受限反演，不增加观测信息。

### 实际结果

| 层级 | 已执行噪声次数 | 通过本轮有效性检查 | 有效结果中覆盖真高度 | 无效结果 | 能否认证 95% 覆盖 |
|---|---:|---:|---:|---:|---|
| 仅结构 | 50 | 50 | 50 | 0 | 尚不能认证；样本量有限、且仅为已找到分支 |
| 材料／界面／波长 | 10 | 4 | 4 | 6 | 不能；5 次 LR 不一致、1 次不受限拟合未正常终止 |
| 几何／权重／参考 | 10 | 8 | 8 | 2 | 不能；2 次不受限拟合未正常终止，另有精确退化与非正则性 |

第一层 50/50 的 Wilson 95% 区间约为 **[92.87%,100%]**，不是“覆盖率已证明为 100%”。第二层不能用 4/4 代替 10 次检验：只知道 4 次通过、6 次未知；第三层同理。对筛选后的有效子集计算的 Wilson 数字不代表整体覆盖率，不能忽略失效选择带来的偏差。

各层真结构锚点均为 Air=99905.36281364 nm、HSQ=28.41233220 nm、PSS=2.08191658 nm、SOC=32.01023052 nm、TiO2=32.88937527 nm。第二、三层界面宽度为 0.8 nm；第三层 beta=0.003°、ROI 宽度 100 μm。因此这些覆盖检查不是最坏 beta=0.1° 处的全参数族认证。

### 代表性高度范围：不能把端点自动连成可信区间

- **第一层 realization 0**：非线性 profile 两端均正常终止，找到 Air 范围 **[99905.35428747, 99905.43481951] nm**，包含真值 99905.36281364 nm。仍是局部连接分支，不是全部离散分支的全局 CI。
- **第二层 realization 0**：两端优化均到达预算而未收敛，原端点 Δχ²分别为 3.858855／3.841675，超过门槛；不得当作可靠边界。向已拟合状态收缩并重新计算后，找到两个可行高度点 **99904.45410119、99906.82929177 nm**。但两组参数的 21 点直线插值中有 **3 点超门槛**，最大 $\Delta\chi^2=4.17304$。因此本轮**没有认证这两点之间的整个高度区间**；也不能由直线路径失败反推不存在弯曲的可行路径。
- **第三层 realization 0**：在同一已拟合光谱上，可严格保持同谱的 Air 集合至少包含 **[99904.62248162,99906.82846619] nm**。这是真正的同谱等价高度段，**不是完整的 95% profile 区间**。该次拟合点 Air 比真值高 1.38027 nm，但改变 ROI／参考参数即可在同一光谱上移动到真高度，说明单个拟合 Air 不能代表已经测得唯一高度。

另外，固定 beta=0.1° 的独立无噪声等价曲线，在 **[99991.01867590,100000.00000000] nm** 上检查了 51 个点，最大 $\rho=1.12\times 10^{-9}$。由表达式中的精确仿射不变性可知，整个连续曲线同谱，不仅是这 51 个点。如果一个区间方法在这两个端点各保证 95% 覆盖，因两端观测分布相同，它至少有 90% 的概率必须同时覆盖两端；所以不能一直输出比 8.981324 nm 更窄的高度区间。

数据：[coverage_table.csv](../../../work/04_results_and_datasets/height_identifiability_20260915_report/coverage_table.csv)、[coverage_cases.json](../../../work/04_results_and_datasets/height_identifiability_20260915_report/coverage_cases.json)、[连续同谱曲线](../../../work/04_results_and_datasets/height_identifiability_20260915_gauge_curve/continuous_gauge_proof.json)、[第二层端点复核](../../../work/04_results_and_datasets/height_identifiability_20260915_interval_material_guarded/candidate_support_segment.json)。

## 执行、验证与可复现入口

- 新代码目录：`work/02_analysis_code/height_identifiability_20260915/`；`model.py` / `cpu_kernels.py` 是共同 forward，`run.py` 是完整诊断入口，`stage_search.py` 和覆盖脚本用于本次有限预算分段执行。
- 输入与明示 bounds：[design_manifest.json](../../../work/04_results_and_datasets/height_identifiability_20260915_inputs/design_manifest.json)。全部误差/噪声判据均可追溯，未使用绝对标准样品。
- 三层最终参数与整段光谱：[largest_verified_witnesses.json](../../../work/04_results_and_datasets/height_identifiability_20260915_report/largest_verified_witnesses.json)，每条指向同名 `_spectra.npz` 和 `_full_residual.csv`；CSV 每条严格为 20001 个波长点。
- 审计：[campaign_manifest.json](../../../work/04_results_and_datasets/height_identifiability_20260915_report/campaign_manifest.json)、[final_audit.json](../../../work/04_results_and_datasets/height_identifiability_20260915_report/final_audit.json)。4 个受保护原模型/噪声源文件哈希、3 个执行中冻结的新核心文件哈希全部一致；最终参数 active bounds、全谱有限性、残差恒等式和 CSV 行数通过。
- 本轮是 **within-model 可辨识性诊断**，没有新生成 StackRT 真值，也没有替代 V18 combined_in_spec 生产基线。加速只改变执行方法，不删除 ILS；未实际执行 GPU 计算。
- 19 个新 Python 文件通过语法检查，7 张交付图像已逐张检查；交付时没有本任务遗留的本地仿真进程。脚本语法通过不替代上述科学有效性门槛。
- 原大批次和无效的几何双端辅助搜索停止记录分别保存在 `cpu_full/campaign_stop_audit.json`、`joint_pairs/auxiliary_stop_audit.json`。所有历史结果和失败记录保留，没有删除文件。

图像：[三层差异](../../../work/04_results_and_datasets/height_identifiability_20260915_report/height_separation_summary.png)、[第一层全谱残差](../../../work/04_results_and_datasets/height_identifiability_20260915_report/structure_worst_pair.png)、[第二层全谱残差](../../../work/04_results_and_datasets/height_identifiability_20260915_report/material_axis_worst_pair.png)、[第三层全谱残差](../../../work/04_results_and_datasets/height_identifiability_20260915_report/geometry_worst_pair.png)、[覆盖检查](../../../work/04_results_and_datasets/height_identifiability_20260915_report/profile_coverage.png)、[同谱高度集合](../../../work/04_results_and_datasets/height_identifiability_20260915_report/geometry_same_spectrum_height_sets.png)。

## 下一步应验证什么，而不是继续优化什么

1. 先锁定被测量：哪个机器坐标系、哪个横向点、reference-flat 的哪个零点；不能用光斑加权有效间距替代这个定义。
2. 新增观测或独立约束时，首先检查能否排除这里已经保存的波长尺度对、坐标/参考等价对及 11.318 nm 组合对。独立信息不一定要求绝对标准薄膜样品，也可以来自波长刻度、空间位置和参考零点的独立约束；但必须把其自身不确定度带入比较。
3. 参数对被排除后，再做全 bounds 非线性搜索及可靠 profile 支持集覆盖检查。这里的第一层全局唯一性、以及 nuisance 层的 95% 区间认证仍是未完成的科学命题，不应由 Fisher 条件数、局部拟合 RMSE 或有效子集的“100%覆盖”替代。

本次没有重启 FFT/MUSIC/峰值提取、大角度扫描、高阶多项式补偿或假定 Gaussian/PCA 波长 residual ensemble，也没有增加标准样品这一实验中不可获得的前提。
