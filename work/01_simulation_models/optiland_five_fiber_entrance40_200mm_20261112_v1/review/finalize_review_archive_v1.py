from pathlib import Path
import json,hashlib
OUT=Path(__file__).resolve().parent;TASK=OUT.parent;ROOT=OUT.parents[3];E=TASK/'executor';W=ROOT/'wiki/01_Projects/Optiland_Five_Fiber_Entrance40_200mm_Review_20261112'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
mp=E/'manifest_entrance40_v1.json';m=json.loads(mp.read_text(encoding='utf8'));assert m['task_id']=='TASK_OPTILAND_FIVE_FIBER_ENTRANCE40_200MM_20261112_01';assert m['file_count']==len(m['files']);assert sha(mp)==(E/'manifest_entrance40_v1.sha256').read_text().split()[0]
rows=[];bad=[]
for r in m['files']:
 p=(E/r['path']).resolve();assert p.is_relative_to(E.resolve());good=p.is_file() and p.stat().st_size==r['bytes'] and sha(p)==r['sha256'];rows.append({'path':r['path'],'pass':good})
 if not good:bad.append(r['path'])
assert not bad,bad
manifest_by_path={x['path']:x for x in m['files']}
a=json.loads((OUT/'fullNA_independent_raw_audit_v1.json').read_text());c=json.loads((OUT/'coarse_downstream_independent_audit_v1.json').read_text());r=json.loads((OUT/'refinement_independent_raw_audit_v1.json').read_text())
for q in a['rows']:
 name='raw/fullNA_%s_fiber%s_v1.npz'%(q['level'],q['fiber']);assert manifest_by_path[name]['sha256']==q['raw_sha256']
for q in c['rows']:assert manifest_by_path['raw/downstream_order_m%03d_3wl_v1.npz'%q['order']]['sha256']==q['sha256']
refidx=json.loads((E/'results_refinement_v2.json').read_text())
for level,q in refidx['levels'].items():
 assert manifest_by_path['raw/'+q['scene']['scene_file']]['sha256']==q['scene']['scene_sha256']
 for run in q['runs']:assert manifest_by_path['raw/'+run['raw_file']]['sha256']==run['sha256']
# Native arrays in v2 full-NA are preserved bitwise; only labels and diagnostics differ.
import numpy as np
v2=[]
for lev in [2048,8192]:
 for fi in range(1,6):
  with np.load(E/'raw'/f'fullNA_{lev}_fiber{fi}_v1.npz') as z1,np.load(E/'raw'/f'fullNA_{lev}_fiber{fi}_v2.npz') as z2:
   for key in ['core_id','direction_id','wavelength_nm','core_uv_mm','direction_q_sin_theta','source_position_design_mm','source_direction_design','mirror_hit_design_mm','mirror_hit_parent_xyz_mm','mirror_output_direction_design','input_weight_full_NA','native_weight_after_mirror','mirror_accepted']:assert np.array_equal(z1[key],z2[key],equal_nan=True),key
   n=len(z1['core_id']);assert z2['fiber_id'].shape==(n,) and np.all(z2['fiber_id']==fi);v2.append({'level':lev,'fiber':fi,'native_arrays_unchanged':True,'ray_level_fiber_id_valid':True})
fi=json.loads((TASK/'dispatch/frozen_inputs_v1.json').read_text());frozen=[]
for q in fi['inputs']:
 p=ROOT/q['path'];ok=p.stat().st_size==q['bytes'] and sha(p)==q['sha256'];assert ok;frozen.append({'path':q['path'],'pass':ok})
oldfi=json.loads((ROOT/'work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1/dispatch/frozen_inputs_v1.json').read_text())
for q in oldfi['inputs']:
 p=ROOT/q['path'];assert p.stat().st_size==q['bytes'] and sha(p)==q['sha256']
res={'task_id':m['task_id'],'status':'ALL_CHECKED','executor_manifest_path':mp.relative_to(ROOT).as_posix(),'executor_manifest_sha256':sha(mp),'file_count':len(rows),'total_manifest_bytes':sum(q['bytes'] for q in m['files']),'mismatches':bad,'native_raw_hashes_match_previously_independently_audited_arrays':True,'fullNA_v2_label_repair_checks':v2,'new_frozen_inputs_checks':frozen,'nested_previous_frozen_inputs_count':len(oldfi['inputs']),'scientific_conclusion':'Entrance >40% finite geometric evidence passes; downstream complete five-spectrum route compatibility fails; hardware efficiency/PSF/mechanical CAD not qualified.'}
(OUT/'final_manifest_independent_audit_v1.json').write_text(json.dumps(res,indent=2,ensure_ascii=False),encoding='utf8')
report=W/'FINAL_REVIEW.md';s=report.read_text(encoding='utf8');s=s.replace('执行端清单的最终独立检查另记review/final_manifest_independent_audit_v1.json，仅在实际核验后生成。此处不提前声称该项通过；任务不启动新优化。',f"执行端清单独立核验{len(rows)}项文件的大小与SHA全部通过；manifest SHA256={sha(mp)}。原始数据哈希与此前独立审查绑定一致，完整NA v2逐ray标签修复不改变任何原生位置/方向/权重数组。新冻结输入5项和旧嵌套冻结输入{len(oldfi['inputs'])}项均通过。详见review/final_manifest_independent_audit_v1.json。任务完成，不启动新优化。");report.write_text(s,encoding='utf8')
state=W/'TASK_STATE.md';s=state.read_text(encoding='utf8');s=s.replace('科学计算与独立原始数据审查已完成，等待执行端最终报告、复现说明、图表和清单，再核验并归档。','任务完成。Optiland原生执行、独立审查与最终归档清单核验均已完成；入口目标通过有限几何验证，整机后级兼容失败。停止，不继续优化。');s=s.replace('光纤端面+有限镜片+传播到旧input参考面的采样光学包络装入75×60×120mm预留盒；盒是设计分配，镜架/接头/晶体侧壁/CAD未验证，不宣称整机200mm。','延伸至实际倾斜光栅对接的采样支持约41.20×26.19×116.90mm；含对接预留100×100×160mm。早期75×60×120mm只到旧input参考面。预留盒是设计分配，镜架/接头/晶体侧壁/CAD未验证，不宣称整机200mm。');s=s.replace('待办：核验执行端最终清单/报告；保存最终审查、复现说明与哈希。保持处方，停止进一步优化，不自动移动或扩大后级。',f'归档：执行端manifest共{len(rows)}项，大小/SHA全部通过，review/final_manifest_independent_audit_v1.json已保存。无待办优化；未通过的系统兼容与未证明项已记录。');state.write_text(s,encoding='utf8')
with (W/'log.md').open('a',encoding='utf8') as f:f.write(f'\n2026-11-13：本线程最终独立核验执行端{len(rows)}项大小及SHA；10个完整NA v2修标签件保留原生数组逐位一致；全部主/局部raw与此前审查hash一致。科学任务归档完成，入口有限L2通过、后级兼容失败。\n')
with (W/'sources.md').open('a',encoding='utf8') as f:f.write('\n- 同任务executor/manifest_entrance40_v1.json与review/final_manifest_independent_audit_v1.json：最终文件/源冻结/原始数据一致性核验。\n- 同任务executor/FINAL_REPORT.md、REPRODUCE.md、environment_versions.json：实际执行端交付。\n')
rr=OUT/'REPRODUCE.md';s=rr.read_text(encoding='utf8').replace('draw_entrance_review_v2.py','draw_entrance_review_v3.py');s+='\n补充实际执行：check_actual_grating_envelope_v1.py、diagnose_zero_CCD_v1.py及v2、audit_task_scope_recovery_v1.py、write_final_review_v1.py、finalize_review_archive_v1.py。均已本机执行；scope recovery只读重查旧353原文件并保存事件记录。最终归档步骤仅核验已有文件和写本任务review/wiki，不启动原生计算。完整仿真重跑应遵循executor/REPRODUCE.md在新隔离目录执行，不能直接重跑到本交付目录。\n';rr.write_text(s,encoding='utf8')
reviewfiles=[p for p in OUT.iterdir() if p.is_file() and p.name!='review_manifest_v1.json']+list(W.glob('*.md'))
rm={'task_id':m['task_id'],'files':[{'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(reviewfiles)],'executor_manifest_sha256':sha(mp),'status':'COMPLETE_SCOPED_REVIEW'};(OUT/'review_manifest_v1.json').write_text(json.dumps(rm,indent=2,ensure_ascii=False),encoding='utf8');print(json.dumps({k:v for k,v in res.items() if k not in ['fullNA_v2_label_repair_checks','new_frozen_inputs_checks']},ensure_ascii=False,indent=2))
