# 本轮参考结构审查结论（2026-11-17）

**五纤谱带的有限几何布局已跑通；当前冻结版本未达到全带≤0.04nm的参考线宽要求。** 原因不是仅凭粗采样猜测：对591.891889820279nm红端做了独立芯面/出射角加密，达到连续两轮收敛后仍超标。此结果限定于当前原生主光路+理想入口/参考相机，不代表真实校正相机或整个MAROON-X架构的上限。

## 当前结果

| 项目 | 实际证据与判断 |
|---|---|
| 五纤与带宽 | 5根独立200um圆芯、OD400um、NA.22，200–600nm；本轮不切分 |
| 原生全级次核 | 83不同echelle级次；蓝54/红31个arm-order，每级17点，1445条件；1106新/339精确复用。另11个已审波长参与包络，共1456条件 |
| 有限谱迹净空 | 蓝同级4.340867px/邻级2.890117px；红同级2.626383px；未发现小于10px的其余分类距离（截断搜索，只可写≥10）。2px硬门槛有限通过，10px软目标未达 |
| CCD与功率 | 1445条件全部有效科学光线及零权边界控制点到达固定CCD；每纤全源输入归一1，入口接受.4、拒绝.6保留；以已接受光线为分母的条件CCD接收1.0。均不是包含镀膜/衍射效率/吸收/QE的光学效率 |
| 单源点F数 | 全17点最差蓝2.105506、红2.063929；红联合256×768加密2.063649，均≥2。全场通光口径与单源点瞳分开统计 |
| 红端局部加密 | 芯面32→64→128→256；角48→96→192→384→768→1536，分别独立变化，另联合128×192与256×768。总共10个新增native条件；旧32/48直接引用。最高联合2,954,245源记录 |
| 局部数值收敛 | 芯面最后两轮线宽变化最大1.4499%/.8194%，质心.05066/.01108px；角最后两轮.2293%/.2018%，质心.00892/.00617px。每对同波长纤间净空变化均≤.2px。满足本红端局部连续两轮阈值 |
| 参考线宽 | 联合256×768五纤均单半高连通区：.050147/.050748/.051546/.052370/.053011nm，均高于.04nm。因此本冻结参考候选的全带≤.04nm目标不成立 |
| 验证边界 | C1b为有限全17/源32角48的几何L2；C2为一个红端波长的源角局部L2。没有全带高采样净空/线宽收敛、真实波动PSF、真实镜片处方或仪器L3资格化 |

## 接下来需要改什么

在此冻结版本继续加密采样不能把已收敛的红端线宽降到.04nm。下一设计版本应针对单色光束的成像质量与像差分配，联合入口/主镜返回中间像/瞳中继/相机，保留全芯、NA和通量分母，并重新审查净空与线宽。真实相机/校正元件是后续设计范围，当前不擅自改变处方或优化出另一个候选。

当前二维图是离散native光线包络及阅读引导线，不能称连续灰度CCD/盲提取lambda-power。当前没有完成或宣称分辨率合格仪器；不将本版作为全带.04nm达标系统归档，也不因换计算求解器而提高资格。

## 文件与复现

所有路径相对于项目根：
- work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C1b_full17_spectral_layout_v1.png（及SVG）：1456条件谱迹布局，已目视核验。
- work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C2_red_reference_width_convergence_v1.png（及SVG）：局部采样与参考线宽图。
- work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C2_local_widths_and_convergence_v1.csv：11条件×5纤的宽度/质心/功率/单点瞳/同波长净空。
- work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C1b_final_closure_v1.json、C2c_red_local_sampling_review_v1.json：权威机器可读证据。
- work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C2_REFERENCE_PROFILE_METHOD_v1.md：线型/像元/标定定义，多半高区处理，适用范围。
- 实际native代码：review/run_b2_c2a_v2.py、run_b3b_c2a_v2.py、run_C2a_red_native_v2.py、run_C2b_red_native_v1.py、run_C2c_red_native_v1.py；实际父分析：review/analyze_C2_native_reference_v1.py、audit_C2a/b/c_red_sampling_v1.py、independent_pixel_bin_profile_v1.py；执行命令/环境/失败和勘误见review/REPRODUCE.md，原生raw在executor/c1b_full17、c2a、c2b、c2c，父mapped/profile在review/c2a_post、c2b_post、c2c_post。

## 来源和失败说明

Python3.12.4/NumPy1.26.4/SciPy1.13.1/Optiland0.6.2。C2c执行线程最终回复误写Optiland0.6.1，已用实际B3产物内optiland_version和同环境importlib.metadata核实均0.6.2，以实际记录为准。

保留C1b JSON写/读瞬态锁错误、旧UV缺嵌入来源字段兼容错误、C2a manifest相对grant路径错误（原wrapper exit1），后者由父metadata-only补清单，native未重跑；C2b/c wrapper实际exit0。执行线程v1准备未通过，不作为运行版本。光学原生方程审计由生产者与父共享同一个解析checker，已披露；父独立读取原始数据和标量CCD方程，未冒称两套独立物理求解器。像元密度与CDF积分两种实现独立核对；多边形距离采用同一受控内核。
