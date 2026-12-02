# 复现

仓库根目录，本机 Windows、Python 3.12.4、NumPy 1.26.4、SciPy 1.13.1、Optiland 0.6.2；输入和代码哈希见结果目录。无随机数、无远端。输出为本任务固定目录，重跑会覆盖本任务同名结果，原固定几何和冻结资料只读。

```powershell
$py='.\work\06_environment\open_optics_validation_20261001\Scripts\python.exe'
& $py -B -X utf8 work/02_analysis_code/michelson_sample_arm_13paths_20261130_v1/trace_13.py
& $py -B -X utf8 work/02_analysis_code/michelson_sample_arm_13paths_20261130_v1/trace_uv_holdout.py
& $py -B -X utf8 work/02_analysis_code/michelson_sample_arm_13paths_20261130_v1/evaluate_13.py
& $py -B -X utf8 work/02_analysis_code/michelson_sample_arm_13paths_20261130_v1/evaluate_13_v2.py
& $py -B -X utf8 work/02_analysis_code/michelson_sample_arm_13paths_20261130_v1/verify_13.py
& $py -B -X utf8 work/02_analysis_code/michelson_sample_arm_13paths_20261130_v1/common_gls.py
```

版本、判定和限制详见 `wiki/01_Projects/Michelson_Sample_Arm_13Paths_20261130/第一阶段报告.md`。
