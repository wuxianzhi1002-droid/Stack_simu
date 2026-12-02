# B3B_READY — TASK_OPTILAND_MAROONX_UNSLICED_20261116_01

## 结果

B3b 固定 splitter + 双 CaF2 grism 的几何追迹与替代 q 级次出射诊断已完成，交父线程独立审查。**本阶段到此停止。**

- 主 q=-1：39 个 case-arm，均为 Optiland 原生追迹，每例保留 23,445 条 ray 记录和完整 source 权重分母。父侧 `review/B3b_selected_new_native_audit_v1.json`：39/39 通过。
- q 集合：父枚举 173 个唯一 `(arm, case_id, q)` 分支，q=-5…0。完成情况：39 个主 q=-1 raw 复用、4 个已有且父审过的 q=0 raw 复用、130 个新 native 出射面增量追迹；新出射面交互 3,047,850 次。
- checkpoint 中有 182 条登记行，其中 9 条是重复恢复登记；去重后 173/173，没有缺失或额外分支。权威逐分支索引为 `results/B3b_unique_q_branch_reconciliation_v1.json`。
- 父侧全量 q 审计 `review/B3b_all173_native_audit_v1.json` 已完成：173/173 通过，`bad=[]`。父侧目录 `review/B3b_final_case_q_catalog_v1.json` 给出唯一分支与传播计数。
- 每个 q raw 中 `propagating_from_entry` 是入口 active mask；出口传播须读 `valid[:,3]` / `exit_native_active`。几何级次分支权重不相加为物理效率。
- 39 个诊断条件下每纤 full source weight=1、到达 B2 分支权重=0.4，selected splitter/grism 几何损失均为零；实际镀膜和器件效率未知。足迹仅为有限已采样条件，不证明连续全带包络。

## 文件

- runner：`run_b3b_native_frozen_v1.py`；单次恢复包装：`run_b3b_exit_increment_once_v1.py`。
- 重现说明：`REPRODUCE_B3b.md`。
- 逐分支核对：`results/B3b_unique_q_branch_reconciliation_v1.json`。
- 39 条主 raw footprint：`results/B3b_master_footprints_by_case_v1.json`；紧凑表：`results/B3b_main_footprint_summary_v1.csv`。
- 原生轨迹图：父侧审阅图：`review/B3b_native_layout_v1.png`（由 `review/plot_B3b_native_layout_v1.py` 生成）；本 executor 另存视图 `figures/B3b_native_geometry_350nm_overlap_v2.png`。
- 文件完整性：`B3b_delivery_manifest_v1.json` 与 `.sha256`。

无 camera/CCD、B4 或 C；不据此声明仪器效率、焦面覆盖或科学光谱接收通过。

## Integrity self-check

Manifest: `B3b_delivery_manifest_v1.json`; SHA-256 sidecar: `B3b_delivery_manifest_v1.sha256`. The manifest covers 522 B3b files (raw, summaries, logs, checkpoints, analysis tables, code, figures and docs) plus six bound source files; all sizes/hashes and the manifest sidecar self-check passed.
