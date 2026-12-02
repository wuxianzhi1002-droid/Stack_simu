# B4c 状态：READY_FOR_PARENT_REVIEW

冻结候选的有限离散几何检查达到2 px局部净空门槛，父线程已完成独立局部标量复核。此状态只覆盖当前参考相机平面、冻结处方及109个输入case；不代表真实相机镜头、连续全带/全源收敛、PSF/像元积分分辨率或绝对效率通过。

- 候选姿态：见 `results/B4c_final_pose_v3.json`；红臂 δ=0.2087983455 mm、dz/dx=-0.0054469058、dz/dy=0.0009755994；蓝臂保持零姿态。
- 独立5/9/17节点净空与9→17变化、working-F：见 `results/B4c_final_status_summary_v4.json`。
- 109/109逐case世界坐标/来源/全权重/有限口径复核：`review/B4c_camera109_local_scalar_audit_v1.json`。
- 最终姿态独立5/9/17复核：`review/B4c_final_pose_gap_levels_independent_v2.json`。
- 搜索history、映射索引与全部raw均按v3保留；较早错误坐标实现/修正尝试也保留，不用作最终证据。
- 最终可复现路径：`REPRODUCE_B4c.md`。
