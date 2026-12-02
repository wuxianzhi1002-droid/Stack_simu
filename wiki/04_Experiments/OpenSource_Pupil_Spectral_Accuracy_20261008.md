---
type: experiment
status: reviewed
created: 2026-10-08
updated: 2026-10-08
sources:
  - ../../work/02_analysis_code/open_optics_accuracy_20261008/
  - ../../work/04_results_and_datasets/open_optics_accuracy_20261008_run01/
tags:
  - numerical-convergence
  - continuous-pupil
  - coherent-cavity
  - spectral-interpolation
---

# 二维倾斜腔：连续 pupil 与波长节点加密验证

## 一句话结论

**连续 pupil 修正和更细谱节点已经实际验证。** 原硬边光斑的名义NA=0.0125配置通过本轮抽样空间检查；谱节点从5 nm加密至0.625 nm后，49个留出点的最大插值差从3.32×10⁻⁵降至2.00×10⁻⁸。小pupil的积分问题明显改善，但NA=0.002的N512空间网格仍失败，不能笼统宣称所有配置已通过。

## 1. 范围与模型口径

针对 [[OpenSource_2D_Tilt_Relay_Validation_20261002]] 的两类数值失败：小接收 pupil 的角谱积分不足，以及原硬边光斑的波长插值不足。保留 TMM、材料色散、多程相干叠加、矢量法向能流及严格 ILS/source/QE。原代码、结果与网页版本不覆盖；此次先在独立版本验证，不把尚未放行的修正自动并入网页。

| 参数 | 本轮设置 |
|---|---|
| gap / 四膜厚 | 100000 / 30 / 10 / 40 / 40 nm |
| 结构 | RF 下界面 → n=1 近真空腔 → HSQ/PSS/SOC/TiO₂/Cu |
| 入射角 / wafer 相对 RF 倾斜 | 0.1°；βx=0.0008°、βy=0.0006° |
| 照明 / 接收 ROI | 原 1 mm 硬边相干光斑；直径 200 μm、中心原点 |
| 接收 NA | 0.0003、0.002、0.0125；物理孔径保持不变 |
| 成像 / 路径 | RF 端口理想共轭，无离焦；prompt + 12 次 wafer 返回 |
| 波段 / 仪器 | 200–600 nm；内部0.002 nm、输出0.02 nm、Gaussian ILS FWHM0.02 nm |
| 判据 | 抽样最大绝对反射观测量差 < 2×10⁻⁵；不是高度置信区间 |

高度仍定义为 RF 原点对应位置的 h=−gap，不认证实际光学空间权重下的唯一表面高度。

## 2. 实际修改

1. 增加连续圆 pupil 接收模块：对有限窗口返回场求连续横向傅里叶变换，在真实圆孔内采用径向 Gauss–Legendre 与方位角积分，重建 ROI 内电场和磁场等价量，再积分法向能流。没有通过增大 NA 修复数值问题。
2. 对照径向/方位节点16/64→32/128→64/256；宽 pupil 单独追加128/512及短波加密。ROI 积分单独检查12/48→24/96。
3. 分离两种空间检查：W=1.6 mm 固定时 N=512→1024；窗口1.6→2.4→3.2 mm 时 N=512→768→1024，保持 Δx=3.125 μm。
4. 原硬边光斑的全波段修正节点5→2.5→1.25→0.625 nm逐级加密。腔载波和中心 TMM 复系数逐波长精确恢复，仅几何 Gram 修正插值；不在粗节点上直接插值腔条纹。四档统一采用49个直接场留出波长，既含端点和原最差点，也含全波段非节点检查；不是只在原五个波长检查。

连续积分只能改进接收端的积分，不恢复原腔传播中丢失的角谱或窗口外场。空间收敛与波长插值检查因此仍须独立完成。

## 3. 基础核验证

- 非均匀傅里叶变换对独立直接求和：复场相对差5.82×10⁻¹²。
- 接收模块完整两次变换与矢量 ROI Gram 对独立显式求和：相对差3.42×10⁻¹⁶。
- 圆孔积分面积与解析面积一致；比例复场反射率检查绝对差2.78×10⁻¹⁷。

这些检查验证变换、归一化和能流链路，不代替连续空间极限的收敛认证。

## 4. 主要结果

### 4.1 波长节点加密

| 节点间隔 | 节点数 | 最大留出绝对差 | 谱留出 RMS | 判定 |
|---|---:|---:|---:|---|
| 5 nm | 82 | 3.32×10⁻⁵ | 8.82×10⁻⁶ | 未通过 |
| 2.5 nm | 162 | 1.02×10⁻⁵ | 2.14×10⁻⁶ | 通过原门槛，但余量有限 |
| 1.25 nm | 323 | 8.25×10⁻⁷ | 1.23×10⁻⁷ | 通过，明显下降 |
| 0.625 nm | 645 | 2.00×10⁻⁸ | 3.31×10⁻⁹ | 通过，进一步下降 |

5 nm 最差点为251.553117647 nm；2.5与1.25 nm的最差点均为217.186529412 nm；0.625 nm的最差点为200 nm。这里是同一有限空间网格上的插值误差，不包含该网格相对连续空间极限的误差。

### 4.2 pupil、空间与 ROI

| 接收 NA | pupil积分加密最大差 | N512→1024最大差 | 保持Δx的窗口加密最大差 | N512配置判定 |
|---|---:|---:|---:|---|
| 0.0003 | 4.66×10⁻¹⁵ | 1.53×10⁻⁵ | 1.11×10⁻⁹ | 本轮抽样通过 |
| 0.002 | 2.61×10⁻¹⁴ | 2.52×10⁻⁵ | 1.70×10⁻¹⁰ | 空间网格未通过 |
| 0.0125 | 8.66×10⁻⁶ | 1.29×10⁻⁵ | 2.64×10⁻⁹ | 本轮抽样通过，有残余积分误差 |

小 pupil 的积分加密共检查6个波长：200、251.553117647、300.137、400、500.231、600 nm；空间/窗口及名义宽 pupil 检查为200、251.553117647、400、600 nm。两类检查不是同一采样范围，不能合并成全波段严格误差界。

- **小 pupil 的主要离散问题明显改善。** 窗口改变不再出现旧结果中约0.013的差异；但依然必须检查原腔传播的空间网格。
- **NA=0.002保留失败证据。** 最差点为251.553117647 nm；追加N1024→2048后差异1.29×10⁻⁵，通过该点门槛。支持采用更细网格，不等于N1024已经获得全波段认证。
- **名义宽 pupil 的短波积分仍需注意。** 200 nm处64/256→128/512差异8.66×10⁻⁶；128/512→256/1024差异9.49×10⁻¹⁵。独立接收模块默认采用较细的128/512；上述谱节点收敛序列显式固定64/256作同口径比较，不能忽略两种设置的区别。
- **ROI也有独立误差。** 名义NA下12/48→24/96，在4个波长中最大差5.74×10⁻⁶（200 nm）；小NA的ROI加密只在400 nm复核，差异约10⁻¹⁵。
- **联合加密参考通过4个检查点。** 同时将N512→1024、pupil64/256→128/512、ROI12/48→24/96，名义NA的最大差1.27×10⁻⁵。这是有限检查点间的差异，不是到连续极限的严格上界；各项误差不能仅凭单独通过就假定整体已满足任意精度。

### 4.3 全波段输出与主要判断

- 已生成名义硬边配置200–600 nm、20,001点光谱，使用0.625 nm几何节点、精确TMM系数与腔载波、原0.002 nm内部轴和严格ILS/source/QE。该输出采用谱节点序列的同一N512、pupil64/256、ROI12/48基准（没有采用加密），不冒称整段谱已全部用联合加密设置重算。
- **波长节点不足确实可通过加密改善。** 本轮不需要放宽门槛或增加拟合自由度；5 nm不应继续作为该硬边名义配置的默认可靠节点。
- **继续减小节点已不是本轮优先瓶颈。** 0.625 nm的留出误差远低于当前空间网格及短波pupil/ROI积分的差异；下一步优先用更细空间/接收积分验证，而非继续追求更小波长节点。
- **接收NA不必为数值稳定而增大。** 小NA的主要pupil离散问题已改善；NA=0.002仍需先补齐更细网格的多波长认证。单点N2048通过不替代这一任务。
- 本轮CPU float64/complex128；全波段节点加密与留出任务约44.2分钟，空间/pupil任务约38.0分钟，任务并行运行。包含大量独立加密检查和缓存生成，不是实际光谱仪采集时间，也不是单次网页forward的标准速度测试。

![分项收敛结果](../../work/04_results_and_datasets/open_optics_accuracy_20261008_run01/accuracy_overview.png)

![严格仪器输出光谱](../../work/04_results_and_datasets/open_optics_accuracy_20261008_run01/fullband_spectrum.png)

## 5. 适用范围与未完成项

本轮只认证名义结构与指定硬边照明下的抽样数值收敛。未进行新反演、盲初值搜索、全 bounds 或 D_h 验证；不增加拟合自由度，也不把数值误差当成实验仪器误差。RF 上表面、实际源相干模式集合、镀膜/窗口、真实 relay 和标定残差仍未纳入。

目前结果可支持在明确条件下继续受控仿真，不能据此声称实际实验或高度反演达到皮米精度。后续接入网页时，应显式保留空间、接收积分和节点加密档位，区分未通过配置；当前网页内核没有自动切换。

## 6. 文件与复现

- [独立代码目录](../../work/02_analysis_code/open_optics_accuracy_20261008/)：`receiver.py`、`run.py`、`checks.py`、`direct_check.py`、`extra_checks.py`、`combined.py`、`summarize.py`。
- [结果目录](../../work/04_results_and_datasets/open_optics_accuracy_20261008_run01/)：逐配置 Gram 缓存、pupil/空间/ROI/谱节点检查、严格仪器输出与审计。缓存只属于本轮名义参数，不能用于任意新结构。
- [最终摘要与哈希审计](../../work/04_results_and_datasets/open_optics_accuracy_20261008_run01/summary.json)、[节点加密结果](../../work/04_results_and_datasets/open_optics_accuracy_20261008_run01/spectral_convergence.json)、[空间/窗口检查](../../work/04_results_and_datasets/open_optics_accuracy_20261008_run01/space_window.json)、[严格光谱NPZ](../../work/04_results_and_datasets/open_optics_accuracy_20261008_run01/fullband_spectrum.npz)。已核查原空间模型源文件与历史名义光谱哈希未变；当前任务源代码、输入及结果摘要哈希一并保存。

在仓库根目录依次执行；已有本轮缓存可复用，旧研究数据不写入：

```powershell
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/02_analysis_code/open_optics_accuracy_20261008/run.py --stage smoke
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/02_analysis_code/open_optics_accuracy_20261008/run.py --stage pupil
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/02_analysis_code/open_optics_accuracy_20261008/checks.py
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/02_analysis_code/open_optics_accuracy_20261008/direct_check.py
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/02_analysis_code/open_optics_accuracy_20261008/extra_checks.py
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/02_analysis_code/open_optics_accuracy_20261008/combined.py
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/02_analysis_code/open_optics_accuracy_20261008/run.py --stage spectral
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/02_analysis_code/open_optics_accuracy_20261008/summarize.py
```
