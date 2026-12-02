# C2a Native v2 执行记录

任务：TASK_OPTILAND_MAROONX_UNSLICED_20261116_01；范围：C2a_NATIVE_EXECUTE_V2_ONLY。

## 实际命令

`work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/run_C2a_red_native_v2.py --execute --grant work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/dispatch/stage_C2A_execute_grant_v1.json`

运行环境：Python/NumPy/SciPy/Optiland `3.12.4 1.26.4 1.13.1 0.6.1`。

## native结果

5/5个m41红端591.891889820279nm case已完成；每个case的独立原始审计checker均passed。具体源行数、各B2/B3 raw路径和sha256见`results/C2a_red_m041_reference_case_index_v1.json`。

进度checkpoint：`checkpoints/C2a_progress_v1.json`（NATIVE_COMPLETE，5/5）。组件开始/完成事件：`logs/C2a_component_execution_history_v1.jsonl`。

脚本完成native loop后在最终manifest写入时以exit code 1结束，错误为相对grant路径调用relative_to(repo root)失败。五个case raw、index与完成checkpoint均已存在；本轮未修改脚本、未重跑native、未生成最终manifest。

没有执行相机/CCD后处理、pupil/reference line审查或全带计算。等待父线程独立审查。
