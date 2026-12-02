继续 TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01 的阶段1，用户在2026-11-08明确要求“继续”，原计划与逐阶段审查授权持续有效。上次turn 01a1b650-ec8d-71b1-a7e1-33bc95435336因使用额度中断，不是科研失败；不要恢复旧COMSOL官方/120级N-BK7任务，不启动阶段2。

先读根AGENTS、审查wiki PLAN/TASK_STATE、你当前TASK_STATE，并核实当前新任务目录和实际日志。保留所有旧版本，不改Optiland原始输入、阶段0文件、review/或本线程审查wiki。写入仍只在原新work目录及你的执行wiki。单COMSOL批处理最多4核；现有GUI PID19944不干扰。审查线程刚完成/正在完成独立读取 stage1_full_400nm_solved_v3.mph，稍后核对原生日志结果；请在恢复前确认无本任务批处理仍运行，勿重复提交。

当前可恢复证据（先检查，不重算未变化且已有完整成功标记的数据）：
1. 精确二次OAP+原生Wall圆孔条件的有效模型为 Stage1FullBenchmarkV3.java / stage1_full_400nm_config_v3.mph / stage1_full_400nm_solved_v3.mph；其他7lambda由Stage1FullCasesV2.java / full_case*_v2.mph和stage1_full_cases_v2_stdout.log给出。本线程review/audit_full_pilot_v2.py已独立核查8case共37632条终点，均过0.00135mm位置门槛，最大7.427637e-7mm（含float32原生参考精度）。588.2417/600nm既存order044精确原生anchor已读取核查；你后来补出的surface_native参考用于逐面记录，无需重算。
2. 已有8case容差收敛：Stage1ConvergenceV1.java、stage1_convergence_v1_stdout.log、stage1_convergence_comparison_v1.json及mph；原生角点：source_corner文件、Stage1CornerCasesV1.java、corner_cases日志、corner_comparison.json、原生Optiland corners NPZ。请核实成功标记/各case有效计数和真实门槛。
3. 逐面冻结诊断也已落盘：Stage1SurfaceStopsV1.java、stage1_surface_stops_v1_stdout.log（约17.8MB）、compare_stage1_surfaces_v1.py、stage1_surface_case0..7_v1.csv、stage1_surface_comparison_v1.json。请核实最后ALL_STOP_CASES_COMPLETE及32次停止诊断是否齐全；若已完整，不要重新做32次求解。
4. 此前圆形重参数化镜面在长波端出现大误差，失败基准必须保留；当前原生二次曲面+圆孔条件的数学等价构造不是改光学处方。请核实孔外诊断实际吸收/不反射/逃逸的分类，不能把空槽、未命中和真实被吸收混为一类。原生Wall条件Outside Disappear并不让方形支持面外的光线自动被吸收，应如实说明那部分miss镜面而继续传播的行为及其不贡献CCD的验证范围。

本轮只补齐阶段1剩余核查和交付：保存完整 stage1_manifest.json（精确源/模型/结果哈希、实际命令/版本/有效数/性能/状态）、STAGE1_REPRODUCE.md、执行wiki STAGE1_REPORT.md及TASK_STATE/sources/log。保留所有实际使用Java/Python、旧失败日志和正确版本链；COMSOL exit0不等于成功。说明逐面数据是独立stop-at-face诊断得到，哪些方向/法向为由原生交点推断，不能冒充直接导出法向。冻结物理相同，损失只按理想路径+明确权重统计，η仍后处理一次。

完成后停止，回报阶段1可供审查；本线程继续read_thread+原始数据核查，通过后另发阶段2。不要自行给其他线程发送消息。