---
type: method
status: draft
created: 2026-08-18
updated: 2026-08-18
sources:
  - ../../../work/01_simulation_models/01_Lumerical_Workflow/main_v9.py
  - ../../../work/01_simulation_models/01_Lumerical_Workflow/prompt.txt
  - ../../../work/04_results_and_datasets/static_stackrt_v9_20260817_175345/simulation_manifest.json
  - ../../../work/04_results_and_datasets/v8_v9_result_comparison_20260818/v8_v9_detailed_comparison_report.md
tags:
  - V9
  - noise-model
  - uncertainty
  - spectrometer
  - Monte-Carlo
---

# V9 噪声等级设置依据与规格边界

## 一句话结论

当前 V9 的 `low / medium / high` 是为了拉开敏感度而设置的**接近上限压力样本**，不是依据某一台实际仪器标定证书建立的概率分布。若实际光谱仪的波长最大允许误差是 `±0.02 nm`，则当前 `calibration_residual` 的 low 应解释为“接近产品规格上限”，medium `0.08 nm` 和 high `0.12 nm` 应解释为 `4× / 6×` 超规格压力测试，而不能解释为正常运行时的中、高噪声。

## 1. 本文回答的问题

本文针对 `main_v9.py` 当前噪声参数回答：

1. 每个 low、medium、high 数值来自哪里；
2. 是否存在文献或产品规格支持；
3. 当前等级是产品规格内还是规格外；
4. `0.02 nm` 应解释为分辨率、准确度还是校正残差；
5. high 应代表最大允许误差还是超规格压力测试；
6. 后续如何把工程敏感度测试改成可追溯的不确定度模型。

本文不修改 V9 代码和既有数据集，只审核当前参数口径。

相关的具体产品规格对比见：[[Spectrometer_Resolution_Accuracy_Comparison_20260818]]。

## 2. 当前代码中的真实抽样含义

`main_v9.py` 将每个表格值称为“最大幅度”，但 realization 并不是在零到最大值之间抽样，而是：

$$
|x| \sim U(0.8x_{max}, x_{max}).
$$

对可正可负的变量，再随机选择符号；对角度和随机曲线峰值等变量，只取正幅值。也就是说，任意非 clean realization 都被有意放在该等级上限附近。

例如 `calibration_residual_max_nm = 0.020` 时，实际曲线最大绝对值位于 `0.016–0.020 nm`，而不是常见的小误差集中在零附近。

对于随机符号的标量，这种“上限壳层抽样”的均方根约为：

$$
\operatorname{RMS}(x) \approx 0.902x_{max}.
$$

如果厂家只给出最大允许误差 `±E`，计量学中缺少其他信息时通常可把它作为矩形分布边界，此时标准不确定度是：

$$
u = \frac{E}{\sqrt{3}} \approx 0.577E.
$$

NIST 的 Type B 不确定度指南明确指出，厂家规格、校准证书和既有经验可以作为 Type B 信息来源；若只知道上下限且没有更好的分布信息，可采用矩形分布。[NIST Type B uncertainty](https://pml.nist.gov/cuu/Uncertainty/typeb.html) BIPM 的 GUM 及其 Monte Carlo 补充则要求明确输入量分布和覆盖含义，而不是只给一个“noise level”名称。[JCGM 100:2008](https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf)；[JCGM 101:2008](https://www.bipm.org/en/doi/10.59161/jcgm101-2008)

因此当前 V9 的三档数据适合回答“接近给定上限时算法是否失效”，不适合直接回答“真实设备日常运行的期望精度是多少”。

另一个命名问题是 `n_real_sigma_rel`、`k_sigma_rel`、`frame_gain_sigma_rel`：代码并没有把它们作为正态分布标准差使用，而是作为上述 `80%–100%` 幅度上限使用。后续应改名为 `*_max_rel`，或者真正按标准差进行正态抽样。

## 3. 分辨率、准确度、重复性和残差不能混用

### 3.1 定义

- **光谱分辨率**：仪器区分相邻谱线的能力，通常与 ILS/RBW/FWHM 有关。
- **采样间隔**：输出波长数组相邻点的间隔，不等于分辨率。
- **波长准确度**：报告波长与可追溯真值之间的最大偏差或不确定度。
- **波长重复性**：相同条件重复测量时波长结果的离散程度。
- **校正后残差**：完成 offset、scale、多项式或谱线校正后仍残留的波长轴误差。

V9 的 `calibration_residual_max_nm` 对应最后一项，而不是光谱分辨率。

### 3.2 为什么不能看到“0.02 nm”就直接作为波长误差

以公开产品为例：

- Yokogawa AQ6370 系列资料中，某些型号的最小分辨率设置是 `0.02 nm`，但准确度根据型号和波段可以是 `±0.01 nm`、`±0.02 nm`、`±0.05 nm`、`±0.1 nm` 或更大。[AQ6370 series specifications](https://web-material3.yokogawa.com/BUAQ6370SR-20EN.pdf)
- 面向可见波段的 AQ6373 官方资料给出约 `0.02 nm` 分辨率设置，同时给出 `±0.05 nm` 波长准确度；两者不是同一个指标。[AQ6370/AQ6373 bulletin](https://cdn.tmi.yokogawa.com/files/uploaded/BUAQ6370SR_01EN_010.pdf)
- Anritsu MS9740B 的 `±20 pm = ±0.02 nm` 准确度只适用于其规定的通信波段和分辨率条件，不能直接外推到 450–580 nm。[Anritsu MS9740B specifications](https://www.anritsu.com/en-us/test-measurement/products/ms9740b)

因此，除非已经确认具体型号、波段、光纤条件、校准条件和规格项目，否则不能把“0.02 nm”笼统称为光谱仪最大误差。

## 4. 当前参数总表与依据分类

### 4.1 分类标记

- **A：可由同类产品规格支持量级**，但仍需实际型号确认；
- **B：工程敏感度假设**，只有量级参考，没有当前系统的直接证据；
- **C：明确的超规格压力测试**；
- **D：定义或参数化仍不充分，不能与产品规格直接对应**。

| 噪声参数 | low | medium | high | 当前依据与判断 | 分类 |
|---|---:|---:|---:|---|---|
| `n_real_sigma_rel` | 0.05% | 0.20% | 0.50% | 与椭偏仪可达到的折射率准确度/重复性同量级，但真实膜系还包含沉积批次差异 | A/B |
| `k_sigma_rel` | 1% | 5% | 10% | 没有统一产品依据；当 $k\approx0$ 时相对误差定义不稳定 | D |
| `angle_max_deg` | 0.01° | 0.05° | 0.10° | 可与旋转台量级比较，但代码角度是 RefReflector 内角，不是机械 Air 角 | D |
| `source_center_drift_max_nm` | 0.020 nm | 0.080 nm | 0.200 nm | 来自工程上限和既定 `0.2 nm` hard limit，没有对应实际光源标定数据 | B/C |
| `source_power_curve_peak_rel` | 0.20% | 1.00% | 5.00% | 可与宽带源稳定度作量级比较，但当前变量是谱形峰值，不是总功率 CV | A/B/C |
| `axis_offset_max_nm` | 0.0002 nm | 0.001 nm | 0.005 nm | V9 中属于可被估计校正轴包含的映射项，不是最终绝对准确度 | B |
| `axis_scale_max_ppm` | 10 ppm | 30 ppm | 60 ppm | 工程分解参数，需由多条校准谱线拟合协方差确定 | B |
| `thermal_drift_max_nm` | 0.001 nm | 0.005 nm | 0.020 nm | 可借温度系数量级解释，但缺少本机 $d\lambda/dT$ 和温度记录 | A/B |
| `calibration_residual_max_nm` | 0.020 nm | 0.080 nm | 0.120 nm | low 可视为较好校正或接近 `±0.02 nm` 规格上限；medium/high 通常应视为超规格压力 | A/C |
| `frame_gain_sigma_rel` | 0.02% | 0.10% | 0.50% | 归一化后整帧增益残差的工程值，不是原始探测器 SNR | B |
| `reflectance_offset_sigma_abs` | 0.0002 | 0.001 | 0.005 | 即 0.02、0.1、0.5 个反射率百分点；不是 dark current | B/D |

## 5. 各噪声项的详细依据

### 5.1 材料 $n,k$

当前值：

| 等级     | $\Delta n/n$ 上限 | $\Delta k/k$ 上限 |
| ------ | --------------: | --------------: |
| low    |           0.05% |              1% |
| medium |           0.20% |              5% |
| high   |           0.50% |             10% |

HORIBA UVISEL 的公开性能资料以 NIST SiO2/Si 标准样品为例，给出了折射率准确度约 `0.002`、重复性约 `0.0001` 的量级。[HORIBA UVISEL performance](https://www.horiba.com/usa/scientific/products/detail/action/show/Product/uvisel-plus-1382/) 对 $n\approx1.5$，当前三档相对误差约对应绝对误差 `0.00075 / 0.003 / 0.0075`：low 介于高质量重复性和准确度之间，medium 约为准确度量级，high 更接近材料模型或工艺失配压力测试。

但该产品示例不能直接代表 HSQ、PSS、SOC、TiO2 和 Cu 的真实不确定度。实际误差通常同时来自：

- 椭偏仪测量不确定度；
- 色散模型选择；
- 膜层密度、孔隙率、固化和温度；
- 批次和晶圆内不均匀性；
- $n,k$ 与膜厚的拟合相关性。

`k` 尤其不应统一使用相对误差：透明材料的 $k$ 接近零时，1% 或 10% 没有稳定物理意义。建议改成材料分组的绝对 $\Delta k$、色散模型参数协方差，或从多片椭偏数据直接抽样。

**判断**：当前 $n$ 三档有量级参考，但不是当前材料的可追溯依据；$k$ 三档主要是工程假设。

### 5.2 角度

当前代码的角度不是实验台空气中的机械角，而是 TMM 第一入射介质 RefReflector 内的角度。近法向时有近似关系：

$$
\theta_{air}\approx n_{reflector}\theta_{reflector}.
$$

若 $n_{reflector}\approx5.8284$，当前三档约对应 Air 角：

| reflector 内角 | 近似 Air 角 |
| -----------: | -------: |
|        0.01° |   0.058° |
|        0.05° |   0.291° |
|        0.10° |   0.583° |

Newport RGA150 官方规格给出典型角度准确度约 `±0.004°`、保证准确度约 `±0.008°`；这说明 `0.01°` 是精密旋转平台机械准确度附近的量级，而 `0.05°/0.10°` 可作为较差安装或压力测试。[Newport RGA150](https://www.newport.com/p/RGA150)

但是产品机械角不能直接与 RefReflector 内角比较。必须先明确外部机械角、第一介质角和 Air 腔角之间的坐标约定，并通过 Snell 定律换算。

**判断**：当前数值可用于敏感度覆盖，但没有直接产品对应；若外部角度先验是 `0.01° Air`，换算到 reflector 内角约为 `0.0017°`，远小于当前 low。

### 5.3 光源中心漂移

当前三档为 `0.020 / 0.080 / 0.200 nm`，表示高斯宽带包络中心移动，而不是光谱仪波长轴移动。

对于真实宽带灯、LED、SLED 或超连续谱，谱形变化通常不能仅用“中心波长”概括。中心漂移可能来自温度、驱动电流、老化和耦合变化，不同光源的物理机制差异很大。当前三档没有对应具体光源型号或温度系数，其中 `0.2 nm` 主要来自项目此前规定的 hard limit。

**判断**：三档属于工程敏感度参数；在获得实际光源前，不应标注为产品 low/medium/high。更可靠的方式是采集一组参考源谱，对源谱比值做 PCA 或低阶基函数建模，再从实测系数分布抽样。

### 5.4 光源功率谱形变化

当前 `source_power_curve_peak_rel` 为 `0.2% / 1% / 5%`，表示平滑谱形曲线相对变化的峰值，而不是整帧总功率标准差。

公开产品可以提供量级参考：

- Thorlabs 稳定宽带源资料给出输出功率稳定度 `<0.05%`、典型小时漂移 `0.01%` 和典型温度漂移 `0.1%/°C`。[Thorlabs stabilized broadband source](https://www.thorlabs.com/catalogpages/obsolete/2016/SLS201.pdf)
- Excelitas 脉冲氙灯源公开规格给出稳定度 `<1% CV`。[Excelitas LS-6](https://www.excelitas.com/product/ls-6-6w-pulsed-xenon-light-sources)

因此，若只做粗略量级判断：

- low 0.2%：高于高性能稳定灯的规格，但低于一般 `<1%` 脉冲氙灯等级；
- medium 1%：接近一般稳定脉冲源的规格上限；
- high 5%：明显属于失稳或超规格压力测试。

但“输出功率稳定度”与“全波段谱形峰值变化”不是同一指标，不能直接等号连接。需要实测每个波长的 sample/reference 比值随时间变化。

### 5.5 Axis offset、axis scale 与 thermal drift

这三项在 V9 中定义真实像素映射：

$$
\lambda_{physical}
=
\lambda_{nominal}
+Delta\lambda_{offset}
+s(\lambda-\lambda_0)
+Delta\lambda_{thermal}.
$$

它们随后被包含在光谱仪输出的 `estimated_calibrated_wavelengths` 中，因此是**可观测并可校正的轴变化**，不是反演看不到的最终残差。

在 450–580 nm 波段，半带宽是 65 nm，scale 在波段边缘对应：

| 等级     |  scale |       边缘位移 | offset + scale edge + thermal 的最坏三角界 |
| ------ | -----: | ---------: | -----------------------------------: |
| low    | 10 ppm | 0.00065 nm |                           0.00185 nm |
| medium | 30 ppm | 0.00195 nm |                           0.00795 nm |
| high   | 60 ppm | 0.00390 nm |                           0.02890 nm |

Hamamatsu 某些紧凑型光谱仪给出 `0.02 nm/°C` 的波长温度系数量级。[Hamamatsu mini-spectrometer FAQ](https://www.hamamatsu.com/eu/en/support/faqs/mini-spectrometer.html) 如果当前仪器具有相近系数，则 thermal 的 `0.001 / 0.005 / 0.020 nm` 大致对应 `0.05 / 0.25 / 1°C` 温度变化。该换算只用于说明量级，不能替代本机测试，因为仪器结构和分辨率不同。

NIST 和 Hamamatsu 的校准资料都说明，阵列光谱仪通常通过标准谱线建立像素到波长的多项式映射；校准后应检查全波段残差，而不是只给一个整体 offset。[NIST CCD spectrometer calibration](https://www.nist.gov/publications/procedures-wavelength-calibration-and-spectral-response-correction-ccd-array)；[Hamamatsu spectrometer technical information](https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/mini-spectrometer_kacc9003e.pdf)

**判断**：当前 offset/scale/thermal 数值是合理的工程分解，但没有实际校准拟合协方差支持。下一步应由多条谱线在不同温度下的重复校准结果确定。

### 5.6 Absolute accuracy / calibration residual

当前三档为 `0.020 / 0.080 / 0.120 nm`。代码先生成相关长度 30 nm 的平滑曲线，再去掉常数项和线性项，最后把最大绝对值缩放到目标幅度。因此这里表示“offset 和 scale 校正后仍存在的高阶波长残差峰值”。

Hamamatsu 的光谱仪校准技术资料展示了高阶多项式校准后的残差示例，图示量级约在 `±0.04–0.05 nm` 内；这说明平滑高阶残差模型本身有现实依据，但具体幅度高度依赖仪器。[Hamamatsu wavelength calibration](https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/mini-spectrometer_kacc9003e.pdf)

对于 450–580 nm 的公开 OSA 示例，AQ6373 的分辨率可到 `0.02 nm`，波长准确度约为 `±0.05 nm`。因此当前 low `0.02 nm` 可以解释为较好校正后的残差压力，medium/high 则超过该产品示例的准确度量级。

如果项目实际仪器的校准证书明确给出最大波长误差 `±0.02 nm`，则应采用以下解释：

| 当前标签   |     当前峰值 | 相对 `0.02 nm` 产品上限 | 正确语义                       |
| ------ | -------: | ----------------: | -------------------------- |
| low    | 0.020 nm |                1× | 接近规格上限的 in-spec worst case |
| medium | 0.080 nm |                4× | out-of-spec stress         |
| high   | 0.120 nm |                6× | severe out-of-spec stress  |

不能再把三档都描述成设备正常运行噪声。

### 5.7 Detector gain 与 reflectance offset

当前探测器模型在参考归一化之后执行：

$$
R_{measured}
=
R_{normalized}(1+g)+b.
$$

其中 $g$ 为整帧增益误差，$b$ 为反射率绝对偏置。三档分别是 `0.02% / 0.1% / 0.5%`。

Yokogawa AQ6370 系列公开资料给出过 `±0.05 dB` 等级的 level linearity，换算为功率比约为 `±1.16%`；但这属于 OSA 电平线性度，并不等于经过 sample/reference 相除后的残余增益。[AQ6370 series specifications](https://web-material3.yokogawa.com/BUAQ6370SR-20EN.pdf) 当前最高 0.5% 可以作为较好的归一化残差工程值，但没有本机实验支持。

当前模型没有包含：

- dark current 与暗谱扣除；
- read noise；
- shot noise；
- 参考谱自身噪声；
- 探测器随波长的响应残差；
- 饱和、非线性和曝光时间。

Hamamatsu 的光谱测量技术说明明确指出，暗信号、暗电流散粒噪声和光子散粒噪声都会限制光度精度。[Hamamatsu spectroscopy measurement note](https://hub.hamamatsu.com/us/en/technical-notes/spectrometers/achieve-a-valid-spectroscopic-measurement0.html)

**判断**：当前 detector 三档只能解释为归一化后 gain/offset 敏感度，不是完整探测器产品模型；变量名中的 `sigma` 同样不符合实际抽样方式。

## 6. high 应该是产品最大误差还是超过产品最大误差

答案取决于研究目标，但标签必须明确。

### 6.1 如果目标是预测正常设备精度

建议：

- low：典型重复性或实测 Type A 标准差；
- medium：典型工作条件下的组合标准不确定度；
- high：厂家保证上限或校准证书覆盖区间；
- 另设 `stress`：超过产品上限的失准、老化或故障情景。

此时 high 不应远超产品最大允许误差。

### 6.2 如果目标是算法鲁棒性和失效边界

high 可以超过产品最大误差，但必须命名为：

- `out_of_spec_2x`；
- `out_of_spec_4x`；
- `severe_stress_6x`。

这类结果只能回答算法在设备失准时如何退化，不能用于声明系统日常测量精度。

### 6.3 对当前 V9 的推荐解释

当前 V9 更接近第二类：

- low：较小但仍接近人为上限的压力样本；
- medium：明显退化条件；
- high：严重压力或失准条件。

其中 `calibration_residual=0.02/0.08/0.12 nm` 若以 `0.02 nm` 为设备最大允许误差，应分别重标为：

```text
spec_limit / out_of_spec_4x / severe_stress_6x
```

而不是 low / medium / high。

## 7. 建议的下一版等级体系

### 7.1 推荐的四档语义

| 新标签 | 数据来源 | 抽样建议 | 用途 |
|---|---|---|---|
| `typical` | 重复测量 Type A 数据 | 拟合实测分布，通常接近高斯或经验分布 | 日常精度 |
| `in_spec` | 校准证书或厂家规格 | 按证书覆盖因子换算；未知时用矩形分布 | 规格内鲁棒性 |
| `spec_limit` | 最大允许误差 | 边界或 80%–100% 壳层抽样 | 最坏规格内情况 |
| `out_of_spec_stress` | 人为倍数 | 明确标注 2×、4×、6× | 失效边界 |

当前 `80%–100%` 抽样方式只适合 `spec_limit` 或 `stress`，不适合 `typical`。

### 7.2 如果暂时必须保留 low/medium/high

若实际产品最大波长误差确定为 `E_spec = 0.02 nm`，一种过渡方案是：

```text
low    = 0.005 nm   # 0.25 E_spec，仍需实测 repeatability 支持
medium = 0.010 nm   # 0.50 E_spec
high   = 0.020 nm   # 1.00 E_spec
stress = 0.080 / 0.120 nm
```

这只是标签和量级整理，不是最终计量学结论。真正的 low/medium 应由重复校准数据决定，而不是固定按 0.25/0.5 倍划分。

## 8. 建议采集的实际数据

要把当前 B/C/D 类参数升级为可追溯依据，至少需要：

1. **精确仪器型号和配置**：波段、光纤、狭缝、分辨率设置、积分时间和温度范围；
2. **波长校准重复数据**：使用多条已知谱线，拟合 offset、scale 和高阶 residual 的协方差；
3. **温度试验**：记录 $d\lambda/dT$，区分可校正热漂移和校正后残差；
4. **光源稳定性数据**：连续采集参考源谱，分离总功率、倾斜、曲率和局部相关谱形；
5. **样品、参考和 dark**：按同一曝光设置采集原始计数，估计 shot/read/dark/reference 噪声；
6. **材料数据**：多片、多位置椭偏测量，保存厚度与色散参数协方差；
7. **角度校准**：明确机械 Air 角与 TMM reflector 内角的转换和不确定度。

## 9. 当前结论的适用边界

- 当前数值可用于算法敏感度排序和压力测试；
- 当前数值不能直接用于宣称实际仪器的概率性测量精度；
- 公开产品资料仅用于提供量级和概念边界，不代表项目最终硬件；
- 在没有具体型号和校准证书前，不能断言 `0.02 nm` 是本系统的分辨率、准确度或校正后残差；
- 对 1 mm 腔，波长残差会被相位显著放大，所以规格外 stress 结果极差是符合物理预期的，不等价于正常设备条件下算法不可用。

## 10. 来源路径

### 本地代码与结果

- `../../../work/01_simulation_models/01_Lumerical_Workflow/main_v9.py`
- `../../../work/01_simulation_models/01_Lumerical_Workflow/prompt.txt`
- `../../../work/04_results_and_datasets/static_stackrt_v9_20260817_175345/simulation_manifest.json`
- `../../../work/04_results_and_datasets/v8_v9_result_comparison_20260818/v8_v9_detailed_comparison_report.md`

### 外部计量与产品资料

- [NIST Type B uncertainty evaluation](https://pml.nist.gov/cuu/Uncertainty/typeb.html)
- [BIPM JCGM 100:2008](https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf)
- [BIPM JCGM 101:2008 Monte Carlo supplement](https://www.bipm.org/en/doi/10.59161/jcgm101-2008)
- [NIST CCD array spectrometer calibration](https://www.nist.gov/publications/procedures-wavelength-calibration-and-spectral-response-correction-ccd-array)
- [Yokogawa AQ6370 series specifications](https://web-material3.yokogawa.com/BUAQ6370SR-20EN.pdf)
- [Yokogawa AQ6373 visible-band bulletin](https://cdn.tmi.yokogawa.com/files/uploaded/BUAQ6370SR_01EN_010.pdf)
- [Anritsu MS9740B specifications](https://www.anritsu.com/en-us/test-measurement/products/ms9740b)
- [Hamamatsu mini-spectrometer technical information](https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/mini-spectrometer_kacc9003e.pdf)
- [Hamamatsu spectroscopy measurement note](https://hub.hamamatsu.com/us/en/technical-notes/spectrometers/achieve-a-valid-spectroscopic-measurement0.html)
- [HORIBA UVISEL performance](https://www.horiba.com/usa/scientific/products/detail/action/show/Product/uvisel-plus-1382/)
- [Newport RGA150 rotation stage](https://www.newport.com/p/RGA150)
- [Thorlabs stabilized broadband source](https://www.thorlabs.com/catalogpages/obsolete/2016/SLS201.pdf)
- [Excelitas LS-6 pulsed xenon source](https://www.excelitas.com/product/ls-6-6w-pulsed-xenon-light-sources)

## 11. 待确认问题

1. 项目实际使用或计划使用的光谱仪型号是什么？
2. 所谓 `0.02 nm` 在该型号手册中究竟是 resolution、accuracy、repeatability 还是 calibration residual？
3. 该规格是否适用于 450–580 nm，而不是通信波段？
4. 是否已有校准证书、谱线校准数据、温度漂移数据和暗谱？
5. 实际角度先验是 Air 角、机械台角还是 RefReflector 内角？
6. 下一版数据集是要预测正常运行精度，还是继续寻找算法失效边界？
