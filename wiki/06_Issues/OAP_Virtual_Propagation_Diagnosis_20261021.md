---
type: issue
status: reviewed
created: 2026-10-21
updated: 2026-10-21
sources:
  - ../../work/02_analysis_code/zemax_native_layout_20261021_v1/diagnose_reflection.py
  - ../../work/02_analysis_code/zemax_native_layout_20261021_v1/diagnose_reflection_v2.py
  - ../../work/02_analysis_code/zemax_native_layout_20261021_v1/audit_physical_propagation.py
  - ../../work/04_results_and_datasets/zemax_native_layout_20261021_v1/reflection_diagnostic_02/
tags: [Zemax, OAP, diagnosis, virtual-propagation, invalid-geometry]
---

# OAP 看似透射的原因：镜后虚传播，原光路未通过物理方向检查

## 结论与更正

用户指出原生布局图的光线看似穿过 OAP。对原计算输入和扩展入瞳观察副本重新作原生逐面追迹后，确认**不是单纯投影或线框显示问题**：第3面确实是 MIRROR，但其后错误的传播/坐标安排把后续参考面放到反射光线的反向延长线上，产生虚传播。

此前只检查“材料为 MIRROR、49条光线无接口错误、输出方向平行、数组有限”不够；还把反射后的带符号折射率方向直接当作物理能流方向，漏掉了一次反射的奇偶符号。因此，先前把原生图描述为“源经 OAP 后实际向上准直”的物理解释应撤回。关闭箭头不能修复这个问题，也不能作为其原因。

**这是原计算模型中已经存在的问题，不只是扩展入瞳观察副本的问题。**本页初次诊断时只完成诊断，没有修改镜面、镜后距离/坐标断点，没有重算光场、全谱或反演，也没有把失败模型悄悄替换为另一套图。之后用户授权的独立修正见文末续记，原诊断和原失败仍成立。

## 原始证据

输入1：原实际光场导出的 `commercial_optical_train_fullband_20261020_v2/native_initial_01/400.000000nm_x/nominal.zmx`，SHA256 `474342c7ad8d40765c2a6a9944b04012007ed3107b66b57bd354a8505b7a7034`。

输入2：可视化的 `zemax_native_layout_20261021_v1/native_export_03/oap_coverage.zmx`，SHA256 `5395b719595c230a52d628e979e1428c450ddf53882fc256aa89c72fab8c5360`。

两者均未修改。`reflection_diagnostic_02/actual_input.npz` 与 `coverage_view.npz` 保存每组49条光线在1/2/3/4/5面的原生返回值、全局矩阵、交点、方向及法线；不是根据图片拟合出的线。

以第1面参考坐标原点为基准，两套模型的主光线结果一致：

| 检查项 | 实际结果 |
|---|---|
| 第3面材料 | MIRROR |
| 镜面位置 | 约 (0,0,0) mm |
| 入射物理方向 | 约 (0,0,+1) |
| 镜面法线 | 约 (0,−0.70710678,−0.70710678)，整体反号不影响反射结论 |
| 依反射定律应有的出射物理方向 | 约 (0,−1,0) |
| 第5面位置 | 约 (0,+50,0) mm |
| 沿真实出射方向的镜面→第5面距离 | **−50 mm** |
| 原生累计光程第5面−第3面 | **−50 mm** |
| 第3面LDE厚度 | **+35.3553390593 mm**，在一次反射后选择了虚传播侧 |

先前3D图把第3面到第5面之间的线画出来，因而在镜面另一侧显示了反射线的反向延长段，看起来像透射。这不是镜面被当作透明介质。

## 方向约定与独立闭合

[Ansys 官方说明](https://optics.ansys.com/hc/en-us/articles/42661754065171-How-to-model-a-beam-splitter-in-Sequential-Mode)明确：经过奇数次反射后，顺序模型的真实传播采用负厚度，正厚度表示虚传播；不能靠坐标断点或180°旋转绕开这个约定。

对本例无散射/无衍射的顺序系统，接口返回的反射后方向采用带符号折射率约定；在同一全局坐标中，按此前 MIRROR 次数的奇偶修正物理方向后检查：

`d_reflected = d_incident - 2*(d_incident dot n)*n`

- 原入瞳49条光线：反射定律最大向量误差 `7.350280982167758e-16`，镜后真实有向距离范围 **−50.4761116570 到 −49.5261090615 mm**。
- 扩展入瞳49条光线：反射定律最大向量误差 `6.588961403521383e-16`，镜后真实有向距离范围 **−61.4542436256 到 −39.7062585619 mm**。
- 两组每条光线有向距离均为负，且与原生累计光程变化一致到 `1e-9 mm` 内。反射本身存在，但向后续面传播的部分为虚传播，`forward_real_propagation_pass=false`。

证据：`reflection_diagnostic_02/physical_propagation_audit.json`。原始 `reflection_diagnostic.json` 中不考虑反射奇偶的向量检查 false 是排查中间结果，不直接拿它声称 Zemax 不遵守反射定律；最终审计已说明正确方向约定。

## 对原结果的影响

- 撤回原生图作为“真实源→OAP→下游准直传播已经验证”的依据。原PNG/模型/报告保留，不能用新图覆盖失败事实。
- 原工程全谱和近似反演的数值文件、CPU/GPU一致性、数组闭合、拟合残差依然是原模型的可复现数值记录；**不再能据此支持真实 OAP 光路或整机可行性**。两套算法共享原模型定义时，即使拟合偏差很小也可能共同包含几何错误。
- 原谱有限源积分未收敛的限制继续存在；这次新增的是更基础的镜后物理传播资格失败，不能仅以继续提高积分阶数解决。
- 不从本次诊断推断所有独立历史 Zemax 工程都错误；结论限于已核验的这两个具体模型及其依赖链。全谱受影响幅度须在正确几何重建、光场和全谱重算后量化。

## 修复前必须满足的条件（本次尚未实施）

独立版本中联合检查镜后厚度、坐标断点和下游元件位置，不仅改一个箭头或翻转图片。逐面确认真实反射定律、沿能流方向正路径、累计光程方向、孔径/偏振和原生POP传播，再重新导出光场，评估全谱与反演是否需要重算。保留旧版本与所有失败，不热改已有冻结模型。

## 复现与执行记录

本地仓库根，Python3.12.4，既有pythonnet/netfx与OpticStudio2024R1；独占新standalone实例，关闭的仅是脚本自己的实例，无远端GPU或全谱优化。

```powershell
& 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe' -B -u 'work/02_analysis_code/zemax_native_layout_20261021_v1/diagnose_reflection.py'
& 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe' -B -u 'work/02_analysis_code/zemax_native_layout_20261021_v1/diagnose_reflection_v2.py'
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B 'work/02_analysis_code/zemax_native_layout_20261021_v1/audit_physical_propagation.py'
```

第一版诊断已完成一组追迹并保存NPZ，因NumPy bool JSON序列化失败退出；保留脚本/部分数组。独立v2只将两个布尔值转为Python bool、新02目录，两组完整追迹与报告实际成功。末条仅重读已保存原生数组，核反射奇偶和有向距离，不作新的光学计算或模型修复。所有入口拒绝覆盖已有输出；需要再次执行时使用新目录/新版本。

## 2026-10-21 独立修正与06:15续查

用户授权后新增 `oap_real_reflection_field_20261021_v1/`，原模型及上述失败完全保留。`model_v3.py` / `geometry_03` 联合修正镜后厚度、退出坐标断点和固定400 nm下游机械居中，反射定律和已核正向路径通过；不是仅改箭头或图片。

06:15一次性检查实际执行，确认旧批处理已退出后，完成最终模型三个波长双偏振的1024/2048原生POP，并做独立4096/计算窗口对照。文件、复场数组和功率闭合与采样资格分开记录；仍存在圆孔后复场采样不通过，不能恢复旧全谱/反演的物理解释。没有自动重算全谱或反演。

正式逐项结果、最终模型、实际原生布局和复现命令见 [[../04_Experiments/OAP_Real_Reflection_Field_Validation_20261021]]。新原生模型 `geometry_03/real_reflection.zmx` 是独立文件，原图不覆盖。
