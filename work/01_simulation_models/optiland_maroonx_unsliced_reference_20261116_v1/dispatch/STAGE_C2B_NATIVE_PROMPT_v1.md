TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / C2b_NATIVE_ONLY
父已完成C2a5例实际独立raw/source/body/CCD/pupil/profile审查，均通过几何；metadata补审30项hash和B2/B3各一次通过。红591.89的参考线宽仍约.05nm。source64→128稳定但32→64失败；angle96→192仍最大2.346%超过2%，因此按冻结阈值继续缺少的4档：core256/angle48、core32/angle384、core32/angle768、joint256/768。不改任何物理，不重跑旧9/5或基线。

仅执行父保存的review/run_C2b_red_native_v1.py（沿用已审v2 B2/B3适配器；只是cfg/新输出/循环4档/manifest grant绝对路径，修复之前归档错误）。实际命令：
work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/run_C2b_red_native_v1.py --execute --grant work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/dispatch/stage_C2B_execute_grant_v1.json

cwd D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu，用正斜杠路径。先确认grant代码hash，未有该runner，执行唯一单进程命令后等待。最高joint2,954,245完整源记录，父核实本机可用RAM约18.25GiB；不要并行或重复提交。输出executor/c2b。你不编程、不跑profile/CCD、不改source/NA/相机/结构/阈值，不恢复旧任务。
失败保留所有raw/索引，报告停止，不临场改脚本。成功保存实际复现命令/环境/exit/输出清单后停止，交父独立审查。
