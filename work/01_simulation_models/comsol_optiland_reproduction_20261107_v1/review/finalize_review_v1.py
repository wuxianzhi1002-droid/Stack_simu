# Record final independent review and freeze its separate audit manifest.
from pathlib import Path
import json,hashlib
P=Path(__file__).resolve().parent;T=P.parent;ROOT=P.parents[3];W=ROOT/'wiki/01_Projects/COMSOL_Optiland_Review_20261107'
def jr(f):return json.loads(f.read_text(encoding='utf-8'))
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as x:
  for c in iter(lambda:x.read(1048576),b''):h.update(c)
 return h.hexdigest()
delivery=jr(P/'final_delivery_audit_v2.json');native=jr(P/'final_native_endpoints_audit_v2.json');conv=jr(P/'stage4_convergence_audit_v1.json');assert delivery['status']=='PASS_FINAL_DELIVERY_L1_QUALIFIED_L2' and not delivery['failed'];assert native['status'].startswith('PASS') and conv['status'].startswith('PASS');assert sha(T/'final_manifest.json')==delivery['final_manifest_sha256']
report='''# COMSOL与Optiland复现：最终独立审查

任务 `TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01`；2026-11-09。阶段0–5全部完成，结论 **PASS：L1运行/重新打开，以及限定假设下的L2数值一致性与光谱闭环**。这是冻结Optiland工程模型的COMSOL等价复现，不代表获得论文未公开的完整真实镜面处方。**当前设计不满足全波段Δλ≤0.04nm。**

## 文件入口

任务目录：`work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/`。以下stage路径相对于该目录。

- `README_FINAL.md`：统一入口，包括88级原生模型、原始日志、标定、独立平场、CCD、光谱CSV。`REPRODUCE_FINAL.md`和`FINAL_REPORT.md`：执行端复现与结果报告。
- 完整光路配置`stage1/stage1_full_400nm_config_v3.mph`；400nm求解模型`stage1/stage1_full_400nm_solved_v3.mph`。
- 实际重开的代表解`stage2/stage2_order_88_attempt01_representative_v4.mph`：m88、297.4727527934664nm、5184条（4704科学+480标定）。单个代表.mph不是全带CCD单次原生求解；全带使用原生核、留出验证的PCHIP插值与外部探测器合成。
- 均匀谱`stage3/science_frame_fine_v1.npz`、`stage3/recovered_uniform_v1.csv`、`stage3/uniform_recovery_residual_v1.png`。
- 21线`stage4/science_ccd_stage4_v1.npz`、`stage4/recovered_spectrum_stage4_v1.csv`、`21line_full_ccd_v1.png`、`21line_full_spectrum_v1.png`、`doublet_peak_valley_v1.png`。CSV区分输入等效W/nm与单元积分W，不是未校正的CCD端功率。
- `review/REPRODUCE.md`：本线程实际审查代码、失败记录、命令、独立统计及原生编译/读取日志。执行端README/报告保留“等待终审”的归档快照，本报告给出其后实际终审状态；不改写归档文件。

## 冻结系统参数

| 项目 | 有效设置 |
|---|---|
| 波段和级次 | 200–600nm，m44–131，共88级；半开FSR唯一路由 |
| 圆瞳和狭缝 | 25mm；20×30μm、−15°旋转一次；GL7×7×4×24=4704条加权科学射线/波长 |
| 准直入口 | f=300mm理想角度边界；未另建实体准直镜处方 |
| 反射光栅 | 54.49线/mm，周期18.351991191μm；名义入射46°、离面7.5°，实际全局方向见冻结向量 |
| 交叉色散 | 55° CaF₂棱镜，同一四项Sellmeier及环境归一化，原生折射传播 |
| 离轴相机 | R=−597.951338309mm，k=−1，f=298.975669154mm；离轴量35mm，清口径68mm，精确二次面和原生圆孔 |
| 固定CCD | 2048²，13.5μm像元，边长27.648mm；真实姿态/中心见frozen_prescription.json |
| 理想探测器 | η=0.25[1+0.20cos(2π(λ_nm−200)/400)]外部一次；QE0.8、曝光0.1s、2e/ADU、偏置100ADU、暗电流0.02e/pixel/s；无随机噪声期望图 |

## 各阶段审查

| 阶段 | 最终结果 |
|---|---|
| 0 环境和冻结 | 最小原生求解、保存、重开、冻结输入通过；STAGE0_REVIEW.md |
| 1 元件和完整光路 | 代表波长、逐面诊断、求解容差对照通过；旧近似曲面失败保留，最终精确二次面通过；STAGE1_REVIEW_R2.md |
| 2 全波段原生核 | 88级基础/留出、逐射线跨软件比较、新标定通过；最大CCD差1.22533e−6mm，独立核留出最大1.08253e−5mm；STAGE2_REVIEW.md |
| 3 均匀谱闭环 | 40000输出全部有效；内段RMS0.573708%、最大4.993558%（接近5%门槛）；全带积分误差0.00221992%；独立平场、0/0.5/1/2线性和账目通过；STAGE3_REVIEW.md |
| 4 21线闭环 | 总功率误差−0.0000136081%；最细档孤立线/边界线最大积分误差约0.59688%/2.62917%，小于原2%/5%门槛；线心、同法线宽及局部收敛通过；STAGE4_REVIEW.md |
| 5 归档终审 | 3840项目文件、118外部输入/报告、88代表模型索引、35文档链接、原生重新打开和5184端点核对通过 |

原生基础科学核7,037,184个射线条件；另413,952个独立留出科学条件，760,320个标定条件。m44两端点9408科学条件复用阶段1；重试与路径诊断另存。数据集条件数不是本次全新原生求解数。均匀谱主结果160,046个波长单元、21线81,389个单元均为核插值/求积，不能称新增原生追迹。

固定PCHIP分段Bezier保守包络核查88级/87对邻级，最小间隔35.52μm（2.63像元），最小CCD边缘余量2.03224mm。整级凸包填充曲率造成的虚假重叠已保留并解释。该证据只限定固定插值模型及实际留出，不是未追迹原生连续波长的严格误差界。

## 最终原生重开及归档证据

本线程实际用COMSOL6.3.0.290、最多4核编译`review/ReviewFinalNativeV1.java`，独立batch重新打开m88已求解模型与400nm完整配置；未重求解或保存源模型，未影响原有无关GUI。核查物理类型、光栅、棱镜材料表达式、OAP原生圆孔及CCD Freeze；配置m65与文档一致。

重新读出全部5184条光线真空波长、编号、初始点、末两点，重算实际CCD面U/V投影。与缓存最大差：科学7.93105e−13mm，标定7.23828e−13mm；来源、面内范围和冻结状态通过。见`review/final_native_endpoints_audit_v2.json`。

最终执行端清单SHA256：`f9299ea3c1f3e8927ad023289daa9c20902630bd98400599ce838429f8fb2ae6`。3840项目文件共8,283,101,434字节，118外部输入/报告均实际核对，无哈希错误、缺失或断链；见`review/final_delivery_audit_v2.json`。

原生重开时绑定的前一快照保存在`final_manifest_before_valley_figure_v1.json`，SHA256=726fde6ecdbb2ecad4f33d845bf626e38263c77e41660a81dfeb7e64785733c5。随后执行端补双线图及README入口；独立比对确认全部原生模型、原始数据和科学代码未变，因此同一模型字节的实际重开仍有效，没有重复运行已验证计算。

审查端点v1曾假设Windows路径统一斜杠；终审v1曾假定所有早期日志均打印保存文件名。失败代码/结果保留，v2统一路径并核对m44–47真实Java `m.save`和case8完成标记。属于审查接口修正，未放宽科学阈值或修改源模型。

## 分辨率及适用范围

最细档546.079、577.013、588.389、599.271nm孤立线FWHM约0.047474、0.051822、0.066510、0.051263nm。0.04nm间隔双线仍单峰；0.10nm间隔双线为双峰，扣背景后谷/平均峰约0.07057。**当前全带0.04nm未达标。** 更小输出单元不是光学分辨率；组合双线窗口FWHM不是孤立线LSF。

17窗口两种软件直接细提取至0.000125nm，4敏感窗口至0.00003125nm；38个方法/特征组合末两档满足已记录诊断容差。279.731nm末档FWHM约0.00609213nm，仍含0.006nm源本征线宽，不能直接当硬件仪器线宽。

L2限定冻结几何、固定狭缝/光瞳求积、唯一路由FSR、合成η/QE、面积提取算法及无随机噪声期望值。未证明硬件L3、绝对硬件功率、真实衍射效率/镀膜损耗、波动PSF、杂散光或连续瞳/狭缝采样收敛。路径状态部分由时间采样转向推断，并非完整事件历史。倾斜/弯曲谱带通过二维波长标定与面积提取恢复光谱，无需先把CCD原图旋转成水平线。

任务完成后停止，没有启动处方优化、远程计算或其他任务。实现全带0.04nm需要另行设计和验证，不能因复现成功而默认达标。
'''
f=W/'FINAL_REVIEW.md';assert not f.exists();f.write_text(report,encoding='utf-8')
state='''# Task State
任务TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01；2026-11-09最终完成。
阶段0–5完成，执行COMSOL线程local/01a1a58e-314b-7e03-85de-1bb93f8347c2已交付停止。本线程实际完成各阶段独立审查、最终原生重开及5184端点比较、3840项目/118外部输入hash、88模型索引和35文档链接核查。
最终结论PASS_FINAL_DELIVERY_L1_QUALIFIED_L2，见FINAL_REVIEW.md和work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/final_delivery_audit_v2.json。最终manifest SHA256=f9299ea3c1f3e8927ad023289daa9c20902630bd98400599ce838429f8fb2ae6。
旧Optiland/COMSOL只读；新计算、审查、资料限定已授权任务目录及wiki；源模型未改写，不重算已验证全带原生。实际代码、失败历史、命令和独立清单见review/REPRODUCE.md、review_manifest_final_v1.json。
当前全带0.04nm未达标、0.04nm双线未分开，未证明硬件L3/波动PSF/真实效率。性能限制不阻止冻结模型复现任务完成，不得宣称原始分辨率目标达标。
无待执行阶段。任务完成后停止，不自动优化处方或恢复其他/远程任务。
'''
(W/'TASK_STATE.md').write_text(state,encoding='utf-8')
for name,line in [('sources.md','最终独立证据：同任务review/review_final_native_result.json、final_native_endpoints_audit_v2.json、final_delivery_audit_v1/v2.json；最终清单final_manifest.json和5184原生端点日志。前后归档快照中原生模型/科学数据未变，详见FINAL_REVIEW.md。'),('log.md','2026-11-09阶段5和终审完成。实际重开代表解/完整配置，端点、全归档hash和文档入口通过。保留审查路径及早期日志格式修正的v1失败证据；不重算不变光学数据，不放宽门槛。冻结模型L1/限定L2完成；当前全带0.04nm未达标，任务停止。')]:
 with (W/name).open('a',encoding='utf-8') as h:h.write('\n\n'+line+'\n')
notice='''# 最终独立审查通知
任务TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01。阶段0–5最终独立审查完成并通过，见本目录FINAL_REVIEW.md及新任务review/final_delivery_audit_v2.json。最终清单SHA256=f9299ea3c1f3e8927ad023289daa9c20902630bd98400599ce838429f8fb2ae6；3840项目文件、118外部输入/报告、88代表模型索引及35链接实际核验。原生完整配置和m88代表解实际重开，5184端点与缓存一致。
仅告知审查结果，无需修改归档、重建清单或运行计算。保持阶段5交付停止。当前全带0.04nm未达标、0.04nm双线单峰的结果保留。若回复，仅文字确认，不修改文件。用户本轮任务已完成。
'''
(W/'prompts/FINAL_REVIEW_NOTICE.md').write_text(notice,encoding='utf-8')
with (P/'REPRODUCE.md').open('a',encoding='utf-8') as h:h.write('\n## Final native and archive audit (executed)\n`python review/run_final_native_review_v1.py --manifest final_manifest.json`: compile4.35s/read13.62s; actual native load of m88 saved solution and400nm config; explicit PASS; source unchanged; no re-solve.\n`python review/audit_final_native_endpoints_v1.py` failed only Windows slash-key schema, preserved failure JSON. `python review/audit_final_native_endpoints_v2.py` normalized keys; all5184 source/CCD endpoints PASS.\n`python review/audit_final_delivery_v1.py` actually hashed3840 project files8,283,101,434bytes plus118external inputs/reports; no hash/missing/link errors. Initially flagged earlylog filename omission and prior snapshot binding. `python review/audit_final_delivery_v2.py` bound exact old/new native hashes, retained pre-figure snapshot and actual Java-save provenance; PASS. No scientific threshold changes or repeated optical compute.\n`python review/finalize_review_v1.py` writes root FINAL_REVIEW/TASK_STATE/sources/log and freezes separate audit manifest. Python3.12.4 NumPy1.26.4 SciPy1.13.1 nativeCOMSOL6.3.0.290 max4cores. Deterministic, no random seed. Executor archive unchanged.\n')
out=P/'review_manifest_final_v1.json';assert not out.exists();records=[]
for f in sorted(P.rglob('*')):
 if f.is_file() and f!=out:records.append({'path':str(f.relative_to(ROOT)).replace(chr(92),'/'),'bytes':f.stat().st_size,'sha256':sha(f)})
wiki=[]
for f in sorted(W.rglob('*.md')):wiki.append({'path':str(f.relative_to(ROOT)).replace(chr(92),'/'),'bytes':f.stat().st_size,'sha256':sha(f)})
m={'task_id':'TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01','status':'COMPLETE_L1_QUALIFIED_L2_NO_FULLBAND_0P04NM','executor_manifest_sha256':sha(T/'final_manifest.json'),'review_files':records,'wiki_markdown':wiki,'self_hash_excluded':True};out.write_text(json.dumps(m,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps({'status':m['status'],'review_files':len(records),'wiki_files':len(wiki),'review_manifest_sha256':sha(out),'executor_manifest_sha256':m['executor_manifest_sha256']},indent=2))
