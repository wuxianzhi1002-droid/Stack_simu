# 任务 TASK_RESIDENT_READONLY_20261102_01

```json
{
  "task_id": "TASK_RESIDENT_READONLY_20261102_01",
  "parent_task_id": "01a09581-825a-7742-bd5a-4677c820d920",
  "objective": "只读检查 AGENTS.md 的存在性、计算 SHA-256，并报告其中的文件删除限制。",
  "hypothesis": "AGENTS.md 存在且可读，其中包含可逐条核实的文件删除限制；以实际检查结果为准。",
  "required_inputs": [
    "AGENTS.md"
  ],
  "allowed_paths": [
    "AGENTS.md"
  ],
  "parameters": "授权依据：Local interactive submission a5ec497d-2f66-417c-a0e1-4083a3c0c46f。仅允许读取仓库根目录 AGENTS.md；网络、远程执行、GPU、仿真、文件写入及删除均不在授权范围内。report_path 仅为协调器报告位置，不授权执行器读取或写入该路径。",
  "execution_steps": [
    "首先检查 AGENTS.md 是否存在并为普通文件；若不存在或不可读，报告实际状态并停止，不搜索替代文件。",
    "以只读方式计算 AGENTS.md 原始字节的 SHA-256，并读取文本内容。",
    "提取文件删除限制，附原文和行号，核实禁止命令、单文件删除条件及单独确认要求。",
    "再次计算 SHA-256，检查读取前后是否一致；若不一致，明确报告文件变化，不能将提取内容绑定到单一稳定版本。",
    "仅返回结构化检查结果，由协调器整理报告；不执行其他项目任务，不写交接文件。"
  ],
  "validation_criteria": [
    "存在性检查先于内容审阅，检查对象严格限定为 AGENTS.md。",
    "SHA-256 为实际文件字节的计算结果，记录读取前后摘要及一致性；失败时如实报告。",
    "删除限制均有文件原文和行号支持，不将本轮对话中的规则冒充文件内容。",
    "不读取 TASK_STATE、记忆或其他项目文件，不执行删除、写入、科学计算或网络操作。",
    "结果属于文件静态审计；不据此声称代码执行验证或 L2 数值、L3 科学、L4 实物认证通过。"
  ],
  "expected_outputs": [
    "AGENTS.md 的存在性、普通文件状态及可读性。",
    "读取前后 SHA-256 和一致性结论，或明确的失败原因。",
    "文件删除限制清单及对应原文、行号。",
    "实际操作范围、验证边界和未解决问题。"
  ],
  "authorization_scope": "readonly",
  "request_id": "0699199b-83b3-45e8-a3c0-5cdf79b984dd",
  "thread_id": "01a19b37-d055-7d83-a9b0-760f0251e71b",
  "report_path": "wiki/01_Projects/Agent_Collaboration/Resident_V1/TASK_RESIDENT_READONLY_20261102_01.md"
}
```
