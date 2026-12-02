"""Write the stage-1 evidence report after the validated-node summary exists."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';summary=R/'goal1_fullband_summary_01/report.json';d=json.loads(summary.read_text(encoding='utf8'));out=ROOT/'wiki/04_Experiments/Michelson_FTS_Stage1_20261125.md'
if out.exists():raise FileExistsError(out)
angles=d['angle_0055_controls'];ys=d['orthogonal_angle_0055_controls'];mixtures=d['two_angle_incoherent_stress']['rows'];pairs=d['physical_two_line_600']['rows'];pec=d['actual_frontend_pec_independent_modes'];w=d['worst'];mx=max(x['fwhm_nm'] for a in angles for x in a['channels']);my=max(x['fwhm_nm'] for a in ys for x in a['rows']);mm=max(x['fwhm_nm'] for a in mixtures for x in a['channels']);pv=max(x['valley_over_smaller_peak'] for x in pairs);hold=d['max_holdout_fwhm_abs_error_nm'];viserr=d['max_holdout_visibility_abs_error'];source='work/04_results_and_datasets/michelson_5roi_20261124_v1'
text=f"""# 五路共用迈克耳孙 FTS：阶段一单色线型控制（2026-11-25）

## 结论与验证范围

固定工程布局、固定P0高斯控制输入，在200–600 nm 的 **{d['nodes']} 个实际单色波长节点**（最大邻点间距 {d['max_neighbor_step_nm']:.3f} nm）计算五路，最大 FWHM 为 **{w['fwhm_nm']:.8f} nm**（{w['wavelength_nm']:.3f} nm、ROI {w['channel']}）；全部节点和五芯严格小于0.06 nm：{d['every_controlled_line_less_0p06']}。每节点独立慢扫描留出门均通过：{d['all_nodes_slow_gate_pass']}。这是一组受控光束的离散波长数值结果，**不是对所有实际源角谱、节点之间每一波长或真实硬件的严格全带资格证明**。五个大角波长与实际前端有限模式是独立补充，并非覆盖全部入射场。当前可评为新增数值模块局部 L2；冻结上游及整体硬件科学有效性不升至 L3。

阶段二的全源样品批次已暂停，待设计线程独立审核阶段一后另行启动；本阶段没有连接远程设备或提交GPU计算。旧 OAP 复场/窗口、GH5 源积分仍继承未收敛事实，没有重跑或改变门槛。

## 固定模型与扫描

- 冻结 EQ-99X 工程场及RF样品基线的身份与限制见 `wiki/04_Experiments/OAP_Corrected_Fullband_Inverse_20261021.md`。本阶段的密集谱线使用固定P0受控高斯场：强度空间标准差0.75 mm，方向余弦 (0.0025, 0.0002)，每个偏振在P0按1 W归一、以0.5权重加功率；该1 W仅是归一，不是实测光源功率。
- FTS使用已有 Optiland 0.6.2 的共同实体 45°、3 mm名义C79-80平板分束器、两顺序臂和3 mm补偿板、固定镜及近法向扫描镜；两臂逐面局部s/p复Jones与固定输出面相位由 `work/02_analysis_code/michelson_5roi_20261124_v1/vector_fts_transfer_multi_v2.py` 计算。裸玻璃、n=0.7+7i铝镜代理、无体吸收或实测镀膜数据均为工程假设，不可解释为商品器件实测效率。
- P1后为 R=−4000 mm、标称100 mm口径、0.5°球面反射镜、40 mm折转镜和折后固定 C79-80 平行校正板（厚5.981939 mm、法线倾角19.257822°），纤端固定阵列400 nm标定一次，五芯直径200 µm。数值波传播采用球面镜切平面衍射和**半径13 mm有效主镜瞳**，折镜波场遮挡和纤芯导模接收未完整建模；图形是组件中心示意而非精确净空图。
- OPD取−8至+8 mm，步长80 nm，共200001点；近轴动镜位移为±4 mm、步长40 nm。对相同P1固定点使用角谱相位 `2 k δ cosθ`，而非把不同交点光线的 `2δ/cosθ` 几何路程当干涉相位。`{source}/scan_phase_audit_01/audit.json` 保存独立平面波相位与横向剪切核对。
- 80 nm OPD采样的奈奎斯特最短波长为160 nm；此处只对200–600 nm单色输入运行，实际硬件带外光、采样计量误差、镜位抖动和相位标定尚需另行验证。使用矩形OPD窗；FFT八倍补零仅用于谱峰插值。

## 数值证据

| 检查 | 结果及限制 |
|---|---|
| 主受控输入逐点五路 | {d['nodes']}波长×5芯，最差 {w['fwhm_nm']:.8f} nm；最小扫描调制度 {d['minimum_visibility']['min_visibility']:.6f}，输入仅q≈2.5 mrad |
| 预留波长 | 同一控制输入下，对独立留出波长以其余节点插值，FWHM最大绝对偏差 {hold:.6g} nm、最小调制度偏差 {viserr:.6g}；不构成数学上的连续带上界 |
| 大角单色 | qx=5.5 mrad在200/299/400/499/600 nm五路最差 {mx:.8f} nm；正交qy=5.5 mrad在200/400/600 nm最差 {my:.8f} nm；角谱是窄高斯，不覆盖任意相位和角混合 |
| 角混合压力测试 | 2.5和5.5 mrad独立光束非相干相加，200/400/600nm压力测试最差 {mm:.8f} nm；每次输入权重设置为中心芯臂A等贡献，不是固定实测源谱 |
| 已有实际工程模式 | 200nm离轴、400nm中心、600nm中心及离轴的原前端复场；另在299/499nm各计算中心/离轴冻结源+理想PEC参考，非全源全波长，完整值见报告 |
| 已有GH5样品模式复用 | 400/600nm各25源位×2偏振先前已完成并复用，五芯最宽分别约0.012062/0.027153nm；400nm中心PEC参考留出检查缺失，不影响样品线型但不能视作参考验证 |
| 0.06nm双线 | 599.94与600.00nm分别计算固定名义Jones和中继后非相干相加；五芯峰谷/较小峰最大 {pv:.6f}；受控输入，非实测源谱 |
| OPD长度 | 600nm、5.5mrad控制，实际截取±4/6/8mm五芯最宽约0.054328/0.036241/0.027203nm；有限扫描chirp-z与零填充FFT线宽差最大约3.31×10⁻⁵nm |
| 新网格 | 同一固定受控P0场512与1024在200nm最大复交叉差/臂A 3.13×10⁻⁴，400/600nm小于2.3×10⁻⁷；仅对该控制输入 |

实际前端四个已存模式的P0横向E²角谱中，200nm离轴模式在q≤0.006内的99.9%半径约0.00556。该指标只刻画这些模式、不是纤芯端角谱或全源概率；大角控制在两个方向做了离散检查。半径13mm的数值瞳使接近边缘角的耦合明显降低，600nm、5.5mrad控制中心芯臂A约6.1×10⁻¹¹（以该偏振P0 1 W归一的数值功率），不可由高可见度推断有足够信噪比。

## 未关闭问题

1. 全带密集测试是一个固定高斯角谱；实际有限源、偏振、空间剪切和鬼像的所有组合及节点间连续波长未形成严格最坏情况证明。高角方向和来源锚点不改变这一边界。
2. 16mm鬼像P0窗边仍约3.4%鬼像通量，8/16mm两个窗口比较不能约束窗外尾场；一级鬼像及RF上表面反馈未完整进入本次密集线型。真实分束器、镜膜与校正片体吸收、背反及纤芯包层/导模、机械遮挡和光纤传输均需独立器件数据和验证。
3. 原历史OAP复场与源GH积分未收敛；不得将本阶段局部数值一致性当作这些上游项目通过。未有实际源功率、探测器QE/噪声标定，不能给绝对SNR或硬件性能保证。五芯几何条件串扰只在特定400nm模式下控制，非全带相干串扰。
4. 未完成真实样品连续谱、完整源模式/偏振及13路径整带计算；这些属于明确等待审核后的阶段二，不在本阶段自动恢复或远程执行。

## 数据、图和复现

- 逐节点/五芯结果及哈希：`{source}/goal1_fullband_summary_01/report.json` 与 `per_channel.csv`；每个 `goal1_line_*` 含 `data.npz` 的五路200001点干涉图、调制度、谱和两臂慢节点。精确输入波长及报告哈希由汇总报告逐项列出。
- 全带图 `{source}/goal1_fullband_summary_01/resolution_visibility.png`；有限模式角谱 `{source}/goal1_p0_angular_plot_01/angular_distributions.png`；光路示意 `{source}/goal1_layout_figure_01/layout_overview.png`；P0/纤端图 `{source}/goal1_beam_planes_01/beam_planes.png`；干涉图与双线示例 `{source}/goal1_examples_figure_01/line_examples.png`。
- 大角、真实场、双线、OPD与数值对照均在 `{source}/goal1_*`，具体目录及逐文件索引见 `wiki/05_CodeNotes/Analysis_Code_Function_Index.md`；主程序 `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_fullband_controller_v1.py`，复现/环境/输入/参数见同目录 `REPRODUCE.md`；任务状态 `wiki/01_Projects/Michelson_5ROI_20261124/TASK_STATE.md`。
"""
out.write_text(text,encoding='utf8');print(out)
