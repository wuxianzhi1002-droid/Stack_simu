---
type: code_note
status: reviewed
created: 2026-10-21
updated: 2026-10-21
sources:
  - ../../work/02_analysis_code/source_weighted_sampling_illustration_20261021_v1/
  - ../../work/04_results_and_datasets/source_weighted_sampling_illustration_20261021_v1/figure_02/
tags: [EQ99X, finite-source, Gauss-Hermite, angular-spectrum, illustration]
---

# 有限源加权采样与单源位置光场：论文风格示意图

## 图与解释

![有限源带权采样及单源位置角谱示意](../../work/04_results_and_datasets/source_weighted_sampling_illustration_20261021_v1/figure_02/source_sampling_and_angular_modes.png)

- (a) 亮度背景是当前名义100×180μm FWHM二维高斯，非厂家实测图；白虚线为半峰值轮廓。25点位置/权重直接读取修正OAP的400nm保存元数据`source_tables['5']`，没有另造均匀网格。GH3/GH5/GH7分别为3×3/5×5/7×7求积节点；图以GH5举例。
- 圆面积严格按求积权重缩放，既不是实际源点面积，也不是点处亮度本身。GH权重包含数值积分规则的贡献，不应当作简单高斯亮度采样值；25点权重和为1（浮点误差内）。
- 红圈j表示一个源位置贡献。它在下游形成整片复光场E_j(x,y)，而非一条光线；光场可分解为中心传播方向及其他方向的相干角谱分量。不同源位置的贡献按当前非相干源假设以功率相加。
- (b) 是波矢空间的**概念示意**。箭头角度被人为夸张，未由真实场计算；不得读成光束实际发散角/NA或原生Zemax逐光线结果。有限源其他位置仍沿用已声明的局部平移不变场近似，本图不增加其科学资格。

## 本地文件与复现

- 当前图：`work/04_results_and_datasets/source_weighted_sampling_illustration_20261021_v1/figure_02/source_sampling_and_angular_modes.png`（400dpi）与同名`.svg`（矢量文字/线条，亮度背景栅格嵌入）。统一Times New Roman/STIX与期刊式线宽/面板标签；这是示意图，不是新仿真实测图。
- 代码：`work/02_analysis_code/source_weighted_sampling_illustration_20261021_v1/draw_figure.py`及`draw_figure_v2.py`。v1实际绘制figure_01后发现底部图例与说明重叠，保留；v2只修版面，figure_02已实际读图检查。
- 输入：`work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data/field_400.000000.json`与冻结`bundle/code/config.json`；输入SHA、所有25位置/权重、环境/字体与“右图示意”身份保存在figure_manifest.json。既有科学源码、数据和网页未改。
- 执行位置为仓库根：

```powershell
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 'work/02_analysis_code/source_weighted_sampling_illustration_20261021_v1/draw_figure_v2.py' --record figure_02
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 'work/02_analysis_code/source_weighted_sampling_illustration_20261021_v1/verify_delivery.py'
```

原路径独占输出不可覆盖；复现另用新的`--record`。NumPy/Matplotlib仅读取已保存元数据和绘制名义解析亮度，没有执行TMM、光学传播、FFT场分析、GPU任务或修改现有结果。环境实际版本见manifest；无随机数。`verify_delivery.py`核图像可读、权重/数量/哈希/SVG与完整小型源保存副本，输出delivery_verification.json。
