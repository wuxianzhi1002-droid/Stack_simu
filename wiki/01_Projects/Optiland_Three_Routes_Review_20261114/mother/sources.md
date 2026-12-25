# 来源（母线程最终横向审查）

- work/01_simulation_models/optiland_three_routes_20261114_v1/mother/synthesis/THREE_ROUTE_SYNTHESIS_v1.md：A/B/C最终横向结论、A1–A7门槛、范围限制。
- 同目录 route_A_independent_review_v1.md：A正式候选、碰撞反例、返程交互审计与假设。
- 同目录 route_B_independent_review_v1.md：B全局遮挡及固定布局结果。
- 同目录 route_C_independent_review_v1.md：C全带实体折镜遮挡与路径结果。
- 同目录 route_A_supplement_review_v1.md、route_B_supplement_review_v1.md、AB_supplements_and_A_erratum_review_v1.md：A/B补充审查、来源核对及CaF2效率勘误。
- work/01_simulation_models/optiland_three_routes_20261114_v1/review/route_A_return_grating_interaction_audit_20261116_v1.json：A返程再次与光栅相交统计；不是非顺序输出求解。
- 同review/route_A_reference_halfspace_budget_20261116_v1.json：A当前轴线刚性平移诊断；非普遍最低尺寸。
- 同review/C_BASELINE_CHANGE_CLARIFICATION_20261116_v1.md：C CCD有效面及新增实体相对共同基线的变化说明。
- 同review/final_C_and_frozen_archive_independent_audit_20261116_v1.json：C与冻结共同基线归档哈希/字节数复核。

## 2026-11-16 v2

- work/01_simulation_models/optiland_three_routes_20261114_v1/mother/synthesis/THREE_ROUTE_SYNTHESIS_v2.md
- review/final_C_and_frozen_archive_independent_audit_20261116_v1.json（C 4788项最终manifest核验）
- review/paraxial_resolution_screen_v1.json及dispatch/PARAXIAL_SCREENING_NOTE_v1.md


## 共同基线与路线释义的保留证据

- 共同基线入口为 f75/D25/off25 OAP，后级冻结，正式 88 级×17 波长×7,680 条件共 11,489,280 条历程。独立审查 1,496 份 raw 指纹和逐面权重；固定 CCD 的 7,480 个纤维×波长条件中 493 个零，含同像元跨级、跨纤反例。A1–A3 失败，A4–A7 缺 PSF、效率或装配证据。另有 88×3 波长的边界守卫（2,027,520 条件）和局部加密。详见 `work/01_simulation_models/optiland_three_routes_20261114_v1/mother/executor/COMMON_BASELINE_READY.md` 和 `review/final_C_and_frozen_archive_independent_audit_20261116_v1.json`。
- 阶段基线合同、修过的 driver 接口与版本见 `dispatch/COMMON_CONTRACT_v1.md`、`dispatch/input_manifest_v1.json`、`review/interim_driver_review_v1.md` 及 `dispatch/thread_registry_v2.json`。旧 M1 与 52% 级旧入口结果不用于替代本批统一基线。200 µm 圆芯的约 0.135 nm 线宽仅是 600 nm、150 mm、约 40% 接受规划模型的近轴量级。
- A 路线说明图分别解释寄生衍射级、目标一级内部的跨级/跨纤混叠及返程再次相交，实际污染由路径与效率决定。6 页横向 PDF、源码与复现位于 `work/04_results_and_datasets/optiland_route_A_order_explainer_20261118_v1/`。
- B 路线在修订实体遮挡后固定三通道的预期几何 CCD 输出为零，三个折转试点的 RED 回程仍受遮挡。原厂曲线适用范围、分束功率口径、接缝与有效探测面积见 `work/01_simulation_models/optiland_three_routes_20261114_v1/route_B/results/ROUTE_B_SUPPLEMENT_v1.md`，最终审查见同目录 `ROUTE_B_FINAL_REPORT_v1.md`。
