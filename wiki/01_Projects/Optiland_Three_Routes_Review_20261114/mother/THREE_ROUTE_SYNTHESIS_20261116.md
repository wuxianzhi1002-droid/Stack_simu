# 三路线横向审查最终结论（2026-11-16）

## 结论
本轮 A、B、C 三个固定候选均没有达到光谱仪验收条件；**没有可推荐定型的实物方案**。这只否定本轮测过的具体布局和相应传播模型，不证明三类架构普遍不可行。审查范围为已有正式追迹、全局实体遮挡/交互审计和归档核验；本轮未新跑原生追迹，也未改冻结基线、路线原始包或 mother/executor。

| 路线 | 已复核范围 | 当前关键瓶颈 | A1–A7状态摘要 | 复杂度/尺寸影响 |
|---|---|---|---|---|
| A 反射交叉光栅 | d=25线/mm的q=0/+1/+2全带分支，另有d=50 q=+1灵敏度分支；共5,984条件、45,957,120 ray-condition histories。交叉光栅清口径140×140mm、相机OAP clear 148mm、CCD 10368²×13.5µm（139.968mm见方，面积为共同单CCD的16.737倍）。 | 单程模型已有同像元跨级见证（1.905µm）。全量返程审计又发现相机至CCD段再次穿过交叉光栅；实际第二次衍射/反射未建模。因此已有CCD图和功率只属反事实单程结果。 | A1 FAIL（反事实单程已见碰撞）；A2/A3未证；A4–A7未证。 | 光栅/相机口径接近150mm约束，CCD面积很大；返程可通过重新布局处理，不能据此断言150mm约束普遍不可行。还需评估实际交叉光栅、UV效率、CCD和装调。 |
| B 并行二向色三通道 | 1,628条件、12,503,040 histories；全局遮挡审计及3组固定折转轴pilot。 | 校正实体/回折遮挡后UV/MID/RED固定布局CCD输出均为零；三个小规模折叠pilot仍有RED返回折镜问题。零值是当前预期路径几何结果，不等于所有非顺序散射/反射光子功率均为零。 | A1–A3 FAIL（当前固定候选）；A4–A7未验证/失败。 | 三套光谱链与三片基线CCD，合计活动面积为单CCD的3倍；镀膜接缝和UV曲线不完整，光机/热稳/拼接校准复杂。 |
| C 光纤重排+相机折镜 | 1,496条件、11,489,280 histories；CCD活动面24.192×80.001mm；新增150×150×8mm折镜及132mm重排器。 | 全局实体overlay显示原CCD正权重路径11,026,692/11,026,692被折镜提前截获，预期直达CCD权重为零；镜面/寄生分支未继续追迹。遮挡前间距数值是反事实且采样不完整。 | A1–A3 FAIL（当前候选）；A4–A7未证/失败。 | 折镜达到150mm单件尺寸上限且没有机械边余量，且挡住上游光束。CCD面积相对基线增至1.65346倍；“器件未扩大”不适用于CCD及新增折镜/重排器。 |

### A1–A7共通判断
- **A1 混叠：** A单程已有正权重同像元反例，但返程光栅交互未求；B/C当前几何接收失败。
- **A2 五纤净空：** B/C没有可用于验收的完整有效像；A有限光线点距不能给连续包络证明。
- **A3 全带接收：** B/C当前布局几何直达CCD输出为零；A正式仅测少数交叉级次且全路径顺序模型不完整。
- **A4 分辨率：** 均未通过完整源芯非相干、波前/PSF、像元积分和提取验收。
- **A5 尺寸/无穿透：** A真实封装尺寸未知；B当前路径遮挡；C折镜与光束相交且没有装配余量。
- **A6 实际效率：** 均缺元件效率、界面/吸收、探测器QE等完整数据。A的CaF2体吸收勘误已给正确物理路径长度形式；B滤片目录曲线只覆盖部分带段。
- **A7 可制造性：** 缺供应、容差、装调与完整机械封装资格。

### 尺寸/性能规划的适用边界
本轮数据可用于筛除上述具体候选，并指出局部瓶颈；不能推出“150mm口径约束下所有架构不可能”。A的固定轴线返程避让量只是当前布局刚性平移诊断，未搜索自由间距、重排和折叠方向。源宽、入口接受率、近Littrow焦距/投影口径估算及约3.4倍分路因子只能作为有限模型规划量，不是新原生验证或已通过设计。若新开设计任务，应先逐段做全局实体交互/遮挡，之后才对存活候选做PSF、真实效率与容差。

## 验证与复现等级
A、B、C归档和关键新增审计分别做了哈希、字节数、条件矩阵/遮挡计数的只读复核；属于 **L1及有限L2**。没有全连续波段/源相空间收敛证明、完整非顺序光子功率账、PSF/分辨率和实体制造资格，所以不构成L3科学验收。详细数值、来源及复现命令见工作区报告。

## 证据文件
- 工作区最终横向报告：work/01_simulation_models/optiland_three_routes_20261114_v1/mother/synthesis/THREE_ROUTE_SYNTHESIS_v1.md
- 路线独立审查：同目录 route_A_independent_review_v1.md、route_B_independent_review_v1.md、route_C_independent_review_v1.md
- A/B补充及勘误：同目录 route_A_supplement_review_v1.md、route_B_supplement_review_v1.md、AB_supplements_and_A_erratum_review_v1.md
- A全量返程交互与参考半空间复核：work/01_simulation_models/optiland_three_routes_20261114_v1/review/route_A_return_grating_interaction_audit_20261116_v1.json、route_A_reference_halfspace_budget_20261116_v1.json
- C尺寸变化澄清：work/01_simulation_models/optiland_three_routes_20261114_v1/review/C_BASELINE_CHANGE_CLARIFICATION_20261116_v1.md
- C与共同基线归档最终核验：work/01_simulation_models/optiland_three_routes_20261114_v1/review/final_C_and_frozen_archive_independent_audit_20261116_v1.json
- route manifests 与复现说明保留在A/B/C各自executor及review目录；冻结原文件未覆盖。
