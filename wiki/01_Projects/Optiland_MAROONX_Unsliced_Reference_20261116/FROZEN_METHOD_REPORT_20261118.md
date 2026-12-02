---
type: project-report
status: frozen
created: 2026-11-18
updated: 2026-11-18
task_id: TASK_OPTILAND_MAROONX_UNSLICED_20261116_01
tags: [echelle, optiland, multifiber, frozen]
---

# 五光纤阶梯光栅光谱仪：本轮方法冻结报告

**归档结论：五纤双臂参考光路已完成有限几何验证；当前冻结候选未达到全带 Δλ≤0.04 nm。此次冻结保存方法、参数、已验证结果及负结果，不将该版本归档为合格仪器。**

冻结日期：2026-11-18。按用户指令结束本轮推进；不自动恢复仿真、继续优化、补算PSF或派发下一阶段。未来新设计须另建任务与目录，并经用户明确授权。本次归档只写 wiki Markdown，没有修改 work 中的处方、代码、原始数据、结果或已有清单。

## 1. 范围与阅读入口

唯一任务：`TASK_OPTILAND_MAROONX_UNSLICED_20261116_01`。work 根为 `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/`。本报告冻结的是 MAROON-X 启发的**五根独立圆芯、不切分、双臂**参考模型及2026-11-18的布局导出。原2013论文、旧单纤/紧凑M1、三路线、Zemax和COMSOL迭代只作历史背景，不能把它们的参数或连续光谱结果混入本版。

- [本轮归档索引](index.md)
- [冻结清单与哈希复核](FREEZE_MANIFEST_20261118.md)
- [可复用建模与审查方法](../../03_Methods/Simulation/Echelle_Multifiber_Optiland_Workflow_20261118.md)
- [阶段数值总审查](CURRENT_REFERENCE_REVIEW_20261117_v1.md)
- [任务状态及阶段历史](TASK_STATE.md)

## 2. 目标与冻结模型

目标为五根光纤都得到200–600 nm完整谱带，每根入口几何接受≥40%，完整像包络净空≥2像元，10像元为软目标，参考线宽≤0.04 nm。本轮合同已经放开器件尺寸，**不沿用此前入口外形/口径≤200 mm限制**。允许较快参考相机，但要求用单源点的真实瞳足迹检查工作F数≥2。

光路顺序：

**五纤 → 理想远心入口中继/伪狭缝像 → 主抛物面准直镜 → 阶梯光栅 → 同一主镜返回 → 折转镜与实中间像 → 反射式瞳中继 → 理想薄分色面 → 蓝/红双臂 CaF₂ 棱栅 → 理想参考相机 → 各自固定CCD。**

| 部分 | 冻结参数 | 参数意义及来源 |
|---|---|---|
| 光纤源 | 5根，芯径200 μm，外径400 μm，NA=0.22，中心距0.45 mm | 独立全圆芯，不切分；全NA人口与失光记录保留 |
| 光纤阵列外形 | 约2.2×0.4 mm | 4×0.45+0.4；只表示阵列端面尺寸，不是伪狭缝像或整机外形 |
| 入口理想中继 | M=3.342262707，接受NA=0.139140217，输出f/12 | 均匀辐亮度假设下接受40%；无实际镜片处方 |
| 伪狭缝像 | 每纤圆芯直径约0.66845 mm，中心距约1.50402 mm | 原芯径/间距乘M，不能遗漏放大后像宽 |
| 主镜/瞳中继 | f=1082.514026 mm，抛物面R=2f、k=−1；离轴偏置300 mm；各口径600 mm | 真正有限反射曲面；同一主镜两次命中。名义准直束约90.21 mm，口径与束径不同 |
| 阶梯光栅 | 79线/mm，76°名义闪耀角，固定绕全局X转0.5°；500×200 mm口径 | 反射相位光栅原生传播；主级次m=41–123 |
| 折转镜 | 360×20 mm口径；声明背板30 mm | 既有有界修正后的冻结值；不是历史400×30版本 |
| 分色面 | 350 nm科学分配；500×300 mm薄参考面 | 蓝λ<350 nm反射、红λ≥350 nm透射；348–352 nm仅诊断重叠，不代表双计功率 |
| 交叉色散 | CaF₂ 60°棱栅；每面360×360 mm；固定内部参考段350 mm；q=−1 | 蓝2000线/mm、红1000线/mm；出口位置按蓝276/红474 nm各固定一次，不随科学波长重定位 |
| 参考相机 | 两臂f=275 mm；参考通光直径蓝251.118/红362.369 mm | 是有限口径理想角度成像模型，未设计真实透镜/OAP像差校正处方 |
| CCD | 15 μm像元；蓝4096×8192、红4096×6144 | 对应61.44×122.88 / 61.44×92.16 mm实体接收范围 |
| CCD姿态 | 蓝基准面；红统一δ=0.208798 mm、dz/dx=−0.005446906、dz/dy=0.000975599 | 红整臂统一倾斜约0.317°；不是按波长/光纤分别移动探测器 |

参数优先级为：冻结合同 → 已应用的B2/B3构造 → B4b的f275/有限相机口径 → B4c固定姿态 → C1b/C2实际审查。B2或B4a旧文件里的相机f=252.5866 mm不是最终焦距。完整坐标和方向应读取冻结JSON及原始数据，不从示意图量取。

关键处方来源：[合同](../../../work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/dispatch/frozen_contract_v1.json)；[上游参数](../../../work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/b2/stageB_b2_parameters_v1.json)；[折转/中继固定坐标](../../../work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/native_relay_cross_smoke_v1.json)；[双臂固定几何](../../../work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/dispatch/stage_B3_fixed_routing_candidate_v1.json)；[f275相机](../../../work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/b4b/results/B4b_fixed_camera_frame_f275_v1.json)；[最终固定CCD姿态](../../../work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/b4c/results/B4c_final_pose_v3.json)。

## 3. 本轮采用的方法

### 3.1 从源的相空间出发，而不是只画五条中心光线

全圆芯按均匀面分布、完整NA按均匀辐亮度建模。理想圆形角度接受下，接受比例为(NA接受/NA源)²；40%对应0.22√0.4=0.139140217。理想中继保持正弦不变量，放大光纤像以降低出射NA。它解释了入口通量、像宽及下游器件尺寸间的约束，不能将其当真实光纤FRD或镀膜效率测量。

拒绝的60%人口保留完整源权重与失光原因；不能删掉后把剩余重新归一为100%。零功率的芯缘/角缘控制光线用于边界检查，不加入能量线型。

### 3.2 分开解析预算、原生传播与独立审查

A阶段用源不变量、主色散、F数与CCD条带预算筛选候选；标量通过只代表必要条件。B阶段逐元件核验反射、光栅切向相位关系、CaF₂ Snell关系及有限抛物面，再接完整往返/中继/双臂光路；保留逐面位置、方向、前向传播状态及声明实体的遮挡检查。

全局坐标与每面局部坐标显式转换，位置mm、波长nm、方向为单位向量。源身份由ray_id/source_row_id、fiber_id、芯面/角向节点和权重绑定；后处理接续不能仅假设行号相同。未声明镜架/外壳不属于实体碰撞检查范围。

### 3.3 用完整有限包络判断谱迹净空

从每臂/每级3、5、9、17个嵌套波长逐步加密。比较同级不同纤、相邻级及非相邻级；使用全部有效科学样本与零权边界控制，相邻波长局部凸片的并集，而不是把整条弯曲迹线一次取大凸包，也不按80%能量或CCD裁剪缩小包络。

粗波长凸片可能过保守：下界小于2像元且没有真实点对反例时，应局部加密，不能直接宣布物理重叠；有真实有效点对低于门槛时才是该样本的反例。搜索在10像元截断的类别，只能写“≥10像元”，不能报告精确最小值10。

### 3.4 用真实固定接收平面与单点瞳足迹检查相机

同一臂的焦距、参考口径、中心、坐标轴、滚转/平移及CCD倾斜统一冻结。原生棱栅出口之后使用明确标注的理想相机映射，并做独立世界直线–平面相交与局部标量交叉核对。不得用逐波长/逐纤自适应移动CCD来制造净空。

工作F数按单个源点的完整接受角束足迹计算；跨全部视场的通光跨度用来选相机口径，两者不可混用。入口几何接受、条件CCD接收、光学效率和电信号分别统计。

### 3.5 线宽必须通过独立源/角向收敛检查

单色参考线用每级17个已知波长的chief位置作PCHIP标定；在二维CCD上同时区分谱方向和光纤空间方向，得到局部δλ。15 μm方像元沿该方向的响应由两个均匀分布卷积处理；密度法与独立CDF有限bin积分互相核对，不用高斯平滑、解卷积或源芯面真值扣除宽度。

单个半高连通区报告FWHM；多个半高区只报告连通区数及半高外包跨度。输出bin细化和波长标定细化不能替代源芯面与角向采样分别至少两次加密。细节见 [参考线型定义](C2_REFERENCE_PROFILE_METHOD_v1.md)。

## 4. 已得到的结果及验证等级

| 项目 | 冻结结果 | 可以支持的结论 |
|---|---|---|
| 原生目录 | 蓝54/红31个arm-order，共85个臂–级次组合，覆盖83个不同级次；17点共1445条件，1106新增/339精确复用 | 已完成本目录，不是1445个不同级次；另11个已有波长加入包络，总1456条件 |
| C1b源人口 | 每条件15360个科学记录（接受/拒绝各7680），另8085个零权控制，总23445 | 32芯面×48接受角/48拒绝角的固定有限样本，不是全连续源 |
| 几何净空 | 蓝同级4.340867 px、蓝邻级2.890117 px、红同级2.626383 px | 全17有限包络通过2 px硬门槛，10 px目标未全面达到 |
| 波长层级变化 | 9→17点净空变化最大约0.009811 px | 适用的波长采样检查通过，不代表全带高密源/角已收敛 |
| 接收 | 每纤入口接受40%；已接受人口中几何CCD接收100%；全源CCD比例40% | 三种分母明确；不是实际端到端光学效率40%或100% |
| 单源点工作F | 蓝最坏2.105506、红2.063929；红联合加密2.063649 | 本有限样本的点源F≥2 |
| 红端局部收敛 | λ=591.891889820279 nm；芯面32→64→128→256，角48→96→192→384→768→1536，分别变化，并做联合加密 | 连续两轮线宽相对变化≤2%、质心≤0.1 px、同λ纤间净空变化≤0.2 px，限该局部波长 |
| 最终联合线宽 | 256芯面×768接受角；五纤0.05014742 / 0.05074771 / 0.05154635 / 0.05237009 / 0.05301078 nm | 均为单半高区且均>0.04 nm；构成该冻结候选全带目标的局部反例 |

C2共10个新增原生条件，加旧32/48基线形成11条件×5纤结果表；最大联合条件包含2,954,245个源记录。芯面最后两轮最大线宽变化1.4499%/0.8194%，角向最后两轮0.2293%/0.2018%。这些是局部L2证据，不是全带线宽/净空L2完成。

**等级划分：**运行/接口/导图具备适用L1；C1b有有限几何与波长层级L2；C2有单红端波长局部源角L2；没有真实仪器L3。不能通过放宽阈值、更换求解器或把细bin当分辨率来消除当前反例。

主要证据：[review/C1b_final_closure_v1.json](../../../work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C1b_final_closure_v1.json)；[review/C1b_full17_envelope_levels_v1.json](../../../work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C1b_full17_envelope_levels_v1.json)；[review/C2c_red_local_sampling_review_v1.json](../../../work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C2c_red_local_sampling_review_v1.json)；[review/C2_local_widths_and_convergence_v1.csv](../../../work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C2_local_widths_and_convergence_v1.csv)。

## 5. 已保存的图与复现入口

| 产物 | 入口 | 阅读边界 |
|---|---|---|
| 离散二维谱迹布局 | [PNG](../../../work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C1b_full17_spectral_layout_v1.png) / [SVG](../../../work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C1b_full17_spectral_layout_v1.svg) | 1456条件包络，不是连续灰度CCD或盲提取光谱 |
| 红端线宽收敛 | [PNG](../../../work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C2_red_reference_width_convergence_v1.png) / [CSV](../../../work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C2_local_widths_and_convergence_v1.csv) | 单红端波长，按五纤分别报告 |
| 标注三维总览及三视图 | [导出说明](../../../work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/layout_export_20261118_v1/REPRODUCE.md) | Optiland底层曲面绘图及已存路径；新增追迹0 |
| 三维交互布局 | [交互图源](../../../work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/interactive_layout_20261118_v1/echelle-interactive-layout.html)；[代码与说明](../../../work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/interactive_layout_20261118_v1/REPRODUCE.md) | 旋转/缩放/显隐/筛选五纤；真实坐标未拆散；不是碰撞检查器 |
| 数值执行和分析复现 | [完整阶段复现记录](../../../work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/REPRODUCE.md) | 保留各阶段实际版本、失败、控制与命令；冻结后只读查阅，非自动重跑授权 |

交互图的15项DOM/Canvas适配器逻辑检查通过；浏览器端目视检查未完成，原因见其delivery_checks.json。不能将适配器通过写为浏览器渲染已全面通过。静态布局图仅抽取6条件共150条已存代表路径，不代表完整束包络或新的全局无遮挡证据。

## 6. 尚未解决的问题

- 全带≤0.04 nm已被本候选的红端局部反例否定；当前结果不支持仪器分辨率合格。
- 缺少真实入口中继镜片、真实像差校正相机/平场镜及相应波前误差、波动衍射/Huygens/FFT PSF；不能把理想相机当作已完成的真实镜头。
- 瞳参考面是既有质心方差参考，不是已证明的全带精确消色差白瞳；没有复制MAROON-X的3倍瞳压缩和真实切瞳。
- 没有本版连续均匀谱/21线“输入→合成CCD→独立标定/平场→盲提取λ–power”的闭环；不得继承旧模型结果充数。
- 未证明真实VPH/镀膜/吸收/QE效率、非选阶梯级次和全部寄生q的全带杂散隔离、制造与装调容差、机械包络。
- 原论文≥10像元的分离口径、源端面与本版完整圆芯包络不完全等同；不能只用10像元这一数字对比架构优劣。详见 [文献与结构对照](MAROONX_STRUCTURE_COMPARISON_v1.md)，其中旧“待C阶段”措辞按本冻结报告更新理解，历史原文不改写。

## 7. 证据优先级、勘误和冻结规则

1. 本报告给出当前冻结状态；机器可读结果以C1b最终闭环、C2c局部审查及final_reference_audit_manifest为准。
2. B4c的姿态JSON仍留有历史`NEEDS_REPAIR`，初始合同的`current_stage=A_ONLY`、旧TASK_STATE中的active/pending以及阶段报告标题不代表现在仍待执行。保留原文件，以最终审查覆盖其状态语义；不修改哈希封存资料。
3. 实际环境为Python3.12.4、NumPy1.26.4、SciPy1.13.1、Optiland0.6.2。历史回复误写0.6.1的地方按已核验产物勘误，不更改原始产物。
4. 保留JSON文件锁异常、元数据修复、C2a wrapper exit1等失败历史；父清单修复不等于新增原生执行。解析checker/距离内核的共享关系已披露，不能宣传为两套完全独立物理求解器。
5. 此次冻结是逻辑归档：保留原目录与哈希清单，不移动、覆盖、删除原始资料，不修改文件系统权限，也不声称已远程停止或关闭其他聊天任务。
6. 如获新授权，后续先定义独立任务和处方变更，再联合入口成像、主镜返回、中继、相机像差与焦面布局设计；原冻结负结果保持有效记录。未解决问题是将来研究入口，不是本轮自动待办。
