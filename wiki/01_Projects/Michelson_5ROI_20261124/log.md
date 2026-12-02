# 日志

## 2026-11-24
新建独立版本，核验93份场文件哈希与GH5权重，实核 Optiland 0.6.2；执行理想单色 FFT/直接离散和比较及400 nm 中心模式双偏振 RF 返回场接口控制。保存结果；未执行历史采样或源积分收敛门，未执行回程光路及系统性能仿真。

- 续算：93节点回程首光线、主支与一级鬼像几何及代数审计；计算400 nm中心模式矢量波场，传播pad1/2/4/8/16并审计。pad8→16中心复场差0.462%，仍未完成阶段A；失败版本、输出及限制见 TASK_STATE。

- 本轮：新增Optiland 3mm平板分束器及补偿双臂、93节点几何、固定面相位、400nm角谱线形控制和一级鬼像波场；鬼像尾pad8→16复场差32–35%，仍未取得资格。光纤奇数网格理想控制不代表实际耦合。详见TASK_STATE。

- 本轮：ZoomFFT对完整补零FFT及P0结果进行数值比较，计算鬼像与主束数值交叉界；建立实球面镜候选与400nm五P1圆慢包络原型。前端RF与该实镜、纤端仍未连接，未启动批处理。

- 续算：发现未折转布局碰撞，改0.5°主镜、40mm折镜及折后固定校正板；完成400nm中心双偏振波场；快速LCT最大交叉误差0.00155未达预算；200nm首节点已实际中断并验证续算。

- 2026-11-24：完成 400 nm 中心 13 路低秩 Gram 对照，发现 200 nm 离轴 P0 截窗及 600 nm 频谱支持问题，建立 16 mm 主支算子和本机逐模式可恢复批次；状态及限制见 `wiki/01_Projects/Michelson_5ROI_20261124/TASK_STATE.md`。

- 2026-11-24：200nm 离轴九节点样品/PEC 复交叉局部门通过；修正支持的600nm中心快慢比对完成；建立并验证双频直接和的FTS共同扫描合成算法，均不表示全链验证通过。

- 2026-11-25：按阶段顺序暂停全源样品批次；完成阶段1的91节点受控FTS单线、实际源有限锚点、独立双线及数值审计。控制输入局部L2，完整物理系统全带未取得资格，等待设计审核。

- 2026-11-25 10:31（北京时间）：依用户指令暂停阶段2；本地与指定远程GPU均无阶段2活动作业，原CPU/GPU检查点保留；反馈阶段1单色线型与角谱仿真审核结果。

- 2026-11-25 阶段一补图：Optiland原生两臂和最终折转/校正中继、固定纤芯叠加、5通道保存谱与干涉图；图/输入哈希 `work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_optiland_native_final_04/figure_manifest.json`、`work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_review_spectra_interferograms_03/report.json`，报告 `wiki/04_Experiments/Michelson_FTS_Stage1_20261125.md`。中心光线相对保存几何交点最大6.86e-13 mm，双线DC+AC相对总峰值差1.14e-7；真实范围及历史上游限制不变。阶段二用户暂停，本次无新GPU提交；一次只读SSH状态核验超时，最后有限smoke是否退出未获当前证据。

- 2026-11-25 按要求改为单张连续三维光路图：`work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_optical_continuous_3d_04/`，基于 Optiland 实际顺序实体面、连续追迹和表面网格统一渲染；P1两臂差1.22e-13 mm，接续追迹对中继点≤1.17e-12 mm，与原几何≤6.86e-13 mm。阶段二继续暂停，未进行远程检查或计算。

## 2026-11-25 第二阶段恢复：GPU全带生产运行中

用户已明确恢复阶段二并授权既有GPU。严格SSH核验同主机、RTX4090 `GPU-bccc87f0-7909-edcf-5855-2c46c541b0eb`、驱动525.105.17、持久盘UUID `f6a39a1f-2c71-43c1-af42-23c865183f5d`，启动前无计算进程/会话，可用磁盘23GB；不改计费、不关机。新实例合成双精度ZoomFFT/NUFFT误差2.373e-14/2.293e-12、退出0。既有4模式×双偏振样品与PEC Gram CPU/GPU最大相对L2 2.848e-10；q截断扩展只限定200/400/600离轴代表模式，非全模式保证。

独立生产控制器 `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/gpu_production_controller_v1.py` SHA256 `8590469908f32f93beb0f425a133319ff02f41c9c06bac15e04ae1bf57b4b448`。199nm两模式先导24.68s、2/2双偏振合格，其中Jones10.21s；正式作业 `m5roi_gpu_fullband_01`（控制PID 4970，现场重新核实），日志 `logs/gpu_fullband_production_01.log`，账本及检查点 `output/gpu_fullband_01/`，每波长Jones独立保存。首检199nm已完成17/25模式，其余运行中；初估数小时而非已完成。控制器固定13路径、双偏振、GH5，5/9/17/33节点自适应，逐模式检查点及失败隔离；保留q<=0.006数值截断、主镜13mm数值瞳及不含鬼像。存在可安全复用的先导GPU检查点；历史CPU候选尚未满足所有相同检查条件，未盲目复用。按需续跑前核验tmux、PID、锁、manifest、日志及检查点，禁止重复提交。

完整节点、样品与PEC谱、跨波长插值及相位、五路FFT、噪声和最终验收尚未完成。候选 `gpu_aggregate_node_v1.py` 仅静态语法检查，未执行或验证。输入身份、命令、路径、边界见 `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/REPRODUCE.md`。原上游未收敛门保持冻结；用户明确不允许关机释放。

阶段二增量：199/200/201.113nm各25模式×2偏振已完成且控制器未记录失败；唯一生产会话 `m5roi_gpu_fullband_01` 继续。199/200nm的33点去相位汇总闭合1.88e-15/8.98e-15，199nm另与独立CPU逐模式加权直接求和对照，最大差/通道臂A 2.51e-15。独立加密频率网格和直接积分已完成合成控制，范围和数据见 `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/REPRODUCE.md`；真实数据全带频率加密、8个波长留出、实际连续谱及FFT仍未完成。生产粗略速度约每波长两分钟、数小时级，运行中不得重复提交。

2026-11-25 约15:15现场：生产3/93波长（199、200、201.113 nm）各25源位×2偏振完整，204nm已24/25，唯一tmux `m5roi_gpu_fullband_01`、GPU子进程8118（现场重查），约5.3GB显存。201.113nm汇总闭合3.83e-14。按近两完整波长约124秒/点估计剩余约3.1小时，实际随自适应加密/失败而变。下次先只读查该tmux、日志/退出码/ledger，不重复提交；接着完成201.113独立波长留出、全部节点聚合、真实频率加密与直接积分、五路FFT/PEC及回收。

阶段二下游：CPU批聚合实测5节点，199nm对GPU相符；归档回收199nm已核50偏振哈希。201.113nm独立留出四邻点比值最大差4.79372e-4，旧2e-5门失败；保留作为局部实际证据。200nm硬切与199.854027nm名义权重守护的实际UV控制、2x/4x网格与直接积分见 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/uv_boundary_compare_01/report.json`，守护降低边缘误差，但不解决插值留出。全带CuPy恢复候选和验收/作图入口已保存，CPU 5节点小带执行，GPU后处理和93节点尚未执行；生产GPU持续，不重复提交。完整命令及局限见 `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/REPRODUCE.md`。

2026-11-25 远端现场13/93不同波长各25模式完成、325模式、已记失败0，生产会话 m5roi_gpu_fullband_01 持续；重复先导记录已去重。下游CPU/收集脚本、实际UV留出及双边界对照完成，详细命令/哈希/失败及范围见 work/02_analysis_code/michelson_5roi_gpu_20261125_v1/REPRODUCE.md。全带GPU恢复v2与小带GPU控制脚本已同步远端，关键脚本哈希与本地一致；为避免竞争生产GPU，未运行GPU恢复，生产结束需先做小带CPU/GPU对照，再按设计线程调度聚合、完整性核验、hard/guard全带和回收。201.113nm四邻真实留出样品臂A/PEC比值最大绝对差4.79372e-4，旧2e-5门未通过，不得标记全带验证成功。

阶段二依赖等待作业已授权启动：远端 tmux `m5roi_postdep_05`、控制PID 21859（重查为准），实时状态 `output/postproduction_dependency_01/state.json`、依赖manifest `dependency_manifest_v6.json`、日志 `logs/postproduction_dependency_05.log`。等待中的主生产只有一个GPU进程；先导结束不触发生产完成。真实199nm 50偏振checkpoint哈希/形状/自适应门和逻辑自检通过。生产完成后依次执行93节点检查、小带CPU/GPU对照、CPU全带汇总、两种边界GPU恢复/8留出/直接积分、SVG/质量台账；失败保留并停审或标注工程候选，完整流程尚未执行。历史上游不收敛及201nm留出失败仍有效。完整路径和恢复入口见 `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/REPRODUCE.md`。

阶段二正式工程计算及回收：93波长×25双偏振模式、13路径完成，93聚合节点与93模式tar均已哈希核对；189项逐波长/控制日志哈希匹配。依赖v6路径变量错误保留并以v7续行，未重跑生产；hard/guard全谱、PEC干涉/FFT与五路图均保存。8留出仅201.113nm失败，最大比值差6.025e-4；guard 2x/4x最大1.368e-4、4x/8x最大9.516e-5，均在599.970nm。保留原失败与工程限制，非精确L3；详见 `wiki/04_Experiments/Michelson_FTS_Stage2_20261125.md` 和 `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/REPRODUCE.md`。完整可回收资料与SHA索引 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/final_integrity_01/manifest.json`。

阶段二交付最终核验：93聚合与93模式归档及189日志哈希已核对；4x/8x守护带全带最差9.516e-5、距600nm约0.030nm，两端各去2nm最大约1.456e-5。五路实际图已目检；完整最终报告 `wiki/04_Experiments/Michelson_FTS_Stage2_20261125.md`，最新661项文件清单 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/final_integrity_02/manifest.json`。用户要求的工程结果已保存，原留出门未通过和硬件不确定性保留，不能声称精确/硬件L3。

最终补齐并哈希核对小带CPU/GPU恢复对照数组、原始谱控制和后处理阶段日志；最终SHA清单 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/final_integrity_03/manifest.json` 含684项，替代先前快照；阶段二报告中的路径已同步。

阶段二补充旧未卷积接收对照：旧raw_sample/raw_reference与新物理臂A/PEC单独比较，各芯最大差0.00122–0.00269，受不同接收路径和旧回程不完整限制，不作为精度验证。最终报告已更新，最新691项完整清单 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/final_integrity_04/manifest.json` 替代此前快照。

- 2026-11-27：复核阶段二本地交付 691 件的文件大小及 SHA-256 与清单一致。记录带边 Filon 网格对照和 201.113 nm 留出未通过；远端 SSH 主机密钥变化，严格校验拒绝登录，未执行清理。详见 `wiki/01_Projects/Michelson_5ROI_20261124/TASK_STATE.md`。

- 2026-11-28 新增单张光路原理图，标出两臂往返、合束、样品面中继和五芯独立探测。已核对 PNG 与 SVG 输出，绘图验证 L1。`work/04_results_and_datasets/michelson_sample_arm_layout_20261128_v1/sample_arm_michelson_5roi.png`
