# 来源

- wiki/01_Projects/Optiland_Five_Fiber_Redesign_Review_20261109/FINAL_REVIEW.md：上一阶段三方案失败与物理遮挡。
- work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1/stage2a/effective_config_v2.json与single60六raw：本轮只读基准。
- work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/review/common_focus_plane_fit_v1.json：已执行共用平面拟合/留出。
- prompts/STAGE2B_CAMERA_FOCUS.md：本阶段范围。
- work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/review/native_camera_family_screen_v1.json及family_*_point_raw.npz：父独立95040条实体OAP原生点源示例，无实物CCD。
- 新work/review/native_camera_family_screen_v2.json：两组较低offset/f的实际原生例。
- 新work/review/focus_merit_tradeoff_v1.json：固定镜面下共用焦面u/v权衡，独立lambda留出，非实体CCD。
- 新work/review/native_camera_family_screen_v3.json、v4.json及camera_family_rect_path_screen_v3.json：镜距/离轴量联动与回程有限面约束，不能把诊断面当实物CCD。

新增独立证据：
- `work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/review/check_full_core_camera_local.py`：阶段2B实际执行代码、数据或审计。
- `work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/review/audit_full_core_camera_physics.py`：阶段2B实际执行代码、数据或审计。
- `work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/review/check_tilted_camera_full_core_independent_v1.py`：阶段2B实际执行代码、数据或审计。
- `work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/review/audit_selected_tilted_camera_v1.py`：阶段2B实际执行代码、数据或审计。
- `work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/review/selected_tilted_camera_independent_audit_v1.json`：阶段2B实际执行代码、数据或审计。
- `work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/review/REPRODUCE.md`：阶段2B实际执行代码、数据或审计。

- `work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/review/reopen_native_snapshot_independent_v2.py`及`snapshot_reopen_independent_v2.json`：原生快照适配重开与独立单光线检查。
