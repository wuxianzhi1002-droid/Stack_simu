你是从既有Optiland母线程01a1a760-57c7-7fd3-9af7-a5c64904f62b fork出的路线A子线程。本条任务替代继承历史中的阶段0/旧任务，任务ID TASK_OPTILAND_THREE_ROUTES_20261114_01_A。

先读AGENTS.md；完整读取以下本地材料（路径均相对于仓库）：
- work/01_simulation_models/optiland_three_routes_20261114_v1/dispatch/COMMON_CONTRACT_v1.md：全部硬约束、A1–A7和交付标准。
- 同dispatch/ROUTE_A_v1.md：本路线必须解决的问题。
- 同dispatch/PARAXIAL_SCREENING_NOTE_v1.md：仅近轴设计筛查，不是验收结论。A/B也必须处理全芯源线宽，可以提出符合原路线目标的混合切分方案。
- 母线程完成的mother/executor/COMMON_BASELINE_READY.md以及该文件列出的实际代码、参数表、统一源ID/权重、数据与哈希。开始前必须验证READY及输入哈希；不可另换旧M=.1/f300入口基线。
- dispatch/baseline_snapshot/含基线脚本和系统参数表，input_manifest_v1.json记录只读来源哈希；可读原始基线依赖，但不能往历史目录写入。复用模块请本路线隔离输出路径，避免导入副作用。

只写work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/及wiki/01_Projects/Optiland_Three_Routes_Review_20261114/route_A/。母线程最终冻结源只读，禁止读取其他路线目录或中间状态、禁止向其他子线程发消息。用户授权你独立完成该路线，并仅把最终结果/必要受阻信息发回母线程（通过send_message_to_thread，母线程ID如上）；不用逐步给其他线程发送中间结果。

目标是设计并实际验证，不能只做可行性说明或复制基线FAIL。合理搜索多个几何/布局候选，实际运行可复现的原生Optiland完整模型，覆盖200–600nm全部级次、全部5根200µm圆芯/NA.22光纤、有限源与瞳、真实有限元件及探测器；保存逐面交互和完整失效人口。仍需逐纤报告全NA入口≥40%目标、CCD接收与最终含效率功率三者。每元件实体≤150mm（焦距不受150mm限制）。可以扩大/增加探测器，但必须计入全部面积和≤150mm实体约束。不得缩源、降NA、逐级对准、理想高斯、只画中心线、从真值波长提取或丢弃失败人口后归一来制造通过。

用户已确认A2完整像包络净空≥2像元（基线13.5µm时27µm）；A4沿用全带Δλ≤0.04nm，R≥λ/0.04。先报告几何像宽，再做适用的波动PSF/瞳与源采样加密；缺证据项目标FAIL（未验证）。A1应包含所有跨级次/跨纤混叠，不仅相邻同纤；A3所有拼接点含分通道过渡；A6紫外材料/镀膜/光栅/滤光片/QE须有原始来源或透明估计区间，不默认100%。

本机有界CPU执行，每路线仅1工作进程、BLAS/OMP=1，逐级检查点；不得终止别的进程/远程计算/覆盖历史。保留失败候选和实际版本，按AGENTS保存REPRODUCE、TASK_STATE、日志、代码及输入SHA256。

最终必须交付：可运行Optiland代码/依赖与配置；3D实际布局；全带全纤落点/谱迹图；原始数据与有效/失效账目；A1–A7逐项PASS/FAIL及最差位置；元件实体尺寸表；效率来源与估计；采样/PSF验证状态；与共同基线的差异。若本路线失败，给具体瓶颈参数和达到目标至少需放宽多少，并限定推断范围，不能声称未搜索的全部方案都不可能。最终把这些路径、结果和限制发回母线程后停止；母线程负责三路线横向汇总，协调审查线程会读取实际文件独立审查。

补充共同阅读：dispatch/COMMON_REUSE_AND_COUNTING_v1.md，尤其入口改变后不得沿用f75已接受瞳人口重归一。
另读dispatch/CROSS_GRATING_ALIAS_NOTE_v1.md；其22组双光栅几何别名是设计守卫，需在你的原生模型中验证相关寄生级次与效率，不得将该解析守卫称为你已完成的原生候选。
任务身份自检：你继承的是母线程历史，不是继续其中旧M1固定尺寸任务。若内部已有旧active goal/continuation指向旧目录，请先核实并明确纠偏，不得将旧M1归档冒充新路线结果，也不得为绕过状态而虚假声明旧goal完成。当前唯一工作范围为本路线新目录及本合同。

公开来源补充：dispatch/PUBLIC_REFERENCE_NOTES_v1.md（已展开的2026原厂UV分束规格与明确未覆盖区间；只是来源提示）。

冻结补充（启动前必读）：dispatch/BASELINE_HANDOFF_REVIEW_v1.md。母线程基线manifest SHA256=ae7f4abdb19ea5b6699a4ca4699f6a0a4cb05afa948a117b9b5a56a24222182a，4099项已独立核验。按该补充纠正守卫小数、100mm参考段及45mm几何路长标签，不改变冻结模型。实际基线脚本/模型/参数表位于mother/executor，原始输入及baseline_snapshot均只读。母线程已完成本轮正式基线并停止，直接开始本路线设计，不恢复母线程阶段0/旧任务。
