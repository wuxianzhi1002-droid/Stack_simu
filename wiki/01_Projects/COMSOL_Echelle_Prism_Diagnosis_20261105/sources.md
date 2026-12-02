# 来源与用途

任务 TASK_COMSOL_ORDER_SEPARATION_DIAG_20261105；查阅日期 2026-11-05。

## 对话来源

hostId=local；threadId=01a1a58e-314b-7e03-85de-1bb93f8347c2；本次 read_thread 最新五轮（最新完成轮 01a1a771-a111-7b03-82f5-295fe93fdf68）。用途：核实三级次请求及阶段边界，不将旧回报当作模型证据。不向该聊天发送消息。

## 原始本地证据

共同前缀 `work/01_simulation_models/comsol_echelle_prism_20261104_v1/step1_beam_grating_prism/`。

| 文件/位置 | 用途 |
|---|---|
| echelle_prism_three_orders_visual_v1.mph 内 dmodel.xml、smodel.json、modelinfo.xml | 直接只读核查参数、构建矩阵、材料参考值、级次、数据集与解、绘图外层索引、COMSOL 6.3.0.290 |
| BuildBeamGratingPrismV3.java:12–16、28–84、86–137 | 光栅角度与周期、棱镜几何、材料、源束、路径输出 |
| RunThreeOrdersV1.java:7–18 | 67/68/69 扫描与波长绑定 |
| InspectThreeOrdersV2.java:7–14；EvaluateThreeOrdersV1.java:7–17 | sol2 读取、9波长/819射线坐标、3条轨迹绘图 |
| audit_three_orders_final_v2_stdout.log:7–13；build_v3_stdout.log:36–40 | 既有重载审计与光栅面4/参考边11；不是本次重新求解 |
| evaluate_three_orders_v1_stdout.log | 819条最终直线段、源坐标、λ，用于独立方程及投影核算 |
| analyze_prism_directions_stdout.log:7–9 | 单68级523/526/529nm的棱镜前后方向；V2公式独立核查526nm空气值，不再以此拟合空气 |
| RunThreeOrdersControl.java:3–6；EvaluateThreeOrdersControl.java:7–10；evaluate_three_orders_control_stdout.log | 原相对n=1对照的定义及9条中心线 |
| analyze_three_orders_v1.py:15–38；plot_three_orders_v1.py:10–23 | 公共平面和局部基、单位、等比例与中心线放大图区别 |
| three_orders_plane_rays_v1.csv；three_orders_plane_summary_v1.json | 重算投影与束宽比对 |
| three_orders_virtual_plane_v1.png；three_orders_rays_v1.png | 本次实际查看的图形；不据图形推定光学效率 |
| THREE_ORDERS_README.md:4–23；REPRODUCE.md:19–28 | 来源说明，复核其“last two positions”和n=1术语边界 |
| three_orders_manifest_v1.json | 本次12/12大小、哈希匹配；不代表科学合格 |

完整主文件哈希及环境见 `wiki/01_Projects/COMSOL_Echelle_Prism_Diagnosis_20261105/CALCULATION_V2.md`。

## 官方外部来源

1. [COMSOL 6.3 Grating](https://doc.comsol.com/6.3/doc/com.comsol.help.roptics/roptics_ug_optics.6.32.html)：周期方向、表面周期、绝对/相对级次与多分支设置。当前模型为单分支参数扫描，不是同时释放三个衍射级次。
2. [COMSOL 6.3 Diffraction Grating Theory](https://doc.comsol.com/6.3/doc/com.comsol.help.roptics/roptics_ug_optics.6.74.html)：表面平行波矢变化、普通与交叉光栅的区别。
3. [COMSOL 6.3 Medium Properties](https://doc.comsol.com/6.3/doc/com.comsol.help.roptics/roptics_ug_optics.6.06.html)：标准Sellmeier通常是相对空气指数；参考压力为零才作绝对指数解释。
4. [COMSOL 6.3 Optical Dispersion Models](https://doc.comsol.com/6.3/doc/com.comsol.help.roptics/roptics_ug_optics.6.54.html)及[指南PDF](https://doc.comsol.com/6.3/doc/com.comsol.help.roptics/RayOpticsModuleUsersGuide.pdf)，印刷172–173页、PDF171–172零基页：空气Edlen公式3-5、标准空气公式、相对/绝对n换算及μm单位。V2照公式独立实现。
5. [SCHOTT官方玻璃表，2019](https://www.schott.com/en-gb/products/optical-glass/-/media/Project/OnEx/Products/O/optical-glass/Downloads/schott-optical-glass-collection-datasheets-english-may2019.pdf?rev=5358bb64e13a44f2b37f5065490509af)：N-BK7系数，核实模型的B/C六系数，并区别内透过率和表面损失。
6. [SCHOTT N-SF11单页数据表](https://media.schott.com/api/public/content/78e83df5ca2c4da4ad4490a52c80a146?v=1a468147)：候选材料六系数、色散与内透过率；数据表日期2014-02-01，本次实际在线读取。用于方案计算，不是器件采购或全带宽保证。
7. [Thorlabs分辨率说明](https://www.thorlabs.com/catalogpages/Obsolete/2024/MY5X-802.pdf)：理想均匀圆瞳的1.22λf/D公式；只作尺度提示，不替代该系统二维PSF。

官方交叉光栅案例页面与指定旧下载链接本次读取失败，不以未取到的案例内容支持本报告。原生模型和COMSOL通用6.3文档足以完成此处方程核查。
