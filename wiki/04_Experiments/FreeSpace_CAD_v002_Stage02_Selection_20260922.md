---
type: experiment
status: draft
created: 2026-09-22
updated: 2026-09-23
sources:
  - Optical_Architecture_Design_20260916.md
  - FreeSpace_CAD_v001_Stage01_Requirements_20260921.md
  - ../../work/01_simulation_models/04_Mechanical_CAD/free_space_v002/stage02/component_sources.csv
  - ../../work/01_simulation_models/04_Mechanical_CAD/free_space_v002/stage02/parameters.json
  - ../../work/01_simulation_models/04_Mechanical_CAD/free_space_v002/stage02/unresolved_parameters.csv
tags:
  - mechanical-design
  - component-selection
  - reference-flat
  - cadquery
---

# 自由空间 v002：阶段二器件检索与选型

## 1. 选型结论与边界

建议以 **EQ-99X-QZ-S + Newport 保护铝 OAP + 裸熔石英楔形 RF + 反射式共轭接收 + LTB ARYELLE 400 Setup 3** 作为下一阶段装配骨架的候选配置。首选光谱仪的标准 SMA 入口按**光纤接入**处理，光纤耦合/接收模型、真空窗寄生干涉和 RF 支架尚未闭合，因此这是**可继续做名义装配设计的候选表，不是可以整套下单的采购清单**。

用户新确认优先于阶段一：

- 固定单点，不选 XY、扫描机构、电动 Z 或运动测量控制器。
- 高度相对 RF 下表面，不传递至基座。
- 采用理想名义装配，暂不分析装配误差。商业器件仍需符合波段、口径、接口和物理净空。
- 保留 300 mm 硅片包络，不设计硅片夹持、装卸与 load-lock。
- 后续交付装配文件；本阶段建议 STEP 装配、独立零件 STEP、参数及 CadQuery 重建脚本，不承诺未经确认的原生 SLDASM。

**证据口径**：U=用户确认；B=输入报告基线；M=厂家规格/图纸；D=设计推导。CSV 的 confidence 评价证据完整度，不是测量精度或采购评分。空的 datasheet_url/cad_url 表示本轮未获得可核实的独立资源，不能用猜测链接补齐。

本轮未联系厂家、询价或下单；未下载到官方 STEP；未运行 SolidWorks、CAD 实体生成、完整光线追迹、TMM 性能仿真或碰撞检查。原设计报告与 v001 保留，所有新增数据进入独立 v002/stage02。

## 2. 推荐结构及接口链

下列为端口关系，**不表示直线安装顺序或 OAP 透射**：

```text
腔外照明：EQ-99X-QZ-S → M1 OAP【反射折转/准直】→ 4 mm孔径 → 快门
                                                         ↓
                                            45° BS前表面反射端
                                                         ↓
                            独立真空窗口 → RF上表面 → RF下表面
                                                         ↕ 100 μm
                                                光刻胶/多层膜/硅片
                                                         ↑ 原路返回
腔外接收：BS透射端 → M2 OAP【反射/准直】→ 接收孔径 → M3 OAP【反射/聚焦】
                                                         ↓
                                           50 μm共轭视场光阑
                                                         ↓
                                           SMA光纤接入/耦合适配（待闭合）
```

只由 RF 下表面与 wafer 构成目标腔。分光片、真空窗、RF 上表面均不是目标参考面，但其反射不能从 forward model 随意删除。照明与返回经过同一承压窗口；RF 本身不承受真空压差。

主光源、OAP、BS、接收光阑、相机、光谱仪均先布置腔外，腔内尽量只放 RF、自制 RF 支承与静态 wafer 包络。真空泵独立支撑；其质量不计入 RF 光学支架载荷。

## 3. 核心器件比较

### 3.0 关键光学器件汇总（不含装配零件）

下表只汇总本阶段文档中出现的关键光学/光电器件，用于快速核对名称、型号和核心参数；不包括 OAP 转接板、镜座、支架、控制器、泵、真空计、法兰与其他装配零件。

| 名称          | 型号                               | 关键参数                                                                      |
| ----------- | -------------------------------- | ------------------------------------------------------------------------- |
| 宽带光源        | Energetiq **EQ-99X-QZ-S**        | Quartz 版本；灯头约 H83×W83×D92 mm；0.7 kg；用于覆盖 200 nm 端                         |
| 照明 OAP / M1 | Newport **50332AL**              | 保护铝 OAP；D38.1 mm；EFL 203.2 mm；标注 190–2000 nm                              |
| 接收 OAP / M2 | Newport **50332AL**              | 保护铝 OAP；D38.1 mm；EFL 203.2 mm；与 M3 形成 0.25 倍率                             |
| 聚焦 OAP / M3 | Newport **50329AL**              | 保护铝 OAP；D38.1 mm；EFL 50.8 mm；为光阑和接口保留名义空间                                 |
| 参考平晶 / RF   | Newport **10Q20-NL**             | D25.4 mm；厚 6.1 mm；楔角 30±15 arcmin；CA>20.32 mm；未镀膜 UV 熔石英                  |
| 分光片 / BS    | Newport **10Q20-NL**             | 另一片 10Q20-NL，标称 45°使用；4 mm 圆束在 45°下投影长轴约 5.66 mm；裸 Fresnel 前表面反射          |
| 照明孔径        | Thorlabs **P4000K1**             | 固定孔径 4.00±0.05 mm；壳体 D30.5 mm；SM1；箔厚 0.05 mm                              |
| 接收孔径        | Thorlabs **SM1D12**              | 可调孔径 0.8–12 mm；名义设定约 5.08 mm；SM1                                          |
| 视场光阑        | Thorlabs **P50K1**               | 50±3 μm 孔；壳体 D30.5 mm；SM1；配 0.25 倍率对应约 200 μm 几何 ROI                      |
| 照明快门        | Thorlabs **SHBH025**             | Hall 反馈快门；通光 6.4 mm；快门本体 D25.4×7.3 mm                                     |
| 首选光谱仪       | LTB **ARYELLE 400 Setup 3 CCD**  | 网页配置 192–930 nm；R=15000；本体不含探测器 438×200×232 mm；12 kg；f/10；50 μm 狭缝；标准 SMA，按光纤接入处理 |
| 备选光谱仪       | Andor **ME-5000 + ME-SLT-50x50** | 200–975 nm；50×50 μm 狭缝；R 约 5000；本体约 10 kg；f/7                             |
| 紧凑备选光谱仪     | LTB **ARYELLE 200**              | R 7000–15000 依配置；系列覆盖不等于单台保证；本体不含探测器 260×160×185 mm；7.3 kg；f/10；40 μm     |
| 承压真空窗       | Lesker **VPZL-275DU**            | CF 法兰 OD69.85 mm；CA35.6 mm；玻璃厚 3.2 mm；透射波前 λ/4；需验证 200 nm 透过与 ghost       |
| 备选真空窗       | Lesker **VPZL-133Q**             | CF 法兰 OD33.78 mm；CA16 mm；玻璃厚 2.2 mm；10 waves 规格                           |
| 可见定位相机      | Basler **acA1920-40um**          | C-mount；USB3；含接口约 48.2×29×29 mm；<80 g；用于辅助定位/光斑观察                         |
| 强度监视探头      | Newport **918D-UV-OD3R**         | 成品 UV 光电探头；DB15；光孔 10.3 mm；需配套读出表                                         |
| 备选强度监视 PD   | Hamamatsu **S1227-1010BQ**       | 裸光电二极管；感光面 10×10 mm；需 TIA/读出电路                                            |

### 3.1 光源与 OAP

| 功能 | 首选及名义尺寸（M） | 候选对比 | 选择理由及风险（D） |
|---|---|---|---|
| 光源 | Energetiq **EQ-99X-QZ-S**；灯头 H83×W83×D92 mm；0.7 kg | MGF-S 同带宽；BK7-S 从350 nm起，排除 | Quartz版本满足200 nm端；安装孔与光源焦点共基准图仍需原厂STEP |
| 照明 M1 | Newport **50332AL**；D38.1，EFL203.2 mm | Thorlabs MPD189-F01：D25.4，同203.2 mm RFL | Newport系列标注190–2000 nm；F01高反保证主要250–450 nm，不能直接当全带等价 |
| 接收 M2 | Newport **50332AL**；D38.1，EFL203.2 mm | 50338AL：101.6 mm，光路短 | 无外形限制时优先较长焦距，配M3保持0.25倍率 |
| 接收 M3 | Newport **50329AL**；D38.1，EFL50.8 mm | 50328AL：20.32 mm；Thorlabs MPD119-F01：25.4 mm | 50.8 mm焦距给光阑及接口留更大名义空间；短焦组合仍保留为备选，未做碰撞认证 |
| OAP转接 | Newport **UPA2-OAP**；厚12.7 mm；镜侧3×4-40，孔圆22.225 mm | 自制OAP背板 | 官方转接图明确，减少自制接口。其M4与8-32孔必须区分；可直接M4支承，不必加可调镜架 |

M1、M2 使用同型号但为两件实物；3 个 OAP 各需一个 UPA2-OAP。保护铝波段覆盖不是全带反射率恒定的保证，后续使用真实响应曲线。[Energetiq当前规格书](https://www.energetiq.com/hubfs/Product%20Data%20Sheets/LDLS/EQ-99X_Data_Sheet.pdf)、[Newport 50332AL](https://www.newport.com.cn/p/50332AL)、[50329AL及兼容转接列表](https://www.newport.com.cn/p/UPA2-OAP)、[Thorlabs F01系列](https://www.thorlabs.de/newgrouppage9.cfm?objectgroup_id=7002&pn=MPD249-F01)。

已目视核对厂家 OAP 背面图：3×4-40 UNC-2B，孔圆0.875 inch=22.225 mm，最小深度0.25 inch=6.35 mm。**背面孔图不是完整镜面三维模型**。UPA2 图同时有 M4 与 8-32 接口，不用“统一公制”改写商用件螺纹。[OAP原厂图](https://api.p1.mks.com/medias/sys_master/images/images/hed/h30/8921601900574/Replicated-Mirror-config.pdf)、[转接原厂图](https://api.p1.mks.com/medias/sys_master/images/images/hb0/h99/8933959729182/UPA2-OPA.pdf)。

原厂 EQ-99-OAP-EFL-8 是标注4倍放大的组件，不能只看到8英寸EFL便认为与独立准直M1完全等价，因此未直接选作替代。

### 3.2 RF、分光、光阑和快门

| 功能 | 首选 | 关键尺寸/接口（M） | 比较及理由（D） |
|---|---|---|---|
| RF | **Newport 10Q20-NL** | D25.4；厚6.1 mm；楔角30±15 arcmin；CA>20.32 mm；未镀膜UV熔石英 | 对比WW41050的5 mm厚度，选官方尺寸证据较完整的Newport；不承诺其λ/10面形满足最终nm高度要求 |
| BS | **另一片10Q20-NL**，标称45° | 同上；4 mm圆束的45°投影长轴约5.66 mm | 前表面裸Fresnel用于分离；不是50/50，s/p不同。10Q20NC.2的660–1000 nm背面AR不符合要求 |
| BS座 | **Thorlabs LMR1/M** | 接受D25.4；镜厚≤7.1；CA22.9 mm；M4；SM1 | 6.1 mm厚度可以容纳；45°基架另设计。不可因此认为适合作RF薄缝下的镜座 |
| 照明孔径 | **P4000K1** | 孔4.00±0.05 mm；壳D30.5；SM1；箔厚0.05 mm | 固定孔适合理想名义模型；SM1D12可调iris作调试备选 |
| 接收孔径 | **SM1D12**，设定约5.08 mm | 可调孔0.8–12 mm；SM1 | 作为接收NA限制；不是照明4 mm孔，也不是视场光阑；刻度不作为精密孔径证据 |
| 视场光阑 | **P50K1** | 50±3 μm孔；壳D30.5；SM1 | 配0.25倍率得到200 μm几何ROI；P40K1可用于0.2紧凑备选；旧P50S已停产 |
| 照明快门 | **SHBH025 + SC22 + SHCP025/M** | 通光6.4 mm；快门D25.4×7.3 mm；安装通孔D1.6 | 有反馈便于曝光/暗采集；控制器和转接座须单列。旧SHB系列控制器不能直接套用 |

出处：[10Q20-NL](https://www.newport.com.cn/p/10Q20-NL)、[WW41050系列](https://www.thorlabs.co.jp/newgrouppage9.cfm?objectgroup_id=5546)、[LMR固定镜座](https://punchout.thorlabs.com/newgrouppage9.cfm?objectgroup_id=4110)、[K1针孔系列](https://www.thorlabs.de/newgrouppage9.cfm?objectgroup_id=14350&pn=P900K1)、[iris系列](https://www.thorlabs.us/NewGroupPage9.cfm?ObjectGroup_ID=4173)、[Hall反馈快门与控制器](https://www.thorlabs.de/newgrouppage9.cfm?objectgroup_id=17253)、[P50S停产页](https://www.thorlabs.com/catalogpages/Obsolete/2017/P50S.pdf)。

**RF不选现成普通通孔镜座作为最终支架。** 当 wafer 大于 RF 时，RF 边缘外的压环仍在 wafer 上方；任何伸到 RF 下表面以下的压环、螺钉或凸台，都可能侵入仅100 μm的间隙。拟用从上方/侧面承托的自制支架，先建立禁入区。该条件属于名义几何可实施性，不是本轮暂缓的装配误差分析。

### 3.3 光谱仪：按同一配置比较

| 候选 | 同时覆盖/分辨率 | 已知尺寸、质量、入口 | 决策 |
|---|---|---|---|
| **LTB ARYELLE 400 Setup 3 CCD** | 网页192–930 nm；R=15000 | 本体不含探测器438×200×232 mm、12 kg；f/10；50 μm狭缝；标准SMA | 有条件首选。带宽与短波分辨率适配；标准SMA意味着光纤接入，需把光纤耦合、NA、芯径与完整订货配置纳入接收模型 |
| **Andor ME-5000 + ME-SLT-50x50** | 200–975 nm；该狭缝对应R约5000 | 本体10 kg；f/7；50×50 μm；完整相机版外形待确认 | 备选。覆盖明确，短波条纹ILS衰减较大；相机/快门/适配不假定包含 |
| **LTB ARYELLE 200** | R7000–15000依配置；系列覆盖不是单台保证 | 不含探测器260×160×185 mm、7.3 kg；f/10；40 μm | 紧凑备选。需明确200–600 nm单次覆盖与R |
| ARYELLE 400 Setup 4 | 250–900 nm；R45000 | 同系列 | 排除作为当前全带替代：缺200–250 nm |

出处：[ARYELLE 400当前配置表](https://www.ltb-berlin.de/en/products/aryelle-400/)、[ME-5000官方规格](https://andor.oxinst.cn/assets/uploads/documents/andor-mechelle-5000-specifications.pdf)、[ARYELLE 200](https://www.ltb-berlin.de/en/products/aryelle-200/)。

**文件冲突记录：** LTB网页Setup 3为二维2048×2048 CCD及192–930 nm；网页链接的PDF内仍为旧的VUV/UV-VIS分拆配置。PDF的网址上传目录为2025不代表内容已更新。当前采用网页值进行候选比较，但必须由正式配置单确认；不能混取旧PDF入口描述、网页最高R和不同配置波段当作一台已确认设备。[链接的旧配置PDF](https://www.ltb-berlin.de/en/wp-content/uploads/2025/01/aryelle400-datenblatt.pdf)。

光谱仪是最大采购/接口风险：

1. 厂家报价须列明完整CCD型号、光栅/棱镜、狭缝、快门、校准灯、软件输出和入口图。当前“Setup 3”是网页配置名称，不冒充完整订货号。
2. 标准SMA入口意味着按光纤接入处理，不再默认存在可直接耦入的自由空间入口。必须确认推荐光纤芯径、NA、端面/狭缝匹配、耦合头和订货配置，并把光纤耦合导致的通量、scrambling、近/远场和偏振影响写入接收模型。若后续要求自由空间直入，必须取得厂家确认或选择对应入口改型，不能默默把SMA当成自由空间接口。
3. 光谱分辨率、波长准确度、高阶残差、长期漂移是不同指标。内置标定灯也不保证样品入口切换后误差仍相同。
4. 对本项目需输出连续反射谱/原始像素数据，确认阶次拼接、重叠区、背景扣除和响应校正能关闭或导出；LIBS软件可用不等于薄膜反射谱链路已验证。

### 3.4 真空与诊断器件

| 功能 | 首选/比较 | 名义尺寸与接口 | 结论 |
|---|---|---|---|
| 承压窗 | Lesker **VPZL-275DU** 对比 VPZL-133Q | DU：CF法兰OD69.85；CA35.6；玻璃厚3.2 mm；Q：OD33.78，CA16，厚2.2 mm | DU的透射波前λ/4优于小Q的10 waves规格；两者均不能直接作为RF。DU仍需200 nm与ghost验证 |
| 真空泵 | Edwards **nXDS6i / A73501983** 对比 VACUUBRAND MD 1 | nXDS：432×282×302 mm；26.2 kg；进排KF25；约6.2 m³/h、极限约2 Pa | 首选油干式涡旋泵；MD 1极限150 Pa不能覆盖10–100 Pa目标，排除 |
| 真空计 | INFICON **PSG500 / 350-160** | KF16；范围0.05–100000 Pa；外形未冻结 | 目标压强监视足够作为候选；Pirani气种相关，不能当高精度折射率测量 |
| 可见定位 | Basler **acA1920-40um** | 含接口约48.2×29×29 mm；C-mount；USB3；<80 g | 辅助位置/光斑观察，非200 nm定量相机；成像和切换附件待下一阶段 |
| 强度监视 | Newport **918D-UV-OD3R** 对比 Hamamatsu S1227-1010BQ | 成品探头DB15、光孔10.3 mm；裸PD感光面10×10 mm需TIA | 首代偏向成品，读出表须配套；总强度监视不能恢复逐波长源/QE变化 |

出处：[VPZL-275DU](https://www.lesker.com/viewports/viewports-cf-flanged-quartz-fused-silica/part/vpzl-275du)、[VPZL-133Q](https://www.lesker.com/viewports/viewports-cf-flanged-quartz-fused-silica/part/vpzl-133q)、[nXDS6i当前规格](https://us.my.edwardsvacuum.com/en_US/USD/Catalog/Pumps/Dry-Scroll-Pumps/nXDSi-Scroll-Pumps/nXDS6i/p/A73501983)、[MD 1](https://shop.vacuubrand.com/uk/en/diaphragm-pump-md-1-vp-195.html?___store=vacuubrand_gb_en)、[PSG500](https://www.inficon.com/en/products/vacuum-gauge-and-controller/psg50x-psg51x)、[Basler相机](https://docs.baslerweb.com/aca1920-40um)、[918D官方数据表](https://www.newport.com/medias/sys_master/npresources/h3a/h1f/9954535014430/DS-041503%20918D%20Photodiode%20Sensors/DS-041503-918D-Photodiode-Sensors.pdf)、[Hamamatsu裸PD](https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/s1227_series_kspd1036e.pdf)。

DU真空窗是高平行度窗口（<10 arcsec），**并非消ghost用楔片**。厂家给的>99.8%@248 nm为内部透过率，不是含两表面的200 nm整窗透过率。先作为有条件标准件候选；如果仿真/实测证明寄生腔不可接受，需要由真空光学厂家定制楔形窗口，不能把普通RF裸片临时当作承压窗。

## 4. 行程、载荷和安装标准的处理

**没有把用户排除的运动平台重新引入。** 静态光学件的 travel 列写N/A或0，而不是编造移动行程；未公布的镜座承载写UNKNOWN，不以“通常够用”代替证据。

比较例：Newport 9071-M 的3 mm XY、8°角范围和13 N载荷有官方证据，但它属于用户不需要的四轴平台，所以列为 excluded_scope，不计入首选。泵26.2 kg和光谱仪本体12 kg是自重，不是支架额定载荷。支架强度留给后续机械设计。[9071-M规格](https://www.newport.com/p/9071-M)。

建议自制接口优先M4/M6（D，非用户指定），商业端保留4-40、8-32、SM1和C-mount。真空端CF与KF不能直接配接，要有明确转换件。基板孔距、立柱高度、腔体壁厚在没有布局证据前保持未定，不默认25 mm阵列已经获得批准。

## 5. 已执行的选型尺度核算（不是系统仿真）

### 5.1 角谱、孔径与ROI

使用厂家源尺寸100×180 μm FWHM与M1 EFL203.2 mm，一阶估计：

\[
\Delta\theta_{FWHM}\simeq s/f=0.0282^\circ\times0.0508^\circ.
\]

这不是±0.01°的测角误差，也不是接收NA。源完整NA0.47并未全部收集；把照明限制到4 mm会损失通量，不能以“光源NA很大”声称光子数充足。该估计未含窗折射、OAP像差、源空间光谱差异和实际apodization。

接收选择：

\[
|M|=50.8/203.2=0.25,\quad D_{ROI}=0.050/0.25=0.200\ \mathrm{mm}.
\]

为匹配f/10入口，名义像方NA约0.05，物方NA约0.0125；对应M2平行段瞳孔直径约5.08 mm。**4 mm照明、5.08 mm接收瞳孔、50 μm视场光阑是三个不同位置和作用的参数。** 显式区分低角度照明与较大角度接收，并不构成新的多角度测量方案。

200 μm只是共轭几何视场口径，不是点状照明、不代表硬边均匀权重。按物方NA0.0125估计，600 nm处Airy第一零点半径约29 μm；真实ROI权重还受像差、谱仪入口及通光渐晕影响。若最终谱仪狭缝或入口适配再次裁剪，必须重算ROI，不能只取针孔数值。

短焦备选50338AL/50328AL的倍率为0.2：P40K1才对应200 μm；P50K1对应250 μm。保留这个对照以防后续换料未同步参数。

### 5.2 ILS尺度

以近真空L=100 μm、\(FSR\simeq\lambda^2/(2L)\)、高斯ILS近似进行已执行的标量核算：

| λ/nm | FSR/nm | R15000的FWHM/nm | R5000的FWHM/nm | 条纹幅度保留率：R15000 / R5000 |
|---|---:|---:|---:|---:|
| 200 | 0.200 | 0.0133 | 0.0400 | 0.984 / 0.867 |
| 400 | 0.800 | 0.0267 | 0.0800 | 0.996 / 0.965 |
| 600 | 1.800 | 0.0400 | 0.1200 | 0.998 / 0.984 |

保留率按 \(\exp[-(2\pi\sigma_\lambda/FSR)^2/2]\)，\(\sigma_\lambda=FWHM/2.35482\)。这只支持“短波段高R有益”的选择，**不是实际非高斯ILS、SNR或Air/film精度结论**。Mechelle仍可解析条纹，不能因此被判定完全不可用。

## 6. 与阶段一的参数变更

| 项目 | v001暂定 | v002候选 | 原因 |
|---|---|---|---|
| XY/运动 | 曾保留待确认范围 | 不设置 | U：固定单点 |
| 高度参考 | 机械基座原点并待确认传递 | RF下表面局部原点 | U：不向基座传递；机械安装面另留局部基准 |
| 名义表面相对倾斜 | 有平行度目标 | 理想相对倾斜0° | U：先理想装配；与0.1°入射和0.5°RF自身楔角严格区分 |
| M1 EFL | 200 mm | 203.2 mm | 标准型号 |
| M2/M3 EFL | 100/25 mm | 203.2/50.8 mm | 同0.25倍率，给聚焦端更大空间；接收折线光路变长 |
| RF厚度 | 5 mm | 目录6.1 mm | 采用10Q20-NL；是否中心厚度仍未确认 |
| field stop/ROI | 50/200 μm | 50/200 μm | 保留比值，不把接收光斑称为严格点 |

v002右手坐标：O在测量中心对应的RF下表面，X向操作者视图右，Y离开操作者，Z从wafer指向RF。名义RF为z=0，PR顶面z=-0.1 mm。正间隙\(L=z_{RF}-z_{PR}\)，相对RF的有符号高度\(h=z_{PR}-z_{RF}=-L\)。旧v001机械原点不覆盖，下一阶段需明确坐标转换，不混用两版装配。

## 7. 必须保留的冲突及下一阶段放行条件

| 事项 | 影响 | 处理 |
|---|---|---|
| RF镜座下沿侵入间隙 | 名义装配也可能碰wafer | 上/侧支承自制，建立wafer上方禁入区 |
| LTB网页与旧PDF配置差异 | 可能购得错误波段/CCD | 保留有条件首选，正式配置单消解 |
| 谱仪默认SMA | 首选链路变为光纤接入，接收接口与模型尚未闭合 | 明确光纤芯径、NA、耦合头、通量预算和近/远场影响；若改自由空间直入，需厂家确认或换入口配置 |
| 平行真空窗 | 额外etalon/波前改变 | forward加入窗口与接收权重；未通过则定制楔窗 |
| 4 mm低通量照明及200 nm末端 | 可能曝光不足或胶受剂量影响 | 先核吞吐、QE、计数与曝光剂量；不凭源总功率承诺 |
| 商用件详图缺失 | 不能形成可信螺纹/定位实体 | 只画醒目标记包络，未知写入CSV；不按图片比例猜测 |

还未冻结：腔体外形/壁厚、wafer厚度、CF配对法兰和密封、KF管路/阀件、光谱仪完整CCD外形、诊断成像切换件、监视读出表及RF-only采集方式。**固定wafer条件下，关闭照明只得到dark，不得到RF-only。** 后续不得假定已有可移动样品或绝对标准wafer来解决该问题。

无需因这些未知重新讨论系统原理；可以继续做已知尺寸的**参数化装配骨架和接口定义**。但不能在核心入口和真空窗未闭合时宣布采购、加工或最终精度已放行。

## 8. 文件与检查结果

- [component_sources.csv](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v002/stage02/component_sources.csv)：候选、首选、排除及自制接口同表，含用户要求全部12列，并增加证据类型、行程、载荷、口径、采购风险、CAD状态和检查日期。
- [unresolved_parameters.csv](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v002/stage02/unresolved_parameters.csv)：21项未知及获取证据方式，不伪造零值。
- [parameters.json](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v002/stage02/parameters.json)：U/M/D分开、统一mm/degree、无运动、RF局部基准、后续装配交付目标。
- [verification.json](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v002/stage02/verification.json)：实际表格检查和标量复算结果，明确未运行的验证项。

使用 Spreadsheets 技能组织/检查CSV单元格与字段；用PDF技能目视核对原厂源尺寸、OAP背孔和转接图，避免把商品照片当尺寸证据。4份原厂PDF保存在v002/stage02/evidence，未放入wiki。

官方CAD状态：EQ-99X规格书声明STEP可提供；Lesker提供登录后STP/DXF入口；本轮均未取得实体文件。CSV中的CAD网页链接只是获取入口，不能当作已经验证的STEP。厂家网页显示价格或库存不视为中国采购承诺。本轮不编造精确人民币预算或交期。

输入设计报告SHA256仍为`B9D92A92CA77A392501A2AAD153497C34FAF8CDE4BB21F652BAF9E9EA58D606B`。
