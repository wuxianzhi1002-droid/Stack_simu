# Route A 审查记录 — TASK_OPTILAND_THREE_ROUTES_20261114_01

日期：2026-11-16（Asia/Shanghai）  
状态：**路线 A 已收到并完成本轮母线程独立审查；路线验收未通过/未证明。三路线总汇暂缓，等待 B、C 最终材料。**

## 输入与范围

只读核对路线 A executor、对应 wiki、共同冻结合同、冻结阶段0报告以及协调审查 review 见证文件。未运行新的 Optiland 追迹，没有写入或更改 A/B/C executor、dispatch、review 或母线程冻结基线。候选是棱镜后增加反射交叉光栅并移动相机/CCD；模型参数在 `route_A/executor/models/routeA_candidate_d25_v6.json`、`routeA_candidate_d100_v9.json`。

## 核验到的交付

- d25 q=0/+1/+2 与 d50 q=+1 各有1496个正式节点，共5,984个 raw/checkpoint 配对、45,957,120 ray-condition histories。routeA postprocess记录各分支1,496/1,496 SHA复核通过，清单登记5,984个正式raw；独立枚举也得到5,984个对应文件。独立SHA核验尝试在本会话中未能取回完整逐文件结果，因此这里不把它另称为本轮复算通过。
- 路线 A manifest 声称包含18个自描述 artifact 项，正式raw SHA表齐备；清单明确说明其非整个目录清单，未涵盖所有pilot/辅助输出。
- d50 q=+1是因CLI同时含 `--pilot` 与 `--full-density 50` 意外执行的完整支路，保留作敏感性结果；不是完整d50方案，因为q=0/+2未扫描。此执行偏差在REPRODUCE与报告中有披露。
- 交互式光路图、稀疏全带CCD图、功率账目、采样点距表、pilot和日志已交付。图为稀疏几何沉积，不是像素积分CCD/PSF。

## A1–A7 审查状态

| 门槛 | 审查结论 | 证据与范围 |
|---|---|---|
| A1 相邻级/跨级分离 | **FAIL（d25候选）** | d25 q=+1 的order44/F2 591.181300 nm和order45/F1 575.313344 nm正权重射线落入同一像素[4911,2519]，两点仅1.905 µm，小于27 µm净空。协调线程独立审查另有同像素见证。q0/q1、q2/q1也有见证。d50 q+1相邻级见证点距8.532 µm。几何同像元证明该候选不满足门槛；不表示已知实际交叉级效率或串扰幅度。 |
| A2 同级五纤间距 | **未验证（fail gate）** | d25 q+1离散阳性样点最近纤间点距报告为2.779 mm、未见共享像素，但未形成完整连续像包络界，不能作为A2通过。 |
| A3 连续全带覆盖 | **未验证（fail gate）** | 各正式分支每纤在1496离散条件均有CCD接收，不等于连续谱或所有交叉级次均已覆盖。d25入射光线允许的交叉级整数约−6至+394，只有q=0/+1/+2全带扫描；d50仅q+1。 |
| A4 Δλ≤0.04 nm | **未验证/门槛未满足** | 没有衍射PSF、波前、像元面积积分或谱线响应。 |
| A5 单元件≤150 mm | **未验证** | d25名义清口径：交叉光栅140×140 mm、相机OAP清口径148 mm、CCD有效面139.968×139.968 mm；这些接近上限，但实体毛坯/镜架/封装未知，不能由清口径确认满足150 mm实体约束。 |
| A6 光学效率 | **未验证** | 报告的入口全NA几何接受率53.43–53.76%；d25 q+1几何CCD带平均全源比例F1..F5为39.46%、40.93%、43.49%、46.43%、48.43%。这些不是绝对效率；缺真实光栅级效率、镀膜、CaF2材料路径和CCD QE。 |
| A7 可制造性 | **未验证** | 大口径UV反射交叉光栅和148 mm离轴相机件缺供应商、镀膜和公差证据。 |

## 限制与结论

路线 A 提供了可审查的几何候选与有力的A1反例，因此可用于说明当前d25/d50候选失效；它不能证明路线A全部可能设计均失败，也不能把少量d75/d100见证探针解释为完整优化。q分支是独立几何试算，未乘真实衍射效率，不是同时成像功率。验证级别为路线自报L1及有限L2；此母线程完成只读核验，未重新执行脚本，L3未建立。

路线 executor根状态文件仍写`IN PROGRESS`，但`route_A/executor/TASK_STATE.md`写“executor handoff complete”；以协调线程明确的handoff complete通知及executor状态为本次交接状态来源。建议后续统一根状态文本，避免恢复时误判；本次未修改路线目录。

## 路径

- 报告：`wiki/01_Projects/Optiland_Three_Routes_Review_20261114/route_A/route_A_candidate_review_v1.md`
- 原始/处理结果：`work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/executor/results/routeA_native_postprocess_v2.json`
- 清单：`work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/executor/results/routeA_manifest_v1.json`
- 复现与状态：`route_A/executor/REPRODUCE.md`、`route_A/executor/TASK_STATE.md`
- 独立A1审查：`work/01_simulation_models/optiland_three_routes_20261114_v1/review/route_A_adjacent_order_alias_audit_v2.json`、`route_A_cross_branch_alias_audit_v1.json`、`route_A_d50_adjacent_order_alias_audit_v1.json`


## 全 5,984 条件返程光栅审计（已落盘并核对）

随后协调审查将完整审计`review/route_A_return_grating_interaction_audit_20261116_v1.json`和解释表写入wiki HANDOFF文件。本地核对JSON的四支路汇总字段：

| 支路 | 原CCD正权重ray-condition历程 | 相机→CCD返程光栅命中 | 7480纤×波长中删除返程交互后原单程路径零接收数 |
|---|---:|---:|---:|
| d25 q0 | 8,719,125 | 7,694,245 | 5,511 |
| d25 q1 | 9,654,755 | 9,325,237 | 6,448 |
| d25 q2 | 9,969,716 | 9,668,219 | 6,421 |
| d50 q1 | 8,347,180 | 7,668,380 | 5,918 |

所有支路均为1496条件。以上计数为跨fiber/order/wavelength的ray-condition历史，不是独立光子数。仅指出形式single-pass CCD路径在CCD前再次穿越反射光栅，不能当作吸收或非顺序总输出为零；第二次反射/衍射需要另建实物传播。故前述A候选CCD收光、像素落点及几何90%宽度都应标记为未包含返程交互的反事实值；删除mask后残留路径至多是待进一步实体审查的上界。A1原single-pass几何同像元反例仍有效地否定该理想单程候选，但不说明返程后能量去向。

限定的A修正包`route_A/executor/supplement_v1/return_grating_interaction_erratum_v1.md`只抽查5个样本，无正式重跑。其manifest在`results/return_grating_interaction_erratum_manifest_v1.json`，声明包代码/输入/样本输出哈希；它不是全量统计来源。m44、m65等样本100% CCD阳性光线在140×140 mm开口内先打到返程光栅，m131样本为52.30%在通光口径内，其余路径另受未建模基底边/镜架影响。

## 参考半空间预算的含义

`review/route_A_reference_halfspace_budget_20261116_v1.json`复核得到当前d25参考几何中的camera面片中心signed distance为−55.486 mm、CCD中心为+114.748 mm，位于光栅参考平面异侧。沿既定出射主光轴刚性移动camera+CCD，需+413.611 mm把CCD中心移到相机侧；需+647.386 mm令整个139.968 mm有效CCD越到该半空间。这只是当前坐标和刚性平移方案的参考预算，不是新追迹、普遍最短间距或光学实体尺寸下界。自由间距允许调整，翻折/滚转/重排可能用更短路径，因此该数不能解释为150 mm器件实体上限不可行或要求放宽该上限。

全量统计及解释来源：`work/01_simulation_models/optiland_three_routes_20261114_v1/review/route_A_return_grating_interaction_audit_20261116_v1.json`、`wiki/01_Projects/Optiland_Three_Routes_Review_20261114/HANDOFF_AND_C_PHYSICAL_REVIEW_20261116_v1.md`；参考半空间JSON：`review/route_A_reference_halfspace_budget_20261116_v1.json`。