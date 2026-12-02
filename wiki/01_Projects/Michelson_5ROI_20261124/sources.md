# 本任务来源

- `wiki/04_Experiments/OAP_Corrected_Fullband_Inverse_20261021.md`：冻结场、模型、旧失败门与来源总览。
- `wiki/04_Experiments/OAP_Real_Reflection_Field_Validation_20261021.md`：ZMX、真实反射与采样限制。
- `wiki/04_Experiments/Commercial_Optical_Train_20261020.md`：旧光路及取光回程遗漏。
- `work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data/`：映射场和各源模式。
- `work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/`：冻结配置、执行源码和物理方程依赖。
- `work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/geometry_05/real_reflection.zmx`：原科学模型。
- `work/02_analysis_code/michelson_5roi_20261124_v1/`：本次控制源码及复现说明。

- `work/04_results_and_datasets/michelson_5roi_20261124_v1/return_geometry_03/geometry.json`：固定1 m P0首光线及一级鬼像；`p0_audit_01/`、`p0_audit_02/`：新增回程传播局部审计，不是系统资格。

- [Thorlabs 历史 UM22-200 产品参数](https://www.thorlabs.com/catalogpages/Obsolete/2015/M22L02.PDF)：纤芯、包层、涂覆、NA 与3 mm护套；历史文件不证明当前供应。
- [Edmund UV 平板分束器](https://www.edmundoptics.com/p/50r50t-50-x-50mm-uv-plate-beamsplitter/8393/)：产品标称优化250–450 nm，不能外推200–600 nm复数镀膜。
- [Edmund 镜面镀膜技术说明](https://www.edmundoptics.com/knowledge-center/application-notes/optics/metallic-mirror-coatings/)：紫外增强铝适用描述，不提供本模拟所需完整复数 r/t。
- `work/04_results_and_datasets/michelson_5roi_20261124_v1/optiland_michelson_02/`、`optiland_michelson_03/`、`scan_phase_audit_01/`、`ghost_tail_audit_01/`：本阶段几何、固定面相位和鬼像局部数值证据。

- `work/04_results_and_datasets/michelson_5roi_20261124_v1/zoom_fft_verify_01/`、`zoom_and_ghost_bounds_01/`、`optiland_reflective_relay_03/`、`p1_fiber_prototype_02/`：本轮局部数值与实体镜几何证据，非全系统结果。

- `work/04_results_and_datasets/michelson_5roi_20261124_v1/folded_plate_mapping_02/`、`fiber_400_folded_02/`、`fast_lct_400_04/`：本阶段固定布局、单模式工作级传播及快模型失败证据。

- 2026-11-24 五路 FTS：`work/02_analysis_code/michelson_5roi_20261124_v1/` 与 `work/04_results_and_datasets/michelson_5roi_20261124_v1/`：16 mm P0、实际近似光学 Gram、批次及独立检查；局部工程证据，历史上游未收敛。

- 2026-11-25 阶段1：`wiki/04_Experiments/Michelson_FTS_Stage1_20261125.md`，91个受控单色节点、实际场有限锚点、大角/双线/OPD及哈希证据；范围与上游未收敛限制见报告。

- 阶段一补图：`work/02_analysis_code/michelson_5roi_20261124_v1/goal1_optiland_native_figures_v4.py` 与 `goal1_review_spectra_interferograms_v4.py`，其输入和完整哈希见 `work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_optiland_native_final_04/figure_manifest.json` 与 `goal1_review_spectra_interferograms_03/report.json`；用于图形复现和数据溯源。

- 统一全光路渲染及核验来源：`work/02_analysis_code/michelson_5roi_20261124_v1/goal1_optical_continuous_3d_v5.py`；输入及图哈希、逐面追迹记录见 `work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_optical_continuous_3d_04/report.json`。

- 阶段二GPU生产脚本与运行：`work/02_analysis_code/michelson_5roi_gpu_20261125_v1/REPRODUCE.md`；冻结及代表对照 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/freeze_01/manifest.json`、`gram_cpu_gpu_audit_01/report.json`。

- 阶段二实际UV留出、源权重边缘与下游代码/哈希：`work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/holdout_201_local_02/report.json`、`uv_boundary_compare_01/report.json`；复现为 `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/REPRODUCE.md`。

- 阶段二后处理依赖作业启动快照/哈希：`work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/postproduction_setup_03/`；实际代码和复现 `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/REPRODUCE.md`。

- 阶段二全带工程结果及验证：`wiki/04_Experiments/Michelson_FTS_Stage2_20261125.md`；输出、模式归档和本地SHA清单 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/final_integrity_01/manifest.json`。

- 阶段二最终交付逐文件哈希 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/final_integrity_02/manifest.json`，661项。

- 阶段二最终完整SHA清单：`work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/final_integrity_03/manifest.json`，684项；替代先前清单快照。

- 阶段二最终完整SHA清单及旧raw对照：`work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/final_integrity_04/manifest.json`，691项；旧源 `work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/collection_20261021_111120/output/fullband_job_stream01/fullband_GH5.npz`。

- 样品位于固定臂的五路光路图及绘图源文件见 `work/04_results_and_datasets/michelson_sample_arm_layout_20261128_v1/`，对应 2026-11-28 理论方案。
