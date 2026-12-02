# 独立审查复现

根目录执行。只读缓存raw，无新追迹。Python3.12/NumPy1.26.4/Matplotlib；使用work/06_environment/open_optics_validation_20261001/Scripts/python.exe，-B -X utf8，OPENBLAS_NUM_THREADS=1。无随机数。实际执行命令参数：

    work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1/review/audit_m1_native_v1.py --mode formal
    work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1/review/audit_m1_native_v1.py --mode virtual
    work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1/review/audit_m01_and_boundary_v3.py
    work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1/review/check_snell_grating_v1.py
    work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1/review/audit_local96_v1.py
    work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1/review/audit_tables_v1.py
    work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1/review/draw_geometry_review_v2.py
    work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1/review/finalize_review_v1.py ../manifest_M1_v1.json

旧audit_m01_and_boundary_v1/v2保存失败的路径/JSON标量错误版本；成功版本v3。图v2改善显示抽样，不改数据。结果有限L2几何/账目审查，不是连续最小尺寸/真实仪器分辨率认证。
