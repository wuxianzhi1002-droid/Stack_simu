# 交付索引

结论：前向CCD与功率账目有限通过；五路提取未通过。所有链接为本任务实际文件，不能把失败谱图作为合格测量结果。

- [全带五纤二维CCD](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/figures/ccd_science0025_v2_five_fiber_log.png)
- [实际像元范围裁图](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/figures/ccd_science0025_v2_track_crop_v2.png)
- [五路正式恢复谱（包含失败尖峰）](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/figures/extracted_science0025_v6_five_panel.png)
- [输入/恢复和误差](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/figures/posthoc_truth_error_science0025_v2.png)
- [执行复现说明](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/REPRODUCE.md)
- [源码：盲提取](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/extract_simultaneous_ccd_v6.py)
- [源码：前向CCD](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/render_science_ccd_v2.py)
- [纠错后功率/坐标元数据](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/checkpoints/power_metadata_layout_audit_v2.json)
- [最终执行文件清单](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/checkpoints/final_manifest_v3.json)
- [光纤1，200–600nm、40000行CSV](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/calibration/extracted_fiber1_science0025_v6.csv)
- [光纤2，200–600nm、40000行CSV](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/calibration/extracted_fiber2_science0025_v6.csv)
- [光纤3，200–600nm、40000行CSV](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/calibration/extracted_fiber3_science0025_v6.csv)
- [光纤4，200–600nm、40000行CSV](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/calibration/extracted_fiber4_science0025_v6.csv)
- [光纤5，200–600nm、40000行CSV](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/calibration/extracted_fiber5_science0025_v6.csv)
- [五路失败谱，两种参考功率标度NPZ](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/five_fiber_failed_spectra_two_scales_v1.npz)
- [光纤1两种标度CSV（失败结果）](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/fiber1_failed_spectrum_two_scales_v1.csv)
- [光纤2两种标度CSV（失败结果）](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/fiber2_failed_spectrum_two_scales_v1.csv)
- [光纤3两种标度CSV（失败结果）](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/fiber3_failed_spectrum_two_scales_v1.csv)
- [光纤4两种标度CSV（失败结果）](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/fiber4_failed_spectrum_two_scales_v1.csv)
- [光纤5两种标度CSV（失败结果）](../../../work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/fiber5_failed_spectrum_two_scales_v1.csv)

CSV的PSD单位W/nm，单元功率W/bin=.01nm×PSD；valid_flag只表示数值可求解门槛，不能当科学精度通过。入口参考功率由纤端回推谱乘已知入口因子得到，独立flat输入1e−12 W/nm以运行checkpoint为准。

独立审查代码/数据位置：`work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/`，其中independent_spectral_error_summary_v1.csv汇总正式主谱和细档标记的全部误差。
