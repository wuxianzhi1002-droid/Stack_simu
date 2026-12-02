# Log — Optiland Three-Routes Common Baseline

## 2026-11-15
- Isolated stage0 runtime; verified frozen inputs and actual active f75/D25/off25 geometry.
- Completed 88×17×7,680 native formal sweep and saved all raw/checkpoints/logs.
- Corrected two runner aggregation issues with versioned scripts; retained failed v1 logs.
- Completed selected local sampling refinements and 264-condition edge-guard diagnostics.
- Exact-rim guards exposed aperture boundary floating-point rejection; final v3 keeps core radius exactly 0.100000 mm and applies ε only to the pupil rim; physical OAP aperture remains 12.5 mm.
- Audited FSR continuity, detector coverage, full-source band weights, sampled overlaps, A1–A7 status, figures and hashes. Stage0 is ready for independent review/route forks.

## 2026-11-16 母线程三路线最终横向审查

新增 THREE_ROUTE_SYNTHESIS_20261116.md，综合A/B/C独立审查、A/B补充与效率勘误、A全量返程光栅审计、C尺寸变化澄清及最终归档核验。三条被测固定候选均未达验收，无路线PASS；结论不外推为架构普遍不可行。仅完成只读证据核查及Markdown汇总，未运行新追迹、未修改冻结基线或路线包。证据等级为L1及有限L2，不是L3。

## 2026-11-16 三路线横向审查 v2

保留v1；新增工作区与wiki v2。修正仿真候选标签、C净空/缺口、C最终4788项manifest SHA、复杂度成本定性和受限近Littrow规划值；删除不必要授权措辞。无新计算或追迹，A/B/C原包及mother/executor未修改。

v2补充列明A/B/C复杂度和成本风险定性，并注明C的间距、折镜及CCD面积变化。
