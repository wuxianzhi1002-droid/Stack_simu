TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / C2c_NATIVE_ONLY
父审查后仅补最后一个角向条件：红591.891889820279nm m41、core32_angle1536，共745125源记录。芯面已2轮稳定；角192→384变化2.2488%未过，384→768变化.2293%已过，所以必须再看768→1536。禁止放宽2%或重跑旧case。

唯一实际命令：
work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/run_C2c_red_native_v1.py --execute --grant work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/dispatch/stage_C2C_execute_grant_v1.json

cwd D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu。只核对grant/frozen_code后执行一次、单worker，等待完成/失败；不编程/改物理/源NA/尺寸/相机/阈值，不恢复旧任务，不做CCD/profile。新输出executor/c2c，仍同一已审v2 B2/B3函数。缺失文件才补、保留失败raw；有错报告停止不现场修改。成功保存简短实际REPRO与exit/清单后停止交父审查。
