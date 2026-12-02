from pathlib import Path
import json,hashlib,platform,importlib.metadata
R=Path(__file__).resolve().parent;ROOT=R.parents[3];WORK=R.parent;E=WORK/'stage2a';W=ROOT/'wiki/01_Projects/Optiland_Five_Fiber_Redesign_Review_20261109';EW=ROOT/'wiki/01_Projects/Optiland_Five_Fiber_Redesign_20261109'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 data=json.loads((R/'candidate_comparison_independent.json').read_text());side=json.loads((R/'executor_single60_sidecar_audit.json').read_text());assert side['status']=='PASS_METADATA_ONLY_CORRECTION'
 for kind in ['single60','double25','double40']:
  a=json.loads((R/f'executor_{kind}_raw_audit_v1.json').read_text());fresh=json.loads((R/f'executor_{kind}_fresh_collision.json').read_text());assert fresh['both_hit_expected_pixel']
  for row in a['rows']:
   assert all(row[k] for k in ['ray_id_ok','lambda_index_ok','fiber_index_ok','pupil_index_ok','pixel_indices_equal']);assert row['exact_lambda_max_error_nm']==0 and row['source_field_max_error_mm']<1e-12 and row['source_direction_max_error']<1e-12 and row['CCD_uv_max_error_mm']<1e-12 and row['forward_segment_negative_live']==0
   for q in row['snell']:assert q['TIR_incoming_live']==0 and q['max_direction_error']<1e-12 and q['plane_max_error_mm']<1e-10
 report='''# 阶段2A最终独立审查：三组改造参数均不通过

任务TASK_OPTILAND_FIVE_FIBER_REDESIGN_20261109_02A；2026-11-09。

**有界改造预筛与独立审查完成；三组已测试参数均有原生同像元反例，尚未获得五条空间独立完整光谱。** 这不是五纤原理不可行，也不排除其他处方；本轮未做全空间优化。

## 实际处方与执行

真实输入仍为5根圆芯200um/外径400um/NA0.22，无单纤微透镜；du横排，不转机械阵列，原-15deg源帧变换一次。三候选均为理想公共各向同性入口倍率M=.1、物理p=.8mm；芯和阵列中心同时缩像，没有裁成旧20x30um狭缝。中继只是理想输入边界，没有实体中继处方。

实际实体CaF2几何为400nm最小偏向单60deg、原55deg+最小偏向25deg、原55deg+最小偏向40deg；串联空气参考间隔100mm，内部参考路径45mm。有效文件为stage2a/effective_config_v2.json，包含全部面法线/中心、OAP/CCD姿态。历史active_config及候选表曾记载固定入口60deg和120/30mm，已保留但不能当本次实际处方。

光栅54.49线/mm、25mm瞳、理想准直f300mm；原生OAP f298.975669mm、离轴35mm、口径68mm保持，只随400nm出口主光线整体刚性重定位。实际CCD4096方阵/13.5um，在同一焦平面比较2048区域；没有换理想相机或平移旧图模拟五路。

执行端三候选各6代表级44、45、46、66、90、131；每级9个严格半开FSR波长，5纤，96芯内+16芯边界、24瞳内+16瞳边界，共3,628,800条原生光线。边界guard辐射权重0；每波长条件权重和1，九点离散平均须除9。没有对失败候选扩算完整88级，也未做五路连续lambda-power提取。

## 独立核验与判断

本线程读取全部18个原始文件，逐行重算源/波长/像元和原生逐面Snell、平面、CCD提前相交。源及波长误差0，CCD坐标差<8e-15mm，Snell向量残差<2.6e-15。各候选再独立重建2条原生光线，共6条，全部重现同像元。这些反例位于半开FSR内部、具有正条件权重，路径无提前CCD或非预期棱镜有限面截获。

| 实际方案，均M=.1/p=.8mm | 正权重且去CCD提前遮挡后的采样fiber/order重叠对 | 新原生同像元反例(4096零基) | 判断 |
|---|---:|---|---|
| 单60deg | 18 | m44，598.6935259744753nm，Fiber1/2，(2342,2949) | 不通过 |
| 55deg+25deg | 14 | m44，598.6935259744753nm，Fiber1/2，(2342,2994) | 不通过 |
| 55deg+40deg | 12 | m44，593.4676298723762nm，Fiber1/2，(1939,3052) | 不通过 |

只统计6级稀疏样本，不是全部440条谱带验证或串扰功率。执行端55+25摘要的17对包含零权重guard，本表14对只取正权重；两种定义保留。18降到12不能作为性能排名：更强棱镜同时丢光，幸存集不同。

## 改造可适配性

- 仅入口缩像不足。本线程另实追829440条原55/OAP局部光线，M=.1/p=.8和非等倍率(.1,.025)/p=.4均有不同纤同像元见证。1536条点源有限瞳几何诊断在约577–580nm给出已采样法向束宽约44um，大于部分方案约20um纤间像距；缩芯不能消去有限瞳像差。该宽度未证明收敛，也不是衍射PSF。
- 增强交叉色散须联动口径和成像。131级约200nm代表样本，到4096的已接收瞳内条件平均保留比例：单60约100%，55+25约55.46%，55+40约24.58%；后两有棱镜/OAP截光。这不是收敛效率或光纤总功率。
- 直接放大实体CCD会自遮挡。4096面在末棱镜到OAP段提前拦光；代表条件的离散条件权重平均可达25%、36.46%、37.5%。顺序追迹本身不自动处理这一提前相交。原2048在已检查条件无此提前CCD遮挡，但UV超界，不能据此宣称全带可用。
- 矩形CCD配合面内偏移值得后续验证。独立单60代表样本给出2048x2112、13.5um、焦面v中心移约-1.60949mm的覆盖建议，无这些样本的提前CCD相交；仅从原始状态得到的布局建议，未在新矩形中原生重建/全带验收，也不消除纤间重叠。双棱镜幸存包络不能代替完整光束范围。

原f300mm/25mm瞳轴上NA_accept约.0416305；NA.22均匀辐亮度、理想M=.1入口接收预算约.0358079%，非等倍率(.1,.025)约.00895197%。没有实体中继/离轴耦合验证，不能当硬件总效率，后端损失须另计且不得重归一化抹去。

下一轮建议先联合优化有限瞳成像像差、成像镜及焦面布局，再定入口倍率、物理中心距和交叉色散强度。仍保留真实200um/NA.22及机械du横排；若改OAP处方或加入成像校正元件，须单列新版本，不悄然替换本轮冻结相机。本阶段在失败门槛停止，未启动新相机优化/PSF/COMSOL/密集提取。

## 归档与证据边界

单60首次摘要因Q.as_matrix错误中止，6原raw已保存且未重追迹；其畸形旧core_xy_source_mm、重复guard ID和错位loss mask已废弃，6份source_index_repair_v2经本线程hash/逐行核验通过。两双棱镜v2原始逐行core/唯一ID/loss mask核验通过。失败脚本、日志和历史配置均保留。

执行线程最终自然语言回复漂移到旧20x30um均匀谱，未用作本阶段证据；本报告依据明确task_id的实际文件及独立计算。阶段由父线程归档收尾，执行wiki旧pending文字以末尾审查更新为准。

L1：指定原生模型运行、原始数据可读、可用实际构建脚本重建，6条见证已重新执行。有限L2：源/波长/像元/方向一致性、Snell及构造性空间分离失败得到独立证据；局部Jacobian差分稳定。未证明完整88级新处方、芯/瞳/连续波长支持收敛、精确间隙收敛、波动PSF、串扰功率、五路完整谱恢复、全带0.04nm或硬件L3。

实际代码/模型参考JSON/原数据：work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1/stage2a/。
独立审查、复现、图与清单：同任务review/REPRODUCE.md、candidate_comparison_independent.json、executor_single60_independent_audit.png、final_review_manifest.json。图是六级稀疏样本与局部单色反例，非五条连续谱。
'''
 (W/'FINAL_REVIEW.md').write_text(report,encoding='utf8')
 (W/'TASK_STATE.md').write_text('# 五纤改造阶段2A已完成\n\nTASK_OPTILAND_FIVE_FIBER_REDESIGN_20261109_02A。三组候选均不通过空间互不重叠门槛；不是五纤原理不可行。已审18原生raw共3628800条，另重建6条同像元见证，源/像元/Snell/实际配置/有限面顺序核验。单60六修正侧车通过，双棱镜新源/loss接口正确。\n实际几何：stage2a/effective_config_v2.json；结论FINAL_REVIEW.md；复现work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1/review/REPRODUCE.md。\n停止：未扩算完整88级、未进入PSF/提取/COMSOL或改相机；建议下轮联合成像校正与焦面设计，再评估入口/中心距/交叉色散。验证仅L1及限定L2，不证明硬件L3或全带0.04nm。\n',encoding='utf8')
 records=[]
 for name in ['TASK_STATE.md','sources.md','log.md']:
  p=EW/name;old=p.read_bytes();tail='\n\n## 2026-11-09 父线程阶段2A收尾\n\n三候选原生预筛均已完成，共3,628,800条；父线程读取18raw并新追迹6条反例，单60/55+25/55+40均不通过空间分离门槛，不升完整88级。有效几何stage2a/effective_config_v2.json。最终审查和复现见wiki/01_Projects/Optiland_Five_Fiber_Redesign_Review_20261109/FINAL_REVIEW.md及同任务work/review/REPRODUCE.md。旧pending仅为历史，线程结尾旧均匀谱回复未采信。本阶段由父线程归档收尾并停止。\n';p.write_bytes(old+tail.encode('utf8'));records.append({'path':p.relative_to(ROOT).as_posix(),'old_prefix_bytes':len(old),'old_prefix_sha256':hashlib.sha256(old).hexdigest()})
 (R/'executor_wiki_append_only_record.json').write_text(json.dumps(records,indent=2),encoding='utf8')
 with (W/'sources.md').open('a',encoding='utf8') as f:f.write('\n- FINAL_REVIEW.md、同任务work/review/candidate_comparison_independent.json：三候选最终结论。\n- review/executor_*_raw_audit_v1.json、*_fresh_collision.json、executor_witness_path_and_config_audit.json：全部18raw与6新原生反例。\n- stage2a/effective_config_v2.json：实际最小偏向几何；review/final_review_manifest.json：新任务全部数据/代码/文档hash。\n')
 with (W/'log.md').open('a',encoding='utf8') as f:f.write('\n阶段2A最终完成：18原生raw/3628800条独立源/像元/Snell/CCD遮挡复算，三候选正权重组对重叠18/14/12；6新原生反例及实际配置/有限面顺序通过核对。单60侧车通过；两双棱镜正确源/loss掩码通过。执行线程末回复漂移旧任务，未采信；本线程实际文件归档收尾。执行wiki仅追加收尾，不改旧前缀。不进入全带/PSF/COMSOL/新相机优化。首次父归档脚本写入因嵌套引号语法错误中止，未写文件，已纠正外层字符串后执行。\n')
 with (R/'REPRODUCE.md').open('a',encoding='utf8') as f:f.write('''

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
''')
 summary={'task_id':data['task_id'],'review_status':'COMPLETE_THREE_CANDIDATES_REJECTED','executor_thread_status_at_close':'idle; final old-task prose excluded','executor_native_rays':3628800,'new_native_witness_rays':6,'spatial_separation_pass':False,'full88_run':False,'PSF_or_resolution_validated':False,'no_next_phase_started':True,'actual_geometry_sha256':sha(E/'effective_config_v2.json'),'comparison':data,'python':platform.python_version(),'optiland_distribution':importlib.metadata.version('optiland')}
 (R/'FINAL_REVIEW_SUMMARY.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
 excludes={R/'final_review_manifest.json',R/'final_manifest_verification.json'};files=[]
 for folder in [WORK,W,EW]:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and p not in excludes and '__pycache__' not in p.parts:files.append({'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
 (R/'final_review_manifest.json').write_text(json.dumps({'task_id':data['task_id'],'scope':'All stage2A work and both wiki folders; self/verification-output excluded','files':files},indent=2),encoding='utf8');print(json.dumps({'status':summary['review_status'],'manifest_files':len(files),'manifest_sha256':sha(R/'final_review_manifest.json'),'report':(W/'FINAL_REVIEW.md').relative_to(ROOT).as_posix()},indent=2))
if __name__=='__main__':main()
