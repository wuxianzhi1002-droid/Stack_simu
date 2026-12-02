---
type: method
status: draft
created: 2026-08-18
updated: 2026-08-18
sources:
  - ../../../work/01_simulation_models/01_Lumerical_Workflow/main_v9.py
  - ../../../work/04_results_and_datasets/static_stackrt_v9_20260817_175345/simulation_manifest.json
tags:
  - spectrometer
  - resolution
  - wavelength-accuracy
  - V9
  - instrument-selection
---

# 光谱仪分辨率与波长准确度对比

## 一句话结论

对当前 `450–580 nm`、约 `1 mm` 空气腔的反射光谱反演，仪器不仅要覆盖可见波段，还应具有明显优于最短条纹周期 `0.101 nm` 的真实光学分辨率，并对波长轴做可追溯校准。公开规格中，Thorlabs OSA201C 的宽带模式和 Yokogawa AQ6373E 高分辨率型号在分辨率上更接近需求；通信波段 OSA 的 `±0.01–0.02 nm` 指标不能外推到 `450–580 nm`。

> [!important]
> 本页是基于厂家当前公开资料整理的代表性型号对比，不是所有在售光谱仪的穷举。厂家规格通常带有校准、波段、输入光纤、环境和模式条件；采购或设定仿真噪声前，仍应以具体订货型号的数据手册和校准证书为准。

## 1. 指标口径

| 指标 | 含义 | 与当前反演的关系 |
|---|---|---|
| 光谱范围 | 仪器可测的波长区间 | 必须完整覆盖 `450–580 nm` |
| 光学分辨率 | 仪器线展宽函数 ILS/RBW 的宽度，常以 FWHM 或分辨率设置表示 | 决定窄条纹是否被真实保留；不等于数组点间隔 |
| 采样间隔 | 输出波长数组相邻点的间距 | 只决定数字采样密度，不能弥补 ILS 模糊 |
| 波长准确度 | 测得波长与可追溯真值的偏差上限或不确定度 | 直接造成腔长比例偏差和谱线错位 |
| 波长重复性 | 重复测量时波长读数的离散程度 | 决定短期随机误差，不等于绝对准确度 |
| 热漂移 | 温度变化造成的波长轴变化 | 决定是否需要恒温、实时校准或 nuisance 参数 |
| 适用光源 | 宽带连续谱、窄线宽激光或两者 | 激光频谱分析仪的优秀指标不一定适用于宽带反射谱 |

## 2. 当前 1 mm 腔的最低尺度

近法向空气腔的相邻干涉条纹间隔近似为：

$$
\Delta\lambda \approx \frac{\lambda^2}{2L}.
$$

取 `L = 1 mm`：

| 波长 | 条纹间隔 | Nyquist 对采样间隔的理论上限 |
|---:|---:|---:|
| 450 nm | 0.1013 nm | 0.0506 nm |
| 515 nm | 0.1326 nm | 0.0663 nm |
| 580 nm | 0.1682 nm | 0.0841 nm |

Nyquist 只限制数字采样。为了降低 ILS 对条纹对比度和相位的损失，本项目更合理的工程目标是：

- 输出采样间隔：`<= 0.02 nm`；
- 真实光学分辨率：优选 `<= 0.02–0.03 nm`；
- 校正后的全波段波长残差：目标应显著小于 `0.02 nm`，最好由校准数据给出，而不是由分辨率代替；
- 若仪器真实 ILS 不可忽略，生成端和反演端必须使用同一 ILS 模型。

## 3. 覆盖 450–580 nm 的代表性产品

### 3.1 核心规格

| 品牌与型号 | 原理/定位 | 厂家波段 | 公开分辨率 | 公开波长准确度 | 重复性/漂移 | 对 450–580 nm 的判断 |
|---|---|---:|---:|---:|---|---|
| Yokogawa AQ6373E Standard | 扫描式可见光 OSA | 350–1200 nm | 设置 `0.02–10 nm` | `±0.05 nm @633 nm`；经 633 nm He-Ne 校准后，`400–1100 nm` 为 `±0.2 nm` | 产品页未单列全波段重复性 | 分辨率满足；但不能把 633 nm 单点 `±0.05 nm` 当作 450–580 nm 全波段准确度 |
| Yokogawa AQ6373E High Resolution | 扫描式高分辨率可见光 OSA | 350–1200 nm | 高分辨率模式 `0.01 nm @350–600 nm` | 同系列：`±0.05 nm @633 nm`，`±0.2 nm @400–1100 nm`（规定校准条件） | 产品页未单列 | 分辨率最契合当前条纹；绝对轴仍需要外部多线校准和残差验证 |
| Yokogawa AQ6374E | 扫描式宽波段 OSA | 350–1750 nm | 设置 `0.05–10 nm` | `±0.05 nm @633/1523 nm`；全波段 `±0.2 nm` | 产品页未单列 | 0.05 nm 在 450 nm 端仅约两个分辨单元/条纹，属于边界选择 |
| Thorlabs OSA201C | 傅里叶变换 OSA，宽带模式 | 350–1100 nm | `7.5 GHz = 0.25 cm^-1`；在 515 nm 约 `0.0066 nm` | 宽带光谱模式 `±2 ppm`；在 515 nm 约 `±0.0010 nm` | 连续 He-Ne 参考；具体环境条件见手册 | 公开指标中最接近当前分辨率和轴准确度需求；仍需核对动态范围、采集速度和实际反射功率 |
| Avantes AvaSpec-ULS4096CL-EVO | 4096 像素 CMOS 阵列 | 200–1100 nm，可按光栅配置 | 全系列约 `0.05–20 nm`；1800 l/mm、10 µm 狭缝约 `0.09–0.11 nm`，单次跨度约 `89–142 nm` | 公开产品页/数据表未给出统一波长准确度 | 未给出统一重复性；需按校准证书确认 | 若单通道覆盖完整 130 nm，分辨率与最短条纹接近，风险较高；高分辨配置会牺牲单次波段 |
| Ocean Optics HR4 | 高分辨率阵列光谱仪 | 约 190–1100 nm，可配置 | 25 µm 狭缝约 `0.13–1.16 nm` | 产品表未给出统一绝对准确度 | 热波长漂移 `0.02 nm/°C` | 最佳分辨率仍大于 450 nm 端条纹周期，不适合直接保留 1 mm 腔全部条纹 |
| Hamamatsu C16449MA-02 | 2048 像素微型阵列 | 200–600 nm | 典型 `0.45 nm`，最大 `0.7 nm` | 产品页未给出 | 产品页未给出 | 覆盖波段，但分辨率明显不足 |
| Thorlabs CCS100 | 紧凑 CCD 光谱仪，旧型号资料 | 350–700 nm | 厂家旧资料称 `<0.5 nm FWHM @435 nm` | 未单列绝对准确度 | 未单列 | 覆盖波段，但分辨率明显不足；不作为新系统首选 |
| Bristol 771A/771B | 激光频谱分析仪 | 检测器配置覆盖约 375 nm–12 µm | 最高 `2 GHz`；在 515 nm 约 `0.0018 nm` | 771A `±0.2 ppm`，771B `±0.75 ppm` | 连续 He-Ne 校准 | 数值优秀，但面向 CW/高重复频率窄线宽激光，不是宽带反射谱仪，不能直接替代前述 OSA |

### 3.2 其他公开参数

| 型号 | 灵敏度/噪声或动态范围 | 采样与速度相关信息 | 采购前必须确认 |
|---|---|---|---|
| AQ6373E | 约 `-60 dBm @400–500 nm`、`-80 dBm @500–1000 nm` | 扫描式；速度随跨度、分辨率和采样数变化 | 450–500 nm 灵敏度较差；0.01 nm 是否对应所选 High Resolution 订货型号 |
| AQ6374E | 约 `-70 dBm @400–900 nm` | 最大数据点数 `200001` | 0.05 nm ILS 对 1 mm 条纹可见度的实际影响 |
| OSA201C | OSA201C 噪声底约 `-60 dBm/nm` | 傅里叶变换架构；宽带和波长计模式指标不同 | 只能采用宽带光谱模式指标；不要把窄线宽波长计 `±1 ppm` 混入宽带反射测量 |
| AvaSpec-ULS4096CL-EVO | SNR 约 `335:1`，动态范围约 `3600` | CMOS 阵列，适合快速单帧 | 光栅、狭缝和波段必须作为一个完整配置询价；要求厂家提供准确度和 ILS 实测 |
| Ocean HR4 | 单次扫描 SNR 约 `250:1`，动态范围约 `1300:1` | 阵列式快速采集 | 分辨率不足是主要限制，增加插值点数无效 |
| C16449MA-02 | 16 bit 输出、2048 像素 | 微型阵列 | 更适合低分辨率光谱监测，不适合本项目长腔相位反演 |
| Bristol 771A/771B | 光学抑制比大于 40 dB（依型号/条件） | 适合激光谱和波长测量 | 确认光源线宽、重复频率和功率；宽带源不能按激光模式使用 |

## 4. 常见通信波段 OSA：指标不能外推

下表用于解释为什么“别的 OSA 写着 `±0.02 nm`”不能直接成为本项目 `450–580 nm` 的噪声依据。

| 品牌与型号 | 波段 | 分辨率 | 波长准确度 | 为什么不能直接用于当前项目 |
|---|---:|---:|---:|---|
| Yokogawa AQ6370E | 600–1700 nm | 最小设置 `0.02 nm` | 标准型 `±0.02 nm @1450–1620 nm`，全波段约 `±0.1 nm`；高性能型局部可到 `±0.01 nm` | 起始波长 600 nm，不覆盖 450–580 nm；高准确度仅在通信波段 |
| Yokogawa AQ6380 | 1200–1650 nm，特殊版本可到 900 nm | 最小设置 `0.005 nm` | `±0.005 nm @1520–1570 nm`，其他规定波段 `±0.01/0.05 nm` | 完全不覆盖可见波段 |
| Anritsu MS9740B | 600–1750 nm | `0.03–1 nm` | `±0.02 nm` 只在 `1520–1620 nm` 和规定选件/分辨率下；较宽波段可为 `±0.3 nm` | 不覆盖 450–580 nm；`±0.02 nm` 是有条件的通信波段指标 |

## 5. 对 V9 噪声等级的直接含义

### 5.1 不能用单一“产品最大误差”覆盖所有仪器

本次对比表明，可见光高分辨仪器之间的公开指标跨度很大：

- OSA201C 宽带模式给出 `±2 ppm`，在 450–580 nm 约为 `±0.0009–0.0012 nm`；
- AQ6373E 的详细规格给出 `±0.2 nm @400–1100 nm`，而 `±0.05 nm` 是 633 nm 校准点指标；
- 阵列光谱仪常只公开分辨率和热漂移，不公开统一的绝对波长准确度；
- 通信 OSA 的 `±0.01–0.02 nm` 不适用于当前波段。

因此 V9 当前 `calibration_residual_max_nm = 0.02/0.08/0.12` 不能被称为“通用光谱仪 low/medium/high”。它只能在选定具体仪器和校准流程后重新解释。

### 5.2 波长误差对 1 mm 腔的数量级

忽略膜层和角度耦合时，均匀波长尺度误差造成的腔长相对误差一阶近似为：

$$
\frac{|\delta L|}{L}\approx\frac{|\delta\lambda|}{\lambda}.
$$

在 `L=1 mm`、`lambda=515 nm` 时：

| 波长误差 | 腔长误差数量级 |
|---:|---:|
| 0.001 nm | 1.9 nm |
| 0.005 nm | 9.7 nm |
| 0.020 nm | 38.8 nm |
| 0.050 nm | 97.1 nm |
| 0.200 nm | 388 nm |

该估算只描述整体尺度误差；V9 的平滑高阶校准残差还会改变局部条纹间距，不能完全用一个比例因子吸收。

## 6. 选型与建模建议

### 6.1 若目标是 1 mm 腔的高精度离线反演

1. **先验证 OSA201C 宽带模式**：公开的 `7.5 GHz` 分辨率和 `±2 ppm` 光谱准确度最接近需求；用实际样品确认功率、动态范围、速度和输出轴。
2. **评估 AQ6373E High Resolution**：`0.01 nm` 分辨率合适，但必须用 450–580 nm 多条可追溯谱线重新评估校正后残差，不能只引用 633 nm 单点准确度。
3. **需要高速阵列采集时做定制论证**：单通道同时覆盖 130 nm 与 `<=0.03 nm` 分辨率存在明显权衡，可能需要多通道、窄波段分段或更低腔长。
4. **不把 Bristol 771 作为宽带反射谱候选**：它可用于窄线宽激光和校准光源，但不代表宽带样品谱的采集能力。

### 6.2 采购或实验验收清单

- 指定光栅、狭缝、探测器和波段下的 ILS/FWHM，而非只看“最高分辨率”；
- 450–580 nm 全波段的 wavelength accuracy，不接受只给单个校准线；
- 校准后 residual-versus-wavelength 曲线；
- 重复性、温度系数、预热时间和重新校准周期；
- 原始采样间隔、是否插值、最大采样点数；
- sample、reference、dark 三次采集的线性度、噪声和饱和范围；
- 实际采集速度与目标分辨率/波段/平均次数的组合值。

### 6.3 V9 下一步参数化建议

在具体仪器未确定前，建议保留两套独立仿真口径：

- **算法压力测试**：继续使用 `0.02/0.08/0.12 nm`，但命名为 `stress_1x/stress_4x/stress_6x`；
- **设备可追溯测试**：选定型号后，使用其校准证书或实测多谱线残差生成平滑随机曲线，并把分辨率作为 ILS 同时加入数据生成与反演模型。

## 7. 厂家官方来源

1. [Yokogawa AQ6373E Visible Wavelength Optical Spectrum Analyzer](https://tmi.yokogawa.com/us/solutions/products/optical-measuring-instruments/optical-spectrum-analyzers/aq6373e-visible-wavelength-optical-spectrum-analyzer-350-1200-nm/)
2. [Yokogawa AQ6374E Wide Wavelength Range Optical Spectrum Analyzer](https://tmi.yokogawa.com/solutions/products/optical-measuring-instruments/optical-spectrum-analyzers/aq6374e-wide-wavelength-range-optical-spectrum-analyzer-350-1750-nm/)
3. [Thorlabs Redstone and OSA Series brochure](https://www.thorlabs.com/dsp_BrochureDownload.cfm?id=92)
4. [Thorlabs OSA201C/OSA205 family brochure](https://www.thorlabs.com/images/TabImages/OSA205_Brochure.pdf)
5. [Avantes AvaSpec-ULS4096CL-EVO](https://www.avantes.com/products/spectrometers/starline/avaspec-uls/avaspec-uls4096cl-evo/)
6. [Avantes AvaSpec-ULS4096CL-EVO datasheet](https://www.avantes.com/content/uploads/2020/11/DS-Spec-AvaSpec-ULS4096CL-EVO-200702.pdf)
7. [Ocean Optics HR4 product sheet](https://www.oceanoptics.com/wp-content/uploads/2025/04/Ocean_HR4_Product-Sheet.pdf)
8. [Hamamatsu C16449MA-02](https://www.hamamatsu.com/eu/en/product/optical-sensors/spectrometers/mini-spectrometer/C16449MA-02.html)
9. [Thorlabs CCS100 legacy catalog](https://www.thorlabs.com/catalogpages/Obsolete/2025/CCS200.pdf)
10. [Bristol Instruments 771 Series Laser Spectrum Analyzer](https://www.bristol-inst.com/bristol-instruments-products/spectrum-analyzers/771-series-laser-spectrum-analyzer/)
11. [Yokogawa AQ6370E Telecom Optical Spectrum Analyzer](https://tmi.yokogawa.com/us/solutions/products/optical-measuring-instruments/optical-spectrum-analyzers/aq6370e-telecom-optical-spectrum-analyzer-600-1700-nm/)
12. [Yokogawa AQ6380 Optical Spectrum Analyzer](https://tmi.yokogawa.com/us/solutions/products/optical-measuring-instruments/optical-spectrum-analyzers/aq6380-optical-spectrum-analyzer/)
13. [Anritsu MS9740B Optical Spectrum Analyzer](https://www.anritsu.com/en-us/test-measurement/products/ms9740b)

## 8. 适用边界与待确认项

- OSA 页面所称“resolution setting”不一定等同于最终实测 ILS FWHM，必须按仪器手册和验收数据确认。
- ppm 指标按当前波长线性换算；例如 `2 ppm × 515 nm = 0.00103 nm`。
- GHz 到 nm 的换算采用 `Delta lambda approximately lambda squared times Delta nu divided by c`，因此随波长变化。
- 本页未纳入没有可核验官方规格的二手仪器和只在经销商页面出现的型号。
- 当前尚未确定项目最终采购型号，也没有本机校准证书，因此本文用于缩小候选范围和修正仿真口径，不构成采购验收结论。
