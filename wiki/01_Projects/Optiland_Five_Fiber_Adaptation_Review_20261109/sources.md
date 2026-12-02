# Sources
- work/01_simulation_models/optiland_paper_camera_20261106_v1/optical_geometry.json：活动三维几何；本次hash见阶段prompt。
- 同工程build_camera_model.py：make_rays入口坐标和原生光路。
- work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/generate_native_anchors.py及final_config.json：旧单狭缝求积、源接口及验证边界；不作为新全芯结果。
- wiki/01_Projects/COMSOL_Optiland_Review_20261107/FINAL_REVIEW.md：已审查主体参数及L1/限定L2边界。
- 目标线程派发前最后完成turn：01a1b647-462e-75e0-96dc-c3ab09500724；状态idle。
- 当前用户确认：200um纤芯/400um外径/NA0.22、固定横排、固定主体、允许截光；明确先派发本阶段。


2026-11-09独立审查新增：新任务review/的audit_geometry_v1.py和independent_geometry_audit_v1.json；audit_native_subset_v1.py和native_subset_audit_v1.json。实际校验全部227原清单文件hash并复算88级原始光线；18条原生对照实际执行。


最终R2独立证据：新任务review/native_collision_audit_v1.json（两条新原生射线实际同像元）；metadata_v3_audit_final.json（90有效sidecar、原科学hash及15补充资料）；STAGE1_REVIEW_R2.md。
