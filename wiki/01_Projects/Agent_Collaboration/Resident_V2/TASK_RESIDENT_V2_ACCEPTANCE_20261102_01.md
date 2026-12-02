# 任务 TASK_RESIDENT_V2_ACCEPTANCE_20261102_01

```json
{
  "task_id": "TASK_RESIDENT_V2_ACCEPTANCE_20261102_01",
  "parent_task_id": "USER_REQUEST_TASK_RESIDENT_V2_ACCEPTANCE_20261102_01",
  "objective": "只读检查授权验收文件，报告精确行数、SHA-256，以及两次读取的内容一致性。",
  "hypothesis": "授权文件存在、可读，且两次读取的原始字节一致；以实际检查证据为准。",
  "required_inputs": [
    "work/06_environment/codex_dual_agent/resident_v2_20261102/acceptance_input.txt"
  ],
  "allowed_paths": [
    "work/06_environment/codex_dual_agent/resident_v2_20261102/acceptance_input.txt"
  ],
  "parameters": "授权依据：User explicitly requested implementation and a real read-only end-to-end acceptance in this Codex conversation. 仅允许读取指定文件。SHA-256 针对未经换行转换的原始字节计算。行数定义为原始字节按 CRLF、LF 或 CR 分隔的逻辑行数，CRLF 计一个分隔符；空文件为零行，末尾分隔符不额外产生一行。不得写入文件、访问其他输入、连接网络、远程执行或使用 GPU，不启动仿真。report_path 仅为协调器报告位置，不授权执行器访问或写入。",
  "execution_steps": [
    "首先检查指定路径是否存在且为普通文件；不存在、不是普通文件或不可读时，报告失败并停止，不搜索替代输入。",
    "只读获取第一次原始字节快照，记录字节数并计算 SHA-256。",
    "从第一次快照按约定的换行规则计算精确行数，记录所用规则。",
    "再次只读获取同一文件的原始字节，计算 SHA-256，并比较两次快照的字节数、摘要和完整字节内容。",
    "在返回结果中内联提供实际检查命令、原始输出、行数、两次摘要及一致性判定；失败时保留错误信息。由协调器写入报告，执行器不写交接文件。"
  ],
  "validation_criteria": [
    "所有文件访问严格限定于授权路径，先完成存在性检查，再进行摘要与一致性审计。",
    "精确行数来自实际读取的第一次原始字节快照，并明确采用的换行规则。",
    "返回两次实际计算的完整 SHA-256、字节数和完整字节比较结果；不得使用预期值代替计算值。",
    "只有两次完整字节相等时，才报告两次观测内容一致；不据此断言观测间从未发生修改。",
    "原始输出足以支持结果复核，缺失或失败的证据不得标为通过。",
    "本任务仅为文件静态审计，不代表完整 L1 代码运行验证、L2 数值验证、L3 科学有效性或 L4 实物认证。"
  ],
  "expected_outputs": [
    "授权文件的存在性、普通文件状态及可读性。",
    "精确行数及行数定义。",
    "两次读取的字节数、完整 SHA-256、完整字节相等结果及一致性结论。",
    "实际检查命令、原始输出、失败信息与验证边界。"
  ],
  "authorization_scope": "readonly",
  "request_id": "abff1027-fc07-4ad7-b8e2-faa4e77ad4af",
  "thread_id": "01a19b37-d055-7d83-a9b0-760f0251e71b",
  "report_path": "wiki/01_Projects/Agent_Collaboration/Resident_V2/TASK_RESIDENT_V2_ACCEPTANCE_20261102_01.md"
}
```
