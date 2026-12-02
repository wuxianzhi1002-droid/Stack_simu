# 任务 TASK_RESIDENT_V2_ACCEPTANCE_20261102_01_R1

```json
{
  "task_id": "TASK_RESIDENT_V2_ACCEPTANCE_20261102_01_R1",
  "parent_task_id": "TASK_RESIDENT_V2_ACCEPTANCE_20261102_01",
  "objective": "修正末尾换行计数错误，只读复核授权文件的精确行数、SHA-256及读取一致性。",
  "hypothesis": "若文件仍与此前审查的字节版本一致，按预声明规则应为2行；所有结果须实际计算，不得直接复用历史值。",
  "required_inputs": [
    "work/06_environment/codex_dual_agent/resident_v2_20261102/acceptance_input.txt"
  ],
  "allowed_paths": [
    "work/06_environment/codex_dual_agent/resident_v2_20261102/acceptance_input.txt"
  ],
  "parameters": "沿用父任务只读授权，依据：User explicitly requested implementation and a real read-only end-to-end acceptance in this Codex conversation. 不扩大访问范围。SHA-256针对原始字节计算。行数规则保持不变：CRLF、LF、CR均为分隔符，CRLF计一个；空文件零行，末尾分隔符不额外产生一行。使用数值字节构造CR=bytes([13])、LF=bytes([10])，避免反斜杠转义错误。历史参考为91字节、2行、SHA-256为1392C2D5B5EC15DEEC3E53791B4C1823C9822949507C90CF193B3B7B41E72302，仅用于比较。禁止文件写入、删除、其他输入访问、网络、远程执行、GPU及仿真。report_path仅供协调器记录，不授权执行器访问。",
  "execution_steps": [
    "首先检查唯一授权路径是否存在且为普通文件；检查失败则报告并停止，不搜索替代文件。",
    "只读获取第一次原始字节快照，计算字节数和SHA-256；再次读取同一文件，计算字节数和SHA-256，并比较完整字节内容。",
    "从第一次快照计算行数：先将CRLF替换为LF，再将剩余CR替换为LF；空文件计零行，否则按LF拆分，若规范化字节以LF结束则减去末尾空项。",
    "记录末尾是否为换行分隔符及计算所得行数，核对此前末尾判断错误是否消除。",
    "将实测摘要、字节数及行数与所供历史参考比较；发生差异时如实报告，不强行输出2行。",
    "内联返回实际命令、原始输出、计算结果和失败信息；由协调器保存修订报告并保留旧版，执行器不写交接文件。"
  ],
  "validation_criteria": [
    "只访问唯一授权文件，存在性检查先于摘要、读取一致性和行数审计。",
    "末尾换行判断使用真实CR/LF字节，不能使用字面反斜杠序列。",
    "行数来自第一次原始字节快照，符合原定空文件、CRLF及末尾分隔符规则。",
    "完整报告两次实测SHA-256、字节数和完整字节比较结果，并提供可复核的实际命令及原始输出。",
    "若实测摘要与历史参考相同，行数应为2；其他结果必须标明差异并解释，不能仅凭预期值判定通过。",
    "区分两次读取内容相等、与历史摘要一致，以及期间从未修改；前两项不证明最后一项。",
    "仅为文件静态审计，不宣称完整L1代码运行验证、L2数值验证、L3科学有效性或L4实物认证通过。"
  ],
  "expected_outputs": [
    "文件存在性、普通文件状态及可读性。",
    "精确行数、末尾换行状态和实际计数方法。",
    "两次读取的字节数、完整SHA-256及完整字节相等结果。",
    "与历史参考的比较结论、实际命令、原始输出、失败信息及验证边界。"
  ],
  "authorization_scope": "readonly",
  "request_id": "87162a90-3b5b-470d-825c-0843e61e0ee4",
  "thread_id": "01a19b37-d055-7d83-a9b0-760f0251e71b",
  "report_path": "wiki/01_Projects/Agent_Collaboration/Resident_V2/TASK_RESIDENT_V2_ACCEPTANCE_20261102_01_R1.md"
}
```
