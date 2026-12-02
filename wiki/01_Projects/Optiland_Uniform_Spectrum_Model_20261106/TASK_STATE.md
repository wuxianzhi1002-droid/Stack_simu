# TASK_STATE — TASK_OPTILAND_UNIFORM_SPECTRUM_20261106_01

## 目标与完成状态
在冻结的 Optiland 光学几何基础上，用200–600nm恒定光谱功率密度、零附加谱线，重新前向渲染两档合成science CCD；用原独立平场/标定/盲提取恢复输入等效谱，并完成全带均匀性、守恒、采样差异、图形及哈希归档。**任务已完成，本地独立审查通过限定的L2数值验收。**

## 输入定义
- 输入量为光谱功率密度，不是恒定光子密度。`S0=1.2018309886183793e-12 W/nm`，200–600nm总输入功率`4.807323954473517e-10 W`，额外线数0。
- 保持假设eta、QE、曝光、暗电流等与上一闭环相同。均为合成假设，不是实测效率/相机数据。

## 权威输出与结果
- 粗档science CCD：`work/01_simulation_models/optiland_uniform_spectrum_20261106_v1/science_ccd_uniform_step005.npz`，80,045单元。
- 主档science CCD：`.../science_ccd_uniform_step0025.npz`，160,046单元，实际独立前向渲染；比较使用冻结旧平场0.005nm，不曾以旧平场缩放替代science帧。
- 恢复表：`.../recovered_uniform_step0025.csv`；40,000/40,000个0.01nm箱有效。总恢复功率`4.807430672602124e-10 W`，相对误差`2.21990716e-5`；39980个内部箱RMS相对偏差`0.5737043%`、最大绝对偏差`4.9935579%`。所有指定门槛通过，其中最大偏差接近5%门槛。
- 最差order66 RMS `1.25814%`；全87个FSR边界±0.1nm扫描中的最差为order68/67、387.803810nm，边界窗最大绝对残差`3.82766%`。细粗像元图相对L1差`0.921788%`；解释为独立光谱网格与固定平场采样/几何像元重映射差异，不作为全面光学/瞳面收敛声明。
- 细帧沉积光功率约`120.183098862 pW`；预计光电子数`19,360,503.331808`，与独立解析预算相符；能量预算绝对残差`4.31e-22 W`、相对残差`8.96e-13`。
- 同网格0.005nm science相对平场的比例相消只作代数一致性控制。0.0025nm主档保留残差尖峰，无平滑处理。

## 验证边界
- 独立审查v2重新检查两档像元数组、W/电子/ADU/波长单位、盲核心CSV复算、0/0.5/2倍线性、提取电子账和理论误差条，结果通过。审查记录：`wiki/01_Projects/Optiland_Uniform_Spectrum_20261106/INDEPENDENT_UNIFORM_REVIEW_v2.md`。
- 这是缓存原生几何Optiland光线核下的合成、无随机噪声期望帧；未重追光学系统。非相机实测，无波动衍射PSF，无法从无谱线的均匀输入判断分辨率；未验证0.02/0.04nm分辨率、实测QE/透过率或瞳面/狭缝求积收敛。

## 复现和归档
- 配置：`work/01_simulation_models/optiland_uniform_spectrum_20261106_v1/final_config.json`。
- 复现：同目录`REPRODUCE.md`。
- 结果：`uniform_validation_summary.json`、`uniform_metrics_by_order.csv`、`uniform_fsr_edge_metrics.csv`、`uniform_residuals.csv`、四张PNG图。
- 完整manifest：`final_manifest.json`，SHA256 `72b762bc536fc54d8d87ffd8ba03682ef3098528091e6e1b2e64d489f64f35dd`；验证5份代码、9份输入、25份输出和88份重用原生锚点逐文件哈希。旧闭环final manifest SHA256仍为`39f30d2993720403be935d1ebf3ab687d9df4bd86be45265e32d9c896a709df6`。
