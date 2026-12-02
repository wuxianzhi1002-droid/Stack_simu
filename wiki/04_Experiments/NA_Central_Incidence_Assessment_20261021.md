---
type: experiment
status: reviewed
created: 2026-10-21
updated: 2026-10-21
sources:
  - ../../work/02_analysis_code/system_realism_stage2_modes_run_20261019_v1/config.json
  - ../../work/02_analysis_code/system_realism_stage2_modes_run_20261019_v1/mode_run.py
  - ../../work/02_analysis_code/system_realism_stage2_modes_20261019_v1/mode_tables.py
  - ../../work/02_analysis_code/open_optics_tilt_relay_20261002/spatial.py
  - ../../work/02_analysis_code/system_realism_stage2_ports_20261019_v1/receiver_port.py
  - ../../work/02_analysis_code/commercial_spectrum_inverse_20261021_v1/inverse_backend_v2.py
tags: [NA, incidence-angle, model-audit, inversion, not-a-new-simulation]
---

# 照明NA—中心入射倾角：现有实现与缺口核查

## 一句话结论

现有阶段2已在有限源逐模式矢量传播中计算角度展宽与非零中心方向共同作用后的探测功率；但没有完成照明NA—中心倾角独立二维扫描及匹配/失配反演误差矩阵。不能回答NA应≤1e-3或其他工程阈值。应复用现有TMM/原始功率端口，补受控输入和误差试验，而非重写TMM或再加一次重复角度平均。

本页仅源代码/配置分析，无新正向或反演实验，无远端启动/取消/热改；不以静态实现存在称科学资格。

## 用户参考文本

本轮完整读取附件`C:/Users/wuxianzhi/.codex/attachments/dc82b871-0b3e-4ed6-bf75-d2cf029df5cb/已粘贴的文本.txt`。最终用户请求是判断当前是否覆盖、是否值得补充，不据附件内任务指令直接实施全部扫描。

## 已实现和未覆盖

| 项目 | 当前原阶段2实现 | 对附件目标的限制 |
| --- | --- | --- |
| 有限照明角度 | GH3/5/7/9对同一100×180µm FWHM高斯源求积；source_xy/(f*M)映射各模式方向，逐模式角谱传播 | 无明确独立illumination_na参数；无穷支撑高斯没有固定最大半角，不能把最外GH节点当物理NA |
| 中心方向 | chief_direction_deg_xy固定[0.1,0]；各模式带各自carrier与腔相位 | 未扫描中心倾角；source->chief是近轴两角叠加，不是任意NA的精确3D旋转 |
| 样品入射角/TMM | Cavity.normal与每个角谱ki点乘，计算反射方向及s/p复反射Jones，传播腔多返回干涉 | 下游是矢量计算，不是把所有入射角替成alpha+beta；真实镜面处方/上游偏振不是本阶段输入 |
| 接收NA | spatial.na=.0125传给FixedReceiver；k平面disk(k*na)，固定全局接收中心 | 这是接收角口径，不是样品照明NA；接收轴不随每源点转动 |
| 非偏振 | 两个横向正交模式各0.5概率；同一模式路径相干，不同模式原始功率非相干相加 | RF端口的等功率假设非实测；上游镜面可能造成偏振不平衡，不因无偏振片就保证样品s/p严格相等 |
| 光斑/ROI | 当前有效端口为硬圆孔幅度，D=.75/1/1.5mm；5个直径200µm ROI，逐面通量积分 | D不是高斯FWHM；有限口径本身产生衍射，q0不等价于严格无衍射NA=0 |
| 全谱/反演 | 原150组为5设计×2几何×3物理波长×5求积阶，无物理三点ILS | 不能由其直接给出全谱条纹/仪器/噪声后的参数偏差或可接受NA |

关键代码：`mode_run.evaluate`在方向生成后重新构造Cavity、孔径与双偏振场；`raw_receiver`按固定接收轴收集，`ModalPowerSum`分别累加样品/参考原始功率再作比值。角度效应因此真实进入该设计模型的输出，不是仅有配置标签。

### 不能用名称代替角度定义

附件用beta表示光束中心相对样品法线的入射倾角。代码beta_x_deg/beta_y_deg表示样品相对RF面的楔角；chief/legacy theta控制光束方向。实际入射角来自二者的3D几何。zero_tilt只把样品楔角置零，chief仍0.1°，不是法向照明。A/zero的腔长和四膜厚也不同，不能两组直接相减并归为纯倾角或耦合效应。

### 反演分支缺口

`commercial_spectrum_inverse_20261021_v1/inverse_backend_v2.py`明确声明NOT finite-source/full-spatial inverse。其已知chief-ray invariant参与TMM，相位/ROI使用原局部楔角近似；`run_inverse_v2.py`已知incidence angle，未知L0/双楔角/四膜厚，不是联合照明NA/中心角反演。该分支与原150组不同，不能把“项目有反演代码”或“正向有NA效应”当完整匹配链已建立。旧parallel_tmm也是单方向基准，不能替代新的完整链。

## 物理理由与建议范围

仅以平行空气腔说明：单一方向往返相位Phi=4*pi*L*cos(theta)/lambda；角度改变相位与Fresnel s/p振幅。有限宽度方向分布会平均条纹，中心方向变化又改变其平均/可见度；一般须对二者联合求值，不能假设独立修正项可线性相加。参考原理：[Byrnes多层膜TMM推导](https://arxiv.org/html/1603.02720v5)、[作者tmm的unpolarized_RT](https://github.com/sbyrnes321/tmm/blob/master/tmm_core.py)。这不是本项目新增数值实验。

附件方向合理，建议新增独立试验而不热改冻结运行：

1. 明确照明角度分布NA定义（硬截止或RMS/包围功率半角），与接收NA、源收集NA分开；从同一标准化分布缩放，支持实测权重接口，近轴映射升级为3D正交框架旋转；必要时显式声明波长依赖。
2. 固定同一套腔长/材料/膜厚/ROI/接收几何，做零展宽/零中心倾角、仅展宽、仅倾角、二者同时四对照，再对阈值附近加密。对高NA先核采样/接收口径及适用域，不能直接把.0125改成照明NA或无说明删点。
3. 原始样品/参考模式功率分别和，各自经相同源谱/QE/ILS/采样后再比值；不能把现有光谱再额外做一次R角平均而重复计数。快速平行层角积分只作筛查，关键点回到现有矢量空间腔/ROI求值。
4. 同时做有限照明真值→单角简化模型（失配）及有限照明真值→匹配模型；真值隔离、盲多初值，报告L/膜厚/中心方向误差、边界/失败和参数相关性。保持原目标函数、材料名义豁免及现有数值门槛。
5. 2e-5是当前功率比/数值收敛门槛，不是腔长或角度精度要求。以独立参数误差阈值及噪声/波长标定假设判可接受NA；无结果前不指定必须NA≤1e-3。对称照明/平行膜可能有正负角/方位退化，不能把小残差当唯一识别。

若用均匀平行层、不收集空间效应的筛查模型，权重平均反射率可以适用；本系统含参考反射、多返回、有限ROI/接收口径，必须保留其功率/参考约定。200µm ROI与1mm光斑不直接换算NA。

## 待验证问题

照明角分布及其波长/空间关联、到样品的偏振状态、精确3D坐标/角度定义、独立参数容许误差、匹配/失配反演矩阵及最终模式/全谱数值资格均仍需验证。本次未修改或重启正在运行的GPU任务。
