# 派发材料与复现说明

任务：TASK_OPTILAND_THREE_ROUTES_20261114_01。运行环境：本机Python3.12.4，准备脚本仅标准库；review/paraxial_resolution_screen_v1.py也是标准库。计算无随机种子，参数见合同及JSON。

`prepare_dispatch_v1.py`保存实际首次执行的准备代码：创建新任务目录、只读复制11个基线来源、生成输入SHA256清单、合同和路线说明。它带“目标不存在”断言；已经执行完成，不得在现目录重复运行以覆盖来源/状态。`capture_preparation_source_v1.py`首次没有匹配工具记录格式，没有提取到代码；v2针对本线程JSONL记录成功恢复原始实际准备代码。保留两版本。

在仓库根目录，用`work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8`运行`review/paraxial_resolution_screen_v1.py`可复算近轴设计筛查，输出JSON及dispatch/PARAXIAL_SCREENING_NOTE_v1.md。该结果不是验收或原生整机结论。

母线程实际派发文本：MOTHER_STAGE0_PROMPT_v1.md；工具返回确认threadId=01a1a760-57c7-7fd3-9af7-a5c64904f62b，已观察到对应turn inProgress。注册文件保存母线程turn和wait cursor；fork子线程尚未创建。最终路线脚本应各自保存REPRODUCE和执行证据，不用本派发材料冒充计算完成。

源输入完整性：input_manifest_v1.json记录原始路径、只读副本、bytes/SHA256。历史源代码的硬编码路径和导入副作用不代表可直接在原位置运行；母线程负责隔离依赖并重定向所有输出。
