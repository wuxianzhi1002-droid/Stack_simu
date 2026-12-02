# Route C 候选审查结果（2026-11-16）

## 判定范围

本结论针对冻结的 `f75_D25_200mm_camera_fold_150mm_square_once` 候选，不代表所有 Route C 布局。五根完整 200 µm 圆芯、NA 0.22，波段 200–600 nm，级次 44–131；全带 88 级×17节点/级，每条件 7,680 条源光线。

## 结果

原生 Optiland 扫描完成 1,496/1,496 个条件，共 11,489,280 条光线历史。随后对未修改的原始结果叠加 150×150×8 mm 折镜实体及反射面遮挡：11,026,692 条原 CCD 正权重历史全部在到达相机 OAP 前被截获，修正后预期直达 CCD 权重为 0。非预期镜面反射支路未继续追迹，因此不能解释为总光能消失。该固定候选判定 **FAIL**。

A1–A7 评估、尺寸表、反事实间距、权重边界、图和验证限度详见 executor 最终报告。反事实 A1/A2 数值来自遮挡修正前的稀疏几何包络，不能视为实际 CCD 分离或通过。A4 未做 PSF/像元积分；A6 未有匹配镀膜、光栅效率与 QE；A7 未有装配公差/CAD。

## 可复现交付

- 结果报告：`work/01_simulation_models/optiland_three_routes_20261114_v1/route_C/executor/results/FINAL_REPORT_ROUTE_C_v1.md`
- 复现说明：`work/01_simulation_models/optiland_three_routes_20261114_v1/route_C/executor/REPRODUCE_ROUTE_C_v1.md`
- 三维交互图：`work/01_simulation_models/optiland_three_routes_20261114_v1/route_C/executor/figures/route_c_camera_fold_obstruction_3d_v1.html`
- 文件哈希清单：`work/01_simulation_models/optiland_three_routes_20261114_v1/route_C/executor/manifest_route_C_v1.json`

验证级别：全带原生执行和遮挡overlay为 L1；有限几何计数为 L2；没有波动成像/最终分辨率、实测通量或公差级科学验证。
