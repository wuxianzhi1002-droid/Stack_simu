# 阶段0复现说明

Windows，本地 COMSOL 6.3.0.290 Ray Optics；Python 3 和 NumPy。切换到本目录后执行 `python run_stage0_minimal.py`，再执行 `python run_stage0_reopen_v2.py` 和 `python freeze_prescription_v1.py`；请在新目录中执行，避免覆盖本次证据。前两条脚本分别记录每个命令的参数、退出码、耗时、stdout、stderr和COMSOL日志；每个批处理最多4核。冻结脚本只读取指定现有Optiland输入文件，不运行其模型，零随机性。

输出：配置、求解与重开独立 MPH；命令记录；新建模型源码/编译结果；输入SHA清单；机器处方；坐标说明；阶段清单。`stage0_reopen_stdout.log`是首次重开审计：COMSOL返回519槽位，19个活动光线和500个未使用槽位；首版把未使用槽位误判nonfinite，COMSOL批处理仍给退出码0，故不能仅依赖退出码。修正的 `stage0_reopen_v2_stdout.log` 检查19条起终点均有限、其余500槽位未启用，并输出 REOPEN_AUDIT_OK；`stage0_reopen_v2_comsol.log`未报告错误。本测试不提供真实光学元件、相机或数值一致性验证。

冻结脚本首轮由工具直接运行，`stage0_freeze_stdout.log` 是根据工具回显整理的非逐字转录，stderr文件反映工具未报告stderr；它们不是原始重定向字节。重放时可自行重定向保留原始输出。
