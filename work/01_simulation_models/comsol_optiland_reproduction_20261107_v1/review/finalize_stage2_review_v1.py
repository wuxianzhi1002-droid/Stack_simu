"""Bind executed stage2 audits and record qualified acceptance, no new solves."""
from pathlib import Path
import json,hashlib
p=Path(__file__).resolve().parent;t=p.parent;root=p.parents[3];wiki=root/'wiki/01_Projects/COMSOL_Optiland_Review_20261107'
def load(f):return json.loads(f.read_text(encoding='utf8'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
orders={};checks=0;files=[]
for f in sorted(p.glob('stage2_*audit_v*.json')):
 r=load(f)
 if r.get('status')=='PASS_SELECTED_STAGE2_NATIVE_ORDERS':
  assert all(r['checks'].values())
  for o in r['orders']:
   assert o['order'] not in orders;orders[o['order']]=o
  checks+=len(r['checks']);files.append({'file':f.name,'sha256':sha(f)})
assert set(orders)==set(range(44,132));extra={}
for name in ['stage2_calibration_audit_v1.json','stage2_paths_audit_v1.json','stage2_delivery_audit_v1.json','stage2_all_local_envelopes_audit_v1.json','stage2_native_endpoints_audit_v2.json']:
 r=load(p/name);assert r['status'].startswith('PASS') and all(r['checks'].values());extra[name]=r;files.append({'file':name,'sha256':sha(p/name)})
g=extra['stage2_all_local_envelopes_audit_v1.json'];c=extra['stage2_calibration_audit_v1.json'];n=extra['stage2_native_endpoints_audit_v2.json']
r={'task_id':'TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01','status':'PASS_QUALIFIED_STAGE2_L2','orders':88,'native_base_science_conditions':7037184,'native_holdout_science_conditions':413952,'calibration_conditions':760320,'prior_stage1_reused_science_conditions':9408,'independent_per_order_checks':checks,'anchor_max_mm':max(x['anchor_max_mm'] for x in orders.values()),'holdout_max_mm':max(x['holdout_max_mm'] for x in orders.values()),'calibration_heldout_max_nm':max(x['heldout_max_nm'] for x in c['orders']),'calibration_heldout_max_normal_pixel':max(x['heldout_max_normal_pixel'] for x in c['orders']),'minimum_local_conservative_gap_mm':g['minimum_conservative_cross_gap_mm'],'minimum_interpolated_CCD_margin_mm':g['minimum_conservative_CCD_edge_margin_mm'],'actual_native_reload':n,'stage2_manifest_sha256':sha(t/'stage2/stage2_manifest_v1.json'),'evidence':files,'limits':['Fixed4704-ray sampling,17 native nodes plus one holdout/order.','Bezier enclosures cover fixed PCHIP curves, not untraced native optics or diffraction/scatter.','No hardware/L3 or fullband0.04nm claim; CCD closure remains stages3/4.']}
f=p/'stage2_review_summary_v1.json';assert not f.exists();f.write_text(json.dumps(r,indent=2),encoding='utf8')
lines=['# 阶段2独立审查：通过（限定L2）','任务'+r['task_id']+'；2026-11-09。执行线程只读交付确认turn01a1bbed-508f-7c60-8aaa-c5f9f61c6ea7。',
'88级基础科学核7037184条、留出413952条、独立标定760320条。44级两个基础波长9408条科学数据来自阶段1；补充/重试不重复计新物理条件。',
f"88级逐光线原始/cache/同输入Optiland/独立留出共{checks}项检查通过；最大CCD差{r['anchor_max_mm']:.12g}mm（门槛.00135），留出{r['holdout_max_mm']:.12g}mm（门槛.000675）。",
f"标定970检查通过，45质心拟合/40留出每级；最大波长误差{r['calibration_heldout_max_nm']:.12g}nm，法向等效{r['calibration_heldout_max_normal_pixel']:.12g}pixel。",
f"分段Bezier包络包含全部4704参数曲线及原生留出点，88级/87对通过；保守最小间隔{r['minimum_local_conservative_gap_mm']:.12g}mm，CCD余量{r['minimum_interpolated_CCD_margin_mm']:.12g}mm。44-72复用早期结果，尾部72-131仅为新边界重建72。",
'整级凸包的非正间隔属曲率凸化的过度包络；原报告保留，采用仍保守的完整分段包络复审。光路/射线/阈值未改变。',
'1590文件6854865373字节及17冻结输入/处方SHA核对通过；manifest SHA '+r['stage2_manifest_sha256'],
f"实际独立重开order88代表mph，5184条射线、实际λ={n['lambda_nm']}nm；科学/标定端点与cache最大差{n['science_endpoint_max_mm']:.12g}/{n['calibration_endpoint_max_mm']:.12g}mm；源模型SHA{n['model_sha256']}未改。",
'原生读取器V1错误调用getInt，编译未产class但COMSOL返回0；失败日志保留。V2使用已验证getString并检查class，原生重开和端点检查均实际通过。报告order/order_m修正也仅影响报告字段。',
'范围：固定采样/冻结几何与色散的跨求解器限定L2。PCHIP包络不证明未追迹native连续误差或衍射/散射/硬件L3/真实效率/全带.04nm；路径为采样转向及阶段1stop诊断，并非全事件日志。',
'代码、实际命令及机读证据：work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/REPRODUCE.md和stage2_review_summary_v1.json。阶段2允许进入3；4/5仍须逐阶段审查。']
(wiki/'STAGE2_REVIEW.md').write_text('\n\n'.join(lines)+'\n',encoding='utf8')
state=wiki/'TASK_STATE.md';(wiki/'TASK_STATE_BEFORE_STAGE3_20261109.md').write_text(state.read_text(encoding='utf8'),encoding='utf8')
state.write_text('# Task State\n任务TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01；2026-11-09用户额度恢复并明确继续。\n\n阶段0/1/2已通过独立审查，见STAGE2_REVIEW.md。原生88级全部完成，不再重算；当前派阶段3均匀谱CCD/盲提取，4/5未派发。执行local/01a1a58e-314b-7e03-85de-1bb93f8347c2；root审查。\n\n主目录work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/；实际审查代码/报告/原生日志及命令在review/REPRODUCE.md。阶段2原生重开5184条端点通过，1590交付文件及冻结输入hash通过。源模型/η/探测器不改，旧Optiland/COMSOL只读，最多4核。\n\n完整分段Bezier包络通过88级/87对；整级凸包过度保守的失败保留并限定解释。仅固定PCHIP几何/离散原生与限定L2，不宣称L3、真实效率或全带.04nm。\n\n下一步派STAGE3.md并read_thread/读取实际CCD/calibration/flat/CSV审查；通过后自动派4，失败只修正本阶段。历史快照见TASK_STATE_BEFORE_STAGE3_20261109.md及log.md。当前无须维持原COMSOL批处理。\n',encoding='utf8')
for name in ['log.md','sources.md']:
 with (wiki/name).open('a',encoding='utf8') as h:h.write('\n2026-11-09阶段2最终审查通过，见STAGE2_REVIEW.md和work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/stage2_review_summary_v1.json；不重算原生，进入阶段3。\n')
print(json.dumps({k:r[k] for k in ['status','orders','independent_per_order_checks','anchor_max_mm','holdout_max_mm','stage2_manifest_sha256']},indent=2))
