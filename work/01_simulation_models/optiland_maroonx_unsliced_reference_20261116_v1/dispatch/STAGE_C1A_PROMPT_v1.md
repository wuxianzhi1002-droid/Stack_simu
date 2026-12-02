任务 TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / C1a_ONLY。B4c已由父实际独立核对通过有限pilot：review/B4C_INDEPENDENT_REVIEW_v1.md；C1a现在获授权，不是旧M1/三路线/COMSOL。唯一新写目录executor/c1a/，旧b2/b3/b3b/b4a/b4b/b4c和所有review/dispatch只读。不要追旧任务，不创建新的光学核，不改任何源/处方/分离阈值。C1b/全17/源角加密/波动PSF均尚未授权。

冻结 dispatch/stage_C1A_all_orders_coarse_v1.json：蓝200-352nm含54级，红348-600nm含31级，总83个不同echelle级次（两臂级次不是88）。最终完整17节点目录仅保留在stage_C1_full17_targets_reserved_v1.json（1445目标，非本次执行授权）。本次只n=0/8/16三个嵌套节点，共255case-arm；其中28可复用已审native，最多227新增native。科学分配blue<350/red>=350，348-352重叠只诊断，不复制物理功率。FSR[m]=[K/(m+.5),K/(m-.5)]与各臂波段交集；K=24563.513427541573nm，所有实际lambda按JSON，保留相邻m同端点，不能最近匹配归属。

先核实任务/cwd/输入hash/既有检查点。环境work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8，Windows路径用正斜线或省略cwd。一个本地串行进程，仅一次导入已审native模块；不GPU/remote/多进程。先选2-4个覆盖新UV/中段/红段的缺失目标作为资源smoke，保存运行耗时/内存/大小；通过后继续同一冻结清单，不再另跑smoke数据。若物理/口径/CCD/F2发现实际失败，可保留首个清晰反例和检查点停止待父审，不以删源/逐级对准/缩波段消除。

复用路径：每个reuse_native目标引用existing_B3_native_raw/hash，摄像映射也可直接引用相同m/lambda的B4c final_mapped_index_v3（不重拷native/不改原raw）。只有缺失的227条件才调用executor/b2/run_b2_upstream_pilot_v5.py的run_case(cid,lam,m) -> (summary,raw,json)，IO OUT/LOG/CHECK等重定向到新c1a；再调executor/b3b/run_b3b_native_frozen_v1.py，IO RAW/RES/LOG/MODELS仅重定向c1a，locate_input=lambda c,_p=p2:_p；case={'case_id':cid,'wavelength_nm':lam,'order':m}；arm_spec=next(a for a in b3.GEOM['arms'] if a['name']==arm)，b3.run(case,arm_spec,-1,'selected') -> (raw,json,summary)。可参考已成功executor/b4b/run_b4b_native_refinement_v1.py的函数调用，但不要复用其错误camera-ready副本作原始B3：必须把返回p3不可变native原样绑定hash。新caseID用冻结target_case_id。本次所有光栅native相位profile仍由已审函数新建，不改order属性假冒K刷新。

每个native源完整23445条：5纤/200um全圆芯/OD400um/NA.22，科学15360含每纤.4接受+.6拒绝；8085零权物理芯缘/NA缘control保留。不能删dead、仅保留CCD命中、改权重或过滤control。源、M=3.342262706610598、fcol=1082.5140258262793、f/12、所有native镜面/背板/分色面/grism尺寸位置及Corning20C CaF2均与B4c相同，q=-1主分支。此阶段不扩展q或FSR外m±1扫描，不宣称无寄生串扰/物理效率。

相机保持受审唯一配置：f275、蓝R125.558825mm/红R181.184619mm、CCD蓝4096x8192/红4096x6144、pixel15um；蓝平行后焦面，红单一共同平面delta=.20879834552588067mm/tx=-.00544690576556121/ty=.0009755993737814612。每臂CCD roll/translation沿B4c不变，world中心与正交像元轴冻结，所有新lambda/m/fiber共用该面。使用受审review/B4c_independent_world_plane_v1.py的plane_basis/map_native（参数调用见B4c v3最后映射段），或明确披露等价实现；从native出口p/d重算镜平面与原gnomonic焦点、post方向再与共同CCD求交，绝不读取B4b NaN post字段。保存实际非NaN有效方向/真实plane residual和独立forward/lens/CCD masks；失光原因逐ray明确区分源拒绝、native失效、非正向、镜口、面交点、CCD越界、声明实体。

每case完成即保存native_B2/native_B3 +hash、camera_mapped +hash以及targetID/originalID、m/actuallambda、是否新算/复用、code/config哈希、records、各纤source/accepted/lens/CCD全分母权重和control数量。用唯一(arm,m,lambda)键断点恢复；不靠计数把重复登记当新结果。源码实际版本和runner/依赖hash在首次运行前保存，失败版本保留，新修复另存，勿覆盖原始/运行中代码。不要只执行临时内联科学代码而不保存。

完整瞳工作F需对本批新的每个source点分组(fiber_id,is_geometry_control,core_id)，分别用同一点全部有效角度的镜平面坐标，D=max pairwise distance，F=275/D；各分组最大D决定最坏F，不能混科学/控制同core_id、用整纤union、quantile剔除边缘或拿名义25/90mm替代。验F>=2、完整接受源/control无额外native/finite-lens/CCD/声明实体损失。body可调用已审review/B3_global_body_controls_v1.py的声明镜/玻璃helper和upstream body例程（父还将独立核查全部原始）。若某项尚未实际做，标父审待核而非pass。

255目标完成后，先只做粗3节点完整五纤二维包络/覆盖。可把已有109 pilot节点补入同一冻结相机下局部诊断，但标明255 skeleton和109 pilot去重总数。所有同级纤对、蓝53/红30相邻级对（包括过渡和所有非相邻bbox可能混叠对）都检，不仅相邻中心线。使用凸包完整边到边距离review/angular_reference_kernel_v2.py的hull_gap，及相邻lambda段局部并集，绝不能cdist(vertices).min()冒充下界、整条弯曲谱迹一个大凸包冒称重叠。若粗3节点下界<2，做真实点对上界/ID/lambda/fiber/control见证区分未认证和实际反例，不自行加17或缩源。完整清单覆盖率、CCD完整active域/带宽及失光/F2要实际输出，不能用本批运行exit0当C_READY。

交付C1A_READY_FOR_REVIEW / C1A_NEEDS_REPAIR（仅分批初筛，不是整体C通过），最小case索引/checkpoint、冻结相机坐标与输入hash、实际runner/REPRO、原始native+完整mapped、每纤全分母账目、逐caseF2/实体状态、全部相邻对与未认证表、一张明确“3-node coarse native sample”的二维谱图。不必长格式文案或重开历史任务。实际模型为原生上游+grism、理想参考camera，不是实际镜片PSF/线宽/绝对功率。父审完成后才派下一阶段。最终首行必须写taskID/C1a，交付后停止。
