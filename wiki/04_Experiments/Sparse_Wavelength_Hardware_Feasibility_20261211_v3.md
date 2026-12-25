# 多波长相移干涉 `_v3`：`0.05 nm` 黄金线宽离散光源硬件可行性与容差全耦合核算报告

> **任务定位与隔离说明**：本报告对应多波长相移干涉 在完全隔离目录 `work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v3/` 与 `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/` 完成的 **L2 数值验证**（限定于指定冻结名义工作点 `theta_opt` 与给定搜索窗 $L_0 \in [90, 110]\ \mu\mathrm{m}$、$\Delta Z_{\mathrm{arm}} \in [-10, +10]\ \mu\mathrm{m}$）。全部 `60` 项只读冻结输入（含 `_v1`、`_v2` 代码/结果/图件/报告及上游冻结契约）前后 SHA-256 校验完全一致（`0` 改动）；本版 `8` 项代码与 `17` 项输出产物已封存至 `manifest_sha256.json`（SHA-256 `63a71c4e0aae62e067574b05f6bcb42a7228c17a00d77e2c46e152ce1dafbe10`）。

## 核心结论速览

- **路线 H1（`EQ-99X + 0.05 nm` 单色仪）全段处于读出噪声主导区，但在 $\eta_{\mathrm{mono}} \ge 0.15, T \ge 5\ \mathrm{s}$ 下仍稳守几何与严苛通过率**：在 `0.05 nm` 窄带滤光下，即便 $\eta_{\mathrm{mono}}=1.0$，由于 `TIA` 反馈电阻锁定最高档 $R_f = 1\ \mathrm{G}\Omega$，热/读出噪声方差占比已达 `81.7%–88.2%`（`FullUV_Eopt_K10` 的 `200 nm` 通道达 `98.3%`，进入散粒噪声主导拐点需光源光谱辐亮度提升 $4.7\times\text{–}131.5\times$）。在 $\eta_{\mathrm{mono}}=0.15, T=20\ \mathrm{s}$ 及 $\eta_{\mathrm{mono}}=0.30, T=5\ \mathrm{s}$ 实测工况下，线性下界 $1\sigma_{L_0}=0.0158\text{–}0.0312\ \mathrm{nm}$ 仍远低于 `B1b/E2` 与闭环 `PZT` 误差；`FullUV_Eopt_K10` 全耦合盲反演仍保持 **`100%` 几何达标率**（Wilson $95\%$ CI：$[83.9\%, 100.0\%]$）、**`65%` `C4` 严苛七参通过率**（$[43.3\%, 81.9\%]$）与 **`0%` 跳纹**。此外，`C3_floor001` 对照将 `C4` 的 `65%` 增益精确拆解为：`0.01` 底噪重加权贡献 `0% → 20%`，$\sigma_d = 0.5\ \mathrm{nm}$ 外部先验贡献 `+45%`（`20% → 65%`）。
- **中心波长系统标定红线收紧至 `~2 pm`，线宽精度受膜厚 `< 0.5 nm` 约束需 $\le 2\%$**：由干涉尺度律 $\Delta L_0 / L_0 \approx \delta\lambda_{\mathrm{sys}}/\lambda_0$，全局波长偏移 $\delta\lambda_{\mathrm{sys}}$ 的单项 $\lvert\Delta L_0\rvert \le 0.1\ \mathrm{nm}$ / $\le 0.5\ \mathrm{nm}$ 红线仅为 **`0.41 / 2.11 pm`**（`FullUV_Eopt_K10`）与 **`0.40 / 1.97 pm`**（`Opt250_Dopt_K10`）；通道间独立随机波长误差红线（$\lvert\Delta L_0\rvert \le 0.5\ \mathrm{nm}$）分别为 **`1.22 pm RMS`** 与 **`3.22 pm RMS`**。线宽偏离标称 `0.050 nm` `±10%`（$0.045/0.055\ \mathrm{nm}$）时腔长误差仅 `0.023–0.131 nm`，但最敏感膜厚误差升至 `2.07–2.46 nm`（严苛 `< 0.5 nm` 要求线宽定标 $\le 2\%$）；`±30%`（$0.035/0.065\ \mathrm{nm}$）下 `FullUV_Eopt_K10` 发生 `100%` 跳纹，而 `Opt250_Dopt_K10` 仍保持 `0%` 跳纹。
- **非高斯线型揭示“等 FWHM 不等价”物理机制，单色仪三角形与平顶滤光片引发高阶 Etalon 泄漏**：在相同 $\mathrm{FWHM}=0.05\ \mathrm{nm}$ 下，`Gaussian` 将 `3 mm` RF 窗 Etalon 可见度在 $\lambda \le 436\ \mathrm{nm}$ 压低至 $\le 2.00\times 10^{-9}$，而单色仪 `Triangular` 狭缝因 $\mathrm{sinc}^2$ 幂律尾翼在 `200–597 nm` 泄漏达 **`4.25×10⁻⁴ 至 3.87×10⁻²`**，平顶 `SuperGaussian_n4` 在 `436–597 nm` 泄漏达 **`1.27%–9.70%`**，法珀 `Lorentzian` 在 `597 nm` 泄漏达 **`2.03%`**。直接以标称高斯solver盲反演时，三种非高斯线型全部无法通过严苛七参（`Triangular` 膜厚 `0.655–0.750 nm`，`SuperGaussian_n4` 在 `FullUV` 跳纹 `7621 nm`，`Lorentzian` 腔长偏移 `12.76–14.86 nm` 且 `PSS` 触边 `10.05 nm`）；将反演包络适配为真实线型（`Triangular` 用 $\mathrm{sinc}^2$、`SuperGaussian_n4` 用傅里叶余弦表、`Lorentzian` 计入 `±25 FWHM` 物理阻带窗口 `Lorentzian_win25`）后，`Opt250_Dopt_K10` 全部三者均恢复严苛通过（$\lvert\Delta L_0\rvert = 0.023\text{–}0.080\ \mathrm{nm}$）。
- **路线 H2（`1 s` 脉冲快测）必须同时配备同步功率监测与自由空间直耦 `PD`/扰模去散斑**：无监测时 `RIN_frame = 3.0%` 使 `FullUV_Eopt_K10` 几何达标率跌至 `60%`、`Opt250_Dopt_K10` 严苛通过率跌至 `20%`；启用 `16-bit` 同步功率监测（含 `0.2%` 增益失配与色度失配）后，`RIN_frame <= 3.0%` 全档几何率恢复 **`95%–100%`**、严苛通过率恢复 **`65%`**（`Opt250` `60%`）。在现有 `Ø200 µm, NA = 0.0125` 多模光纤参数下，原始散斑对比度高达 `7.20%–21.50%`（$M_1$）或 `3.60%–10.75%`（$M_2$）；当残余散斑达 `3.0%` 时，`FullUV` 几何率由 `100%` 降至 `80%`、严苛率由 `65%` 降至 `45%`，因此相干脉冲/OPO 路线必须取消接收端多模光纤，在共侧 U 型 `OAP5` 像面直接布局 `5` 路自由空间掩膜 + `5` 管 `UV-Si PD`（方案 B）或加装主动扰模。

---

## 术语与符号对照

| 缩写或符号 | 定义 |
| --- | --- |
| $\eta_{\mathrm{mono}}$ / $T_{\mathrm{tot}}$ | 单色仪或窄带滤光总光学透过率（$\{1.0, 0.30, 0.15\}$）与单次测量总积分时间（$\{1, 5, 20, 60\}\ \mathrm{s}$） |
| $\delta\lambda_{\mathrm{sys}}$ / $\delta\lambda_{\mathrm{rand}}$ | 全局系统中心波长偏移（$\mathrm{pm}$）与通道间独立正态随机波长偏差（$\mathrm{pm\ RMS}$） |
| `Gaussian` / `Triangular` / `SuperGaussian_n4` / `Lorentzian` / `Voigt_80L` | 五种等 $\mathrm{FWHM}=0.05\ \mathrm{nm}$ 归一化光谱线型；`Lorentzian_win25` 指显式匹配 $\pm 25\ \mathrm{FWHM}$ 阻带窗的物理洛伦兹包络表 |
| $\mathrm{RIN}_{\mathrm{frame}}$ | 脉冲光源经帧内多脉冲平均后的帧间相对功率起伏均方根 |
| $M_1(\lambda)$ / $M_2(\lambda)$ | 多模光纤（半径 $a=100\ \mu\mathrm{m}$，$\mathrm{NA}=0.0125$）单偏振估计模式数 $M_1 = \frac{1}{2}(\pi a \cdot \mathrm{NA}/\lambda)^2$ 与双偏振阶跃光纤总模式数 $M_2 = 2(\pi a \cdot \mathrm{NA}/\lambda)^2$ |
| `C3_free_closedPZT` / `C3_floor001_closedPZT` / `C4_prior_closedPZT` | 全因子闭环 `PZT`（$0.2\% / 0.2\ \mathrm{nm}$）下无先验纯 `WLS`、无先验仅加 `0.01` 模型底噪重加权、以及 $\sigma_d=0.5\ \mathrm{nm}$ 先验 + `0.01` 底噪 `MAP` 工况 |
| `strict` / `geom` / `FTS口径接受率` | 主解单解严苛七参通过率（$<1.0\ \mathrm{nm}$ 腔长、四膜厚 $<0.5\ \mathrm{nm}$、$<0.002^\circ$、无触边跳纹）；仅几何达标率（$<1.0\ \mathrm{nm}$ 腔长且 $<0.002^\circ$ 且无跳纹）；参考 FTS 口径叠加 `OLS/WLS` 分歧拒收（$\max\lvert\Delta\theta_{7,\mathrm{rel}}\rvert \le 1$ 且主解收敛）后的通过率 |

---

## 1. 模块 V3-M1：路线 H1（`EQ-99X + 0.05 nm` 单色仪）帕累托边界与先验拆解

### 1.1 线性 CRLB 扫描、读出噪声拐点与 `200 nm` 弱信号瓶颈

在 `200–600 nm` 冻结工作点下，全部三组配置 `8` 参数 Jacobian 步长减半自检最大列相对差为 **$2.543\times 10^{-8}\text{–}3.325\times 10^{-8} < 10^{-6}$**。将 `EQ-99X` 按 `0.05 nm` 带宽乘以 $\eta_{\mathrm{mono}} \in \{1.0, 0.30, 0.15\}$ 扫描 $T_{\mathrm{tot}} \in \{1, 5, 20, 60\}\ \mathrm{s}$ 后，暴露出显著的光电读出机制特征：

1. **全段读出噪声主导特征**：因窄带滤光使单步光电流降至 $\mathrm{pA\text{–}nA}$ 量级，步进电路自洽选定最高档反馈电阻 $R_f = 1\ \mathrm{G}\Omega$（$1\ \mathrm{s}$ 时 $\sigma_{\mathrm{TIA}} = 7{,}534\ e^-$，$20\ \mathrm{s}$ 时 $\sigma_{\mathrm{TIA}} = 33{,}694\ e^-$）。由于热噪声方差与散粒噪声均正比于积分步长 $\Delta t_{\mathrm{step}}$，读出+暗电流+量化噪声占总方差比例不随 $T_{\mathrm{tot}}$ 下降，在 $\eta_{\mathrm{mono}}=1.0$ 时均值占比已达 **`81.7%–88.2%`**（$\eta=0.15$ 升至 **`96.7%–98.0%`**）；达到 `50%` 散粒/读出均分拐点，通道均值需将光源辐亮度提高 $4.65\times$（`NUV300`）、$4.78\times$（`Opt250`）与 $8.85\times$（`FullUV`），而最弱 `200 nm` 通道需提高 **`131.5×`**。
2. **CRLB 随 $\eta_{\mathrm{mono}}$ 按 $1/\eta_{\mathrm{mono}}$ 近似线性劣化**：在读出噪声主导区，信噪比近似按 $\eta_{\mathrm{mono}} \sqrt{T_{\mathrm{tot}}}$ 缩放。代表网格关键指标如下：

| 配置名称 | $\eta_{\mathrm{mono}}$ | $T_{\mathrm{tot}}$ ($\mathrm{s}$) | 最弱通道单步电子数（波长） | 最弱 / 均值读出噪声占比 | $1\sigma_{L_0}$ ($\mathrm{nm}$) | $1\sigma_{\mathrm{PSS}}$ ($\mathrm{nm}$) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `FullUV_Eopt_K10` | $1.00$ | $20$ | $2.014\times 10^7$（`200 nm`） | $98.3\%$ / $88.2\%$ | $0.00495$ | $0.00905$ |
| `FullUV_Eopt_K10` | $0.30$ | $20$ | $6.043\times 10^6$（`200 nm`） | $99.5\%$ / $96.0\%$ | $0.01575$ | $0.02880$ |
| `FullUV_Eopt_K10` | $0.15$ | $20$ | $3.022\times 10^6$（`200 nm`） | $99.7\%$ / $98.0\%$ | $0.03117$ | $0.05700$ |
| `FullUV_Eopt_K10` | $0.30$ | $5$ | $1.511\times 10^6$（`200 nm`） | $99.5\%$ / $96.0\%$ | $0.03150$ | $0.05759$ |
| `FullUV_Eopt_K10` | $0.15$ | $1$ | $1.511\times 10^5$（`200 nm`） | $99.7\%$ / $98.0\%$ | **`0.13937`** | **`0.25488`** |
| `Opt250_Dopt_K10` | $0.30$ | $20$ | $3.911\times 10^7$（`289 nm`） | $96.8\%$ / $93.7\%$ | $0.01066$ | $0.03177$ |
| `Opt250_Dopt_K10` | $0.15$ | $20$ | $1.955\times 10^7$（`289 nm`） | $98.4\%$ / $96.8\%$ | $0.02099$ | $0.06282$ |
| `Opt250_Dopt_K10` | $0.30$ | $5$ | $9.776\times 10^6$（`289 nm`） | $96.8\%$ / $93.7\%$ | $0.02132$ | $0.06354$ |
| `NUV300_Dopt_K10` | $0.30$ | $20$ | $4.401\times 10^7$（`303 nm`） | $96.4\%$ / $93.6\%$ | $0.01079$ | $0.03171$ |

### 1.2 全因子 8 参盲反演帕累托表现与双口径统计（$n=20$）

在 `4` 个真实硬件工作点执行 $2\times 4\times 20 = 160$ 次全耦合 `8` 参数盲求解（`24-bit ADC` 饱和计数全程为 `0`、各求解器收敛率 **`100%`**、兜底触发 **`0`** 次、跳纹率 **`0%`**）：

| 配置 / 工作点 | 工况口径 | $\lvert\Delta L_0\rvert$ 中位 / $Q_{95}$（$\mathrm{nm}$） | $\lvert\Delta\mathrm{PSS}\rvert$ 中位（$\mathrm{nm}$） | 几何达标率（Wilson $95\%$ CI） | 主解单解严苛通过率（Wilson $95\%$ CI） | 参考 FTS 口径通过率（`WLS/OLS` 分歧拒收） |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `FullUV_Eopt_K10` $\eta=1.00, 20\ \mathrm{s}$ | `C3_free` / `C4_prior` | $0.400$ / $0.891$ \| $0.365$ / $0.945$ | $1.133$ \| $0.259$ | **$100\%$** $[83.9, 100.0]\%$ \| $95\%$ | $0\%$ \| **$70\%$** $[48.1, 85.5]\%$ | $0\%$ \| $0\%$（主解 vs OLS $20\%$） |
| `FullUV_Eopt_K10` $\eta=0.30, 20\ \mathrm{s}$ | `C3_free` / `C4_prior` | $0.417$ / $0.897$ \| $0.366$ / $0.984$ | $1.127$ \| $0.261$ | **$100\%$** $[83.9, 100.0]\%$ \| $95\%$ | $0\%$ \| **$65\%$** $[43.3, 81.9]\%$ | $0\%$ \| $0\%$（主解 vs OLS $20\%$） |
| `FullUV_Eopt_K10` $\eta=0.30, 20\ \mathrm{s}$ | **`C3_floor001`（无先验重加权对照）** | $0.321$ / $0.951$ | $0.951$ | $95\%$ $[76.4, 99.1]\%$ | **$20\%$** $[8.1, 41.6]\%$ | $0\%$（主解 vs OLS $20\%$） |
| `FullUV_Eopt_K10` $\eta=0.15, 20\ \mathrm{s}$ | `C3_free` / `C4_prior` | $0.427$ / $0.893$ \| $0.368$ / $0.958$ | $1.124$ \| $0.266$ | **$100\%$** $[83.9, 100.0]\%$ \| $95\%$ | $0\%$ \| **$65\%$** $[43.3, 81.9]\%$ | $0\%$ \| $0\%$（主解 vs OLS $20\%$） |
| `FullUV_Eopt_K10` $\eta=0.30, 5\ \mathrm{s}$ | `C3_free` / `C4_prior` | $0.426$ / $0.893$ \| $0.366$ / $0.959$ | $1.130$ \| $0.266$ | **$100\%$** $[83.9, 100.0]\%$ \| $95\%$ | $0\%$ \| **$65\%$** $[43.3, 81.9]\%$ | $0\%$ \| $0\%$（主解 vs OLS $20\%$） |
| `Opt250_Dopt_K10` $\eta=0.30, 20\ \mathrm{s}$ | `C3_free` / `C4_prior` | $0.675$ / $1.282$ \| $0.468$ / $1.095$ | $1.556$ \| $0.292$ | $85\%$ $[64.0, 94.8]\%$ \| $85\%$ | $0\%$ \| **$55\%$** $[34.2, 74.2]\%$ | $0\%$ \| **$30\%$** |
| `Opt250_Dopt_K10` $\eta=0.30, 20\ \mathrm{s}$ | `C3_floor001`（无先验重加权对照） | $0.566$ / $1.196$ | $1.162$ | $85\%$ $[64.0, 94.8]\%$ | $0\%$ $[0.0, 16.1]\%$ | $0\%$ |
| `Opt250_Dopt_K10` $\eta=0.15, 20\ \mathrm{s}$ | `C3_free` / `C4_prior` | $0.686$ / $1.284$ \| $0.467$ / $1.090$ | $1.566$ \| $0.293$ | $85\%$ $[64.0, 94.8]\%$ \| $85\%$ | $0\%$ \| **$55\%$** $[34.2, 74.2]\%$ | $0\%$ \| **$30\%$** |
| `Opt250_Dopt_K10` $\eta=0.30, 5\ \mathrm{s}$ | `C3_free` / `C4_prior` | $0.683$ / $1.286$ \| $0.489$ / $1.091$ | $1.558$ \| $0.293$ | $85\%$ $[64.0, 94.8]\%$ \| $85\%$ | $0\%$ \| **$55\%$** $[34.2, 74.2]\%$ | $0\%$ \| **$30\%$** |

- **双口径对比与机制归因**：在 `FullUV_Eopt_K10` 上，参考 FTS 口径的 `WLS/OLS` 分歧拒收使 `C4` 通过率归 `0%`，因为 `filtered_eq99x` 下 `200–201 nm` 方差比 `370–436 nm` 大约两个数量级，无权重 `OLS` 放大了 `200 nm` 随机噪声而加权 `WLS` 把权重集中至近紫外通道，两者对 `B1b` 失配的投影天然分歧；而在通道通量平坦的 `Opt250_Dopt_K10` 上，分歧拒收后仍保留 **`30%–35%`** 通过率。`C3_floor001` 拆解表明，`0.01` 底噪抑制过分依赖高精度高权重通道对失配的过拟合（将 `FullUV` 严苛率由 `0%` 升至 `20%`），而剩余 `+45%` 增益源自外部 $\sigma_d = 0.5\ \mathrm{nm}$ 先验约束。

![路线H1帕累托边界与CRLB图](../../../work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/figures/fig1_h1_eq99x_monochromator_pareto.png)

---

## 2. 模块 V3-M2：波长/线宽容差红线与非高斯线型 Etalon 泄漏

### 2.1 L2 光谱积分网格加密收敛与洛伦兹截断窗口审计

在 `200 nm` 与 `597 nm` 的强反射工况（含未镀膜 `4%` 与 `AR 0.5%` RF 窗、$\Delta T = 0.5\ \mathrm{K}$、$\Delta Z_{\mathrm{arm}} = 2.5\ \mu\mathrm{m}$）执行 `2×` 积分点数加密收敛检验：

1. **`2×` 网格加密差**：`Gaussian`、`SuperGaussian_n4` 与 `Lorentzian` 的 `1×` vs `2×` 最大复反射差 $\max \lvert\Delta \hat{r}\rvert \le 4.021\times 10^{-13}$；带顶点斜率不连续的 `Triangular` 狭缝最大差为 **`7.315\times 10^{-7}`**（$< 10^{-6}$），数值积分收敛成立。
2. **洛伦兹截断窗口审计**：硬截断于 $\pm 25\ \mathrm{FWHM}$ 会在 `200 / 300 nm` 产生阶跃边沿振铃（$V_{\mathrm{RF}}$ 虚高至 `2.165×10⁻⁶ / 4.435×10⁻⁶`，而解析无限翼值仅为 `2.330×10⁻¹⁹ / 7.051×10⁻⁸`）；改用外缘 `[20, 25] FWHM` 平滑余弦渐缩窗（`taper_25fwhm`）后，`300 / 436 / 597 nm` 实测可见度稳定收敛至 **`6.942×10⁻⁸ / 5.885×10⁻⁴ / 2.035×10⁻²`**（与解析及 `±100 FWHM` 窗 `7.077×10⁻⁸ / 5.822×10⁻⁴ / 2.013×10⁻²` 高度吻合）。同时 `5` 种线型的归一化面积均精确等于 `1.000000`，实测半高全宽均为 `0.050000 nm`（`Gaussian` 离散格点为 `0.050027 nm`）。

### 2.2 中心波长标定红线与线宽失配红线

1. **中心波长轴偏差（`Wavelength Tolerance`）**：无随机噪声耦合下，全局系统波长偏移 $\delta\lambda_{\mathrm{sys}}$ 直接按干涉比尺律 $\Delta L_0 \approx L_0 (\delta\lambda_{\mathrm{sys}}/\lambda_0)$ 传递至反演腔长，故 `100 µm` 腔长的单项 $\lvert\Delta L_0\rvert \le 0.1\ \mathrm{nm}$ / $\le 0.5\ \mathrm{nm}$ 红线分别收紧至 **`0.41 / 2.11 pm`**（`FullUV_Eopt_K10`）与 **`0.40 / 1.97 pm`**（`Opt250_Dopt_K10`）。通道间独立随机偏差 $\delta\lambda_{\mathrm{rand}}$（$n=10$）的 $\lvert\Delta L_0\rvert \le 0.5\ \mathrm{nm}$ 中位红线为 **`1.22 pm RMS`**（`FullUV`）与 **`3.22 pm RMS`**（`Opt250`，$\le 0.1\ \mathrm{nm}$ 为 **`0.65 pm RMS`**）。在 `C3_free_closedPZT` 全扰动下，偏移达到 `+2 pm` 即把 `Opt250` 几何达标率由 `90%`（`0.5 pm`）压低至 `50%`，`+5 pm` 时两配置均跌至 `30%–50%`。
2. **线宽标定误差（`Linewidth Mismatch`）**：真值 FWHM 偏离标称 `0.050 nm` 会改变干涉条纹可见度并直接伪装为膜厚偏差：
   - 仅偏离 `±10%`（$0.045 / 0.055\ \mathrm{nm}$）时，两配置无噪腔长偏差仅 `0.023–0.131 nm`（`100%` 几何达标），但最大膜厚误差升至 **`2.07–2.46 nm`**；反推严苛 `< 0.5 nm` 膜厚门限要求线宽标定精度 **$\le 2\%$（`±1 pm`）**（或将其作为未知参数标定）。
   - 偏离达 `-30%`（$0.035\ \mathrm{nm}$）或 `+30%–+60%`（$0.065–0.080\ \mathrm{nm}$）时，窄带聚集且 `200 nm` 可见度陡变的 `FullUV_Eopt_K10` 发生 **`100%` 跳纹**（`7621 / 172 nm`）；而宽跨度 `Opt250_Dopt_K10` 保持 **`0%` 跳纹**（`0.065 nm` 时 $\lvert\Delta L_0\rvert = 0.505\ \mathrm{nm}$）。

| 失配参数 | 档位 | `FullUV_Eopt_K10` 无噪 $\lvert\Delta L_0\rvert$ / 最大膜厚差（$\mathrm{nm}$） | `FullUV` `C3` 几何率 | `Opt250_Dopt_K10` 无噪 $\lvert\Delta L_0\rvert$ / 最大膜厚差（$\mathrm{nm}$） | `Opt250` `C3` 几何率 |
| --- | ---: | ---: | ---: | ---: | ---: |
| $\delta\lambda_{\mathrm{sys}}$ | $0.5 / 2.0 / 5.0\ \mathrm{pm}$ | $0.122 / 0.476 / 1.128$ \| $0.192 / 0.772 / 2.071$ | $100\% / 90\% / 50\%$ | $0.124 / 0.509 / 1.272$ \| $0.206 / 0.773 / 1.925$ | $90\% / 50\% / 30\%$ |
| $\delta\lambda_{\mathrm{rand}}$ | $0.5 / 2.0 / 5.0\ \mathrm{pm\ RMS}$ | $0.204 / 0.820 / 2.071$ \| $0.307 / 1.278 / 3.213$ | $90\% / 50\% / 30\%$ | $0.076 / 0.308 / 0.781$ \| $0.318 / 1.224 / 3.164$ | $90\% / 90\% / 40\%$ |
| $\Delta\lambda_{\mathrm{true}}$ | $0.035 / 0.045 / 0.055 / 0.065\ \mathrm{nm}$ | $7621 (\text{跳}) / 0.023 / 0.063 / 172 (\text{跳})$ \| 膜厚 $9.23 / 2.08 / 2.41 / 9.96$ | $50\% / 100\% / 100\% / 20\%$ | $0.193 / 0.087 / 0.131 / 0.505$ \| 膜厚 $5.42 / 2.07 / 2.46 / 8.32$ | $90\% / 90\% / 90\% / 70\%$ |

![波长与线宽容差红线图](../../../work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/figures/fig2_wavelength_linewidth_tolerance.png)

### 2.3 非高斯线型失配、`3 mm` RF 窗 Etalon 泄漏与热相位边界

在完全相同的 `0.050 nm` FWHM 下，`3 mm` 平行 `C79-80` RF 窗上表面寄生 Etalon（群光程 `8.87–10.93 mm`）抑制比在四类硬件线型间相差高达 $10^8\times$：

| 波长（$\mathrm{nm}$） | `Gaussian` $V_{\mathrm{RF}}$ | `Triangular`（单色仪）$V_{\mathrm{RF}}$ | `SuperGaussian_n4`（平顶滤光片）$V_{\mathrm{RF}}$ | `Lorentzian`（标准具）$V_{\mathrm{RF}}$ | `Voigt_80L` $V_{\mathrm{RF}}$ |
| ---: | ---: | ---: | ---: | ---: | ---: |
| $200.0$ | $1.18\times 10^{-12}$ | **$4.25\times 10^{-4}$** | $1.05\times 10^{-12}$ | $2.59\times 10^{-10}$ | $2.07\times 10^{-10}$ |
| $300.0$ | $1.52\times 10^{-12}$ | **$1.76\times 10^{-3}$** | $6.69\times 10^{-6}$ | $6.94\times 10^{-8}$ | $3.06\times 10^{-9}$ |
| $436.0$ | $2.00\times 10^{-9}$ | **$1.53\times 10^{-2}$** | **$1.27\times 10^{-2}$** | $5.88\times 10^{-4}$ | $5.94\times 10^{-5}$ |
| $597.0$ | $4.04\times 10^{-3}$ | **$3.16\times 10^{-2}$** | **$9.70\times 10^{-2}$** | **$2.03\times 10^{-2}$** | $1.57\times 10^{-2}$ |

- **标称高斯盲反演与包络适配验证（$\Delta T = 0.25\ \mathrm{K}$）**：使用高斯假设反演非高斯观测时，`Triangular` 产生 `0.058 nm`（`FullUV`）/ `0.091 nm`（`Opt250`）腔长偏差与 `0.750 / 0.655 nm` 膜厚偏差；`SuperGaussian_n4` 因平顶锐边在 `FullUV` 触发 `7621 nm` 跳纹（`Opt250` 膜厚 `4.904 nm`）；`Lorentzian` 因小光程线性衰减与宽翼使两配置均陷于 `12.76–14.86 nm` 腔长偏差与 `10.05 nm` 触边。将求解器包络替换为对应真实线型后，`Triangular`（`sinc^2`）与 `SuperGaussian_n4` 在两配置上均实现 `strict = True`（`FullUV` 膜厚仅 `0.094 / 0.076 nm`）；而 `Lorentzian` 若仅用无限翼解析式 $\exp(-\pi u)$ 仍残留 `0.868 nm` 腔长与 `3.605 nm` 膜厚偏差（源于截断 $\pm 25\ \mathrm{FWHM}$ 外 `1.27%` 远翼导致的 `+1.5%` 可见度抬升），必须改用匹配物理阻带窗的 `Lorentzian_win25` 包络表才可使 `Opt250_Dopt_K10` 恢复 `strict = True`（$\lvert\Delta L_0\rvert = 0.0231\ \mathrm{nm}$、最大膜厚差 `0.282 nm`；但 `FullUV` 因 `200 nm` 洛伦兹可见度跌至 `0.46` 仍发生 `170.6 nm` 单级跳纹）。
- **热相位与硬件物理边界说明**：`3 mm` C79-80 玻璃在 $\Delta T = 0.5\ \mathrm{K}$ 温漂下约 `~30 nm`（往返 $2(dn/dT + n\alpha_{\mathrm{CTE}}) d_{\mathrm{RF}} \Delta T \approx 32\text{–}33\ \mathrm{nm}$）的整体热光与热膨胀透射光程变化属于仪器参考面转移项；其中与波长无关的平动部分已被第 `8` 参 $\Delta Z_{\mathrm{arm}}$ 共模吸收，而其与波长相关的色散差及 RF 窗上表面 Etalon 残差仍需在样机级通过实测窗片反射率与热校准进行 L3 复核。同时，本模型 `B2` 振动因子采用高频高斯平均衰减假定，步进电路采用固定多档十进制 `TIA` 增益切换（$R_f \in [10^3, 10^9]\ \Omega$），未涵盖真实非线性光强饱和或跨阻寄生电容差异。

![四种0.05nm线型RF窗Etalon泄漏与盲反演对比](../../../work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/figures/fig3_lineshape_rf_etalon_leakage.png)

---

## 3. 模块 V3-M3：路线 H2 脉冲 `RIN`、同步监测与光纤散斑权衡

### 3.1 脉冲能量起伏 `RIN` 与同步监测抑制极限（`1 s`, $3.724\ \mu\mathrm{W/ROI}$, $n=20$）

| 光源工况（`1 s`, `closedPZT`） | `FullUV_Eopt_K10` `C3` 几何率 / 中位 $\lvert\Delta L_0\rvert$ | `FullUV` `C4` 严苛率（Wilson $95\%$ CI） | `Opt250_Dopt_K10` `C3` 几何率 / 中位 $\lvert\Delta L_0\rvert$ | `Opt250` `C4` 严苛率 / `FTS` 口径 |
| --- | ---: | ---: | ---: | ---: |
| `RIN 0.5%` 无监测 / **有监测** | $95\%$ ($0.340\ \mathrm{nm}$) / **$100\%$** ($0.332$) | $55\%$ / **$65\%$** $[43.3, 81.9]\%$ | $80\%$ ($0.659$) / **$85\%$** ($0.607$) | $55\%$ / **$60\%$** (`FTS` $45/50\%$) |
| `RIN 1.5%` 无监测 / **有监测** | $90\%$ ($0.490\ \mathrm{nm}$) / **$100\%$** ($0.336$) | $45\%$ / **$65\%$** $[43.3, 81.9]\%$ | $75\%$ ($0.639$) / **$85\%$** ($0.575$) | $50\%$ / **$60\%$** (`FTS` $25/50\%$) |
| `RIN 3.0%` 无监测 / **有监测** | $60\%$ ($0.682\ \mathrm{nm}$) / **$95\%$** ($0.345$) | $45\%$ / **$65\%$** $[43.3, 81.9]\%$ | $65\%$ ($0.830$) / $75\%$ ($0.569$) | $20\%$ / **$60\%$** (`FTS` $5/50\%$) |

- **工程红线推算**：无同步监测时，保证几何与严苛性能不显著退化要求帧间相对起伏 $\mathrm{RIN}_{\mathrm{frame}} \le 0.5\%$；若单脉冲起伏为 $3\%\text{–}10\%$，则单步 `25 ms` 内须平均 $N = (\mathrm{RIN}_{\mathrm{pulse}}/0.5\%)^2 = 36\text{–}400$ 个脉冲（对应重频 $\ge 1.44\text{–}16.0\ \mathrm{kHz}$）。采用冻结 `16-bit` 同步功率监测（含 `0.2%` 增益误差与 `0.25×RIN` 色度分量）后，可将 $\mathrm{RIN}_{\mathrm{frame}}$ 容限放宽至 **$3.0\%$**（$10\%$ 单脉冲起伏仅需 $N \ge 11$ 脉冲，即 $\ge 440\ \mathrm{Hz}$ 重频即可）。

### 3.2 多模光纤散斑定量评估与接收端光机改造（方案 B）

针对现有 `Ø200 µm` 芯径（$a = 100\ \mu\mathrm{m}$）、$\mathrm{NA} = 0.0125$ 共侧 `OAP5` 1:1 成像纤芯，多模光纤导模数在 `200–597 nm` 内非常有限：按单偏振口径 $M_1(\lambda)=\frac{1}{2}(\pi a\cdot\mathrm{NA}/\lambda)^2$，模式数仅为 **$192.8$（`200 nm`）、$40.6$（`436 nm`）与 $21.6$（`597 nm`）**，对应散斑对比度 $1/\sqrt{M_1}$ 高达 **`7.20%`、`15.70%` 与 `21.50%`**；即便按双偏振 $M_2(\lambda)=2(\pi a\cdot\mathrm{NA}/\lambda)^2$ 计，理论散斑对比度仍达 **`3.60%`–`10.75%`**。在 `8` 参全耦合盲反演（$n=20$）中注入通道间复散斑扰动：

- `0.5%` 残余散斑与自由空间方案 B（`0.0%`）基本无差异（`FullUV` `100%` 几何 / `70%` 严苛，`Opt250` `85%` 几何 / `60%` 严苛）；
- `1.5%` 散斑下 `FullUV` 几何达标率降至 `90%`（中位误差 $0.322 \to 0.402\ \mathrm{nm}$）；
- **`3.0%` 散斑下显著退化**：`FullUV` 几何率跌至 **`80%`**（$[58.4, 91.9]\%$）、严苛通过率跌至 **`45%`**（$[25.8, 65.8]\%$）；`Opt250` 几何率跌至 **`65%`**、严苛通过率跌至 **`50%`**（`FTS` 口径跌至 `15%`）。鉴于未去散斑多模光纤在相干脉冲/OPO 下实际散斑（`3.6%–21.5%`）远高于 `3.0%`，**路线 H2 必须执行方案 B**：取消接收端多模光纤，直接在共侧 U 型 `OAP5` 焦面布局 `5` 路精密针孔掩膜 + `5` 管 `UV-Si PD`（或在光源前端加装高频旋转毛玻璃/压电光纤扰模器将残余散斑压至 $\le 0.5\%$）。

![路线H2脉冲RIN、光纤散斑与硬件路线总对比](../../../work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/figures/fig4_h2_rin_speckle_hardware_matrix.png)

---

## 4. 模块 V3-M4：面向样机选型的 H1 / H2 / H3 硬件路线总对比与选型建议

基于本版 `V3-M1`–`V3-M4`（含 `NUV300_Dopt_K10` 补充 `40` 组 8 参全耦合基准）的全部 L2 实测结果（全部工况均保持 `0%` 跳纹、`100%` 收敛、`100%` 旧限值通过）：

| 路线代号 | 硬件架构与核心配置 | 测速 | `C3` 无先验几何达标率（中位 / $Q_{95}$） | `C4` 严苛七参通过率（Wilson $95\%$ CI） | `FTS` 口径通过率 | 核心硬件红线与 L3 选型风险 |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| **`H1-FullUV-20s`** | `EQ-99X + 0.05 nm` 单色仪（$\eta=0.30$，闭环 PZT） | $20\ \mathrm{s}$ | **$100\%$**（$0.417 / 0.897\ \mathrm{nm}$） | **$65\%$** $[43.3, 81.9]\%$ | $0\%$（主解 $20\%$） | **近期零换灯首选**：天然无散斑；须匹配单色仪 $\mathrm{sinc}^2$ 包络与 $\le 2\ \mathrm{pm}$ 波长标定；$200\ \mathrm{nm}$ 通量弱 |
| **`H1-FullUV-5s`** | 同上（快测模式，$\eta=0.30$） | $5\ \mathrm{s}$ | **$100\%$**（$0.426 / 0.893\ \mathrm{nm}$） | **$65\%$** $[43.3, 81.9]\%$ | $0\%$（主解 $20\%$） | 测速提升 $4\times$ 性能不降；$\eta$ 不可低于 $0.15$ 且忌降至 $1\ \mathrm{s}$ |
| **`H2-FullUV-1s`** | 脉冲/OPO 窄带源（$0.05\ \mathrm{nm}$, `RIN 1.5%`+监测, 方案 B PD） | $1\ \mathrm{s}$ | **$100\%$**（$0.336 / 0.887\ \mathrm{nm}$） | **$65\%$** $[43.3, 81.9]\%$ | $15\%$ | **高速量产终极路线**：必须带同步监测 + 去光纤自由空间 PD（防散斑）+ $200\ \mathrm{nm}$ 非线性倍频 |
| **`H3a-Opt250-H1`** | 避 DUV `Opt250`（$\ge 289\ \mathrm{nm}$）+ `EQ-99X`（$\eta=0.30$） | $20\ \mathrm{s}$ | $85\%$（$0.675 / 1.282\ \mathrm{nm}$） | $55\%$ $[34.2, 74.2]\%$ | $30\%$ | 避开 DUV 镀膜深坑；需防 `597 nm` 平顶滤光片 Etalon 泄漏（`9.7%`） |
| **`H3b-Opt250-H2`** | 避 DUV `Opt250`（$\ge 289\ \mathrm{nm}$）+ 脉冲源（`1s`+监测+自由空间 PD） | $1\ \mathrm{s}$ | $85\%$（$0.575 / 1.224\ \mathrm{nm}$） | $60\%$ $[38.7, 78.1]\%$ | **$50\%$** | **高性价比快测折中**：商用近紫外-可见超连续谱/OPA 即可覆盖 |
| **`H3c-NUV300-H1`** | 低成本 `NUV300`（$\ge 302\ \mathrm{nm}$）+ `EQ-99X`（$\eta=0.30$） | $20\ \mathrm{s}$ | $85\%$（$0.702 / 1.261\ \mathrm{nm}$） | $60\%$ $[38.7, 78.1]\%$ | $40\%$ | 完全避开 $<300\ \mathrm{nm}$ UV 器件；抗 `B1b` 弱于 `FullUV`，依赖先验 |
| **`H3d-NUV300-H2`** | 低成本 `NUV300`（$\ge 302\ \mathrm{nm}$）+ 脉冲源（`1s`+监测+自由空间 PD） | $1\ \mathrm{s}$ | $85\%$（$0.622 / 1.175\ \mathrm{nm}$） | $60\%$ $[38.7, 78.1]\%$ | **$60\%$** | 通道通量最均衡，可配商用超连续谱滤光 + 自由空间 PD 快速搭建样机 |

**样机分阶段选型建议**：
1. **阶段 I（现有 `EQ-99X` 台面原理样机验证）**：推荐 **`H1-FullUV-5s/20s`**（若 DUV `200 nm` 光栅/滤光片采购周期受限，则以 **`H3a-Opt250-H1`** 起步）。硬件采购清单锁死：高阶标定误差 $\le 2\ \mathrm{pm}$ 的紫外单色仪（且软件按 $\mathrm{sinc}^2$ 狭缝包络建表）、线宽定标偏差 $\le 2\%$、闭环电容/激光稳控 `PZT`（$0.2\% / 0.2\ \mathrm{nm}$）。
2. **阶段 II（`1 s` 级高速工程样机）**：推荐 **`H3b-Opt250-H2`** 或 **`H2-FullUV-1s`**。光机改造明确要求：保留 `OAP5` 共侧 U 型接收 leg，**拆除多模光纤改用 5 路焦面自由空间掩膜直耦 5 管 `UV-Si PD`**（方案 B），并在光源出口加装 `16-bit` 同步功率监测通道。

---

## 模型边界与未验证项

1. **科研验证等级边界（L2 数值验证）**：本报告全部结果仅代表冻结名义工作点 `theta_opt` 与给定搜索窗（$L_0 \in [90, 110]\ \mu\mathrm{m},\ \Delta Z_{\mathrm{arm}} \in [-10, +10]\ \mu\mathrm{m}$）下的 L2 数值可行性；已完成 `2×` 光谱积分加密收敛（最大差 $7.315\times 10^{-7}$）、洛伦兹窗口收敛、8 参 Jacobian 步长减半（$\le 3.325\times 10^{-8}$）及 `60` 项冻结输入 SHA-256 前后一致核验，但尚未开展实机光源波长漂移、实际滤光片通带实测曲线、`PZT` 闭环滞后及 Tier-2 全波场矢量 POP 样本验证，**不构成 L3 实物合格结论**。
2. **线宽定标与先验依赖**：严苛 `< 0.5 nm` 膜厚验收高度依赖外部 $\sigma_d \le 0.5\ \mathrm{nm}$ 先验及 $\le 2\%$ 的真实光源线宽定标；若更换未知线型或发生光源老化展宽，必须重测光源光谱并更新前向相干包络表。
3. **跨腔长泛化边界**：本轮波长容差红线（$\sim 2\ \mathrm{pm}$）在 $L_0 = 100\ \mu\mathrm{m}$ 下测得；由 $\Delta L_0 \propto L_0 \delta\lambda/\lambda$ 规律推断，若测量 $500\ \mu\mathrm{m}$ 腔长且仍要求 $\lvert\Delta L_0\rvert \le 0.5\ \mathrm{nm}$，中心波长系统精度需按比例收紧至 $\sim 0.4\ \mathrm{pm}$（待独立 L2 复算核实）。

---

## 产物与复现索引

- **源码与复现目录**：`work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v3/`（`common_baseline.py`、`lineshape_and_forward_v3.py`、`m1_h1_eq99x_pareto.py`、`m2_tolerance_and_lineshape.py`、`m3_h2_rin_speckle.py`、`m4_hardware_matrix.py`、`generate_figures_and_manifest_v3.py`、`REPRODUCE.md`）
- **结果与指纹封存目录**：`work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/`（`manifest_sha256.json` 校验通过 `60` 项只读冻结输入零改动）

| 核心产物路径（相对于仓库） | SHA-256 指纹 |
| --- | --- |
| `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/frozen_input_hashes.json` | `0e2ac98e3d2bd6898ffbac2c2c0c5e16c119af41ee33ce7dd04fb54bac73ad8e` |
| `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m1_h1_pareto_summary.json` | `a710b861f9c03a3b38d9ffe68424afb5df4c21a80e93d0b9d06ad0a7f6b0a0fd` |
| `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m1_h1_crlb_grid.csv` | `b15c5f0a67d8fde73414dc114bbb162540761498f19fa6d85f6e69495c2b4601` |
| `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m1_h1_mc_cases.csv` | `9e825c0787f53572e2379b33ccfe7e4899dfa60167b2cd5a2db32174df3b579c` |
| `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m2_tolerance_summary.json` | `fd74f26055fdc5d1951f12538f97fe1e52ea953bc9449d23599c0d8a328748b4` |
| `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m2_tolerance_all_cases.csv` | `c09255040948fe770bada74bbb6f88dbb881926efb3d6179b38f6fd6460215bd` |
| `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m2_rf_etalon_suppression.csv` | `675e9b5be546a3ded17d0e000afcfcf151136c765d7c5156fbee830d94b324bb` |
| `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m3_h2_rin_speckle_summary.json` | `86fefb6805bdf60b9f0fe6339157adb57b46df9318cd4460b9cf3c78ef267eaf` |
| `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m3_h2_mc_cases.csv` | `a208fd107d62fe5cc3e3547c20df32d2eb7a9d11a902ef7921f851a17bb08982` |
| `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m3_mmf_speckle_modes.csv` | `d9045c8e801c0c13c8ddedc188343aa2aaf00227addb1030bc8b911eb7f3212d` |
| `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m4_hardware_decision_matrix.json` | `99dd08a4ff7b299fc5513d0bb1178182a9de7cfe6948619381de9d450268a4d6` |
| `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m4_hardware_decision_matrix.csv` | `8cd8d5346255c7b46807ef54f69d4ad65d1f3043975de58fc09b28a32127fc7a` |
| `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m4_nuv300_cases.csv` | `20522a58a626499e8b3584e8fe17ab6b5c04f90d70eb21558091242c58eaabc1` |
| `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/figures/fig1_h1_eq99x_monochromator_pareto.png` | `672edff97e832e3153c598fb66e1f9db8678501ea4c1b4d8b890be374570ebbf` |
| `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/figures/fig2_wavelength_linewidth_tolerance.png` | `2192969af8b40bcfe3cd41816d363d23f39064398d0e1f739a5ce854a50cf92d` |
| `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/figures/fig3_lineshape_rf_etalon_leakage.png` | `657f74f26d851b3efce57e6e239b49b2670e9ff25b37d1c0da2ef92f0e0eb51d` |
| `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/figures/fig4_h2_rin_speckle_hardware_matrix.png` | `e6026b40211725136df8c52aaca064187c13c55b228c6c978946a69e41763806` |

- **关联前置报告**：
  - 多波长相移干涉 `_v2` 8 参耦合压力测试报告：`wiki/04_Experiments/Sparse_Wavelength_PhaseShift_8Param_Coupled_20261211_v2.md`
  - 多波长相移干涉 `_v1` 预研报告：`wiki/04_Experiments/Sparse_Wavelength_PhaseShift_Feasibility_20261211_v1.md`
