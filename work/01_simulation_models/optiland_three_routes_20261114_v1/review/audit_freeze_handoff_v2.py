from pathlib import Path
import json,hashlib,csv,time
import numpy as np
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';E=T/'mother/executor';O=T/'review';D=T/'dispatch';W=R/'wiki/01_Projects/Optiland_Three_Routes_Review_20261114'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();mf=E/'manifest_common_baseline_v1.json';expected='ae7f4abdb19ea5b6699a4ca4699f6a0a4cb05afa948a117b9b5a56a24222182a';assert sha(mf)==expected
m=json.loads(mf.read_text(encoding='utf8'));assert m['file_count']==len(m['files'])==4099;fail=[];t0=time.time()
for i,row in enumerate(m['files'],1):
 p=E/row['path'];assert p.resolve().is_relative_to(E.resolve())
 if not p.is_file() or p.stat().st_size!=row['bytes'] or sha(p)!=row['sha256']:fail.append(row['path'])
 if i%1000==0:print(json.dumps({'files_checked':i,'hash_mismatches':len(fail),'seconds':time.time()-t0}),flush=True)
assert not fail,fail
(O/'baseline_archive_hash_checkpoint_v2.json').write_text(json.dumps({'manifest_sha256':expected,'files_checked':len(m['files']),'hash_mismatches':fail}),encoding='utf8')
mg=json.loads((E/'checkpoints/edge_guard_manifest_v5.json').read_text());assert mg['core_boundary_radius_mm']==.1 and mg['pupil_guard_radius_mm']==12.5-mg['epsilon_mm']
seq=[v for v in mg.values() if isinstance(v,list) and len(v)==264 and all(isinstance(x,dict) and 'raw_file' in x for x in v)];assert len(seq)==1
first=E/'raw'/seq[0][0]['raw_file']
with np.load(first,allow_pickle=False) as z:
 core=np.linalg.norm(z['core_uv_mm'],axis=1);pupil=np.linalg.norm(z['mirror_xy_projected_mm']-[25,0],axis=1);assert np.max(abs(core-.1))<1e-12;assert np.max(abs(pupil-(12.5-1e-7)))<1e-12;assert np.all(z['zero_statistical_guard_weight']==0)
 guard_check={'sample_file':first.relative_to(R).as_posix(),'core_radius_minmax_mm':[float(core.min()),float(core.max())],'pupil_guard_radius_minmax_mm':[float(pupil.min()),float(pupil.max())],'zero_statistical_weights':True,'all_guard_files_bound_in_complete_manifest':True}
cfg=json.loads((D/'baseline_snapshot/candidate_entrance75_v1.json').read_text());fc=cfg['unchanged_downstream']['spectral_system']['prism_pose'];L=float(np.linalg.norm(np.array(fc[1]['center_design_mm'])-fc[0]['center_design_mm']));mat=json.loads((D/'baseline_snapshot/material_caf2_2014.json').read_text());u=.4**2;n400=float(np.sqrt(1+sum(a*u/(u-b) for a,b in zip(mat['A'],mat['B_um2']))))
notes=f'''# 共同基线冻结审查与阅读更正

任务TASK_OPTILAND_THREE_ROUTES_20261114_01。母线程阶段0正式文件：`mother/executor/COMMON_BASELINE_READY.md`（在executor目录，非mother根目录）。父线程已明确停止阶段0，后续仅各fork独立新目录工作。

协调审查实际核验母线程归档4099个文件的bytes与SHA256，0项不一致；manifest SHA256 `{expected}`。此前已独立核对1496正式raw、11489280条件源人口及CCD/权重接口，并有有限同像元混叠反例。最终guard直接抽查确为完整0.1mm芯半径与12.4999999mm瞳守卫，零统计权重；264个guard文件均绑定在已核验归档中。光学A1/A2/A3失败和A4–A7未验证仍原样保留。

## 需按实际模型理解的三处文字标签

1. READY里瞳守卫写成12.499999mm，但同时给ε=1e−7mm；实际JSON/守卫坐标为12.4999999mm。固定物理口径半径始终12.5mm，备用ε=1e−6的守卫才是12.499999mm。
2. 参数CSV与READY中“source_to_grating_reference=100mm”的名称不准确。实际candidate写的是入口OAP面片中心沿设计轴至光栅参考面的100mm；不是光纤源点到光栅的直线距离，也不是把源→OAP→光栅两段光路相加的总长度。实际坐标/反射入口定义正确，按模型配置为准。
3. 两棱镜面参考中心的欧氏距离为{L:.12g}mm，表示内部参考几何路长，不能当作nL光学路长或实体厚度。n(400nm)={n400:.12g}，该参考线的nL约{n400*L:.9g}mm。原文件的“glass optical path”标签应按几何参考段理解。

这些为标签更正，不改变源/几何/追迹数据/验收阈值。不修改已经冻结的mother归档，由本补充随fork携带。原始模型、冻结候选JSON和本更正优先于文字简称；不得据旧元数据f300/55°另造基线。

## 分支推进判断

**通过作为三路线共同比较基线的冻结检查。** 这是有效的有限原生几何负结果基准，不是仪器性能通过。fork须显式从既有母线程创建A/B/C，携带COMMON_CONTRACT、ROUTE描述和本更正。候选源或入口改变须重新验证全NA权重，不能重归一母线程已接受瞳；候选仍须实际执行全带/全纤/全场、A1–A7及全部交付。
'''
(D/'BASELINE_HANDOFF_REVIEW_v1.md').write_text(notes,encoding='utf8');(W/'BASELINE_FREEZE_REVIEW_v1.md').write_text(notes,encoding='utf8')
report={'task_id':m['task_id'],'baseline_manifest_sha256':expected,'files_independently_checked':4099,'hash_mismatches':fail,'final_guard_sample_check':guard_check,'label_errata':'dispatch/BASELINE_HANDOFF_REVIEW_v1.md','native_baseline_result':'A1/A2/A3 fail; A4-A7 unvalidated. Not hardware/system pass.','decision':'PASS_FOR_COMMON_COMPARISON_FREEZE_ONLY','seconds':time.time()-t0}
(O/'baseline_freeze_independent_audit_v1.json').write_text(json.dumps(report,indent=2),encoding='utf8')
for route in 'ABC':
 s=(D/f'FORK_{route}_PROMPT_v3.md').read_text(encoding='utf8').replace('mother/COMMON_BASELINE_READY.md','mother/executor/COMMON_BASELINE_READY.md')
 s+='\n冻结补充（启动前必读）：dispatch/BASELINE_HANDOFF_REVIEW_v1.md。母线程基线manifest SHA256='+expected+'，4099项已独立核验。按该补充纠正守卫小数、100mm参考段及45mm几何路长标签，不改变冻结模型。实际基线脚本/模型/参数表位于mother/executor，原始输入及baseline_snapshot均只读。母线程已完成本轮正式基线并停止，直接开始本路线设计，不恢复母线程阶段0/旧任务。\n'
 (D/f'FORK_{route}_PROMPT_v4.md').write_text(s,encoding='utf8')
print(json.dumps(report),flush=True)
