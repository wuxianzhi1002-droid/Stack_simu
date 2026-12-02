---
type: code_note
status: reviewed
created: 2026-10-29
updated: 2026-10-29
tags: [B1, figure, reproducibility, svg]
sources:
  - work/02_analysis_code/b1_multifiber_connection_figure_20261029_v1/draw_connection.py
  - work/02_analysis_code/b1_multifiber_connection_figure_20261029_v1/figure_config.json
  - work/02_analysis_code/b1_multifiber_connection_figure_20261029_v2/draw_connection.py
  - work/02_analysis_code/b1_multifiber_connection_figure_20261029_v2/figure_config.json
  - work/04_results_and_datasets/b1_multifiber_connection_figure_20261029_v2/delivery_manifest.json
  - work/04_results_and_datasets/b1_multifiber_connection_figure_20261029_v2/visual_review.json
---

# B1多光纤连接示意图：本地生成与复现

## 交付

报告使用v2最终稿；v1草稿及对应源码/图保留。PNG为4800×2550、300 dpi；SVG保留矢量路径及文本（未转轮廓，编辑时需可用Microsoft YaHei字体）。白底、紫粉配色、细线，图含(a)共用像面五位置取样、(b)独立光纤重排、(c)单级成像光谱仪/二维探测器、(d)多行谱带独立提取。

- 图：`work/04_results_and_datasets/b1_multifiber_connection_figure_20261029_v2/B1_multifiber_connection_paper_v2.png`与同名`.svg`。
- 源码和配置：`work/02_analysis_code/b1_multifiber_connection_figure_20261029_v2/`。
- 初次渲染记录/源码与输出SHA：同名结果目录`delivery_manifest.json`。
- 人工视觉检查：`visual_review.json`，引用渲染清单和两张图的SHA；不回写初次渲染清单中`pending_visual_review`历史阶段状态。

## 环境与命令

Windows，本机既有`D:/Users/wuxianzhi/anaconda3/python.exe`，Python3.12.4，Matplotlib3.8.4，NumPy1.26.4（环境读取，绘图脚本不依赖NumPy接口）；字体`C:/Windows/Fonts/msyh.ttc`。没有安装或升级依赖，无随机数、GPU、云、Zemax或光学仿真。

工作目录为仓库根`D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu`：

```powershell
& 'D:/Users/wuxianzhi/anaconda3/python.exe' work/02_analysis_code/b1_multifiber_connection_figure_20261029_v2/draw_connection.py
```

默认拒绝覆盖既有输出；精确复现应在独立项目副本/新版本目录执行，或明确确认仅重生本图输出后使用`--allow-overwrite`。后者会覆盖本图PNG/SVG/渲染清单，不是默认操作；不覆盖已审查的v1/v2原件。脚本用自身位置确定根目录，相对输出和通道颜色由`figure_config.json`决定；无科学输入数据。PNG/SVG容器元数据可能依运行环境变化，不保证跨环境字节一致；结构/通道对应及视觉需重新检查。

## 逐文件接口

| 文件 | 功能/接口 | 输入与输出 | 验证 |
|---|---|---|---|
| `work/02_analysis_code/b1_multifiber_connection_figure_20261029_v1/draw_connection.py` | `main()`；默认禁止覆盖；生成初稿 | 同目录JSON→v1 PNG/SVG/manifest | 本地执行并看图；草稿连线易被误解，保留不用于报告 |
| `work/02_analysis_code/b1_multifiber_connection_figure_20261029_v1/figure_config.json` | 画布、字体、配色/五路编号、输出目录、说明 | v1绘图配置 | 已实际读取；无物理计算参数 |
| `work/02_analysis_code/b1_multifiber_connection_figure_20261029_v2/draw_connection.py` | `main()`；重排部分采用拓扑列举，避免穿过相邻纤芯；文本边界检查 | 同目录JSON→v2 PNG/SVG/manifest | 本地L2绘图成功，PNG已视觉检查；非科学L3 |
| `work/02_analysis_code/b1_multifiber_connection_figure_20261029_v2/figure_config.json` | 最终图编号、五路身份/颜色、画布与输出设置 | v2绘图配置 | 已实际读取，输入/输出SHA在清单 |

## 图义边界与检查

固定通道顺序C、Xm、Xp、Ym、Yp；颜色与ROI身份对应，不表示波长或功率。样品/像面是编号示意，不宣称实际成像无翻转；(b)左端将(a)的五根独立光纤按身份列举，不再表示实际入纤坐标。狭缝/分光部分是功能框，非内部镜面光路。条带中的竖线是识别纹理，不是新仿真/测量谱线。

适用于单级长狭缝成像谱仪原理，不是ARYELLE交叉色散Echelle的级次布局。每条谱带覆盖多行像素，五路分别提取；图示不证明无串扰、实物可装配、同帧曝光时序或200–600 nm/0.02 nm全部指标。既有科学代码/ILS/P1模型均未改。

已实际检查：文字在画布内、PNG无明显重叠/裁切、编号颜色一致、纤芯无合束歧义、图内范围声明可读。仅生成说明图，不新增科学结论。
