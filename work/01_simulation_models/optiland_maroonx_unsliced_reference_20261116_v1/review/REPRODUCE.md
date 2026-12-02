# 协调审查代码复现

实际脚本：`source_invariant_screen_v1.py`。在仓库根目录执行：

```powershell
& "work/06_environment/open_optics_validation_20261001/Scripts/python.exe" -B -X utf8 "work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/source_invariant_screen_v1.py"
```

仅Python标准库，无随机数。输入：dispatch/frozen_contract_v1.json；输出：review/source_invariant_screen_v1.json。实际已执行成功。

范围：均匀圆芯、圆形各向同性接受锥、40%角向接受、正弦不变量理想中继、近Littrow几何圆芯FWHM的一阶预算。不是原生追迹、波动PSF或普遍设计下界。不同轴变形系统须另算各轴相空间，不能用本表直接判失败。

新任务合同与提示词由协调线程Python元数据脚本建立；实际派发全文已保存dispatch/STAGE_A_PROMPT_v1.md，发送成功且active turn已独立观察，详见thread_registry_v1.json。

新增已实际运行的协调审查代码均在本review目录，解释器和命令模式同上，全部-B -X utf8；输入为冻结合同、已核对CaF2 JSON及相应前级JSON，均无随机数。prism_grism_reference_controls_v1.py输出同名JSON；angular_reference_kernel_v1.py输出angular_reference_kernel_examples_v1.json，v2输出angular_reference_cross_sections_v2.json；audit_stage_A_core_invariants_v1.py需参数stage_a_scan_v2.py及输出名，其v2失败控记录保留。independent_scalar_scan_v1.py先--smoke再无参数运行，输出完整CSV.gz及元数据JSON；axis_seed_search_v1.py输出中心列局部种子；audit_seed_pupil_jacobian_v1.py输出逐种子参考瞳约束；check_seed_full_span_v1.py输出seed_full_span_v1.json。依赖NumPy/SciPy，其他标准库。全部仅为非原生几何参考或元数据/一致性审查，不代表完整源功率/波动PSF/实际镜头或制造通过。

seed40独立加密：refine_seed_reference_v1.py 40 seed40_reference_convergence_v1.json --convergence（已执行）；二维距离补充check_seed40_euclidean_gap_v1.py（已执行），输入seed_full_span_v1.json与角度kernel，输出seed40_euclidean_gap_v1.json。无随机数；SciPy ConvexHull局部覆盖有限节点，不是连续全域/原生光学证明。review/STAGE_A_REFERENCE_REVIEW_v1.md为本轮审查，证据SHA在stage_A_reference_evidence_manifest_v1.json。

阶段B独立局部元件控：native_component_reference_controls_v1.py（同解释器无参数，已运行），输出同名JSON；Optiland0.6.2、NumPy，无随机数；36组内置phase反射/透射/倏逝及轴上父抛物面测试通过，只有局部方向/交点基准，不是执行者完整光路/效率证明。

协调独立上游smoke：native_upstream_smoke_v1.py（已用同解释器无参数运行），输出JSON/NPZ。NumPy/SciPy/Optiland0.6.2，无随机数；45个五纤中心/角度样本，仅上游native往返和z=f参考平面，不能替代执行者完整B或完整源/全局实体/效率。每面t和直线传播残差在JSON，全部正向有效。

协调独立后级smoke：native_relay_cross_smoke_v1.py（同解释器已运行），读取上游smoke NPZ+JSON，输出同名JSON/NPZ；固定fold、native OAP relay与单λ双面grism方向/交点控制，材料仅该λ精确，单λcamera轴仅分析观察、不属于全带相机定位。45/45各面正t；不提供全源权重、全局实体无遮挡、全带或真实效率结论。依赖NumPy/SciPy/Optiland0.6.2，无随机数。

单λ完整源独立probe：依次实际运行native_upstream_full_source_probe_v1.py、native_relay_cross_full_source_probe_v1.py；同解释器/依赖、无随机数。source文件full_source_single_lambda_probe_v1.npz保留15360全源记录及全分母权重/理想stop状态，另两个逐面NPZ仅保存7680接受人口。每纤32均匀圆芯节点×48接受角/48拒绝角，方向余弦圆盘面积求积，权重.4/.6。所有native面7680有效且正t；几何/fold/camera单λ参考轴由较早45ray控制固定，不随源采样重定向。JSON末尾遗留scope的No full-core/power/global-body/... qualification是“未完成资格化”，不否认本次有限全芯采样；尚无源/角收敛、连续边界、CCD物理范围、实际瞳F/全局实体及效率证明。

单λpupil后处理：audit_single_lambda_pupil_location_v1.py（已运行）读取固定源原生probe NPZ，拟合5纤束质心共同平面；输出native_single_lambda_pupil_location_v1.json。只能说明2f参考观察面不是已证white-pupil，不能用单λ5field拟合替代全带/瞳边界测试。

执行者源独立审计：audit_executor_source_quadrature_v1.py <executor脚本名> <review输出JSON名>，已对stageB_native_pilot_v3.py运行并保存stage_B_source_audit_v3.json；导入只调用make_source，不执行其光学trace。审计实际global方向投影得到两侧NA、径向二阶矩及metadata，不依赖生产者摘要。NumPy/Optiland依赖通过被审计模块加载，无随机数。

实际执行者上游原始数据独立审计：audit_executor_upstream_raw_v1.py stageB_upstream_lambda402.696_v3.npz stage_B_upstream_raw_audit_first_v1.json（已运行）；source15360/accepted7680，每面原始坐标/方向/单位/正t/父面sag、反射、echelle相位及每纤全分母几何权重独立重算通过。生产者实际stageB_native_pilot_v4.py，输出命名仍_v3，角度metadata误命名待侧车erratum，原始不覆盖。依赖NumPy/SciPy，无随机数，不运行生产者光学代码。

Fold背板条件筛查：audit_fold_backing_conditional_v1.py（同解释器已运行），读取实际执行者上游NPZ，矩形opaque slab沿+fold normal，扫描半高15/10/8mm、背板5/10/20/30mm。输出fold_backing_conditional_v1.json，只检查源→首主镜段；背板当时尚未被执行者声明，故不是实际模型失败宣称。提示半高15+背板>=10可能强遮挡，半高10本段无碰撞；缩小镜面需确保全带目标足迹不被裁切。

B1固定几何独立解析对照：grism_B1_fixed_geometry_controls_v1.py（已运行），读取执行者原始上游NPZ，按474nm固定出口中心、402.695881nm折射/相位，输出B1_analytic_expected_v1.npz及B1_analytic_expected_summary_v1.json。全7680接受人口entry/exit正t，cap及convex体首次进出检查通过；不是native续追结果或完整仪器结论。NumPy/SciPy，无随机数，λnm/位置mm。

B1 native独立原始数据核对：audit_B1_native_raw_v1.py（同解释器已运行），输出B1_NATIVE_REVIEW_v1.json及人工审查Markdown。只读取native与独立解析NPZ、不重跑光学；所有源身份/坐标方向/全分母/正t一致性子集通过。NumPy，无随机数，实际原始SHA在JSON。

红端新case实体诊断：probe_red_edge_fold_collision_v1.py（已运行），加载生产者v4但OUT重定向review/red_edge_upstream_probe_v1，不写executor原始；仅两m42 FSR端点，固定fold半高10、背板30mm，逐面native新case及源分母均保存。refine_red_edge_fold_footprint_v1.py只后处理上述数据，AST仅加载slab函数、不重跑native；扫描半宽200..120，区分目标足迹保留与post-relay碰撞。两者是B阶段独立新case检查，不是C全带，也未声明全连续边界。实际命令同解释器无参数，NumPy/SciPy/Optiland0.6.2，无随机数。

独立全上游opaque body审查器：audit_upstream_opaque_bodies_v1.py <case_dir相对task> <参数JSON相对task> <review结果JSON名> [--fold-u 180 --fold-v 10]，对review/red_edge_upstream_probe_v1两case已运行；exact slab与父抛物面有限口径shell的二次不等式区间，统一声明背板30mm，1e-7mm线段占据容差，结果red_edge_all_upstream_body_audit_v1.json两case均清晰。opaque_body_audit_controls_v1.py已执行，通过解析正/负/端点、坐标旋转以及已知源段/返回段负案例、固定尺寸修正正案例；不是连续全带证明。两脚本NumPy/SciPy，无随机数，不重跑native。

## B2 independent raw review
`python -B -X utf8 review/audit_B2_native_and_pupil_v1.py <task-relative raw directory> <review-output.json> [--pattern *.npz]` checks recorded native surfaces, fixed geometry and declared opaque bodies, then fits one joint pilot centroid pupil plane. Source/boundary validation is separate; no native optical retracing. Environment remains the audited Optiland venv. Initial code saved, execution pending.

B2 actual independent commands: `audit_B2_source_and_boundary_v1.py executor/b2/run_b2_upstream_pilot_v5.py B2_source_boundary_audit_v5.json`; `audit_B2_native_and_pupil_v1.py executor/b2/results B2_all33_native_body_pupil_audit_v1.json --pattern *nm_v5.npz`; `audit_B2_case_catalog_v1.py`. All executed under audited venv, no native retrace in these reviews. Source/population, native surface/body/pupil and 33-case catalog finite checks passed. `audit_B2_manifest_v1.py <task-relative manifest> <review output>` is the saved delivery hash check.

B3 independent expected geometry: `python -B -X utf8 review/B3_independent_geometry_v1.py` continues saved B2 relay p/d through fixed splitter/grism analytically, checks cap geometry, propagation and first glass boundary. Separate native producer comparison is still required. No new Optiland ray trace in this review helper.

B3 body preflight: `python -B -X utf8 review/B3_global_body_controls_v1.py` executed 39 analytic case-arms, declared upstream bodies and both glass hulls clear. `audit_B3_native_raw_v1.py <output.json> [--pattern ...]` independently binds B3 raw to exact B2 records, compares native p/d against Snell/phase/reflection expected and recomputes all declared body intersections. Native raw audit execution pending delivery.

B3b independent q counts: `B3b_q_enumeration_controls_v1.py` executed, 39 case-arms /173 nonempty integer-q combinations, q global -5..0. `audit_B3_native_raw_v2.py` saved for expected evanescent/native status parity and configurable producer paths; regression on 4 B3a formal raws passed (`B3a_native_audit_v2_regression.json`). Native B3b raw validation pending.

B3b final actual checks: `audit_B3b_q_catalog_v1.py` found all173; `audit_B3_native_raw_v4.py B3b_all173_native_audit_v1.json --catalog review/B3b_final_case_q_catalog_v1.json` passed all173; `audit_B3b_delivery_manifest_v1.py` checked528 entries. Native env is Optiland0.6.2; executor REPRO0.6.1 is an erratum. `plot_B3b_native_layout_v1.py` executed and PNG visually inspected.

B4a independent nominal postprocessing actually executed: `B4a_independent_camera_screen_v1.py`, `B4a_independent_gap_screen_v1.py`, `B4a_overlap_witness_detail_v1.py`, outputs same names JSON. These reuse saved native d/p, no optical retrace. F2 nominal fails, pilot image bounds fit, coarse local convex-union gaps are uncertified in some regions; no continuous-spectrum overlap claim. No corrected focal design yet.


## B4b 与共同CCD焦面独立诊断（2026-11-17）
环境仍Python3.12.4/NumPy1.26.4/SciPy1.13.1/Optiland0.6.2；无随机新增，直接读取冻结native原始记录。依次实际运行 audit_B4b_native_refinement_v1.py、B4b_independent_local_gap_levels_v1.py、audit_B4b_camera109_v1.py。命令格式：work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/<脚本名>。
全局焦面诊断：B4c_global_focus_diagnostic_v1.py存在einsum维度错误未产生JSON，保留；v2修复矩阵累加实际通过；v3增加点源RMS minimax近似平面初值（每case最佳仅诊断，不实施）。B4c_global_pose_same_lambda_screen_v1.py测试19个平行轴移和一个LS倾斜；v2测试minimax初值和两个较大倾斜，后两个失败；B4c_fixed_tilt_local_gap_independent_v1.py实际检查蓝原面/红统一minimax平面17节点局部并集，红下界仍<2，无实际点对反例。这些是后处理规划诊断，非新native求解或最终可行设计。
输出同名JSON，范围/限制均在scope；工作F和109行位置检查通过，但B4b后方向全NaN接口审计不通过（不得忽略NaN改判通过）。B4c必须保存实际可运行版本。

B4c独立world平面参考：实际运行 B4c_independent_world_plane_v1.py，11项解析/刚体变换/像元正交/finite镜面和CCD/死光线/单位非NaN方向控通过；输出同名.controls.json。仅几何核查，不是实体相机设计。

B4c_local_envelope_kernel_v1.py实际运行4控通过（blue/red回归及边距/重叠）；audit_B4c_camera109_local_scalar_v1.py实际109通过，未import生产者world平面内核；B4c_final_pose_gap_levels_independent_v2.py实际5/9/17完整源下界重算通过，共享angular_reference_kernel_v2.hull_gap并披露。plot_B4c_red_focus_comparison_v1.py实际输出PNG且用view_image目视完成，图仅几何示例。环境/执行命令同前，JSON/PNG同目录，seed仅生产者40姿态搜索20261117；无新native。

frozen_native_case_audit_v1.py由既有B4b审计提取为纯函数；首个基准执行在输出相对路径转换处失败，未完成JSON。v2先resolve路径修复，实际基准case源/反射/相位/Snell/实体10项通过，输出.controls.json；用于C1a每native后共享数值检查，不是新native或第二套完全独立checker。

新增frozen_pupil_point_stats_v1.py实际受审红m41lo325个点源分组回归通过；C1a_first4_pupil_audit_v1.json四例通过。frozen_spectral_envelope_kernel_v2.py通用加载器已运行109例17节点回归2.62638px；v3修复include_pilot选项应保留额外pilot节点的层级语义，已语法检查，C1a执行尚待。C1a_first4_native_smoke_audit_v1.json父读取4例raw后共享方程checker通过；非第二套物理求解器。C1a_IO_adapter_static_audit_v1.json确认新b2/b3副本仅IO路径变化，无光学函数变化。

C1a native审查实际运行audit_C1a_native255_v1.py（225新+28继承通过，2smoke状态枚举误读失败），audit_C1a_native255_v2.py只补这2个而不重算通过项，255最终通过。run_C1a_post_shared_v1.py由Optiland线程实际执行，255完整新mapped、点源F2、body、粗3包络均输出；native没有重跑。audit_C1a_camera255_local_scalar_v1.py父实际独立标量重算255通过。audit_C1a_mixed336_envelope_v1.py实际运行合并数据而无新追迹，仍1对蓝121/122未认证。共享envelope核与物理checker均披露，所有对应运行wrapper已保存，未为归档重复执行。

run_C1a_UV121_local_v1.py由Optiland线程实际运行（14新+3复用），root audit_C1a_uv121_native17_v1.py / audit_C1a_uv121_camera17_v1.py 实际通过17；audit_C1a_mixed350_uv121_convergence_v1.py 实际运行350混合3/5/9/17局部层级，全局min2.22552/目标对2.89012。plot_C1a_mixed350_layout_v1.py实际生成PNG/SVG和来源JSON，待本次目视QA后交付。D盘可用229537906688字节，当前完整17预计新增native约14GB量级（非完成统计）。

C1b run_C1b_full17_native_v1.py在737进度因Windows索引瞬态占用os.replace报WinError5停，所有raw保留；v2只修复元数据writer重试，C1b_writer_retry_control_v1.py实际两次故障后第三次成功。v2实际由原Optiland线程恢复，组件调用历史和新run_manifest绑定；audit_C1b_native_stream_v1.py / follow_C1b_native_review_v1.py持续只读核查，只追加未审源，不重新解算/重复已过项。

2026-11-17 C1b：audit_C1b_native_closure_v1.py已运行通过，原生1445/1106新/339复用来源和实际组件计数核实。audit_C1b_full17_envelope_levels_v1.py已执行，3/5/9/17节点最小净空1.151490/2.646549/2.633348/2.626383px，仍为固定32core/48angle。run_C1b_post_shared_v1.py由Optiland线程执行，audit_C1b_camera_stream_v1.py与follow_C1b_camera_review_v1.py由父执行增量局部标量、固定basis/center、每源点pupil、完整分母与body检查，CCD仍运行。脚本实际保存在本任务review；命令模板：work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/<脚本>。环境与之前一致，无新随机种子/无新native求解；所有source/config SHA绑定JSON。

C1b_POST v1在868/1445停止：14个已审UV121旧mapped没有嵌入native_raw_sha256。v2只加legacy exact native/mapped SHA pair来源兼容校验，绑定validated350 catalog与之前已通过的UV17 independent scalar report；不改旧raw、物理或计算阈值。继续读取相同post index并只补未登记目标。v1保留；v2/cfg_v2实际执行状态待Optiland线程回报。

C1b camera follower在1238已审后因读取正在replace的索引遇瞬态PermissionError停；producer未受影响。待producer最终完成后直接运行camera_stream --limit500仅补未审目标，无重算既有通过项。C2准备：refined_source_quadrature_v1.py + test_refined_source_quadrature_v1.py实际6种32/48、64/48、128/48、32/96、32/192、128/192源控制全部通过，基线按logical labels排序物理相同，ID新编码/行序有意改变；refined_source_equations_v1.py独立标签解析方程测试6种及位置故障反控通过，无native。geometric_reference_profile_v1.py/run_C2_reference_profile_preflight_v1.py实际12条件参考线预检；红591.8919前4纤单半高连通区宽.04638–.05001nm，第5纤两半高连通区外包跨度.05410nm，不把多峰外包宽当唯一标准FWHM；均未源角收敛。pixel profile控制v1因numpy bool JSON序列化失败，v2在无宽度极限的箱函数跳变点因浮点边界不对称失败；v3排除该测度零跳变点作对称比较，13控通过，物理profile未改。profile由标定chief二维局部梯度+像元方形响应投影，不用高斯；不是科学盲提取或波PSF。

C1b_final_closure_v1.py实际执行通过：1449manifest hash；plot_C1b_full17_layout_v1.py实际输出PNG/SVG并view_image完成QA。audit_C2_red_calibration_gradient_levels_v1.py实际3/5/9/17 chief导数敏感性检查，9→17 red591第一纤.046423→.046380nm；非源角收敛。

independent_pixel_bin_profile_v1.py实现独立piecewise CDF有限bin积分，audit_C2_red_profile_independent_bins_v1.py实际红591.89五纤通过：与density法半高外包跨度差最大1.084e-6nm、总积分每纤.4。共享CCD和chief标定几何，不冒称第二native求解器。

## C2a实际5档独立审查 / C2b补缺加密
C2a5native raw均已完成，runner末manifest相对grant path错误exit1，父close_C2a_native_manifest_v2.py metadata-only30项通过，B2/B3每target各一次，无native重跑。audit_C2a_red_sampling_v1.py实际所有5及旧baseline通过source/native/body/CCD/point-pupil；联合128/192参考宽.049979–.052959nm。独立source/angle两轮收敛门槛尚未通过：7.8077%/1.4499%，7.4644%/2.3458%。不放宽2%，已发STAGE_C2B_NATIVE_PROMPT_v1.md补256/48、32/384、32/768及256/768四档到executor/c2b。父新runner只cfg/输出/循环数量及manifest路径resolve，不改已审v2光学adapter。约18.25GiB可用RAM实核；最高2,954,245源记录，单进程，无其他任务恢复。代码/控制/结果均在work本任务review/，详细报告C2A_INDEPENDENT_REVIEW_v1.md。

## 2026-11-17 最终局部审查与归档
C2b4/C2c1个新增native均实际exit0；audit_C2_native_delivery_v1.py --stage c2b --count4 / --stage c2c --count1实际manifest16/10及组件各一次全部通过。audit_C2b_red_sampling_v1.py完整4新增及audit_C2c_red_sampling_v1.py新增1均通过父raw/source/native/body/CCD/pupil；后一审查在import前设OMP/MKL/OPENBLAS/NUMEXPR=1，仅为避免小矩阵过量线程，不改变光学处方。源最后两轮1.4499%/.8194%、角最后两轮.2293%/.2018%，同时质心<=.1px与同lambda纤对净空变化<=.2px，红591.8919局部连续两轮收敛通过。联合256×768五纤单峰参考线宽.0501474/.0507477/.0515463/.0523701/.0530108nm，均>.04，因此本冻结参考版本未达到全带目标。高采样不是全λ净空/线宽验证，不资格化波PSF/仪器L3。
plot_C2_red_width_convergence_v1.py实际生成PNG/SVG并view_image目视通过；export_C2_review_table_v1.py实际核对CSV11条件×5纤与JSON逐项一致。CURRENT_REFERENCE_REVIEW_20261117_v1.md为最新总审查，旧阶段pending说明为历史。C2c执行线程最终误写Optiland0.6.1，实际B3 JSON与当前环境metadata均0.6.2，已在总审查勘误。
本轮数值审查已结束，当前科研目标（全带.04nm）仍未实现；依用户暂不设计真实校正镜片的范围，不自动改冻结处方/放宽阈值/开展另一结构。保留本负结果及全部历史，后续需要新的像差/成像设计版本。
