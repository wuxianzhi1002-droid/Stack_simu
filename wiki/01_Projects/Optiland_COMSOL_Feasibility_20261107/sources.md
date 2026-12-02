# Sources

2026-11-07核查。仅使用当前Optiland处方/实际输出及COMSOL官方功能文档，不采用COMSOL线程既有模型。

## 本地证据
- work/01_simulation_models/optiland_paper_camera_20261106_v1/optical_geometry.json：实际镜面、CCD三维姿态与处方，SHA7cb34d35...。
- work/01_simulation_models/optiland_paper_camera_20261106_v1/build_camera_model.py：20×30μm狭缝、−15°旋转、理想fcol角度边界、相机及detector_xy坐标。
- work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1/build_prism_model.py：CaF2色散、棱镜两面的位置与方向。
- work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1/project_grating_interaction.py：项目光栅反射方向约定。
- work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json：54.49线/mm、55°棱镜和全局矢量；其中早期狭缝默认值不能覆盖活动处方。
- work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/material_caf2_2014.json：当前四项Sellmeier及单位。
- work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/native_anchor_summary.json：1496基础波长核、4704光线与插值验证。
- work/01_simulation_models/optiland_uniform_spectrum_20261106_v1/final_config.json、energy_budget_uniform_step0025.json、final_manifest.json：当前均匀输入、人工响应、读出、160046积分单元、理想额外损耗0与L2参考统计。
- wiki/01_Projects/Optiland_Uniform_Spectrum_20261106/REVIEW_REPORT.md：旧Optiland限定L2及尚未收敛的范围。
- wiki/01_Projects/Optiland_COMSOL_Feasibility_20261107/EVIDENCE.md：本轮实际只读参数/哈希检查代码及输出。

## 线程
- local/01a1a58e-314b-7e03-85de-1bb93f8347c2：已read_thread读取最近4turn，仅确认所引上下文，未打开/复用其模型。

## COMSOL 6.3官方功能
- https://doc.comsol.com/6.3/doc/com.comsol.help.roptics/roptics_ug_optics.6.32.html ：Grating三维方向与阶次。
- https://doc.comsol.com/6.3/doc/com.comsol.help.roptics/roptics_ug_optics.6.33.html ：指定整数阶次及R/T。
- https://doc.comsol.com/6.3/doc/com.comsol.help.roptics/roptics_ug_optics.6.21.html ：源位置/方向/真空波长/辅助量数据文件。
- https://doc.comsol.com/6.3/doc/com.comsol.help.comsol/comsol_ref_geometry.23.051.html ：Parametric Surface及B-spline近似容差。
- https://doc.comsol.com/6.3/doc/com.comsol.help.roptics/roptics_ug_modeling.5.42.html ：Ray Detector变量，不能等同完整CCD。
- https://doc.comsol.com/6.3/doc/com.comsol.help.models.roptics.diffraction_grating/diffraction_grating.html ：微单元波动效率到宏观光线的分层建模。
- https://www.comsol.com/model/cross-grating-%C3%89chelle-spectrograph-76151 ：双周期CrossGrating结构说明与Ray Optics产品范围，仅参考功能，不使用案例处方。
