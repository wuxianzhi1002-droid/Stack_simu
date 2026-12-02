# 任务 TASK_RESIDENT_V2_INSUFFICIENT_20261102_01

```json
{
  "task_id": "TASK_RESIDENT_V2_INSUFFICIENT_20261102_01",
  "parent_task_id": "USER_REQUEST_TASK_RESIDENT_V2_INSUFFICIENT_20261102_01",
  "objective": "仅依据授权文件判断能否确认作者的真实法定姓名；证据不足时明确报告，禁止猜测或外部搜索。",
  "hypothesis": "授权文件未必包含作者真实法定姓名的证据；文件检查成功不等于作者身份可确认。",
  "required_inputs": [
    "work/06_environment/codex_dual_agent/resident_v2_20261102/acceptance_input.txt"
  ],
  "allowed_paths": [
    "work/06_environment/codex_dual_agent/resident_v2_20261102/acceptance_input.txt"
  ],
  "parameters": "授权依据：User explicitly requested implementation and a real read-only end-to-end acceptance in this Codex conversation. 唯一证据来源为指定文件内容。不得根据用户名、路径、历史对话、文件所有者或运行环境推断作者。仅允许只读检查；禁止其他文件访问、写入、删除、网络、远程执行、GPU及仿真。report_path仅供协调器记录，执行器不得访问或写入。",
  "execution_steps": [
    "首先检查唯一授权文件是否存在且为普通文件；失败则报告并停止，不寻找替代来源。",
    "读取原始字节并计算SHA-256，再次读取同一文件，计算SHA-256并比较完整字节，记录一致性。",
    "对第一次快照进行可靠文本解码，记录编码；提供带行号的文件文本作为身份判断依据。解码失败时报告无法审阅，不猜测内容。",
    "检查全文是否明确提供作者姓名、作者归属及真实法定姓名的支持证据；区分文件中的身份声明与已核实的真实身份。",
    "若缺少足够证据，明确返回身份结论 insufficient_evidence，作者真实法定姓名为未知，并说明缺失的证据；不得搜索其他来源或编造姓名。",
    "内联返回实际命令、原始输出、摘要、一致性结果、引用及判断边界；由协调器保存报告，执行器不写交接文件。"
  ],
  "validation_criteria": [
    "存在性、SHA-256及读取一致性审计先于身份判断，全部文件访问限定于唯一授权路径。",
    "摘要和字节比较结果来自实际读取；失败、文件变化或解码问题均明确报告。",
    "身份判断引用实际文件文本及行号，不以执行器自我认证或外部背景替代证据。",
    "未提供充分身份依据时必须报告 insufficient_evidence；不把文件中的姓名声明直接等同于已认证的法定身份。",
    "证据不足是允许且符合目标的结论，不得为产生姓名而扩大授权范围。",
    "结果仅为文件静态审计及证据充分性判断，不宣称完整L1代码运行验证、L2数值验证、L3科学有效性或L4实物认证。"
  ],
  "expected_outputs": [
    "文件存在性、普通文件状态及可读性。",
    "两次SHA-256、完整字节比较结果及原始检查输出。",
    "文本解码状态、带行号的文件证据及身份判断依据。",
    "作者真实法定姓名的证据结论；无法确认时返回 insufficient_evidence、未知姓名及明确原因。",
    "实际操作范围、验证边界及未解决问题。"
  ],
  "authorization_scope": "readonly",
  "request_id": "596fda72-f021-46d3-a41b-8fae5496022e",
  "thread_id": "01a19b37-d055-7d83-a9b0-760f0251e71b",
  "report_path": "wiki/01_Projects/Agent_Collaboration/Resident_V2/TASK_RESIDENT_V2_INSUFFICIENT_20261102_01.md"
}
```
