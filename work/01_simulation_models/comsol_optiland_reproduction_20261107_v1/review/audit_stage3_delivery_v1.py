"""Bind stage3 delivery, input hashes and independently computed numerical proof."""
from pathlib import Path
import json,hashlib,ast
p=Path(__file__).resolve().parent;t=p.parent;d=t/'stage3';root=p.parents[3];wiki=root/'wiki/01_Projects/COMSOL_Optiland_Review_20261107'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def load(f):return json.loads(f.read_text(encoding='utf8'))
m=load(d/'stage3_manifest_v1.json');checks={};size=0
for x in m['files']:
 f=d/x['name'];assert f.resolve().parent==d.resolve();checks['file:'+x['name']]=f.stat().st_size==x['bytes'] and sha(f)==x['sha256'];size+=f.stat().st_size
for x in load(d/'stage3_input_manifest_v1.json'):checks['input:'+x['path']]=sha(root/x['path'])==x['sha256']
num=load(p/'stage3_numerical_audit_v1.json');checks['independent_numeric']=num['status'].startswith('PASS') and all(num['checks'].values())
for x in num['data_sources']:checks['independent_source:'+x['name']]=sha(d/x['name'])==x['sha256']
owner=load(p/'stage3_owner_audit_v1.json');checks['independent_owner']=owner['status'].startswith('PASS') and all(owner['checks'].values()) and owner['geometry_calibration_sha256']==sha(d/'comsol_geometry_calibration_v1.npz')
flat=(d/'independent_flat_stage3_v1.py').read_text(encoding='utf8');checks['flat_no_science_frame_input']='science_frame' not in flat and 'S0' not in flat and 'flat_W_per_nm' in flat
actual=(d/'aggregate_extract_stage3_executed_v1.py').read_text(encoding='utf8');tree=ast.parse(actual);calls=[x for x in ast.walk(tree) if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id=='extract_spectrum'];checks['blind_call_signature']=len(calls)==1 and len(calls[0].args)==4 and [ast.unparse(x) for x in calls[0].args[1:]]==['cal','R','settings']
checks={k:bool(v) for k,v in checks.items()};ok=all(checks.values());r={'task_id':'TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01','status':'PASS_QUALIFIED_STAGE3_L2' if ok else 'FAIL_STAGE3_DELIVERY','checks':checks,'failed':[k for k,v in checks.items() if not v],'manifest_sha256':sha(d/'stage3_manifest_v1.json'),'inventory_files':len(m['files']),'inventory_bytes':size,'numeric_report_sha256':sha(p/'stage3_numerical_audit_v1.json'),'owner_report_sha256':sha(p/'stage3_owner_audit_v1.json'),'limits':['Maximum residual4.9936pct narrowly below5pct and preserved unsmoothed.','Same-grid coarse/flat cancellation is a control, independent fine.0025 vs flat.005 is primary.','Fixed idealized geometric/PCHIP model, not resolution or hardware qualification.']}
f=p/'stage3_delivery_audit_v1.json';assert not f.exists();f.write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps({k:r[k] for k in ['status','failed','inventory_files','inventory_bytes','manifest_sha256']},indent=2));assert ok
lines=['# 阶段3独立审查：通过（限定L2）','任务'+r['task_id']+'；2026-11-09。read_thread交付turn01a1bbf0-a28c-7c23-837d-491af580dc90。',
'从COMSOL已验证PCHIP核重新积分科学.005/.0025nm；固定Sflat=1e-12W/nm独立入口单独前向，flat.005nm。无新增原生追迹。',
f"独立从实际ADU反读出并仅以calibration/flat/settings做稀疏逆运算，40000单元全有效；39980内段RMS={num['interior_rms_relative']*100:.9g}%，max={num['interior_max_relative']*100:.9g}%，全带积分相对误差={num['total_relative_error']*100:.9g}%。均过原门槛，max接近5%须保留原始残差。",
'全4194304像素归属从stage2原始标定/几何独立重算，与candidate加速实现完全相同（413986拥有像素）。全部逐级科学数据无未归属/错级电子；不同分块/bincount独立重放44与131级细网格前向，与保存结果一致。',
'功率/光子能量/QE/曝光/暗电流/增益/偏置与独立解析预算吻合；0/.5/1/2幅度实际经过线性响应缓存、ADU读出与盲提取。未利用科学真值修正输出；S0仅后验比较。',
'几何、波长解、owner、transfer和flat均使用本轮COMSOL数据；提取纯算法v7只读共享。初始44/45级粗电子数组缺失，原v1保留并仅补粗电子到v2；科学细网格未重算/改动。初始源版本有如实标明的重建记录，最终实际版本和补齐代码均保存。',
f"交付{r['inventory_files']}文件{size}字节及所有输入hash通过，manifest SHA {r['manifest_sha256']}。科学CCD和恢复残差图已实际视觉核查。",
'这是冻结几何/合成响应/固定求积的限定L2闭环，不是硬件定标、波光学或分辨率证明。2D flat-normalized图仍为原CCD坐标的平场归一视图，不是已展开的λ坐标图。阶段4应提供分级/局部细λ提取。',
'实际审查代码audit_stage3_owner_v1.py、audit_stage3_numerical_v1.py、audit_stage3_delivery_v1.py；机读报告在work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/，命令及依赖见REPRODUCE.md。阶段3允许进入4。']
(wiki/'STAGE3_REVIEW.md').write_text('\n\n'.join(lines)+'\n',encoding='utf8')
with (wiki/'TASK_STATE.md').open('a',encoding='utf8') as h:h.write('\n2026-11-09阶段3已通过，见STAGE3_REVIEW.md；全4194304 owner、独立CCD/ADU/稀疏提取及0/.5/2线性、交付hash均通过。当前派阶段4，阶段5未启动。\n')
for name in ['log.md','sources.md']:
 with (wiki/name).open('a',encoding='utf8') as h:h.write('\n阶段3独立审查通过：STAGE3_REVIEW.md及work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/stage3_delivery_audit_v1.json、stage3_numerical_audit_v1.json、stage3_owner_audit_v1.json。\n')
