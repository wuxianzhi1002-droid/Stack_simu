---
type: code_note
status: reviewed
created: 2026-10-21
updated: 2026-10-21
sources:
  - ../../work/02_analysis_code/zemax_native_layout_20261021_v1/
  - ../../work/04_results_and_datasets/zemax_native_layout_20261021_v1/
  - ../../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v2/native_initial_01/400.000000nm_x/nominal.zmx
tags: [Zemax, OAP, native-layout, reproduction]
---

# 实际 Zemax 光路的原生可视化：有效光源 → OAP → 准直束

> **2026-10-21后续核查更正：原模型镜后真实传播不通过。**用户指出看似透射后，核实原输入与观察副本均存在镜后虚传播：反射物理方向约−Y，而下游参考面在+Y的50mm，实际有向距离−50mm。下文原生导出/文件读回成功仍是事实，但不能据此认定物理光路正确；“图中实际向上准直”解释撤回。详见[镜后虚传播诊断](../06_Issues/OAP_Virtual_Propagation_Diagnosis_20261021.md)。本次未改模型或偷偷替换图片。

## 交付结论

已直接读取原光场导出时保存的 `nominal.zmx`，由本机 OpticStudio 2024 R1 自带 `Tools.Layouts.Open3DViewerExport()` 渲染原生 3D 布局图。没有在 Python/Blender/网页里另建三维网格，也没有拟合光线或 OAP 曲面。Python 只控制软件、设置视角、保存原生输出和核验文件。

原始工程的精确字节副本、仅整理绘图显示的副本、另行扩展入瞳的观察副本均保留，不能混用。此次没有重算全谱或重做反演。

## 可以直接打开的 Zemax 文件

全部位于 `work/04_results_and_datasets/zemax_native_layout_20261021_v1/`：

| 文件 | 身份和使用范围 |
|---|---|
| `native_export_01/actual_simulation_400nm.zmx` | 原实际输入文件的逐字节副本，SHA `474342c7ad8d40765c2a6a9944b04012007ed3107b66b57bd354a8505b7a7034`，原始入瞳设置 1 mm，全 17 面保留 |
| `native_export_03/actual_model_display_only.zmx` | 推荐查看原算例：只隐藏计算参考面/坐标断点等无实体轮廓，不改原入瞳、光学曲面、实体孔径或传播参数 |
| `native_export_03/actual_pupil.zmx` | 同上，明确保留原 1 mm 入瞳设置；对应 `actual_pupil_YZ.png` 和 `actual_pupil_Isometric.png` |
| `native_export_03/oap_coverage.zmx` | **观察副本而非原算例**：入瞳由 1 mm 改为 22.86 mm，使几何光线覆盖更多 OAP 口径、便于看清发散到准直。OAP/玻璃/坐标/实体孔径未改，但系统入瞳参数确有变化；不能称与原计算输入完全相同，不能据此代替原功率/NA/通光率结果 |

在 OpticStudio 打开上述文件后，使用原生 3D 布局图，起始面 0、结束面 5、波长 1（400 nm）、视场 1、21 条光线，选择 YZ 或 Isometric 视角。0→5 聚焦于源—OAP—停止前参考面；原文件中的后续窗口/RF 等表面没有删除，只是不在这一视图范围内。ZMX 保留光学/绘图面设置，导出工具的相机和起止面参数不保证自动成为 GUI 分析窗口的默认值，故上述设置需在布局窗口核对。

## 原始入瞳的原生视图

以下保留原 1 mm 入瞳，因此在约 203.2 mm 尺度上光线束较细，不能为使图更显眼而冒称其为宽束。

![原入瞳，原生3D布局的YZ视角](../../work/04_results_and_datasets/zemax_native_layout_20261021_v1/native_export_03/actual_pupil_YZ.png)

图中的有效源点位于左侧，OAP 位于右侧，原图线段向上延伸。**后续诊断确认该向上线段是反射线的反向延长，不能称真实出射光。**最终版关闭箭头只属显示处理；此前将问题归于坐标断点/箭头歧义的解释不成立，不是修复。

## 扩展入瞳的观察视图（非原计算条件）

下图仍是 OpticStudio 自身的曲面和真实光线追迹输出，不是自绘/拟合图；仅为观察扩大了系统入瞳。原停止面 6 以后并不在显示范围，不能把此图看成通过后续 1 mm 实体光阑后的完整光束。

![22.86mm入瞳观察副本，Zemax原生等轴测布局](../../work/04_results_and_datasets/zemax_native_layout_20261021_v1/native_export_03/oap_coverage_Isometric.png)

## 模型身份与物理边界

- OAP 是**此前已经用于仿真的 Zemax 原生 OffAxisConicFreeform 曲面**，按 Edmund 25-469 的名义抛物面参数表达反向准直几何；不是本次为画图新增的曲面，不是拟合得到的网格，也不是原厂完整机械 CAD/镜架模型。原局部曲率半径 −203.2 mm、圆锥系数 −1、偏轴参数 −203.2 mm、既定坐标断点保持不变。
- EQ‑99X 在当前计算里是焦点附近的有效发光面/源分布，不包含灯泡、窗口和内部光学结构的完整原厂模型。**本页单个顺序 ZMX 布局显示轴上有效子源的几何光线**；它没有把有限非相干源的多点积分、偏振加权、POP 场分布都显示为一个完整实体灯泡。
- 原全谱中的有限源处理还包含 Python 分布积分/传输近似。不能把此原生几何图当成该近似已消失或有限源积分已收敛的证据。
- 名义铝镜、材料/接收模型的原适用条件不变。49 条点源光线近乎平行只是理想抛物面几何控制，不是实际 EQ‑99X 输出束的发散角精度测量。
- 这次是静态原生布局导出，原 ZMX 可在 OpticStudio 中旋转/缩放查看；不是外部制作的光传播时间动画，也没有把原反演偏差解释为实验精度。

## 实际核验与保留的失败

`native_export_03/native_layout_report.json` 和 `delivery_audit.json` 实际通过：

- 原输入 SHA 未变，精确副本逐字节一致。
- 原入瞳与观察副本共四张 1800×1200 PNG，由原生工具返回 succeeded=true；图像读回、尺寸、非空内容及 SHA 均检查通过，已经人工视觉查看。
- 两组各 49 条原生归一化光线在面 5 有效（无 ray error/vignette），输出方向单位长度通过；对应完整数组保留于 `*_native_rays.npz`。
- 17 面的 TYPE/CURV/CONI/DISZ/GLAS/PARM/XDAT、STOP 和显式孔径/偏心定义逐项比对一致。入瞳变化会更新自动尺寸的计算参考面 0/1/5/16，只有这些自动参考轮廓的半口径从比较中排除；实体 OAP/光阑/窗口半口径没有放宽。
- 初版 `native_export_01` 的两个 3D 图实际成功，但二维 CrossSection 原生返回“无法在无轴系统中使用二维布局图”，故整体 false，缺失的二维图不冒充成功。
- 第二版在扩大入瞳时，严格比较所有自动参考面的半口径触发 guard，`native_export_02` 保留图和异常。独立 v3 只修复这一比较范围、关闭箭头并改用原生 3D YZ 投影，没有覆盖失败版本。
- 原生软件 stdout 的 `FRU__delta_init(): Attempt to start when running!` 提示不自动当作成功或数值失败；交付以工具 succeeded、模型/图/光线完整读回为准。没有触碰用户已开的工程，全部通过脚本独占的 standalone 实例完成，结束时只关闭自己的实例。

## 本地复现

代码：`work/02_analysis_code/zemax_native_layout_20261021_v1/`，5 个 Python 文件及逐项 SHA 在 `delivery_audit.json`；连接函数复用保存的 `zemax_pop_validation_20261019_v1/connect_probe.py`，实际安装目录 `D:/Program Files/Ansys Zemax OpticStudio 2024 R1.00`。

工作目录为仓库根；原生 API 使用既有 `work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe`（Python3.12.4、pythonnet/netfx）。本地数组/图像验收使用 `D:/Users/wuxianzhi/anaconda3/python.exe`、NumPy1.26.4/Pillow。没有安装新软件、调用远端 GPU 或更改全局环境。

实际执行顺序：

```powershell
& 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe' -B -u 'work/02_analysis_code/zemax_native_layout_20261021_v1/inspect_api.py'
& 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe' -B -u 'work/02_analysis_code/zemax_native_layout_20261021_v1/export_native.py'
& 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe' -B -u 'work/02_analysis_code/zemax_native_layout_20261021_v1/export_native_v2.py'
& 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe' -B -u 'work/02_analysis_code/zemax_native_layout_20261021_v1/export_native_v3.py'
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B 'work/02_analysis_code/zemax_native_layout_20261021_v1/audit_delivery.py'
```

上述创建入口拒绝覆盖既有目录，不能直接重复执行。再导出须新输出目录/新版本，保留原报告；仅重新查看 ZMX/PNG 无需重跑仿真。接口能力以本机 DLL 反射结果 `installed_layout_api.json` 为准；参照[官方原生 3D 导出接口说明](https://developer.synopsys.com/docs/zos-api-interface-2025-r2-sp02/interface_z_o_s_a_p_i_1_1_tools_1_1_layouts_1_1_i3_d_viewer_export.xhtml)，文档版本较新，已核本机2024 R1确实提供相应属性/方法。

相关：[工程全谱原运行](Commercial_Fullband_Cloud_Reproduction_20261020.md)、[首次近似反演](../04_Experiments/Commercial_Spectrum_Inverse_20261021.md)、[代码索引](Analysis_Code_Function_Index.md)。

## 2026-10-21 真实反射修正后的独立原生模型

本页旧图保留为失败诊断证据，不因新图而获得物理资格。已按用户要求独立联合修改镜后距离/坐标与固定机械居中，并实际重新导出原生3D布局：`oap_real_reflection_field_20261021_v1/native_layout_02/corrected_scientific_model.zmx` 是保存于显示修改之前的科学模型，`corrected_display_model.zmx` 只隐藏虚拟参考面线框；`coverage_view_only.zmx` 另外扩大几何入瞳，仅用于观察。

新的箭头沿真实反射分支，全局主方向−Y，镜至参考面的主路径+50 mm。图由OpticStudio原生导出，非自绘三维拟合。新光场已生成但采样尚不全通过，详见 [[../04_Experiments/OAP_Real_Reflection_Field_Validation_20261021]]，不能把这幅几何图等同于有限源光场/全谱资格。
