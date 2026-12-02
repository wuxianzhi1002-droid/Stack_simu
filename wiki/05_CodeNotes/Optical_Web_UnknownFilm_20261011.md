---
type: code_note
status: draft
created: 2026-10-11
updated: 2026-10-11
sources:
  - ../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/
  - ../../work/02_analysis_code/multi_roi_unknown_film_20261011/run_web.py
  - ../../work/04_results_and_datasets/multi_roi_unknown_film_1689113/
tags: [web, GPU, TMM, unknown-film]
---

# 8769：七参数未知膜厚网页 v2

## 入口与用途

[新页面](http://127.0.0.1:8769/)为独立代码/结果目录及独立进程；原8768不覆盖。重启入口为`../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/start.cmd`。

默认反演路线：L₀、βx、βy、HSQ/PSS/SOC/TiO₂四层厚度，共七参数。保留已知膜厚TMM-only及原完整空间修正作对照；光谱生成仍保留原CPU/GPU空间模型及探索模式。

## 操作

1. 可点击“载入七参数验证算例原始光谱”，再点击“用当前光谱反演”；原始观测不是上一次拟合预测。
2. 也可生成兼容五ROI全波段光谱或上传带配置/ROI元数据的原始NPZ，再选未知膜厚路线。生成时的膜厚只影响生成光谱，不当作反演初值。
3. “查看七参数验证结果（1689113）”只读取历史存档，不重新运行；页面明确显示七个结果和完整五通道残差。

## 模型与约束

- 当前七参数入口限定五ROI、200–600nm/0.02nm，原ROI、名义入射角、材料n,k、source/QE/ILS与其他仪器配置；四个生成膜厚允许在原bounds内不同。单ROI或其他ILS/波段不偷偷套用此资格。
- HSQ20–40nm、PSS1–20nm、SOC/TiO₂各30–50nm，L95–105μm，两倾角各±0.005°。四层膜厚在五ROI共享，局部间隙随位置和共同倾角变化。
- 反演使用已验证的可变膜厚TMM＋楔形圆盘ROI解析平均＋严格ILS；没有在线完整空间修正，不是完整空间模型盲反演。
- 网页只传观测和输出路径给`run_web.py`；不传生成参数初始化。包装入口核对`unknown_backend.py`及`run_stage2.py`冻结哈希，然后原样运行40代/56总体DE、独立粗搜索、多起点局部拟合和七参数GPUJacobian。每次先检查CPU/GPU数值回调。
- 结果JSON包含七参数和原始summary；NPZ同时含预测、观测、残差、恢复膜厚及验证标记；CSV附未验证提示。`unknown_film_pilot`表示已有有限单例验证，不代表全配置、全bounds或实验精度资格；拟合NPZ不得再次当原始观测。

## 验收状态

7项接口检查通过：页面/扩展JS、七参数存档、原始观测核对、无真值初始化、独立runner、兼容配置拒绝、NPZ上传及旧存档保留（部分合并于同一测试）；两个JS语法检查通过。原8768和8769均监听，图形脚本HTTP200。

真实新页面任务`gpu_c22cdcab776f4b1a82d172b1519b0366` / Slurm1689279已提交；完整运行/回收及下载审计待核对。不把接口成功当作新网页端到端通过，也不把重复同一验证算例当作新的物理可靠性认证。

浏览器已实际核对默认七参数路线、1689113存档的七个值和五通道残差显示，预览图留在`../../work/04_results_and_datasets/optical_spectrum_web_unknown_film_20261011/web_preview.png`。原始观测加载会显示生成参数作为数据标识，但新反演配置和远程入口不读取这些值初始化。
