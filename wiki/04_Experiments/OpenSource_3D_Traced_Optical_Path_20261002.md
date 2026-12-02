---
type: experiment
status: reviewed
created: 2026-10-02
updated: 2026-10-02
sources:
  - OpenSource_Mainline_A_Validation_20261002.md
  - ../../work/04_results_and_datasets/open_optics_ray_diagram_20261002/
tags:
  - ray-tracing
  - visualization
  - partial-system-validation
---

# 当前建模状态与三维计算光路图

## 一句话结论

**基础波动核和局部腔模型已经建成；整机相干波动模型尚未完成。已有几何追迹可以输出三维光路，不需要用 STEP 光束实体代替传播。**

## 输出与适用范围

- [三维整机计算光路 PNG](../../work/04_results_and_datasets/open_optics_ray_diagram_20261002/traced_system_3d.png)
- [测量腔与谱仪局部放大 PNG](../../work/04_results_and_datasets/open_optics_ray_diagram_20261002/traced_system_details.png)
- [整机 SVG 矢量图](../../work/04_results_and_datasets/open_optics_ray_diagram_20261002/traced_system_3d.svg)
- [局部 SVG 矢量图](../../work/04_results_and_datasets/open_optics_ray_diagram_20261002/traced_system_details.svg)
- [连接与坐标检查](../../work/04_results_and_datasets/open_optics_ray_diagram_20261002/diagram_audit.json)

图来自 v008 已保存的反射、折射和光栅衍射交点；本轮重新绘制并核对跨坐标系的连续性，没有重新运行完整波动传播，也没有重建机械模型。谱仪仍为项目代理处方，不是厂家原始处方。

本轮核对了 23 个连续入射状态、276 条谱仪光线，跨模块位置衔接最大差异约 2.51×10⁻¹³ mm、方向差异约 1.27×10⁻¹⁴。该检查证明数据坐标衔接，不证明真实仪器精度。

光谱采样为 12 个波长，约 234.34–595.08 nm；不宣称已经覆盖 200–600 nm 全波段。外部光路沿用旧几何处方的固定布局折射率，不能当作新模型的全波段色散预测。

图保留计算出的光线位置，1 mm 指光线束分布，不是线条粗细。总图的厘米级尺度会让光束看起来很细，测量腔单独放大展示。圆环标识光束范围及 ROI，不是新增光学元件；所有元件名称标记用于识别节点，不代表机械外形。

当前显示 wafer 首次返回；没有把 RF 直接参考回波、各次往返、所有 ghost 的相干叠加伪装成已经实现的整机结果。线条颜色与透明度用于分类，不代表光功率或干涉强度。

## 仍需完成

按 [[OpenSource_Mainline_A_Validation_20261002]] 的边界，继续验证二维倾斜腔、返回成像与 RF 上表面/额外界面，然后才能输出可信的整机复场、光强分布与光谱响应。当前图可以用于审查路径、折转、光束分布和模块衔接，但不能替代这些验证。

## 可重复生成入口

`work/02_analysis_code/open_optics_validation_20261002/plot_traced_system.py`：只读历史追迹 JSON，不导入 CAD 或调用商业软件；输出至独立结果目录。原始追迹数据的哈希保存在 `diagram_audit.json`。
