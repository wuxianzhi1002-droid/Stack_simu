任务TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / B3b_ONLY。这是当前新方案，M=3.342262706610598。不是旧M1任务。先核实cwd及本任务目录，不访问/恢复/写旧M1/三路线/COMSOL。B2及B3a有限子项已由父线程独立通过，详review/B2_INDEPENDENT_REVIEW_v1.md、B3A_INDEPENDENT_REVIEW_v1.md。本轮只做固定分路/grism的有限批量和q诊断；无相机/CCD/B4/C。

只在executor/b3b/保存新代码/原始结果/日志/检查点/复现说明，不覆盖原b2/b3。输入仍是executor/b2/case_list_v1.json的33个case和*_v5.npz；同一固定两臂布局dispatch/stage_B3_fixed_routing_candidate_v1.json、B3a模型JSON，位姿/口径/源不变。native核心直接复用已通过run_b3a_native_frozen_v2.py的构造和trace函数，不重复读API或设计另一光路。将成功版本复制成新B3b生产代码/包装器，先静态检查再运行，保存实际命令和源码hash，避免修改已运行版本。

1. 33个输入case在各臂诊断带内共39个case-arm。q=-1完成全部39，348-352重叠两臂仅几何对照，科学路由仍blue<350/red>=350。B3a已审raw：正式fsr_m90_hi蓝及fsr_m55_hi红，额外anchor300蓝/anchor500红，各q=-1/0；在清单直接引用这8个已验证raw及hash，不复制大文件、不重复native。只计算缺失case-q并逐例保存检查点。保留23445完整源记录/例、原身份/权重/.4-.6与zero-control；不复活native TIR/evanescent。

2. 每个case-arm枚举入射到出口面的所有可能传播整数q，包含0。从玻璃出口前方向算 b=n*(d-(d·N2)N2)，t为phase tangent unit方向（exit frame角-π/2），a=lambda_um*g_per_mm/1000，即lambda_nm*1e-6*g。整数满足||b+q*a*t||²<=1。用b垂直t分量检验存在性，以(-b·t ± sqrt(1-|b_perp|²))/a给每ray闭区间，取所有有效入射ray允许q的并集。对每个并集中整数q建全新native profile并追迹，不改缓存order；每ray保存propagating/evanescent/native-valid/损失原因与方向。q=-1/0已有合格结果复用，其他q增量计算。某q对部分ray不传播是预期诊断，不当作主选定分支结构失败，更不能将其i复活。各q权重不能相加当物理功率。

3. 保存case-arm-q完整索引（caseID/m/lambda/arm/q、输入hash、代码hash、raw/summary路径、new/reused、完整源/有效科学权重、control数）。原始p/d/valid和sourceIDs仍按B3a统一接口；最好附cross_order常量数组。原生核之后可纯后处理统一sum，以最后surface3作为exit；逐面交互次数与独立ray histories区分，明确0强度保留记录与真实active记录。主q=-1失败即保留首个真实失败并停止待审，不调源/光路强行通过；寄生q失败按传播判据正常记录。

4. 主分支39例native反射/折射/相位/玻璃第一交面与所有上游背板+两玻璃全局实体检查。父已保存解析对照review/B3_independent_geometry_v1.py、B3_global_body_controls_v1.py，39例解析预检通过；它们仅作对照，不代替native。生成主分支足迹/尺寸表和实际光路/光束布局图。寄生q这里只报告传播方向和玻璃即时离面可达性，CCD别名留B4，不得宣称串扰为零。

交付B3B_READY或限定B3B_NEEDS_REPAIR、manifest、REPRODUCE、TASK_STATE和完整case-q检查点后立即停止本turn。父独立审核全部主分支及q代表/边界后决定B4。本轮不接camera/CCD、不做C/密集谱/PSF分辨率。若预计运行过长，先完成主分支39例并交付检查点，不要因全部q报告推迟保存已完成native数据。
