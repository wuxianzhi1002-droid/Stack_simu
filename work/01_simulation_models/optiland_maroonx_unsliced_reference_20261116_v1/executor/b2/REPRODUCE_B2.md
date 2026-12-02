# REPRODUCE_B2

工作目录：`D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu`。Python环境绝对路径：`D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu/work/06_environment/open_optics_validation_20261001/Scripts/python.exe`，运行参数 `-B -X utf8`。Optiland 0.6.2；其余环境版本见项目venv。串行、无GPU、无随机数、无依赖安装。

冻结 seed40 参数副本：`stageB_b2_parameters_v1.json`。唯一几何修改为 fold 半口径180×10mm并声明30mm背板；面中心/法线/focus与其他器件不动，完整实体位姿定义见 `fixed_geometry_entities_v2.json`。v1保留为历史版本；v2明确两个OAP背面壳层为 `z_sag(x,y)-30 mm <= z <= z_sag(x,y)`，平面echelle/fold背板仍为 `0 <= local normal depth <= 30 mm`；这只是与独立实体审计一致的元数据修正，不改raw或trace。物理source每case 32×(48接受+48拒绝)×5=15360；control每纤(中心+32芯缘)×(角中心+48接受NA缘)=1617，合计8085，零功率但以非零trace intensity参与几何。

实际runner：`run_b2_upstream_pilot_v5.py`。source-only审查：`audit_b2_source_v1.py`。固定33 case完整清单：`case_list_v1.json`；逐case执行日志与恢复点：`logs/`和`checkpoints/progress_v5.json`。成功每case输出 `results/B2_*_v5.npz/.json`。摘要及extent表由 `finalize_b2_summary_v1.py`生成。

示例命令：
```powershell
& "D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu/work/06_environment/open_optics_validation_20261001/Scripts/python.exe" -B -X utf8 -m py_compile "work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/b2/run_b2_upstream_pilot_v5.py"
& "D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu/work/06_environment/open_optics_validation_20261001/Scripts/python.exe" -B -X utf8 "work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/b2/audit_b2_source_v1.py"
& "D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu/work/06_environment/open_optics_validation_20261001/Scripts/python.exe" -B -X utf8 "work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/b2/run_b2_upstream_pilot_v5.py" --case-id fsr_m41_lo --wavelength 591.891889820279 --order 41
& "D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu/work/06_environment/open_optics_validation_20261001/Scripts/python.exe" -B -X utf8 "work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/b2/finalize_b2_summary_v1.py"
```

复现会在同目录使用case输出名；保护已交付数据时，先把B2 executor复制到新的隔离输出目录，并确认空结果目录。父线程提供并实际执行的独立证据：`review/B2_case_catalog_audit_v1.json`、`review/B2_all33_native_body_pupil_audit_v1.json`。验证限有限B2几何pilot；不是连续全带、CCD、PSF或分辨率验收。
