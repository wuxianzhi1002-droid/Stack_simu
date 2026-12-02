# 首阶段审查反馈：限定归档修正，禁止重算光学或进入下一阶段
任务TASK_OPTILAND_FIVE_FIBER_ADAPTATION_20261109_01。本线程已经读取实际交付和代码，正在独立审查。中央单纤重叠的否定结论需按原始光线复核；发现以下归档问题，请只修正元数据与说明，完成后停止。

1. run_stage1.py保存central_ray_hits的core_xy_mm使用np.tile(core,(9*len(pupil),1))，refine_critical_overlap.py保存direct_worst_order_*的core_xy_mm使用np.tile(core,(len(pupil),1))。实际make_rays中field为外循环、pupil为内循环，逐光线core坐标应repeat，每个core点重复len(pupil)次，当前保存字段不能与source_lmn逐条对应。five_fiber_preview的core_index/pupil_index显式字段看上去正确，不要改动科学端点。
请保留所有旧npz不覆盖；为88个central文件和两个direct_worst文件生成轻量的v2源索引/坐标修正sidecar，至少包含明确ray_id/波长索引/core_index/pupil_index/唯一core坐标/唯一pupil坐标/精确波长表，并说明如何映射及哪些原字段废止。必须绑定对应原npz哈希。修正工具实际版本和复现说明保存本任务，不启动trace。用原native source_lmn检查修正后逐行坐标关联。可另外保存后续生成器的修正版，但不重跑光学数据。

2. additional_local_refinement.json仍记录geometry_is_converged=false。8x64组合SAT负间隙−0.1193960354mm到10x96的−0.1211020143mm变化约0.1264像元，超过原0.1像元的精确几何间隙诊断门槛。共同像元非零和宽度变化<2%可支持“重叠存在”的稳健否定判断，但将像元最小距离截成0后相同，不能据此声称完整有符号包络间隙已收敛。请增加补充说明，把重叠存在、宽度稳定、SAT间隙未满足该门槛分开，不修改门槛、不改旧JSON、不重算；不宣称完整收敛。

保存新版补充manifest（绑定原manifest及原科学文件、不覆盖旧manifest）、修正复现说明及wiki说明后停止。原光学追迹结果和主体处方一律不改。源线程将独立检查实际sidecar/原端点/哈希，随后给最终审查。不要进行中心距扫描、提取、PSF、主体改造、COMSOL或远程计算。
