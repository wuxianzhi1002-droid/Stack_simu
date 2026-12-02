# Route C 独立审查 — TASK_OPTILAND_THREE_ROUTES_20261114_01_C

日期：2026-11-16（Asia/Shanghai）  
结论：**当前固定回折镜候选 FAIL。** 这只适用于此几何候选，不外推到所有光纤重排或回折布局。

## 文件完整性和原生执行

`route_C/executor/manifest_route_C_v1.json` 声明4,785个文件。本轮对全部路径重算SHA-256并核对字节数，4,785/4,785匹配，0项异常；manifest声明SHA256为协调交接给出的`e758f6229b9038a7df85c4ede139f2afe2d0a00417dbe92be370f5319a17d2f2`。交付报告、v2 runner、遮挡overlay代码、全带raw/checkpoints、遮挡CSV/摘要、A1–A7/尺寸表及图均在清单中。

原生Optiland全带执行记录为1,496/1,496条件，88级×17节点/级×7,680 histories=11,489,280；v15 engine SHA与执行摘要相符。重建复现文档中有“linspace节点+nextafter半开端点”的实际细节。该追迹的正CCD是添加回折镜遮挡前的候选传播结果，不应当作最终实体接受输出。

## 实体折镜遮挡独立审查

后处理overlay将固定折镜150×150×8 mm实体和薄反射面加入正式raw路径审查，排除设计中意图的OAP→折镜段后，检查上游段和过早CCD。overlay汇总与协调审计一致：实体相交11,051,110、薄面交点11,051,110、提前CCD交点0；正式原CCD正权重历程11,026,692/11,026,692都在到达OAP前被折镜截获，按直达路径mask后每纤剩余目标CCD band weight均为0。

独立薄镜面见证：m44、588.241733770277nm、fiber1/rayID0，从棱镜出口到相机OAP的线段在t=0.6383262753打中折镜局部(-6.4007529,16.0880364)mm，原程序记录CCD权重0.00034620035。见证在150mm清口径内且不依赖8mm厚度。无效路径不是吸收：被截获后反射/散射支路没有继续追迹，不能报整机非顺序总功率零。

## A1–A7审查

| 门槛 | 当前候选结论 | 限定 |
|---|---|---|
| A1 相邻/跨级分离 | **FAIL** | 经实体overlay后没有直达CCD图像；报告的m45/m46及跨级净空仅为遮挡前反事实ray-hull诊断（最差余量−1.157115mm、跨级−1.416708mm），非可接受CCD的完整像包络结果。 |
| A2 五纤分离 | **FAIL** | overlay后无直达CCD；遮挡前反事实点云净空1.204989mm，但全部7,480个fiber/condition组均有缺失源射线，不能证明完整包络。 |
| A3 同时全带接收 | **FAIL** | 88个半开FSR区间账面无缺口，但实物折镜mask后目标直达CCD权重为0。 |
| A4 Δλ≤0.04nm | **FAIL/未验证** | 没有PSF、像元积分或FWHM；目前无实物直达谱供分辨率验收。 |
| A5 实体≤150mm且无碰撞 | **FAIL** | 折镜假设外形恰150×150×8mm且无镜架/倒角余量；其位置还截断11,026,692条原CCD阳性历程。其他器件部分外形也是假设或清口径，不足以完成全部机械认证。 |
| A6 真实效率 | **FAIL/未量化** | 入口几何接受平均53.636%且超过入口40%几何目标；这不是光子效率。缺匹配镀膜、光栅级效率、CaF2吸收/界面、导光损失与QE；反射支路未追迹。 |
| A7 可制造性 | **FAIL/未验证** | 132×10×10mm重排器为提案包络，FRD/导光损耗未知；150mm折镜没有装配裕量；无CAD、公差、热稳定和供应商证据。 |

### 对A1像元 allowance 的解释

合同要求完整光纤像高加两像元净空，或以完整两束边缘的净空≥27µm。C spacing v5 对采样ray-hull边缘间距明确要求27µm净空，再加13.5µm保守像元足迹，总预算40.5µm，未再重复扣完整像高。这个更保守预算仅用于量化遮挡前反事实采样诊断；因为无CCD直达且所有组不完整，不用于A1通过认证。

## 尺寸与风险

报告尺寸表中150×150×8mm折镜为上限假设；entrance OAP 25×25×10mm、echelle 50×40×8mm、camera OAP 68×68×20mm也没有原厂实体图纸；CCD 24.192×80.001mm是active area而非package。CaF2外形给出由固定两面几何得到的global hull AABB 77.569×49.774×77.334mm，45mm标成内部参考路径，不误当实体厚度。不能将clear aperture或假设包络全部写成经采购认证的物理零件尺寸。

## 边界与路径

本次复用了原full-band追迹，只独立校验归档并审读其全实体mask overlay；不重跑Optiland。验证为L1交付/完整hash及执行数据存在、有限L2实体交点/对照计数；无L3仪器资格。直达路径被实体截获的FAIL成立，不推断意外反射支路能量去哪，也不声称C路线类别普遍失败。

- 最终报告：`work/01_simulation_models/optiland_three_routes_20261114_v1/route_C/executor/results/FINAL_REPORT_ROUTE_C_v1.md`
- overlay汇总：`route_C/executor/results/fold_occlusion_overlay_v2/route_c_fold_occlusion_summary_v1.json`
- 全量清单：`route_C/executor/manifest_route_C_v1.json`
- 复现：`route_C/executor/REPRODUCE_ROUTE_C_v1.md`
- wiki：`wiki/01_Projects/Optiland_Three_Routes_Review_20261114/route_C/`
