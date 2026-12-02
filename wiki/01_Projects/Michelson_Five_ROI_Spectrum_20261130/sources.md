# 来源

- `wiki/01_Projects/Michelson_Five_ROI_Fringe_20261130/报告.md`：第一阶段限定工程模型与假设。
- `wiki/01_Projects/Michelson_Sample_Arm_Optiland_20261128/验证规划.md`：阶段目标与验收范围。
- `work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/`：双边扫描与独立审核源码及复现说明。
- `work/04_results_and_datasets/michelson_five_roi_spectrum_20261130_v1/`：扫描、各项审核表、曲线和额外镜位追迹。
- `work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1/` 与 `work/04_results_and_datasets/michelson_five_roi_fringe_20261130_v1/`：固定几何、17 波长原始射线。
- `work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/frozen_snapshot/work/02_analysis_code/open_optics_validation_20261002/interfaces.py`：材料与膜系接口。
- `wiki/01_Projects/Michelson_Five_ROI_Spectrum_20261130/线型核验.md` 与 `谱噪声核验.md`：专项模拟、结果和限定。

- 两类结果的计算依据分别为 `work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/scan_motion_v2.py` 中相加的腔口、背板首返交叉项，以及同目录 `lines/line_check.py` 中由标准反射器与参考臂重叠得到的仪器响应。
