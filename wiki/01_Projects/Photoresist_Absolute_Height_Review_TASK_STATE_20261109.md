# 光刻胶顶面绝对测高专项文献调研 — TASK_STATE

## 任务与授权

- 日期：2026-11-09；按用户批准的专项调研计划执行。
- 目标：评价曝光前独立测量中，光刻胶顶面相对 RF 下表面的距离及姿态测量，与掠入射调平传感器的应用重合、现有补偿能力和剩余研究价值。
- 范围：本地文档与原始文献/厂商资料/专利核查，新建独立 Markdown 报告；同步 sources/log。无仿真、实验、GPU、SSH、网页变更或采购。
- 膜厚为改善测高的辅助量，不预设必须独立输出四膜厚；性能按文献应用分档，尚无用户冻结的统一误差/时间指标。

## 当前阶段

- 文献核查、独立报告、sources/log同步及静态验收已完成；交付后停止本轮，不启动验证计划。
- 已读取 AGENTS.md、PDF 技能、既有逐篇综述相关段落；核实用户已在原副本明确顶面/RF基准和曝光前用途。
- 报告含P01–P17共17项核心证据：8项论文/研究、3项厂商资料、6个代表性专利族；每项七问、证据位置及未核参数完整。不是17项独立实机验证或17篇全文。
- 关键核查：ASML现有UV/谱形/角度/标定路线；Nikon已公开的误差补偿；国内2022 Table 4已内存渲染目视核对，保留补偿后残余；Ghim原文高度轮廓对照去零位、Yun先膜层后几何的限制；High-NA 2026仅机构摘要。

## 关键路径与冻结记录

- 新报告：`wiki/02_Literature/Photoresist_Absolute_Height_Grazing_Incidence_Review_20261109.md`。
- 原矩阵：`wiki/02_Literature/Thin_Film_Metrology_Research_Matrix_20261101.md`；起始 SHA256 `7d4015ce5571fab2df23adb2dae22f67eaa2ccf4edc8f9abf6b0e6f97d69db98`。
- 原分析副本：`wiki/02_Literature/Thin_Film_Metrology_Purpose_Application_Analysis_20261106.md`；起始 SHA256 `ef022dfab1e8e88ba188a03f1169740654fb59d4eede88718c8a8154410dd0ac`。其用户补充定义保留，不按历史旧哈希回滚。
- 组会笔记：`wiki/组会汇报/notes_1028.md`；起始 SHA256 `37cd54c0185cd3840899f22770b041267c2ad592c1c9d0283dfdb3d7f3627c0c`。

## 验收结果与冲突

1. 报告52,566字节，SHA256 `d0af524089300483e283e63bdea4919800890a4759d981b3065ebde5908c6853`；P01–P17唯一且每卡七字段各一次。
2. 内部引用锚点全部存在、本地链接存在、表列数一致、围栏闭合、无U+FFFD替换字符及网页工具内部引用token。只读Python验收命令实际返回0。
3. 原矩阵/组会笔记及Ghim/Yun两份原PDF前后SHA相同；详细路径/SHA见报告§10。
4. **外部并发变化**：原分析副本本轮从`ef022…`变为`ee6c02d1a22a5d479b7c28bcc008f04b5a53c125faa203bb71f608913fe276d1`。本任务未写入它，不能确定外部修改者或完整差异；重读其§2.1，所引用工序/顶面/RF定义仍一致。没有覆盖/回滚。
5. 没有声称查全全部工业数据。ASML2023报告原链接404、IOP全文robots限制、MDPI间歇429及PDF不完整、部分截图超时均保留；未以失败替代科学判断。
6. 建议继续但收窄至指定膜堆、参考和局部范围；以高度为主量，比较工艺匹配标定及独立膜校准。未自行宣布实验精度达标或优于ASML。

## 实际静态验收代码（本地保存，非科研模型）

执行方式：以下代码通过PowerShell here-string传给`D:/Users/wuxianzhi/anaconda3/python.exe -`，工作目录为仓库根；只读，无随机种子、远程调用或输出文件。PDF读取所用API/URL/页号与PowerShell命令另存报告§10.3。下方为本轮实际验收代码，不需要修改环境或运行科学模块。

```python
import sys,re,hashlib,json
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
p=Path('wiki/02_Literature/Photoresist_Absolute_Height_Grazing_Incidence_Review_20261109.md');t=p.read_text(encoding='utf-8')
heads=list(re.finditer(r'^### P(\d{2}) ',t,re.M));fields=['背景与目的','研究意义','实际对象','方法与证据','与本课题关系','应用边界','启示'];cards=[]
for j,m in enumerate(heads):
    e=heads[j+1].start() if j+1<len(heads) else t.index('\n## 6.')
    s=t[m.start():e];cards.append({'id':'P'+m[1],'fields':{f:s.count('**'+f+'**') for f in fields}})
anchors=set(re.findall(r'<a id="([^"]+)"',t));refs=set(re.findall(r'\]\(#([^)]*)\)',t))
local=[]
for href in re.findall(r'\]\(([^)]*)\)',t):
    if href.startswith(('https://','http://','#')):continue
    q=(p.parent/href).resolve();local.append({'link':href,'exists':q.is_file()})
issues=[];in_fence=False;table=[]
for n,l in enumerate(t.splitlines(),1):
    if l.startswith('```'):in_fence=not in_fence
    if not in_fence and l.startswith('|'):
        count=l.count('|');table.append((n,count))
    elif table:
        if len({x[1] for x in table})!=1:issues.append(table)
        table=[]
expected={
    'wiki/02_Literature/Thin_Film_Metrology_Research_Matrix_20261101.md':'7d4015ce5571fab2df23adb2dae22f67eaa2ccf4edc8f9abf6b0e6f97d69db98',
    'wiki/组会汇报/notes_1028.md':'37cd54c0185cd3840899f22770b041267c2ad592c1c9d0283dfdb3d7f3627c0c',
    'wiki/02_Literature/ref_papers/Ghim 等 - 2017 - Simultaneous measurements of top surface and its underlying film surfaces in multilayer film structu.pdf':'4cd712585fa0af9d80c0b575aa1bedf55f01c84011b2767c90aee37baa0e7596',
    'C:/Users/wuxianzhi/Zotero/storage/JPC6ENX3/Yun和Joo - 2018 - Novel combined measurement system to characterize film structures by spectral interferometry and ell.pdf':'92d4d6040a90f80b511a992d7bf60a86e4f65da16654b31293413cca53d5cea0'}
originals={str(k):hashlib.sha256(Path(k).read_bytes()).hexdigest()==v for k,v in expected.items()}
a=Path('wiki/02_Literature/Thin_Film_Metrology_Purpose_Application_Analysis_20261106.md');ah=hashlib.sha256(a.read_bytes()).hexdigest()
out={'report_bytes':p.stat().st_size,'report_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'card_count':len(cards),'card_ids':[c['id'] for c in cards],'seven_fields_once_each':all(v==1 for c in cards for v in c['fields'].values()),'missing_anchors':sorted(refs-anchors),'local_links':local,'table_column_issues':issues,'replacement_char_count':t.count('\ufffd'),'unclosed_fence':in_fence,'originals_unchanged':originals,'analysis_copy_current_sha256':ah,'prohibited_citation_tokens':bool(re.search(r'turn\d+(?:search|view)|cite',t))}
print(json.dumps(out,ensure_ascii=False,indent=2))
assert len(cards)==17 and out['seven_fields_once_each'] and not (refs-anchors) and not issues and not in_fence and not t.count('\ufffd') and all(originals.values()) and all(x['exists'] for x in local)
```

## 验证边界与剩余事项

- 文献/文档静态核查完成；未提升本项目L2数值或L3科学资格。原始科研数组、当前网页/云端运行状态未核查。
- 仍缺用户实际工艺的误差/时间/剂量预算、RF参考传递、真实胶/膜堆参数，以及指定商用传感器的补偿后绝对U/时延/成本。
- 下一步仅交付报告并停止。本报告的最小验证表不自动授权运行，不恢复旧任务。
