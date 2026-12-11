---
type: method
status: verified-L2
created: 2026-12-08
updated: 2026-12-08
sources:
  - ../../work/02_analysis_code/external_fts_high_throughput_optiland_20261208_v2/return_fts_relay_optiland.py
  - ../../work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/return_fts_verification.json
  - ../../work/02_analysis_code/external_fts_stage2_mc_20261208_v2/instrument_calibration.py
  - ../01_Projects/External_FTS_HighThroughput_Design_20261204/高通量外置FTS光路设计验证报告_v2.md
tags:
  - FTS
  - Jacquinot-limit
  - collimation
  - OAP4
  - self-apodization
  - optics-method
---

# FTS 入射准直判据（Jacquinot 发散半角）与 OAP4 出口准直度评估

## 一句话结论

- **物理口径（已证实理论）**：傅里叶变换光谱仪（FTS）的经典 **Jacquinot 准直半角尺度** $\theta_J = \sqrt{\lambda/L} = 1/\sqrt{R}$（$L = \mathrm{OPD}_{\max}$ 为最大扫描光程差，$\lambda$ 为最短工作波长）刻画了边缘斜入射光线相对轴上光线产生 **$\lambda/2$ 光程滞后（$\pi$ 相位差）** 的临界发散半角；对当前系统（$\lambda_{\min} = 200\ \text{nm}$、$L = 8\ \text{mm}$），$\theta_J = \mathbf{5.00\ \text{mrad}}$，首次全孔径相消归零点为 $\theta_{\text{zero}} = \sqrt{2\lambda/L} = \mathbf{7.07\ \text{mrad}}$。
- **当前 `_v2` 光路复核（已证实 L2 数值事实）**：经冻结 `_v2` Optiland `0.6.1` 追迹器只读复算，OAP4（$\mathrm{EFL}_4 = 152.4\ \text{mm}$）出口的单点光学像差/色焦移发散仅 **$0.1\text{–}17\ \mu\text{rad}$**；受限于有限物面直径（$\varnothing 200\ \mu\text{m}$）与离轴布局（$\pm 250\ \mu\text{m}$），ROI 0 圆斑几何半角为 **$0.66\ \text{mrad}$**、ROI 1–4 相对名义光轴最外缘倾角为 **$2.31\ \text{mrad}$**，均显著小于 $\theta_J = 5.00\ \text{mrad}$，在最苛刻的 $200\ \text{nm}$、$\mathrm{OPD}=+8\ \text{mm}$ 下全盘可见度仍高达 **$0.99988$（ROI 0）** 与 **$0.99070\text{–}0.99082$（ROI 1–4）**。
- **工程注意（已证实事实 + 标定闭环）**：四路离轴芯以 $\theta_0 \approx 1.64\ \text{mrad}$ 斜穿动镜会引入约 **$10.8\ \text{nm}$**（$\Delta\tilde{\nu}/\tilde{\nu} \approx 1.46\times 10^{-6}$）的系统余弦光程缩短，未标定时会导致约 **$0.119\ \text{nm}$** 零噪声腔长偏置；经第二阶段逐芯空机 PEC 波数标定后已压降至 **$0.00003\ \text{nm}$**。

---

## 1. Jacquinot 发散半角的物理定义与解析推导

### 1.1 斜入射余弦效应与自切趾公式

在迈克耳孙 FTS 中，当动镜扫描使轴上光线（$\theta = 0$）经历名义光程差 $L$ 时，以倾角 $\theta$ 穿过干涉仪的光线实际经历的光程差会因余弦投影而缩短：

$$\Delta(\theta) = L\cos\theta \approx L\left(1 - \frac{\theta^2}{2}\right)$$

相对轴上光线的光程差滞后与相位滞后分别为：

$$\delta\Delta(\theta) = L(1 - \cos\theta) \approx \frac{1}{2} L \theta^2, \qquad \delta\phi(\theta) = \frac{2\pi}{\lambda}\delta\Delta(\theta) \approx \frac{\pi L \theta^2}{\lambda} = \pi\left(\frac{\theta}{\theta_J}\right)^2$$

若进入 FTS 的准直光存在均匀圆锥发散半角 $\theta_{\max}$（立体角 $\Omega = \pi\theta_{\max}^2$），将不同倾角光线的干涉信号在立体角上积分，可得干涉调制闭式解：

$$I(L) \propto \frac{1}{\Omega}\int_0^{\theta_{\max}} \cos\!\left[2\pi\tilde{\nu}L\left(1 - \frac{\theta^2}{2}\right)\right] 2\pi\theta\,d\theta = \underbrace{\operatorname{sinc}\!\left(\frac{L\theta_{\max}^2}{2\lambda}\right)}_{\text{自切趾包络 } V(L)} \cdot \cos\!\left[2\pi\tilde{\nu}L\underbrace{\left(1 - \frac{\theta_{\max}^2}{4}\right)}_{\text{有效波数压缩/红移}}\right]$$

其中归一化辛克函数定义为 $\operatorname{sinc}(x) = \frac{\sin(\pi x)}{\pi x}$。

在频域上，发散半角等效于将理想有限扫描线型 $\operatorname{sinc}(2L\Delta\tilde{\nu})$ 与一个宽度为 $W = \frac{1}{2}\tilde{\nu}_0\theta_{\max}^2$、中心位于 $-\frac{W}{2}$ 的矩形角分布函数卷积，精确仪器线型（ILS）为：

$$\mathrm{ILS}(\Delta\tilde{\nu}) = \frac{1}{L}\int_0^L \operatorname{sinc}(W x)\,\cos\!\left[2\pi\left(\Delta\tilde{\nu} + \frac{W}{2}\right)x\right] dx$$

### 1.2 为什么 $\theta_J = \sqrt{\lambda/L}$ 代表 FTS 对准直的核心要求

| 准直状态区间 | 半角条件（$\lambda=200\ \text{nm},\ L=8\ \text{mm}$） | 边缘光程滞后 $\delta\Delta$ | 等倾干涉环（Haidinger 环）物理图像 | $L=8\ \text{mm}$ 处可见度 $V$ | 频域线型（ILS）表现 |
| --- | --- | --- | --- | --- | --- |
| **高精度安全区（发散半角内）** | $\theta_{\max} \lesssim 0.4\,\theta_J$（$\le 2.0\ \text{mrad}$） | $\le 16\ \text{nm}$（$\le 0.08\lambda$） | 整个光束孔径落在中心亮斑内部，全孔径近同相叠加 | $\ge 0.990$ | 贴合理想 $\operatorname{sinc}(2L\Delta\tilde{\nu})$，几乎无展宽、偏移极小 |
| **Jacquinot 临界上限** | $\theta_{\max} = \theta_J = \sqrt{\lambda/L} = 5.00\ \text{mrad}$ | $100\ \text{nm}$（$0.50\lambda$，$\pi$ 相差） | 孔径边缘刚好触及第一暗环 | $2/\pi \approx 0.6366$ | 峰高明显下降，展宽 $W = \frac{1}{2L} = 0.625\ \text{cm}^{-1}$ 与扫描分辨率同量级，中心红移 $-0.3125\ \text{cm}^{-1}$ |
| **首次相消归零点** | $\theta_{\max} = \sqrt{2\lambda/L} = 7.07\ \text{mrad}$ | $200\ \text{nm}$（$1.00\lambda$，$2\pi$ 相差） | 孔径恰好完整覆盖一对亮环+暗环 | $0.0000$ | 长程干涉信号在终点完全抵消，分辨率显著劣化 |
| **严重超限区（发散半角外）** | $\theta_{\max} > 7.07\ \text{mrad}$（例如 $8.0\ \text{mrad}$） | $> 200\ \text{nm}$（$1.28\lambda$） | 孔径同时跨越多个明暗环，积分彼此抵消并出现负包络 | $-0.1916$（反相） | 谱峰塌陷、展宽为宽平畸变峰，中心大幅红移（$-0.80\ \text{cm}^{-1}$） |

由此可见，**波长越短（深紫外 $200\ \text{nm}$）、最大扫描光程差 $L$ 越长（分辨本领 $R = L/\lambda$ 越高），对准直度的要求越严苛**。对于需亚纳米级定量反演的宽带多层膜/微腔 FTS，通常需将发散半角压至 $\theta_J$ 的约 $1/5\text{–}1/2$ 以内，以维持长程高对比度（$V > 0.99$）。

---

## 2. 发散半角内 vs 发散半角外物理对比图

下图基于当前系统参数（$\lambda = 200\ \text{nm}$、$L = 8\ \text{mm}$、$\theta_J = 5.00\ \text{mrad}$）严格按上述解析与数值积分公式绘制，综合对比了等倾干涉环、光程域自切趾包络、频域仪器线型与全局可见度曲线：

![FTS 入射光束：Jacquinot 发散半角内 vs 发散半角外对比](FTS_Collimation_Jacquinot_Limit_20261208.png)

- **(a) 与 (b) 角空间等倾干涉环（Haidinger 环）**：对比 $\theta_{\max} = 2.0\ \text{mrad}$（安全区）与 $8.0\ \text{mrad}$（超限区）在 $\mathrm{OPD}=8\ \text{mm}$ 处的光束孔径与等倾环位置，直观展示“同相叠加”与“跨环亮暗相消”的物理机制。
- **(c) 光程域自切趾包络 $V(\mathrm{OPD})$**：对比当前 ROI 0（$0.66\ \text{mrad}$）、发散内基准（$2.00\ \text{mrad}$）、临界 $\theta_J$（$5.00\ \text{mrad}$）与超限（$8.00\ \text{mrad}$）；超限曲线在 $6.25\ \text{mm}$ 即过零反相。
- **(d) 频域仪器线型 $\mathrm{ILS}(\Delta\tilde{\nu})$**：对比理想准直与各发散半角下的单色谱线，展示超过 $\theta_J$ 后的主峰塌陷、宽化与系统性低波数红移。
- **(e) 全局可见度曲线 $|V(\theta_{\max})|$**：标出高精度安全区（$|V|\ge 0.99$）、临界线 $\theta_J = 5.00\ \text{mrad}$、归零点 $7.07\ \text{mrad}$ 以及当前 `_v2` 光路 OAP4 的 ROI 0（$0.66\ \text{mrad}$）与离轴最外缘（$2.31\ \text{mrad}$）实际工作点。

---

## 3. 当前 `_v2` 高通量光路 OAP4 出口准直度审计

基于冻结 `_v2` 代码 [return_fts_relay_optiland.py](../../work/02_analysis_code/external_fts_high_throughput_optiland_20261208_v2/return_fts_relay_optiland.py) 与结果 [return_fts_verification.json](../../work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/return_fts_verification.json)（$\mathrm{EFL}_4 = 152.4\ \text{mm}$，$\mathrm{NA} = 0.0125$，经 $3\ \text{mm}$ C79-80 RF 窗与 BS1），通过纯只读 Optiland `0.6.1` 追迹拆分“单物点光学准直残差”与“有限 ROI 视场几何角”：

### 3.1 OAP4 出口逐芯/逐波长准直度统计表（L2 几何追迹）

| 评价维度 | 主要物理来源 | 200 nm | 400 nm | 600 nm |
| --- | --- | --- | --- | --- |
| **ROI 0 单点发散角**（绕主光线，RMS / Max） | $3\ \text{mm}$ RF 窗轴向色焦移为主 | $6.26$ / $8.88\ \mu\text{rad}$ | $0.12$ / $0.17\ \mu\text{rad}$ | $0.86$ / $1.22\ \mu\text{rad}$ |
| **ROI 1–4 单点发散角**（绕各自倾斜主光线，RMS / Max） | OAP4 离轴像差 + RF 色焦移 | $8.68$ / $16.4\text{–}17.4\ \mu\text{rad}$ | $6.01$ / $8.5\text{–}8.8\ \mu\text{rad}$ | $6.07$ / $9.4\text{–}9.8\ \mu\text{rad}$ |
| **ROI 1–4 主光线倾角**（相对 FTS 名义光轴 `d_col_fts`） | 离轴 $\pm 0.25\ \text{mm}$ / $\mathrm{EFL}_4$ | $1.639\text{–}1.641\ \text{mrad}$ | $1.639\text{–}1.642\ \text{mrad}$ | $1.639\text{–}1.642\ \text{mrad}$ |
| **单芯 $\varnothing 200\ \mu\text{m}$ 圆斑内发散角**（绕各自 ROI 主光线，RMS / Max） | 有限物面半径 $0.100\ \text{mm}$ / $\mathrm{EFL}_4$ | $0.464$ / $0.66\text{–}0.67\ \text{mrad}$ | $0.464$ / $0.66\text{–}0.67\ \text{mrad}$ | $0.464$ / $0.66\text{–}0.67\ \text{mrad}$ |
| **全圆斑相对名义光轴总倾角**（ROI 0，RMS ; Max） | 有限圆斑半角 | $0.464$ ; $0.662\ \text{mrad}$ | $0.464$ ; $0.659\ \text{mrad}$ | $0.464$ ; $0.660\ \text{mrad}$ |
| **全圆斑相对名义光轴总倾角**（ROI 1–4，RMS ; Max） | 离轴倾角 $\oplus$ 圆斑半角 | $1.705$ ; $2.306\ \text{mrad}$ | $1.705$ ; $2.304\ \text{mrad}$ | $1.705$ ; $2.304\ \text{mrad}$ |

*(补充事实：`return_fts_verification.json` 原始登记的优化残差为 `collimated_ang_err_400_rad = 1.720e-7 rad`（$0.172\ \mu\text{rad}$）；OAP4 出口单芯准直光束半径约 $1.91\ \text{mm}$（ROI 0）至 $2.16\ \text{mm}$（ROI 1–4），即光斑直径约 $3.8\text{–}4.3\ \text{mm}$。)*

### 3.2 轴上芯 vs 离轴芯：解析估算与 Optiland 蒙特卡洛闭环对照

在最严苛工况（$\lambda = 200\ \text{nm}$、$\mathrm{OPD} = +8\ \text{mm}$）下，需特别区分轴上与离轴通道的二阶交叉项效应：

1. **ROI 0（轴上芯，$\delta\theta \approx 0.66\ \text{mrad}$）**：
   - 边缘光程差滞后 $\delta\Delta = \frac{1}{2}L\delta\theta^2 \approx \mathbf{1.74\ \text{nm}}$（$< \lambda/100$）。
   - 解析估计可见度 $\operatorname{sinc}(1.74/200) \approx \mathbf{0.99988}$，与 `return_fts_verification.json` 20,000 射线全盘实测值 **`0.99988`** 精确一致。
2. **ROI 1–4（离轴芯，$\theta_0 \approx 1.64\ \text{mrad}$、圆斑半角 $\delta\theta \approx 0.66\ \text{mrad}$）**：
   - 由于 $\theta^2$ 呈二次非线性，离轴圆斑两侧的光程差梯度被交叉项放大：
     $$\Delta_{\text{p-p}} \approx 2L\theta_0\delta\theta \approx \mathbf{17.3\ \text{nm}}$$
   - 均匀圆盘在线性相位梯度（半幅 $\Delta\phi_a = \frac{2\pi}{\lambda}L\theta_0\delta\theta \approx 0.272\ \text{rad}$）下的解析可见度为：
     $$V \approx \frac{2J_1(\Delta\phi_a)}{\Delta\phi_a} \approx \mathbf{0.99075}$$
     与 Optiland 全盘追迹值 **`0.99070–0.99082`** 高度吻合（$400\ \text{nm}$ 实测 `0.99767`、$600\ \text{nm}$ 实测 `0.99896`）。
   - 同时，离轴主光线引入平均光程缩短 $\frac{1}{2}L\theta_0^2 \approx \mathbf{10.8\ \text{nm}}$（Optiland 统计 `10.77–10.88 nm`），对应相对波数缩放 $\Delta\tilde{\nu}/\tilde{\nu} \approx \mathbf{1.46\times 10^{-6}}$（ROI 0 仅 $1.08\times 10^{-7}$）。若不作通道级波数标定，零噪声反演会产生约 **$0.119\ \text{nm}$** 的腔长系统偏置；在第二阶段 [instrument_calibration.py](../../work/02_analysis_code/external_fts_stage2_mc_20261208_v2/instrument_calibration.py) 中通过无样品 PEC 空机参考标定逐芯有效波数轴后，该系统偏差已降至 **$0.00003\ \text{nm}$**。

---

## 4. 模型边界与实机装调建议（L2 vs L3）

1. **L2 模型边界**：上述追迹属于理想装调几何光学模型，未计入衍射传播与机械公差。按出口光束直径 $D \approx 3.8\ \text{mm}$ 估算，衍射发散半角 $\sim 1.22\lambda/D$ 在 $200\ \text{nm}$ 约 **$64\ \mu\text{rad}$**、$600\ \text{nm}$ 约 **$192\ \mu\text{rad}$**，虽显著小于有限 ROI 几何角（$0.66\text{–}2.31\ \text{mrad}$），但 `OAP4→BS2→M→OAP5` 合计约 $681\ \text{mm}$ 长准直臂的波动衍射展宽与尾纤耦合效率仍属 L3/POP 待核验项。
2. **OAP4 装调离焦敏感度（推断与建议）**：OAP4 每存在 $\Delta z = 1\ \text{mm}$ 轴向离焦，会额外引入约 $\mathrm{NA}\cdot\Delta z/\mathrm{EFL}_4 \approx \mathbf{82\ \mu\text{rad}}$ 的发散半角；虽对单次 Jacquinot 自切趾影响较小，但会导致准直光斑沿程尺寸变化及 OAP5 像面离焦，实机装调建议采用剪切干涉仪或平行光管对 OAP4 单独精密定焦，并对五路通道执行空机标准反射镜逐芯波数标定。

---

## 关联文档

- `_v2` 高通量无碰撞光路设计验证报告：[高通量外置FTS光路设计验证报告_v2.md](../01_Projects/External_FTS_HighThroughput_Design_20261204/高通量外置FTS光路设计验证报告_v2.md)
- 第二阶段逐芯波数标定脚本：[instrument_calibration.py](../../work/02_analysis_code/external_fts_stage2_mc_20261208_v2/instrument_calibration.py)
