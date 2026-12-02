# B4b 复现说明

任务：`TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / B4b_ONLY`。固定相机 `f=275 mm`，不更改上游结构与 optics。执行器目录：`executor/b4b/`。

## 输入与范围

- 冻结输入及 B4a/B3 原始结果按 `results/B4b_target_case_index_v3.json` 中每个 case 的 `B2_raw`、`original_B3_native_raw` 标识。
- 85 个目标为 5/9/17 局部波长节点；此交付复用既有 B2/B3 原生输出，不重跑光线追迹。
- 相机帧：`results/B4b_fixed_camera_frame_f275_v1.json`。

## 已保存的实际代码

- `run_b4b_native_refinement_v1.py`：既有细化原生追迹生产脚本。
- `reproject_b4b_camera_f275_v2.py` 与 `reproject_base39_f275_v1.py`：既有相机坐标映射脚本。
- `analyze_b4b_nested_v1.py`：既有局部间隙分析脚本。
- `results/B4b_native_point_pair_witnesses_v1.json`：本次最小交付使用的确定性见证抽取结果。

本轮只做文件/JSON/哈希核验并写说明与 manifest；未重新运行仿真或上述分析脚本。脚本执行环境以本任务已有日志/父线程记录为准；本说明不补造命令或依赖版本。

## 验证状态

- L1：85/85 索引条目字段完整，85 个最终映射 raw 存在且 SHA-256 匹配；点对均标记同一相机帧、镜口有效且 CCD 内。
- 有限几何证据：两组记录射线间距低于 2 px；皆为零权重 geometry-control rays。
- 未验证：连续全波长、非零权重科学信号串扰阈值、PSF/LSF、像素积分、系统效率和总体验收。
