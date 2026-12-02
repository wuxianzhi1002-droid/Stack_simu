# Finalize the independent review; no producer/science files are changed.
from pathlib import Path
import json,hashlib
P=Path(__file__).resolve().parent;D=P.parent;ROOT=P.parents[3];W=ROOT/'wiki/01_Projects/Optiland_Five_Fiber_Adaptation_Review_20261109'
def jr(f):return json.loads(f.read_text(encoding='utf-8'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
g=jr(P/'independent_geometry_audit_v1.json');n=jr(P/'native_subset_audit_v1.json');c=jr(P/'native_collision_audit_v1.json');m=jr(P/'metadata_v3_audit_final.json');assert not g['failed'] and not n['failed'] and not m['failed'];assert c['status'].startswith('PASS');assert sha(D/'source_index_v3_manifest.json')==m['source_manifest_sha256'];assert sha(D/'run_manifest.json')==g['manifest_sha256']
report='''# 首阶段独立审查R2：评估完成，固定结构五纤适配不通过

任务TASK_OPTILAND_FIVE_FIBER_ADAPTATION_20261109_01；日期2026-11-09。本报告取代R1的“归档待修正”状态，保留R1及原始数据。

**最终判断：首阶段已完成，否定几何结论及修正归档通过独立核查；当前固定主体不满足200um全芯五纤的空间分离要求。仅改变光纤中心距不能解决中央通道本身的级次重叠。** 这不等于五纤光谱仪原理不可行，而是当前冻结处方与规定输入不满足本次空间分离门槛。

## 用户输入与结构

五根圆芯直径200um、总外径400um、NA0.22，无出口微透镜；沿原入口du宽度方向横排，保留原-15deg变换一次。p400预览中心du=(-800,-400,0,400,800)um。光栅54.49线/mm、55deg CaF2棱镜、现有离轴抛物面、25mm光瞳、理想f_col300mm、2048x2048且13.5um像元CCD均固定。没有把圆芯裁成旧20x30um狭缝，也没有在CCD后平移旧图模拟五路。

## 独立复核结果

| 检查 | 实际结果 |
|---|---|
| 原交付文件 | 初审227个清单文件hash全部匹配；修正后原科学文件仍保持原hash，执行wiki仅在旧内容后追加说明 |
| 中央单纤全带离散扫描 | 88级、每级9波长、7,299,072条原生光线；原始位置、状态、权重及CCD分箱已读取复算 |
| p400五纤离散预览 | 36,495,360条；本线程重算五路强度和、全部fiber/order像元分组及逐组重叠 |
| 中央关键重叠 | 45级580.1614901745317nm与46级567.5806377802955nm：粗样本共享113像元；8x64圆芯/瞳面各512点时共享123像元；执行端10x96组合记录128像元 |
| 关键波长加密 | 从两级各17点的原始整数像元重新比较17x17组合，确认17组波长对共享CCD像元 |
| 五纤共享像元 | 204,897个像元被多个fiber/order组合占用，共779对相交组合；逐组合支持做一像元方形扩张后333,841个共享像元 |
| 截光和CCD覆盖 | 在已接受瞳面、已采样波长/圆芯/瞳点下，逐面均有效且在CCD内；不包含入口NA截光，也不是连续波长覆盖证明 |
| 新原生抽查 | 本线程独立重建原处方，重追迹18条代表光线；CCD坐标最大差约4.66e-7mm，源方向差约1.04e-8 |
| 新原生重叠见证 | 另直接重追迹两条来自不同级次/波长的光线，均实际命中同一固定CCD像元(ix=892,iy=1878，零基) |

两条新原生见证光线：45级原编号70298，CCD(u,v)=(-1.76892873186,11.54169719534)mm；46级原编号128999，CCD(u,v)=(-1.76851418241,11.53157634738)mm。不同波长在同一像元内无法满足本阶段要求的空间支撑互不重叠。它们是新执行的原生传播结果，不依赖凸包相交判定，也不是人为移动旧像元。

因此停止中心距扫描符合原阶段门槛：中央光纤在所有允许的对称p取值下仍位于du=0，移动其余四根光纤不能消除该中央通道自身的重叠。当前结果没有产生或恢复五条独立完整光谱；所交付的是全部88级的稀疏几何预览。

## 修正事项及数值范围

1. 发现原central_ray_hits和direct_worst文件的逐光线core_xy_mm按tile保存，实际输入是core外循环/pupil内循环，应使用repeat索引。问题影响源坐标归档关联，不改变实际原生输入/CCD端点。原科学npz完全保留；新增90个源索引sidecar，当前有效版本为source_index_v3/，v2仅作历史。
2. 本线程独立核验90个sidecar、7,823,360条源索引：ray/core/pupil/wavelength逐行一致；重建-15deg单次变换后的源方向与原source_lmn最大差2.83546e-8。中央独立局部fiber_id_local=1明确映射到五纤array_fiber_id=3。根据冻结FSR端点恢复float64的9点波长，纠正790个原float32标签的精度损失，未改变任何追迹端点。
3. 精确有符号SAT负间隙从8x64到10x96变化0.1263688像元，超过原0.1像元门槛，**不能宣布完整间隙收敛**。末两档光束宽度最大变化0.74634%，满足2%宽度诊断。共享像元后最小像元距离为0，只能表示发生重叠，不能用它替代精确SAT间隙收敛。
4. 因此本阶段可支持“重叠存在稳健、当前空间分离门槛失败”，不支持精确重叠宽度已完全收敛、连续全带合格、实际串扰率或分辨率验收。没有通过放宽阈值、改变主体或裁小圆芯消除失败。

源修正补充清单source_index_v3_manifest.json最终SHA256：04f60ff4fa52326bc202802c1c540dd01c0ae8733b6a548a748e15b2459bc49f。原run_manifest.json保持SHA256：91be73f1a7189db4750ce1e183e70a53145a266471d96a35c2db923e29dfbe79。新清单绑定90个原父文件/90个有效sidecar、历史v2、冻结FSR及15项修正代码/说明/日志/wiki文件；本线程已实际校验这些hash。

本线程首轮元数据审查将3份已授权追加说明的执行wiki也误列为必须整文件不变，因此失败记录保留；后续严格核对旧字节前缀hash不变、追加后的文档由补充清单绑定。科学数据始终要求整文件原hash一致。这是审查口径修正，不是放宽光学或数值门槛。

## 入口NA与后续范围

按现有300mm理想准直焦距/25mm瞳，NA_acc约0.0416305。假设NA0.22锥内均匀辐亮度，轴上入口接收预算约3.58079%。这是解析入口预算，尚无实体光纤/准直器耦合追迹，不能称真实总效率或把后端瞳内无损解释成接收100%。

本阶段仅几何光学，无波动PSF、真实光栅效率、硬件绝对功率或L3。已测试点都在CCD里，只说明没有在这些样本上越界，不代表五路可分离。下一步若继续，需要另行评估入口成像/交叉色散/探测器布局等改造，同时考虑NA与通光量；本次没有启动任何改造、提取、PSF或COMSOL任务。

## 文件入口与复现

任务目录：work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/。

- figures/central_worst_overlap_zoom.png：中央单纤两级同像元重叠图。
- figures/five_fiber_p400_preview.png：五路稀疏原生几何图及同一CCD强度和；不是密集连续谱图。
- stage1_final_summary.json、active_config.json：原执行设置和摘要，需结合后续REVIEW_METADATA_FIX.md、geometry_convergence_supplement.json阅读收敛范围。
- source_index_v3_manifest.json及source_index_v3/：有效索引与精确波长，旧core_xy_mm不再作为逐光线坐标来源。
- review/independent_geometry_audit_v1.json、native_subset_audit_v1.json、native_collision_audit_v1.json、metadata_v3_audit_final.json：本线程实际独立结果；实际执行代码和复现命令见review/REPRODUCE.md。

执行线程的最新自然语言回复转回旧均匀谱说明，不能用作本次五纤交付结论。本审查依据明确task_id的实际原始文件、有效修正清单及本线程独立计算，不混用旧单狭缝均匀谱结论。

首阶段至此完成并停止。设计适配不通过，否定结论已独立确认；精确SAT间隙未完全收敛的限制保留，不自动派发下一阶段。
'''
f=W/'STAGE1_REVIEW_R2.md';assert not f.exists();f.write_text(report,encoding='utf-8')
(W/'TASK_STATE.md').write_text('''# Task State
任务TASK_OPTILAND_FIVE_FIBER_ADAPTATION_20261109_01；2026-11-09首阶段独立审查完成。
状态STAGE1_COMPLETE_NEGATIVE_ADAPTATION_CONFIRMED；见STAGE1_REVIEW_R2.md。
固定200um全芯/400um外径/NA0.22、du横排和原主体下，中央通道45/46级共享像元；五纤p400也共享像元。设计不满足空间分离门槛，停止中心距扫描合理。
原科学文件hash未变；源坐标关联已用90个有效v3 sidecar修正，并明确中央array_fiber_id=3及float64波长。本线程实际核验全部原始光线、hash、逐像元重叠及有效sidecar；重追迹18条对照和2条同像元见证。
有效补充manifest hash=04f60ff4fa52326bc202802c1c540dd01c0ae8733b6a548a748e15b2459bc49f；原run manifest=91be73f1a7189db4750ce1e183e70a53145a266471d96a35c2db923e29dfbe79。
宽度末档变化<2%，但SAT有符号间隙变化0.12637像元>0.1，完整间隙未收敛；只认可重叠存在稳健，不声明真实串扰/PSF/分辨率/连续全带合格。
执行线程local/01a1a760-57c7-7fd3-9af7-a5c64904f62b已idle。其最终文字转回旧均匀谱，本审查只绑定本任务实际文件及独立结果。
无待执行阶段；本次没有派发主体改造、提取、PSF、COMSOL或远程运行。若继续必须由用户另行确定改造范围。
''',encoding='utf-8')
for name,line in [('sources.md','最终R2独立证据：新任务review/native_collision_audit_v1.json（两条新原生射线实际同像元）；metadata_v3_audit_final.json（90有效sidecar、原科学hash及15补充资料）；STAGE1_REVIEW_R2.md。'),('log.md','2026-11-09 R2完成：否定几何结论确认，元数据关联/精确波长/中央通道映射修正通过，原科学端点未改。SAT负间隙0.1像元收敛门槛未满足，明确保留。没有派发下一阶段。')]:
 with (W/name).open('a',encoding='utf-8') as h:h.write('\n\n'+line+'\n')
with (P/'REPRODUCE.md').open('a',encoding='utf-8') as h:h.write('\nAdditional actually executed commands with the same runtime and -B -X utf8:\n- audit_native_collision_v1.py: two new native rays prove shared physical pixel(892,1878), PASS. NumPy1.26 emits a harmless array-to-float deprecation warning; execution succeeded and numerical values are retained.\n- audit_metadata_v3.py: source mapping passed but flagged three authorized append-only wiki changes; failed report retained.\n- audit_metadata_v3_r2.py: checks immutable original scientific files and exact preserved wiki prefixes; all90 source sidecars PASS.\n- audit_metadata_v3_final.py: also binds15 supplemental artifacts and final source manifest; PASS.\n- finalize_stage1_review.py: checks successful evidence before writing final root review/state, then separately freezes root review artifacts. No original science file writes or new optical phase.\n')
summary={'task_id':'TASK_OPTILAND_FIVE_FIBER_ADAPTATION_20261109_01','review_status':'COMPLETE_NEGATIVE_GEOMETRIC_FINDING_ACCEPTED','design_spatial_separation_pass':False,'exact_signed_gap_convergence_pass':False,'source_metadata_correction_pass':True,'original_manifest_sha256':sha(D/'run_manifest.json'),'source_manifest_sha256':sha(D/'source_index_v3_manifest.json'),'central_shared_pixels8x64':g['central_refined_shared_pixels'],'five_shared_pixels':g['five_multigroup_pixels'],'native_witness_pixel':[c['target_ix'],c['target_iy']],'no_next_stage_dispatched':True,'independent_results':[{'path':f.name,'sha256':sha(f)} for f in [P/'independent_geometry_audit_v1.json',P/'native_subset_audit_v1.json',P/'native_collision_audit_v1.json',P/'metadata_v3_audit_final.json']]};f=P/'review_summary.json';assert not f.exists();f.write_text(json.dumps(summary,indent=2),encoding='utf-8')
records=[]
for f in sorted(P.iterdir()):
 if f.is_file():records.append({'path':str(f.relative_to(ROOT)).replace(chr(92),'/'),'bytes':f.stat().st_size,'sha256':sha(f)})
wiki=[{'path':str(f.relative_to(ROOT)).replace(chr(92),'/'),'bytes':f.stat().st_size,'sha256':sha(f)} for f in sorted(W.rglob('*.md'))];out=P/'review_manifest.json';assert not out.exists();out.write_text(json.dumps({'task_id':summary['task_id'],'review_files':records,'wiki_files':wiki,'self_hash_excluded':True,'scope':'Independent review only; source/science producer manifest remains unchanged.'},indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(summary,indent=2))
