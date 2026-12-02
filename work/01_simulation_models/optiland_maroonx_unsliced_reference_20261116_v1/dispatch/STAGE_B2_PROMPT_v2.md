当前唯一任务 TASK_OPTILAND_MAROONX_UNSLICED_20261116_01，阶段B2_ONLY：真实上游反射光路的多λ/多级次及芯缘/角缘pilot。只有父线程明确发送本提示后才执行。禁止恢复/写入旧M1、三路线、COMSOL任务，不读取它们的TASK_STATE/goal。B1仅单λ两面grism已由review/B1_NATIVE_REVIEW_v1.md/JSON独立审查通过；B整体未通过。B2结束必须停下交付B2_READY或B2_NEEDS_REPAIR，不启动C/CCD全谱。

工作目录固定 D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu；仅写新任务executor及其B2子目录，源码不覆盖已执行v1-v4。解释器绝对路径 D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu/work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8；文件读写UTF8、write_text省略newline参数。先建TASK_STATE_B2.md明确task/stage/停止边界。

本次范围仅source→有限native主OAP→echelle→同镜回程→固定fold→native relay OAP；不重跑已通过B1，不接新的cross/camera/分路。复用本任务executor/stageB_native_pilot_v4.py正确构造建立新B2代码；它输出名曾为_v3，现用case_id/m/高精度λ唯一文件名。不得再使用v1/v2/v3源误实现。

光学参数保持：200um完整圆芯/OD400um/NA.22五纤，物理pitch.45mm，ideal sine relay M3.342262706610598；入口理想stop接受输入NA.1391402170474087(.4权重)，.6拒绝完整保留。f1082.5140258262793mm，OAP offset300mm，原生echelle g79/blaze76/固定全局Rx.5deg，echelle距primary片中心500mm。主/relay当前clear radius300mm仅为保守起始口径，不称所需最小尺寸。新参数侧车复制v1为B2新版本，fixed fold plane/focus/normal及relay顶点保持不变，仅fold半高15→10mm、半宽200→180mm作为一次固定有限尺寸修正，避免旧宽背板侵入源段；是否保留全部目标足迹必须实际核查。预设opaque背板厚度30mm：主/relay按父轴向sag后方壳层，echelle/fold沿涂层背侧slab；声明坐标/面方程/口径/厚度/方向。不要用薄至零的机械模型消除遮挡。本线程将独立审查原始数据与全局实体，B2不需要另写复杂遮挡求解器，但必须交完整实体定义。

源分两类保存并明确区分：
1. 物理求积保持32空间×(48接受角+48拒绝角)×5=15360源记录，每纤全分母1/.4/.6。source_angle_input_sine_xy必须存真实input侧，即world方向反投影output角*M；可另存output侧。拒绝环r²在NAacc²..NAfull²，不偏移径向index。拒绝人口入口即无效；位置放大M、方向sine除M。每个源有唯一ray_id及case_id，源ID跨case稳定。
2. 独立几何边界控制：每纤core中心+半径.1mm的32个圆周点，与接受角中心+输入NAacc的48个方向圆周点作全笛卡尔积，约8085条control/case，像侧仍按M变换。control物理权重0，单独标is_geometry_control=True，但native tracing intensity/validity应为1使其能参与几何边界检查，不能把它们当科学功率样本或删掉。拒绝物理源仍无效。每纤科学权重总和不得因control增加而变化。

native相位/有效性：每case明确scalar m，用新建LinearGratingPhaseProfile(period=1/79mm,order=m)；不能只更新缓存.order。echelle_order数据标签必须与实际native m相同，若函数接收override必须真正生效，不以round默默覆盖。native rays.i>0、propagating、finite、正t、预期aperture都纳入有效性；不得重赋强度后复活TIR/倏逝。失败也导出逐面p/d/valid/失光原因，再判断，不丢快照。

有限pilot清单（非全带验收）：用固定当前grating正交frame与chief计算science中心K；Rx.5deg的准Littrow必要定义K=2e6*sin76*cos(.5deg)/79，写明与A零面外角K的微小不同。FSR[m]=[K/(m+.5),K/(m-.5)]。
- anchors λ=200,250,300,348,350,352,400,450,500,550,600nm，m=nearest K/λ。
- m=123,122,90,71,70,55,42,41，各FSR与200..600nm交集的lo/mid/hi，按case λ+m去重（边界两m可各保留，不合并掉另一m）。最多约35case。先一个case smoke，再串行固定清单、逐case日志/checkpoint，不启动大规模C。所有case用同一固定几何及source/control节点，不逐λ/级次/纤芯调整fold、方向或focus。

交付每case原始NPZ，至少源input/core/angle/identity/w/control flag、λ/m、逐面p/d/valid/原因；相应summary几何权重每纤、全部control是否有效、fold局部uv范围、主/relay/echelle足迹、正t及命中顺序。汇总最差case、保守所选clear与采样足迹+margin分列。真实共同白瞳面尚未定，不把2f观察面命名成已证white-pupil；交relay出射p/d供本线程按多λ/场联合选择一处固定瞳面。不要逐case瞳平移对齐。

实际脚本/参数SHA、输入源哈希、执行命令/环境/逐case日志、B2_READY.md、REPRODUCE_B2.md及小清单齐全后停止。范围仅本新任务B2，最终回复只给本任务B2结果与路径，不能输出旧M1最终报告。若遇真实固定fold裁切或非正t，保存具体case/raw并交B2_NEEDS_REPAIR，不放宽源/接受/带宽、不删角、不切片。

补充实际依据：review/red_edge_fold_collision_v1.json与red_edge_fold_footprint_v1.json。父线程用新输出目录运行m42的FSR lo/hi诊断；591.8918898203nm/m42时顺序trace全.4，但400×20mm fold+30mm背板会挡post-relay的131条样本（每纤全分母.00547..00833）。半宽180mm时两red-edge case目标fold采样|u|max151.08/|v|max6.643mm均保留，post-relay背板碰撞为0；不是只剪不利源，而是去掉未被目标使用的镜面冗余实体。B2须补m41同λ另一侧和全部控制边界验证，不能直接把两case当全带通过。保留原400×30假设负记录，不通过减薄背板或删源来通过。
