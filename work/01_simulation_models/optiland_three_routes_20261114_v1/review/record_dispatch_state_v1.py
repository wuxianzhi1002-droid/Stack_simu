from pathlib import Path
import json,hashlib
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';D=T/'dispatch';W=R/'wiki/01_Projects/Optiland_Three_Routes_Review_20261114'
for p in ['prepare_dispatch_v1.py','capture_preparation_source_v2.py']:
 s=(D/p).read_text(encoding='utf8');compile(s,str(D/p),'exec')
registry={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01','mother_thread_id':'01a1a760-57c7-7fd3-9af7-a5c64904f62b','coordinator_thread_id':'01a1dab9-87b3-7c73-a882-d7d59311c9d6','host_id':'local','mother_stage0_turn_id':'01a1dabd-0d08-74b3-a685-62d258876fed','mother_observed_status':'active/inProgress','mother_wait_cursor':'048c97bf-c76c-4f4f-8700-292c6ca23b11:493','route_threads':{'A':None,'B':None,'C':None},'fork_gate':'Mother actual native full-band baseline ready and read-only frozen; wait for mother completed turn before fork to avoid inheriting unfinished phase0','thresholds_confirmed':{'A2_envelope_clearance_pixels':2,'baseline_pixel_um':13.5,'clearance_um':27,'A4_linewidth_max_nm':.04,'A5_max_element_dimension_mm':150},'route_note':'PARAXIAL_SCREENING_NOTE_v1.md is an analytical planning estimate, not replacement for native/wave validation.'}
(D/'thread_registry_v1.json').write_text(json.dumps(registry,ensure_ascii=False,indent=2),encoding='utf8')
(D/'REPRODUCE.md').write_text('''# 派发材料与复现说明

任务：TASK_OPTILAND_THREE_ROUTES_20261114_01。运行环境：本机Python3.12.4，准备脚本仅标准库；review/paraxial_resolution_screen_v1.py也是标准库。计算无随机种子，参数见合同及JSON。

`prepare_dispatch_v1.py`保存实际首次执行的准备代码：创建新任务目录、只读复制11个基线来源、生成输入SHA256清单、合同和路线说明。它带“目标不存在”断言；已经执行完成，不得在现目录重复运行以覆盖来源/状态。`capture_preparation_source_v1.py`首次没有匹配工具记录格式，没有提取到代码；v2针对本线程JSONL记录成功恢复原始实际准备代码。保留两版本。

在仓库根目录，用`work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8`运行`review/paraxial_resolution_screen_v1.py`可复算近轴设计筛查，输出JSON及dispatch/PARAXIAL_SCREENING_NOTE_v1.md。该结果不是验收或原生整机结论。

母线程实际派发文本：MOTHER_STAGE0_PROMPT_v1.md；工具返回确认threadId=01a1a760-57c7-7fd3-9af7-a5c64904f62b，已观察到对应turn inProgress。注册文件保存母线程turn和wait cursor；fork子线程尚未创建。最终路线脚本应各自保存REPRODUCE和执行证据，不用本派发材料冒充计算完成。

源输入完整性：input_manifest_v1.json记录原始路径、只读副本、bytes/SHA256。历史源代码的硬编码路径和导入副作用不代表可直接在原位置运行；母线程负责隔离依赖并重定向所有输出。
''',encoding='utf8')
with (W/'TASK_STATE.md').open('a',encoding='utf8') as f:f.write('\n进度更新：母线程阶段0已成功派发，已通过wait_threads确认turn 01a1dabd-0d08-74b3-a685-62d258876fed为active/inProgress；正在隔离旧模块依赖。派发prompt、线程注册和实际准备代码已保存。完成近轴筛查：未切分200µm圆芯在150mm/约40%入口模型的600nm线宽量级约0.135nm，仅用于提示A/B也需处理源线宽，不是新原生结论。下步等待真实COMMON_BASELINE_READY和母线程回合结束后fork三路线。\n')
with (W/'log.md').open('a',encoding='utf8') as f:f.write('\n母线程阶段0已发送且被观测为active。完成派发源码保存和静态语法检查；额外保存共同近轴设计筛查，限定适用条件。A2/A4阈值已由用户确认，无待确认阈值。\n')
with (W/'sources.md').open('a',encoding='utf8') as f:f.write('\n近轴筛查公式由光栅微分关系和均匀圆芯投影推导；主参考https://www.newport.com/n/instrument-imaging、https://www.newport.com/n/resolving-power（搜索检索成功，页面展开网络失败；未以未获取的页面全文作依据）。具体数值见本任务review/paraxial_resolution_screen_v1.json，非文献整机结果。\n')
files=[{'path':p.relative_to(R).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in sorted(D.rglob('*')) if p.is_file() and p.name!='dispatch_manifest_v1.json']
(D/'dispatch_manifest_v1.json').write_text(json.dumps({'task_id':registry['task_id'],'files':files},ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'dispatch_files':len(files),'mother':registry['mother_observed_status'],'forks_created':0}))
