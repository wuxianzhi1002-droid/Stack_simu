# TASK_STATE — TASK_OPTILAND_SPECTRUM_CLOSED_LOOP_20261106_01

## 目标
在冻结 Optiland 相机处方上完成已知输入谱 → 合成单张 CCD → 平场响应 → 盲二维标定提取 → 恢复输入等效光谱闭环。当前产物均为合成仿真，不是相机实测。

## 当前阶段
88级原生几何核锚点完成；标定已拟合并留出校核；修复版全带 science/flat CCD 与能量账目已生成，待根线程审阅。尚未完成采样收敛及盲提取。

## 当前可用结果
- 代码：`work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/run_calibration_ccd_v2.py`，SHA256 `92b1341c02292bcee4b4ef4d92cf7691540f86b630c8149f515b020b4012dfc1`；复现说明 `REPRODUCE_STAGE1.md`。
- 帧标签：`phys_v2step001`，连续谱步长0.01nm，谱线32点高斯积分，共21条合成谱线。
- 3阶标定 88级；每级9×5拟合、8×5留出；最坏波长RMS 1.9803e-7nm、最大绝对误差4.1694e-7nm。
- Science CCD 2048²，全部有限；像元功率和1.2220390069244e-10W，预计电子总数20420396.137514。独立理想值20420396.133874，差0.00364电子。像元隐含有效波长范围200.00498–599.99500nm。
- 输入功率4.8073239552882e-10W；flat沉积功率1.0000000000000e-10W；science/flat能量残差约5.2e-25W/2.6e-25W。
- 0.05/0.01nm像元图案仍有明显差异；0.01nm仅阶段审查帧，不能称空间像元积分收敛。
- 旧v1错误数组未删除，见`historical_failed_render_status.json`，不可用于电子数审查。

## 下一步
1. 根线程审阅此阶段原始 science/flat NPZ、映射和预算。
2. 按审查意见加密连续谱像元沉积并记录图像收敛；无需重跑Optiland。
3. 实现仅接收合并CCD、标定、独立平场响应和设置的提取器；做边界线/双线/全带恢复指标。
4. 完成图表、manifest、最终复现说明和交付。

## 关键文档
- 方案：`wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106/HANDOFF.md`
- 状态：`wiki/01_Projects/Optiland_Spectrum_Closed_Loop_Model_20261106/TASK_STATE.md`
- 日志和来源：本目录`log.md`、`sources.md`
