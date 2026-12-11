# 高通量外置五路 FTS 柯勒照明与共轭迈克尔逊光路设计验证报告

> **版本更新提示（2026-12-08）**：本报告对应冻结的 `_v1` 历史基线（保留原貌不改动）。独立三维曲面与光束审计已证实 `_v1` 存在 `OAP2` 有效口径越过晶圆空气侧边界（$Z_{\max}=+7.486\ \mathrm{mm}$，外径 $+9.964\ \mathrm{mm}$）、`M_illum` 追迹与净空表半径口径不一致及 `OAP5` 至 `Detector` 光束与 `OAP4` 至 `BS2` 光束空间交叉（垂直距 $7.763\ \mathrm{mm}$）等问题；相关几何修复、四类三维凸包碰撞审计及口径修订详见新版报告 [高通量外置FTS光路设计验证报告_v2.md](高通量外置FTS光路设计验证报告_v2.md)（对应隔离目录 `external_fts_high_throughput_optiland_20261208_v2`）。

## 核心结论速览

- **不换光源即可将单芯直流接收功率从 $0.415\ \mathrm{nW}$ 提升至 $1.54\text{–}4.52\ \mu\mathrm{W}$** / 提升 $3{,}700\text{–}10{,}892\times$：保持 EQ-99X 原光源及 $8.768\ \mathrm{W/(mm^2\cdot sr)}$ 带内积分辐亮度不变，用全反射 $45^\circ$ 离轴抛物面镜（OAP）柯勒照明替代“长焦扩束 + Ø1 mm 圆孔硬切”，并使返回光束从 BS1 面向样品的空气侧涂膜反射后再经 `1:1` U 型共轭 OAP4–OAP5 中继，在未镀膜裸石英对照下即获 $435.2\times$ 增益（$0.181\ \mu\mathrm{W}$）；叠加宽带 $50{:}50$ 镀膜后，在 $\mathrm{NA}_{\mathrm{sample}}=0.0125$ 下，保守金属膜单端口达 **$1.537\ \mu\mathrm{W}$**，双端口平衡接收达 **$3.074\ \mu\mathrm{W}$**；低损耗介电/混合膜单端口达 **$3.745\ \mu\mathrm{W}$**，$\mathrm{NA}=0.015$ 时达 **$4.524\ \mu\mathrm{W}$**。
- **Optiland 三维追迹证实无空间碰撞、亚微米像质与五芯严格零串扰**：全系统 16 个光学元件与光阑全部位于晶圆空气侧（最大 $Z = -15.11\ \mathrm{mm} \le -3.0\ \mathrm{mm}$），最小元件边缘净空为 **$+10.7\ \mathrm{mm}$**。OAP4 与 OAP5 采用 U 型共侧消慧差配置（$400\ \mathrm{nm}$ 最大点列半径 $0.0386\ \mu\mathrm{m}$，较 Z 型反侧配置 $1.825\ \mu\mathrm{m}$ 降低 $47\times$）；$200\text{–}600\ \mathrm{nm}$ 全芯几何自接收率达 **$98.70\%\text{–}99.07\%$**，$5\times 5$ 相邻纤芯几何串扰严格为 **$0.000$**。
- **全波段色散补偿平衡与 $200\ \mathrm{nm}$ 大光程差高可见度得到验证**：返回光束在 BS1 空气面反射使五芯色散横向偏移压缩至 $0.054\ \mu\mathrm{m}$（若 RF 窗带 $0.5^\circ$ 楔角则增至 $1.66\ \mu\mathrm{m}$）；BS2 前表面镀膜与 Arm A 同厚度 C79-80 补偿板匹配使两臂在 $\mathrm{OPD}=0$ 处 $200\text{–}600\ \mathrm{nm}$ 平均光程差残余严格为 $0.000\ \mathrm{nm}$，在 $\mathrm{OPD}=+8\ \mathrm{mm}$、$200\ \mathrm{nm}$、全 Ø200 µm 芯积分下最低条纹可见度仍保持 **$0.9907$**。
- **第二阶段含噪仿真推荐工作点确定为 $3.0\text{–}3.7\ \mu\mathrm{W}$ 区间与 $20\ \mathrm{s}$ 连续扫描**：按第一阶段精确伴随 DFT 模型衔接计算，在新工作点（$T_{\mathrm{eff}}=7{,}400\text{–}9{,}015\times$、$R_f=1\ \mathrm{M}\Omega$、24-bit ADC、连续扫描 $20\ \mathrm{s}$）下，参考谱中位信噪比从旧基准 $0.03$ 跃升至 **$30.1\text{–}33.8$**，等权最小二乘腔长 $1\sigma_L$ 降至 **$0.0457\text{–}0.0519\ \mathrm{nm}$**，加权 Fisher 下界进一步降至 **$0.0105\text{–}0.0119\ \mathrm{nm}$**，在 $2\ \mathrm{s}$ 快扫下加权 $1\sigma_L$ 亦可保持 **$0.0337\text{–}0.0383\ \mathrm{nm}$**。

## 术语与符号对照

| 缩写或符号 | 定义 |
| --- | --- |
| $\mathrm{OAP45}$ | $45^\circ$ 离轴抛物面反射镜；母焦距 $f_p = \mathrm{EFL}\,(1+\cos 45^\circ)/2$，偏轴中心 $x_{\mathrm{patch}}=\mathrm{EFL}\,\sin 45^\circ$ |
| $\mathrm{FS}$ / $\mathrm{AS}$ | 柯勒照明视场光阑（$D_{\mathrm{FS}}=4.0\ \mathrm{mm}$，经 $4{:}1$ 缩束形成 Ø1.00 mm 样品光斑）与孔径光阑（控制 $\mathrm{NA}_{\mathrm{sample}}$） |
| U 型 / Z 型 OAP 对 | 等焦距 OAP 对的两个聚焦焦点位于准直轴同侧（U 型，消除偏轴慧差）或异侧（Z 型，慧差叠加） |
| $P_{\mathrm{dc}}$ / $T_{\mathrm{eff}}$ | 探测器单芯直流接收光功率（$\mu\mathrm{W}$）及相对旧冻结模型 $0.41538\ \mathrm{nW}$ 的等效光通量倍率 |
| `Metal_5050` / `Diel_5050` | 保守宽带紫外金属 $50{:}50$ 分束膜（$R=T=0.38$）与低损耗宽带介电/混合膜（$R=T=0.47$）；另设裸石英对照 `Uncoated_Control` |
| OLS / Fisher $1\sigma_L$ | 第一阶段精确伴随 DFT 等权最小二乘三明治腔长标准差与对角加权 Fisher 下界 |

## 1. 高通量光路处方与三维物理布局

### 1.1 Optiland 数值陷阱规避与全系统光路选型

在 Optiland `0.6.1` 本地核验中，发现内置 `StandardGeometry.distance()` 对局部传播方向角满足 $\lvert N\rvert \le 10^{-2}$ 的光线会误判二次方程根。当传统 $90^\circ$ 离轴抛物面镜从焦点向准直端追迹时，中心主光线满足 $N_{\mathrm{loc}}=0$，产生反向虚交点。改用工程上同属商用标准规格的 **$45^\circ$ 离轴抛物面镜** / OAP45） 后，焦点锥内所有光线局部方向余弦均满足 $N_{\mathrm{loc}} > 0.5$，在 $\mathrm{NA}=0.15$ 双向追迹测试中方向误差为 $9.49\times 10^{-16}$、焦斑误差为 $2.04\times 10^{-14}\ \mathrm{mm}$，且偏轴像差更低。

为彻底消除“扩束后被 Ø1 mm 硬光阑截掉 $99.3\%$ 通量”与“两级裸熔石英反射损耗 $217\times$”两大瓶颈，设计由两段严格共轭、全空气侧布置（所有元件位于晶圆正面 $Z \le -15.11\ \mathrm{mm}$ 半空间）的三维光路构成：

| 链路部分 | 光学元件与顺序 | 关键参数（商用标准规格） | 工程功能与消像差设计 |
| --- | --- | --- | --- |
| 柯勒照明链 | `EQ99X` → `OAP1` → `FS` → `OAP2` → `M_illum` → `AS` → `OAP3` | $\mathrm{EFL}_1=25.4\ \mathrm{mm}$、$\mathrm{EFL}_2=406.4\ \mathrm{mm}$、$\mathrm{EFL}_3=101.6\ \mathrm{mm}$；$D_{\mathrm{FS}}=4.0\ \mathrm{mm}$、$D_{\mathrm{AS}}=2.03\text{–}3.05\ \mathrm{mm}$ | 16 倍放大 EQ-99X 光源至 `AS` 再由 `OAP3` 远心投射 4:1 缩束像至样品腔，消除硬截光浪费 |
| 取光与样品窗口 | `BS1`（$3\ \mathrm{mm}$ @ $45^\circ$）→ `RF`（$3\ \mathrm{mm}$ 平行 C79-80） | 照明透射后经 `RF` 聚焦于腔面 $Z=0$；回程由 `BS1` 面向样品的表面反射 | `BS1` $50{:}50$ 镀膜设于面向样品的空气表面，使返回五路成像光束不穿过斜玻璃板 |
| 外置迈克尔逊与五芯中继 | `OAP4` → `BS2`（$3\ \mathrm{mm}$）+ `Comp`（$3\ \mathrm{mm}$）+ 动/定镜 → `OAP5` → 五芯探测器 | $\mathrm{EFL}_4=\mathrm{EFL}_5=152.4\ \mathrm{mm}$；臂长 $90\ \mathrm{mm}$、`Comp` 距 `BS2` $40\ \mathrm{mm}$；`OAP4–OAP5` 共侧 U 型 | 准直束径 $3.05\text{–}4.57\ \mathrm{mm}$（FTS 内孔径角 $\le 2.3\ \mathrm{mrad}$），Arm A 经 `Comp` 两次与 Arm B 三过 `BS2` 色散完全匹配 |

![三维与俯视物理光路布局](../../../work/04_results_and_datasets/external_fts_high_throughput_optiland_20261204_v1/figures/optical_layout_3d_2d.png)

机械净空审计确认：照明支路主要位于 $Y \le 0$ 与 $Z \in [-351.3, -15.1]\ \mathrm{mm}$，迈克尔逊及五芯探测支路位于 $Y \in [+84.9, +233.3]\ \mathrm{mm}$ 与 $Z = -48.76\ \mathrm{mm}$ 平面，全部 16 个组件两两之间最小边缘净空为 **$+10.7\ \mathrm{mm}$** / 发生于 `EQ99X` 源端与 $\mathrm{EFL}_1=25.4\ \mathrm{mm}$ 的 `OAP1` 之间，`M_illum` 与 `AS` 边缘净空 $+12.6\ \mathrm{mm}$，`BS2` 与 `Comp` 边缘净空 $+14.6\ \mathrm{mm}$）。

## 2. Optiland 三维物理追迹验证

### 2.1 柯勒照明均匀性、远心度与采样收敛

固定随机种子 `20261204` 与准随机分层采样，在 $400\ \mathrm{nm}$、$\mathrm{NA}_{\mathrm{sample}}=0.0125$ 下对比 $\mathrm{NA}_{\mathrm{launch}}=0.095$ 与 $0.20$ 过充满检验，经过视场光阑 `FS` 后的无损功率相对差仅为 **$0.138\%$**；对比 $200{,}000$ 条与 $600{,}000$ 条光线收敛检验，五芯最大单芯功率相对变化降至 **$1.91\%$**。各波长与孔径角扫描的样品腔面照明实测指标如下：

| 设定 $\mathrm{NA}_{\mathrm{sample}}$（`AS` 直径） | 波长（$\mathrm{nm}$） | 单芯无损入射功率（$\mu\mathrm{W}$） | 光展量理论填充比 | 五芯均匀性（$\min/\max$） | 光斑中心色散偏移（$\mu\mathrm{m}$） | 五芯空气主光线倾角（$\mathrm{mrad}$） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| $0.0100$（$2.032\ \mathrm{mm}$） | $200$ / $400$ / $600$ | $61.1$ / $61.8$ / $61.6$ | $0.706$ / $0.714$ / $0.712$ | $0.967$ / $0.933$ / $0.951$ | $+80.3$ / $+3.5$ / $-8.3$ | $\le 0.13$（全带远心） |
| **$0.0125$** / $2.540\ \mathrm{mm}$ | $200$ / $400$ / $600$ | **$81.1$ / $82.0$ / $82.3$** | **$0.600$ / $0.607$ / $0.609$** | **$0.969$ / $0.933$ / $0.937$** | $+82.1$ / $+5.1$ / $-7.4$ | **$0.01\text{–}0.13$** |
| $0.0150$（$3.048\ \mathrm{mm}$） | $200$ / $400$ / $600$ | $98.2$ / $99.0$ / $99.6$ | $0.504$ / $0.509$ / $0.511$ | $0.963$ / $0.929$ / $0.945$ | $+83.8$ / $+6.7$ / $-6.1$ | $\le 0.13$（全带远心） |

照明核验表明：虽然因 `OAP1`（$25.4\ \mathrm{mm}$）与 `OAP2`（$406.4\ \mathrm{mm}$）的 $16\times$ 放大将高斯光源在 `AS` 处形成 $\mathrm{FWHM}=1.60\times 2.88\ \mathrm{mm}$ 的分布，使 $\mathrm{NA}=0.0125$ 处的实测光展量填充比为 $0.607$（若增大放大倍率可进一步逼近 $1.0$），但五芯在 $200\text{–}600\ \mathrm{nm}$ 仍保持超过 $93\%$ 的跨芯均匀性与 $< 0.13\ \mathrm{mrad}$ 的近乎完美远心度。

![样品腔面柯勒光斑与入射角分布](../../../work/04_results_and_datasets/external_fts_high_throughput_optiland_20261204_v1/figures/kohler_sample_irradiance_and_na.png)

### 2.2 五芯共轭成像像质、零串扰与自切趾可见度

从样品腔背面（$Z=0$）经平行 `RF` 窗、`BS1` 反射面、`OAP4`、双臂外置迈克尔逊与 `OAP5` 成像至五芯探测器平面后，核心像质与干涉物理指标如下：

- **U 型 vs Z 型布局消慧差**：在 $400\ \mathrm{nm}$、$\mathrm{NA}=0.0125$ 下，Z 型反侧布局（探测器沿 $+Y$）的五芯 RMS 点列半径达 $1.825\ \mu\mathrm{m}$；改用 **U 型共侧对称布局**，即探测器沿 $+X$ 方向后，五芯 RMS 点列半径全面压缩至 **$0.011\text{–}0.0386\ \mu\mathrm{m}$**，且 Arm A 与 Arm B 横向配准偏差不超过 **$0.009\ \mu\mathrm{m}$**。
- **全波段色差与 $0.5^\circ$ 楔窗消融对照**：由于返回路不再穿过倾斜玻璃 `BS1` 且 `BS2 + Comp` 对称补偿，从 $200\ \mathrm{nm}$ 到 $600\ \mathrm{nm}$ 探测器端的五芯色差中心漂移仅 **$0.054\ \mu\mathrm{m}$**，RMS 点列在 $200\ \mathrm{nm}$ 为 $0.980\ \mu\mathrm{m}$、$600\ \mathrm{nm}$ 为 $0.140\ \mu\mathrm{m}$。若将平行 RF 窗替换为 $0.5^\circ$ 楔形窗，探测器处仅 `200–600 nm` 色散走离即放大约 $30\times$ 至 **$1.66\ \mu\mathrm{m}$**，印证采用 $0^\circ$ 平行 RF 窗在宽带外置架构中仍具明显优势。
- **Ø200 µm 全芯采集率与 $5\times 5$ 串扰矩阵**：每芯在 $20{,}000$ 条全盘全角射线抽样下，跨 $\mathrm{NA}\in\{0.010, 0.0125, 0.015\}$、$\lambda\in\{200, 400, 600\}\ \mathrm{nm}$ 及 $\mathrm{OPD}\in\{0, +8\}\ \mathrm{mm}$ 全工况的最低单芯自接收率达 **$98.70\%\text{–}99.07\%$**，相邻 $250\ \mu\mathrm{m}$ 间距纤芯间的**非对角串扰严格为 $0.000$**。
- **色散平衡与 $200\ \mathrm{nm}$ 大光程差可见度**：在 $\mathrm{OPD}=0$ 处，三波长的两臂残余光程差均值与标准差均严格为 **$0.000\ \mathrm{nm}$**。在 $\mathrm{OPD}=+8\ \mathrm{mm}$ 极端行程端，离轴四芯呈现与解析式 $-\mathrm{OPD}\,\theta^2/2$ 严格吻合的 $-10.86\ \mathrm{nm}$ Jacquinot 余弦尺度偏移（对应仅 $1.36\ \mathrm{ppm}$ 固定尺度因子，可在通道标定中吸收）；而在每芯 Ø200 µm 面积内做全盘相干积分，即使在 $200\ \mathrm{nm}$、$+8\ \mathrm{mm}$ OPD、$\mathrm{NA}=0.015$ 的最苛刻工况下，最低条纹可见度仍保持 **$0.9907$**，$400\ \mathrm{nm}$ 为 $0.9977$，$600\ \mathrm{nm}$ 为 $0.9990$。

![五芯点列图、消慧差对照与可见度](../../../work/04_results_and_datasets/external_fts_high_throughput_optiland_20261204_v1/figures/relay_spots_crosstalk_visibility.png)

## 3. 全链路辐射功率预算与第二阶段含噪工作点衔接

### 3.1 不换光源下的单芯功率对比（7 面 DUV 铝镜 + 镀膜参数化）

按 EQ-99X 带内谱形逐波长积分（计入照明链 4 面镜与返回/FTS 链 3 面镜共 7 面 DUV-Al 反射镜，$200\text{–}600\ \mathrm{nm}$ 反射率 $0.85\text{–}0.91$），并分别评估 `Metal_5050`、`Diel_5050` 与未镀膜 `Uncoated_Control` 端到端单芯直流接收功率：

| 方案配置 | $\mathrm{NA}_{\mathrm{sample}}$ | 样品单芯无损功率（$\mu\mathrm{W}$） | 7 镜 + 涂膜平均传递效率 | 探测器单芯 $P_{\mathrm{dc}}$（$\mu\mathrm{W}$） | 相对旧冻结模型（$0.415\ \mathrm{nW}$）倍率 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 旧冻结模型（硬光阑 + 两级裸石英） | $0.0125$ | 约 $0.12$ | 约 $0.35\%$ | $0.000415$ | $1.0\times$ |
| 新光路未镀膜裸石英对照（`Uncoated_Control`） | $0.0125$ | $81.8$ | $0.221\%$ | $0.181$ | **$435.2\times$** |
| 新光路 + 保守金属 $50{:}50$ 膜（`Metal_5050`） | $0.0100$ | $61.5$ | $1.88\%$ | $1.156$ | $2{,}783.8\times$ |
| **新光路 + 保守金属 $50{:}50$ 膜** / 单端口 | **$0.0125$** | **$81.8$** | **$1.88\%$** | **$1.537$** | **$3{,}700.1\times$** |
| 新光路 + 保守金属 $50{:}50$ 膜（单端口） | $0.0150$ | $98.9$ | $1.88\%$ | $1.857$ | $4{,}470.5\times$ |
| **新光路 + 保守金属膜 + 双端口平衡等效** | **$0.0125$** | **$81.8$** | $3.76\%$（双端口合束） | **$3.074$** | **$7{,}400.2\times$** |
| 新光路 + 低损耗介电 $50{:}50$ 膜（`Diel_5050`） | $0.0100$ | $61.5$ | $4.58\%$ | $2.817$ | $6{,}782.7\times$ |
| **新光路 + 低损耗介电 $50{:}50$ 膜** / 推荐 | **$0.0125$** | **$81.8$** | **$4.58\%$** | **$3.745$** | **$9{,}015.1\times$** |
| 新光路 + 低损耗介电 $50{:}50$ 膜（`Diel_5050`） | $0.0150$ | $98.9$ | $4.58\%$ | $4.524$ | $10{,}892.2\times$ |

物理结果清晰揭示了一个关键事实：当考虑真实的 $16\times$ 柯勒光源高斯填充因子（$0.607$）与 7 次紫外铝镜串联反射（$400\ \mathrm{nm}$ 下仅铝镜连乘即损耗 $0.91^7 = 0.517$）后，保守金属半反半透膜在单端口下为 $1.537\ \mu\mathrm{W}$（略低于 $2.0\ \mu\mathrm{W}$）；但只要采取**低损耗宽带介电/混合膜** / $3.745\ \mu\mathrm{W}$ 或**保守金属膜双端口平衡探测** / $3.074\ \mu\mathrm{W}$，或将 $\mathrm{OAP}_2$ 焦距微调至 $508\ \mathrm{mm}$ 进一步提高光斑对 `AS` 的填充度，即可在 $\mathrm{NA}_{\mathrm{sample}}=0.0125$ 下稳定工作在 **$3.0\text{–}3.8\ \mu\mathrm{W}$** 的优选区间。

### 3.2 精确伴随 DFT 探测链精度与第二阶段基准建议

复用第一阶段 [physics_chain.py](../../../work/02_analysis_code/external_fts_noise_budget_20261203_v1/physics_chain.py) 与 [stage1_random_covariance.py](../../../work/02_analysis_code/external_fts_noise_budget_20261203_v1/stage1_random_covariance.py) 对上述 Optiland 实测工作点运行精确 $O(N\log N)$ 伴随 DFT 协方差评估（24-bit ADC、连续扫描为主并保留停稳采样对照），得到如下精度预算：

| 工作点配置（均 $\mathrm{NA}=0.0125$ 除另标） | 扫描模式 / 时长 | 单芯 $P_{\mathrm{dc}}$（$\mu\mathrm{W}$） | TIA $R_f$ | 峰值电子数（$\mathrm{e}^-$） | 中位参考 SNR | 五芯 $\mathrm{SNR}\ge 5$ 谱点数 | 等权 OLS $1\sigma_L$（$\mathrm{nm}$） | 加权 Fisher $1\sigma_L$（$\mathrm{nm}$） | 加权 Fisher $1\sigma_{\mathrm{HSQ}}$（$\mathrm{nm}$） |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 旧冻结模型 $T=1$（参考） | 连续 $20\ \mathrm{s}$ | $0.000415$ | $10\ \mathrm{M}\Omega$ | $1.12\times 10^5$ | $0.029$ | $0$ | $69.26$ | $15.59$ | $14.09$ |
| 新光路未镀膜对照（`Uncoated_Control`） | 连续 $20\ \mathrm{s}$ | $0.181$ | $10\ \mathrm{M}\Omega$ | $4.61\times 10^7$ | $6.81$ | $25{,}593$ | $0.2388$ | $0.0547$ | $0.0489$ |
| `Metal_5050`（单端口） | 连续 $20\ \mathrm{s}$ | $1.537$ | $10\ \mathrm{M}\Omega$ | $3.92\times 10^8$ | $23.08$ | $42{,}776$ | **$0.0639$** | **$0.0148$** | $0.0131$ |
| `Metal_5050`（单端口） | 连续 $2.0\ \mathrm{s}$ | $1.537$ | $1\ \mathrm{M}\Omega$ | $3.92\times 10^7$ | $6.07$ | $24{,}699$ | $0.2724$ | **$0.0623$** | $0.0556$ |
| **`Metal_5050`** / 双端口平衡 | **连续 $20\ \mathrm{s}$** | **$3.074$** | **$1\ \mathrm{M}\Omega$** | **$7.84\times 10^8$** | **$30.14$** | **$44{,}021$** | **$0.0519$** | **$0.0119$** | **$0.0106$** |
| **`Diel_5050`** / 推荐主基准 | **连续 $2.0\ \mathrm{s}$** | **$3.745$** | **$1\ \mathrm{M}\Omega$** | **$9.55\times 10^7$** | **$10.60$** | **$33{,}184$** | $0.1468$ | **$0.0337$** | **$0.0301$** |
| **`Diel_5050`** / 推荐主基准 | **连续 $20\ \mathrm{s}$** | **$3.745$** | **$1\ \mathrm{M}\Omega$** | **$9.55\times 10^8$** | **$33.84$** | **$44{,}614$** | **$0.0457$** | **$0.0105$** | **$0.0094$** |
| `Diel_5050`（长积分对比） | 停稳 $300\ \mathrm{s}$ | $3.745$ | $1\ \mathrm{M}\Omega$ | $9.58\times 10^9$ | $132.19$ | $52{,}001$ | $0.0098$ | $0.0026$ | $0.0024$ |

![单芯功率跃升与第二阶段精确工作点](../../../work/04_results_and_datasets/external_fts_high_throughput_optiland_20261204_v1/figures/power_waterfall_and_stage2_workpoint.png)

**第二阶段基准设定建议**：建议将 **`NA_sample = 0.0125` + 连续扫描 $20\ \mathrm{s}$** / $0.1\ \mathrm{ms}/\text{点}$、24-bit ADC 锁定为第二阶段非线性 Monte Carlo 盲反演的主机械与电学设置，并将光学通量工作点锚定在 **$P_{\mathrm{dc}} = 3.745\ \mu\mathrm{W}$** / 低损耗 `Diel_5050`、$T_{\mathrm{eff}} = 9{,}015\times$ 为主点，**$1.537\ \mu\mathrm{W}$** / `Metal_5050` 保守下限、$T_{\mathrm{eff}} = 3{,}700\times$ 为压力下界。在此工况下，探测器散粒噪声完全主导，总有效 $53{,}334$ 谱元中超过 $4.27\text{–}4.46\times 10^4$ 个频点满足五芯共同 $\mathrm{SNR}\ge 5$，将使第二阶段重心聚焦于真实主导误差 `C2a`（OPD 随机抖动）、`A1`（光源起伏与第 6 路功率监测）、`C1`（OPD 尺度）、`C3`（动镜动态偏摆）和 `C5`（ZPD 相位校正）。

## 模型边界与未验证项

- **几何光线追迹与标量涂层透射边界**：本轮基于 Optiland `0.6.1` 执行三维真实圆锥曲面与折射追迹（L2 校验），未运行 Zemax/POP 矢量波动衍射传播，因此未量化视场光阑边缘衍射振铃及多模光纤模式耦合积分的精细修正（在 $\mathrm{NA}=0.0125$、$D_{\mathrm{sample}}=1.0\ \mathrm{mm}$、$D_{\mathrm{ROI}}=200\ \mu\mathrm{m}$ 下，菲涅耳数远大于 1，几何辐射估算有效但仍需后续物理光学复核）。
- **理想膜层假设**：`Metal_5050`（$R=T=0.38$）、`Diel_5050`（$R=T=0.47$）及 DUV-Al 反射率为代表性文献参数化曲线，未包含真实厂商宽带 $200\text{–}600\ \mathrm{nm}$ 分束器膜层的偏振分裂（$R_s \ne R_p$）与复相位色散残余（可纳入后续 `C4` 标定项核查）。
- **噪声衔接线性化与未运行范围**：第 3.2 节腔长 $1\sigma_L$ 沿用第一阶段 L2 伴随 DFT 线性化传递模型，且尚不包括光源起伏（`A1`）与扫描抖动（`C2a`）的多因素叠加；新工作点下的完整时域加噪—去直流—七参数非线性盲反演（第二阶段 MC-1 至 MC-4）尚未执行。

## 产物与复现索引

- 设计与验证脚本（独立目录）：`work/02_analysis_code/external_fts_high_throughput_optiland_20261204_v1/`
  - `optiland_primitives.py`、`kohler_illuminator_optiland.py`、`return_fts_relay_optiland.py`、`radiometric_noise_bridge.py`
  - 独立复现说明：`work/02_analysis_code/external_fts_high_throughput_optiland_20261204_v1/REPRODUCE.md`
- 数值结果、射线数组与 SHA-256 校验清单：`work/04_results_and_datasets/external_fts_high_throughput_optiland_20261204_v1/`
  - `kohler_verification.json`、`kohler_sample_rays_400nm.npz`、`return_fts_verification.json`、`return_spot_data.npz`
  - `radiometric_stage2_workpoint.json`、`radiometric_stage2_workpoint.csv`、`design_verification_manifest.json`
- 汇总图表：`work/04_results_and_datasets/external_fts_high_throughput_optiland_20261204_v1/figures/` 下 4 幅 PNG
- 关联前序报告：`wiki/01_Projects/External_FTS_FullChain_Noise_Plan_20261203/第一阶段误差预算报告.md`
