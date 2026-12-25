# 多波长相移干涉 阶段 A-v2 · 零紫外定标闭包、三角色隔离与阶段 B 冻结签字报告

## 核心结论速览

- **V1 亚 400 nm 预算与商用 SKU 核验通过（限 L2 模型与公开目录口径）：** 在 `200–400 nm` 相对 `200–1100 nm` 的样品面模型积分功率占比 `< 1e-4` 门禁下，使 `4b` 与 `5a` 双双达标（含滤光片 $-1\,\mathrm{nm}$ 蓝移、`5a` 中心 $\pm 5\,\mathrm{nm}$ 容差、谱翼与工程杂散光）的最低统一长通截止规格为 **405 nm / OD 4**（推荐 **405 nm / OD 5** 以扩大机械遮光旁路裕度至 $57.1\,\mathrm{nW}/\mathrm{mW}$）；同时证实机械滤光片旁路漏光必须严格低于 $3.7\times 10^{-5}$。剔除与 830 nm 间距冲突的 `Roithner RLT850-50MGS`（规格书典型 840 nm / 2.0 nm FWHM，与 `S83500MG` 典型间距仅 10 nm）后，严格按厂商目录波长区间（任意相邻最坏间距 $\ge 15\,\mathrm{nm}$）`5a` 可行最大通道数为 $K_{\max} = 9$（`K=10` 可行数为 0），而 `5a_K8_margin`（413 / 445 / 488 / 515 / 638 / 685 / 808 / 905 nm）仍严格合格（目录最坏相邻间距最小值 $17\,\mathrm{nm} \ge 15\,\mathrm{nm}$）。
- **V2 校准核零噪声闭合与不完美校准容差全部达标（L2 数值闭合）：** 修复原始 `calibrated.py` 在 $\mathrm{span} \le 1\,\mathrm{nm}$ 区间未细分子区间导致 Chebyshev 插值误差高达 $2.66\times 10^{-4}$ 的实质数值缺陷，以及 `solver.py` 公开残差重搜边界后，全 116 例最大积分加密差收敛至 $3.51\times 10^{-13}$。`T0-B` 基线（`4b` 8/8、`5a` 8/8）与 `T0-C2` 可溯源校准核（`4b` 8/8、`5a` 8/8）全部满足严格闭合阈值（$\max\text{-}\mathrm{8param} < 10^{-3}\,\mathrm{nm}$、$\max\text{-}\mathrm{5ROI} < 10^{-3}\,\mathrm{nm}$、加权复残差 $\mathrm{RMS} < 10^{-8}$ 且 TRF 接受，实测最坏 $\mathrm{RMS} \le 1.47\times 10^{-13}$）。`T0-C3` 有界不完美校准（`bounded_plus` / `bounded_minus`）四组共 32/32 全部通过几何容差门禁（$\lvert \Delta L_0 \rvert < 0.5\,\mathrm{nm}$、$\max\text{-}\mathrm{5ROI} < 1.0\,\mathrm{nm}$、零跳级；`4b` 最坏五区域误差 $0.0589\,\mathrm{nm}$，`5a` 最坏 $0.210\,\mathrm{nm}$）。
- **V2 单因子未校准消融明确定位失配主因：** 在 `T0-C1` 单因子未校准消融中，`4b` 的最大失配源为非对称双高斯像元 LSF（`shape`，$\max\text{-}\mathrm{5ROI} = 1.825\,\mathrm{nm}$），其次为长通截止边失配（`edge_or_extinction`，$\max\text{-}\mathrm{5ROI} = 0.998\,\mathrm{nm}$），最弱为复镀膜残差（`coating`，$\max\text{-}\mathrm{5ROI} = 0.220\,\mathrm{nm}$）；`5a` 的主系统偏差为五纵模加 1.5% Lorentzian 谱翼（`shape`，$\max\text{-}\mathrm{5ROI} = 6.639\,\mathrm{nm}$），而有限消光串扰（`edge_or_extinction`）在极端近界样本 ID 02 诱发 1 次跳级（$\Delta L_0 = -155.83\,\mathrm{nm}$，其余 7 例 $\max\text{-}\mathrm{5ROI} \le 0.625\,\mathrm{nm}$）。
- **V3 增强盲搜闭合全部 4 例 `same8` 归档失败并保留历史失败证据：** 在完全不接触真值、仅由公开边界 16 混合膜厚角点与公开残差阈值触发的增强盲搜下，A-v1 归档的 4 例 `same8` ID 02 失败（`4b/5a` × `RF off/on`）在 V2 中实现 **4/4 严格闭合**（$\max\text{-}\mathrm{5ROI} \le 8.01\times 10^{-12}\,\mathrm{nm}$、$\mathrm{RMS} \le 8.92\times 10^{-14}$），同时 A-v1 目录中原有 7/8 失败归档保持只读零变更。
- **V4 实质三角色隔离与阶段 B 签字协议冻结完成：** `observer.py`、`solver.py`、`scorer.py` 实现独立主种子、观测 NPZ 六字段白名单（彻底剔除 `opd_true_nm`）、真值承诺哈希前置绑定、运行期 `sys.addaudithook` 拒绝默认探针（6/6 断言通过）与内存单字节篡改拒收（4/4 拒收），`fit_seal.json` 分列 DE 预算用尽（116/116）与最终 TRF 接受（116/116）。阶段 B 冻结签字协议 `protocol_stage_b_frozen.json` 已固化全部口径（含 sasage 拍板的五区域外圈硬门槛 $\max\text{-}\mathrm{5ROI} \le 2.5\,\mathrm{nm}$ 与工程筛选档 $n = 48$，并明确声明 $n=48$ 零失败双侧 95% Wilson 上限为 `7.41%`，不宣称 $\le 5\%$ 关键失效率上限）。本轮未执行任何阶段 B Tier-1/2 蒙特卡洛批次。

### 术语与符号对照表

| 标记或符号 | 定义与口径说明 |
|---|---|
| `4b`、`5a` | 宽狭缝连续谱仪（公共 6 步 $154\,\mathrm{nm}$ PZT）、逐线 4 步串行 CW 二向色镜合束（每通道步进 $\lambda_k/4$） |
| `4b_K10`、`5a_K8_margin` | 本轮主验证波长设计：`4b` 10 通道（406–898 nm）、`5a` 8 通道零紫外裕度组（413–905 nm） |
| `same8` | 两路线同八波长控制组（413 / 450 / 515 / 638 / 660 / 685 / 808 / 850 nm），仅作算法对照，不作 `5a` 采购基线 |
| $L_0, \beta_x, \beta_y, \Delta Z_{\mathrm{arm}}$ | 中心空气腔长（名义 $100\,\mu\mathrm{m}$，搜索箱 $90\text{–}110\,\mu\mathrm{m}$）、双轴倾角、参考臂差 |
| `RF`、`LSF`、`OD` | 3 mm C79-80 参考平面窗上表面寄生反射、线扩展函数、滤光片阻带光密度（透射率 $10^{-\mathrm{OD}}$） |
| `T0-B` / `T0-C1` / `T0-C2` / `T0-C3` | RF 开启同模基线（`base`）/ 单因子未校准消融（`shape`, `edge_or_extinction`, `coating`）/ 可溯源校准核（`calibrated`）/ 有界不完美校准（`bounded_plus`, `bounded_minus`） |
| $\max\text{-}\mathrm{8param}$、$\max\text{-}\mathrm{5ROI}$ | 八参等效位移最大绝对误差（角度按 $250\,\mu\mathrm{m}$ 臂长正切换算，中心与参考臂按 nm 换算）、五区域局部腔长最大绝对误差 |
| $\mathrm{RMS}$、$q_{\mathrm{diff}}$ | 复残差实虚部分量加权均方根误差、主积分核与高阶复算核之间的复差峰值 $\max \lvert R_{\mathrm{pri}} - R_{\mathrm{ref}} \rvert$ |
| $t_{\mathrm{wall}}$、$\lambda_\star$ | 阶段 B 双轨对比共同墙时（标称 $1.0\,\mathrm{s}$）、波长轴尺度漂移支点波长（$650.0\,\mathrm{nm}$） |

---

## 1. V1：样品面亚 400 nm 功率预算与商用 CW SKU 核验

### 1.1 样品面亚 400 nm（200–400 vs 200–1100 nm）长通截止边与 OD 需求

依据 `v1_spectral.py` 在 `200–1100 nm` 精细均匀网格（180,001 点，步长 $0.005\,\mathrm{nm}$）上以复合 Simpson 积分计算样品入射面（末级滤光片与合束镜之后、样品反射之前）模型功率预算。入射参考功率固定为滤光片前 $P_{\mathrm{ref}} = 1.0\,\mathrm{mW}$。模型覆盖三类 `4b` 入射源（`legacy350_950`、`span200_1100`、`guard405_900`）、三类 `5a` 线型（`gaussian`、`multimode`、`catalog_wings`）叠加中心漂移 $\{-5, 0, +5\}\,\mathrm{nm}$ 与有限消光开关、长通滤光片截止边 $\{400, 405, 408\}\,\mathrm{nm}$、阻带 $\mathrm{OD} \in \{4, 5\}$、滤光片边缘蓝移 $\{0, -1\}\,\mathrm{nm}$，以及三档杂散光工况：

- **`clean`（理想无杂散光）：** 滤前带内杂散光系数 $0$，滤光片机械旁路漏光 $0$；
- **`engineering`（工程杂散光）：** 滤前亚 400 nm 杂散光比例 $10^{-3}$，滤光片机械旁路漏光 $3\times 10^{-5}$（对应 $30\,\mathrm{nW}/\mathrm{mW}$）；
- **`bypass_stress`（旁路失控压力）：** 滤前杂散光 $10^{-3}$，滤光片机械旁路漏光 $3\times 10^{-4}$（对应 $300\,\mathrm{nW}/\mathrm{mW}$）。

历史 350–950 nm 平坦源配 400 nm / OD 4 长通滤光片的复算结果为 $1.6445316\times 10^{-3}$，与 A-v1 归档值 $1.6445316\times 10^{-3}$ 完全一致。各截止边与 OD 组合的最坏亚 400 nm 功率占比（$f_P = P_{200\text{–}400} / P_{200\text{–}1100}$）及允许最大机械旁路漏光见下表（数据源：`uv_budget_summary.json`、`uv_budget_200_1100.csv`）。

| 路线与杂散光档 | 截止边 / OD | 最坏触发工况 | 亚 400 nm 绝对功率（$\mathrm{W}/\mathrm{mW}$） | 样品面总功率（$\mathrm{W}/\mathrm{mW}$） | 最坏亚 400 nm 占比 $f_P$ | 达标（$<10^{-4}$） | 允许最大总旁路漏光（$\mathrm{nW}/\mathrm{mW}$） |
|---|---|---|---:|---:|---:|---|---:|
| `4b` · `clean` | 400 nm / OD 4 | `legacy350_950`, 蓝移 $-1\,\mathrm{nm}$ | $2.390\times 10^{-6}$ | $8.726\times 10^{-4}$ | $2.739\times 10^{-3}$ | 否 | 0.0 |
| `4b` · `clean` | 400 nm / OD 5 | `legacy350_950`, 蓝移 $-1\,\mathrm{nm}$ | $2.384\times 10^{-6}$ | $8.725\times 10^{-4}$ | $2.732\times 10^{-3}$ | 否 | 0.0 |
| `4b` · `clean` | **405 nm / OD 4** | `span200_1100`, 蓝移 $-1\,\mathrm{nm}$ | $3.628\times 10^{-8}$ | $7.346\times 10^{-4}$ | **$4.939\times 10^{-5}$** | **是** | 37.18 |
| `4b` · `clean` | 405 nm / OD 5 | `legacy350_950`, 蓝移 $-1\,\mathrm{nm}$ | $2.194\times 10^{-8}$ | $8.643\times 10^{-4}$ | $2.539\times 10^{-5}$ | 是 | 64.50 |
| `4b` · `engineering` | **405 nm / OD 4** | `span200_1100`, 蓝移 $-1\,\mathrm{nm}$ | $6.644\times 10^{-8}$ | $7.346\times 10^{-4}$ | **$9.045\times 10^{-5}$** | **是** | 37.02 |
| `4b` · `engineering` | **405 nm / OD 5** | `span200_1100`, 蓝移 $-1\,\mathrm{nm}$ | $4.637\times 10^{-8}$ | $7.346\times 10^{-4}$ | **$6.312\times 10^{-5}$** | **是** | 57.09 |
| `4b` · `engineering` | 408 nm / OD 5 | `span200_1100`, 蓝移 $0\,\mathrm{nm}$ | $3.223\times 10^{-8}$ | $7.304\times 10^{-4}$ | $4.413\times 10^{-5}$ | 是 | 70.81 |
| `4b` · `bypass_stress` | 408 nm / OD 5 | `span200_1100`, 旁路 $300\,\mathrm{nW}$ | $3.022\times 10^{-7}$ | $7.306\times 10^{-4}$ | $4.137\times 10^{-4}$ | 否 | 70.81 |
| `5a` · `clean` | **400 nm / OD 4** | `catalog_wings`, $-5\,\mathrm{nm}$, 蓝移 $-1\,\mathrm{nm}$ | $2.233\times 10^{-11}$ | $8.157\times 10^{-4}$ | **$2.737\times 10^{-8}$** | **是** | 81.56 |
| `5a` · `clean` | 405 nm / OD 5 | `catalog_wings`, $-5\,\mathrm{nm}$, 蓝移 $-1\,\mathrm{nm}$ | $2.635\times 10^{-13}$ | $8.114\times 10^{-4}$ | $3.247\times 10^{-10}$ | 是 | 81.15 |
| `5a` · `engineering` | **400 nm / OD 4** | `catalog_wings`, $+5\,\mathrm{nm}$, 蓝移 $-1\,\mathrm{nm}$ | $3.725\times 10^{-8}$ | $8.119\times 10^{-4}$ | **$4.588\times 10^{-5}$** | **是** | 73.95 |
| `5a` · `engineering` | 405 nm / OD 5 | `catalog_wings`, $-5\,\mathrm{nm}$, 蓝移 $-1\,\mathrm{nm}$ | $3.007\times 10^{-8}$ | $8.090\times 10^{-4}$ | $3.717\times 10^{-5}$ | 是 | 80.83 |
| `5a` · `bypass_stress` | 408 nm / OD 5 | `catalog_wings`, $-5\,\mathrm{nm}$, 旁路 $300\,\mathrm{nW}$ | $3.000\times 10^{-7}$ | $7.731\times 10^{-4}$ | $3.881\times 10^{-4}$ | 否 | 77.27 |

关键工程判据：
- **最低统一滤光规格：** `4b` 采用 400 nm 长通时过渡带蓝翼直接落入 398–400 nm，导致即使升级到 OD 5 仍达 $2.73\times 10^{-3}$ 而无法达标；当截止边提升至 **405 nm / OD 4** 时，`4b` 与 `5a` 在 `clean` 与 `engineering` 档下首次双双满足 $f_P < 10^{-4}$。推荐基线采用 **405 nm / OD 5**（可将 `4b` 工程档 $f_P$ 由 $9.04\times 10^{-5}$ 降至 $6.31\times 10^{-5}$，允许机械旁路漏光上限由 $37.0\,\mathrm{nW}/\mathrm{mW}$ 增至 $57.1\,\mathrm{nW}/\mathrm{mW}$）。
- **机械旁路漏光红线：** 在 `bypass_stress`（$300\,\mathrm{nW}/\mathrm{mW}$ 绕过长通滤光片直达样品面）下，无论选用 408 nm 或 OD 5 均无法达标（$f_P \approx 3.88\times 10^{-4}\text{–}4.14\times 10^{-4}$）。因此硬件光路必须把绕过长通滤光片的机械杂散旁路控制在滤前入射总功率的 $3.7\times 10^{-5}$ 以下（采用 405 nm / OD 5 时低于 $5.7\times 10^{-5}$），并在 L3 实机阶段执行带检出限标定的样品面亚 400 nm 实测验证。

### 1.2 `Roithner RLT850-50MGS` 冲突核验与 `5a` 选波复核

核查 `cw_sku_evidence.csv` 全部 15 个商用 CW SKU 规格书参数：原名义 850 nm 条目 `Roithner RLT850-50MGS` 的厂商规格书波长区间为 `830–850 nm`、典型中心波长 `840 nm`、典型线宽 `2.0 nm FWHM`。该器件与 `Roithner S83500MG`（820–840 nm，名义 830 nm）之间的典型中心间距仅 `10 nm`（且最坏区间重叠 $-10\,\mathrm{nm}$），违背二向色镜合束最小中心间距 $15\,\mathrm{nm}$ 约束，故在本轮予以**正式剔除**。

剔除 `RLT850-50MGS` 后（余 14 个零紫外商用 SKU，均采用规格书核定设计档额定功率，如 515 nm `ams OSRAM PLT5 520DB_P` 为 10 mW、638 nm `RLT635-30MGS` 为 30 mW、830 nm `S83500MG` 为 500 mW、905 nm `AeroDIODE 905LD-1` 为 300 mW），在三种间距约束口径下穷举复算结果见下表（数据源：`cw_reoptimized.json`）：

| 间距约束口径 | 通道数 $K$ | 可行子集数 | 最优子集波长（nm） | 最坏配方最小 Fisher 特征值（核定目录功率权重） |
|---|---:|---:|---|---:|
| 名义中心间距 $\ge 15\,\mathrm{nm}$ | 8 | 833 | 413 / 450 / 488 / 515 / 638 / 660 / 785 / 808 | $2.767\times 10^{4}$ |
| 名义中心间距 $\ge 15\,\mathrm{nm}$ | 10 | 76 | 413 / 445 / 488 / 515 / 638 / 660 / 685 / 785 / 808 / 905 | $1.493\times 10^{4}$ |
| 统一 $\pm 5\,\mathrm{nm}$ 容差（名义距 $\ge 25\,\mathrm{nm}$） | 8 | 205 | 413 / 450 / 488 / 515 / 633 / 660 / 685 / 808 | $1.418\times 10^{4}$ |
| 统一 $\pm 5\,\mathrm{nm}$ 容差（名义距 $\ge 25\,\mathrm{nm}$） | 10 | 4 | 413 / 450 / 488 / 515 / 633 / 660 / 685 / 785 / 830 / 905 | $7.074\times 10^{3}$ |
| **严格厂商目录最坏区间间距 $\ge 15\,\mathrm{nm}$** | **8** | **100** | 413 / 445 / 488 / 515 / 638 / 685 / 785 / 905 | **$1.330\times 10^{4}$** |
| **严格厂商目录最坏区间间距 $\ge 15\,\mathrm{nm}$** | **10** | **0** | 无可行解（严格目录区间最大可行通道数 $K_{\max} = 9$，共 12 组） | — |
| 既有归档方案 `5a_K8_margin`（严格目录区间复核） | 8 | 合格 | 413 / 445 / 488 / 515 / 638 / 685 / 808 / 905 | $1.287\times 10^{4}$ |

复核结论：
- **`5a_K10` 在不经单机挑片筛选时不可行：** 剔除 `RLT850-50MGS` 后，严格目录最坏区间约束下 `K=10` 可行子集数降为 **0**，最大可免筛选实现的通道数为 $K_{\max} = 9$（12 个可行子集）。
- **`5a_K8_margin` 继续锁定为 `5a` 主方案：** `5a_K8_margin` 在剔除冲突 SKU 后不仅名义合格，且 7 处相邻厂商目录最坏区间间距依次为 `[20, 33, 17, 98, 27, 103, 84] nm`（最小值 $17\,\mathrm{nm} \ge 15\,\mathrm{nm}$），严格满足免筛选合束要求。注：`5a_K8_margin` 在核定目录功率权重下的 Fisher 分数由 A-v1 代理功率下的 $3.766\times 10^{4}$ 变为 $1.287\times 10^{4}$，原因在于真实目录中 515 nm（10 mW）与 905 nm（300 mW）存在 30:1 的额定功率悬殊，未经逐线衰减配平时拉低了均权总功率归一后的 515 nm 有效权重；阶段 B 轨 1 将以实际逐线衰减配平后的样品面功率为准。

![V1 样品面亚 400 nm 预算与商用 CW SKU 区间核验](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/figures/fig1_v1_uv_budget_and_sku.png)

---

## 2. V2：T0-C1 单因子消融、T0-C2 可溯源校准闭合与 T0-C3 不完美校准容差

### 2.1 中途发现的实质数值缺陷与隔离合规修复记录

接手断点审查既有脚本并完成首次全量评分后，发现两项实质缺陷（修复前全部证据保留于 `calibrated_pre_fix.py`、`solver_pre_fix.py`、`scores_summary_pre_fix.json` 与 `scores_cases_pre_fix.csv`）：

1. **`calibrated.py` 短谱窗 Chebyshev 子区间缺失缺陷：** 原 `segments(w, span, edge)` 仅在 `span > 1`（即 `5a__calibrated` 的 $\pm 6\,\mathrm{nm}$ 宽窗）时插入子区间断点，而对 `span = 0.95 nm`（全部 `4b` 场景、`5a__base`、`5a__edge_or_extinction`、`5a__coating` 与 `same8`）未拆分整个 $1.90\,\mathrm{nm}$ 区间，导致 28 点 Chebyshev 插值无法分辨 406 nm 处多回波腔条纹，产生高达 $2.66\times 10^{-4}$ 的积分加密差（$q_{\mathrm{diff}}$），令 `4b__calibrated`（1/8）、`4b__base`（1/8）与 `5a__base`（1/8）伪失败，并令 2 例已找到正确分支的 `same8` 因 $\mathrm{RMS} = 1.46\times 10^{-6} > 10^{-8}$ 未闭合。
   - **修复方案：** 在 `calibrated.py:segments` 中对通道中心 $\pm 1.05\,\mathrm{nm}$ 内任意子区间强制施加最大宽度 $\le 0.32\,\mathrm{nm}$ 的均匀细分。修复后全 116 例最大积分加密差由 $2.66\times 10^{-4}$ 骤降 9 个数量级至 **$3.51\times 10^{-13}$**。
2. **`solver.py` 预算缩减与公开残差重搜覆盖不全缺陷：** 原 `solver.py` 将常规预算降至 `de_population=56, de_steps=34`，且仅对 `calibrated` 单场景启用二次增强重搜，未覆盖 `base`、`same8` 与明显的跳级残差，且增强模式角点仅包含全低/全高膜厚而未覆盖混合高低膜厚角点，致使修复前 `5a__base__02`、`5a__coating__02`、`4b__same8_A__02` 与 `5a__same8_B__02` 发生跳级。
   - **修复方案：** 恢复常规预算至 A-v1 口径（`de_population=64, de_steps=45`）；在增强模式中加入纯由公开搜索箱 `[LO, HI]` 生成的全部 16 个混合高低膜厚角点；加入纯由**公开拟合残差**触发的确定性二次/三次增强重搜（零噪声同模场景阈值 $2\times 10^{-6}$，失配场景防跳级阈值 $0.05$，全程不接触任何真值）；新增 `--shard` 分片执行模式（每进程独立挂载未削弱的 `sys.addaudithook` 拒绝默认探针与单线程 BLAS）并在 `fit_seal.json` 中显式分列 DE 预算用尽与 TRF 接受统计。
   - **隔离完整性保全：** 修复过程完全未修改 `observer.py`、全部 232 份观测文件、`plan_public.json`、`calibration_public.json` 与 `scoring_only/truth_private.json`；由 `revise_capsule_v2.py` 在校验 `capsule_public_observer.json` 与 `observation_seal_observer.json` 原始指纹无变化的前提下更新 `capsule_public.json` 并重新执行全部 116 例盲拟合与独立评分。

### 2.2 全场景定量结果（修复后正式基线，数据源：`scores_summary.json`、`scores_cases.csv`）

| 路线 | 场景（模块） | 样本数 $n$ | 严格闭合（T0-C2） | 几何容差（T0-C3） | 跳级数 | TRF 接受 / DE 预算用尽 | 最大 $\lvert \Delta L_0 \rvert$（nm） | 最大八参误差（nm） | 最大五区域误差（nm） | 最大加权 $\mathrm{RMS}$ | 最大积分加密差 $q_{\mathrm{diff}}$ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `4b` | `base`（T0-B 基线） | 8 | **8/8** | **8/8** | 0 | 8/8 · 8/8 | $8.53\times 10^{-11}$ | $5.43\times 10^{-10}$ | $9.41\times 10^{-11}$ | $1.47\times 10^{-13}$ | $2.97\times 10^{-13}$ |
| `4b` | `shape`（T0-C1） | 8 | 0/8 | 4/8 | 0 | 8/8 · 8/8 | 1.814 | 5.173 | 1.825 | $1.96\times 10^{-3}$ | $3.09\times 10^{-13}$ |
| `4b` | `edge_or_extinction`（T0-C1） | 8 | 0/8 | 6/8 | 0 | 8/8 · 8/8 | 0.993 | 5.160 | 0.998 | $1.57\times 10^{-3}$ | $3.02\times 10^{-13}$ |
| `4b` | `coating`（T0-C1） | 8 | 0/8 | 8/8 | 0 | 8/8 · 8/8 | 0.217 | 1.286 | 0.220 | $5.15\times 10^{-4}$ | $2.95\times 10^{-13}$ |
| `4b` | **`calibrated`（T0-C2）** | 8 | **8/8** | **8/8** | 0 | 8/8 · 8/8 | **$1.14\times 10^{-10}$** | **$7.65\times 10^{-10}$** | **$1.16\times 10^{-10}$** | **$9.37\times 10^{-14}$** | $3.39\times 10^{-13}$ |
| `4b` | **`bounded_plus`（T0-C3）** | 8 | 0/8 | **8/8** | 0 | 8/8 · 8/8 | **0.0582** | 0.593 | **0.0584** | $6.64\times 10^{-5}$ | $3.48\times 10^{-13}$ |
| `4b` | **`bounded_minus`（T0-C3）** | 8 | 0/8 | **8/8** | 0 | 8/8 · 8/8 | **0.0587** | 0.600 | **0.0589** | $6.65\times 10^{-5}$ | $3.44\times 10^{-13}$ |
| `5a` | `base`（T0-B 基线） | 8 | **8/8** | **8/8** | 0 | 8/8 · 8/8 | $3.13\times 10^{-10}$ | $2.71\times 10^{-9}$ | $3.19\times 10^{-10}$ | $9.62\times 10^{-14}$ | $3.10\times 10^{-13}$ |
| `5a` | `shape`（T0-C1） | 8 | 0/8 | 1/8 | 0 | 8/8 · 8/8 | 6.639 | 23.789 | 6.639 | $2.04\times 10^{-2}$ | $3.11\times 10^{-13}$ |
| `5a` | `edge_or_extinction`（T0-C1） | 8 | 0/8 | 6/8 | 1 | 8/8 · 8/8 | 155.831 | 429.091 | 161.791 | $1.82\times 10^{-1}$ | $3.13\times 10^{-13}$ |
| `5a` | `coating`（T0-C1） | 8 | 0/8 | 8/8 | 0 | 8/8 · 8/8 | 0.168 | 0.950 | 0.170 | $4.51\times 10^{-4}$ | $3.09\times 10^{-13}$ |
| `5a` | **`calibrated`（T0-C2）** | 8 | **8/8** | **8/8** | 0 | 8/8 · 8/8 | **$7.11\times 10^{-11}$** | **$4.77\times 10^{-10}$** | **$8.72\times 10^{-11}$** | **$1.42\times 10^{-13}$** | $3.38\times 10^{-13}$ |
| `5a` | **`bounded_plus`（T0-C3）** | 8 | 0/8 | **8/8** | 0 | 8/8 · 8/8 | **0.202** | 1.510 | **0.210** | $3.86\times 10^{-4}$ | $3.51\times 10^{-13}$ |
| `5a` | **`bounded_minus`（T0-C3）** | 8 | 0/8 | **8/8** | 0 | 8/8 · 8/8 | **0.161** | 0.983 | **0.171** | $4.32\times 10^{-4}$ | $3.50\times 10^{-13}$ |

关键物理与门禁洞察：
- **T0-C1 单因子主导顺序：** `4b` 的单因子最大五区域误差由大到小为 `shape`（$1.825\,\mathrm{nm}$）$>$ `edge_or_extinction`（$0.998\,\mathrm{nm}$）$>$ `coating`（$0.220\,\mathrm{nm}$），证实像素盒卷积非对称 LSF 标定是 `4b` 架构的首要标定项。`5a` 的 `shape`（五纵模与 1.5% Lorentzian 翼）单因子即可造成 $6.639\,\mathrm{nm}$ 五区域误差与 $23.79\,\mathrm{nm}$ 膜厚误差；`edge_or_extinction`（30/35/40 dB 串扰）在 7 例常规/边界样本上造成 $\le 0.625\,\mathrm{nm}$ 五区域误差，但在极端近界样本 ID 02 上即使经历 3 次盲搜仍诱发 $-155.83\,\mathrm{nm}$ 跳级，说明 `5a` 的谱线实测形貌与通道消光矩阵标定缺一不可。
- **T0-C2 可溯源校准核零噪声闭合：** 将独立归档的可溯源标定表（`calibration_public.json` 与 `calibration_{4b,5a}_spectra.csv`）纳入求解核后，`4b` 与 `5a` 分别实现 **8/8 严格闭合**，误差从纳米级回落 10–11 个数量级至亚皮米级（$\max\text{-}\mathrm{5ROI} \le 1.16\times 10^{-10}\,\mathrm{nm}$，$\mathrm{RMS} \le 1.42\times 10^{-13}$），完全满足 Tier-0 数值闭合门禁。
- **T0-C3 有界不完美校准容差与极端近界触边提示：** 施加 $\pm 1\sigma$ 有界标定残差（线型次峰/模权重 $\pm 2\%$、镀膜复幅相 $\pm 0.2\%$、串扰矩阵 $\pm 2\,\mathrm{dB}$）后，`4b` 与 `5a` 全部 **32/32** 通过 T0-C3 几何门禁（$\lvert \Delta L_0 \rvert < 0.5\,\mathrm{nm}$、$\max\text{-}\mathrm{5ROI} < 1.0\,\mathrm{nm}$、零跳级，倾角最大误差 $\le 3.34\times 10^{-6\,\circ}$），远优于阶段 B 的 $2.5\,\mathrm{nm}$ 外圈门禁。需要如实说明的是：在 8 个测试样本中，ID 01 与 ID 02 的真值膜厚刻意设在距搜索箱边界仅 $0.15\,\mathrm{nm}$ 处，因此在不完美校准引发的 $0.13\text{–}0.33\,\mathrm{nm}$ 膜厚偏移下，这 2 个极端边界样本在 `bounded_plus/minus` 中会触及膜厚搜索箱（距界 $\le 0.05\,\mathrm{nm}$），而其余全部 **24/24** 内部样本（ID 00、03–07）均严格保持在箱内（距界 $> 0.05\,\mathrm{nm}$），同步满足阶段 B 全套联立门禁。

![V2 T0-C1 单因子消融与 T0-C2/C3 校准核闭合对比](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/figures/fig2_v2_c1_ablation_and_c2_c3_closure.png)

---

## 3. V3：`same8` 归档样本 ID 02 增强盲搜闭合诊断

针对 A-v1 中全部 4 例同模未闭合样本（`4b_same8__A__02`、`4b_same8__B__02`、`5a_same8__A__02`、`5a_same8__B__02`，均在 $L_0 = 109.985\,\mu\mathrm{m}$ 处落入 $\Delta L_0 = -401.7\,\mathrm{nm}$ 错条纹分支），本轮直接按 SHA-256 校验并无损复用 A-v1 原始观测 NPZ，在纯公开搜索箱与公开残差触发增强重搜（16 混合膜厚边界角点 + 上下腔长边界分层保护 + 确定性重搜）下独立求解，对比结果如下：

| 归档算例 | A-v1 原始状态（保留归档） | V2 修复前状态 | V2 修复后状态 | 修复后 $\max\text{-}\mathrm{5ROI}$（nm） | 修复后 $\max\text{-}\mathrm{8param}$（nm） | 修复后 $\mathrm{RMS}$ | 盲搜尝试次数与获胜来源 |
|---|---|---|---|---:|---:|---:|---|
| `4b__same8_A__02`（RF off） | 失败（$-401.7\,\mathrm{nm}$ 跳级） | 失败（$-401.7\,\mathrm{nm}$ 跳级） | **严格闭合** | $3.67\times 10^{-12}$ | $1.47\times 10^{-11}$ | $2.21\times 10^{-14}$ | 2 次 · `DE` |
| `4b__same8_B__02`（RF on） | 失败（$-401.7\,\mathrm{nm}$ 跳级） | 未闭合（$q_{\mathrm{diff}} = 1.38\times 10^{-5}$） | **严格闭合** | $6.30\times 10^{-12}$ | $8.16\times 10^{-12}$ | $8.92\times 10^{-14}$ | 1 次 · `DE` |
| `5a__same8_A__02`（RF off） | 失败（$-401.7\,\mathrm{nm}$ 跳级） | 未闭合（$q_{\mathrm{diff}} = 1.38\times 10^{-5}$） | **严格闭合** | $8.01\times 10^{-12}$ | $9.59\times 10^{-12}$ | $2.45\times 10^{-14}$ | 1 次 · `profile_edge_stratum` |
| `5a__same8_B__02`（RF on） | 失败（$-401.7\,\mathrm{nm}$ 跳级） | 失败（$-401.7\,\mathrm{nm}$ 跳级） | **严格闭合** | $4.30\times 10^{-12}$ | $4.89\times 10^{-12}$ | $8.29\times 10^{-14}$ | 2 次 · `DE_edge_stratum` |

结果证实 A-v1 中 `same8` ID 02 的 4 例失败确系常规搜索预算与边界覆盖不足导致的优化错分支，而非前向物理模型不可辨识；增强盲搜完全依据公开信息实现 **4/4 严格闭合**，且 A-v1 目录中原有的 7/8 归档记录保持只读完整可追溯。

![V2 数值核修复对比与 V3 same8 ID 02 增强盲搜闭合](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/figures/fig3_v2_fix_and_v3_same8_diagnostic.png)

---

## 4. V4：实质三角色隔离、防篡改与 DE/TRF 终态分列审计

本轮针对条目 39 指出的“仅凭目录命名不足以证明三角色实质隔离”，落地了全链路密码学封存与运行期能力审计机制（数据源：`role_isolation_and_tamper.json`、`fits/isolation_probe.json`、`fits/fit_seal.json`、`observation_seal.json`）：

- **独立随机主种子：** `observer.py` 使用独立私有主种子 `OBS_MASTER_SEED = 473569108`（且永不被 `solver.py` 导入），`solver.py` 使用独立主种子 `SOLVER_MASTER_SEED = 28662059`，彻底切断种子派生关联。
- **观测白名单与真值承诺前置绑定：** 全部 116 份 `observations/*.npz` 经 `solver.py` 与 `scorer.py` 双端断言严格等于六字段白名单 `{"wave_nm", "r_hat", "sigma_r", "frames_e", "opd_nom_nm", "cross_cal_e"}`，彻底剔除 `opd_true_nm`。`scoring_only/truth_private.json` 的摘要 `truth_commitment_sha256`（`6c85f0f9...99c43`）在盲拟合开始前即已锁定写入 `observation_seal_observer.json` 与 `observation_seal.json`。
- **运行期拒绝默认审计钩子（`sys.addaudithook`）：** `solver.py` 在读取任何观测前安装拒绝默认钩子，禁止导入 `observer`/`observe`/`scorer`、禁止外部子进程/网络/动态库加载、禁止写入 `fits/` 以外路径、禁止读取白名单外任何文件。运行期主动探针 `isolation_probe.json` 记录：`public_plan = allowed`，而 `private_truth`、`historical_truth`、`observer_source`、`scorer_source`、`observer_import` 五项私有目标全部 `denied`（触发 `PermissionError`）。
- **先验封后开封与单字节篡改拒收：** `scorer.py` 严格按 `["code/environment/frozen", "observations/fit", "truth commitment", "open truth", "score"]` 次序执行，并通过四组内存单字节翻转测试（`observation`、`fit`、`truth`、`plan` 均验证原件接受、单字节翻转拒收）。
- **DE 预算终态与 TRF 接受状态分列：** `fit_seal.json` 显式汇总全部 116 例状态：`de_budget_exhausted_all_count = 116/116`、`trf_accepted_count = 116/116`、`multi_attempt_restarts_count = 6/116`（分别是 `4b__calibrated__06`、`4b__same8_A__02`、`5a__base__02`、`5a__edge_or_extinction__02`、`5a__coating__02`、`5a__same8_B__02`）、全量最大积分加密差 `max_refinement_peak = 3.507e-13`。
- **边界诚实声明：** Python 进程审计钩子约束的是 `solver.py` 进程内的能力隔离；本机操作系统账号与管理员权限由运行环境共享，因此本证明属于软件进程与密码学可追溯封存级隔离，不等同于独立硬件安全域。

![V4 三角色隔离审计与阶段 B 工程筛选样本量 Wilson 曲线](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/figures/fig4_v4_isolation_and_stage_b_power.png)

---

## 5. 阶段 B 冻结签字协议（对应 `protocol_stage_b_frozen.json`）

本节与机器可读冻结协议文件 `work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/protocol_stage_b_frozen.json`（SHA-256: `d1020176e20ccbab5f93fae85d874662a2fc16d605c14c4bdf0201fb065f2156`）一一对应，完整固化 sasage 已拍板的全部口径及审核专家条目 39 的全部执行前冻结条款。**在获得复审放行与 sasage 明确签字授权前，严禁启动正式阶段 B Tier-1/2 蒙特卡洛计算。**

### 5.1 波段、膜堆、材料口径与公开搜索箱

- **严格零紫外波段与样品面门禁：** `4b` 工作波段 `405–900 nm`（主方案 `4b_K10`：406 / 409 / 414 / 464 / 475 / 659 / 670 / 890 / 894 / 898 nm）；`5a` 最小名义中心 $\ge 413\,\mathrm{nm}$（主方案 `5a_K8_margin`：413 / 445 / 488 / 515 / 638 / 685 / 808 / 905 nm，已剔除 `RLT850-50MGS`，严格目录相邻间距 $\ge 17\,\mathrm{nm}$）；`same8` 仅作同波长算法控制对照。样品面亚 400 nm（200–400 vs 200–1100 nm）模型积分功率占比硬上限为 $f_P < 10^{-4}$，最低统一滤光规格 405 nm / OD 4（推荐 405 nm / OD 5），机械旁路漏光上限 $< 3.7\times 10^{-5}$。
- **膜堆与口径 II：** 仅 4 层 `PMMA / PSS / SOC / TiO2 / Cu`（8 参：$L_0, \beta_x, \beta_y, d_{\mathrm{PMMA}}, d_{\mathrm{PSS}}, d_{\mathrm{SOC}}, d_{\mathrm{TiO2}}, \Delta Z_{\mathrm{arm}}$，不含 BARC）。材料口径 II：Sultanova PMMA（约 437 nm 以下为公式外推）、3 mm Corning 7980 代理 C79-80 窗、Johnson–Christy Cu、Siefke ALD $\mathrm{TiO_2}$、冻结 PSS/SOC 代理、Hamamatsu S1337-16BQ。
- **几何与搜索箱：** 中心名义腔长 $L_0 = 100\,\mu\mathrm{m}$，公开搜索箱 $L_0 \in [90, 110]\,\mu\mathrm{m}$、$\beta_x, \beta_y \in [-0.0155^\circ, +0.0155^\circ]$、$d_{\mathrm{PMMA}} \in [10, 95]\,\mathrm{nm}$、$d_{\mathrm{PSS}} \in [1, 25]\,\mathrm{nm}$、$d_{\mathrm{SOC}} \in [15, 80]\,\mathrm{nm}$、$d_{\mathrm{TiO2}} \in [12, 85]\,\mathrm{nm}$、$\Delta Z_{\mathrm{arm}} \in [-10, +10]\,\mu\mathrm{m}$。五区域中心坐标为 $(0,0)$ 及 $(\pm 250, 0)\,\mu\mathrm{m}$、$(0, \pm 250)\,\mu\mathrm{m}$，圆形 ROI 半径 $100\,\mu\mathrm{m}$（单 ROI 面积 $A_{\mathrm{ROI}} = \pi \times 10^{-8}\,\mathrm{m}^2$），局部腔长 $L_i = L_0 + x_i\tan\beta_x + y_i\tan\beta_y$。

### 5.2 双轨对比协议与共同墙时 $t_{\mathrm{wall}}$ 开销

| 对比轨道 | 参考面与匹配量 | 匹配容差与失配处置 | 共同墙时 $t_{\mathrm{wall}} = 1.0\,\mathrm{s}$ 时序与硬件开销 |
|---|---|---|---|
| **轨 1：样品面等照度/曝光整链轨** | 末级滤光片与合束镜之后、样品入射面之前；在 `200–1100 nm` 积分域与 5 个 $100\,\mu\mathrm{m}$ 圆形 ROI 上匹配 $t_{\mathrm{wall}}$ 内时平均总辐照度 $E_{\mathrm{sample}}$（等价总辐照量 $H_{\mathrm{sample}} = E_{\mathrm{sample}} t_{\mathrm{wall}}$） | 仿真精确归一容差 $\le 10^{-6}$；实测或灵敏度审计匹配容差 $\pm 1.0\%$。超容差标记 `irradiance_mismatch_disqualified`，不得进入主对照结论，仅附敏感性表 | **`4b`（并行 6 步）：** $t_{\mathrm{wall}} = 6(t_{\mathrm{exp},4b} + t_{\mathrm{pzt},4b} + t_{\mathrm{readout},4b} + t_{\mathrm{oh},4b})$，全链计入光源辐亮度、展度、狭缝/光栅效率、像元 LSF、满阱 $N_{\mathrm{FW}}$、转换增益、暗电流、读出噪声与帧间开销；超满阱记 `saturation_failure`。<br>**`5a`（串行 $K \times 4$ 步）：** $t_{\mathrm{wall}} = \sum_{k=1}^{K} [t_{\mathrm{switch},k} + t_{\mathrm{blank},k} + 4(t_{\mathrm{exp},5a,k} + t_{\mathrm{pzt},5a} + t_{\mathrm{tia/adc},5a} + t_{\mathrm{oh},5a})]$，全链计入逐线额定/衰减功率、合束损耗、消光串扰、开关/灭光/PZT 建稳、TIA 带宽热散粒噪声与 24-bit ADC 动态范围；削顶记 `saturation_failure`。 |
| **轨 2：有效调制电子数/协方差算法轨** | 解调复观测 $\hat r_{i,k}$ 所在电子/复平面；单 ROI 单通道有效调制电子数 $N_{\mathrm{mod},i,k} = \lvert C_{i,k} \rvert \mathcal{R}(\lambda_k)\Delta t_k / q_e$ 与解调实虚协方差 $\Sigma_{i,k}$ | 同波长对照（`same8`）：逐 ROI 逐通道匹配 $N_{\mathrm{mod},i,k}$ 与 $\mathrm{tr}(\Sigma_{i,k})$，容差 $\le 0.5\%$；异 $K$/异波长主对照（`4b_K10` vs `5a_K8_margin`）：匹配单 ROI 总有效调制电子数 $\sum_k N_{\mathrm{mod},i,k}$（主）与总逆方差预算 $\sum_k \mathrm{tr}(\Sigma_{i,k}^{-1})$（次），容差 $\le 1.0\%$。超差、$\kappa(M_k) > 3.0$ 或缺道标记 `track2_mismatch_or_missing_channel` 并保留在分母 | 剔除前端硬件采集不对称后，在等解调信息量下独立评估 PZT 解调与八参反演条件数差异 |

### 5.3 自由空间及 F1 / F3 / F4 光纤散斑四维相关核

- **冻结构型标签：** `FS`（自由空间无光纤基线）、`F1`（单模/保偏光纤无搅拌）、`F3`（多模光纤 + 机械/压电模式搅拌）、`F4`（多模光纤 + 曝光内高速搅拌及波长/偏振分集）。运行前冻结接线映射、光纤芯径/NA/长度、开关与搅拌时序及标定序列哈希。
- **物理量、分母与去双计：** 散斑作用于归一化复干涉场的乘性因子 $1 + \delta s$；复散斑残余百分比以无散斑交叉调制项幅值为分母（强度对比度以无散斑直流均值为分母），与泊松光子散粒噪声及探测器读出噪声严格分离建模，严禁静态项或帧/时间项双计。
- **四维相关核（$\mathrm{ROI} \times \text{波长} \times \text{PZT 帧} \times \text{时间}$）：**
  $$C^{(f)}_{ij}(k,l,m,n,t,t') = C^{(f)}_{\mathrm{static},ij}(k,l) + C^{(f)}_{\mathrm{ROI},ij}\, C^{(f)}_\lambda(k,l)\, C^{(f)}_{\mathrm{frame}}(m,n)\, C^{(f)}_t(t,t')$$
  静态项在单次试样测量内跨 PZT 帧共享（不随帧步进平均衰减）；动态项按标定的有效独立模式数 $M_{\mathrm{eff}}$ 与相关尺度（$\rho_{\mathrm{ROI}}, \Delta\lambda_c, \rho_{\mathrm{frame}}, \tau_c$）衰减。执行前强制校验协方差矩阵正半定性（$\lambda_{\min}(C) \ge -10^{-12}$，违背即终止并标记 `protocol_invalid_kernel`）并记录可分离 Kronecker 近似的相对 Frobenius 残差。
- **描述性敏感性档：** 冻结 `0%`、`1%`、`3%` 三档残余散斑敏感性扫描。

### 5.4 波长漂移模型与继承物理扰动档位

- **波长漂移参数化与支点波长：**
  $$\delta\lambda_k(m,t) = a(t) + b(t)(\lambda_k - \lambda_\star) + c(t)(\lambda_k - \lambda_\star)^2 + \epsilon_k(t) + \eta_{k,m}$$
  其中支点波长冻结为 $\lambda_\star = 650.0\,\mathrm{nm}$，规格幅值档位为 $\delta_{\mathrm{spec}} \in \{\pm 1, \pm 2, \pm 5\}\,\mathrm{pm}$（在 $L_0 = 100\,\mu\mathrm{m}$、$\lambda = 400\,\mathrm{nm}$ 处对应一阶中心腔长误差量级 `0.25 / 0.50 / 1.25 nm`）。线性轴尺度项 $b$ 在波段端点（$405\,\mathrm{nm}$ / $905\,\mathrm{nm}$）标定为 $\lvert b \cdot (905 - 650)\rvert = \delta_{\mathrm{spec}}$；通道独立零均值项 $\epsilon_k$ 独立抽取自截断正态 $\mathcal{N}(0, (\delta_{\mathrm{spec}}/2)^2)\big\rvert_{[-\delta_{\mathrm{spec}}, +\delta_{\mathrm{spec}}]}$ 后以等权 $1/K$ 中心化（$\sum_{k=1}^K \epsilon_k = 0$）；四种模式分别为加性共模、轴尺度、通道独立零均值与联合漂移，并分别记录 `4b` 帧内并行共享/帧间演化与 `5a` 串行逐线逐帧时轨。
- **继承物理扰动与 15 路命名独立随机子流：** 严格继承自 `work/02_analysis_code/sparse_wavelength_phase_shift_20261214_v4/blind_solver_v4.py:139–178` 与 `stage2_noise_generator.py:34–46`，按 `[Tier1_typical, Tier2_spec, Tier3_stress]` 冻结：`B1b` 膜折射率/消光系数 `[(0.5%, 1e-4), (1%, 3e-4), (5%, 1e-3)]`、`E2` 反射率色散损耗 `[0.2%, 0.5%, 1.5%]`、`B3` 空气折射率 `[1, 3, 10] ppm`（含 `common_air`/`cav_only`/`independent`）、`D1` ROI 对准 `[(1 um, 0.1%, 0.1°), (3 um, 0.3%, 0.3°), (10 um, 1%, 1°)]`、`B2` 微振动/热漂移（`B2a` 腔长 `[(0.2, 0.1), (0.5, 0.3), (2.0, 1.0)] nm`，`B2b` 倾角 `[(2e-4, 1e-4), (5e-4, 3e-4), (2e-3, 1e-3)] deg`）、RF 窗温漂/厚度 `[0.05, 0.15, 0.50] K` 与 `[5, 15, 50] nm`、PZT 尺度/抖动/二次迟滞/对数蠕变，由固定主种子派生 15 路独立命名 RNG 子流。

### 5.5 硬门槛、全失败分母保留与工程筛选样本量 $n = 48$（sasage 已拍板）

- **联立硬门禁（须同时满足）：**
  1. 中心腔长绝对误差 $\lvert \Delta L_0 \rvert < 1.0\,\mathrm{nm}$；
  2. 双轴倾角最大绝对误差 $\max(\lvert \Delta \beta_x \rvert, \lvert \Delta \beta_y \rvert) < 0.002^\circ$；
  3. 零膜厚触边：全部 4 层膜厚拟合值距公开搜索箱上下边界均严格 $> 0.05\,\mathrm{nm}$；
  4. **五区域外圈硬门槛（sasage 拍板）：** $\max\text{-}\mathrm{5ROI} \le 2.5\,\mathrm{nm}$；
  5. 最终 TRF 接受且无任何关键失败事件。
- **全失败并集保留在预定分母：** 跳级（$\lvert \Delta L_0 \rvert > 100\,\mathrm{nm}$）、触边（膜厚距界 $\le 0.05\,\mathrm{nm}$）、探测器/ADC 饱和、缺道、优化回退、预算耗尽无解、标定/正半定无效、数据损坏或轨道失配**全部保留在预定分母 $n = 48$ 内，严禁剔除或替换**；同时单列 DE 预算用尽但最终 TRF 接受并达标的审计计数。
- **独立底层样本量 $n = 48$ 与 Wilson 95% 边界强制声明（sasage 拍板）：**
  - 冻结采用**工程筛选档 $n = 48$** 独立底层物理试样（ID `00`–`47`，分四层抽样：常规内部层 16 例、近腔长/近膜厚边界层 12 例、大倾角与大参考臂压力层 10 例、强弱条件数配方极值层 10 例）；重复噪声抽样仅用于试样内方差评估，绝不扩大分母 $n = 48$。
  - 双侧 95% Wilson 精确基准：达 80% 下限需至少 `44/48` 通过（`[80.45%, 96.73%]`），达 70% 下限需至少 `40/48` 通过（`[70.42%, 91.30%]`）；**即使实现零失败（0/48），双侧 95% Wilson 上限仍为 `7.41%`（精确 `7.4052%`）**。
  - **强制适用边界声明：** 本 $n = 48$ 工程筛选档**仅用于 L2 双路线工程对比与红线摸底，明确不宣称关键失效率上限 $\le 5\%$**（若需满足 $\le 5\%$ 关键失效率上限，须至少升级至 $n \ge 73$ 零失败［上限 `4.99%`］或正式认证参考档 $n = 96$ 零失败［上限 `3.85%`］）。
- **配对统计与多重性控制：** 两路线按底层试样 ID `00`–`47` 一一配对，共享物理试样与环境潜变量轨迹、独立生成各架构观测噪声。报告逐 ID 胜负列联表（精确 McNemar 检验）、配对差值中位数与 Q95，以及按底层试样层内有放回重抽样（$B = 10{,}000$ 次、固定种子、抽样单元为底层试样 ID）的分层 bootstrap 95% 配对置信区间。主确认终点族限定为轨 1 典型档与联合规格压力档的 `4b_K10` vs `5a_K8_margin` 联合硬门禁通过率配对差，采用 Holm–Bonferroni 校正（$\alpha_{\mathrm{FWER}} = 0.05$）；轨 2、单因子漂移/散斑扫描、`same8` 对照及含先验 MAP 次协议均明确标注为探索性分析，不作确认性统计推断。

---

## 6. 模型边界与未验证项

- **验证等级限定为 L2：** 本轮全部定量结论属于 L2 数值基准与模型内部一致性证据，覆盖冻结口径 II 材料、标量 13 路 TMM 与圆形 ROI 近似、4 层无 BARC 膜系及 8 个模型底层样本；不包含真实硬件实机 L3 精度或量产批次认证。
- **材料与器件模型外推边界：** Sultanova PMMA 色散在约 $437\,\mathrm{nm}$ 以下为公式外推，PSS 与 SOC 仍采用冻结代理光学常数。`calibration_{4b,5a}_spectra.csv` 属于可溯源合成标定表（已显式标记 `synthetic_calibration: true`），真实 4b 光栅像元 LSF、实际长通滤光片斜入射/偏振/温漂过渡带、真实 5a 半导体激光纵模演化/跳模/消光矩阵、真实 3 mm 窗镀膜复反射系数与样品面亚 400 nm 实测检出限均需在 L3 硬件阶段逐台实测。
- **极端近界触边敏感性：** 如第 2.2 节所示，当真实膜厚位于距搜索箱边界仅 $0.15\,\mathrm{nm}$ 处时，即使很小的标定残差（T0-C3 `bounded_plus/minus`）亦会引起膜厚拟合值触边；阶段 B 分层抽样中需关注近界层的触边率并严格将其计入分母。
- **阶段 B 未启动：** 本轮严格止步于阶段 A-v2 收尾与阶段 B 冻结签字协议定稿，未运行任何 Tier-1/2 蒙特卡洛仿真批次。
- **历史警告说明：** 冻结上游材料插值在 SciPy 1.13.1 `PchipInterpolator` 上存在已知内部除法溢出 `RuntimeWarning`，本轮全部数值输出均经有限值与高精度闭合验证，不受影响。

---

## 7. 产物、复现索引与待主控合并的共享 Wiki 登记草案

### 7.1 核心交付产物索引

- **代码目录：** `work/02_analysis_code/visnir_zero_uv_tier0_v2_20261222/`（含 16 份 Python 脚本与独立复现说明 [REPRODUCE.md](../../work/02_analysis_code/visnir_zero_uv_tier0_v2_20261222/REPRODUCE.md)，无 `__pycache__`）。
- **数据与封存目录：** `work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/`：
  - 冻结基线前后快照：[scientific_frozen_inputs.json](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/scientific_frozen_inputs.json)（确认旧 942 项、A-v1 473 项、条目 39 附件与 3 份共享 Wiki 前后零变更）；
  - V1 证据：[uv_budget_summary.json](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/uv_budget_summary.json)、[uv_budget_200_1100.csv](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/uv_budget_200_1100.csv)、[cw_sku_evidence.csv](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/cw_sku_evidence.csv)、[cw_reoptimized.json](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/cw_reoptimized.json)；
  - 三角色封存与评分：[capsule_public_observer.json](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/capsule_public_observer.json)、[observation_seal_observer.json](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/observation_seal_observer.json)、[capsule_public.json](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/capsule_public.json)、[observation_seal.json](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/observation_seal.json)、[fit_seal.json](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/fits/fit_seal.json)、[isolation_probe.json](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/fits/isolation_probe.json)、[scores_summary.json](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/scores_summary.json)、[scores_cases.csv](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/scores_cases.csv)、[role_isolation_and_tamper.json](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/role_isolation_and_tamper.json)；
  - 修复前对比审计留痕：[scores_summary_pre_fix.json](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/scores_summary_pre_fix.json)、[scores_cases_pre_fix.csv](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/scores_cases_pre_fix.csv)；
  - 阶段 B 冻结签字协议：[protocol_stage_b_frozen.json](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/protocol_stage_b_frozen.json)；
  - 全量产物校验清单：[manifest_sha256.json](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/manifest_sha256.json)。
- **300 dpi 科研图件：**
  - 图 1：[fig1_v1_uv_budget_and_sku.png](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/figures/fig1_v1_uv_budget_and_sku.png)
  - 图 2：[fig2_v2_c1_ablation_and_c2_c3_closure.png](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/figures/fig2_v2_c1_ablation_and_c2_c3_closure.png)
  - 图 3：[fig3_v2_fix_and_v3_same8_diagnostic.png](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/figures/fig3_v2_fix_and_v3_same8_diagnostic.png)
  - 图 4：[fig4_v4_isolation_and_stage_b_power.png](../../work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/figures/fig4_v4_isolation_and_stage_b_power.png)

### 7.2 待主控合并的共享 Wiki 索引草案（本轮未修改任何共享 Wiki 文件）

以下草案供主控独立复核并按权限统一合并至 `wiki/log.md`、`wiki/sources.md` 与 `wiki/05_CodeNotes/Analysis_Code_Function_Index.md`（同时保留此前 A-v1 第 7 节待合并勘误项）：

- **拟追加至 `wiki/log.md`：**
  > `2026-12-22` · 多波长相移干涉 阶段 A-v2 收尾（`visnir_zero_uv_tier0_v2_20261222`）：完成 V1 样品面 200–400 vs 200–1100 nm 亚 400 nm 预算（最低统一滤光 405 nm / OD 4，推荐 OD 5，旁路漏光 $<3.7\times 10^{-5}$）与剔除 `RLT850-50MGS` 后 `5a` 商用库重算（严格目录区间 `K=10` 可行数 0、$K_{\max}=9$、`5a_K8_margin` 仍合格）；修复 `calibrated.py` 短窗子区间插值与 `solver.py` 公开残差重搜后，全 116 例最大积分加密差 $3.51\times 10^{-13}$、`T0-B` 与 `T0-C2` 校准核双路线 8/8 严格闭合、`T0-C3` 有界不完美校准 32/32 几何通过、V3 `same8` ID 02 4/4 闭合且保留 A-v1 历史 7/8 归档；完成三角色运行期审计钩子与单字节篡改验证，定稿阶段 B 冻结签字协议 `protocol_stage_b_frozen.json`（$\max\text{-}\mathrm{5ROI} \le 2.5\,\mathrm{nm}$、工程筛选档 $n=48$、零失败 Wilson 上限 7.41%，不宣称 $\le 5\%$ 上限）。报告见 `wiki/04_Experiments/VisNIR_ZeroUV_Tier0_V2_Signoff_20261222.md`；旧 942 项与 A-v1 473 项冻结基线均 0 变更；未启动阶段 B Tier-1/2。
- **拟追加至 `wiki/sources.md`：**
  > `work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/` 与 `wiki/04_Experiments/VisNIR_ZeroUV_Tier0_V2_Signoff_20261222.md`：多波长相移干涉 阶段 A-v2 零紫外样品面预算、商用 CW SKU 区间复核、T0-C1/C2/C3 校准消融与闭合、三角色隔离封存验证及阶段 B 冻结签字协议（`protocol_stage_b_frozen.json`）来源；产物指纹见同目录 `manifest_sha256.json`。
- **拟追加至 `wiki/05_CodeNotes/Analysis_Code_Function_Index.md`（逐文件条目）：**

| 脚本路径（均位于 `work/02_analysis_code/visnir_zero_uv_tier0_v2_20261222/`） | 核心功能与接口 | 输入与输出 | 依赖 | 版本与验证状态 |
|---|---|---|---|---|
| `public.py` | 冻结公开光学模型、标定线型/串扰/镀膜函数与路径常量；供各角色导入 | 读上游 A-v1 `common.py` 与冻结材料；无独立文件写入 | NumPy、SciPy、A-v1 `common` | v2，L2 校验通过 |
| `seal.py` | 角色胶囊、历史 942+473 项冻结前后快照与全封存校验；CLI `before`/`after` | 读旧/A-v1 清单与附件；写 `scientific_frozen_inputs.json`、`capsule_public.json` | hashlib、NumPy、SciPy | v2，L2 校验通过 |
| `v1_spectral.py` | V1 样品面 200–1100 nm 亚 400 nm 预算、剔除 RLT850 后商用库穷举重选与共享勘误位置核查 | 读 A-v1 设计库与共享 Wiki（只读）；写 `uv_budget_*`、`cw_sku_evidence.csv`、`cw_reoptimized.json` | NumPy、SciPy、A-v1 `design` | v2，L2 数值验证 |
| `observer.py` | 独立观测者进程：复合 Simpson 生成 116 例原始帧、六字段白名单 NPZ 与真值承诺封存 | 读 A-v1 设计与真值，独立 `OBS_MASTER_SEED`；写 `observations/`、`scoring_only/truth_private.json`、`observation_seal.json` | NumPy、SciPy、`seal` | v2，最大细化差 $2.14\times 10^{-11}$ |
| `calibrated.py` | 独立 Gauss–Legendre + Chebyshev 子区间（中心 $\pm 1.05\,\mathrm{nm}$ 内 $\le 0.32\,\mathrm{nm}$）复 RF 响应核 | 读公开标定参数与观测网格；输出 `Response.evaluate` 复预测 | NumPy、SciPy、`public` | v2-rev2，全 116 例 $q_{\mathrm{diff}} \le 3.51\times 10^{-13}$ |
| `solver.py` | 盲求解器进程：安装 `sys.addaudithook` 拒绝默认探针、DE+TRF 多起点与公开残差重搜；支持 `--shard i/N` 与 `--seal` | 仅白名单只读 `observations/*.npz` 与公开计划/标定；写 `fits/*.json`、`isolation_probe.json`、`fit_seal.json` | NumPy、SciPy、`calibrated` | v2-rev2，116/116 TRF 接受，6/6 隔离探针通过 |
| `scorer.py` | 独立评分进程：先校验全部封存与 4 项内存单字节篡改，再开封真值计算逐例与逐通道评分 | 读 `observation_seal.json`、`fit_seal.json`、`truth_private.json`；写 `scores_*.{csv,json}`、`role_isolation_and_tamper.json` | NumPy、`seal` | v2，116 例 / 5200 通道全检通过 |
| `revise_capsule.py` | 首次修订胶囊脚本：无损保留观测者原始 `capsule_public_observer.json` 与 `observation_seal_observer.json` | 读初始胶囊与 `*_initial.py`；更新 `capsule_public.json` 与 `observation_seal.json` | `public`、`seal` | v2-rev1，已归档验证 |
| `revise_capsule_v2.py` | 二次修订胶囊脚本：在验证观测者原始封存 0 变更前提下绑定修复后的 `calibrated.py`/`solver.py` | 读观测者原始封存；更新 `capsule_public.json` 与 `observation_seal.json` | `public`、`seal` | v2-rev2，L2 校验通过 |
| `build_protocol_stage_b.py` | 生成并自检阶段 B 冻结签字协议与双侧 95% Wilson 基准 | 无外部私有输入；写 `protocol_stage_b_frozen.json` | `public`、math | v2，Wilson 数值断言通过 |
| `publish_v2.py` | 生成 4 幅 300 dpi 科研图件、执行终检快照并封存自检 `manifest_sha256.json`；支持 `--figures-only`/`--seal-only` | 读 V1–V4 输出与正式报告；写 `figures/*.png`、`manifest_sha256.json` | Matplotlib、Pillow、`seal` | v2，300 dpi + 0 偏差自检通过 |
| `solver_initial.py` / `seal_initial.py` / `scorer_initial.py` / `calibrated_pre_fix.py` / `solver_pre_fix.py` | 历史版本只读留痕（首次胶囊前版本与数值核/搜索修复前版本），用于完整审计对比 | 仅作只读对比审计，不作为当前主运行入口 | 同对应主模块 | 历史留痕，L1 语法检查通过 |
