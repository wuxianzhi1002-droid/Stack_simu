当前唯一任务 TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / C1b_NATIVE_ONLY；非旧M1/三路线/COMSOL。父已完成C1a及UV121的审查：255+旧pilot+14局部新lambda去重350，source/native/CCD/实体/F2全通过；m121补17点后121/122下界2.89012，9→17变化0，全级次混合最坏2.22552px（120/121粗邻对），满足2px有限初筛门槛。现在明确授权C1b规则全17节点native核，尚不授权CCD后处理、源角密度改变、PSF/镜片设计或旧任务。

冻结配置 dispatch/stage_C1B_full17_native_v1.json：1445 case-arm=蓝54级x17+红31级x17，83不同echelle级次，339个精确已审source复用、1106个待新native。source全23445/core200um/NA.22/M3.342/fcol1082.514等全部不变；实际相机参数后续仍f275蓝平面/红固定tilt，不因新样本对准任何lambda/order/fiber。不改光栅/反射面/grism/元件口径，不删不利source/control。

本次唯一输出 executor/c1b_full17/，所有旧数据/代码只读。父已保存实际完整runner review/run_C1b_full17_native_v1.py，SHA256=6d0e226ae7c644f5b5d42449a8a5db9012f580baa1759a77c67a3f855b47d35a，语法已检查但尚未执行。源码以受审B2/B3模块作内存IO重定向，单进程串行；每个新case通过纯native解析物理/source/body检查后写完整index/checkpoint，实际每次B2/B3调用开始/完成均追加component_execution_history，防止smoke重复计数。旧target引用原native+mapped hash，不重算或改写。已有完整新case按同target/参数/hash恢复；缺失B2/B3部件才计算。所有raw永不覆盖，元数据checkpoint原子写入。

请先核实task/cwd（D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu）/script/config/hash和无同任务写进程，直接执行以下命令，不重写runner，不临时内联造新科学逻辑：
work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/run_C1b_full17_native_v1.py

这是一批明显更长的本地任务。tool返回session后请持续等待同一进程，不重复启动；每25目标有短进度。可用30-60秒poll收取有变化输出，避免每秒轮询或输出大矩阵；不得因长期等待/上下文整理恢复旧M1。父线程也将监控checkpoint并同步只读抽/分批审查。若聊天上下文不足，先读本提示和currentC1b_progress，不切任务、不重复提交。任何native失败/异常保存原始与checkpoint后停待父审，不放宽条件。若看到STOP_AFTER_CASE.flag，仅在当前case结束后退出，不触碰其他进程。

完成1445后，只读核对唯一target和hash、保存最小执行命令/环境/实际执行记录引用的REPRO，回复native_summary/index/progress/runner与run manifest路径后停止；不开始CCD/谱迹/源角conv。source标签、真实镜片/PSF/绝对效率/0.04nm仍未验收，native exit0只表示本批执行及所列检查，不代表完整仪器通过。最终首行必须上述taskID/C1b_NATIVE。