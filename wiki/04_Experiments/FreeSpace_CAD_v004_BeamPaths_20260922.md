---
type: experiment
status: draft
created: 2026-09-22
updated: 2026-09-22
sources:
  - FreeSpace_CAD_v003_Stage04_Modeling_20260922.md
  - ../../work/01_simulation_models/04_Mechanical_CAD/free_space_v004/stage04_beam_paths/
tags:
  - mechanical-cad
  - optical-path
---

# v004：含光路的 STEP 装配

## 交付

在 v003 已交付的 62 实例名义装配中增加独立 `OPTICAL_PATHS__DISPLAY_ONLY__v004` 子装配。保留原零件几何、位姿和 0.100 mm 腔隙，没有修改或覆盖原 STEP。路径取自已交付的 `optical_layout.json`，不是重新设计光学系统。

- [完整装配＋光路 STEP](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v004/stage04_beam_paths/outputs/20260922T090859Z_718bd9/assembly_with_beam_paths.step)
- [隐藏外壳的光路展示版 STEP](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v004/stage04_beam_paths/outputs/20260922T090859Z_718bd9/optical_cutaway_with_beam_paths.step)
- [仅光路 STEP](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v004/stage04_beam_paths/outputs/20260922T090859Z_718bd9/beam_paths_only.step)
- [预览](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v004/stage04_beam_paths/outputs/20260922T090859Z_718bd9/beam_paths_preview.png)
- [生成脚本](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v004/stage04_beam_paths/build_beam_paths.py)

## 颜色与路径

绿色 `ILLUMINATION_GREEN`：光源焦点 → M1 OAP 反射 → 入射孔径/快门所在直线段 → BS 反射 → 真空窗 → RF → wafer。

红色 `WAFER_RETURN_RED`：wafer 反射 → RF → 真空窗 → BS 透射 → M2 OAP 反射 → 接收光瞳所在直线段 → M3 OAP 反射 → field stop。未确认光谱仪内部入口，不将路径随意延长进入其内部。

共 16 个中心线圆柱段和 9 个方向箭头。路径圆柱半径 0.65 mm，箭头半径 2 mm、长度 7 mm，**全部仅用于显示，不是真实光斑、光束包络、NA 或物理零件**。近 RF 处入返光几乎重合，没有为图面清楚而改变坐标；可通过单独隐藏绿色/红色子装配观察。重合段会因显示粗细遮蔽另一颜色，这是显示限制。

展示版只是移除遮挡视线的腔壳、盖板、底板以及停放附件等，不是加工剖切方案；完整版本仍保留全部 62 个原实例。多数支持 STEP 装配层级的 CAD 浏览器可单独控制光路组显示；颜色/透明度效果取决于导入器设置。

## 验证与限制

- 校验 v003 建模源码哈希、62 实例位姿和体积，路径节点与原 `optical_layout.json` 完全一致。
- 完整装配 STEP 回读有效：87 实体 = 62 原实例 + 25 光路辅助实体。
- 展示版回读有效：76 实体；仅光路版回读有效：25 实体。
- 已打开预览检查颜色、方向与遮挡情况。原 STEP 哈希仍为 `dfd92e92353f7609dc95a2d2f2803cde1c3ccd99483ff0225993579ecfee57ad`。
- 详细节点、线段长度、文件哈希和回读结果见同目录 `beam_path_manifest.json`。
- 沿用单折射率中心光线/近轴布局，不是新增的 200–600 nm 完整追迹。没有另画 RF 反射场、多次腔内往返、ghost 或分光镜未用端口；本次不认证干涉、通量或全孔径像差。
- 光路辅助实体故意穿过透射光学件并在反射面相交，进行机械干涉分析时必须排除该辅助组。

在 v003 相同 CadQuery 环境中执行 `python build_beam_paths.py` 可重新生成独立输出目录。若基线建模源码已变化，脚本会停止并要求复核，而不是悄悄混用不同版本。没有使用 SolidWorks。
