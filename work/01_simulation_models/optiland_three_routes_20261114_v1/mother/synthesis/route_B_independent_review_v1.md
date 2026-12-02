# Route B 审查记录 — TASK_OPTILAND_THREE_ROUTES_20261114_01

日期：2026-11-16（Asia/Shanghai）  
状态：**路线 B executor handoff 已只读审查；当前固定三通道布局失败，未证明此类架构普遍不可行。路线 C 待交付，暂不形成三路线总推荐。**

## 范围及交付审查

只读核对 `route_B/` 路线目录、共同合同、最终报告、A1–A7表、原生全局遮挡审计、独立readback verifier、复现说明和manifest；未重跑Optiland、未更改路线文件或共同基线。路线B文件实际位于 `route_B/` 根目录，没有 `route_B/executor/` 子目录；按交接文档指向的实际路径核验。

manifest列出的18个文件逐项SHA-256与字节数复核全部匹配（0 mismatch）。报告复用88级、17节点/级的原生追迹，1,628 raw条件、12,503,040 ray-condition histories；未重复全带追迹。全局审计和独立readback均报告1,628/1,628 raw-overlay匹配、阶段列/权重一致，三个通道校正后的五纤CCD加权输出全部为零。正控制为入口OAP与光栅命中7,680/7,680，反向控制为0。

审计检查81,089,286条存活线段，并排除111,354条死/非有限坐标。首次失光ray-condition计数按stage 0/1/2/5为3,348,800 / 7,074,188 / 1,873,482 / 203,162，共12,499,632；这是重复波长/级次条件下的ray histories，不是独立光子数。旧v2的per-object unique-hit及nearest-blocker字段已明确标为失效，报告只用修正后的stage级失光和CCD mask，不引用其错误归因。

三个固定折叠轴候选只作各12个条件的原生pilot；RED仍在返回探测器路径上重击折转镜，未进行完整替代布局扫描。前overlay探测器投影图仅作几何诊断，不能视作接受输出。

## A1–A7 审查

| 门槛 | 审查结论 | 范围和证据 |
|---|---|---|
| A1 级次分离 | **FAIL（此固定候选）** | 全局遮挡后无CCD输出，不能建立通过分离要求的实际图像。 |
| A2 五纤分离 | **FAIL（此固定候选）** | 无可接受CCD像集；无遮挡前轨迹不代表有效系统像。 |
| A3 连续带宽覆盖 | **FAIL（此固定候选）** | 理想分带区间虽名义拼合，校正遮挡后UV/MID/RED均无CCD加权输出；二向色涂层转折也未以真实光谱数据建模。 |
| A4 Δλ≤0.04 nm | **FAIL/未证明** | 无波前、PSF/ILS、像元积分或谱线提取。 |
| A5 实体≤150 mm | **未验证** | 已知二向色片35.6×25.2×1.05 mm、相机OAP清口径68 mm、CCD活性面24.192×48.384 mm；完整棱镜/光栅/镜架封装及可接受无碰撞布局未确认。 |
| A6 效率 | **未验证** | 缺真实AOI/偏振相关涂层曲线、基片/UV材料、echelle效率、CaF2透射和CCD QE。 |
| A7 可制造性 | **未验证** | UV镀膜、偏振、转换带、模块复制与装调未做公差/供应商资格核实。 |

## 结论与限制

路线B提供了固定候选真实全带追迹后遭全局实体遮挡、使三路CCD零输出的可核验失败案例。它否定的是当前布置；三个折叠轴pilot未找到可用布局，但不足以否定所有二向色分路设计。没有PSF/分辨率、实测镀膜/效率、完整机械包络或制造资格证据，L3不成立。

## 关键文件

- 路线报告：`work/01_simulation_models/optiland_three_routes_20261114_v1/route_B/results/ROUTE_B_FINAL_REPORT_v1.md`
- A1–A7表：`.../route_B/results/routeB_A1_A7_gate_table_v1.csv`
- 全局审计/独立校验：`.../route_B/results/global_path_audit_summary_v2.json`、`global_path_audit_verification_v3.json`
- 原生脚本/复现说明/哈希清单：`.../route_B/run_routeB_native_v3.py`、`route_B/REPRODUCE.md`、`route_B/results/manifest_routeB_v1.json`
- 路线wiki摘要：`wiki/01_Projects/Optiland_Three_Routes_Review_20261114/route_B/Route_B_Final_Review_20261116.md`
