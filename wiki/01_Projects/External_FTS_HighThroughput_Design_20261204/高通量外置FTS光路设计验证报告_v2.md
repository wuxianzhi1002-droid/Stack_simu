# 高通量外置五路 FTS 柯勒照明与无碰撞三维迈克尔逊光路设计验证报告（`_v2`）

> **版本说明**：本报告对应在隔离目录 `work/02_analysis_code/external_fts_high_throughput_optiland_20261208_v2/` 与 `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/` 完成的 `_v2` 三维无碰撞光路重构与全链路实体审计交付；冻结 `_v1` 目录（`external_fts_high_throughput_optiland_20261204_v1`）及其历史基线保持零改动。
>
> **辐射口径勘误与 `_v3` 补充说明（2026-12-08）**：经独立复审与主控验收，辐射衔接已在隔离新目录 `work/02_analysis_code/external_fts_high_throughput_optiland_20261208_v3/` 与 `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v3/` 完成 `_v3` 修正（`_v2` 几何设计与 30 项封存文件零改动）。`_v3` 修正了 `BS1`（$X\text{–}Z$ 面）至 `BS2`（$X\text{–}Y$ 面）的正交 $s\leftrightarrow p$ 偏振转换及 `A_fixed`/`B_scan` 实际透射界面次序，**正式撤回表 3.3 原列裸石英对照 $435.0\times$（$0.180690\ \mu\mathrm{W}$）及将 `Metal_5050_DualPort`（$2\times$ 单端口代理）作为常规对比的口径**，并将“双臂同时入芯”与“两臂落点中点入芯”两套统计判据严格拆分。

## 核心结论速览

- **独立只读审计证实 `_v1` 存在三项三维越界与交叉缺陷**：按真实抛物面曲面与有限射线线段复核，`_v1` 中 `OAP2`（中心 $Z = -15.107\ \mathrm{mm}$）有效口径（$R_{\mathrm{CA}} = 22.86\ \mathrm{mm}$）最高点达 $Z_{\max} = +7.486\ \mathrm{mm}$、物理外径（$R = 25.40\ \mathrm{mm}$）达 $Z_{\max} = +9.964\ \mathrm{mm}$，越过晶圆面（$Z = 0$）与 `RF` 前表面（$Z = -3.0\ \mathrm{mm}$）；`M_illum` 中心同在 $Z = -15.107\ \mathrm{mm}$，且追迹半径（$12.7\ \mathrm{mm}$，$Z_{\max} = -4.109\ \mathrm{mm}$）与旧净空表半径（$6.35\ \mathrm{mm}$）口径不一致；`OAP5` 至 `Detector` 光束与 `OAP4` 至 `BS2` 光束在 $(5.605, 98.995, -48.757)\ \mathrm{mm}$ 发生 $0.000\ \mathrm{mm}$ 空间交叉，`Detector` 中心距 `OAP4` 至 `BS2` 光轴仅 $7.763\ \mathrm{mm}$。
- **`_v2` 完成三维无碰撞光路重构并通过全部 7 项凸包几何门禁**：保留 5 片商用 $45^\circ$ OAP 与 U 型消慧差架构，将 `M_illum`（统一为 1-inch，$R_{\mathrm{outer}} = 12.70\ \mathrm{mm}$、$R_{\mathrm{CA}} = 11.43\ \mathrm{mm}$）移至 `AS` 后 $41.6\ \mathrm{mm}$、`OAP3` 前 $60.0\ \mathrm{mm}$（折叠光程 $101.600\ \mathrm{mm}$），使 `OAP2` 下沉至 $Z = -61.494\ \mathrm{mm}$；返回端 `OAP4` 至 `BS2` 增至 $282.0\ \mathrm{mm}$、`BS2` 至 `OAP5` 增至 $175.0\ \mathrm{mm}$，U 型探测腿全程位于 `-X` 侧。全系统 15 个非样品组件最高光学面 $Z_{\max} = -36.057\ \mathrm{mm}$（满足 $\le -15.0\ \mathrm{mm}$）、最高镜坯 $Z_{\max} = -31.830\ \mathrm{mm}$、最高保守镜座 $Z_{\max} = -15.288\ \mathrm{mm}$（距 `RF` 前表面留有 $+12.288\ \mathrm{mm}$ 余量）；探测腿与 `OAP4` 至 `BS2` 光轴间距增至 $67.237\ \mathrm{mm}$（光束包络净空 $49.409\ \mathrm{mm}$，探测器架至该光束净空 $15.554\ \mathrm{mm}$），四类三维碰撞检查最小净空均为正。
- **Optiland `0.6.1` 全部 11 项 L2 数值门禁通过且核心光学指标保持同级**：在隔离加载 `optiland==0.6.1` 下，$400\ \mathrm{nm}$、$\mathrm{NA}=0.0125$ 柯勒单芯无损入射功率为 $82.010\ \mu\mathrm{W}$、五芯均匀性 $0.9325$；U 型布局 $400\ \mathrm{nm}$ 零 OPD 最大点列 RMS 为 $0.04195\ \mu\mathrm{m}$（Z 型为 $1.82777\ \mu\mathrm{m}$）；$\mathrm{OPD}=0$ 三波长平均残余 $< 3.7\times 10^{-8}\ \mathrm{nm}$；$200\ \mathrm{nm}$、$+8\ \mathrm{mm}$ OPD 全盘最低可见度 $0.990702$；27 工况（135 芯）按双臂同时入芯计算自接收率为 $98.575\%\text{–}99.845\%$（逐工况最差芯 $98.575\%\text{–}98.890\%$），每芯每工况 $20{,}000$ 条几何射线在两臂均未观察到非对角串扰。
- **验证等级与适用边界**：本版交付属于 **L2 数值验证**（含独立只读审计、30 个本版文件与 115 个冻结输入 SHA-256 全量复核、凸包实体分离校验及冻结伴随 DFT 标量辐射情景），尚未建立 **L3 科学有效性**；`M_illum` 与 `BS1` 保守镜座净空（$3.815\ \mathrm{mm}$）、`EQ-99X` 建模壳体对 `OAP1` 至 `FS` 光束净空（$2.568\ \mathrm{mm}$）及探测器 $40\ \mathrm{mm}$ 外尾纤走线须在采购前按实物图纸核对，且尚未开展 $200\ \mathrm{nm}$ POP 矢量衍射及逐臂逐端口谱域耦合的第二阶段盲反演重仿真。

## 术语与符号对照

| 缩写或符号 | 定义 |
| --- | --- |
| $\mathrm{OAP45}$ | $45^\circ$ 离轴抛物面反射镜；母焦距 $f_p = \mathrm{EFL}\,(1 + \cos 45^\circ) / 2$，偏轴中心 $x_{\mathrm{patch}} = \mathrm{EFL}\,\sin 45^\circ$ |
| $\mathrm{FS}$ / $\mathrm{AS}$ | 柯勒照明视场光阑（$D_{\mathrm{FS}} = 4.0\ \mathrm{mm}$，经 $4{:}1$ 缩束形成 Ø1.00 mm 样品照明圆斑）与孔径光阑（控制 $\mathrm{NA}_{\mathrm{sample}}$） |
| $Z_{\max}$ | 组件真实光学面、镜坯外缘或保守镜座包络在全局坐标系下的最大 $Z$ 坐标；样品晶圆底面位于 $Z = 0$，空气侧定义为 $Z < 0$，`RF` 前表面位于 $Z = -3.0\ \mathrm{mm}$ |
| `U` 型 / `Z` 型 OAP 对 | `OAP4–OAP5` 两个聚焦焦点位于准直轴同侧（`U` 型，消除偏轴慧差）或异侧（`Z` 型，慧差叠加） |
| $P_{\mathrm{dc}}$ / $T_{\mathrm{eff}}$ | 模型化探测器单芯直流接收光功率（$\mu\mathrm{W}$）及相对旧冻结基线 $0.41538\ \mathrm{nW}$ 的标量通量倍率 |
| `Metal_5050` / `Diel_5050` | 保守宽带紫外金属 $50{:}50$ 分束膜（$R = T = 0.38$、$\mathrm{AR} = 0.99$）与低损耗宽带介电/混合膜（$R = T = 0.47$、$\mathrm{AR} = 0.995$）模型；另设裸石英对照 `Uncoated_Control` |
| OLS / Fisher $1\sigma_L$ | 沿用第一阶段冻结伴随 DFT 算子计算的线性等权最小二乘三明治腔长标准差与对角加权 Fisher 下界 |

---

## 1. `_v1` 缺陷独立审计与 `_v2` 三维光路重构

### 1.1 `_v1` 三维越界与交叉缺陷复核结果

`audit_v1.py` 不导入 `_v1` 模块，直接基于 `_v1` 冻结 JSON 坐标与独立抛物面方程复算，结果封存于 `v1_read_only_audit.json`：

| 审计对象 | `_v1` 口径与记录 | 独立只读复算实测结果 | 物理越界/碰撞性质 |
| --- | --- | --- | --- |
| `OAP2` | 中心 $Z = -15.107\ \mathrm{mm}$；报告写全系统 $Z \le -15.11\ \mathrm{mm}$ | 有效口径（$R_{\mathrm{CA}} = 22.86\ \mathrm{mm}$）$Z_{\max} = +7.486298\ \mathrm{mm}$；物理外径（$R = 25.40\ \mathrm{mm}$）$Z_{\max} = +9.963830\ \mathrm{mm}$ | 越过晶圆平面（$Z = 0$）与 `RF` 前表面（$Z = -3.0\ \mathrm{mm}$） |
| `M_illum` | 中心 $Z = -15.107\ \mathrm{mm}$；追迹用 $r = 12.7\ \mathrm{mm}$，净空表用 $r = 6.35\ \mathrm{mm}$ | $r = 12.7\ \mathrm{mm}$ 时边缘 $Z_{\max} = -4.108866\ \mathrm{mm}$；$r = 6.35\ \mathrm{mm}$ 时边缘 $Z_{\max} = -9.608127\ \mathrm{mm}$ | 口径不一致且计入镜座后越过 $Z \le -3.0\ \mathrm{mm}$ 空气侧边界 |
| `OAP5`→`Detector` 与 `OAP4`→`BS2` | 仅核对中心距减名义外半径，未检查光束通道与实体包络 | 两有限光轴在 $(5.605051, 98.994949, -48.757359)\ \mathrm{mm}$ 相交（距离 $0.000\ \mathrm{mm}$）；交点距焦面 $10.978644\ \mathrm{mm}$；`Detector` 中心距 `OAP4`→`BS2` 光轴仅 $7.763073\ \mathrm{mm}$ | 光束直接交叉且探测器支架必然遮挡 `OAP4`→`BS2` 准直光路 |

### 1.2 `_v2` 几何重构方案与三维布局

为保持 5 片 $45^\circ$ OAP 焦距系列（$\mathrm{EFL}_1 / \mathrm{EFL}_2 / \mathrm{EFL}_3 = 25.4 / 406.4 / 101.6\ \mathrm{mm}$，$\mathrm{EFL}_4 = \mathrm{EFL}_5 = 152.4\ \mathrm{mm}$）与共侧 U 型消慧差特性不变，`_v2` 对照明折转顺序与返回中继臂长作出如下重构：

1. **照明链折叠移位（`kohler_illuminator_optiland.py`）**：
   - 保持 `OAP3`（$(-0.957541, 0.000, -103.920)\ \mathrm{mm}$）、`BS1`（$(0, 0, -53.000)\ \mathrm{mm}$）与 `RF`（$(0, 0, -3.000)\ \mathrm{mm}$）工作几何不变。
   - 将折转平面镜 `M_illum` 移至 `AS` 后方 $41.600\ \mathrm{mm}$、`OAP3` 前方 $60.000\ \mathrm{mm}$ 处（$(-43.383948, 0.000, -61.493593)\ \mathrm{mm}$），由 `AS` 沿 $+Y$ 入射，经法向 $\mathbf{n}_{M,\mathrm{illum}} = (0.5, -\sqrt{2}/2, -0.5)$ 反射至 `OAP3` 入射轴 $\mathbf{d}_{\mathrm{in},3} = (\sqrt{2}/2, 0, -\sqrt{2}/2)$（反射律闭合误差 $3.85\times 10^{-16}$），`AS`→`M_illum`→`OAP3` 折叠光程保持 $\mathrm{EFL}_3 = 101.600\ \mathrm{mm}$ 不变，延续 $4{:}1$ 柯勒缩束与样品远心照明。
   - 统一 `M_illum` 追迹与机械口径为 1-inch（$R_{\mathrm{outer}} = 12.70\ \mathrm{mm}$、$R_{\mathrm{CA}} = 11.43\ \mathrm{mm}$）。
   - `OAP2` 中心沿 $-Y$、$-Z$ 深度下沉至 $(-43.383948, -448.000, -61.493593)\ \mathrm{mm}$；`FS`（$Z = -348.862\ \mathrm{mm}$）、`OAP1`（$Z = -391.288\ \mathrm{mm}$）与 `EQ99X`（$Z = -391.288\ \mathrm{mm}$）随之整体位于深空气侧。
2. **返回探测支路解耦（`return_fts_relay_optiland.py`）**：
   - 不增设折转反射镜，仅将 `OAP4`→`BS2` 准直距离从 $240.0\ \mathrm{mm}$ 延展至 $282.0\ \mathrm{mm}$，将 `BS2`→`OAP5` 距离从 $100.0\ \mathrm{mm}$ 延展至 $175.0\ \mathrm{mm}$（`BS2` 至 `M_fixed` / `M_scan` 两臂各 $112.0\ \mathrm{mm}$，补偿板 `Comp` 距 `BS2` $56.0\ \mathrm{mm}$）。
   - `OAP5` 中心移至 $(-218.547799, +75.660426, -48.757359)\ \mathrm{mm}$，维持沿 $+X$ 出光的共侧 U 型配置（$\mathrm{EFL}_5 = 152.4\ \mathrm{mm}$），使 `Detector` 焦面中心落在 $(-66.147799, +75.660426, -48.757359)\ \mathrm{mm}$，整个 `OAP5`→`Detector` 聚焦腿及后端支架完全停留在 `OAP4`→`BS2` 光束的 $-X$ 侧（同一 $Y_{\mathrm{det}}$ 处光轴在 $X = +28.940\ \mathrm{mm}$，距探测器中心 $X_{\mathrm{beam}} - X_{\mathrm{det}} = +95.087\ \mathrm{mm}$，垂直光轴间距 $67.237\ \mathrm{mm}$）。

![v2 三维布局与晶圆空气侧实体包络](../../../work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/figures/optical_layout_3d_2d.png)

---

## 2. 全链路空气侧边界与四类三维凸包碰撞审计

### 2.1 实体包络建模与保守假设口径

`_v2` 由 `geometry_solids.py` 与 `mechanical_audit.py` 建立有限凸包模型，以支撑函数原对偶间隙求解器（容差 $2\times 10^{-6}\ \mathrm{mm}$）联合校核，替代 `_v1` 的球心距近似：

- **真实光学曲面与镜坯**：5 片 `OAP` 按局部坐标负矢高 $z_{\mathrm{loc}} = -(x^2 + y^2) / (4 f_p)$ 的圆盘凸包及后端实体挤出建模（$R_{\mathrm{outer}} = 25.4\ \mathrm{mm}$、`OAP2` 坯厚 $12.0\ \mathrm{mm}$；其余 4 片 $R_{\mathrm{outer}} = 12.7\ \mathrm{mm}$、坯厚 $8.0\ \mathrm{mm}$）。
- **保守商用镜座与扫掠包络**：1-inch 镜座 $\varnothing 44\times 25\ \mathrm{mm}$；2-inch 镜座（`OAP2`）$\varnothing 76\times 30\ \mathrm{mm}$；光阑座（`FS`、`AS`）$\varnothing 30\times 10\ \mathrm{mm}$；`M_scan` 镜片及镜座含 $\Delta z_{\mathrm{scan}} \in [-4.0, +4.0]\ \mathrm{mm}$ 连续扫掠与后端 $44\times 44\times 45\ \mathrm{mm}$ 位移台包络；`EQ99X` 源壳体 $\varnothing 36\times 60\ \mathrm{mm}$；`Detector` 后端调节架 $\varnothing 30\times 40\ \mathrm{mm}$。
- **全光路最宽光束截面**：基于 $\mathrm{NA}_{\mathrm{sample}} = 0.015$ 含五芯视场扩散与 $\mathrm{NA}_{\mathrm{launch}} = 0.095$ 生成连续胶囊包络，并由 `verify_beam_envelopes.py` 以 Optiland 采样射线命中点（照明 $600{,}000$ 射线/波长、返回 $\mathrm{NA} = 0.015$ 九个扫描位置每芯 $20{,}000$ 射线）独立复核全部命中点落于解析包络内。

### 2.2 空气侧 $Z_{\max}$ 与四类碰撞门禁核验结果

全部 7 项几何门禁均返回 `true`（详细逐对记录见 `mechanical_clearance_audit.json`）：

| 空气侧门禁组件 | 有效面 $Z_{\max}$（$\mathrm{mm}$） | 外缘面 $Z_{\max}$（$\mathrm{mm}$） | 含厚镜坯 $Z_{\max}$（$\mathrm{mm}$） | 保守镜座 $Z_{\max}$（$\mathrm{mm}$） |
| --- | ---: | ---: | ---: | ---: |
| `OAP2`（2-inch 焦点下沉） | $-38.900$ | $-36.422$ | $-31.830$ | **$-15.288$** |
| `OAP4` / `OAP5` | $-37.327$ | **$-36.057$** | $-36.057$ | $-26.757$ |
| `BS2` / `Comp` / `M_fixed` / `M_scan` | **$-36.057$** | **$-36.057$** | $-36.057$ | $-26.757$ |
| `BS1` | $-44.020$ | $-44.020$ | $-41.898$ | $-27.544$ |
| `M_illum`（统一 1-inch） | $-51.595$ | $-50.495$ | $-47.495$ | $-30.441$ |
| `Detector` | $-48.407$ | $-43.757$ | $-43.757$ | $-33.757$ |
| `AS` | $-59.970$ | $-56.494$ | $-56.494$ | $-46.494$ |
| `OAP3` | $-98.809$ | $-98.195$ | $-98.195$ | $-94.577$ |
| `FS` / `OAP1` / `EQ99X` | $\le -347.448$ | $\le -345.326$ | $\le -343.912$ | $\le -334.720$ |
| **门禁汇总（15 件非样品）** | **$-36.057 \le -15.0$** | **$-36.057 \le -15.0$** | **$-31.830 \le -15.0$** | **$-15.288 \le -3.0$** |

四类三维凸包净空审计最紧项如下：

| 碰撞检查类别 | 门禁要求 | 保守最小净空下界（$\mathrm{mm}$） | 最紧对象（及补充关注项） |
| --- | --- | ---: | --- |
| 非共端点光束段之间 | $> 0\ \mathrm{mm}$ | **`12.152455`** | `M_illum -> OAP3` 与 `BS1 -> RF_Sample`（轴距 $39.683\ \mathrm{mm}$）；原探测端交叉腿 `OAP4 -> BS2` 与 `OAP5 -> Detector` 光束净空 `49.409 mm`（轴距 `67.237 mm`） |
| 实体对实体（含 $\pm 4\ \mathrm{mm}$ 扫掠与位移台） | $> 0\ \mathrm{mm}$ | **`3.815213`** | `M_illum` 镜座与 `BS1` 镜座；其次 `FS` 与 `EQ99X`（$10.284\ \mathrm{mm}$）、`BS2` 与 `Comp`（$14.598\ \mathrm{mm}$） |
| 光学镜坯实体对非相邻光束 | $\ge 10\ \mathrm{mm}$ | **`13.622599`** | `EQ99X` 出口实体对 `OAP1 -> FS`（单独镜片最小为 `M_illum` 对 `BS1 -> RF_Sample` $17.844\ \mathrm{mm}$） |
| 保守镜座包络对非相邻光束 | $> 0\ \mathrm{mm}$ | **`2.567848`** | `EQ99X` 建模壳体对 `OAP1 -> FS`；其次 `M_illum` 镜座对 `BS1 -> RF_Sample`（$9.340\ \mathrm{mm}$）；`Detector` 架对 `OAP4 -> BS2` 为 **`15.554264 mm`** |

- **`EQ-99X` 工作距专项核对**：维持 $\mathrm{EFL}_1 = 25.400\ \mathrm{mm}$ 时，`EQ-99X` 发光点到 `OAP1` 有效镜面边缘、物理镜坯外缘、镜座前端圆周边、镜座实体外包络及 `OAP1 -> FS` 光束包络边缘的精确三维距离依次为 **`22.172035`**、**`21.999360`**、**`25.603514`**、**`22.466540`** 与 **`15.004442 mm`**（供实机灯头机械前伸核对）。

---

## 3. Optiland `0.6.1` 光学追迹与 L2 标量辐射情景复验（`_v2` vs `_v1`）

### 3.1 基元自测与柯勒照明验证

- `optiland_primitives.py` 双向自测：$\mathrm{OAP45}$ 双向方向误差 $9.49\times 10^{-16}$、焦斑位置误差 $2.04\times 10^{-14}\ \mathrm{mm}$、正向附加 OPD 峰峰值 $1.42\times 10^{-13}\ \mathrm{mm}$（反向 $2.84\times 10^{-14}\ \mathrm{mm}$）、$45^\circ$ 平板解析横向与光程差分别为 $1.78\times 10^{-15}\ \mathrm{mm}$ 与 $0.0\ \mathrm{mm}$。
- 柯勒照明采样收敛（$400\ \mathrm{nm}$、$\mathrm{NA}_{\mathrm{sample}} = 0.0125$）：$\mathrm{NA}_{\mathrm{launch}} = 0.095$ 与 $0.20$ 过充满在 `FS` 处无损功率相对差为 $0.138\%$；$200{,}000$ 与 $600{,}000$ 射线五芯最大单芯相对变化为 $1.9063\%$。9 组生产组合（$300{,}000$ 射线/组）的样品照明指标与 `_v1` 几乎重合（$400\ \mathrm{nm}$、$\mathrm{NA}=0.0125$ 平均单芯无损功率同为 $82.010\ \mu\mathrm{W}$、均匀性同为 $0.93254$、样品空气腔照明最大主光线倾角（远心度残差）同为 $0.14713\ \mathrm{mrad}$）：

| 设定 $\mathrm{NA}_{\mathrm{sample}}$ | 波长（$\mathrm{nm}$） | 单芯无损入射功率（$\mu\mathrm{W}$） | 光展量填充比 | 五芯均匀性（$\min / \max$） | 光斑 $X$ 向色散偏移（$\mu\mathrm{m}$） | 样品空气腔照明主光线倾角（远心度，$\mathrm{mrad}$） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| $0.0100$ | $200$ / $400$ / $600$ | $61.121$ / $61.817$ / $61.607$ | $0.706$ / $0.714$ / $0.712$ | $0.9671$ / $0.9326$ / $0.9514$ | $+80.3$ / $+3.5$ / $-8.3$ | $0.043\text{–}0.214$ |
| **$0.0125$** | $200$ / $400$ / $600$ | **$81.128$ / $82.010$ / $82.331$** | **$0.600$ / $0.607$ / $0.609$** | **$0.9686$ / $0.9325$ / $0.9373$** | $+82.1$ / $+5.1$ / $-7.4$ | **$0.050\text{–}0.252$**（$400\ \mathrm{nm}$ 为 $0.069\text{–}0.147$） |
| $0.0150$ | $200$ / $400$ / $600$ | $98.159$ / $99.034$ / $99.565$ | $0.504$ / $0.509$ / $0.511$ | $0.9631$ / $0.9290$ / $0.9453$ | $+83.8$ / $+6.7$ / $-6.1$ | $0.015\text{–}0.261$ |

*（口径说明：上表倾角对应照明端经 `OAP3`→`BS1`→`RF` 到达样品空气腔面处的像方远心度残差，理想值为 $0\ \mathrm{mrad}$；与第 3.2 节返回端经 `OAP4` 准直后进入外置 FTS 准直臂的离轴视场主光线倾角分属不同光路位置。）*

![v2 样品腔面柯勒光斑与入射角分布](../../../work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/figures/kohler_sample_irradiance_and_na.png)

### 3.2 返回中继与外置迈克尔逊指标对比（`_v2` vs `_v1`）

由于 `BS2`→`OAP5` 准直臂长由 $100\ \mathrm{mm}$ 增至 $175\ \mathrm{mm}$ 以彻底避开 `OAP4`→`BS2` 光束，离轴视场在准直段存在轻微扩束，使 U 型像斑最大 RMS 略升约 $0.003\ \mu\mathrm{m}$（仍 $< 0.043\ \mu\mathrm{m}$）、全盘最低几何自接收率保持 $\ge 98.575\%$，色散平衡与 $200\ \mathrm{nm}$ 大光程差可见度保持同级：

| 光学与干涉验证指标 | `_v1` 基线 | `_v2` 重构实测 |
| --- | ---: | ---: |
| $400\ \mathrm{nm}$、$\mathrm{OPD}=0$ 最大点列 RMS（`U` / `Z` 型） | $0.03856$ / $1.82482\ \mu\mathrm{m}$ | **$0.04195$** / $1.82777\ \mu\mathrm{m}$ |
| $400\ \mathrm{nm}$ `U` 型全 OPD 最大点列 RMS（$200\ \mathrm{nm}$ / $600\ \mathrm{nm}$ 全工况） | $0.03873\ \mu\mathrm{m}$ | **$0.04211\ \mu\mathrm{m}$**（$0.9844$ / $0.1362\ \mu\mathrm{m}$） |
| 两臂横向配准偏差 / `200–600 nm` 色差漂移 | $\le 0.009\ \mu\mathrm{m}$ / $0.054\ \mu\mathrm{m}$ | $\le 0.0093\ \mu\mathrm{m}$ / **$0.0543\ \mu\mathrm{m}$** |
| `RF` 窗 $0.5^\circ$ 楔角消融（`200–600 nm` 走离） | $1.657\ \mu\mathrm{m}$ | $1.657\ \mu\mathrm{m}$ |
| $\mathrm{OPD}=0$ 三波长（$200/400/600\ \mathrm{nm}$）平均光程残余 | $0.000\ \mathrm{nm}$（$< 2.4\times 10^{-8}$） | **$0.000\ \mathrm{nm}$**（$< 3.7\times 10^{-8}$） |
| $\mathrm{OPD}=+8\ \mathrm{mm}$、$\mathrm{NA}=0.015$ 最低全盘可见度（$200/400/600\ \mathrm{nm}$） | $0.990719$ / $0.9977$ / $0.9990$ | **$0.990705$** / $0.997668$ / $0.998963$（跨全部 NA 最低 $0.990702$） |
| 共同 18 工况（90 芯）逐工况最差芯 / 全芯范围 | $98.680\%\text{–}99.045\%$ / $98.680\%\text{–}99.825\%$ | **$98.575\%\text{–}98.890\%$** / **$98.575\%\text{–}99.845\%$** |
| 全 27 工况（含 $-8\ \mathrm{mm}$，135 芯，双臂同时入芯）自接收范围 | — | **$98.575\%\text{–}98.890\%$**（最差芯）/ **$98.575\%\text{–}99.845\%$**（全芯） |
| $5\times 5$ 相邻纤芯几何非对角串扰（$20{,}000$ 射线/芯/工况） | 两臂均未观察到（$0$ 计数） | **两臂均未观察到（$0$ 计数）** |

- **`OAP4` 出口 FTS 准直段主光线倾角与准直度补充说明（$\mathrm{NA}=0.0125$、$\mathrm{EFL}_4 = 152.4\ \mathrm{mm}$）**：基于冻结 `_v2` Optiland `0.6.1` 追迹器对 `OAP4` 出射面后准直光束只读复算，须区分**单物点光学准直残差**与**离轴/有限芯径几何视场角**：
  - **单点准直发散角（绕各自 ROI 主光线，RMS / Max）**：`ROI 0` 在 $400\ \mathrm{nm}$ 为 $0.12 / 0.17\ \mu\mathrm{rad}$（对应 `return_fts_verification.json` 原始登记值 `collimated_ang_err_400_rad` $= 1.720\times 10^{-7}\ \mathrm{rad}$），在 $200 / 600\ \mathrm{nm}$ 因 $3\ \mathrm{mm}$ `RF` 窗色焦移分别为 $6.26 / 8.88\ \mu\mathrm{rad}$ 与 $0.86 / 1.22\ \mu\mathrm{rad}$；`ROI 1–4` 在 $200\text{–}600\ \mathrm{nm}$ 为 $6.01\text{–}8.68 / 8.5\text{–}17.4\ \mu\mathrm{rad}$。
  - **FTS 准直臂离轴主光线倾角（相对名义准直轴 `d_col_fts`）**：样品面上离轴 $\Delta r = \pm 0.250\ \mathrm{mm}$ 的 `ROI 1–4` 经 `OAP4` 准直后，主光线倾角为 **`1.639–1.642 mrad`**（几何关系 $\theta \approx \Delta r / \mathrm{EFL}_4 = 0.250 / 152.4 = 1.640\ \mathrm{mrad}$），`ROI 0` 接近 $0\ \mathrm{mrad}$；叠加 $\varnothing 200\ \mu\mathrm{m}$ 有限纤芯半角（最大 $0.66\text{–}0.67\ \mathrm{mrad}$）后，全圆斑相对名义光轴总倾角最大分别为 $0.662\ \mathrm{mrad}$（`ROI 0`）与 $2.306\ \mathrm{mrad}$（`ROI 1–4`），远低于 $200\ \mathrm{nm}$、$\mathrm{OPD}=8\ \mathrm{mm}$ 下的 Jacquinot 临界半角 $\theta_J = \sqrt{\lambda/L} = 5.00\ \mathrm{mrad}$。逐芯/逐波长明细与余弦波数偏移分析详见 [FTS_Collimation_Jacquinot_Limit_20261208.md](../../03_Methods/FTS_Collimation_Jacquinot_Limit_20261208.md)。

![v2 五芯点列图、消慧差对照与可见度](../../../work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/figures/relay_spots_crosstalk_visibility.png)

### 3.3 `_v3` 偏振与分臂界面修正辐射口径（附 `_v2` 勘误）

`_v2` 原版 `radiometric_noise_bridge.py` 沿用 `_v1` 平面匹配与两臂对称近似，存在两项已核实口径偏差：其一，未计入 `BS1`（$X\text{–}Z$ 面）至 `BS2`（$X\text{–}Y$ 面）的正交 $s\leftrightarrow p$ 偏振转换及 `A_fixed`/`B_scan` 实际界面次数差异（`Uncoated_Control` 原列 $0.180690\ \mu\mathrm{W}$ / $435.0\times$ **已正式撤回**；按 `_v2` 5 nm 同口径分步复算依次为：原式 $0.180690\ \mu\mathrm{W}$ $\rightarrow$ 仅交换偏振 $0.038766\ \mu\mathrm{W}$ $\rightarrow$ 再分臂计入实际界面 $0.035388\ \mu\mathrm{W}$）；其二，将 `Metal_5050_DualPort`（$2\times$ 单端口代理，$3.072800\ \mu\mathrm{W}$）列为常规工作点。

`_v3`（`external_fts_high_throughput_optiland_20261208_v3`）按三维偏振传递、样品窗往返 4 界面、两臂各自独立截获/存活及物理实路径重新核算 $\mathrm{NA}=0.0125$、零名义 OPD 下五芯均值，结果如下（`Port 1` 为 `OAP5` 后五芯探测面；`Port 2` 为 `BS2` 互补方向 $50\ \mathrm{mm}$ 自由光束参考面，无五芯接收光路，不再合并乘二）：

| 仿真情景（$\mathrm{NA}=0.0125$、ZPD） | 观察端口 | `A_fixed` 直流（$\mu\mathrm{W}$） | `B_scan` 直流（$\mu\mathrm{W}$） | 总直流（$\mu\mathrm{W}$） | $2\sqrt{P_A P_B}$ 包络（$\mu\mathrm{W}$） | 带内相干调制度（$\mu\mathrm{W}$） |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `Metal_5050` | `Port_1`（五芯） | $0.752853$ | $0.768139$ | $1.520992$ | $1.520915$ | $1.520915$ |
| `Metal_5050` | `Port_2`（互补参考） | $0.847105$ | $0.864304$ | $1.711409$ | $1.711323$ | $1.711323$ |
| `Diel_5050` | `Port_1`（五芯） | $1.852875$ | $1.871543$ | **$3.724418$** | $3.724371$ | $3.724371$ |
| `Diel_5050` | `Port_2`（互补参考） | $2.074365$ | $2.095265$ | $4.169630$ | $4.169578$ | $4.169578$ |
| `Uncoated_Control` | `Port_1`（五芯） | $0.015643$ | $0.017107$ | $0.032749$ | $0.032716$ | $0.032687$ |
| `Uncoated_Control` | `Port_2`（互补参考） | $0.000852$ | $1.444123$ | $1.444975$ | $0.069848$ | $0.038175$（占比 $2.64\%$） |

基于 `_v3` `Port 1` 总直流重标定第一阶段冻结伴随 DFT 线性协方差（仅作同口径参照，不替代第二批逐芯谱域非线性反演）：

| `Port 1` 工作点（$\mathrm{NA}=0.0125$ 除另标） | 扫描模式 / 时长 | `Port 1` $P_{\mathrm{dc}}$（$\mu\mathrm{W}$） | 相对旧基准 $T_{\mathrm{eff}}$ | 峰值电子数（$\mathrm{e}^-$） | 中位参考 SNR | 五芯 $\mathrm{SNR}\ge 5$ 谱点数 | 线性 OLS $1\sigma_L$（$\mathrm{nm}$） | Fisher $1\sigma_L$（$\mathrm{nm}$） |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 旧冻结基线 $T=1$ | 连续 $20\ \mathrm{s}$ | $0.000415$ | $1.0\times$ | $1.122\times 10^5$ | $0.03$ | $0$ | $69.2575$ | $15.5945$ |
| `Uncoated_Control`（`_v3` 修正） | 连续 $20\ \mathrm{s}$ | $0.032749$ | $78.8\times$ | $8.357\times 10^6$ | $1.90$ | $9{,}565$ | $0.9720$ | $0.2201$ |
| `Metal_5050` | 连续 $20\ \mathrm{s}$ | $1.520992$ | $3{,}661.7\times$ | $3.878\times 10^8$ | $22.95$ | $42{,}699$ | $0.0643$ | $0.0149$ |
| `Metal_5050` | 连续 $2.0\ \mathrm{s}$ | $1.520992$ | $3{,}661.7\times$ | $3.878\times 10^7$ | $6.03$ | $22{,}241$ | $0.2745$ | $0.0628$ |
| `Diel_5050` | 连续 $2.0\ \mathrm{s}$ | $3.724418$ | $8{,}966.3\times$ | $9.496\times 10^7$ | $10.57$ | $32{,}521$ | $0.1473$ | $0.0339$ |
| `Diel_5050` | 连续 $20\ \mathrm{s}$ | **$3.724418$** | **$8{,}966.3\times$** | $9.496\times 10^8$ | $33.73$ | $44{,}597$ | **$0.0458$** | **$0.0105$** |
| `Diel_5050` | 停稳 $300\ \mathrm{s}$ | $3.724418$ | $8{,}966.3\times$ | $9.524\times 10^9$ | $131.81$ | $51{,}990$ | $0.0098$ | $0.0026$ |

![v3 分端口辐射预算瀑布图](../../../work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v3/figures/port_power_waterfall_v3.png)

![v3 Port 1 更新工作点伴随 DFT 精度曲线](../../../work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v3/figures/stage1_noise_workpoints_v3.png)

---

## 4. 模型边界与未验证项

1. **科研验证等级边界（L2 非 L3）**：本报告所载光学追迹、凸包净空分离与辐射噪声衔接均属于 **L2 数值验证**，尚未开展深紫外 $200\ \mathrm{nm}$ 物理光学传播（POP）矢量衍射、光纤模式耦合积分及台架实测标定，不得作为实机 **L3 科学有效性**结论。
2. **标量辐射桥与下一轮反演衔接边界**：
   - `_v2` 原版 `radiometric_noise_bridge.py` 的平面匹配误差及 $2\times$ 双端口代理已由 `_v3`（`external_fts_high_throughput_optiland_20261208_v3`）修正并导出逐芯、逐臂、逐端口、逐偏振谱域传递契约 `spectral_transfer_v3.npz`（`53,410` 升序波长点与精确 `53,334` Stage 1 频点映射）；但 `Metal_5050` 与 `Diel_5050` 仍采用名义互易 $R=T$ 模型且不含实测厂商复相位色散，且新几何与 `_v3` 谱域接口尚待第二批阶段二非线性蒙特卡洛接入重算。
   - **双臂同时入芯与中点判据严格区分**：`98.575%–99.845%` 自接收率及 `0` 非对角计数来自 `joint_count_matrix_5x5`（双臂射线**各自独立落入**目标纤芯，在 `_v3` 中作为主功率耦合交叉项几何权重 `joint`）；而 `0.990702` 条纹可见度与 `_v2` 标量辐射桥截获率则基于两臂落点**中点入芯**（`midpoint`）统计。实物串扰与耦合效率仍待衍射及台架实测核验。
3. **实物装调与 CAD 图纸待核对项**：
   - 保守镜座包络下，`M_illum` 与 `BS1` 镜座净空为 $3.815\ \mathrm{mm}$，`EQ-99X` 建模壳体对 `OAP1`→`FS` 光束净空为 $2.568\ \mathrm{mm}$（发光点距 `OAP1` 外缘 $21.999\ \mathrm{mm}$、距光束边缘 $15.004\ \mathrm{mm}$）。实际采购与装配前须按商用镜座真实外形、通光孔径、`EQ-99X` 灯头前伸尺寸以及 `Detector` $40\ \mathrm{mm}$ 后端包络之外的五芯尾纤走线执行实体 CAD 复核。

---

## 5. 产物与复现索引

- **源码与复现说明目录**：`work/02_analysis_code/external_fts_high_throughput_optiland_20261208_v2/`（共 13 个文件：`audit_v1.py`、`finalize_verification.py`、`geometry_solids.py`、`kohler_illuminator_optiland.py`、`mechanical_audit.py`、`optiland_primitives.py`、`plot_layout.py`、`radiometric_noise_bridge.py`、`return_fts_relay_optiland.py`、`run_optics.py`、`verify_beam_envelopes.py`、`REPRODUCE.md`、`TASK_STATE.md`）。
- **结果与校验清单目录**：`work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/`（含 4 幅 PNG、115 项冻结输入与 30 项本版文件校验清单 `design_verification_manifest.json`、独立复现说明 `REPRODUCE.md` 及隔离解包的 `runtime/optiland-0.6.1-py3-none-any.whl`）。
- **`_v3` 辐射与谱域契约隔离目录**：`work/02_analysis_code/external_fts_high_throughput_optiland_20261208_v3/`（6 个文件）与 `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v3/`（含 `spectral_transfer_v3.npz` SHA-256 `6c45b86e4904c374c9b25f76c91e6346bb2e3a0f4d62c9c9b47f206200f41e8e`、`radiometric_stage2_workpoint_v3.json`、`radiometric_stage2_workpoint_v3.csv`、`v3_verification_manifest.json` 与 2 幅 `_v3` 图件）。

| 核心产物路径（相对于本版目录或仓库） | SHA-256 指纹 |
| --- | --- |
| `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/design_verification_manifest.json` | `1bf89266f1f2e68890572c93d594fd8ca4f5e5e7aabce7394921a3c368cc5e48` |
| `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/v1_read_only_audit.json` | `9ca3e7e2a7a30c1b39bb683c539888c87867e5869bfc25a079eb73050458dbf6` |
| `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/mechanical_clearance_audit.json` | `f201e600ef31f05c8b6864916688fe29b7bd35775f45bc988ed40f5636add3c6` |
| `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/verification_summary.json` | `592c7f747ad63c14cfa8fbe8a40e14b7295c91ce5e208286d4464b01bcde9af5` |
| `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/radiometric_stage2_workpoint.json` | `2a0aeb7d2d4cc2515a05664ca7c80d1d9aab5334f3228fd820b795327f5d0cec` |
| `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/figures/optical_layout_3d_2d.png` | `7d405aeb6961e347c6c54cb462ec55adea42357a80e7827db6646209053f11b7` |
| `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/REPRODUCE.md` | `8e0bf2fee4ed55ffecf20bf7c954746778ffc4ff1fd533d3e6c1efe7975f2ffd` |

- **关联历史报告与专题方法页**：
  - `_v1` 历史基线报告（保留原貌并附更新提示）：`wiki/01_Projects/External_FTS_HighThroughput_Design_20261204/高通量外置FTS光路设计验证报告.md`
  - FTS 准直判据与 `OAP4` 出口准直度专题页：`wiki/03_Methods/FTS_Collimation_Jacquinot_Limit_20261208.md`
  - 第一阶段误差预算报告：`wiki/01_Projects/External_FTS_FullChain_Noise_Plan_20261203/第一阶段误差预算报告.md`
  - 第二阶段非线性盲反演报告：`wiki/01_Projects/External_FTS_FullChain_Noise_Plan_20261203/第二阶段非线性盲反演报告.md`
