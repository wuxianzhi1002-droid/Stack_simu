# COMSOL 阶梯光栅光谱仪：最终交付入口

任务 `TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01`。阶段0–4经独立审查，当前完成最终归档，**等待最终原生重开审查**。原始模型、缓存、日志和结果保留在原目录。

## 一页入口

- [原生完整光路配置](stage1/stage1_full_400nm_config_v3.mph)：科学源 4704 条，400 nm、m=65 的模型配置。
- [400 nm 求解模型](stage1/stage1_full_400nm_solved_v3.mph)：单案例求解结果。
- [m=88 原生代表解](stage2/stage2_order_88_attempt01_representative_v4.mph)：297.4727527934664 nm，5184 条＝4704 科学+480 标定。对应 [Java](stage2/Stage2Order088A01V4.java)、[原始日志](stage2/order_088_v4_attempt01_stdout.log)、[缓存](stage2/order_088_native_v4p3.npz) 和 [运行参数](stage2/order_088_v4_attempt01_run.json)。
- [88级代表模型及日志完整索引](native_representatives_index_v1.csv)：均是单波长代表解；全带由逐级缓存、插值和独立提取组成，任何单个 `.mph` 都不是全带CCD的原生求解。
- [COMSOL 波长标定](stage2/wavelength_solution.json) · [几何像元归属](stage3/comsol_geometry_calibration_v1.npz) · [独立平场](stage3/flat_frame_v1.npz) · [提取映射](stage3/comsol_pixel_transfer_v1.npz)。
- 均匀谱：[CCD帧](stage3/science_frame_fine_v1.npz)、[恢复光谱 W/nm 与 W/bin](stage3/recovered_uniform_v1.csv)、[残差图](stage3/uniform_recovery_residual_v1.png)。
- 21线：[CCD帧含 W/像元、电子、ADU](stage4/science_ccd_stage4_v1.npz)、[CCD图](21line_full_ccd_v1.png)、[全带光谱CSV，含 W/nm 与 W/bin](stage4/recovered_spectrum_stage4_v1.csv)、[全带光谱图](21line_full_spectrum_v1.png)、[局部线形图](stage4/local_line_comparisons_v1.png)、[按级次与波长展开图](stage4/wavelength_rectified_orders_v1.png)。后者只展示588nm局部提取贡献，不是全带CCD重映射。
- [最终逐线双求解器比较](stage4/fine_final_comparison_v1.csv) · [双线峰谷数据](stage4/doublet_fine_peak_valley_v1.json) · [双线峰谷图](doublet_peak_valley_v1.png) · [局部收敛](stage4/fine_refinement_metrics_v1.csv) · [自适应收敛](stage4/fine_adaptive_metrics_v1.csv)。
- [最终逐文件清单](final_manifest.json) · [详细复现](REPRODUCE_FINAL.md) · [最终结果汇总](FINAL_REPORT.md)。

## 冻结的有效参数

| 项目 | 设置 |
|---|---|
| 计算波段与级次 | 200–600 nm；m=44–131，88级；半开FSR唯一分配 |
| 光栅与交叉色散 | 反射光栅 54.49 线/mm；CaF₂ 棱镜 55°；具体三维姿态取冻结处方 |
| 狭缝、瞳 | 20 × 30 µm、旋转 −15° 一次；25 mm光瞳；49 × 96 加权光线 |
| 相机、探测面 | 精确二次离轴镜、圆孔半径34 mm；CCD 2048²，13.5 µm 像元，有效边长27.648 mm |
| 合成探测器 | QE 0.8、曝光0.1 s、增益2 e/ADU、偏置100 ADU、暗电流0.02 e/pixel/s、读噪3 e RMS |
| 计算假设 | 合成η一次；几何光学；无随机噪声；面积分配、独立平场；不归一化丢失射线 |

0.04 nm 双线在该模型下仍为单峰；588.389 nm 孤立线最细档宽约0.06651 nm。**当前不满足全带 0.04 nm 分辨率。** 细输出 bin 并非光学分辨率。

## 在 COMSOL 图形界面重新查看

使用 COMSOL Multiphysics 6.3 和 Geometrical Optics / Ray Optics 许可，打开上述代表 `.mph`。在组件1查看几何和 Geometrical Optics（`gop`）；在结果选择已存射线数据集查看光路。m=88 文件是 case 8 的已求解单色案例。若模型提示释放数据源路径，检查 `gop/relfile` 指向 [5184 条组合源](stage2/stage2_source_combined_v1.txt)，并按本机路径重新导入；已有解的查看无需重新计算。

若要建立新的单色计算，先另存副本；在全局参数中设 `lambda_ref=<波长>[nm]`，在 `gop/grat1/dfo1` 设置衍射级次 `mg`，并在 `gop/relfile` 同时确保 `lambda0vals=lambda_ref`、源文件与所需科学/标定射线一致；修改后重新导入、计算 `std1`。棱镜折射率也由 `lambda_ref` 驱动。需核实实际 `gop.lambda0` 与目标一致，不能只改材料波长。原始目录不覆盖。

仅需重新查看保存结果时不要启动求解。四核串行命令和独立运行目录要求见 [详细复现](REPRODUCE_FINAL.md)。
