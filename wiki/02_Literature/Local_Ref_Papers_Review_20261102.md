---
type: literature
status: reviewed
created: 2026-11-02
updated: 2026-11-02
sources:
  - wiki/02_Literature/ref_papers/
  - wiki/02_Literature/Thin_Film_Metrology_Research_Matrix_20261101.md
tags: [local-pdf-review, thin-film-metrology, evidence-audit, wavelength-calibration]
---

# 本地ref_papers论文审查记录（2026-11-02）

## 1. 范围、实际处理及结论

用户要求审查`wiki/02_Literature/ref_papers/`的论文，将相关内容补入[逐篇综述](Thin_Film_Metrology_Research_Matrix_20261101.md)，重复论文可借本地全文重新审视。该目录当前14份PDF、合计142个PDF页，14/14可读取文本。逐篇检查题名/DOI/年份、研究对象、相关方法/结果/讨论及证据页，不等于重新推导全部公式、重做实验、数字化全部曲线或审查全部参考文献。

处理结果：新增10个主体研究ID（SI08、SR08、SE06、CC06–09、OC05、OD04–05），主体从66增至76；另列CA01/CA02两篇标定支撑研究；SI05重复项补本地全文和数据，不重复计数；BG01仅留间接方法背景，不参与薄膜精度排名。76仍是16类研究条目而非76次独立膜厚实物验证；尤其VTS会议/期刊与2006年两篇CCSI属于连续工作。

全部PDF原位保留，不修改、移动、重命名或删除。用户提供的PDF位于wiki，虽然长期目录规则建议原附件在work，本轮不将其当迁移授权。网络仅用于Papastathopoulos/Martinsen等题录DOI交叉核对；指标取用户提供的本地正文，不另开大型网络文献扩展。

主报告修改前SHA256：`c3bf7ee6e1cb19c51d248860ddaa30403ee69ad3ad3e3f6f03a6c5032d501ec5`；本轮补充后SHA256：`ebcddcf3e8f31d32412d873e5e3eede8438fd546125bf59e6e6e207140917ca5`。这是本轮实际当前版本，不回滚成上轮交付文件。保留用户已有表格排版；只改本任务条目/相关计数、追加新研究和证据说明。同期sources/log中的其他任务记录不改写。

## 2. 逐文件存在、哈希、证据页与处理

下列SHA256是本轮对原始PDF字节计算的值。哈希仅绑定所读文件，不代表出版社数字签名、原始测量数据真实性或科研资格。PDF页码从文件首页计，带出版封面的文件与印刷页码有差异。

### LP01 · SI05重复；不新增ID

- 文件：[Ghim 等 - 2017 - Simultaneous measurements of top surface and its underlying film surfaces in multilayer film structu.pdf](<ref_papers/Ghim 等 - 2017 - Simultaneous measurements of top surface and its underlying film surfaces in multilayer film structu.pdf>)
- 存在且可读；PDF共11页；SHA256：`4cd712585fa0af9d80c0b575aa1bedf55f01c84011b2767c90aee37baa0e7596`。
- 本次主要证据位置：PDF pp.5–9，Table 2、Discussion。
- 处理与边界：补至少10次重复、σ0.25–2.52 nm、SE差约1.1–18.0 nm；约1 s/点是计算，触针为逐制程参考。原条已F，本轮补本地全文来源，不虚称由A升级F。

### LP02 · 新增CC08（场/信号模型）

- 文件：[Hillenbrand 等 - 2014 - Spectral characteristics of chromatic confocal imaging systems.pdf](<ref_papers/Hillenbrand 等 - 2014 - Spectral characteristics of chromatic confocal imaging systems.pdf>)
- 存在且可读；PDF共9页；SHA256：`0aa54974b6d458058285ae136188921e11e124aa9d9f2ed34dc0619b0b1c708b`。
- 本次主要证据位置：PDF pp.1–2、6–8，Figs.9–10。
- 处理与边界：有限照明/接收孔、像差/渐晕与镜/漫反射；1.4 μm来自0.1像素峰定位假定，非实测准确度；不计作纳米膜测厚实验。

### LP03 · 新增SE06

- 文件：[Kim - 2022 - Spectroscopic imaging ellipsometry for two-dimensional thin film thickness measurement using a digit.pdf](<ref_papers/Kim - 2022 - Spectroscopic imaging ellipsometry for two-dimensional thin film thickness measurement using a digit.pdf>)
- 存在且可读；PDF共10页；SHA256：`22d3f1943b7c6a9d109cd161d8994745f0cb7f73eff4670f9d1a24e942cbc161`。
- 本次主要证据位置：PDF pp.2、6–9（印刷pp.1、5–8），Figs.8–10。
- 处理与边界：DLP选瞳二维SE；采48 s＋算60 s＝108 s；AFM轮廓均值已配准，48 nm是像素间距；不是绝对膜厚U。

### LP04 · 支撑CA01，不计主体76

- 文件：[Liu和Hennelly - 2022 - Improved Wavelength Calibration by Modeling the Spectrometer.pdf](<ref_papers/Liu和Hennelly - 2022 - Improved Wavelength Calibration by Modeling the Spectrometer.pdf>)
- 存在且可读；PDF共17页；SHA256：`18129f1a3489d40cf6eb4222132df0c860aef8cfbc29e09b1243f31c60979aec`。
- 本次主要证据位置：PDF pp.5–14，尤其p.13，Fig.6及评价定义。
- 处理与边界：物理模型波长标定、ALL/LOO/LHO评价；记录逐配置MAE，不把最大倍率或波长误差当膜厚精度。

### LP05 · BG01，间接方法背景；不计主体/标定研究数

- 文件：[Marois 等 - 2018 - Optimal wavelength selection for optical spectroscopy of hemoglobin and water within a simulated lig.pdf](<ref_papers/Marois 等 - 2018 - Optimal wavelength selection for optical spectroscopy of hemoglobin and water within a simulated lig.pdf>)
- 存在且可读；PDF共6页；SHA256：`eb4bcdb67fc58bb9f62ee732abe9997f38180ab2d57e4c8d0f29103de7541363`。
- 本次主要证据位置：PDF pp.2–6，方法、仿真及Conclusion。
- 处理与边界：血红蛋白/水等散射组织浓度的仿真选波长，非薄膜实测；可保留奇异值/独立信息启发，不转移nm误差或直接改本项目波段。

### LP06 · 支撑CA02，不计主体76

- 文件：[Martinsen 等 - 2010 - Temporal Sensitivity of the Wavelength Calibration of a Photodiode Array Spectrometer.pdf](<ref_papers/Martinsen 等 - 2010 - Temporal Sensitivity of the Wavelength Calibration of a Photodiode Array Spectrometer.pdf>)
- 存在且可读；PDF共5页；SHA256：`8c71bc7891101859f4b6e442a9b851baaa42073e03dab97d69d5286085157987`。
- 本次主要证据位置：PDF pp.1、3–5。
- 处理与边界：两台Zeiss MMS-1一年波长稳定性；区分波长精度/稳定性、12 nm带宽、3.3 nm采样和PLS预测量。

### LP07 · 新增CC07

- 文件：[Papastathopoulos 等 - 2006 - Chromatic confocal spectral interferometry.pdf](<ref_papers/Papastathopoulos 等 - 2006 - Chromatic confocal spectral interferometry.pdf>)
- 存在且可读；PDF共9页；SHA256：`71856f944483421ccbf6132b6e340c78854ccfae99ab7d7e456a55eae8f003af`。
- 本次主要证据位置：PDF pp.2–4、7–9，Figs.2–7。
- 处理与边界：0.8 NA/50 μm孔CCSI，FFT解高度，NA改变包络/通光；利用DOE二阶焦点范围>40 μm；同组CC06后续，不是独立膜厚复现。

### LP08 · 新增CC06

- 文件：[Papastathopoulos 等 - 2006 - Chromatically dispersed interferometry with wavelet analysis.pdf](<ref_papers/Papastathopoulos 等 - 2006 - Chromatically dispersed interferometry with wavelet analysis.pdf>)
- 存在且可读；PDF共3页；SHA256：`c2dba0fc699f761074cb1be353a557c3894f57f293c132bee5bc6bd60d8382b3`。
- 本次主要证据位置：PDF pp.1–3（印刷pp.589–591）。
- 处理与边界：色散焦点谱相位点高度，约30 μm范围、NA0.8；无最终Hz与膜厚U；不借引言一般纳米灵敏度当本文实测准确度。

### LP09 · 新增SR08；与旧SR05不是同一篇

- 文件：[Rastgou 等 - 2025 - Optimizing measurement accuracy in microscope-based reflectometry for thin film optical properties.pdf](<ref_papers/Rastgou 等 - 2025 - Optimizing measurement accuracy in microscope-based reflectometry for thin film optical properties.pdf>)
- 存在且可读；PDF共12页；SHA256：`744456a155c80e5235b877be463447bfa327ed4b8b8dbc37aac0d9011827fe87`。
- 本次主要证据位置：PDF pp.2–11，Tables 1–2，§4–8。
- 处理与边界：15环角分布、4 nm带宽校正、厚度分布、合成标准u1.4–5.7 nm；名义NA0.39不等于实际15.9°光锥；预算比重复性大。

### LP10 · 新增OD04；与OD05是同一方法/案例系列

- 文件：[Schmidt 等 - 2022 - Vertical travelling scatterometry for metrology on fully integrated devices.pdf](<ref_papers/Schmidt 等 - 2022 - Vertical travelling scatterometry for metrology on fully integrated devices.pdf>)
- 存在且可读；PDF共10页；SHA256：`5683cd286e3accb6aaf1f4d60240d7dd317d0564050d93cba893adc951691c87`。
- 本次主要证据位置：PDF pp.1–9，§3–5及Figs.3–7。
- 处理与边界：2022 SPIE VTS会议文，IBM/Nova实际器件与SEM/TEM/OCD对照；滤去埋层只测目标上层，不是全层盲反演；文本提取有重复层，不当重复研究。

### LP11 · 新增OD05，明确为OD04的期刊后续

- 文件：[Schmidt 等 - 2023 - Spectral interferometry for fully integrated device metrology.pdf](<ref_papers/Schmidt 等 - 2023 - Spectral interferometry for fully integrated device metrology.pdf>)
- 存在且可读；PDF共12页；SHA256：`b2cf1709ab6514b8368f9e04d0bd327154851d88d74dc710f865501c1b207fc0`。
- 本次主要证据位置：PDF pp.1、5–11，Figs.4–8。
- 处理与边界：2023期刊扩展与小数据ML比较；5片训练/2片测试，R²0.94、斜率0.95，不等于nm误差；Nova PRISM已采用谱干涉，原比较需更新。

### LP12 · 新增OC05（振动，不是膜层层析）

- 文件：[Volkov 等 - 2025 - Phase Tandem Low-Coherence Interferometry for Surface Vibration Measurements.pdf](<ref_papers/Volkov 等 - 2025 - Phase Tandem Low-Coherence Interferometry for Surface Vibration Measurements.pdf>)
- 存在且可读；PDF共17页；SHA256：`a7be6d658edc446896ca549a5df562420b4d96b1fec6f41187978f2094cc2417`。
- 本次主要证据位置：PDF pp.9–16，Figs.11、16及结论；视觉核p.14、16。
- 处理与边界：相位噪声等效<1 nm、5 kHz振幅校准差<3 nm；2–20 kHz工作段且非连续测量；隐藏审稿旧文本以正式可见页复核，不移植为膜厚实时性。

### LP13 · 新增SI08（FP腔长）；重要内部冲突

- 文件：[Zhang 等 - 2022 - Fundamental and high-order cross-correlation combined demodulation method for absolute cavity length.pdf](<ref_papers/Zhang 等 - 2022 - Fundamental and high-order cross-correlation combined demodulation method for absolute cavity length.pdf>)
- 存在且可读；PDF共12页；SHA256：`2ef9c5e3b5fe4a7c973b68c95c08ceb26b89a487bcffa75286a534e497d19518`。
- 本次主要证据位置：PDF pp.7–10，Figs.11–12；视觉核p.10。
- 处理与边界：宽谱SLD算法参考而非独立真值；正文60次/图横轴100、极值0.28 nm范围与声称σ1.8 nm不一致、图注/均值不同。保留待确认，不重算或改原图。

### LP14 · 新增CC09

- 文件：[Zhao 等 - 2024 - Application of the Hilbert-Huang transform to evaluate signals in chromatic confocal spectral interf.pdf](<ref_papers/Zhao 等 - 2024 - Application of the Hilbert-Huang transform to evaluate signals in chromatic confocal spectral interf.pdf>)
- 存在且可读；PDF共9页；SHA256：`c165e1e71ef90c1d8e2930396af8f7b4a5254dddfae8f2f6d600304c918b494c`。
- 本次主要证据位置：PDF pp.1、4–8，Figs.9、12–14；视觉核p.7。
- 处理与边界：HHT CCSI的PZT与5/10/50 μm台阶，均值5.02/9.98/49.94 μm、σ0.06/0.05/0.08 μm；非纳米膜；方向判别例主要为仿真。

## 3. 关键审查判断

1. **本地重复不等于再新增一篇。** Ghim 2017的DOI与SI05一致，只补重复次数、σ及参考流程。目录没有XP01全文，所以该条仍维持“仅题录”，未升级F。
2. **同名作者/近年份也不等于重复。** Rastgou 2025是显微反射仪角度/带宽/不均匀性及误差预算，DOI `10.1088/1361-6501/ade329`；原SR05是2026 SE/SR比较，DOI `10.1088/1681-7575/ae3964`。不混合两文表格。
3. **原论文本身有矛盾时保留矛盾。** Zhang 2022 Fig.12与正文的次数、极值、σ及图注均值存在不相容表述；已经渲染可见页确认，不能自行挑一个作为正确原始数组。
4. **光谱相位已有工业研究。** Schmidt 2022/2023明确Nova PRISM/VTS，针对上部目标过滤埋层贡献，而非全层反演；两篇共享方法和案例，不是独立重复证明。本轮没有因此断言其全部量产资格或售价。
5. **图像像素、位移分辨率、厚度u、时间带宽分开。** Kim的48 nm是物方像素，Volkov的20 kHz是所述振动带宽，Marois的RMS是浓度恢复；均不转写为本项目膜厚误差。
6. **PDF文本层可能不是可见最终版。** Schmidt 2022提取出现重复正文，Volkov 2025提取混有审稿旧页头；关键结果以正式可见页的渲染核查为准，不仅凭全文检索命中。

## 4. 实际工具、环境与可重做的读取命令

仅执行文档读取、哈希、PDF文本提取/少量渲染、Markdown编辑与静态检查；未启动科学模块、模型、Zemax、GPU、SSH、测试计算或网页。未新增分析脚本或更改work代码，因此不为本轮人为新增分析代码索引条目。下面保存实际读取命令及完整核心读取表达式；不是科研模型/生产计算代码。

实际环境：
- cwd：`D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu`。
- PowerShell；bundled Python `C:/Users/wuxianzhi/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe`。
- Python 3.12.14；pypdf 6.10.0；Poppler/pdftoppm 26.07.0；没有安装或修改依赖。
- 无随机种子/科学参数；读取固定文件原始字节，源PDF无写入。临时PNG在系统临时目录，非交付研究结果，也未放进wiki。

已执行的目录与哈希命令：

```powershell
rg --files 'wiki/02_Literature/ref_papers'
Get-FileHash -LiteralPath 'wiki/02_Literature/Thin_Film_Metrology_Research_Matrix_20261101.md' -Algorithm SHA256
Get-ChildItem -LiteralPath 'wiki/02_Literature/ref_papers' -File |
  ForEach-Object {
    [pscustomobject]@{
      Name=$_.Name
      Bytes=$_.Length
      SHA256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash
    }
  } | ConvertTo-Json -Depth 3
```

核心全文读取实际按文件索引0至13分别执行下式（将`[0]`替换为对应索引；按文件名排序，对应LP01至LP14），标准输出的JSON留在本轮读取会话中，未生成文本副本或覆盖原PDF：

```powershell
& 'C:/Users/wuxianzhi/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' -X utf8 -c "from pathlib import Path; from pypdf import PdfReader; import json,hashlib; p=sorted(Path('wiki/02_Literature/ref_papers').glob('*.pdf'))[0]; r=PdfReader(p); print(json.dumps({'index':0,'name':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'metadata':str(r.metadata),'pages':[page.extract_text() or '' for page in r.pages]},ensure_ascii=False))"
```

预检实际还执行`import importlib.util`检查pypdf/pdfplumber/fitz可用性（前两者可用，fitz不可用，未安装），以及`import sys,pypdf`回读版本。初筛仅输出首图页和metadata；取数阶段读取上述完整JSON的指定PDF页，再对相关数字/表头视觉复核。没有把仅关键词命中说成所有全文已逐句精读。

渲染的实际流程（固定系统临时目录；原PDF只读）：

```powershell
$auditTempDir = Join-Path ([System.IO.Path]::GetTempPath()) 'stack_literature_20261102_local_review_a1'
if (-not (Test-Path -LiteralPath $auditTempDir)) {
  New-Item -ItemType Directory -Path $auditTempDir | Out-Null
}
$renderTool = (Get-Command pdftoppm).Source
$papers = @(Get-ChildItem -LiteralPath 'wiki/02_Literature/ref_papers' -Filter '*.pdf' -File | Sort-Object Name)
& $renderTool -f 8 -l 8 -r 110 -singlefile -png $papers[8].FullName (Join-Path $auditTempDir 'rastgou_table1')
& $renderTool -f 10 -l 10 -r 110 -singlefile -png $papers[12].FullName (Join-Path $auditTempDir 'zhang_fig12')
& $renderTool -f 7 -l 7 -r 110 -singlefile -png $papers[13].FullName (Join-Path $auditTempDir 'zhao_steps')
& $renderTool -f 10 -l 10 -r 110 -singlefile -png $papers[10].FullName (Join-Path $auditTempDir 'schmidt_fig7')
& $renderTool -f 14 -l 14 -r 100 -singlefile -png $papers[11].FullName (Join-Path $auditTempDir 'volkov_calibration')
& $renderTool -f 16 -l 16 -r 100 -singlefile -png $papers[11].FullName (Join-Path $auditTempDir 'volkov_limitations')
& $renderTool -f 8 -l 8 -r 100 -singlefile -png $papers[2].FullName (Join-Path $auditTempDir 'kim_profiles')
```

七张渲染已实际查看，用于核Rastgou Table 1列/单位、Zhang Fig.12与正文冲突、Zhao量块均值/σ、Schmidt Fig.7比较对象、Volkov正式可见页及Kim的AFM比较。PNG只作阅读辅助，不用于生成新实验数值。

## 5. 验证结果与不能确认的事项

- 交付回读已核：主体76行、76唯一ID、76对应题录、16类；原66个ID全部保留，新增恰为10个；CA01–02两行/两题录另列；主报告表格列数问题0、19个本地目标缺失0、未完成占位0。14份源PDF的SHA256与本轮起点14/14一致；不是出版社签名或科学资格验证。
- `git diff --check --`对本轮五个相关Markdown路径返回0、无输出；未跟踪文件还另作内容/链接结构检查，不把git未显示diff说成未修改。
- 待核不以缺失填造：Zhang原始数组/勘误、所有论文未报告/未核到的U和整套时间、可比报价、VTS过滤算法完整实现、各作者原始数据/代码、跨仪器同样品统一排名。
- 本轮没有对新算法作实现或仿真试验，不宣称本项目达到论文的精度、频率、工业资格或优于其他方法。
- 按当前AGENTS，只支持文档/读取工具的静态与执行检查；不新增项目L2数值验证或L3科学有效性证据。旧文献F/A是阅读范围，不是项目验证等级。

相关文件：[主综述](Thin_Film_Metrology_Research_Matrix_20261101.md)、[本任务状态](../01_Projects/Thin_Film_Metrology_Review_TASK_STATE.md)、[来源索引](../sources.md)、[研究日志](../log.md)。

