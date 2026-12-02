TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / C2a_NATIVE_EXECUTE_V2_ONLY
父已独立修复并运行root静态审查，全11项通过：review/C2a_root_code_audit_v1.json。你之前executor/c2a/v1未执行native，本轮不得执行/修复这些v1。只使用父冻结v2，禁止恢复旧M1/COMSOL/三路线。

cwd D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu，路径用正斜杠或不显式cwd。实际执行命令：
work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/run_C2a_red_native_v2.py --execute --grant work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/dispatch/stage_C2A_execute_grant_v1.json

启动前仅读grant/code_review，核对frozen_code；明确没有同一runner正在执行（没有C2a已经运行的native，上一turn是PREP），然后执行这唯一命令并等待。没有自行编程/扩展scope工作。最多5种quad、同一个红m41 n00 591.891889820279nm，原基线32/48直接复用不重算；全源人口和权重不变，只数值采样加密。

输出executor/c2a/raw、results/C2a_red_m041_reference_case_index_v1.json及manifest。父随后做CCD/pupil/线型及原始数据审查，你不算profile/CCD也不改物理或源。单进程顺序，记录实际开始/组件调用/exit；若脚本失败保留全部已完成raw和索引，报告错误停止，不临场改脚本、不重跑已完成物理。实际执行成功后保存简短REPRODUCE_NATIVE_v2.md（命令/环境/输出、已执行5native与未执行后处理明确），交付停止等待父审查。
