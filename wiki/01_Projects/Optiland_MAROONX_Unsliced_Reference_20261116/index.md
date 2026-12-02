---
type: index
status: frozen
created: 2026-11-18
updated: 2026-11-18
---

# 五光纤阶梯光栅参考模型 · 冻结索引

任务：TASK_OPTILAND_MAROONX_UNSLICED_20261116_01。用户于2026-11-18要求冻结本轮方法；不再自动推进。有限几何/局部数值审查完成，0.04nm目标未达标，不是合格仪器归档。

## 优先阅读

1. [冻结总结报告](FROZEN_METHOD_REPORT_20261118.md)：目标、参数、因果关系、方法、结果及未解决项。
2. [冻结清单](FREEZE_MANIFEST_20261118.md)：来源、哈希、实际核验范围。
3. [方法沉淀](../../03_Methods/Simulation/Echelle_Multifiber_Optiland_Workflow_20261118.md)：可复用流程与审查门槛。
4. [2026-11-17数值总审查](CURRENT_REFERENCE_REVIEW_20261117_v1.md)：C1b/C2最终证据。
5. [任务状态](TASK_STATE.md)、[来源](sources.md)、[日志](log.md)。

## 分阶段历史

- [MAROON-X结构对照](MAROONX_STRUCTURE_COMPARISON_v1.md)
- [B2上游](STAGE_B2_REVIEW.md)、[B3a](STAGE_B3A_REVIEW.md)、[B3b](STAGE_B3B_REVIEW.md)
- [B4a相机诊断](STAGE_B4A_REVIEW.md)、[B4b修正](STAGE_B4B_REVIEW.md)、[B4c固定CCD](STAGE_B4C_REVIEW.md)
- [C1a](STAGE_C1A_REVIEW.md)、[C1b全17](C1B_INDEPENDENT_REVIEW_v1.md)
- [C2a源角加密](C2A_INDEPENDENT_REVIEW_v1.md)、[参考线型定义](C2_REFERENCE_PROFILE_METHOD_v1.md)

旧标题/历史状态不覆盖冻结报告；尤其B4c姿态JSON的NEEDS_REPAIR及早期A_ONLY不是当前活跃状态。

## 代码、数据及图形

原始目录：`work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/`，保留dispatch / executor / review分工。主要实际入口及对应说明：

| 工作 | 实际入口（相对work任务根） | 复现说明 |
|---|---|---|
| 全级次原生核 | review/run_C1b_full17_native_v2.py | review/REPRODUCE.md |
| 固定CCD后处理 | review/run_C1b_post_shared_v2.py | review/REPRODUCE.md |
| 局部源角原生加密 | review/run_b2_c2a_v2.py、run_b3b_c2a_v2.py、run_C2a_red_native_v2.py、run_C2b_red_native_v1.py、run_C2c_red_native_v1.py | review/REPRODUCE.md |
| 线型与像元积分 | review/geometric_reference_profile_v1.py、independent_pixel_bin_profile_v1.py | review/C2_REFERENCE_PROFILE_METHOD_v1.md、review/REPRODUCE.md |
| 静态布局 | review/layout_export_20261118_v1/export_layout_no_trace_v1.py | 同目录REPRODUCE.md |
| 三维交互图 | review/interactive_layout_20261118_v1/extract_interactive_geometry_v1.py、compact_interactive_data_v1.py、build_interactive_viewer_v1.py、viewer_runtime.js | 同目录REPRODUCE.md |

文件浏览链接见[冻结总结报告第5节](FROZEN_METHOD_REPORT_20261118.md#5-已保存的图与复现入口)。本索引不授权重跑上述入口。所有NPZ、CSV、PNG、SVG、HTML及原生结果仍在work，wiki仅保存Markdown。
