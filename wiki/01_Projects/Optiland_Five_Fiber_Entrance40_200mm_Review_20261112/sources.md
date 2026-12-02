# 来源

- work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1/dispatch/baseline_M1_fixed_v1.json：旧M1光纤及后级冻结几何。
- work/01_simulation_models/optiland_five_fiber_entrance40_200mm_20261112_v1/dispatch/：本轮候选、输入hash、执行prompt。
- 同任务review/design_entrance_preflight_v1.py、entrance_preflight_v1.json：实际独立固体角积分。

- 同任务executor/results_refinement_v2.json与raw/scene_*_v2.npz：局部加密实际数据索引，v1辅助镜点坐标形状已修复。
- 同任务review/fullNA_independent_raw_audit_v1.json、coarse_downstream_independent_audit_v1.json、refinement_independent_raw_audit_v1.json：独立原始数据复算。
- 同任务review/zero_CCD_diagnosis_v2.json：CCD越界与入口OAP回程截获原因分解。
- 同任务review/front_return_mask_independent_audit_v1.json：旧coarse负判别式bug未影响任何正权光线，无需重追88级。

- 同任务review/actual_grating_entrance_envelope_v1.json：到真实倾斜光栅的包络与100×100×160mm预留空间核验。
- 同任务review/task_scope_recovery_audit_v1.json：错误归档任务切换的实际新增件与旧353原文件独立哈希保持检查。

- 同任务executor/manifest_entrance40_v1.json与review/final_manifest_independent_audit_v1.json：最终文件/源冻结/原始数据一致性核验。
- 同任务executor/FINAL_REPORT.md、REPRODUCE.md、environment_versions.json：实际执行端交付。
