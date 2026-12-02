---
type: code_note
status: reviewed
created: 2026-09-26
updated: 2026-09-27
sources:
  - ../../work/02_analysis_code/virtuallab_python_probe_20260924/
  - ../../work/02_analysis_code/virtuallab_python_probe_20260926_v761/
  - ../../work/02_analysis_code/virtuallab_logo_control_20260926/
tags:
  - VirtualLab
  - pythonnet
  - verified-status
  - troubleshooting
---

# VirtualLab 当前已验证问题与下一步对照测试

## 1. 当前结论

**7.6.1.18 Trial 已由用户和本次 GUI 自动化分别完成官方 Logo 扩散器示例的 Classic Field Tracing 求解；独立批处理与 Python API 求解尚未验证通过。**

主窗口工具箱菜单初始化确实反复报空引用异常，但这一异常没有阻止上述 GUI 算例完成。不能将“出现初始化异常”直接等同于“所有光学引擎不可用”，也不能把一次 GUI 成功等同于 Python、批处理、其他工具箱或本项目 RF-Air-wafer 模型全部可用。

本文标记口径：

- **本机实测**：已读取本地日志、版本、脚本或输出文件。
- **用户截图**：依据用户提交的界面证据，未取得对应原始探测器数值。
- **官方说明**：厂商手册或发行说明。
- **推断/待验证**：有线索，但尚不能作为已确定根因。

## 2. 已验证事实与问题

| 编号 | 事项 | 已确认结论 | 证据与边界 |
|---|---|---|---|
| V01 | 当前安装版本 | EXE、VirtualLabAPI、VirtualLab.Programming 均为 7.6.1.18 | 安装目录名仍为 7.5.0；不能用目录名推断版本 |
| V02 | 旧版运行时 | EXE 配置为 .NET Framework 4.7.2；Python.NET 的 netfx 模式可以加载这套官方 DLL | DLL 导入成功不表示全局初始化、许可或求解通过 |
| V03 | 新旧接口差异 | 7.6.1 有 `Perform()`、`Perform(Int32)`；与新版 `Perform(CancellationToken)` 不同 | 反射读取公开接口；不可直接照搬新版官方 vlfpy |
| V04 | 当前受限环境的 DLL 调用 | 在 `Globals..cctor()` 中访问用户注册表被拒绝 | `UnauthorizedAccessException`，未进入工程加载；没有修改权限或跳过初始化 |
| V05 | 桌面软件初始化异常 | 多次在 `adaptEnableStateOfMenuItemsForAvailableToolboxes()` 抛出 NullReferenceException | 主窗口菜单初始化栈；不是光学计算异常栈 |
| V06 | 原批处理测试 | 光纤耦合算例、engine 1 两次均在 120 秒后超时，无结果 XML | 无法单凭超时区分 GUI 等待、许可、入口处理或算例问题 |
| V07 | GUI 可显示工程结构 | 用户打开 Logo 扩散器算例后能显示光源、孔径、扩散器和探测器 | 不等于求解通过；之后 V08 提供了求解证据 |
| V08 | GUI 的 Classic Field Tracing | 17:56:14 一致性检查通过；17:56:16 报完成，耗时约 2.736 秒 | 用户截图；输出探测器场中可见 LightTrans Logo |
| V09 | 初始化错误与 V08 的关系 | 截图保留的错误时间为 17:53:38，早于成功计算 | 旧错误仍在消息区不等于本次求解失败；并不表示该异常已修复 |
| V10 | 2026-09-26 的同算例/同引擎对照准备 | 独立脚本已生成，输入快照和哈希已记录，5 项离线检查通过 | 当日仅完成准备；2026-09-27 的实际执行见第 8–9 节 |

### 2.1 注册表拒绝与工具箱异常是两个不同问题

受限环境中的直接 DLL 调用：

```text
System.UnauthorizedAccessException
HKEY_CURRENT_USER\Software\Wyrowski Photonics\Fusion
RegistryAccess.GetString -> Globals..cctor()
```

用户桌面启动/批处理过程中软件记录的异常：

```text
System.NullReferenceException
VirtualLabApplication.UI.FormMainNew.adaptEnableStateOfMenuItemsForAvailableToolboxes()
VirtualLabApplication.UI.FormMainNew.FormMainNew_Load(...)
```

不能把二者混为一谈，不能推断“提升权限必然修复空引用”，也不能推断“改 Python 包版本即可修复 GUI 菜单”。

### 2.2 GUI 运行结果目前能证明什么

- 模型一致性检查通过。
- 此次 Classic Field Tracing 流程报告正常完成。
- 探测器返回了与 Logo 扩散器算例目的相符的场分布图。
- 此次菜单初始化错误没有完全阻断这个算例和引擎。

目前不能证明：能量守恒误差、采样收敛性、与官方参考值的定量一致性、批处理结果导出、Python 数值回读、其他求解引擎可用性。

图像较暗或有颗粒不能单独作为计算错误判据；必须结合显示模式、场数据、输入参数和参考结果。尚未取得这些数值证据。

## 3. 2026.2 版本的历史测试：与当前问题分开

历史测试目录：`work/02_analysis_code/virtuallab_python_probe_20260924/`。

- 默认 .NET Framework 未能按新版 wrapper 方式完成依赖加载。
- 按 2026.2 自带运行时配置切换 CoreCLR 后，受限环境曾在全局初始化期间遭遇注册表拒绝。
- 用户在普通桌面运行后，通过了 wrapper 初始化，停在 `Lightpath.Load`：官方 `TUT.0131_FiberCouplingEfficiency.os` 返回文件类型不支持。
- 官方示例与下载原件一致；内部为含 `VirtualLabAPI, Version=2023.1.1.556` 的旧二进制序列化文件。
- [官方 2026.1 发行说明](https://www.lighttrans.com/docs/release-notes/v2026.1/)明确指出：旧二进制文件不再直接加载，需要外部转换器。

**推断**：旧格式转换链路是当时最有证据的怀疑对象，但未用新版格式文件完成对照，因此不能宣称唯一根因已确定或修复完成。

2026-09-26 检查时，历史 `D:\Program Files\Wyrowski Photonics GmbH\VirtualLab Fusion 2026.2.3 Trial\VirtualLab.exe` 路径已不存在；原因未确认。不能假定该安装仍可直接复用。

## 4. 尚未确认的根因

以下均不得当作已验证结论：

1. Trial 许可证是否异常、是否影响批处理或结果导出。
2. 工具箱配置是否缺失、损坏或不兼容。
3. 7.6.1 安装组件是否完整。
4. 新旧版本是否存在配置相互影响。
5. 空引用是否是批处理超时的唯一原因。
6. 中文路径、工作目录或外部资源解析是否参与此前失败。
7. 直接 DLL 调用在普通桌面环境能否绕开 GUI 特有初始化并正常求解。

本轮不删除配置、不修改注册表、不更改许可证、不混装 DLL、不关闭用户已有软件窗口。

## 5. 下一步：与成功 GUI 基线对齐

### 5.1 对照条件

| 项目 | 固定设置 |
|---|---|
| 安装 | `C:\Program Files\Wyrowski Photonics\VirtualLab Fusion (7.5.0) Trial` |
| 算例 | `FocusTopicFiles/Diffractive_Beam_Shaping_0001_Diffuser_Design_for_LightTrans_Logo.os` |
| 引擎 | Classic Field Tracing，批处理参数 `-engine 0` |
| 原件保护 | 记录源文件 SHA256，保存输入快照，不改原始工程 |
| 实际加载文件 | 安装目录中的官方原件，保留相邻资源查找条件 |
| 进程工作目录 | 安装目录；输出路径独立指定到本项目 runs 目录 |
| 等待与反馈 | 每 10 秒报告状态，最长 120 秒；不自动重试 |
| 终止范围 | 超时仅终止本次启动的子进程，不操作既有 GUI |
| GUI 基线限制 | 用户未提供当时内存中的完整参数；若 GUI 中改过参数，需要另行对齐 |

注意：相较原失败测试，除算例和引擎外，新的加载位置和工作目录也明确设为官方安装位置。这是建立可用基线的对照，不是严格单变量根因实验。若成功，仍需后续拆分变量确认此前失败原因。

### 5.2 文件与执行顺序

新目录：`work/02_analysis_code/virtuallab_logo_control_20260926/`。

1. 先从普通桌面双击 `run_logo_batch.cmd`：Python 启动官方 EXE 批处理。
2. 检查新 `runs/` 目录中的 `result.json`、`process.json`、`stdout.log`、`results.xml`、`ProcessingInfo.log` 及实际产生的独立数据文件。
3. 若批处理仍失败，先读取新增证据，再决定是否运行 `run_logo_api.cmd`；不同时启动两个测试。
4. API 对照显式调用 `Perform(Int32(0))`，使用相同算例；结果对象返回不等于数值验证通过。

`vendor_exception_delta.log` 仅在厂商全局异常日志新增内容时生成。它可能夹杂其他已打开会话的日志，必须结合时间戳判断，不能全部归因于测试子进程。

### 5.3 截至 2026-09-26 的准备状态

- 已执行 `--prepare-only --mode batch`，没有调用厂商 DLL 或启动 EXE。
- 准备证据目录：`prepared/20260926T180126_304003100_batch/`。
- 已运行 5 项离线单元测试：命令的算例/engine 0；无结果不能通过；XML 返回仍需审查且超时不能通过；畸形 XML；API 对象不等于数值验证。
- 截至 2026-09-26，未执行新的 Logo 批处理或 DLL 求解。后续 2026-09-27 的受控执行和 GUI 自动化结果见第 8–9 节。

### 5.4 分级验收标准

| 层级 | 必须具备的证据 | 当前状态 |
|---|---|---|
| A：接口加载 | 正确版本的官方程序集加载 | 7.6.1 已通过 |
| B：GUI 求解 | 同算例完成日志 + 探测器输出 | 用户截图与 2026-09-27 GUI 自动化复现均已通过 |
| C：自动化调用 | 指定算例/引擎完成，取得非空结果，无致命求解错误 | GUI 界面自动化已完成求解与 Ex 振幅 ASCII 数值回读；独立批处理/API 未通过（见第 12 节） |
| D：数值一致性 | 相同参数下 GUI/API 结果可比较；检查采样、单位、强度/功率或场分布 | GUI 基线/扰动数组已可比较；同参数 GUI/API 一致性未通过，单位仍待核对（见第 12 节） |
| E：参数控制 | 已知参数扰动产生可解释变化，恢复参数后结果可复现 | 单参数扰动、保存、重算已通过；恢复后连续两次输出一致，但与初始基线网格不同，需固定采样完成逐点回归（见第 12 节） |
| F：本项目模型 | RF-Air-多层膜基准与 TMM 一致，再验证光斑、楔角、ROI 等 | 未开始 |

进程返回码 0、存在 XML、显示出 Logo、返回 detector 对象分别只支持相应层级，不能替代全部验收。

## 6. 证据索引

- 当前安装软件的原始异常日志：`C:\ProgramData\Wyrowski Photonics\VirtualLab Fusion\Exception.log`。
- 7.6.1 API 根因日志：`work/02_analysis_code/virtuallab_python_probe_20260926_v761/runs/20260926T173502_netfx/result.json`。
- 7.6.1 原批处理超时：同目录 `runs/20260926T174401_batch/`、`runs/20260926T174741_batch/`。
- GUI 完成截图：用户本轮提供的 `codex-clipboard-c2b03b21-e9b5-4484-8734-c0d6711b246b.png`；原始附件位于用户临时目录，未复制或改写，长期保存性不能保证。
- 2026.2 用户桌面错误：`work/02_analysis_code/virtuallab_python_probe_20260924/runs/20260924T222640_coreclr/result.json`。
- 旧版手册：安装目录 `VirtualLab.pdf`，第 8 章第 84–85 页给出 `-performLPD` 和 engine 编号；第 34 页给出 Trial Configuration 入口。上述内容在前序诊断中已读取，不意味着本轮又完成了软件运行。
- 详细历史记录：[[VirtualLab_Official_Python_Probe_20260924]]、[[VirtualLab_761_Python_Probe_20260926]]。

## 7. 建议

先完成同算例、同引擎的自动化验证，再讨论系统建模。当前没有证据表明必须重装 Python、提高多项式复杂度、重新做光学模型或重做 CAD；这些都不针对已定位的软件调用问题。

若仍出现工具箱配置异常，可以检查软件的 Trial Configuration / License Information，并把原始异常栈交给厂商；但不能把配置检查描述成已验证的修复。


## 8. 2026-09-27 当前环境对照执行

本次按第 5 节的既定顺序执行了同一官方 Logo 算例，原件 SHA256 为 `621ba621abe3f832c2b86b720941add486c6a5db06228460aac79f3e224aa647`，两个运行的输入快照哈希均与原件相同。

1. 批处理（Classic Field Tracing，`-engine 0`）：本次启动 PID 24764；120.156 秒后超时，仅终止该测试子进程。未生成 `results.xml` 或 `ProcessingInfo.log`，`stdout.log` 为空；厂商全局异常日志未新增内容。证据：`../../work/02_analysis_code/virtuallab_logo_control_20260926/runs/20260927T095910_345247400_batch/`。
2. 随后运行 API 对照：`VirtualLabAPI` 和 `VirtualLab.Programming` 均加载为 7.6.1.18；在 `Globals..cctor()` 抛 `System.NullReferenceException`，未进入 Logo 工程加载和 `Perform(Int32(0))`。证据：`../../work/02_analysis_code/virtuallab_logo_control_20260926/runs/20260927T100124_257447900_api/`。
3. 既有 GUI 进程 PID 25276 仍在；本次脚本未关闭它。自动化验收层级 C 仍未通过。

本次 API 异常类型与 2026-09-26 受限环境记录的注册表 `UnauthorizedAccessException` 不同。现有日志未给出空引用内部原因；不能据此确定许可证、工具箱配置或注册表为根因。批处理超时也不能区分界面等待、许可、入口处理与求解停滞。下一次排查宜先观察本次批处理启动后的交互界面/弹窗，并取得进程级诊断；保持官方原件、配置和许可证不变。


## 9. 2026-09-27 系统纠错：GUI 自动化与 Trial 批处理启动

### 9.1 已完成的 GUI 自动化

在原有 VirtualLab GUI 进程 PID 25276 中，使用 Windows 界面自动化选中已打开的官方 Logo 工程并触发 `Go!`。`2026-09-27 10:10:12` 一致性检查通过；`10:10:17` Classic Field Tracing 正常完成，报告用时 `00:00:04.8143734`；会话新建 `4: Raw Data Detector #600 after Diffuser #2 (T)`，Light View 与 Data View 均显示 Logo 场分布。Data View 色标当前显示约 `5.9829E-7` 到 `0.024941`，但尚未取得完整场数组、单位及与此前 GUI 运行相同的显示设置，因此不能以色标完成数值一致性验收。此结果证明当前会话可由界面自动化驱动求解；独立批处理/API 状态仍按下文分别判断。

### 9.2 批处理阻塞点的直接观察

- `runs/20260927T101047_642731800_batch/`：45 秒重现仍无 `results.xml`，但在运行时可见新 `VirtualLab.exe` 进程及其窗口。
- 将输出目录改到纯英文路径的独立诊断脚本 `probe_logo_ascii_output.py`：`C:\Users\wuxianzhi\Documents\VirtualLab_batch_diagnostic_20260927\runs\20260927T101336_312274100_batch/`，60 秒超时且无结果；因此中文输出路径不是**唯一**阻塞因素。
- 显示新进程窗口的 `probe_logo_interactive_trial.py`：新窗口被 `Select Toolboxes` 模态对话框阻塞，`Run with Selected Toolboxes` 按钮在等待用户操作。这解释了此前“进程存在、stdout 为空、无 XML”的至少一个直接原因。该对话框显示 Trial 启动次数，但仅凭截图不推断精确剩余配额。
- 在该次已启动的测试中通过工具箱选择后，弹窗消失；`10:15:44` 主窗口记录 `NullReferenceException`。厂商新增异常栈仍指向 `FormMainNew.adaptEnableStateOfMenuItemsForAvailableToolboxes()`。其后 120 秒内没有加载工程或写出结果。证据：`C:\Users\wuxianzhi\Documents\VirtualLab_batch_diagnostic_20260927\runs\20260927T101511_500959800_batch/`，其中保留 `vendor_exception_delta.log`。

因此本次批处理至少有两个连续问题：交互式 Trial 工具箱选择，以及选择后主窗口初始化异常。仍不能认定空引用是后续不执行批处理命令的唯一原因。早期手册给出 `-engine 0` 的批处理示例；本机 GUI 后来为此工程生成 `-engine 2`，当前工程应以生成文件为准（见第 13 节）；[LightTrans Trial FAQ](https://www.lighttrans.com/product/virtuallab-fusion/frequently-asked-questions/general-faqs.html)说明 Trial 存盘与编程功能受限，但网页对应产品时期未必与本机 7.6.1.18 完全一致，不能仅据此判定当前批处理被许可证禁止。

### 9.3 API 与设置文件对照

GUI 在 `10:06:24` 提示 `Global Options could not be loaded and were thus reset to their default values`；`C:\ProgramData\Wyrowski Photonics\VirtualLab Fusion\Current Global Options.options` 于 `10:07:02` 创建。该文件存在后重试 API，`runs/20260927T101217_544646100_api/` 仍在 `Globals..cctor()` 抛 `NullReferenceException`，未进入工程加载。不能把设置文件缺失当作已验证的 API 唯一根因，也不应跳过静态初始化。

### 9.4 当前可用路径与后续验收

截至本节现场检查时，可重复的自动化入口是**已有 GUI 会话中的界面控制**，已完成同算例求解与结果视图生成。此后完整的 Ex 振幅数组导出及参数扰动已在第 12 节验证；本项目 RF-Air-多层膜模型仍待验证。独立批处理/API 在当前 Trial 安装中未跑通；后续若需要无人值守批量计算，应向厂商提交本次 `Select Toolboxes` 启动行为、`10:15:44` 原始异常栈和 API 的 `Globals..cctor()` 异常，并确认本机 Trial 对批处理输出与外部 API 的支持范围。


## 10. 2026-09-27 官方导出入口与人工对照

在当前已打开的 Logo 工程中，GUI 的 `File → Export → Create Batch Mode Files` 可进入 `Set Folder` 对话框。界面明确提示 `Enter the folder path (Should contain only ASCII characters.)`。已预建纯英文路径 `C:\Users\wuxianzhi\Documents\VirtualLab_batch_diagnostic_20260927\official_export`，当时尚未完成导出；同日晚间已完成并执行三次受控对照，见第 13 节。

上述导出与厂商原命令的受控运行已在同日晚间完成，证据和限制见第 13 节。


## 11. 2026-09-27 用户另存工程的 GUI 对照

用户另存的 `D:\Users\wuxianzhi\Desktop\test.os` 于本次重新连接桌面后正常加载；本次只读取和求解，未覆盖该原件。工程路径为 Gaussian Wave → Aperture → Diffuser，连接 Raw Data Detector #600（Diffuser #2、透射 T、Far Field Operator）。`16:19:50` 一致性检查报告无问题；`16:19:54` Classic Field Tracing 完成，软件报告耗时 `00:00:03.4893414`，产生 `3: Raw Data Detector #600 after Diffuser #2 (T)`。Data View 显示场图和约 `5.9829E-7` 至 `0.024941` 的当前显示色标。该证据再次确认现有 GUI 可被界面自动化驱动，但色标不是完整数值数组。

在该 Harmonic Field 结果为当前活动窗口时，点击 `File → Export` 的主入口，弹出 `Export Harmonic Field` 保存框；其“保存类型”仅列出 24-bit RGB 位图、16-bit 灰度 TIFF 与 EMF。这次验证的是默认图像导出入口，**尚未排除 Export 右侧子菜单中的 FIN/TXT/CSV 数值导出**。安装手册 `C:\Program Files\Wyrowski Photonics\VirtualLab Fusion (7.5.0) Trial\VirtualLab.pdf` 第 747、754–756 页明确列出 Harmonic Field 的 FIN 完整场格式及 ASCII TXT/CSV 单场量格式；能否在本机 Trial 实际导出，还需界面与落盘文件对照。

检查数值导出子菜单时，远程桌面会话再次由 Active 变为 Disc，界面捕获失败。尚未完成数值文件落盘、单位/网格核查、另存副本后的参数扰动和重算；不能将其写为已验证能力。下次连接后先关闭尚在的 `Export Harmonic Field` 图像保存框，再检查 Export 子菜单，最后在独立副本上修改一个可回退参数。

## 12. 2026-09-27 工程副本的参数控制与数值回读

### 12.1 工程原件与参数修改

- 用户另存原件：`D:\Users\wuxianzhi\Desktop\test.os`，9,714,153 字节，SHA256 `b6976e1a328422adf0cb5b5d81e45e835c70ed75bcb4830548670bfadd4b6fe8`。本次结束前复核哈希不变。
- 实验副本：`../../work/02_analysis_code/virtuallab_logo_control_20260926/variants/test_parameter_control_20260927.os`。复制后哈希与原件一致；仅在副本中将 Gaussian Wave 的 X 向 Waist Radius 从 500 µm 改为 550 µm，Y 向保持 500 µm；软件界面的 X 向半角发散由 0.023703° 变为 0.021548°，Rayleigh 长度由 1.2086 m 变为 1.4624 m。保存后副本大小 9,714,150 字节，SHA256 `106a2678fda4fbea127809a9c01674a2f19ade1958fd9160c9ed08e1cbcb95dd`。
- 副本运行的一致性检查无问题；Classic Field Tracing 完成，软件报告耗时 `00:00:02.7324064`，生成 `6: Raw Data Detector #600 after Diffuser #2 (T)`。该结果仅说明上述 GUI 会话的模型运行成功。

### 12.2 机器可读的数值导出

在活动 Harmonic Field 探测器结果的 `File → Export → Export as Text` 子菜单中，选择 ASCII `.csv`；导出配置为 Create Header、十进制点、Tab 列分隔符、Vectorial Component `Ex`、Field Quantity `Amplitude`，未勾选转置和移除球面相位因子。成功落盘：

| 条件 | 导出文件 | 字节数 | SHA256 |
|---|---|---:|---|
| X/Y 均 500 µm，原件 GUI 基线 | `../../work/02_analysis_code/virtuallab_logo_control_20260926/variants/waist_x500_amplitude.csv` | 147,076,908 | `df848a213f899d18baf6e3a6bd054a86979eadc121f1a7e32a1eedceb7e099c7` |
| X=550 µm、Y=500 µm，实验副本 | `../../work/02_analysis_code/virtuallab_logo_control_20260926/variants/waist_x550_amplitude.csv` | 146,936,004 | `f203507b6981e05fd41b0240b9057b8df9241cde91d288f9544b004fd8bf9251` |

两份文件头均给出 2590×2402 个采样点、相同的采样间距文字及 `Ex` / `Extracted amplitude`。逐行读取确认各有 2402 行×2590 列，共 6,221,180 个有限、非负数；没有将 PNG 色标当作数值证据。这是单个分量的**振幅阵列**，并非复数场全部信息，也未验证光功率守恒或科学准确性。

| 统计量 | X=500 µm | X=550 µm |
|---|---:|---:|
| 最小振幅 | 5.98293989086469e-7 | 7.84905824035479e-8 |
| 最大振幅 | 0.0249406706699943 | 0.0253002823644614 |
| 均值 | 0.0008729766136205542 | 0.0009154554000315555 |
| RMS | 0.0016139098869052432 | 0.0016925395142442117 |

按相同采样索引逐点比较，`||A_550-A_500||₂ / ||A_500||₂ = 0.06888431535316109`，平均绝对差 `5.2648684238995434e-5`，最大绝对差 `0.002881214789575799`。所有 6,221,180 个文本值均不同。该比较证明两个同网格数值输出存在差异；归因于光束腰改变还需控制自动采样及其它运行状态。恢复参数后的验证见 12.4 节。

### 12.3 单位疑点与适用边界

两份 CSV 头部均写 `Wavelength [mm]: 6.5E-07`，而 GUI 的参考波长显示 650 nm；650 nm 换算应为 `6.5E-04 mm`。同一头部写 `Sampling distance [mm]: (0.00015488; 0.00015654)`，其中 X 向乘 2590 得约 `0.4011392 mm`，而 GUI 探测器横轴宽约 `401.14 mm`。两处均相差约 1000 倍，**推断**该版本 ASCII 头部可能把米数值标作 `[mm]`，尚未查明软件是否还有其它坐标约定或导出缺陷。后续定量建模前需用 FIN/原始工程参数或厂商说明核准单位；当前比较只按相同网格索引进行，不把头部 `[mm]` 直接用于物理坐标计算。

独立批处理的 Trial 工具箱弹窗与其后的初始化空引用、外部 API 的 `Globals..cctor()` 空引用均未因本次 GUI 成功而解决。当前可以通过已连接的 GUI 做交互式自动化建模、求解和单场量数值导出；无人值守批量处理仍不能宣称可用。

### 12.4 恢复参数后的重复性检查

在实验副本的当前 GUI 会话中，将 Gaussian Wave 的 X 向 Waist Radius 从 550 µm 恢复到 500 µm，Y 向仍为 500 µm；界面衍生参数回到半角发散 0.023703°、Rayleigh 长度 1.2086 m。**未保存这次回退到磁盘**，因此 `test_parameter_control_20260927.os` 磁盘文件仍保持已保存的 X=550 µm 试验版本。恢复后第一次 Classic Field Tracing 于 `18:02:57` 完成，用时 `2.8788194 s`；第二次于 `18:08:13` 完成，用时 `2.8713243 s`，两次一致性检查均无问题。

恢复后的 `7:` 和 `8:` 两个探测器结果网格均为 **2562×2426**，CSV 头部均写采样间距 `(0.00015654; 0.00015488) [mm]`。对应文件：

| 文件 | 字节数 | 全文件 SHA256 |
|---|---:|---|
| `../../work/02_analysis_code/virtuallab_logo_control_20260926/variants/waist_x500_restored_amplitude.csv` | 146,939,178 | `b28a09ca42077f6263ab68ecd0e1682e012fa9729fc17581c57e511ad367b538` |
| `../../work/02_analysis_code/virtuallab_logo_control_20260926/variants/waist_x500_restored_repeat_amplitude.csv` | 146,939,178 | `39f168016d19b91a61d6fe074e2ece37f050c0aad8a760eac0f8204ec8fc2dbb` |

两次全文件哈希不同仅因为头部导出时间不同；跳过头部后，完整数值区 SHA256 均为 `2ff694a197fb798cd855fff6376b0930b5afc2ccd33bfa61596577e04d82aa33`，即**同一回退状态连续两次导出的数值区逐字节一致**。第一份回退场经逐行检查有 2426×2562 个有限振幅值，最大值 `0.0249407312665268`，平方和 `16.20433941351856`；原始 500 µm 基线的最大值 `0.0249406706699943`，平方和 `16.204339417419277`。平方和仅作为数组统计量，不能在单位和功率归一化尚未核准时直接称为物理功率。

**关键限制：**最初 500 µm 基线与 550 µm 扰动场的网格均为 2590×2402，采样间距文字为 `(0.00015488; 0.00015654) [mm]`；回退后网格变为 2562×2426，采样间距文字顺序也交换。GUI 的 Gaussian Wave → Sampling 页确认启用 `Automatic Sampling`，Oversampling Factor=1。因网格/采样位置不同，不能直接将恢复后的每个像素与最初基线逐点相减，也不能把 12.2 节的 6.888% 差异单独解释为参数效应。下一步应在另一个工程副本中明确固定源与探测器采样，再做 500→550→500 的同网格逐点回归；或者先确认物理坐标/单位，再对不同网格做保守重采样比较。



## 13. 2026-09-27 厂商生成的批处理文件与受控运行

### 13.1 官方导出与参数口径

在已加载用户另存工程的 GUI 中执行 `File → Export → Create Batch Mode Files`，选择纯 ASCII 目录 `C:\Users\wuxianzhi\Documents\VirtualLab_batch_diagnostic_20260927\official_export`。软件 Messages 在 18:31:17–18:31:19 逐项确认保存 `system.os`（9,714,153 字节）、`parameters.xml`（21,348 字节）、`sample_batch.bat`（388 字节）。`system.os` 与用户原件 `D:\Users\wuxianzhi\Desktop\test.os` 的 SHA256 同为 `b6976e1a328422adf0cb5b5d81e45e835c70ed75bcb4830548670bfadd4b6fe8`，导出并未改变原工程内容。

厂商批处理调用的关键参数是 `-performLPD system.os <输出目录> -parameters parameters.xml -engine 2 -subfolder`；批处理文件用 `%VirtualLab_AppDir%\VirtualLab.exe` 定位程序。`parameters.xml` 将 Classic Field Tracing 的 `<Index_Batch>` 设为 `2`。此前独立批处理脚本用 `-engine 0`，且未传 `-parameters`、`-subfolder`；因此旧脚本不是本工程在当前安装中由 GUI 导出的标准调用，不能由旧脚本超时单独判断批处理能力。`Index_Batch` 是批处理编号，不能直接推断外部 DLL 的 `Perform(Int32)` 应传 `2`；API 仍在静态初始化阶段失败，未到调用引擎编号的步骤。

XML 的波长为 `0.00064999999999999997 mm`，即约 650 nm；X/Y Waist Radius 各为 `0.5 mm`。这与工程 GUI 参数相符，也为 12.3 节 CSV 头部 `Wavelength [mm]: 6.5E-07` 的单位疑点提供了同软件、同工程的对照：XML 数值与其 `mm` 单位自洽，CSV 头部的单位或数值解释仍需核准。

### 13.2 厂商原命令的两次测试

独立运行器 `../../work/02_analysis_code/virtuallab_logo_control_20260926/probe_vendor_batch_20260927.py` 仅为厂商 `.bat` 设置 `VirtualLab_AppDir`，按原命令启动，记录进程和输出，超时后只终止新建的测试进程。两次测试证据分别在 `../../work/02_analysis_code/virtuallab_logo_control_20260926/runs/20260927T183337_vendor_batch/` 和 `../../work/02_analysis_code/virtuallab_logo_control_20260926/runs/20260927T183846_vendor_batch/`。

| 测试 | 新建 VirtualLab PID | 结果 | 输出目录 |
|---|---:|---|---|
| 18:33 | 38956 | 约 100 秒超时 | 仅原有 `system.os`、`parameters.xml`、`sample_batch.bat` |
| 18:38 | 32444 | 约 100 秒超时 | 同上，未生成求解结果 |

两份运行记录均为 `status: timeout`。其中 `returncode: 0` 是超时并终止子进程后包装命令的退出码，**不是求解成功**。两次标准输出均显示调用了 `-engine 2 -parameters ... -subfolder`；厂商异常日志无新增字节。第二次测试的窗口可访问性树直接显示新进程的 `Select Toolboxes` 模态窗口和 `Run with Selected Toolboxes` 按钮；自动点击因窗口前台进程标识不可用而未成功。前两次测试未越过弹窗；第三次同命令测试已经完成弹窗后的直接验证，见 13.3 节。

前两次只终止新增的测试进程，原有 GUI PID 38012 仍在；结束后没有遗留测试进程。第三次处理弹窗后的结果见 13.3 节。


### 13.3 同一厂商命令在关闭 Trial 窗口后的结果

第三次用同一 `sample_batch.bat` 启动测试，证据位于 `../../work/02_analysis_code/virtuallab_logo_control_20260926/runs/20260927T184649_vendor_batch/`。新建 PID 31072 的窗口可访问性树明确显示 `Select Toolboxes` 和 `Run with Selected Toolboxes`；所有可见工具箱复选框已勾选，按下该按钮后弹窗消失。紧接着新进程 Messages 于 18:47:49 记录 `NullReferenceException`。厂商 `vendor_exception_delta.log` 的 896 字节新增栈指向 `VirtualLabApplication.UI.FormMainNew.adaptEnableStateOfMenuItemsForAvailableToolboxes()` → `FormMainNew_Load(...)`，与 9.2 节先前独立测试的栈位置一致。

该新进程继续等待至约 100 秒后超时；输出目录仍只有导出的三份输入文件，没有 `results.xml`、`ProcessingInfo.log` 或探测器数值文件。仅终止 PID 31072；原有 GUI PID 38012 和用户原件保持不变，复核没有遗留测试进程。当前已直接确认**厂商标准批处理命令**也存在两个连续阻塞：每次新进程启动要求交互处理 Trial 工具箱窗口；完成选择后，主窗口初始化抛空引用，未进入工程求解。自动关闭弹窗本身已可实现，但仍无法使批处理完成。下一步应针对该初始化栈收集厂商诊断或与正常安装/许可证环境对照；不能通过反复改引擎编号或跳过初始化来宣称 API/批处理可用。
