# 独立局部几何与入口预算

命令(仓库根目录)：
```powershell
$env:OPENBLAS_NUM_THREADS="4"
work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1/review/audit_local_jacobian_budget_v1.py
```
固定原处方hash，88级各3波长x5个局部场点x1中心瞳点，共1320条原生光线。中心差分源步长0.0001mm、波长步长0.001nm；确定性无随机种子。局部Jacobian及近轴NA预算不是全芯支持/采样收敛或实体中继效率证明。输出local_jacobian_budget_v1.json，已实际运行成功；L1输出生成，局部差分尚未收敛检查。仅新增review文件，旧模型只读。依赖原生Optiland环境NumPy/SciPy及已冻结构建器。

局部差分复核命令：将上面的脚本名改为audit_local_jacobian_budget_v2.py(场步长0.00005mm，波长步长0.0005nm)，然后运行compare_local_steps.py。已执行：两档总2640条原生光线，J最大分量变化3.34e-9，局部刚接中心距变化8.22e-9mm；此L2仅局部差分稳定。

相邻级线性装填预算：运行audit_local_packing_budget_v2.py，共86条新原生中心瞳光线，m130/131因匹配波长199.82553nm在裁切FSR外显式跳过，不外推。v1曾在这一边界触发AssertionError、没有输出JSON，失败脚本保留；v2按适用范围过滤且记录跳过原因。预算只使用局部平行谱带近似，无像差/安全余量，不是全带几何可行性门槛。

入口非等倍率解析筛选命令：运行screen_anisotropic_boundary.py，无新增原生光线，读取已复核的局部J。候选(.1,.025)仅为理想源变换边界，预算约0.00895197%；未建立实体公共中继。

独立入口候选失败抽查：运行audit_critical_relay_native_v1.py，再运行audit_critical_relay_halfopen_v2.py。已实际执行829440条新原生光线；两候选、45/46级各9波长、5纤、96圆芯、48瞳点；没有用旧20x30um核。原始数据*_raw.npz保留double64源/波长/CCD与完整索引。v1占用含FSR高端仅作诊断，v2后处理严格排除高端，正式引用critical_relay_native_v2.json；无需重追迹。现有单55棱镜+OAP下，两种入口缩像均有同纤序之外的真实同像元见证，因此不满足空间互不重叠。不是串扰比例/连续全带/PSF或精确间隙收敛验证。

点源有限瞳几何诊断：运行audit_point_source_pupil_diagnostic.py，已执行1536条原生光线(3个order/lambda条件x4源场x128瞳点)。点源法向几何宽度约43.5–43.7um，只有离散几何诊断意义，无PSF/宽度收敛保证；说明缩芯并不必然消除有限瞳像差。

独立实体棱镜原生预试验：运行audit_physical_prism_preflight_v1.py(345600条新原生，3方案x8代表级x5波长x5纤x24芯x24瞳)，然后audit_physical_prism_states.py与audit_physical_prism_obstructions.py(从原始状态复算，无新追迹)。三方案为冻结单55、400nm最小偏向单60、400nm最小偏向双55；后两与执行线程单60固定入口/55+25/55+40不同，不混用参数或结论。实际Snell方向最大残差2.57e-15、平面残差6.87e-14，无已到达面TIR。原生顺序模型本身不自动发现末棱镜到镜面的光线提前撞到CCD；实体4096 CCD有样本提前截获，示例25%是离散点数非收敛损失率。双55紫外样本棱镜/OAP截光，故不能用幸存光线重归一化夸大覆盖。

布局建议：运行screen_detector_layout.py，从同一原生端点及路径评估有限矩形CCD建议。单60最小偏向样本布局为2048x2112、13.5um像元、面内v中心移约-1.60949mm；仅代表样本覆盖与无提前CCD相交，不是已建新矩形原生模型/完整带合格；双55建议仅覆盖幸存样本，明确不恢复紫外损失。

图：运行plot_critical_native_overlap.py，输出critical_relay_native_overlap.png，已实际生成并查看。两图均为局部单色原生有限瞳几何云，非完整五路光谱。

执行端单60实际raw审查：audit_executor_single60_raw_v1.py(无新光学传播，读取6x201600条raw)和audit_executor_single60_fresh_collision.py(2条新原生)，均已运行成功。executor_first_native_producer_snapshot.py为保存的初批producer快照，审查只调用其variant重建实际min-deviation400模型，不运行其原有失败main。权重按9波长除9；废弃畸形旧core_xy_source_mm及guard sentinel索引，从正确scaled_field与已知循环独立恢复并对照96芯+16边界表。原raw严格只读，其hash见executor_single60_raw_audit_v1.json。两个新增原生见证对应m44内段598.6935259744753nm正权重且无提前CCD遮挡，不使用FSR上端作为见证。


## 最终复现入口

环境Python3.12.4/Optiland distribution0.6.2(module0.6.1)/NumPy1.26.4/SciPy1.13.1；本地确定性CPU<=4，无随机数/远程。
实际执行端版本：stage2a/run_native_prism_screen.py首次原生单60六级，summary失败但raw保留；repair_single60_source_map_v2_retry1.py补侧车，summarize_single60_raw_v2.py只从原raw恢复摘要；run_native_prism_screen_v2_retry1.py续跑两双棱镜，日志logs/run_native_prism_screen_v2.log。中间稿/失败日志保留。实际几何只读effective_config_v2.json，不能用历史active_config冒充实际版本。

仓库根目录、指定环境python -B -X utf8，设置OPENBLAS_NUM_THREADS=4。以下review脚本均已实际执行：
- audit_executor_{single60,double25,double40}_raw_v1.py：全部18raw独立接口/源/波长/像元/Snell/CCD遮挡复算，无新传播。
- audit_executor_{single60,double25,double40}_fresh_collision.py：各2条新原生反例。
- audit_executor_single60_sidecars.py：6原raw/6修正侧车hash、索引及loss掩码核验。
- audit_executor_witness_paths_config.py：6反例有限面顺序和有效配置精确匹配。
- summarize_candidate_comparison.py：三候选最终汇总，不重归一化幸存光线。
- plot_executor_single60_audit.py：真实六级样本及同像元图，已生成并查看。

共享原生构建器为review/audit_physical_prism_preflight_v1.py的build/camera_after，执行端variant给出实际面，6反例原生重建已运行。models下序列JSON含自定义材料/光栅，仅作参考，不宣称通用裸JSON反序列化通过。

主运行拒绝覆盖原raw；不要直接从头在交付目录重跑。优先复算审查或6反例；确需重做，应在新的隔离目录版本中明确改OUT/配置/只读参考路径，不删或覆盖历史结果。源和参数没变，不重复完整原生计算。
单60旧core_xy_source_mm、snell_loss_by_face及guard sentinel废弃，使用source_index_repair_v2；两双棱镜v2的逐行core/ID/loss正确。条件权重每lambda和1，9节点平均除9；边界guard权重0但保留几何状态。18/14/12仅正权重去提前CCD遮挡；55+25执行摘要17对包含guard，口径不同不覆盖。

final_review_manifest.json绑定本阶段工作文件及双方wiki；清单自身及验证输出不自绑定。verify_final_review_manifest.py只读核验输出final_manifest_verification.json。最终wiki报告FINAL_REVIEW.md区分L1、限定L2与未验证项。
