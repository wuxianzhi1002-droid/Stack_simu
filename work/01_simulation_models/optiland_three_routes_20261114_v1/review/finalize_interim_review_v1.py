from pathlib import Path
import json,hashlib,sys
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';O=T/'review';D=T/'dispatch';W=R/'wiki/01_Projects/Optiland_Three_Routes_Review_20261114'
text='''# 协调审查代码复现

任务：TASK_OPTILAND_THREE_ROUTES_20261114_01，工作目录为仓库根目录。Python3.12.4、NumPy1.26.4；数值节点均确定，无随机种子。解释器`work/06_environment/open_optics_validation_20261001/Scripts/python.exe`，参数`-B -X utf8`，环境`OPENBLAS_NUM_THREADS=1`。

已实际运行的审查入口（不是Optiland候选建模脚本）：

- `verify_packet_v1.py`：比对11个来源及副本SHA256，输出packet_integrity_v1.json。通过。
- `paraxial_resolution_screen_v1.py`：近Littrow圆芯分辨率/接受角/尺寸量级，输出同名JSON及dispatch/PARAXIAL_SCREENING_NOTE_v1.md。仅筛查，不是仪器分辨率证明。
- `cross_grating_alias_witness_v1.py`：22组两光栅mλ相等的传播关系守卫，输出同名JSON及dispatch/CROSS_GRATING_ALIAS_NOTE_v1.md。解析方向关系，不是新增原生Optiland候选，不证明某槽型高阶效率非零。
- `audit_initial_native_v1.py`：本轮m44/588.2417nm与历史同处方原生数组一致性、全源人口/CCD映射，输出initial_native_audit_v1.json。各对应字段差为0；仅该条件对照。
- `audit_full_native_v1.py`：需要母线程正式88级×17条件raw与JSON检查点均存在；逐一核对1496个SHA256、源坐标/ID/权重人口、逐面非负不增长权重、CCD像元mask及有限样本同像元碰撞；约31秒单线程；输出full_native_population_audit_v1.json及full_native_power_rows_audit_v1.json。全部数据/人口检查通过，但发现明确光学失败反例，不能叫整机通过。
- `resolve_overlap_witness_v1.py`：从上述有限同像元碰撞找实际源ray_index/core/pupil/uv/weight，输出pixel_overlap_witness_details_v1.json。该v1中的center_ray_points_distance字段名不当，实际为普通正权重样本光线；update_review_state_v2.py生成v2仅改字段名，未改数值。

`record_dispatch_state_v1.py`、`record_interim_review_v1.py`、`update_review_state_v2.py`用于保存当时的已观察状态/派发材料/元数据，不是科学计算。其时间快照不应当作当前运行状态，勿重跑它们回滚状态。原始来源和母线程所有raw只读；输出仅本review和本任务wiki。dispatch保存实际首次准备代码、fork prompt版本和来源快照，详见dispatch/REPRODUCE.md。

命令形式：在根目录使用以上解释器依次运行相对路径`work/01_simulation_models/optiland_three_routes_20261114_v1/review/<脚本名>`。这些审查脚本不启动新原生光线求解，不控制/终止其他进程。

当前验证范围：L1审查代码实际运行；有限L2同处方交互/人口/能量接口一致性。未做连续光学包络最小值证明、PSF及谱分辨率资格。整轮A/B/C路线仍待真正fork与原生设计，不能以本目录审查或解析结果替代其交付。
'''
(O/'REPRODUCE.md').write_text(text,encoding='utf8')
for p in O.glob('*.py'):compile(p.read_text(encoding='utf8'),str(p),'exec')
rows=[{'path':p.relative_to(R).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(O.iterdir()) if p.is_file() and p.name!='review_manifest_stage0_interim_v1.json']
(O/'review_manifest_stage0_interim_v1.json').write_text(json.dumps({'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01','scope':'interim coordinator review, baseline full native population audited; no route design complete','files':rows},ensure_ascii=False,indent=2),encoding='utf8')
with (W/'sources.md').open('a',encoding='utf8') as f:f.write('\n独立审查代码及复现：work任务review/REPRODUCE.md。1496个母线程原生文件及对应检查点作为人口/同像元碰撞证据；结果full_native_population_audit_v1.json和pixel_overlap_witness_details_v2.json。公开原厂来源及适用区间保存dispatch/PUBLIC_REFERENCE_NOTES_v1.md：IDEX/Semrock 2026目录p47/p55；未以未规格化的200–255nm区间或典型T曲线假设R=1−T。\n')
print(json.dumps({'review_files_hashed':len(rows),'all_review_python_syntax':'pass'}))
