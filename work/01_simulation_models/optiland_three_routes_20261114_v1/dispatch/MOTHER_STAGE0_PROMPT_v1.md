新任务 TASK_OPTILAND_THREE_ROUTES_20261114_01：当前用户明确授权以你这个既有Optiland线程为母线程，在统一基线确认后fork A/B/C三条路线并最终由你横向汇总。此消息只派发母线程阶段0，不恢复旧任务，也暂不创建fork。协调审查线程01a1dab9-87b3-7c73-a882-d7d59311c9d6将在你完成COMMON_BASELINE_READY后从你的最新历史fork三条路线。

请先读AGENTS.md，并完整读取新任务合同：
work/01_simulation_models/optiland_three_routes_20261114_v1/dispatch/COMMON_CONTRACT_v1.md
及ROUTE_A_v1.md、ROUTE_B_v1.md、ROUTE_C_v1.md。
合同包含完整硬约束、A1–A7、用户刚确认的A2完整包络净空≥2像元（13.5µm像元时27µm）和A4全带Δλ≤0.04nm，以及每元件最大实体尺寸≤150mm。不能把旧200mm、旧理想f300入口、点源/小NA、理想高斯或解析理想相机当作当前通过标准。

基线脚本、参数表及材料副本：
dispatch/baseline_snapshot/build_entrance_native_v1.py
dispatch/baseline_snapshot/run_spectral_coarse_v1.py
dispatch/baseline_snapshot/run_spectral_refinement_v2.py
dispatch/baseline_snapshot/candidate_entrance75_v1.json
dispatch/baseline_snapshot/optiland_entrance75_model_v1.json
其余辅助脚本、材料、原出处与SHA256见dispatch/input_manifest_v1.json。注意旧模块有硬编码OUT、TASK与导入时创建目录等副作用，复用前将执行模块/依赖实际版本放入新mother目录并把所有输出重定向；不得导入后向旧任务写入，也不得覆盖历史。新任务所有母线程工作只写
work/01_simulation_models/optiland_three_routes_20261114_v1/mother/
及对应本任务wiki/mother子目录。

阶段0必须实际完成：
1. 核实环境、依赖、输入哈希及活动参数。真实入口f75/D25/off25、五个200µm全芯/NA.22/M1/0.8mm中心距/源−15°一次，echelle54.49/46°/gamma7.5°、44–131级、单CaF2 60°、真实OAP相机f450/D68/off50、固定CCD24.192×48.384/13.5µm。生成明确参数表，发现历史元数据冲突按合同处理。原生主光栅/双面棱镜/OAP/真实CCD必须串接，不能仅解析理想焦面。
2. 对原始统一基线执行本轮真实Optiland全200–600nm、全88级、全5纤、全芯/瞳的有界追迹。每级先≥17波长（含FSR端点/中点），芯/瞳同时有内部积分与边界守卫，至少保留旧32core×48mirror积分节点作为共同源起点，再对最差区域局部加密并报告采样边界。每级串行、每波长检查点、1个CPU进程且BLAS/OMP=1；避免无限大一次性内存。不要重跑旧完整NA入口接受率无变化的验证，复核其哈希引用；新的全带统一基线是用户明确要求，需实际执行。
3. 导出固定CCD所有有效/失效点、来源ID/权重、逐面位置方向与遮挡原因；各波长全五纤/全场落点图、3D布局、覆盖/重叠量及最坏波长/级次/纤维。保留原基线入口OAP回程遮挡、落出CCD等失败，不通过隐藏几何/扩大口径改写基线。未覆盖部分标FAIL/未验证，绝不删后重归一。
4. 给三路线提供可直接只读复用的COMMON_BASELINE_READY.md、参数表、实际执行代码/辅助依赖、统一源节点与ID/权重接口、坐标单位、完整原始基线、基本A1–A7指标表和输入代码哈希。写清基线哪里失败、A4哪些证据缺失。若原生数据条件不足以判最小间距，明确不足并补最差区域，不将离散中心线当全芯分离。
5. 保存REPRODUCE、日志/检查点和TASK_STATE。只有上述真实阶段已完成后才声明READY；先保存证据和模型，再结束本回合。此阶段不要开始A/B/C，也不要替我们新建空白线程。

用户本轮已明确授权你完成后向协调线程回传阶段0最终结果、后续接受三fork最终结果并进行母线程横向汇总。最终回复请包含READY文件路径、实际原生样本数、失效统计、A1–A7现状、代码/数据/图/复现路径及剩余问题。以现有落点/尺寸失败作为公平对照，不以让基线通过为目标。
