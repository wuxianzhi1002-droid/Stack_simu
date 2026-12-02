TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / C2a_PREP_ONLY

仅本新任务；根目录D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu。父C1b_final_closure_v1.json通过后才派发本prompt；请实际验证该报告passed及配置frozen_inputs hash。不得旧M1/三路线/COMSOL。

当前CCD几何/2px有限门槛通过，但父参考线预检红m41 n00 (591.891889820279nm) 约.046–.054nm（5纤）高于.04，源32/角48未收敛。先核验此负结果，不更改任何实体或相机/NA/源尺寸来改善。具体5种加密见 dispatch/stage_C2A_red_convergence_prep_v1.json：芯面64/128保持角48；角96/192保持芯32；联合128×192。旧32/48基线已验证，不能重跑。

本短阶段只准备实际代码/配置/静态接口，不执行新native！只写executor/c2a和wiki的executor子目录；不编辑父dispatch/review、旧原始版本或其他任务。

父已保存并实际运行源控制：review/refined_source_quadrature_v1.py及controls_v1.json。它只提供源采样，5根全芯/全NA分母保持，含所有零权芯缘/角缘controls；新bit-packed ID不会发生旧core>=100跨纤冲突，source_row_id和sampling_config_id必须完整传到所有raw。32/48物理源与旧版按logical label排序后全字段1e-12一致，5种加密均唯一ID/完整分母通过。不得再自行发明源/采样或删除边缘。

要求准备可运行的B2/B3适配副本和runner：从已审executor/c1a/run_b2_c1a_v1.py与run_b3b_c1a_v1.py派生，仅允许sample_case接入父源函数、动态count/controls统计/采样身份及IO改变。build_parent/echelle/fold/relay/splitter/grism与native surface.trace等物理完全不变，提供逐函数AST比对和具体run函数只改count/identity/IO的diff，不能以不完整副本/硬编码23445声称高采样成功。特别注意脚本目录改变后的ROOT/父级推导，不要写旧目录。

runner待父批准后最多5个新的case：仅同一个红m41 n00波长和这5个采样组合。每case保留B2、B3所有源行、p/d/valid/loss原因以及相同固定CCD世界坐标/单位post方向/有限口径/全部controls和科学权重；拒绝的.6人口仍保留。每source-point pupil要按(fiber,is_geometry_control,core_id)分组，每science点应na光线/control点na+1，不能沿用48/49或把science/control core_id混合。数值审查可调用review/refined_native_case_audit_v1.py的audit_case(p2,p3,arm,m,lambda,ncore,nangle)，这是父与生产共享checker要披露；它用独立源方程验证源，不读取旧BASE作为新网格真值。固定相机world-plane核可以复用；不要import有顶层批处理的post runner。逐case原子checkpoint（瞬态PermissionError bounded retry），新目录不覆盖旧raw，重复启动应按cfg/code/source hash只补缺失case/组件。

本阶段不算全带CCD/完整谱带包络/实际PSF或lambda-power，不执行root参考profile代码；父会单独计算参考线并审查。保存实际代码、参数/源manifest、依赖/命令/已执行控制与未执行native区分的REPRODUCE及PREP_READY_v1.json后停止，等待父代码审查和运行授权。不要因为源码可运行而自行运行native，也不要恢复任何旧任务。
