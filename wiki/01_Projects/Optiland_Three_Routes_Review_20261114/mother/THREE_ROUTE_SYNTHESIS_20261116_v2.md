# 三路线横向审查最终结论 v2（2026-11-16）


## 结论
本轮 A、B、C 三个固定候选均没有达到光谱仪验收条件；**没有可推荐定型的实物方案**。这只否定本轮测过的具体布局和相应传播模型，不证明三类架构普遍不可行。审查范围为已有正式追迹、全局实体遮挡/交互审计和归档核验；本轮未新跑原生追迹，也未改冻结基线、路线原始包或 mother/executor。

| 路线 | 已复核范围 | 当前关键瓶颈 | A1–A7状态摘要 | 复杂度/成本定性 |
|---|---|---|---|---|
| A 反射交叉光栅 | d=25线/mm的q=0/+1/+2全带分支，另有d=50 q=+1灵敏度分支；共5,984条件、45,957,120 ray-condition histories。交叉光栅清口径140×140mm、相机OAP clear 148mm、CCD 10368²×13.5µm（139.968mm见方，面积为共同单CCD的16.737倍）。成本复杂度高，无报价，面积倍率不代表成本倍率。 | 单程模型已有同像元跨级见证（1.905µm）。全量返程审计又发现相机至CCD段再次穿过交叉光栅；实际第二次衍射/反射未建模。因此已有CCD图和功率只属反事实单程结果。 | A1 FAIL（反事实单程已见碰撞）；A2/A3未证；A4–A7未证。 | 光栅/相机口径接近150mm约束，CCD面积很大；返程可通过重新布局处理，不能据此断言150mm约束普遍不可行。还需评估实际交叉光栅、UV效率、CCD和装调。 |
| B 并行二向色三通道 | 1,628条件、12,503,040 histories；全局遮挡审计及3组固定折转轴pilot。 | 校正实体/回折遮挡后UV/MID/RED固定布局CCD输出均为零；三个小规模折叠pilot仍有RED返回折镜问题。零值是当前预期路径几何结果，不等于所有非顺序散射/反射光子功率均为零。 | A1–A3 FAIL（当前固定候选）；A4–A7未验证/失败。 | 三套光谱链与三片基线CCD，合计活动面积为单CCD的3倍；镀膜接缝和UV曲线不完整，光机/热稳/拼接校准复杂，成本复杂度定性很高。 |
| C 光纤重排+相机折镜 | 1,496条件、11,489,280 histories；CCD活动面24.192×80.001mm；新增150×150×8mm折镜及132mm重排器，复杂度定性高。 | 全局实体overlay显示原CCD正权重路径11,026,692/11,026,692被折镜提前截获，预期直达CCD权重为零；镜面/寄生分支未继续追迹。遮挡前相邻级边缘净空−1.157115mm、所需净空缺口1.197615mm；跨级边缘净空−1.376208mm、缺口1.416708mm，均为采样不完整的反事实ray-hull诊断。 | A1–A3 FAIL（当前候选）；A4–A7未证/失败。 | 折镜达到150mm单件尺寸上限且没有机械边余量，且挡住上游光束。CCD面积相对基线增至1.65346倍；“器件未扩大”不适用于CCD及新增折镜/重排器。成本复杂度高，无报价，面积倍率不代表成本倍率。 |

### A1–A7共通判断
- **A1 混叠：** A单程已有正权重同像元反例，但返程光栅交互未求；B/C当前几何接收失败。
- **A2 五纤净空：** B/C没有可用于验收的完整有效像；A有限光线点距不能给连续包络证明。
- **A3 全带接收：** B/C当前布局几何直达CCD输出为零；A正式仅测少数交叉级次且全路径顺序模型不完整。
- **A4 分辨率：** 均未通过完整源芯非相干、波前/PSF、像元积分和提取验收。
- **A5 尺寸/无穿透：** A真实封装尺寸未知；B当前路径遮挡；C折镜与光束相交且没有装配余量。
- **A6 实际效率：** 均缺元件效率、界面/吸收、探测器QE等完整数据。A的CaF2体吸收勘误已给正确物理路径长度形式；B滤片目录曲线只覆盖部分带段。
- **A7 可制造性：** 缺供应、容差、装调与完整机械封装资格。

### 尺寸/性能规划的适用边界
本轮数据可用于筛除上述具体候选，并指出局部瓶颈；不能推出“150mm口径约束下所有架构不可能”。A的固定轴线返程避让量只是当前布局刚性平移诊断，未搜索自由间距、重排和折叠方向。受限近Littrow筛查采用均匀200µm圆芯、NA=0.22、40%接受、46°入射且不切分像：150mm投影光栅对应f_col≈370.8mm、束径≈104.2mm，600nm理想圆芯几何FWHM≈0.1353nm；无切分达到0.04nm约需f_col≈1254.5mm、束径≈352.5mm、投影光栅≈507.5mm，或在150mm投影长度下等效狭缝宽度压缩约3.38倍。该估算受假设限制，不是通用下界或新验证；3.38是宽度压缩系数，不代表通道数或简单四切片必通过，条带profile及PSF仍需验证；507.5mm不意味着所有架构必须放宽150mm。详见工作区paraxial_resolution_screen_v1.json和PARAXIAL_SCREENING_NOTE_v1.md。

## 验证与复现等级
A、B、C归档和关键新增审计分别做了哈希、字节数、条件矩阵/遮挡计数的只读复核；C最终manifest共4788项，SHA-256为d59afdf6584b912f3751feb1b22029b91797b68645dcecae58cfcbdfc4bfe067；属于 **L1及有限L2**。没有全连续波段/源相空间收敛证明、完整非顺序光子功率账、PSF/分辨率和实体制造资格，所以不构成L3科学验收。详细数值、来源及复现命令见工作区报告。

## 证据文件
- 工作区最终横向报告：work/01_simulation_models/optiland_three_routes_20261114_v1/mother/synthesis/THREE_ROUTE_SYNTHESIS_v1.md
- 路线独立审查：同目录 route_A_independent_review_v1.md、route_B_independent_review_v1.md、route_C_independent_review_v1.md
- A/B补充及勘误：同目录 route_A_supplement_review_v1.md、route_B_supplement_review_v1.md、AB_supplements_and_A_erratum_review_v1.md
- A全量返程交互与参考半空间复核：work/01_simulation_models/optiland_three_routes_20261114_v1/review/route_A_return_grating_interaction_audit_20261116_v1.json、route_A_reference_halfspace_budget_20261116_v1.json
- C尺寸变化澄清：work/01_simulation_models/optiland_three_routes_20261114_v1/review/C_BASELINE_CHANGE_CLARIFICATION_20261116_v1.md
- C最终归档审计：work/01_simulation_models/optiland_three_routes_20261114_v1/review/final_C_and_frozen_archive_independent_audit_20261116_v1.json（4788项；SHA-256 d59afdf6584b912f3751feb1b22029b91797b68645dcecae58cfcbdfc4bfe067）
- 近Littrow筛查：work/01_simulation_models/optiland_three_routes_20261114_v1/review/paraxial_resolution_screen_v1.json及dispatch/PARAXIAL_SCREENING_NOTE_v1.md
- C与共同基线归档最终核验：work/01_simulation_models/optiland_three_routes_20261114_v1/review/final_C_and_frozen_archive_independent_audit_20261116_v1.json
- route manifests 与复现说明保留在A/B/C各自executor及review目录；冻结原文件未覆盖。

## v2补充：复杂度与成本定性评级

| 路线 | 复杂度 | 成本风险 | 依据 |
|---|---|---|---|
| A | 很高 | 很高 | 大口径UV交叉光栅、148mm OAP与139.968mm见方探测器；需处理寄生级次及二次光栅交互。 |
| B | 很高 | 高至很高 | 三套光谱链/CCD/电控与同步热稳、跨通道拼接，UV分色膜可能定制。 |
| C | 高 | 高 | 完整光纤重排、FRD/损耗标定、额外回折镜及加高CCD，固定光路仍需重设计。 |

以上为结构及供应风险的定性评级，没有采购报价；有效探测面积倍率不等于成本倍率。C相对基线实际将OAP至光栅参考间距100→200mm，新增150mm折镜，CCD由24.192×48.384增为24.192×80.001mm，面积1935.384192mm²（1.6534598214倍）；不能表述为后续全部器件未改变。
