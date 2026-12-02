---
type: code_note
status: reviewed
created: 2026-09-26
updated: 2026-09-26
sources:
  - ../../work/02_analysis_code/virtuallab_python_probe_20260926_v761/
tags:
  - VirtualLab
  - pythonnet
  - interface-validation
---

# VirtualLab 7.6.1 Trial Python 接口测试

## 结论

安装目录虽然名为 `VirtualLab Fusion (7.5.0) Trial`，但可执行文件和官方 API 库实际版本均为 **7.6.1.18**。Python.NET 在 .NET Framework 下能加载官方 DLL；全局初始化访问用户注册表时被当前受限执行环境拒绝。未加载光学工程、未执行求解，不能声称跑通，也未证明此版本修复了 2026.2 测试的文件格式问题。

## 已确认事实

- 安装位置：`C:\Program Files\Wyrowski Photonics\VirtualLab Fusion (7.5.0) Trial`。
- 软件 runtime 配置为 .NET Framework 4.7.2；本次显式使用 `pythonnet.load("netfx")`，没有混入 2026.2 的 .NET 8。
- DLL 实际加载路径均属于这次安装，`VirtualLabAPI` 和 `VirtualLab.Programming` 版本均为 `7.6.1.18`。
- 用公开类型反射核对：该版本 `LightPathDiagramWrapper.Perform()` 无需 CancellationToken；存在字符串文件路径构造函数。`GlobalOptions.Initialize()` 和新版 `DataDisplayToNull` 不适用于此版本，存在 `Globals.InitGlobals()` 与 `DataDisplayToConsole`。
- 因此新脚本是本项目编写的旧版适配测试器，调用官方 DLL；不是“原封不动运行新版官方 vlfpy”。
- 测试源工程选用安装包自带 `FocusTopicFiles/Fiber_Coupling_0002_Optimal_Working_Distance_for_Coupling_Light_into_Single_Mode_Fibers.os`，复制到每次运行目录并记录 SHA256。保留原件，不使用 2023.1 教程文件测试 7.6.1。

## 运行证据

测试代码和输出根目录：`work/02_analysis_code/virtuallab_python_probe_20260926_v761/`。

1. `runs/20260926T173447_netfx/`：DLL 加载成功，给 `Globals.DataDisplay` 赋值时 Python.NET 显示笼统反射 TypeError。
2. `runs/20260926T173502_netfx/`：增加显式静态初始化调用，只为展开原始异常、不跳过初始化，确认根因：

```text
System.UnauthorizedAccessException:
Access to the registry key
'HKEY_CURRENT_USER\Software\Wyrowski Photonics\Fusion' is denied.
RegistryKey.CreateSubKey -> RegistryAccess.GetString -> Globals..cctor()
```

发现权限拒绝后停止引擎调用，没有改注册表、权限、安装目录或许可证，也没有尝试其他入口绕过该拒绝。

## 用户桌面复测入口

- `run_test_v761.cmd`：Python.NET 直接调用测试。实际在当前环境测试过，到全局初始化受阻；之后的加载、求解和结果读取代码尚未运行验证。
- `run_batch_v761.cmd`：推荐的官方批处理协议测试，由 Python 启动原厂可执行程序，参数为 `-performLPD <input.os> <output_dir> -engine 1`。依据本机 `VirtualLab.pdf` 第 8 章，第 84–85 页：1 表示 Field Tracing 2nd Generation，输出为 `results.xml`、`ProcessingInfo.log` 及可能的独立结果文档。此入口仅完成静态检查，未在当前受限环境中执行。

两者复用之前建立的 Python 环境，不重装或改变包；每次创建独立时间戳目录。子进程隐藏启动，120 秒超时只终止本次测试进程，不终止用户已有软件窗口。超时本身不能判断是计算慢、弹窗等待还是许可问题，需结合日志判断。

批处理的 `success` 仅表示进程返回 0 且产生可解析、非空的结果 XML，不代表光学正确性。必须进一步检查 ProcessingInfo.log 和 XML 内容、有效数值及参考结果，再进行重复性和参数扰动验证。Trial 能否实际执行该算例仍待验证。

## 下一步

用户在普通桌面运行 `run_batch_v761.cmd`，回传日志和结果目录；无需预先调整权限或使用管理员身份。若成功，再验证数值而非停留在进程成功；若遇到许可错误则按厂商支持处理，不能通过旧版或批处理规避许可。
