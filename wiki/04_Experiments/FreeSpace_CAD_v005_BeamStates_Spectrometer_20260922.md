---
type: experiment
status: draft
created: 2026-09-22
updated: 2026-09-22
sources:
  - FreeSpace_CAD_v003_Stage04_Modeling_20260922.md
  - FreeSpace_CAD_v004_BeamPaths_20260922.md
  - ../../work/01_simulation_models/04_Mechanical_CAD/free_space_v005/beam_states/
tags:
  - cadquery
  - optical-rays
  - echelle
---

# v005：光束状态与光谱仪内部功能模型

## 两份 STEP 交付

最终构建 `20260922T100225Z_03e240`。均包含完整光学链、光束状态和光谱仪内部功能模型，不是只导出局部光路。

- [机械完整版 STEP](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v005/beam_states/outputs/20260922T100225Z_03e240/full_system_beam_states.step)：保留原有机械支承、腔体和辅助设备；源/光谱仪实心包络改为可隐藏的薄壳代理，移除旧的独立 CCD 保留空间，增加内部光学与 CCD 感光面。262 个实例/实体。
- [纯光学版 STEP](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v005/beam_states/outputs/20260922T100225Z_03e240/clean_optics_beam_states.step)：去除机械支架、底板、腔壳、外壳、镜座及辅助设备，仅保留 wafer、RF、BS、窗口玻璃、OAP、功能光阑、光源位置、内部光学、CCD 与光束。212 个实例/实体，其中多数是光路显示实体，并非212件光学器件。
- [纯光学总览](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v005/beam_states/outputs/20260922T100225Z_03e240/clean_optics_preview.png)
- [光谱仪内部预览](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v005/beam_states/outputs/20260922T100225Z_03e240/spectrometer_internal_preview.png)

仅两个最终 STEP 文件；原 v003/v004 均未覆盖，没有调用 SolidWorks。历史中间构建保留，不作为最终交付。

## 阅读颜色和分组

| STEP 分组 | 含义 | 不应理解成 |
|---|---|---|
| `EXTERNAL_GEOMETRIC_BEAMS`，绿色 | 中心源点所选4 mm瞳孔光线的传播包络：源发散、M1反射、准直照明、BS及平面界面折射 | 全光源NA都被收集，或按功率加权的完整光源分布 |
| 同组，红色 | 从200 μm局部ROI追迹、经现有field stop通过的镜面反射样本光线和包络 | wafer均匀漫反射、向整个接收NA发光 |
| `RECEIVE_ACCEPTANCE_NOT_FILLED`，浅青色 | 从单个物点出发的接收NA接受光锥，含M2/M3准直/聚焦功能 | 实际照明必然充满这个光锥 |
| `SPEC_F10_ACCEPTANCE_NOT_FILLED`，浅青色 | 光谱仪额定f/10接受光锥及准直段 | 实际光谱仪瞳孔已有40 mm光束 |
| `SPECTRAL_RAYS_MODEL`，多色 | 4个高阶次、每阶3个示例波长，经棱镜/光栅/再经棱镜到二维CCD | 实测谱图、完整阶次覆盖、衍射效率、光斑PSF |
| `SPECTROMETER_FUNCTIONAL_PROXY_NOT_FACTORY_CAD` | 根据厂家公开拓扑创建的功能器件 | 厂家真实内部处方或可制造CAD |

分组可独立隐藏。建议先打开纯光学版，观察光束状态；再隐藏两个 `ACCEPTANCE_NOT_FILLED` 组，查看当前照明条件下实际追迹的窄光束。STEP 导入器对透明度的支持不同；若显示为不透明，使用分组隐藏。

## 外部光束：本轮确实执行了什么

在保留 v003 光学表面、坐标、100 μm gap 和名义折射率1.47的条件下，新增独立几何光线追迹：

1. 在 M1 解析 OAP 上选择16个照明边界点，中心源点出发，计算反射方向。
2. 按真实路径经过 BS 反射、窗口和RF两面的折射，到达 wafer。
3. 对 wafer 采用镜面反射，依次反向通过RF/窗口、透射BS，在 M2/M3 解析抛物面上求交并反射。
4. 检查接收光瞳和50 μm圆形field stop，保留通过/被截样本；不把被截光线悄悄计入光谱仪输入。
5. 另用五个源位置（中心及100×180 μm FWHM轮廓的四个轴向位置）和九个ROI位置做确定性样本，数值求解能落在指定wafer位置的入射光线。

合计61条光线记录，0个追迹异常。45条源/ROI轮廓组合中24条通过当前圆形field stop与接收瞳孔。**24/45不是通量、概率、覆盖率或均匀照明面积比例**：这是稀疏边界样本，没有对真实光源亮度、角谱、源尾部、QE或透射率积分。边缘样本轻微被截说明200 μm ROI并非严格硬边无像差图像。

几何包络由样本在中心光线横截面的凸包投影并逐段放样。镜面处是显示用横截面，不是光束与曲面的完整交线；不能拿包络和镜片的交叠体积当机械碰撞。显示细线半径0.045 mm和极小截面保底半径0.001 mm均为CAD显示处理。光源标记球不是源强分布。

这不是有限相干传播或全宽带 TMM 仿真。没有计算RF参考场、多次腔反射、film各界面场、干涉振幅、ghost、偏振、真实ILS、衍射PSF、散射和吸收。没有把原项目200–600 nm精度问题宣称为已经解决。

### 重要条件结果：额定接收NA不等于实际填充NA

本轮样本给出接收光瞳最大半径约0.0902 mm；通过field stop的样本在像方最大NA约0.001776。若以400 mm焦距折算，对应谱仪瞳孔样本直径约 **1.421 mm**，而额定f/10对应 **40 mm**。

这是本轮所选源FWHM轴向样本、理想镜面wafer、固定折射率与既定光学几何下的结果，不是实际整束测量值，也不是能量加权NA。它说明不能将额定f/10大光锥直接绘制为全部被光能填满。后续若评价真实光谱分辨率/效率，需使用实际角谱、光栅照明足迹和仪器处方，而非仅使用标称f数。

## 光谱仪：已确认、采用与未知

### 来自厂家资料的事实

[LTB当前ARYELLE 400页面](https://www.ltb-berlin.de/en/products/aryelle-400/)说明它是中阶梯光谱仪，名义焦距400 mm、f/10、50 μm狭缝。当前Setup 3列出二维CCD 2048×2048、感光区27.6×27.6 mm；网页未给出本配置确切相机/芯片订货型号。

本轮用PDF技能实际查看了项目保存的 [LTB厂家资料](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v002/stage02/evidence/LTB_ARYELLE400.pdf) 第2页光路图。图中明确区分折转镜、准直镜、棱镜、中阶梯光栅、探测成像镜和相机；文字提及CaF2棱镜。旧图用于识别拓扑，不从图片比例提取安装尺寸，也不把旧探测器配置代替当前Setup 3。

作为交叉核对，[US20230349832A1的图1说明](https://patents.google.com/patent/US20230349832A1/en)描述了基于ARYELLE 200的同家族方案：棱镜前向色散、光栅反射衍射、棱镜再次色散、成像到二维传感器。该例使用CMOS，**不作为ARYELLE 400 Setup 3使用某款CCD的证据**。

### 本轮采用的功能链

```text
共轭field stop / 条件性入口狭缝面
  → 折转镜
  → 准直反射镜
  → CaF2交叉色散棱镜
  → 反射式中阶梯光栅
  → 再次穿过同一棱镜
  → 探测成像反射镜
  → 二维CCD感光面
```

内部前向/反向棱镜光路使用矢量Snell定律，光栅使用切向波矢守恒与阶次项，成像镜使用理想近轴“角度到像面坐标”映射。因此能够显示不同波长与阶次落在CCD二维位置的过程，**不能认证实际焦斑、像差或R=15000**。CAD镜片有球面弧高代理，但其球面不是厂家处方，谱线落点也不是对该代理球面做完整像差追迹的结果。

### 明确属于本轮设计/代理的参数

| 参数 | 值/状态 | 证据级别 |
|---|---|---|
| 内部所有坐标与镜片机械口径 | 集中在 `parameters.py` 和输出处方JSON | 自定功能布局，不是原厂尺寸 |
| 光栅刻线密度/入射角 | 31.6 lines/mm、约63.435° | 示意光学设计，不是LTB型号参数 |
| 棱镜顶角/尺寸 | 15°；60×60 mm横向尺寸；中心厚22 mm | 示意参数 |
| CCD感光区/像素数 | 27.6×27.6 mm；2048×2048 | 厂家当前Setup 3页面 |
| CCD芯片厚度/封装/相机型号 | 厚度0.5 mm代理；封装/型号未知 | 不作采购或安装依据 |
| field stop与谱仪狭缝共面 | 条件性接口假设 | 仍需原厂入口图；没有自动加入光纤 |
| 光栅上的稀疏刻线/CCD彩色点 | 表示刻线方向/样本谱线落点 | 显示标记，不是实际刻线间距/像素/PSF |

实际输出中仍保留现有50 μm圆形field stop。把它作为入口面的做法不等于确认厂家狭缝是同样的圆孔；真实入口适配依然未闭合。厂家校准灯、内部快门的位置和附件结构尚未公开，没有猜画为已确定结构。

CaF2 使用 [Malitson 1963原始论文](https://opg.optica.org/ao/abstract.cfm?uri=ao-2-11-1103) 的Sellmeier材料模型。其公开测量范围从230 nm开始，本轮代码拒绝向200 nm外推。12条内部示例波长约234.34–595.08 nm，来自95、140、200、240阶的示例点；不是完整200–600 nm阶次覆盖设计。200–230 nm需另用该范围内经验证的材料数据，且仍需真实谱仪处方。

## 检查与复现

最终输出中的 `validation.json`、`unit_test_results.txt`、`external_specular_rays.json` 和 `spectral_rays_PROXY.json` 保存检查结果：

- 两个STEP回读均为有效实体，实体数262/212与导出清单一致。
- 7项测试通过：Snell可逆性、反射可逆性、材料范围保护、折叠400 mm光程、双程棱镜CAD一致性、二维阶次落点、光锥实体有效性。
- 两次棱镜内传播段的中点均在CAD棱镜实体内；12个示例落点在所建27.6 mm CCD感光区内。光栅方程数值残差不超过2.22e-16。这不是谱线位置的实验精度。
- 纯净版清单不含机械类别实例；两张最终预览已目视检查。
- 基线 v003 STEP哈希保持不变。没有对新增内部布局进行制造、公差、完整光束遮挡、机械干涉或真空强度放行。

源码位于 `work/01_simulation_models/04_Mechanical_CAD/free_space_v005/beam_states/`：

```text
parameters.py           # 光束/内部示意参数及证据标记
external_rays.py        # 外部解析OAP与平面界面几何追迹
spectrometer_proxy.py  # 双程棱镜、光栅方程、理想成像
cad_geometry.py        # 实体、光锥和样本包络
build_models.py        # 两份STEP、预览、检查和审计清单
test_models.py          # 7项测试
```

在已验证的 v003 CadQuery 2.6.1 环境执行 `python build_models.py`，每次创建新的独立输出目录。脚本先验证 v003 源码哈希，不会在基线变化后悄悄生成混合版本。未知事项保存在本次 `unresolved_parameters.json`；此前商业接口CSV仍保留，不因本轮增加功能图而变为已确认。
