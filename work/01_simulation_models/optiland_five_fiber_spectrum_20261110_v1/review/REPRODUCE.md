# 独立审查复现

任务 TASK_OPTILAND_FIVE_FIBER_SPECTRUM_20261110_04。从仓库根目录执行，仅读取冻结输入与executor产物，不重新追迹、不改原始核/帧/谱。

本轮使用work/06_environment/open_optics_validation_20261001/Scripts/python.exe，Python3.12.4/NumPy1.26.4；执行线程使用其记录的Anaconda环境，详见executor/REPRODUCE.md。新审查代码无随机采样。所有输出在本review/或同任务wiki Markdown。

以下命令已实际执行；完整原生审查与留出不需因改归档元数据重跑。初次独立CCD检查bool_ JSON错误已修复后运行成功。

```powershell
$env:OPENBLAS_NUM_THREADS='4'
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/audit_native_kernel_v1.py
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/check_actual_renderer_linear_holdout_v1.py
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/compute_scalar_energy_reference_v1.py
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/check_rendered_ccd_v1.py coarse005_v2 science0025_v2
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/audit_extracted_spectra_v1.py science0025_v6
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/audit_extracted_spectra_v1.py amplitude_tagged0025_v6
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/audit_extracted_spectra_v1.py coarse005_v6
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/audit_extracted_spectra_v1.py amplitude_tagged005_v6
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/audit_forward_mixing_and_tagged_v1.py
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/export_review_spectra_scales_v1.py
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/check_final_manifest_v1.py final_manifest_v3.json
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/review/finalize_review_v1.py
```

实际检查结果见同目录*_audit*.json、spectra_audit_*.json与independent_final_manifest_v3_check.json。rejected_*是已否决首版的快照，不是正式科学输出。

L1运行及有限L2能量/几何一致性通过；五纤提取质量失败；无波动PSF、全带源瞳采样收敛或仪器分辨率L3结论。源数据功率标度与元数据已知缺陷详见FINAL_REVIEW。
