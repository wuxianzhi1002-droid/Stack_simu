---
type: code_note
status: reviewed
created: 2026-09-24
updated: 2026-09-24
sources:
  - ../../work/02_analysis_code/virtuallab_python_probe_20260924/
tags:
  - VirtualLab
  - pythonnet
  - interface-validation
---

# VirtualLab 2026.2 Trial 官方 Python 接口实测

## 结论

用户在普通桌面运行后，官方 Python.NET wrapper 已通过全局初始化，但在 `Lightpath.Load` 加载官方示例时返回 `File type ... not supported`，尚未运行求解。当前最有证据的解释是官方示例仍为 2023.1 旧二进制格式，而 2026.1 起需要外部转换器；尚需通过 GUI 打开旧文件及新版格式工程对照测试，区分转换器链路问题和嵌入式 API 文件类型注册问题。不能宣称已取得耦合效率、完成参数扫描或验证本项目多层膜模型，也不能将当前错误归因于 Trial 许可证。

## 测试对象和来源

- 本机软件：`D:\Program Files\Wyrowski Photonics GmbH\VirtualLab Fusion 2026.2.3 Trial`；库版本 `2026.2.3.10030`。
- 官方 TUT.0131：https://www.lighttrans.com/use-cases/feature-use-cases/running-virtuallab-fusion-optical-simulations-with-python.html
- 官方 ZIP：https://www.lighttrans.com/fileadmin/shared/UseCases/TUT.0131_Cross-Platform%20Simulation%20VLF%20and%20Python.zip
- 示例光学工程：`TUT.0131_FiberCouplingEfficiency.os`，光纤耦合效率测试，并非本项目 RF-Air-wafer 系统。
- 官方 wrapper 使用 `pythonnet` / `clr` 加载 VirtualLabAPI、VirtualLab.Programming，通过 `Lightpath.Load` 和 `LightPathDiagramWrapper.Perform` 调用引擎，不是鼠标自动化。
- .NET 运行时选择方法：https://pythonnet.github.io/pythonnet/python.html

## 环境及原文件保护

独立目录：`work/02_analysis_code/virtuallab_python_probe_20260924/`。

Python 3.12.4；Python.NET 3.1.0；clr_loader 0.3.1。使用本目录 venv，新依赖只装入该 venv；NumPy 等既有依赖通过 system-site-packages 只读复用。与官方教程 Python 3.11 存在版本差异，尚未做版本矩阵验证。

`official_TUT0131.zip` 与 `official/` 保留厂商原始内容；未提取缓存 pyc。`official_hashes.json` 保存原文件哈希；官方 Python wrapper 在每个运行目录中保持不变，仅修改工作副本 `config.ini` 的本机安装位置和线程数（2）。`wheels/sources.json` 记录 PyPI 来源与核验过的 SHA256。没有修改安装目录、许可证、系统注册表或用户已有 VirtualLab 窗口。

## 真实执行结果

| 运行 | 结果 | 证据目录 |
|---|---|---|
| 默认 CLR，按官方 wrapper 的导入方式 | 默认落入 .NET Framework，找不到 `System.Runtime.CompilerServices.Unsafe` | `runs/20260924T222229_default/` |
| CoreCLR 初次诊断 | 运行时信息格式化函数报 `length must be > 1`，属于测试日志展示问题，未到厂商接口 | `runs/20260924T222237_coreclr/` |
| 修复日志展示后，按软件自己的 runtimeconfig 加载 .NET 8 | 到达官方 `GlobalOptions.Initialize()`，因注册表拒绝访问而停止 | `runs/20260924T222250_coreclr/` |
| 用户普通桌面运行 CoreCLR | wrapper 初始化成功；`Lightpath.Load` 返回文件类型不支持，未进入求解 | `runs/20260924T222640_coreclr/` |

第三次的根因异常：

```text
System.UnauthorizedAccessException:
Access to the registry key
'HKEY_CURRENT_USER\Software\Wyrowski Photonics\Fusion' is denied.
```

调用栈包含 `RegistryKey.CreateSubKey` → `RegistryAccess.get_vlBaseKey` → `FileSystemSupport` → `GlobalOptions.Initialize`。因此是加载配置期间的访问限制，不是光学计算发散。未通过重定向注册表、跳过初始化、修改 DLL 等方法规避此限制。

每次运行保存 `stdout.log`、`result.json`、`process.json`。注意前三次父进程本身退出码为 0，但 `result.json.success=false`；不能将父进程正常结束视为测试成功。当前脚本已修正父进程失败退出码，修正后仅做静态检查，不重复触发同一拒绝访问。

## 可复测入口和剩余关卡

双击 `work/02_analysis_code/virtuallab_python_probe_20260924/run_test.cmd`，从用户普通桌面会话运行官方接口测试。无需预先改权限或使用管理员身份；如果仍然失败，应保留具体错误并交由软件厂商确认。脚本不会更改许可证，只启动自己的 Python 子进程；超过 120 秒只终止该子进程，不终止用户 GUI。每次使用独立时间戳输出目录。

通过标准：不只看 DLL 导入或进程退出，要读取有效数值结果，再与官方示例参考结果比较。之后才进行同参数重复、已知参数变更、结果回读和反向恢复验证。当前这几项均未执行。

试用版通用 FAQ 提及保存工程及 C# 模块限制，但没有在本次运行中达到许可判定阶段：https://www.lighttrans.com/products-services/virtuallab-fusion/frequently-asked-questions/general-faqs.html

即使光纤耦合示例通过，也不能直接推出 RF-Air-多层膜系统正确；后续仍需平行腔与 TMM 一致性、有限光斑、独立面倾斜、接收 ROI、宽带 ILS 等验证。

## 普通桌面复测：旧文件格式诊断

### 已确认事实

- 用户复测耗时约 6.924 秒，失败阶段 `load_official_optical_setup`，说明此前注册表限制不再阻止本次 wrapper 初始化，但不证明求解和许可证检查通过。
- 运行目录中的 `TUT.0131_FiberCouplingEfficiency.os` 与官方下载 ZIP 原件一致；SHA256 为 `b800b09f302e76c7a71950460247adc81de9df1f2d27a7785c001fd11212435e`。
- 只解压查看文件头、未反序列化：`.os` 是 ZIP 容器，内部 `Zipped_Document` 是旧 .NET 二进制序列化数据，包含 `VirtualLabAPI, Version=2023.1.1.556` 和 `VirtualLabAPI.Core.LightPath.Lightpath`。扩展名本身不是问题，文件内容格式才是关键。
- 官方 2026.1 发行说明明确：运行时改为 .NET 8，旧二进制格式不再直接加载，打开时自动调用外部转换器。来源：https://www.lighttrans.com/docs/release-notes/v2026.1/
- 对照检查另一份官方 Python 扫参包 `TUT.0350_Cross-Plattform Parameter Sweep of Gratings with Python.zip`：其中 `TUT.0350_GratingEfficiency.os` 也是同一 2023.1.1.556 旧二进制格式。因此换用这份教程不足以构成新版文件格式的对照测试。来源：https://www.lighttrans.com/use-cases/feature-use-cases/cross-platform-parameter-sweep-with-python.html

### 推断与尚未验证项

旧格式转换链路不完整是当前首要怀疑，不等同于已经证明唯一根因。尚未确认本机 GUI 是否能触发转换器，也未确认嵌入式 Python 进程是否需要额外的文件类型注册或转换器初始化。安装目录的文件名搜索未找到明显命名为 Converter 的程序，不证明系统上不存在转换器。

### 最小下一步

1. 用户在 VirtualLab GUI 中手动打开官方原始 `.os`，记录能否打开及完整提示；不自动操作 GUI，不反复更改 Python 环境。
2. 如果 GUI 可以打开：在许可允许时另存新版副本，保留原件，再用相同 Python wrapper 测试；Trial 若禁止保存，则向厂商索取已转换的、适配 2026.2 的 XML 格式 `.os`。
3. 如果 GUI 也失败：向厂商确认旧文件转换器的安装与 Trial 支持情况，或直接索取新版示例。
4. 若已确认新版文件在 GUI 可打开但 Python 仍失败，再排查 API 初始化/类型注册差异，而不是继续把问题归咎于旧格式。

不建议：改文件后缀伪装格式、编辑二进制内容、混装旧版 DLL、跳过许可证、在未出现权限错误时盲目提升管理员权限。当前未执行转换，也未获得求解数值结果。
