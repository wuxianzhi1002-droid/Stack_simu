from pathlib import Path
import json
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';W=R/'wiki/01_Projects/Optiland_Three_Routes_Review_20261114'
review='''# 阶段0中途只读审查 v1（2026-11-15）

已读母线程当前真实turn 01a1dabd-0d08-74b3-a685-62d258876fed（inProgress），以及新mother/executor实际代码和native_axis_control_v1.json。

已确认：真实入口f75、D25/off25、源M1，隔离代码轴上交点误差2.864289338439558e−14mm、方向差0。原生控制仅单点，不是全带通过。

观察到最后driver写入命令因cwd目录分隔符失效而未执行，尚不能将其当成已保存的代码。该命令内草稿另外有缺括号、追迹返回字段与CCD/权重读取接口不匹配、区间表无wavelength_count键四类运行问题。反馈已成功发给母线程，要求在新mother目录修正、先静态/单点再全带。此处是对未落地草稿的预审，不能当成已运行代码失败或母线程最终实现结论。

尚未得到COMMON_BASELINE_READY及17波长×88级的执行证据；不创建A/B/C fork，不接受三路线通过结论。等待同一母线程turn修复并继续，不能因工具命令一次失败重启线程/新建重复任务。
'''
(T/'review/interim_driver_review_v1.md').write_text(review,encoding='utf8')
p=T/'dispatch/thread_registry_v1.json';d=json.loads(p.read_text(encoding='utf8'));d['mother_wait_cursor']='048c97bf-c76c-4f4f-8700-292c6ca23b11:503';d['coordinator_review']='review/interim_driver_review_v1.md; feedback sent, same active mother turn; no forks yet';p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
with (W/'TASK_STATE.md').open('a',encoding='utf8') as f:f.write('\n2026-11-15中途审查：隔离原生入口轴控制已核实通过；driver写入命令失败及未落地草稿接口问题已反馈母线程修正。同一母线程仍active，不重启；COMMON_BASELINE_READY未形成，不fork。见work任务review/interim_driver_review_v1.md。\n')
with (W/'log.md').open('a',encoding='utf8') as f:f.write('\n2026-11-15：只读预审母线程控制与driver草稿；轴控制通过，但全带尚未启动/完成。已向同一母线程发送限定修正反馈，不另开任务。\n')
print('Saved interim review and continuation state.')
