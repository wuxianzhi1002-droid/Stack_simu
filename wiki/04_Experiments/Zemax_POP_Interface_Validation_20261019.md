---
type: experiment
status: reviewed
created: 2026-10-19
updated: 2026-10-19
sources:
  - Low_NA_Zemax_API_Feasibility_20261019.md
  - ../../work/02_analysis_code/zemax_pop_validation_20261019_v1/
  - ../../work/04_results_and_datasets/zemax_pop_validation_20261019_v1/final_audit.json
tags: [Zemax, POP, ZBF, interface-control, reproducibility]
---

# Zemax→ZBF→Python：本机接口与独立重跑验证

## 一句话结论

后续商用OAP名义模型已经实际下载、导入并完成局部反向几何/功率和独立重跑控制，见[商用OAP与EQ-99X](Commercial_OAP_EQ99X_Validation_20261019.md)。其空Coating的MIRROR默认为厚Al，不是理想反射或原厂DUV复镀膜；本页自由空间转换结论不能自动变成离轴OAP/RF资格。

本机API许可、POP计算、复场导出、Python解析及相位/功率口径转换均已实际跑通：200/400/600nm、x/y两确定偏振共6例通过局部控制；独立重跑18个ZBF逐字节一致。**这不是EQ-99X真实源、实际OAP或现有倾斜腔全系统的验证。** 未改冻结内核、未提交GPU作业、未操作用户已有Zemax窗口。

## 模型、环境与输入

- 新建独立后台实例和三面全空气顺序系统；物面无限远，起始面1、终止面2，相距10mm，无透镜/反射镜/镀膜/材料。
- GaussianWaist控制：x/y的1/e²强度半径0.4/0.5mm；偏心、额外孔径参数、高阶模式均为0，系统半口径2mm。网格512×512、窗口4×4mm、间距7.8125µm、总功率1W；无随机抽样，随机种子不适用。
- 确定x/y偏振分别运行，不以非偏振平均复场代替。各例保存终面、面1、面2，故18个ZBF是6例×3文件，终面与面2相同，不是18个独立算例。
- API版本231205（安装文件版本23.12.05），实际PremiumEdition/API许可有效；安装 `D:/Program Files/Ansys Zemax OpticStudio 2024 R1.00/`。
- Windows本地Python3.12.4、NumPy1.26.4、pythonnet3.1.0、clr_loader0.3.1，netfx运行时。复用 `work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe`，没有安装或修改环境。
- 本机实际导出目录 `D:/Users/wuxianzhi/Documents/Zemax/POP/BEAMFILES/`；采用独立ASCII文件前缀，重名拒绝；逐个复制到项目结果，原文件未删除。

## 实际结果与适用条件

全部数组512×512、有限、波长/n=1正确，原始ZBF与NPZ逐值一致。非对称束腰和POP文本强度共同验证x/y排列，不只依赖自造格式样本。

| 波长，x/y均通过 | 原始功率相对1W最大绝对差 | 解析高斯复场相对L2差 | 独立FFT自由传播复场相对L2差 |
|---|---:|---:|---:|
| 200nm | 1.515e-13 W | 4.903e-9 | 1.978e-11 |
| 400nm | 1.515e-13 W | 8.039e-9 | 9.431e-12 |
| 600nm | 1.517e-13 W | 1.078e-8 | 6.209e-12 |

仅移除单个整体相位常数；**未拟合束腰、幅值或二次相位**。FFT对照为近轴Fresnel传播，与本轮小发散角控制一致，不冒称全矢量Maxwell验证。

- 与POP有限有效位数文本逐网格强度比较，峰值归一化最大差≤1.571e-7；交叉偏振功率比例≤1.260e-54。
- 验证代码中的本轮门槛：功率差1e-9W、交叉偏振1e-12、束宽相对差2e-4、文本峰值归一化差2e-6、复场相对L2差2e-5。不替代项目完整光谱/模式/网格门槛。
- 独立新建实例/系统重跑：18对ZBF的SHA256及复数数组全部完全一致。仅证明本机相同软件/环境/控制模型本次重复性，不保证跨软件升级、机器或随机/GPU反演永远逐位相同。
- 最终源码与证据审计通过：11个本地源码/入口，159项证据文件hash，详见 `final_audit.json`。

## 必须处理的相位与功率差异

本轮原始场符合 `exp(+iωt)` 传播符号。直接按项目 `exp(-iωt)` 使用，复场L2差0.00334–0.01002；取复共轭后，传播差降至1.978e-11以内。因此转换包显式记录共轭，不直接搬用原始相位。此判断限定本轮全局轴对齐/近束腰控制，不能跳过任意反射/坐标变换检验。

绝对光程的整体相位尚未登记；瑞利范围外的参考球面也未验证。[官方互操作说明](https://optics.ansys.com/hc/en-us/articles/23239731653139-ZBF-Import-Export)提示远束腰球面参考问题，后续不可静默忽略。

本轮ZBF满足 `Σ(|Ex_raw|²+|Ey_raw|²)=1W`，是网格点功率幅值，不是V/m；与[官方格式定义](https://ansyshelp.ansys.com/public/Views/Secured/Zemax/v251/en/OpticStudio_User_Guide/OpticStudio_Help/topics/Zemax_Beam_File_ZBF_Binary_Format.html)及本轮POP文本读回相符。仅对本轮n=1近轴横向场，转为峰值相量V/m：

`E_SI = conj(E_raw) × sqrt(2 Z0 / (dx dy))`，`Z0=376.730313668Ω`。

按 `Σ(|Ex|²+|Ey|²)dxdy/(2Z0)` 验算，最大功率差1.5211e-13W。这是单位换算的代数闭合，不是EQ-99X绝对辐射定标或倾斜界面全矢量功率认证。

六份转换包均标记 `CONTROL_ONLY_NOT_RF_INPUT`、`absolute_piston_registered=false`：本轮空气面在起点后10mm，不是现有系统RF下z=0/石英侧，禁止直接作为正式腔输入。

## 失败与修正均保留

1. `pop_01`：首版未取到ZBF/文本；代码及异常保留。物面与光阑重合等因素未单独隔离，不直接定为许可/CUDA或唯一几何根因。
2. `pop_02`：POP实际已生成文本和BEAMFILES下ZBF，但脚本只找POP父目录；中文束腰参数也未匹配英文waist，仍为1mm。属于文件收集/配置问题，不是预定0.4/0.5mm控制完成。独立 `run_pop_v3.py` 按实际目录及中英文schema修正，原版未覆盖。
3. `readback_01`：NumPy bool写JSON失败；记录/样本保留。独立 `verify_outputs_v2.py` 转为内置bool后重跑，未修改原光场或放宽门槛。
4. 退出时原生警告 `FRU__delta_init(): Attempt to start when running!` 已在独立重跑stdout保留；六例分析消息为空，导出/读回通过，不据此抹去结果，也不声称警告根因已解决。只关闭本轮自身创建的实例。

## 本地文件与已验证复现入口

代码位于 `work/02_analysis_code/zemax_pop_validation_20261019_v1/`，逐文件接口/依赖/状态见[分析代码索引](../05_CodeNotes/Analysis_Code_Function_Index.md)。

结果根目录 `work/04_results_and_datasets/zemax_pop_validation_20261019_v1/`：

- `connect_01/connection_report.json`：实际连接/许可/接口反射。
- `pop_01/`、`pop_02/`、`readback_01/`：全部失败证据保留。
- `pop_03/`：第一组成功六例，ZMX、CFG、文本、18份ZBF/NPZ和实际源码hash。
- `readback_02/verification.json`：全部解析/功率/偏振/相位/传播验证及格式样本。
- `delivery_01/`：六份有单位/时间符号/坐标限制的空气控制NPZ/JSON，源码快照、环境及manifest。
- `replay_20261019_01*`：保存入口独立重跑的全部模型/结果及stdout/stderr；`replay_comparison.json`含18对ZBF比较。
- `final_audit.json`：最终11源码/159证据hash、快照及重复性审计。

工作目录为仓库根目录，PowerShell执行：

```powershell
& './work/02_analysis_code/zemax_pop_validation_20261019_v1/reproduce.ps1' -RunName 'replay_my_001'
```

本轮完整实际使用 `-RunName replay_20261019_01`；每次须新ASCII名，已有路径拒绝覆盖。入口依次运行 `run_pop_v3.py`、`verify_outputs_v2.py`、`finalize_delivery.py`，逐步保存stdout/stderr，失败停止。其他机器须先核对安装路径/许可/环境，不能假称无条件可复现。本轮无远程提交脚本/作业号。

独立比较的实际入口：`compare_replay.py --first <pop_03绝对路径> --second <replay_20261019_01绝对路径> --output <新的JSON绝对路径>`；原输出已保存，重跑须新输出名。最终审计入口 `audit_delivery.py` 已执行，原 `final_audit.json` 存在时拒绝覆盖。

## 后续尚未验证

下一项是离轴源点→全局偏移/倾角/偏振映射，以及有限圆孔传播、窗口/网格收敛；之后才是实际OAP/窗口/镀膜、多源点非相干积分和完整光谱。没有真实元件资料时保持设计假设标签，不用单GaussianWaist冒充EQ-99X，不平均逐模式归一化反射率，不豁免原五ROI/200–600nm密谱及盲反演门槛。
