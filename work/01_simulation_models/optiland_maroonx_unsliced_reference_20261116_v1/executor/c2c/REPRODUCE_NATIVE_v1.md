# C2c native 执行记录

任务：TASK_OPTILAND_MAROONX_UNSLICED_20261116_01；阶段：C2c_NATIVE_ONLY。

## 实际命令

`work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/run_C2c_red_native_v1.py --execute --grant work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/dispatch/stage_C2C_execute_grant_v1.json`

环境：Python 3.12.4、NumPy 1.26.4、SciPy 1.13.1、Optiland 0.6.2。此前交付回复写成0.6.1为文字误写，见下方勘误。

## 执行和输出

红端 m41、591.891889820279 nm，core32×angle1536（745,125源记录），native checker通过；运行器exit 0。

- 原始索引：`results/C2c_red_m041_reference_case_index_v1.json`
- native manifest：`results/C2c_native_manifest_v1.json`
- 原始B2/B3：`raw/`
- 组件事件：`logs/C2c_component_execution_history_v1.jsonl`
- 进度：`checkpoints/C2c_progress_v1.json`

manifest 10个文件哈希在本轮执行后核对匹配。未由执行线程进行CCD/profile后处理；父线程后续独立审查证据见`review/C2c_red_local_sampling_review_v1.json`及`review/final_reference_audit_manifest_v1.json`。


## 父线程最终审查结论（2026-11-17）

父线程完成 C1b/C2a/C2b/C2c 原始数据、哈希、native/source/body/CCD/pupil及局部线宽审查。红端 591.891889820279 nm 的芯面最后两轮相对线宽变化最大 1.4499% 与 0.8194%；角向最后两轮为 0.2293% 与 0.2018%，均满足连续两轮 2% 判据。联合 core256×angle768 的五纤参考线宽为 0.0501474、0.0507477、0.0515463、0.0523701、0.0530108 nm，仍大于 0.04 nm。因此当前冻结参考候选未达到线宽指标；C1b 几何有限通过不构成仪器资格化。结论仅限当前原生主光路与理想入口/参考相机及该红端收敛试验，不外推为全带资格或架构上限。

权威父审查：`review/CURRENT_REFERENCE_REVIEW_20261117_v1.md`、`review/C2c_red_local_sampling_review_v1.json`、`review/final_reference_audit_manifest_v1.json`。

## 环境版本勘误

本执行线程先前交付消息将 C2c 的 Optiland 版本写成 0.6.1，属于回复文字误写。父线程读取的实际 B3 原始 JSON 与同一执行环境 `importlib.metadata` 均记录 Optiland 0.6.2；以 0.6.2 为准。
