# 五路共用迈克耳孙 FTS：阶段一单色线型控制（2026-11-25）

## 结论与验证范围

固定工程布局、固定P0高斯控制输入，在200–600 nm 的 **91 个实际单色波长节点**（最大邻点间距 5.000 nm）计算五路，最大 FWHM 为 **0.02719645 nm**（600.000 nm、ROI 1）；全部节点和五芯严格小于0.06 nm：True。每节点独立慢扫描留出门均通过：True。这是一组受控光束的离散波长数值结果，**不是对所有实际源角谱、节点之间每一波长或真实硬件的严格全带资格证明**。五个大角波长与实际前端有限模式是独立补充，并非覆盖全部入射场。当前可评为新增数值模块局部 L2；冻结上游及整体硬件科学有效性不升至 L3。

阶段二的全源样品批次已暂停，待设计线程独立审核阶段一后另行启动；本阶段没有连接远程设备或提交GPU计算。旧 OAP 复场/窗口、GH5 源积分仍继承未收敛事实，没有重跑或改变门槛。

## 固定模型与扫描

- 冻结 EQ-99X 工程场及RF样品基线的身份与限制见 `wiki/04_Experiments/OAP_Corrected_Fullband_Inverse_20261021.md`。本阶段的密集谱线使用固定P0受控高斯场：强度空间标准差0.75 mm，方向余弦 (0.0025, 0.0002)，每个偏振在P0按1 W归一、以0.5权重加功率；该1 W仅是归一，不是实测光源功率。
- FTS使用已有 Optiland 0.6.2 的共同实体 45°、3 mm名义C79-80平板分束器、两顺序臂和3 mm补偿板、固定镜及近法向扫描镜；两臂逐面局部s/p复Jones与固定输出面相位由 `work/02_analysis_code/michelson_5roi_20261124_v1/vector_fts_transfer_multi_v2.py` 计算。裸玻璃、n=0.7+7i铝镜代理、无体吸收或实测镀膜数据均为工程假设，不可解释为商品器件实测效率。
- P1后为 R=−4000 mm、标称100 mm口径、0.5°球面反射镜、40 mm折转镜和折后固定 C79-80 平行校正板（厚5.981939 mm、法线倾角19.257822°），纤端固定阵列400 nm标定一次，五芯直径200 µm。数值波传播采用球面镜切平面衍射和**半径13 mm有效主镜瞳**，折镜波场遮挡和纤芯导模接收未完整建模；原先的布局概览是组件中心示意而非精确净空图；下方另附原生追迹图。
- OPD取−8至+8 mm，步长80 nm，共200001点；近轴动镜位移为±4 mm、步长40 nm。对相同P1固定点使用角谱相位 `2 k δ cosθ`，而非把不同交点光线的 `2δ/cosθ` 几何路程当干涉相位。`work/04_results_and_datasets/michelson_5roi_20261124_v1/scan_phase_audit_01/audit.json` 保存独立平面波相位与横向剪切核对。
- 80 nm OPD采样的奈奎斯特最短波长为160 nm；此处只对200–600 nm单色输入运行，实际硬件带外光、采样计量误差、镜位抖动和相位标定尚需另行验证。使用矩形OPD窗；FFT八倍补零仅用于谱峰插值。

## 数值证据

| 检查 | 结果及限制 |
|---|---|
| 主受控输入逐点五路 | 91波长×5芯，最差 0.02719645 nm；最小扫描调制度 0.989129，输入仅q≈2.5 mrad |
| 预留波长 | 同一控制输入下，对独立留出波长以其余节点插值，FWHM最大绝对偏差 5.06087e-05 nm、最小调制度偏差 4.45106e-05；不构成数学上的连续带上界 |
| 大角单色 | qx=5.5 mrad在200/299/400/499/600 nm五路最差 0.02719783 nm；正交qy=5.5 mrad在200/400/600 nm最差 0.02719851 nm；角谱是窄高斯，不覆盖任意相位和角混合 |
| 角混合压力测试 | 2.5和5.5 mrad独立光束非相干相加，200/400/600nm压力测试最差 0.02765662 nm；每次输入权重设置为中心芯臂A等贡献，不是固定实测源谱 |
| 已有实际工程模式 | 200nm离轴、400nm中心、600nm中心及离轴的原前端复场；另在299/499nm各计算中心/离轴冻结源+理想PEC参考，非全源全波长，完整值见报告 |
| 已有GH5样品模式复用 | 400/600nm各25源位×2偏振先前已完成并复用，五芯最宽分别约0.012062/0.027153nm；400nm中心PEC参考留出检查缺失，不影响样品线型但不能视作参考验证 |
| 0.06nm双线 | 599.94与600.00nm分别计算固定名义Jones和中继后非相干相加；五芯峰谷/较小峰最大 0.051808；受控输入，非实测源谱 |
| OPD长度 | 600nm、5.5mrad控制，实际截取±4/6/8mm五芯最宽约0.054328/0.036241/0.027203nm；有限扫描chirp-z与零填充FFT线宽差最大约3.31×10⁻⁵nm |
| 新网格 | 同一固定受控P0场512与1024在200nm最大复交叉差/臂A 3.13×10⁻⁴，400/600nm小于2.3×10⁻⁷；仅对该控制输入 |

实际前端四个已存模式的P0横向E²角谱中，200nm离轴模式在q≤0.006内的99.9%半径约0.00556。该指标只刻画这些模式、不是纤芯端角谱或全源概率；大角控制在两个方向做了离散检查。半径13mm的数值瞳使接近边缘角的耦合明显降低，600nm、5.5mrad控制中心芯臂A约6.1×10⁻¹¹（以该偏振P0 1 W归一的数值功率），不可由高可见度推断有足够信噪比。

## 未关闭问题

1. 全带密集测试是一个固定高斯角谱；实际有限源、偏振、空间剪切和鬼像的所有组合及节点间连续波长未形成严格最坏情况证明。高角方向和来源锚点不改变这一边界。
2. 16mm鬼像P0窗边仍约3.4%鬼像通量，8/16mm两个窗口比较不能约束窗外尾场；一级鬼像及RF上表面反馈未完整进入本次密集线型。真实分束器、镜膜与校正片体吸收、背反及纤芯包层/导模、机械遮挡和光纤传输均需独立器件数据和验证。
3. 原历史OAP复场与源GH积分未收敛；不得将本阶段局部数值一致性当作这些上游项目通过。未有实际源功率、探测器QE/噪声标定，不能给绝对SNR或硬件性能保证。五芯几何条件串扰只在特定400nm模式下控制，非全带相干串扰。
4. 未完成真实样品连续谱、完整源模式/偏振及13路径整带计算；这些属于阶段二；目前按用户要求暂停，本次补图没有恢复或远程执行。

## 数据、图和复现

- 逐节点/五芯结果及哈希：`work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_fullband_summary_01/report.json` 与 `per_channel.csv`；每个 `goal1_line_*` 含 `data.npz` 的五路200001点干涉图、调制度、谱和两臂慢节点。精确输入波长及报告哈希由汇总报告逐项列出。
- 全带图 `work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_fullband_summary_01/resolution_visibility.png`；有限模式角谱 `work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_p0_angular_plot_01/angular_distributions.png`；光路示意 `work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_layout_figure_01/layout_overview.png`；P0/纤端图 `work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_beam_planes_01/beam_planes.png`；干涉图与双线示例 `work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_examples_figure_01/line_examples.png`。
- 大角、真实场、双线、OPD与数值对照均在 `work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_*`，具体目录及逐文件索引见 `wiki/05_CodeNotes/Analysis_Code_Function_Index.md`；主程序 `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_fullband_controller_v1.py`，复现/环境/输入/参数见同目录 `REPRODUCE.md`；任务状态 `wiki/01_Projects/Michelson_5ROI_20261124/TASK_STATE.md`。


## 图一：统一坐标的 Optiland 全光路结构

![Optiland 全光路连续三维结构图](../../work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_optical_continuous_3d_04/continuous_optical_path_3d.png)

橙、蓝分别表示固定镜／补偿片臂和扫描镜臂，绿线表示从 P1 到球面镜、40 mm 折转镜、固定校正板及五芯接收面的共同光路。主图以统一 P1 三维坐标显示完整中心光线；右上是同一坐标下两臂局部放大，左下是保存的五个 200 µm 纤芯位置叠加标注。P1 是虚拟参考面，光线去回程的真实空间错位以三维坐标显示。P0 和 P1 在 FTS 坐标为 (0, 0, −100) 和 (−100, 0, 0.957541) mm；P1 的坐标基为 FTS 的 (+Z, +Y, −X)。编号含义见图内图例。

绘图使用 Optiland 安装包 0.6.2 的实际顺序实体面和 `RealRays`：两臂各自从 P0 追迹到 P1 后继续逐面追迹同一组中继表面；表面网格从各实体面 sag 和局部到全局变换取得，再由 Matplotlib 渲染于同一三维坐标。这是 Optiland 实际追迹和表面网格的统一渲染，并非 Optiland 原生 viewer 的截图；纤芯圆、编号和文字是额外标注。该图仅为 400 nm 名义中心光线，线宽不代表束径，不能证明遮挡净空、相干波前或光纤导模性能。Optiland 安装包版本是 0.6.2，模块自报 `__version__` 为 0.6.1。

两臂 P1 位置差 1.22×10⁻¹³ mm；接续追迹相对独立中继中心光线最大差 1.17×10⁻¹² mm，中继与保存阶段一几何的最大交点差 6.86×10⁻¹³ mm。输入、脚本、表面交点、连续链及文件哈希见 `work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_optical_continuous_3d_04/report.json`，同目录另有 PDF 和 SVG。先前独立的原生 viewer 视图保留于 `work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_optiland_native_final_04/` 供核对。

## 图二：五路单线和双线 FFT 恢复谱

![五路恢复谱](../../work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_review_spectra_interferograms_03/five_channel_spectra.png)

四行依次为 200、400、600 nm 单线及 599.94/600.00 nm 双线，五列分别为 ROI 0–4；各行 λref 依次为 200、400、600、600 nm。每条曲线按该通道展示波段内的最大值独立归一，不能据此比较绝对功率。虚线为输入波长；FWHM 来自已保存的有限扫描恢复谱。图中双线 `valley` 定义为两主峰之间的最低谷除以较小主峰，峰间还有旁瓣，不是中点值。双线的两条输入分别经过固定光学系统后以等输入功率非相干相加，名义方向余弦为 (0.0055, 0.0002)；三条单线使用 (0.0025, 0.0002)，两组入射角不同。这里是受控谱线响应，不是真实样品连续谱。

## 图三：五路实际保存扫描的干涉图

![全 OPD 扫描](../../work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_review_spectra_interferograms_03/five_channel_interferograms_full.png)

![零光程差附近的逐点条纹](../../work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_review_spectra_interferograms_03/five_channel_interferograms_zpd.png)

行列与图二对应；AC 是保存的干涉信号去除逐扫描位置的两臂 DC 后的结果，各通道按自身完整扫描最大 |AC| 归一。双线 AC 与 DC 分别取两条独立传播线的等权和，其 DC+AC 与保存的双线总信号相差不超过全局峰值的 1.14×10⁻⁷（保存数组精度所致）。完整 ±8 mm 图将扫描分为 400 个显示分箱，给出各箱实际采样的最小/最大值；ZPD 图逐点显示 ±2 µm，OPD 步长 80 nm。显示分箱不参与 FFT，FFT 来自原始 200001 点；补零用于插值而非证明分辨率。双线拍频为保存的两线信号，未使用公式替代。

光谱与干涉图的源 `data.npz`/`report.json` 路径和 SHA-256、图用 `display_data.npz` 哈希及归一规则见 `work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_review_spectra_interferograms_03/report.json`；图用数据 SHA-256 为 `10b493e320e26ea49accca295f3991a4e40b7d281fa37df059166473d730d25a`。矢量谱图 SVG 和干涉图 PDF 与 PNG 同目录。新增绘图代码、环境及命令见 `work/02_analysis_code/michelson_5roi_20261124_v1/REPRODUCE.md`。
