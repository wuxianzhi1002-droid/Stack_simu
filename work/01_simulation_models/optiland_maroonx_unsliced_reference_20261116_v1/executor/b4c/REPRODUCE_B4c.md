# B4c 有界 CCD 平面姿态检查：复现说明

任务：`TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / B4c_ONLY`。从仓库根目录执行：

```powershell
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/b4c/run_b4c_pose_search_v3.py'
```

脚本读取冻结的 `dispatch/stage_B4C_global_CCD_pose_v1.json`、B4b 109例 native 索引与原始 B3 p/d，先验证哈希；本任务没有运行原生追迹。姿态上限40组，固定上游处方、f275、有限镜口、CCD格式和单臂统一roll/平移。

几何净空使用共享已审模块 `review/B4c_local_envelope_kernel_v1.py`，该模块按109个已哈希输入评估17节点完整芯缘/NA缘样本的凸包下界；最终候选再输出5/9/17层级和点距见证。最终逐射线映射用 `review/B4c_independent_world_plane_v1.py`，对每个case保留native来源哈希、科学权重、控制点、后焦方向、局部像元坐标、世界CCD平面/轴、镜口及CCD有效掩码。两个模块的 SHA-256 记录在 `results/B4c_frozen_input_hashes_v1.json`。

环境：本地 `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`；NumPy/SciPy。随机种子：20261117。输出：`results/B4c_pose_search_history_v3.json`、`results/B4c_final_pose_v3.json`、`results/B4c_final_gap_levels_v3.json`、`results/B4c_final_mapped_index_v3.json` 与109个 `raw/B4c_final_*_v3.npz`。

验证：冻结输入哈希通过；11项解析几何控制通过；native回归OAP命中最大差0 mm，CCD局部坐标最大差约2.45e-13 mm；父线程独立局部标量审查109/109通过，并独立复核5/9/17级净空。科学结论仅为有限离散样本的参考相机平面结果，不代表真实镜头、连续全带、PSF/像元积分或绝对效率验收。
