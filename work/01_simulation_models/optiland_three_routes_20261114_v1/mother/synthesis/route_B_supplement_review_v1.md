# Route B 补充交付审查 — v1

日期：2026-11-16（Asia/Shanghai）  
状态：补充文件只读核验完成；原报告与原manifest未改，未运行新光学扫描。

## 文件完整性

`route_B/results/routeB_supplement_manifest_v1.json` 中列出的8个输入、2个输出以及2个原件保护记录共12项，本轮逐项重算SHA-256并检查存在性/声明字节数，均匹配。原 `ROUTE_B_FINAL_REPORT_v1.md` 与 `manifest_routeB_v1.json` 当前SHA仍分别为 `e8bfac3f569a8c4bf2f45fa93bb8a5980e4bd7c01b9ef9511afdc00f71c7cf44` 和 `c6e1cd1df669432f84df154813cef0f750e1a495ad567e07e493a3e1079721ed`，与补充写入前保护值一致。

## 科学和数据审查

- 补充正确将分束器功率写为R/T/A/S分量守恒，并明确不能按R=1−T反推吸收/散射；总链路按P0 R1 GU、P0 T1 R2 GM、P0 T1 T2 GR分开记账，符合缺少点值曲线时的证据边界。
- 当前固定几何审计下，所有采样条件及三路CCD遮挡后几何加权输出为零。因此对已审计的采样条件，已接收几何功率为0；这只是该固定几何与遮挡模型的结果，不能外推到连续波长或未来无阻挡布局，也不是测量到的端到端效率。
- 名义20 nm和17 nm接缝由已有理想线性路由账本导出；文档明确它们不是产品镀膜曲线或真实无缝物理覆盖保证。
- 面积复算：24.192×48.384=1,170.505728 mm²/片，三片3,511.517184 mm²，恰为单片3倍；不含封装/冷却/电子/安装空间。成本只作定性，未捏造价格。
- Semrock目录规格与范围在项目 `dispatch/PUBLIC_REFERENCE_NOTES_v1.md` 已有版本/页码/区间记录，补充沿用一致的2026-07 Issue 1.0信息。协调工具本轮重开PDF超时，故没有完成一次新的在线原始PDF逐页复核；应标记“沿用项目已存原厂目录摘录，本轮在线复核受限”，不伪称本轮重新查证。目录条目是band-average specification而非逐波长保证；补充对带外和过渡区缺口披露充分。

## 结论

此补充完成了原任务明确要求的原厂数据边界、功率表达、名义通道接缝、CCD面积与成本/制造风险的证据整理。它没有修复原候选全局遮挡导致的三路CCD零输出，也没有给出真实镀膜效率、A4 PSF、机械包络或A7制造资格。因此不改变路线B固定布局FAIL及A4–A7未验证结论，也不构成路线B整体通过。

- Route B原补充：`work/01_simulation_models/optiland_three_routes_20261114_v1/route_B/results/ROUTE_B_SUPPLEMENT_v1.md`
- 补充manifest：`.../route_B/results/routeB_supplement_manifest_v1.json`
- 对应wiki：`wiki/01_Projects/Optiland_Three_Routes_Review_20261114/route_B/Route_B_Supplement_v1.md`
