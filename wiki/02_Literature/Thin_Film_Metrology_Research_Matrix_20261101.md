---
type: literature
status: reviewed
created: 2026-11-01
updated: 2026-11-03
sources:
  - wiki/02_Literature/Thin_Film_Metrology_Methods_Review_20261029.md
  - wiki/组会汇报/notes_1028.md
  - wiki/CURRENT_SIMULATION_TASK.md
tags: [literature-review, thin-film-metrology, original-research, uncertainty, real-time, industrial-metrology]
---

# 薄膜计量逐篇研究对照：应用、精度、速度与成本

网络定向检索截止2026-11-01；2026-11-02追加用户本地14份PDF全文审查，2026-11-03用用户提供的Yun、Joo 2018全文升级已有SI06证据（§25，不新增研究计数）。本页按用户要求补充“每类多项原始研究”，与[原技术概览](Thin_Film_Metrology_Methods_Review_20261029.md)配套使用；不以产品列表代替文献综述。文中的项目是“参考平面辅助宽带光谱干涉＋五ROI＋已知材料七参数反演”，不是所有TMM光谱测厚的统称。

## 1. 阅读方法和范围

本页主体表收录16类、76项研究条目，每类3–9项（2026-11-01为66项，2026-11-02新增10项）；另列2项波长标定支撑研究，不计入76项。条目包含期刊、会议、学位论文、方法/尺度校准和仅仿真的预印本；**不等于76项相互独立的实物膜厚验证**。同团队连续工作、混合方法、仅测高度/腔长/振动的条目均注明；Schmidt 2022/2023及Papastathopoulos 2006两文是相关系列，不当独立复现。产品、证书、综述和采购资料不计入数量。

这是面向本项目的扩展定向综述，不是完成了所有数据库检索、双人筛选和质量评分的穷尽式系统综述。主要检索出版社、作者机构、NIST/NPL/PTB/AIST资料和作者公开稿；没有购买全文。只从实际可读的原论文内容取数，不将二次综述中的最好数字直接搬入表格。

### 1.1 数字不能混用

| 表中记号/指标 | 含义及限制 |
|---|---|
| 实测差Δ | 与某台仪器、证书或方法的差；比较对象不自动是真值 |
| σ、重复性 | 相同条件重复结果的离散程度；不等于准确度或完整不确定度 |
| u、U(k=2) | 标准、扩展不确定度；须保留来源所用定义。未核到k时不擅自补k=2 |
| 拟合区间/误差条 | 条件于模型和噪声假设；不直接当作可溯源绝对误差 |
| 可测下限/范围 | 样品厚度，不是测量误差；平均周期也不是所有独立层厚 |
| 采/算/扫 | 采集、计算、扫描的时间；曝光、单帧、单点、整图、整片不得混算 |
| A | 实际可读摘要、作者机构摘要或出版社原表；未取得完整正文 |
| F | 已核全文中的有关方法/结果段或表；不表示复现其代码和全部实验 |
| S | 仿真/方法研究；即使误差很小，也不计作实验精度 |
| — | 当前可读证据未核到；不是断言全文从未报告，也不是零误差/瞬时完成 |

表中“应用”区分实际测试对象与作者所提应用方向；“在线潜力”不等于进入量产。除明确注明者外，文献未提供可直接比较的购机或单次测量总成本。各类后的比较段是本次综合判断，不是论文原文结论。

### 1.2 类别与条目导航

| 类别                | 条目        |  数量 | 主要对象                 |
| ----------------- | --------- | --: | -------------------- |
| 光谱分辨/色散白光干涉及腔长解调  | SI01–SI08 |   8 | 高度/膜厚、参考相位；SI08仅FP腔长 |
| 扫描白光CSI/VSI及薄膜扩展  | WI01–WI04 |   4 | 面形、透明膜上下界面           |
| 光谱反射率SR及其算法       | SR01–SR08 |   8 | 单/多层、认证样品、角度/带宽及误差预算 |
| 椭偏SE/MM及原位测量      | SE01–SE06 |   6 | 超薄层、层组、原位与2D成像       |
| 色散共焦CC、反射率混合与CCSI | CC01–CC09 |   9 | 透明层、纳米膜拟合、表面/场模型     |
| 低相干/OCT及相位振动测量    | OC01–OC05 |   5 | 透明层、PCB；OC05仅表面振动    |
| X射线反射XRR          | XR01–XR04 |   4 | 纳米层、界面、原位旋涂          |
| 高分辨XRD/晶体超晶格      | XD01–XD03 |   3 | 晶体周期、组分、应变           |
| EUV/软X反射与成像       | EU01–EU03 |   3 | EUV掩模、纳米界面、金属层       |
| 光学散射/OCD与VTS      | OD01–OD05 |   5 | 图形CD、层组上部选择性分析       |
| 皮秒超声/超快光声         | PU01–PU04 |   4 | 不透明金属、压电堆栈、声学回波      |
| AFM/台阶计量          | AF01–AF03 |   3 | 裸露纳米台阶及高度标定          |
| 截面电子显微/尺度校准       | EM01–EM03 |   3 | 超薄氧化层、局部结构、STEM      |
| XRF/GIXRF         | XF01–XF04 |   4 | 面密度、元素组成、金属/高k层组     |
| XPS/角分辨表面分析       | XP01–XP04 |   4 | 1.5–8 nm氧化层、HfO₂界面   |
| QCM沉积监测           | QC01–QC03 |   3 | 晶体上的面质量、原位沉积速率       |

## 2. 光谱分辨/色散白光干涉：最直接的已有方法

以参考光与样品复反射场的干涉获得谱相位，结合薄膜反射模型分离高度与膜厚。不能把所有方法都简化为“FFT找峰”；纳米层的响应常体现为谱相位/反射率变化，需要模型拟合。

| 研究                             | 实际对象、用途及方法                                       | 精度/一致性证据                                                                                                            | 时间与实时性证据                                            | 阅读及边界                                                      |
| ------------------------------ | ------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------- | ---------------------------------------------------------- |
| SI01 Ghim、Kim，2006             | 色散白光干涉；透明膜厚度轮廓与群折射率联合表征                          | 摘要证实群折射率可在未知几何厚度下求取；统一u/U未核到                                                                                        | 不需机械深度扫描；具体整次更新时间—                                  | A；“免深度扫描”不是免横向扫描，也不是已给出Hz                                  |
| SI02 Debnath等，2006             | SiO₂/Si及带台阶基底；光谱分辨8步相移，求膜厚和上下表面轮廓                | 样品平均膜厚约152、595、1696、1048 nm；作者估计不确定度±5 nm，未核到覆盖因子                                                                   | 一组8步数据可得一条线；约400 μm线长（20×）；总秒数—                     | F，结果/结论；150 nm级最低实测不等于1 nm级多层验证                            |
| SI03 Ogawa等，2007               | 约70 nm SiO₂/Si；同时测表面轮廓与膜厚                        | 实测可行性有摘要支持；绝对误差、重复次数、u/U—                                                                                           | 采/算—                                                | A；不把70 nm样品厚度写成精度                                          |
| SI04 Ghim、Kim，2009             | 光谱载波法表征单层膜3D结构；与椭偏对比                             | Table 1中SE 111.7±0.05 nm、干涉124.0±0.1 nm，相差12.3 nm；另有约28、207、515 nm样品                                                | 载波处理减少原方案的操作；完整秒数—                                  | A＋出版社原表；表中σ小而跨方法差大，不能单取σ当准确度                               |
| **SI05 Ghim、Rhee、Davies，2017** | 三层SiN/SiO₂/SiON，名义1.6/1.5/1.3 μm；反射率＋谱相位重建界面     | Table 2两位置逐层与SE差约1.1–18.0 nm；至少10次重复，σ=0.25–2.52 nm；差值与重复性分开                                                        | MATLAB/i7约1 s/点计算；另需反射率＋5帧相移，完整3D须横向逐线扫             | F，本地PDF pp.5–9/Table 2；不是几nm周期膜；系统偏差未由σ消除                  |
| **SI06 Yun、Joo，2018**          | 同光路分模式：先成像椭偏拟合四层膜厚，再传给相移光谱干涉求高度；双次样品反射           | 单层CRM参考14.3/55.8 nm、测15.1/55.0 nm；四层σ均值0.63/0.45/0.88/0.45 nm，与商业SE参考最大差8 nm（Table 1）；设计50 nm台阶测49 nm，不是独立1 nm准确度证明 | 补偿器0.5°步进至180°＋PZT多帧相移；3D另需20 μm步距横扫0.5 mm；完整采/算秒数— | F，PDF pp.3–15，Table 1/Figs.1–2、9–10；顺序互补，不是单帧全参数盲联合解算；详§25 |
| SI07 Guo等，2021                 | 自建线场色散干涉；逐线光谱标定＋相移＋单波数法；测1.806 μm台阶、1052.2 nm标准膜 | 作者机构摘要确认标准样品验证；明确误差/u/U—                                                                                            | 线场、相移测量；完整更新率—                                      | F: 仅仅适合于单层膜测量，极大依赖于单层膜的反射模型                                |
| SI08 Zhang等，2022               | 低精细度光纤FP空气腔，基频＋八阶互相关，处理短腔/窄带跳级                   | 16腔约88–240 μm，与90 nm宽带SLD解调参考最大差2.477 nm；作者称约1.8 nm分辨率，但Fig.12/正文数值冲突，见§24.4                                        | ASE约46 nm带宽、OSA；完整采/算/有效Hz未报告为本次可核数字                | F，本地PDF pp.7–10；仅腔长、非多层膜；算法倍频不是新增光谱实测带宽                    |

原始来源与定位：

- SI01：Ghim Y.-S., Kim S.-W. *Thin-film thickness profile and its refractive index measurements by dispersive white-light interferometry*. Optics Express 14, 11885–11891 (2006)，[DOI 10.1364/OE.14.011885](https://doi.org/10.1364/OE.14.011885)；[原论文摘要](https://pubmed.ncbi.nlm.nih.gov/19529611/)。
- SI02：Debnath S. K., Kothiyal M. P., Schmit J., Hariharan P. *Spectrally resolved white-light phase-shifting interference microscopy for thickness-profile measurements of transparent thin film layers on patterned substrates*. Optics Express 14, 4662–4667 (2006)，[DOI 10.1364/OE.14.004662](https://doi.org/10.1364/OE.14.004662)；原文结果p.4667。本次可读论文副本的结果段；不是独立重算。
- SI03：Ogawa H.等，*Simultaneous Measurement of Film Thickness and Surface Profile of Film-Covered Objects by Using White-Light Interferometry* (2007)，[原出版页/DOI](https://www.jstage.jst.go.jp/article/sicetr1965/43/2/43_71/_article/-char/en)。
- SI04：Ghim Y.-S., Kim S.-W. *Spectrally resolved white-light interferometry for 3D inspection of a thin-film layer structure*. Applied Optics 48, 799–803 (2009)，[出版社摘要与Table 1](https://opg.optica.org/ao/abstract.cfm?uri=ao-48-4-799)，DOI 10.1364/AO.48.000799。
- SI05：Ghim Y.-S., Rhee H.-G., Davies A. D. *Simultaneous measurements of top surface and its underlying film surfaces in multilayer film structure*. Scientific Reports (2017)，[原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC5605665/)，DOI 10.1038/s41598-017-11825-6；实验、比较及讨论段。 2026-11-02用[本地PDF pp.5–9、Table 2](<ref_papers/Ghim 等 - 2017 - Simultaneous measurements of top surface and its underlying film surfaces in multilayer film structu.pdf>)复核：补重复次数/σ和参考条件，不新增研究ID。
- SI06：Yun Y. H., Joo K.-N. *Novel combined measurement system to characterize film structures by spectral interferometry and ellipsometry*. Optics Express 26, 34396–34411 (2018)，[DOI 10.1364/OE.26.034396](https://doi.org/10.1364/OE.26.034396)，[原论文摘要](https://pubmed.ncbi.nlm.nih.gov/30650862/)。2026-11-03核读[用户提供的本地16页全文](</C:/Users/wuxianzhi/Zotero/storage/JPC6ENX3/Yun和Joo - 2018 - Novel combined measurement system to characterize film structures by spectral interferometry and ell.pdf>)；PDF pp.3–7为方法、pp.8–12为标定及实验、p.12/Table 1为逐层结果、pp.14–15为限制。原摘要级条目升级F，未重复计数；SHA及本地检查见§25。
- SI07：Guo T.等，*High-accuracy simultaneous measurement of surface profile and film thickness using line-field white-light dispersive interferometer*. Optics and Lasers in Engineering 137, 106388 (2021)，[作者机构记录及摘要](https://pure.hud.ac.uk/en/publications/high-accuracy-simultaneous-measurement-of-surface-profile-and-fil/)，DOI **10.1016/j.optlaseng.2020.106388**（卷年2021，DOI含2020）。
- SI08：Zhang J.等，*Fundamental and high-order cross-correlation combined demodulation method for absolute cavity length measurement of fiber-optic Fabry–Perot sensors*. Optical Engineering 61, 096102 (2022)，[DOI 10.1117/1.OE.61.9.096102](https://doi.org/10.1117/1.OE.61.9.096102)，[本地PDF pp.7–10、Figs.11–12](<ref_papers/Zhang 等 - 2022 - Fundamental and high-order cross-correlation combined demodulation method for absolute cavity length.pdf>)。文献内部矛盾明确保留，未以其声称的1.8 nm作已通过资格。

类内比较：SI01/SI04侧重无深度扫描的谱信号分离；SI02/SI05使用多帧相移；SI06用椭偏提供另一类信息；SI07解决光谱畸变和标定。这些差别直接影响抗振性、速度及可辨识性。它们比“普通白光轮廓仪”更适合作为本项目的首要对照，但尚无同样四膜、同样五ROI、同样光子数下的公开统一排名。

## 3. 扫描白光CSI/VSI、相位及薄膜分析扩展

| 研究                | 实际对象、用途及方法                                   | 精度/一致性证据                                                               | 时间与实时性证据                     | 阅读及边界                                                         |
| ----------------- | -------------------------------------------- | ---------------------------------------------------------------------- | ---------------------------- | ------------------------------------------------------------- |
| WI01 Kim、Kim，1999 | 透明膜频域多次反射模型，非线性最小二乘分离上下界面                    | Table 2同一样品在10×/20×/50×下分别1164.5/1137.7/1197.9 nm，显示物镜条件影响；不是60 nm通用误差 | 需白光轴向扫描；秒数—                  | A＋原表；Table 1另比较台阶，不能混当膜厚真值                                    |
| WI02 Dong、Lu，2012 | 比较非线性谱相位与傅里叶振幅法对膜厚、n、NA、波段的灵敏度               | 证明灵敏度随条件变化；可跨样品使用的统一准确度—                                               | 研究灵敏度，不提供已核的在线完整节拍           | A；方法/敏感性研究，不用作工业精度承诺                                          |
| **WI03 Im等，2025** | RGB色度反射率＋Mirau WLI；SiO₂/Si约20–150 nm及nm级过刻台阶 | T30膜厚27.5 nm、TEM 30.72 nm；文中估计厚度分辨率约4 nm；表中空间/测量离散不冒作全部u               | 750帧、160 fps，采集约4.7 s；拟合总时长— | F，Table 1/方法；先从色度反射率定膜厚，再固定膜厚拟合形貌，不是同一步全盲联合拟合；同样依赖于单层模型的菲涅尔反射 |
| WI04 Hayami等，2026 | Mirau型CSI结合椭偏补充折射率信息；约1 μm SiO₂/Si           | 摘要报告与参考符合；数值差、u/U—                                                     | 采/算—；轴向扫描结构                  | A；会议系列论文，混合测量，不以“高一致性”替代数值                                    |

- WI01：Kim S.-W., Kim G.-H. *Thickness-profile measurement of transparent thin-film layers by white-light scanning interferometry*. Applied Optics 38, 5968–5973 (1999)，[原表1、2](https://opg.optica.org/ao/abstract.cfm?uri=ao-38-28-5968)，DOI 10.1364/AO.38.005968。
- WI02：Dong J.-T., Lu R.-S. *Sensitivity analysis of thin-film thickness measurement by vertical scanning white-light interferometry*. Applied Optics 51, 5668–5675 (2012)，[原摘要](https://opg.optica.org/ao/abstract.cfm?uri=ao-51-23-5668)，DOI 10.1364/AO.51.005668。
- WI03：Im J.等，*White-light colorimetric interferometry for measurement of thickness and topography on semiconductor structures*. Scientific Reports 15, 41902 (2025)，[原文Table 1及Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC12647734/)，DOI 10.1038/s41598-025-25799-3。
- WI04：Hayami M.等，*Thin-film measurement using Mirau-type coherence scanning interferometer*. Procedia CIRP 144, 497–501 (2026)，[原出版摘要](https://www.sciencedirect.com/science/article/pii/S2212827126003161)，DOI 10.1016/j.procir.2026.02.079。

类内比较：CSI并非“只能测不透明表面”，但纳米透明膜需要薄膜相位/振幅模型或其他信息。WI03实测说明小于50 nm可研究，也说明不能把轮廓仪的亚nm高度重复性直接赋给膜厚。面阵CSI可同时取得大量空间点，本项目五ROI的采样稀疏性并非天然优势；优势需要落在固定结构、目标参数和最终有效节拍上。

## 4. 光谱反射率SR：从简易装置到多层及学习算法

| 研究                         | 实际对象、用途及方法                                                              | 精度/一致性证据                                                                       | 时间与实时性证据                    | 阅读及边界                                                  |     |
| -------------------------- | ----------------------------------------------------------------------- | ------------------------------------------------------------------------------ | --------------------------- | ------------------------------------------------------ | --- |
| SR01 Kim等，2017             | 谱反射率直接相位提取；显示/半导体膜厚图                                                    | 仿真100 nm–4 μm误差<0.01%；实验300–2000 nm最大误差<40 Å＝4 nm                              | **算**640×480膜厚图2.6 s；不是曝光时间 | F；方法没有特别大的优势，单层膜限制，需要额外分析膜层折射率                         |     |
| SR02 Sánchez-Arriaga等，2023 | 微型光谱传感器＋LED，低成本R2R检测原型；约198.7/476.3 nm样品                                | 一种条纹间隔算法把476.3 nm测为431.51 nm，差44.79 nm；不能以“低成本”推定性能相同                          | 卤钨/氘灯对照积分0.65 s；不是所有配置总周期   | F相关段；该数值只对应指定算法/样品，不覆盖论文所有配置                           |     |
| SR03 Park等，2023            | 四层SiO₂/SiN/SiON/SiO₂、各名义100 nm；逐次沉积辅助单层样品＋校准SR                          | 论文摘要给各层不确定度10.8/9.8/7.8/3.3 nm；本次未核清覆盖因子，不擅称U(k=2)                             | 采/算—；辅助样品增加制样/标定工作          | **A找不到这篇论文的全文**；不把单层证书直接当多层每层证书                        |     |
| SR04 Bai等，2025             | 近法向环形回收探头＋遗传算法；SiO₂/Si，含约550 nm样品与厚度图                                   | 与椭偏差<2 nm；稳定性0.018 nm；谱拟合误差<±0.5%不是膜厚准确度                                       | 单点处理0.37 s；采集/运动是否全含未核清     | A及实验片段；光学结构经Zemax分析，不能据此称本项目首次Zemax联用                  |     |
| SR05 Rastgou等，2026         | 同一批均匀SiO₂/Si、Al₂O₃/Si，约10–2000 nm；SR与SE完整不确定度比较                         | 两法在研究的不确定度内一致；薄层SE较优，最厚样品SR较优；不填统一“最好精度”                                       | 统一含换样/拟合的节拍—                | A/F可读片段；同一论文在SE节交叉引用，不重复计数                             |     |
| SR06 Ghim、Rhee，2019        | 像素化偏振相机，一次采集角度/波长及p/s幅相；多层膜与椭偏比较                                        | 摘要报告实验可行性，逐层数值偏差/u—                                                            | 单次曝光式获取；完整解算Hz—             | A；属于角度/偏振信息增强，不是普通单角度无偏振R谱                             |     |
| SR07 Lee、Jin，2022          | ANN从SR求厚度；SiO₂/Si认证样品验证，训练1–110 nm                                      | 四证书样品名义10/30/50/100 nm；最佳网络平均offset 0.54 nm；只有部分网络通过作者的证书区间检验                  | 推断不需迭代；明确采/算秒数—             | F，Table 1/总结；证书区间检验不自动覆盖任意新膜、多层或分布外样品                  |     |
| SR08 Rastgou等，2025         | Sentech RM2000显微SR；10–2000 nm SiO₂/Si，15环入射角加权、带宽校正、光斑内厚度分布；工作标准gonio互比 | Table 1合成标准u_c=1.4–5.7 nm；11.3 nm样u_c=1.9 nm，2014.1 nm样u_c=5.7 nm；不是重复性或U(k=2) | 两种光源/扫描台/光谱仪；最终厚度采集＋计算节拍—   | F，本地PDF pp.3–11/Tables 1–2；NA0.39物镜≠实际15.9°入射半锥，参考几何不同 |     |

- SR01：Kim K., Kwon S., Pahk H. J. *Fast Analysis of Film Thickness in Spectroscopic Reflectometry using Direct Phase Extraction*. Current Optics and Photonics 1, 29–33 (2017)，[原摘要](https://opg.optica.org/copp/abstract.cfm?URI=copp-1-1-29)，DOI 10.3807/COPP.2017.1.1.029。
- SR02：Sánchez-Arriaga N. E.等，*A Spectroscopic Reflectance-Based Low-Cost Thickness Measurement System for Thin Films: Development and Testing*. Sensors 23, 5326 (2023)，[作者机构公开论文](https://eprints.whiterose.ac.uk/200885/1/sensors-23-05326.pdf)，DOI 10.3390/s23115326；§4.2–4.3。
- SR03：Park J., Bae J., Jang Y.-S., Jin J. *Thickness measurements and uncertainty evaluation of a multilayer thin-film sample using auxiliary single-layer samples*. Metrologia 60, 025007 (2023)，[DOI 10.1088/1681-7575/acbd9e](https://doi.org/10.1088/1681-7575/acbd9e)；[原论文公开副本及摘要](https://www.researchgate.net/publication/368700892_Thickness_measurements_and_uncertainty_evaluation_of_a_multilayer_thin-film_sample_using_auxiliary_single-layer_samples)。出版站访问受限；使用的是论文正文副本，不使用问答/二次综述作为数据来源。
- SR04：Bai J.等，*Normal incident optical reflectance spectroscopy for thin-film thickness measurement with genetic algorithm*. Measurement 256, 118511 (2025)，[原出版页](https://www.sciencedirect.com/science/article/pii/S0263224125018706)，DOI 10.1016/j.measurement.2025.118511。
- SR05：Rastgou M.等，*Comparison of thin-film thickness measurements using ellipsometry and reflectometry with uniform samples*. Metrologia 63, 015006 (2026)，[作者机构页](https://research.aalto.fi/en/publications/comparison-of-thin-film-thickness-measurements-using-ellipsometry/)、[原论文PDF](https://d-nb.info/1390783278/34)，DOI 10.1088/1681-7575/ae3964。
- SR06：Ghim Y.-S., Rhee H.-G. *Instantaneous thickness measurement of multilayer films by single-shot angle-resolved spectral reflectometry*. Optics Letters 44, 5418–5421 (2019)，[原摘要](https://pubmed.ncbi.nlm.nih.gov/31730072/)，DOI 10.1364/OL.44.005418。
- SR07：Lee J., Jin J. *A novel method to design and evaluate artificial neural network for thin film thickness measurement traceable to the length standard*. Scientific Reports 12, 2212 (2022)，[原文PDF](https://www.nature.com/articles/s41598-022-06247-y.pdf)，DOI 10.1038/s41598-022-06247-y。
- SR08：Rastgou M., Danilenko A., Peltoniemi J., Manoocheri F., Ikonen E.，*Optimizing measurement accuracy in microscope-based reflectometry for thin film optical properties*. MST 36, 075001 (2025)，[DOI 10.1088/1361-6501/ade329](https://doi.org/10.1088/1361-6501/ade329)，[本地PDF pp.3–11、Tables 1–2](<ref_papers/Rastgou 等 - 2025 - Optimizing measurement accuracy in microscope-based reflectometry for thin film optical properties.pdf>)。与SR05的2026年SE/SR比较是不同题名/DOI，不合并或混用数据。

类内比较：SR01解决速度，SR03解决多层的不确定度评估，SR06增加测量信息，SR07检查学习算法与长度标准的关系；它们不是同一种“算法提速”。SR03的每层不确定度明显大于许多单层重复性数字，是多层对比必须保留的反例。SR02也说明低成本原型不能仅凭结构简便就与工业SR等同。

## 5. 椭偏SE/MM与原位偏振测量

SR05是本类的共同单层基准，SI06是椭偏＋干涉混合基准；两者不在本节重复累计。

| 研究 | 实际对象、用途及方法 | 精度/一致性证据 | 时间与实时性证据 | 阅读及边界 |
|---|---|---|---|---|
| SE01 Tsuru等，2005 | 40周期Mo/Si EUV镜；原位自动椭偏，利用逐层沉积历史 | 平均周期7.07 nm；EUV 7.078 nm、X射线7.081 nm；约0.01 nm是方法间周期差 | 原位跟踪；最终参数更新时间— | A/结果片段；不是制成后80层各自独立0.01 nm准确度 |
| SE02 Kang等，2009 | PHOSt/PMAdMA聚合物双层及混合界面；IRSE与中子反射对照 | 一组IRSE上/下层67±16/138±16 nm，界面0±31 nm；NR为85±1/116±1 nm、界面8±1 nm；表中为90%区间 | 多角度IR谱；总时间— | F，Table 1；低反差/界面参数并非普遍亚nm可辨 |
| SE03 Likhachev，2015 | GLOBALFOUNDRIES 300 mm晶圆、多达五层；敏感性排序与参数相关检查 | 两个真实堆栈案例；可统一引用的绝对u和吞吐量— | 目标为工业常规分析；相同配置实测速度— | A/正文片段；限制参数数目与相关性，不是“增加层数就可解” |
| SE04 Naumann等，2020 | Al₂O₃等离子体ALD；原位Δ信号＋离线UV/IR光谱椭偏/XPS | 离线约100 nm膜的拟合值带±0.1 nm；不当全系统u。作者指出几nm膜的n与d不能同时可靠求取 | 原位24 ms时间分辨；**632.8 nm单波长**，不是24 ms完整SE多参数反演 | F，方法§IIA/结果；原位与离线不同测量模式 |
| SE05 Oh等，2025 | 超大视场成像Mueller光谱椭偏；半导体/DRAM实测、机器学习映射 | 20×20 mm视场、约6.5 μm横向分辨、千万条光谱；这些不是膜厚误差 | 35波长、多个偏振态；完整shot约110 s，整晶圆约3.1–3.7 h | F，Data acquisition；不能把相机瞬时采集或单点速度写成整片实时 |
| SE06 Kim，2022 | DLP选瞳位置/偏振、26波长450–700 nm，SiO₂约93/198/498/1014 nm及50 nm台阶；2D成像 | 与AFM剖面比较前调整AFM均值；Fig.9有差异曲线但未给统一绝对u；48 nm是物方像素间距，非膜厚准确度/光学分辨率 | 4.8×4.8 μm、100×100像素；采集48 s＋分析60 s＝108 s/次 | F，本地PDF pp.6–9；每像素只拟合膜厚，非七参盲反演；薄膜时RMSE谷变平 |

- SE01：Tsuru T.等，*Accurate measurement of EUV multilayer period thicknesses by in situ automatic ellipsometry*. J. Electron Spectrosc. Relat. Phenom. 144–147, 1083–1085 (2005)，[原出版页](https://www.sciencedirect.com/science/article/pii/S036820480500157X)，DOI 10.1016/j.elspec.2005.01.087。
- SE02：Kang S., Prabhu V. M., Soles C. L., Lin E. K., Wu W.-L. *Methodology for Quantitative Measurements of Multilayer Polymer Thin Films with IR Spectroscopic Ellipsometry*. Macromolecules 42, 5296–5302 (2009)，[NIST原文Table 1](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=902197)，DOI 10.1021/ma900707p。
- SE03：Likhachev D. V. *Efficient thin-film stack characterization using parametric sensitivity analysis for spectroscopic ellipsometry in semiconductor device fabrication*. Thin Solid Films 589, 258–263 (2015)，[原出版页](https://www.sciencedirect.com/science/article/abs/pii/S0040609015005830)，DOI 10.1016/j.tsf.2015.05.049。
- SE04：Naumann F.等，*In-situ real-time and ex-situ spectroscopic analysis of Al₂O₃ films prepared by plasma enhanced atomic layer deposition*. JVST B 38, 014014 (2020)，[作者机构接收稿](https://www-docs.b-tu.de/fg-physik-halbleiterspektroskopie/public/paper/2020/JVSTB_38_014014_accepted.pdf)，DOI 10.1116/1.5122797。稿中引言δΔ=0.1°、方法δΔ=0.01°存在表述差异，本页不选其中之一冒作膜厚精度。
- SE05：Oh J.等，*Ultra-wide-field imaging Mueller matrix spectroscopic ellipsometry for semiconductor metrology*. Nature Communications 16, 8512 (2025)，[原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12475497/)，DOI 10.1038/s41467-025-63511-1。
- SE06：Kim M.-G.，*Spectroscopic imaging ellipsometry for two-dimensional thin film thickness measurement using a digital light processing projector*. MST 33, 095016 (2022)，[DOI 10.1088/1361-6501/ac737e](https://doi.org/10.1088/1361-6501/ac737e)，[本地PDF pp.6–9，印刷pp.5–8、Figs.8–10](<ref_papers/Kim - 2022 - Spectroscopic imaging ellipsometry for two-dimensional thin film thickness measurement using a digit.pdf>)。AFM比较是均值配准后的形貌/台阶比较，不能冒充独立绝对膜厚校准。

类内比较：离线单层标定、原位单波长跟踪、完整SE、成像MM的时间与信息量不同。SE在超薄膜/n,k方面的成熟度有证据支持，但不能把其最好单层重复性推广到所有多层；SE02和SE03揭示的相关性同样会影响本项目TMM反演。

## 6. 色散共焦CC：须把峰位分层与反射率拟合分开

| 研究 | 实际对象、用途及方法 | 精度/一致性证据 | 时间与实时性证据 | 阅读及边界 |
|---|---|---|---|---|
| CC01 Niese、Quodbach，2018 | 商用色散共焦探头装入中试连续口服药膜涂布线，测湿膜厚 | 方法验证线性R²=0.999；绝对u和统一厚度误差— | 实际in-line实施；有效更新Hz— | A/方法片段；R²不是测厚准确度，也不是纳米薄膜验证 |
| CC02 Li等，2021 | 双共焦探头＋辅助膜、测自支撑薄膜 | 探头位移准确度<0.2 μm，距离标定σ约0.1 μm，整体报告准确度0.4 μm | 采/算— | A；明确区分探头指标与整个膜厚结果 |
| CC03 Bai等，2022 | 改进CC探头，环形光阑稳定入射角，轴向扫描取反射率，再拟合SiO₂/Si膜厚 | 摘要报告重复性约0.6 nm、反射率误差约±0.05；并非0.6 nm可溯源准确度 | 比较扫描0.05–0.4 mm/s，膜厚变化<0.22 nm；单点总秒数— | A；混合SR方法，纳米测厚不依赖上下界面共焦峰分开 |
| CC04 李婧雯，2023 | 同方向硕士研究；可控光阑、扫描自参考谱、SiO₂/Si₃N₄ | 摘要报告重复性0.05 nm、金银铝反射率与分光光度计差<5%；膜厚与SE定量差/u— | 扫描达1 mm/s，作者报告单点可<2 s | A，学位论文；与CC03同团队连续工作，不当独立复现实验 |
| CC05 Liu等，2024 | 石英/空气五层透明板，约0.1/0.2 mm量级，考虑折射逐层校正 | 摘要给最大绝对误差13 μm、最大相对误差4.27%；正文在校正前另有34.21 μm/10.98%情形 | 多点厚度与平行度；总时间— | F；18层是按最小厚度/量程计算的理论容量，实测五层，不是18层纳米膜 |
| CC06 Papastathopoulos等，2006（OL） | 色散焦点＋Linnik谱干涉点传感器；0.8 NA、平金属镜、约30 μm轴向范围 | 验证单点高度提取；没有本文统一重复性/U；引言所述一般纳米分辨率不作本装置实测值 | 单shot无轴向扫；要测多个位置/轮廓仍需移动；最终Hz— | F，本地PDF pp.1–3；仅高度、非逐层膜厚；与CC07同组前后发展 |
| CC07 Papastathopoulos等，2006（AO） | 加50 μm共焦孔的CCSI，0.8 NA；镜面、Ra约2.5 μm粗糙金属/钨板台阶；抑制离焦啁啾 | 证明干涉波包近等周期，可FFT解高度；利用DOE二阶焦点扩范围＞40 μm；非绝对膜厚U | 单shot点读出；图形/多点仍需空间取样；绝对采/算Hz— | F，本地PDF pp.2–9；NA变化会改变谱包络与通光量；不是普通CC峰位测厚 |
| CC08 Hillenbrand等，2014 | 有限照明/接收孔、像差/渐晕、镜面/漫反射的共焦谱形模型；50 μm芯，实测验证与Zemax分析 | 假定峰定位0.1像素时估计轴向1.4 μm；这是推估，不是实测U；漫反射谱宽仍有模型差异 | 几何模型较快但无统一秒数/Hz；不能由射线数推在线速度 | F，本地PDF pp.2、6–8；不含邻孔串扰/实际粗糙体积等全部效应，不是纳米膜测厚证明 |
| CC09 Zhao等，2024 | CCSI＋HHT，对照FT/WT；PZT位移和5/10/50 μm量块台阶，处理非平稳谱相位 | 台阶均值5.02/9.98/49.94 μm，结果σ=0.06/0.05/0.08 μm；不是薄膜20 nm准确度或同一点重复性证明 | 10次扫描、每表面10点形成100组高度比较；计算秒数/在线Hz— | F，本地PDF pp.6–8/Fig.12；正负OPD判别示例主要为仿真；不是仅换算法就可用于本项目 |

- CC01：Niese S., Quodbach J. *Application of a chromatic confocal measurement system as new approach for in-line wet film thickness determination in continuous oral film manufacturing processes*. Int. J. Pharm. 551, 203–211 (2018)，[原摘要](https://pubmed.ncbi.nlm.nih.gov/30223080/)，DOI 10.1016/j.ijpharm.2018.09.028。
- CC02：Li J.等，*Thickness measurement method for self-supporting film with double chromatic confocal probes*. Applied Optics 60, 9447–9452 (2021)，[原摘要](https://pubmed.ncbi.nlm.nih.gov/34807085/)，DOI 10.1364/AO.432384。
- CC03：Bai J.等，*A new method to measure spectral reflectance and film thickness using a modified chromatic confocal sensor*. Optics and Lasers in Engineering 154, 107019 (2022)，[原出版页](https://www.sciencedirect.com/science/article/abs/pii/S0143816622000744)，DOI 10.1016/j.optlaseng.2022.107019。
- CC04：李婧雯，*基于光谱共焦传感器的薄膜测厚技术研究*，清华大学硕士论文，2023-05-17答辩，[大学论文原始记录及中英文摘要](https://newetds.lib.tsinghua.edu.cn/qh/paper/summary?dbCode=ETDQH&sysId=281494)。未取得63页全文，不将摘要扩写成完整复现。
- CC05：Liu T., Hong Y., Wu J.等，*A New Method for Measuring Multilayer Thickness Using a Chromatic Confocal Sensor*. Nanomanufacturing and Metrology 7, 22 (2024)，[原文§3–4](https://doi.org/10.1007/s41871-024-00241-w)。
- CC06：Papastathopoulos E., Körner K., Osten W.，*Chromatically dispersed interferometry with wavelet analysis*. Optics Letters 31, 589–591 (2006)，[DOI 10.1364/OL.31.000589](https://doi.org/10.1364/OL.31.000589)，[本地PDF pp.1–3](<ref_papers/Papastathopoulos 等 - 2006 - Chromatically dispersed interferometry with wavelet analysis.pdf>)。
- CC07：同作者，*Chromatic confocal spectral interferometry*. Applied Optics 45, 8244–8252 (2006)，[DOI 10.1364/AO.45.008244](https://doi.org/10.1364/AO.45.008244)，[本地PDF pp.2–9](<ref_papers/Papastathopoulos 等 - 2006 - Chromatic confocal spectral interferometry.pdf>)；正文明确引用CC06为先前工作，不能当作两个团队独立复现。
- CC08：Hillenbrand M., Mitschunas B., Brill F., Grewe A., Sinzinger S.，*Spectral characteristics of chromatic confocal imaging systems*. Applied Optics 53, 7634–7642 (2014)，[DOI 10.1364/AO.53.007634](https://doi.org/10.1364/AO.53.007634)，[本地PDF pp.2、6–8，Figs.9–10](<ref_papers/Hillenbrand 等 - 2014 - Spectral characteristics of chromatic confocal imaging systems.pdf>)。
- CC09：Zhao Y., Chang S., Zhang Y., Xia H.，*Application of the Hilbert-Huang transform to evaluate signals in chromatic confocal spectral interferometry*. Applied Optics 63, 9088–9096 (2024)，[DOI 10.1364/AO.544399](https://doi.org/10.1364/AO.544399)，[本地PDF pp.6–8，Figs.9、12–14](<ref_papers/Zhao 等 - 2024 - Application of the Hilbert-Huang transform to evaluate signals in chromatic confocal spectral interf.pdf>)。

本轮对旧综述的修正：**普通双峰CC的微米级厚度下限，不适用于所有使用CC平台的混合测厚方法**。CC03/CC04通过反射率光谱拟合测纳米膜，与本项目在“模型化膜厚”上更接近；不能声称本项目独有这种能力。另一方面，CC04的0.05 nm是摘要中的重复性，不能反过来宣称它已证明所有纳米多层膜达到0.05 nm准确度。

## 7. 低相干/OCT：工业厚涂层、三维层析与模型扩展

| 研究 | 实际对象、用途及方法 | 精度/一致性证据 | 时间与实时性证据 | 阅读及边界 |
|---|---|---|---|---|
| OC01 Lin等，2015 | 药片包衣；OCT与太赫兹脉冲成像离线比较，研究厚度可测边界 | 具体样品的定量范围/差值本次摘要中未完整核得，不填纳米准确度 | 本文对照为off-line；此前in-line应用不算本文已验证节拍 | A；散射与表面粗糙度影响分层，不只由名义轴向分辨率决定 |
| OC02 Wolfgang等，2019 | PET验证样及商业Thrombo ASS/Pantoloc药片；OCT对比切片显微、µCT/TPI | 显微平均包衣71.0/83.7 μm；8.7/6.5 μm是样品间变化，不是OCT误差 | at-line验证，秒数/有效Hz— | A；用于制造期间周期性验证，不能只看相关性 |
| OC03 Shao等，2019 | 汽车电子PCB保护涂层，超高分辨SD-OCT＋分割，对比破坏性显微截面 | OCT−显微均差−0.82 μm，差值σ=1.30 μm，范围−4.28至2.54 μm | 可形成约5.03×3.77 mm厚度图；完整成图/分割时长— | F，Fig.7/8；差值σ不是OCT自身重复性；工业合作案例但非纳米膜 |
| OC04 Ku、Shu，2024预印本 | FD-OCT多层n、d联合恢复；分离一次反射，再拟合谱 | 两层**仿真**相对误差<0.01%；没有据此确认实物误差 | 算法复杂度随层数线性增长的作者分析；实测节拍— | A/S；只作算法方向，不计作工业或实验验证 |
| OC05 Volkov等，2025 | 相位串联低相干测表面振动；1310 nm、40 nm光谱宽；稳定辅助腔补偿参考扫描器 | 静止双腔相位噪声＜0.01 rad对应＜1 nm分辨能力；5 kHz振幅与激光干涉校准差＜3 nm | 所述振动工作频段约2–20 kHz；论文明确不能连续测量，20 kHz非连续膜厚/七参更新率 | F，本地PDF pp.9–16；不是OCT纳米膜层析/绝对多层厚度测量，实际读图以出版页为准 |

- OC01：Lin H., Dong Y., Shen Y., Zeitler J. A. *Quantifying Pharmaceutical Film Coating with Optical Coherence Tomography and Terahertz Pulsed Imaging: An Evaluation*. J. Pharm. Sci. 104, 3377–3385 (2015)，[原论文摘要](https://pubmed.ncbi.nlm.nih.gov/26284354/)，DOI 10.1002/jps.24535。
- OC02：Wolfgang M.等，*At-line validation of optical coherence tomography as in-line/at-line coating thickness measurement method*. Int. J. Pharm. 572, 118766 (2019)，[原摘要](https://pubmed.ncbi.nlm.nih.gov/31705973/)，DOI 10.1016/j.ijpharm.2019.118766。
- OC03：Shao X.等，*Nondestructive Measurement of Conformal Coating Thickness on Printed Circuit Board With Ultra-High Resolution Optical Coherence Tomography*. IEEE Access 7, 18138–18145 (2019)，[作者机构原文](https://dr.ntu.edu.sg/server/api/core/bitstreams/969f2bb9-2ca7-46fa-af26-0a780356f1a3/content)，DOI 10.1109/ACCESS.2019.2896622。
- OC04：Ku Y.-L., Shu Y.-G. *Measuring the refractive index and thickness of multilayer samples by Fourier domain optical coherence tomography* (2024)，[作者预印本](https://arxiv.org/abs/2404.11736)。本次只确认该版本，不推定已通过期刊或实测验证。
- OC05：Volkov P.等，*Phase Tandem Low-Coherence Interferometry for Surface Vibration Measurements*. Sensors 25, 681 (2025)，[DOI 10.3390/s25030681](https://doi.org/10.3390/s25030681)，[本地PDF pp.9–16，Figs.11、16及结论](<ref_papers/Volkov 等 - 2025 - Phase Tandem Low-Coherence Interferometry for Surface Vibration Measurements.pdf>)。文档提取含叠加的审稿旧文本，关键值以实际渲染的正式页14、16核对，不依据隐藏旧稿层改写结论。

类内比较：标准OCT擅长透明/散射厚层的空间层析，模型型扩展则可能超出简单包络分层限制。其“分层分辨率”“相位小位移灵敏度”“模型拟合纳米膜”是三种不同能力。本项目不应把OCT在药片/PCB上的微米误差，作为自身在完全不同样品上更优的证据。

## 8. XRR：纳米层、周期与原位高速特例

| 研究 | 实际对象、用途及方法 | 精度/一致性证据 | 时间与实时性证据 | 阅读及边界 |
|---|---|---|---|---|
| XR01 Colombi等，2008 | 20实验室首次全球XRR比对；GaAs/AlAs多层、层厚约9.5 nm | 原文结论：埋藏层室内重复性约0.03 nm、实验室间约0.1 nm、拟合约0.05 nm；表面氧化层较差 | 不是统一节拍试验；采集动态范围影响结果 | F可读结论/表；各统计对象不同，非所有层相同准确度 |
| XR02 Windover等，2014 | GaAs/AlAs认证层组，改变样品对准并拟合厚度/密度 | 提出利用埋藏层参数对准；本次未取得可泛化的绝对u数字 | 采/算— | A；“有认证样品”不免除对准和模型检查 |
| XR03 Greco等，2019 | 三种有机半导体生长，372条实验XRR曲线，神经网络提厚度/粗糙度/SLD | 对人工辅助传统拟合，参数MAPE约8–18%；不是对物理真值的误差 | **算**毫秒级；数据采集时间与算时分开 | F/A；粗糙度最难，仿真训练优势没有全部迁移到实验 |
| XR04 Schumi-Mareček等，2024 | 同步辐射快速XRR：静态Au及动态PMMA旋涂 | 主要验证动态测量/拟合，不能由最快曝光推导0.01 nm准确度 | 静态Au曲线采集1.4 ms；动态大数据分析NN约20 ms/条、refnx约2 s/条 | F相关段；高速专用光束/探测器，不是常规台式XRR通用节拍 |

- XR01：Colombi P.等，*Reproducibility in X-ray reflectometry: results from the first world-wide round-robin experiment*. J. Appl. Cryst. 41, 143–152 (2008)，[原出版记录](https://journals.iucr.org/paper?buy=yes&cnor=he5386)，DOI 10.1107/S0021889807051904；数值来自原论文公开副本§5–6，不是厂商规格。
- XR02：Windover D.等，*Determining sample alignment in X-ray Reflectometry using thickness and density from GaAs/AlAs multilayer certified reference materials*. MST 25, 105007 (2014)，[NIST原记录](https://www.nist.gov/publications/determining-sample-alignment-x-ray-reflectometry-using-thickness-and-density-gaasalas)，DOI 10.1088/0957-0233/25/10/105007。
- XR03：Greco A.等，*Fast fitting of reflectivity data of growing thin films using neural networks*. J. Appl. Cryst. 52, 1342–1347 (2019)，[原文](https://journals.iucr.org/j/issues/2019/06/00/vh5106/index.html)，DOI 10.1107/S1600576719013311。
- XR04：Schumi-Mareček D.等，*Millisecond X-ray reflectometry and neural network analysis: unveiling fast processes in spin coating*. J. Appl. Cryst. 57, 314–323 (2024)，[原摘要](https://pubmed.ncbi.nlm.nih.gov/38596729/)、[原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11001405/)，DOI 10.1107/S1600576724001171。

类内比较：不能把XRR一律判为“慢且不能实时”，XR04是明确反例；也不能把同步辐射1.4 ms能力和台式设备的售价/精度拼在一起。XR01与XR03分别说明跨实验室模型选择、机器学习参考标签都影响结论。对本项目，XRR可提供层厚/密度的独立信息，不承担相同外部空气腔间距测量。

## 9. 高分辨XRD与晶体超晶格

| 研究 | 实际对象、用途及方法 | 精度/一致性证据 | 时间与实时性证据 | 阅读及边界 |
|---|---|---|---|---|
| XD01 Tanaka等，1988 | GaAs/AlAs短周期；用一阶超晶格Bragg峰及同步辐射确定周期 | 摘要示例周期14±0.01到60±0.8 Å，即1.4±0.001到6±0.08 nm；随结构变化 | 采/算— | A；是周期及特定相近双层条件，不是所有独立层 |
| XD02 Hollermann等，2019 | 溅射外延GeTe/Sb₂Te₃超晶格，面向相变存储；衍射与运动学模型推组分/组成层 | 摘要确认Vegard关系与方法；逐层绝对u— | 非破坏；完整秒数— | A；晶格/组分模型适用性重要，不适用于任意非晶堆栈 |
| XD03 Goray等，2020 | AlGaAs/GaAs多周期超晶格，HRXRD＋XRR/DXRR＋STEM互证 | 预期值与测得层厚差1–3%；不是可溯源不确定度 | 采/算—；多技术研发表征 | A；共同周期/组分参数不等于逐层独立反演全部上千层 |

- XD01：Tanaka C.等，*Determination of the GaAs/AlAs Superlattice Period from the First-Order Superlattice Bragg Reflection*. Japanese Journal of Applied Physics 27, 1109–1110 (1988)，[原论文书目/摘要入口](https://cir.nii.ac.jp/crid/1572261553007909760)（J-STAGE来源摘要）；误差覆盖因子未核到。
- XD02：Hollermann H.等，*Stoichiometry Determination of Chalcogenide Superlattices by Means of X-Ray Diffraction and its Limits*. Physica Status Solidi RRL 13, 1800577 (2019)，[作者稿及期刊身份](https://arxiv.org/abs/1807.02829)，DOI 10.1002/pssr.201800577；不将2018预印本算作另一项研究。
- XD03：Goray L.等，*Matched characterization of super-multiperiod superlattices*. J. Phys. D 53, 455103 (2020)，[作者机构记录](https://pureportal.spbu.ru/en/publications/matched-characterization-of-supermultiperiod-superlattices%2842900755-05b6-44fd-bf83-e0ab9b4c7fd8%29.html)，DOI 10.1088/1361-6463/aba4d6。

类内比较：对晶体超晶格，晶格与卫星峰带来的约束是本项目可见/UV反射谱未必具有的。XD01的极小周期不确定度有特定结构条件，XD03的1–3%则是与预期值之差；这两个数字不能不加区分地排名。普通介质DBR、EUV Mo/Si和晶体量子阱需分组讨论。

## 10. EUV/软X射线：吸收、化学与掩模相位

这里把EUV反射与成像列为一类，但不能视为同一种配置。它们引入与UV/可见光不同的材料对比和穿透深度；设备、真空和光源条件也不同。

| 研究 | 实际对象、用途及方法 | 精度/一致性证据 | 时间与实时性证据 | 阅读及边界 |
|---|---|---|---|---|
| EU01 Tanksalvala等，2021 | 29.3 nm高次谐波光源，掺杂Si纳米结构及SiO₂/Si₃N₄薄层；相敏EUV反射成像 | 报告轴向精密度约2 Å，即0.2 nm；这不是每个材料/层厚的绝对U | 材料重建用5角度、每角301个扫描位置及HDR曝光；全流程秒数— | F图2–3及方法；另一个424位置、0.1 s曝光的成像数据不用于该材料反演，不能拼成其总时间 |
| EU02 Sherwin等，2021 | EUV吸收型相移掩模；建模反射相位，跟踪存放后的污染增长 | 厚度**变化灵敏度**3σ＜6 pm，相位3σ＜0.2°；不是初始多参数堆栈的绝对厚度误差 | 采/算—；初始模型多参数，作者也指出绝对拟合准确度较难判断 | A；微扰分析固定了初始模型，不能把6 pm推广到任意未知膜 |
| EU03 Hansen等，2025 | Pt/Nb/Ru薄层，XRR、EUV等跨仪器不确定度比较；示例Ru/Si约30 nm | 表4：XRR 29.0±0.5 nm、PTB EUV 30.834±0.065 nm、另一EUV配置31.179±0.076 nm；后两者为所用模型下的标准不确定度 | 多技术计量研究，不是产线统一节拍；时间— | F表4及讨论；模型/预算不同，不能直接宣布这些结果全部相容，或以最小误差条代表实际偏差 |

- EU01：Tanksalvala M.等，*Nondestructive, high-resolution, chemically specific 3D nanostructure characterization using phase-sensitive EUV imaging reflectometry*. Science Advances 7, eabd9667 (2021)，[原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC7840142/)，DOI 10.1126/sciadv.abd9667；后续公开稿不另计一项研究。
- EU02：Sherwin S.等，*Picometer sensitivity metrology for EUV absorber phase*. J. Micro/Nanopatterning, Materials, and Metrology 20, 031011 (2021)，[作者机构摘要](https://escholarship.org/uc/item/2p42q3sr)，DOI 10.1117/1.JMM.20.3.031011。
- EU03：Hansen P.-E.等，*Instrumentation and uncertainty evaluation for absolute characterization of thin films and nanostructured surfaces in advanced optical metrology*. Metrologia 62, 025010 (2025)，[作者机构全文](https://ris.utwente.nl/ws/portalfiles/portal/523189492/Hansen_2025_Metrologia_62_025010.pdf)，DOI 10.1088/1681-7575/adbbf3。

类内比较：EU02的皮米数字来自变化检测，EU03的数字来自模型下的不确定度预算，EU01还包含横向成像与化学对比；三者不能直接按最小数字排序。对EUV工作膜，使用工作波长本身有优势；对本项目可见/UV透明层与外部空气腔，不必为追求小数字而改成EUV真空系统。

## 11. 光学散射/OCD：图形几何而不只是平面层厚

OCD利用角度、波长、偏振和衍射对三维周期结构的敏感性，模型通常涉及严格电磁计算。它与平面TMM的未知量、计算量和标定对象不同。

| 研究 | 实际对象、用途及方法 | 精度/一致性证据 | 时间与实时性证据 | 阅读及边界 |
|---|---|---|---|---|
| OD01 Germer等，2009 | 约120 nm周期、45 nm线宽、120 nm高光刻胶线；构建散射计量不确定度预算 | 改变约束/分析策略，组合标准CD不确定度约1.5→0.9 nm；Type A分量约0.04→0.3 nm，说明随机分量与总预算不一定同向变化 | 完整采/算— | F；是特定图形尺寸，不是任意薄膜层厚 |
| OD02 Germer等，2011 | 600 nm周期、约100 nm线宽Si光栅；270–1000 nm Mueller矩阵、5个方位角，与CD-AFM互比 | 中央模型宽111.4 nm、高229.9 nm、氧化层1.9 nm；对应U(k=2)约1.22、0.91、0.23 nm | 多波长/多方位；整次采/算— | F表1–2；宽度定义随截面高度变化；并非每块光栅都落在互相不确定度内 |
| OD03 Hammerschmidt等，2017 | FEM前向＋Bayesian反演，研究散射参数后验、相关性及数值计算精度 | 原摘要支持不确定度评估方法；本次未核到可推广到产品的统一绝对u | 全流程秒数—；加速或局部近似不代表模型误差消失 | A/方法；未据此宣称独立工业实测精度 |
| OD04 Schmidt等，2022 | IBM/Nova VTS会议研究：约4.5 μm高层组上沟槽、MRAM的ILD、NS-GAA上M1；选择滤掉埋层贡献 | 与CDSEM/截面SEM/TEM及OCD对照；图给相关/离散，未见可统一引用的完整厚度U | 强调简化建模与time-to-solution；没有最终每点秒数/整片吞吐— | F，本地PDF pp.4–9；不测全部埋层，且与OD05共享方法/主要案例 |
| OD05 Schmidt等，2023 | VTS期刊展开，Nova PRISM光谱干涉＋选择性深度过滤；另加入小训练集比较 | 五片训练、两片测试，过滤后沟槽CD的ML对CDSEM R²=0.94、斜率0.95；非0.94 nm误差；M1还与TEM/OCD比较 | 无完整采集/拟合秒数，不能以简化模型直接定为实时Hz | F，本地PDF pp.5–11/Figs.4–8；OD04的期刊后续，不算独立工业复现，未报告通用购机价 |

- OD01：Germer T. A., Patrick H. J., Silver R. M., Bunday B.，*Developing an Uncertainty Analysis for Optical Scatterometry*. Proc. SPIE 7272, 72720T (2009)，[NIST记录](https://www.nist.gov/publications/developing-uncertainty-analysis-optical-scatterometry)、[作者全文](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=901617)。
- OD02：Germer T. A., Patrick H. J., Dixson R. G.，*A Traceable Scatterometry Measurement of a Silicon Line Grating*. Frontiers of Characterization and Metrology for Nanoelectronics 2011，[NIST记录及年份](https://www.nist.gov/publications/traceable-scatterometry-measurement-silicon-line-grating)、[全文](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=908506)。
- OD03：Hammerschmidt M.等，*Quantifying parameter uncertainties in optical scatterometry using Bayesian inversion*. Proc. SPIE 10330, 1033004 (2017)，[作者机构记录](https://publikationen.bibliothek.kit.edu/1000075443)、[作者稿](https://arxiv.org/abs/1707.08467)，DOI 10.1117/12.2270596。
- OD04：Schmidt D.等，*Vertical travelling scatterometry for metrology on fully integrated devices*. Proc. SPIE 12053, 120530S (2022)，[DOI 10.1117/12.2614077](https://doi.org/10.1117/12.2614077)，[本地PDF pp.4–9](<ref_papers/Schmidt 等 - 2022 - Vertical travelling scatterometry for metrology on fully integrated devices.pdf>)。
- OD05：Schmidt D.等，*Spectral interferometry for fully integrated device metrology*. J. Micro/Nanopatterning, Materials, and Metrology 22, 031203 (2023)，[DOI 10.1117/1.JMM.22.3.031203](https://doi.org/10.1117/1.JMM.22.3.031203)，[本地PDF pp.5–11](<ref_papers/Schmidt 等 - 2023 - Spectral interferometry for fully integrated device metrology.pdf>)。参考文献4即OD04，不能把相同三案例再当三组独立验证。

类内比较：OCD有量产图形计量背景，但模型形状、光学常数、入射角、数值误差和独立CD参考会控制实际误差。对本项目平整少层膜，OCD复杂度未必带来等价收益；对有横向微纳周期的器件，平面TMM本身又不足以替代OCD。不能将“周期多层膜”和“横向光栅”混为同一对象。

## 12. 皮秒超声/超快光声：不透明层的独立物理信息

泵浦产生应力/声波，探测反射率随时间变化；回波时间或声学振荡结合声速、密度、弹性和界面模型推厚度。光学穿透很浅不一定阻止声学探测，但声速/层间接触的不确定性会进入结果。

| 研究 | 实际对象、用途及方法 | 精度/一致性证据 | 时间与实时性证据 | 阅读及边界 |
|---|---|---|---|---|
| PU01 Dai等，2021 | BAW/RF相关AlN/AlScN及金属堆栈；讨论晶圆量测与皮秒超声 | 原文为厂商参与的工业会议研究；本次未核到可独立复算的统一u/误差表 | 强调生产过程使用；具体整点/整片时间— | A/会议原稿可检索内容；不以“量产应用”代替第三方准确度验证 |
| PU02 Zhou等，2022 | 8英寸MEMS压电晶圆，Mo约100–300 nm、AlScN约600–1000 nm及三层结构 | 一处Mo结果99.8 nm，对SEM 101.3 nm，差1.5 nm；作者概括一致性约98%，并非所有点U=2% | 论文将8 s/点称作single-point simulation；不是已经核实的硬件曝光或最终更新周期 | F有关结果；表中部分偏差量纲不清，本表不转写为nm精度 |
| PU03 Pupeikis等，2023 | 单腔双梳激光异步采样，钨薄层及超快声学 | 钨厚700±4 Å，即70±0.4 nm；±的覆盖定义本次未核到 | 激光80 MHz、重复频差500 Hz；噪声展示涉及4096次平均，不能把500 Hz当作该厚度精度下的最终输出频率 | F相关段；12.5 ns光学延迟范围也不是墙钟耗时 |
| PU04 Dong等，2024 | Au/W纳米膜，改进泵探信号拟合与重复性；与轮廓仪互比 | W约749.20 nm，30次σ=0.62 nm；轮廓仪730 nm，差约2.6%；Au不同膜与轮廓仪也有1–4 nm差 | 完整采/算—；重复次数已报告 | F结果段；亚nm重复性不等于亚nm准确度，声学参数和参考仪器也有误差 |

- PU01：Dai J.等，*Advantages of Picosecond Ultrasonic Technology for Advanced RF Metrology*. CSTIC (2021)，[会议原记录](https://ieeexplore.ieee.org/document/9461541/)、[作者公司会议稿](https://ontoinnovation.com/writable/files/Resources/CSTIC-2021_6-37_Johnny-Dai.pdf)。
- PU02：Zhou Y., Gu Y., Zhang S.，*Nondestructive Wafer Level MEMS Piezoelectric Device Thickness Detection*. Micromachines 13, 1916 (2022)，[原文](https://www.mdpi.com/2072-666X/13/11/1916)，DOI 10.3390/mi13111916。
- PU03：Pupeikis J.等，*Efficient pump-probe sampling with a single-cavity dual-comb laser: Application in ultrafast photoacoustics*. Photoacoustics 29, 100439 (2023)，[作者机构全文](https://ethz.ch/content/dam/ethz/special-interest/phys/quantum-electronics/ultrafast-laser-physics-dam/publications_awards/publications/2022/502%20%28Photoacoustics%2029%2C%20100439%2C%202023%29%20Invited%20Paper.pdf)，DOI 10.1016/j.pacs.2022.100439；在线2022与卷期2023不另算两篇。
- PU04：Dong J.等，*Sensitivity Improvements for Picosecond Ultrasonic Thickness Measurements in Gold and Tungsten Nanoscale Films*. Nanomanufacturing and Metrology 7, 7 (2024)，[出版页](https://link.springer.com/article/10.1007/s41871-024-00228-7)、[作者全文](https://ull.tju.edu.cn/paper/2024/dongjiaqi-nmm-2024.pdf)，DOI 10.1007/s41871-024-00228-7。

类内比较：对不透明金属/压电层组，皮秒超声可能提供反射光谱没有的埋藏界面信息；PU04同时说明重复性和方法间差值必须分列。它不是免费获得几何真值：厚度与声速耦合、回波归属、界面应力和平均次数均需标定。不能用激光重复频率替代计量节拍。

## 13. AFM/台阶计量：直接高度与其对象限制

以下研究选择可溯源的纳米台阶计量。接触/非接触AFM、触针轮廓仪不是同一能力；本表不把AFM数值移植给普通触针。要由表面台阶得到膜厚，必须有合适的裸露参考、去膜区或制样结构。

| 研究 | 实际对象、用途及方法 | 精度/一致性证据 | 时间与实时性证据 | 阅读及边界 |
|---|---|---|---|---|
| AF01 Orji等，2004 | 带原生氧化层Si(111)单原子台阶；校准AFM和实验室互比 | 该研究给出304±8 pm，U(k=2)；互比平均值间σ约6 pm | 扫描、漂移控制、重复测量；统一每次秒数— | A/计量原记录；是特殊台阶标准，不是未知多层膜每层0.008 nm误差 |
| AF02 Misumi等，2006 | 3/5/7/10 nm薄膜台阶，三轴干涉计量AFM；基线拟合点选择 | U(k=2)＜0.4 nm；基准直线及采样点影响预算 | 完整扫描/处理时间— | A；台阶的参考面与拟合区本身需定义 |
| AF03 He等，2015 | Si(111)约0.3–10 nm原子台阶；用XRD联系晶格尺度，标AFM Z倍率 | 不确定度约4.7–5.9%；0.3 nm是台阶高度，不是测量误差 | 完整扫描时间— | A；倍率、噪声、热漂移、探针及表面处理不能省略 |

- AF01：Orji N. G., Dixson R. G., Fu J., Vorburger T. V.，*Traceable Pico-Meter Level Step Height Metrology*. Wear 257 (2004)，[NIST原记录](https://www.nist.gov/publications/traceable-pico-meter-level-step-height-metrology)。
- AF02：Misumi I.等，*Reliability of parameters of associated base straight line in step height samples: Uncertainty evaluation in step height measurements using nanometrological AFM*. Precision Engineering 30, 13–22 (2006)，[出版摘要](https://www.sciencedirect.com/science/article/abs/pii/S0141635905000528)，DOI 10.1016/j.precisioneng.2005.03.002。
- AF03：He B. C.等，*Calibrating the Z-magnification of atomic force microscope below 10 nm by single-atom steps*. Thin Solid Films 584, 372–376 (2015)，[出版摘要](https://www.sciencedirect.com/science/article/pii/S0040609015000292)，DOI 10.1016/j.tsf.2015.01.019。

类内比较：有可访问台阶时，AFM可绕开光学折射率—厚度相关；连续均匀堆栈没有裸露界面时却不能直接读出各埋藏层。它适合作为本项目部分样品的独立高度参考，不应以特殊标准台阶的皮米计量结果承诺大视场在线膜厚精度。

## 14. 截面TEM/STEM：局部界面与尺度定义

该类常用于检查层是否存在、互扩散、粗糙和局部厚度。但空间分辨率、边界定位重复性和最终几何厚度不确定度不同；FIB制样、束损伤、倾斜、倍率及取样位置都需计入。EM02–03是相关尺度校准研究，不冒称其已测本项目四层样品。

| 研究 | 实际对象、用途及方法 | 精度/一致性证据 | 时间与实时性证据 | 阅读及边界 |
|---|---|---|---|---|
| EM01 Ehrstein等，2006 | 约2 nm栅氧化层，SE、电容-电压、HRTEM/Z对比STEM多技术互比 | 物理边界、光学厚度与电学等效厚度不一定相同；本次未核到可直接统一使用的绝对u | 离线制样/取像，完整耗时— | A；不能把SE−TEM差全部归因于某一种方法错误 |
| EM02 Dai等，2013 | 晶格/特征对间距校准STEM；约100 nm线结构CD参考计量 | 10次重复σ=0.023 nm；故意离焦/对准误差可引入0.20/1.3 nm影响；5次独立TEM结果相差＜1.2 nm | 含制样、倍率校准与独立测量；统一总耗时— | A；0.023 nm属于**横向CD重复性**，不是膜厚U |
| EM03 Kobayashi等，2021 | TEM倍率变化导致亚nm计量不确定度；用Si(220)约0.192 nm晶格作尺度 | 更换样品后重新校准可达约3.2%相对不确定度；不是每层膜均0.192 nm精度 | 多天/镜头状态的系统研究；单次测量秒数— | A；日间变化、滞后和畸变不能由一张高分辨图排除 |

- EM01：Ehrstein J. R.等，*A Comparison of Thickness Values for Very Thin SiO2 Films by Using Ellipsometric, Capacitance-Voltage and HRTEM Measurements*. J. Electrochem. Soc. 153 (2006)，[NIST原记录](https://www.nist.gov/publications/comparison-thickness-values-very-thin-sio2-films-using-ellipsometric-capacitance)。
- EM02：Dai G.等，*Reference nano-dimensional metrology by scanning transmission electron microscopy*. MST 24, 085001 (2013)，[出版摘要](https://doi.org/10.1088/0957-0233/24/8/085001)，DOI 10.1088/0957-0233/24/8/085001。
- EM03：Kobayashi K., Misumi I., Yamamoto K.，*Experimental evaluation of uncertainty in sub-nanometer metrology using transmission electron microscopy due to magnification variation*. MST 32, 095011 (2021)，[出版入口](https://doi.org/10.1088/1361-6501/ac03e4)、[作者机构成果页，2021条](https://unit.aist.go.jp/mcml/rg-nd/results-e/index.html)，DOI 10.1088/1361-6501/ac03e4。

类内比较：TEM能直接展示界面，是检查“均匀平面层”假设的重要手段，但一张局部截面不自动代表五ROI或整片平均。对本项目可用作抽样互证，不能把切片所需时间忽略后与在线光谱逐点速度比较，也不能把像素尺寸当作绝对层厚误差。

## 15. XRF/GIXRF：元素面密度与层厚联合约束

常规XRF首先提供元素组成、面质量等信息；由面质量换成几何厚度还需密度。GIXRF的入射角扫描以及与XRR联合，可增加深度信息和减少相关性。“无样品参考标准”不等于仪器、原子参数和通量不用标定。

| 研究 | 实际对象、用途及方法 | 精度/一致性证据 | 时间与实时性证据 | 阅读及边界 |
|---|---|---|---|---|
| XF01 Kolbe等，2005 | 5–50 nm Cu/Ni单层/双层及约3 nm C盖层；无样品参考XRF与XRR互比 | 报告在所评不确定度内相容；本次未核到可统一使用的XRF数值u | 采/算—；光束/探测器标定研究 | A；不能把文中XRR典型百分比当成XRF精度 |
| XF02 Hönicke等，2019 | HfO₂/Al₂O₃/SiO₂等超薄层组，GIXRF＋XRR独立验证及深度分布 | 元素面密度约束有助于分离厚度/密度；本次未核到全部样品统一u | 联合角扫描；总时间— | A/作者稿方法；不是仅靠一条普通XRF谱得到任意层序 |
| XF03 Hönicke等，2024 | μm尺度入射束的可溯源无样品参考μXRF；面向非均匀半导体样品 | 验证元素定量与微区方法；未核到可移植为所有膜厚的nm误差 | 空间扫描与光子统计影响时间；数值— | A；小光斑是横向尺度，不是膜厚分辨率 |
| XF04 Wählisch等，2026 | 九实验室、17样品；金属/氧化物/三金属层组/合金/NMC622电池材料 | 实验室间结果RSD约3–17%；前四类主要报面质量，第五类报质量分数，不是3–17 nm或膜厚U | 要求中心位置10次重复；各仪器驻留/整流程时间— | F有关结果；测量发生于2022，论文2026，不重复计数；厂商也参与但结果匿名 |

- XF01：Kolbe M., Beckhoff B., Krumrey M., Ulm G.，*Thickness determination for Cu and Ni nanolayers: Comparison of completely reference-free fundamental parameter-based X-ray fluorescence analysis and X-ray reflectometry*. Spectrochimica Acta B 60, 505–510 (2005)，[出版摘要](https://www.sciencedirect.com/science/article/abs/pii/S0584854705000777)、[PTB记录](https://publica.ptb.de/resources/show/17790)，DOI 10.1016/j.sab.2005.03.018。
- XF02：Hönicke P.等，*Reference-free GIXRF-XRR as a methodology for independent validation of XRR on ultrathin layer stacks and a depth-dependent characterization*. J. Vac. Sci. Technol. A 37, 041502 (2019)，[作者稿](https://arxiv.org/abs/1903.01196)，DOI 10.1116/1.5094891。
- XF03：Hönicke P.等，*Reference-free x-ray fluorescence analysis with a micrometer-sized incident beam*. Nanotechnology 35, 285702 (2024)，[原摘要](https://pubmed.ncbi.nlm.nih.gov/38579688/)、[作者机构全文入口](https://imec-publications.be/server/api/core/bitstreams/58daadc7-9057-40f2-bfc1-63a9d46afd64/content)，DOI 10.1088/1361-6528/ad3aff。
- XF04：Wählisch A.等，*Interlaboratory comparison of XRF analysis on thin films, including alloys, oxides, multilayers, and a lithium-ion battery material*. JAAS 41, 1869–1882 (2026)，[原文](https://pubs.rsc.org/en/content/articlehtml/2026/ja/d5ja00460h)、[原PDF](https://pubs.rsc.org/en/content/articlepdf/2026/ja/d5ja00460h)，DOI 10.1039/D5JA00460H。DOI中的D5不是出版年份依据。

类内比较：XRF在金属镀层、合金、电池材料方面有元素特异性优势，但密度、氧化和二次荧光会影响把信号换成厚度。XF04显示“工业常用”与“各仪器天然一致”不是一回事。对本项目，XRF更适合补充组成/面质量约束；外部空气腔和两个倾角仍需其他观测。

## 16. XPS/角分辨表面分析：超薄层与化学态

XPS利用膜和基底光电子强度及衰减模型推厚度，也提供化学态；有效衰减长度、出射角、污染层和参考强度比是关键。不应把较小重复性直接当作几何厚度准确度。

| 研究 | 实际对象、用途及方法 | 精度/一致性证据 | 时间与实时性证据 | 阅读及边界 |
|---|---|---|---|---|
| XP01 Seah，2005（VI） | 超薄SiO₂/Si的XPS厚度不确定度分析 | **本次仅核到NPL题录**；未采用其他页面传抄的精度数字 | — | 题录项，非F/A结果项；保留追溯入口，不冒称完成全文核验 |
| XP02 Seah、Spencer，2005（VII） | 1.5–8 nm SiO₂；角度准确性与电子衰减长度标定 | 约1°角误差可导致约1%厚度误差；激光定角约0.1°；作者在该标定条件下论证优于1%的准确度 | 真空/多角度；完整时间— | F作者两页说明＋原摘要；依赖材料/污染和标定，不是所有XPS默认1% |
| XP03 Seah等，2009（IX） | 多国家计量机构1.5–8 nm氧化层绝对厚度互比，多技术确定参考值 | 参考值95%扩展不确定度约0.09–0.27 nm | 比对研究，非单台在线节拍；时间— | A；这是比对参考值预算，不是任何一台XPS重复性的统一数值 |
| XP04 Zhang等，2024 | HfO₂/约2 nm SiO₂/Si；研究参考强度比、碳污染及清洗；以XRR已知厚度取衰减长度 | 薄膜与块体给出的强度比不同；论文建立厚度预算，当前可读摘要未列出数值u | 采/算—；需参考样、清洗和真空分析 | A；已用XRR输入，不能再把与XRR相近当作完全独立验证 |

- XP01：Seah M. P.，*Ultrathin SiO2 on Si. VI. Evaluation of uncertainties in thickness measurement using XPS*. Surface and Interface Analysis 37, 300–309 (2005)，[NPL题录](https://eprintspublications.npl.co.uk/3363/)，DOI 10.1002/sia.2020。该机构页无摘要/全文，明确保留本次证据缺口。
- XP02：Seah M. P., Spencer S. J.，*Ultrathin SiO2 on Si. VII. Angular accuracy in XPS and an accurate attenuation length*. Surface and Interface Analysis 37, 731–736 (2005)，[出版摘要](https://analyticalsciencejournals.onlinelibrary.wiley.com/doi/abs/10.1002/sia.2070)、[作者计量说明](https://resource.npl.co.uk/docs/science_technology/nanotechnology/nanopubs/sio2onsi7_290.pdf)，DOI 10.1002/sia.2070。
- XP03：Seah M. P.等，*Ultra-thin SiO2 on Si IX: absolute measurements of the amount of silicon oxide as a thickness of SiO2 on Si*. Surface and Interface Analysis 41, 430–439 (2009)，[NPL原摘要](https://eprintspublications.npl.co.uk/4360/)，DOI 10.1002/sia.3045。
- XP04：Zhang L., Azuma Y., Kurokawa A., Matsuzaki H.，*Experimental determination of reference intensity ratio essential for accurate thickness measurement of HfO2 ultrathin films by XPS*. Surface and Interface Analysis 56, 337–344 (2024)，[出版摘要](https://analyticalsciencejournals.onlinelibrary.wiley.com/doi/abs/10.1002/sia.7293)，DOI 10.1002/sia.7293。

类内比较：对几nm的氧化/污染层，XPS的表面化学信息有价值，但它不是普适的快速非真空光学替代；同一SiO₂系列工作互相关联，也不能当作多组完全独立的重复验证。相对于本项目，它可补充界面和组成模型，但不测外部腔长/大范围倾角。

## 17. QCM：沉积过程面质量，不是任意成品层析

晶体谐振频率/阻抗变化先联系晶体上的面质量与声学负载。晶体与样品的沉积几何、密度、材料声阻抗、应力及黏弹性会影响换算。

| 研究 | 实际对象、用途及方法 | 精度/一致性证据 | 时间与实时性证据 | 阅读及边界 |
|---|---|---|---|---|
| QC01 Wajid，1997 | 石英上金属/介质/合金膜；评估沉积测厚与Z-match范围 | 研究声阻抗和较大频移下的模型；未核到统一nm误差。“频移超过50%”不是“误差50%” | 原位监测；完整采样/平均/输出周期— | A；晶体上的膜与工件膜厚须通过几何/密度联系 |
| QC02 Wajid，2013 | 晶体连续沉积多材料层；声学传输矩阵扩展Z-match | 单材料近似在层组中会积累误差；摘要未给统一层厚u | 原位/逐次已知材料沉积；具体Hz— | A；不是对未知成品堆栈作逐层独立盲反演 |
| QC03 Stambaugh等，2020 | 金沉积，QCM质量与SI质量标准联系 | 大部分所测范围质量结果在约0.36%内一致，小质量端差异可增至数%；这是质量，不是所有样品厚度精度 | 面向沉积监测；原文未核到可统一引用的厚度输出Hz | F摘要/结果；刚性薄膜条件、密度/面积/几何系数另计 |

- QC01：Wajid A.，*On the accuracy of the quartz-crystal microbalance (QCM) in thin-film depositions*. Sensors and Actuators A 63, 41–46 (1997)，[出版摘要](https://www.sciencedirect.com/science/article/abs/pii/S092442479780427X)，DOI 10.1016/S0924-4247(97)80427-X。
- QC02：Wajid A.，*Note: Accurate determination of thickness of multiple layers of thin film deposited on a piezoelectric quartz crystal*. Rev. Sci. Instrum. 84, 106101 (2013)，[原摘要](https://pubmed.ncbi.nlm.nih.gov/24182174/)，DOI 10.1063/1.4825036。
- QC03：Stambaugh C., Shakeel H., Litorja M., Pomeroy J. M.，*Linking mass measured by the quartz crystal microbalance to the SI*. Metrologia 57, 025002 (2020)，[NIST原记录](https://www.nist.gov/publications/linking-mass-measured-quartz-crystal-microbalance-si)、[作者全文](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=927952)，DOI 10.1088/1681-7575/ab54a5。

类内比较：QCM非常适合工艺过程中沉积速率/累计面质量控制，不需要在每次采样时重新求出任意七参数；但它不能取代成品五ROI几何与埋藏层检测。不能只因常见沉积控制器能实时显示nm，就省略声学、密度与工件位置修正。

## 18. 按被测对象比较：什么条件下谁更合适

下表是前述原始研究的综合判断，不是同一样品、同一误差预算下的实测冠军榜。尤其“层数多”不代表未知数多：固定重复单元、已知材料、逐层沉积历史、辅助单层样品和先验厚度都会显著减少反演自由度。

| 被测对象与目标 | 较有针对性的已有证据 | 方法优势与代价 | 对本项目的比较结论 |
|---|---|---|---|
| 1.5–10 nm单层/界面氧化物 | XP02–04、EM01、SR05；SE/SR比较与跨NMI比对 | SE偏振信息、XPS化学/衰减信息、TEM局部界面各有作用；厚度定义、污染和n,k需要一致 | 不能仅凭无噪声恢复误差小，宣布胜过成熟超薄层计量；应先选同定义的参考样 |
| 数十至数百nm单层介质 | SI02–04、SR01/04/07、CC03–04、WI03 | SR装置可简单、SE可增加偏振约束、干涉增加参考相位；CC混合模型也可纳米测厚 | 本项目最直接对手不止传统双峰共焦，还包括这些模型化方法；优势需落实到联合几何测量 |
| 已知层序的少层介质膜，每层独立厚度 | SI05–06、SR03、SE02–03 | 多观测可提高约束，但n,k/界面相关仍在；辅助样/IR谱/沉积历史不能当作免费信息 | 本项目四层＋L₀＋βx/βy可有联合测量价值；须同等先验、同等光子/时间预算比较 |
| 几十周期光学/EUV反射膜 | SE01、XR01–02、EU02–03 | 周期参数可高精度；XRR可加密度/粗糙度，工作波长测量反映功能 | “40对膜周期约0.01 nm一致”不意味着80个独立层均以0.01 nm恢复；本项目不应作此对照 |
| 晶体超晶格/量子阱 | XD01–03 | 晶格、应变、卫星峰与组分信息强；受晶体质量与模型条件约束 | 与普通非晶介质层分组；可见谱TMM不能替代晶格信息 |
| 横向图形化半导体 | OD01–03、EM02 | OCD非接触且面向图形，STEM/CD-AFM作尺度/形状参考；严格电磁模型与形状先验成本高 | 当前平面五ROI模型不覆盖任意3D图形，不比较不存在的能力 |
| 不透明金属、压电层组 | PU01–04、XF01/04、XR研究 | 超声看声学回波，XRF看元素面质量，XRR看电子密度剖面；不同物性需要标定 | 在吸收屏蔽埋藏层时，增大可见谱采样点未必增加独立信息；先判断可观测性 |
| 透明微米/更厚层、空气隙、玻璃 | CC01–02/05、OC01–03 | 分离界面/成像、在线湿膜、微区扫描已经有实测；厚度误差和折射率仍有关 | 共焦/OCT/低相干产品具有成熟速度优势；纳米膜优势不能外推到这一市场 |
| 药膜、PCB与连续涂布 | CC01、OC01–03、SR02 | 已有真实工艺或原型；湿度、粗糙/散射、基底和运动影响测量 | 本项目当前名义均匀层尚未证明能覆盖这些工况，不把理想光谱残差与其工业误差直接排名 |
| 裸露台阶与沉积过程控制 | AF01–03、QC01–03 | AFM直接读台阶；QCM原位跟踪面质量；不需要求解同一七参数 | 可作为部分独立参考或过程信息，但不能替代成品逐层/腔几何测量 |

### 18.1 可直接用于论文讨论的六组对比

1. **SI04：重复性与准确度不同。** 同一研究对某氧化层给出约0.1 nm级重复性，但与SE结果差约12.3 nm。仪器间差也不是已经确定的真值误差；需核样品/模型/参考定义。
2. **SE02：椭偏不保证任意层组亚nm。** 聚合物层组的IRSE参数区间可达十几到几十nm；增加波段虽有帮助，层间相关依然存在。
3. **CC03–04：不能把共焦限定为微米膜。** 峰位分层受限，不等于反射率模型化测厚也有同一下限；但0.05/0.6 nm是重复性，不是已证明的全部绝对准确度。
4. **XR01与XR04：XRR既有跨实验室精度证据，也有高速特例。** 约0.1 nm的实验室间差与1.4 ms的专用采集来自不同研究和配置，不能合并成一台设备指标。
5. **PU04：亚nm重复性仍可伴随百分级方法间差。** 超声反复读数集中，声速/界面/参考仪器误差仍可能使厚度有偏。
6. **XF04：产业成熟不等于所有结果自然一致。** 九实验室面质量/组成结果仍有3–17% RSD，需要校准与模型检验；面质量RSD不能直接变成层厚nm。

### 18.2 “多层精度”需要重新问的四个问题

- 估计的是总厚度、平均周期、每周期两层的平均厚度，还是每个独立层？
- 材料色散、密度、声速、界面和层序是否已知；有无辅助样、其他仪器或生长过程输入？
- 结果是单点/局部截面/大光斑平均/整片统计，还是与五ROI实际区域相同？
- 实验参考是否独立；拿来定模型的同一参考，不能又当完全独立的验证真值。

## 19. 实时性：逐篇数值与工业节拍分开

| 来源 | 已核时间 | 确切含义 | 不能由此得出的结论 |
|---|---|---|---|
| SI05，2017 | MATLAB/i7约1 s/点 | 已采数据的解算量级；另有相移/反射率采集 | 五ROI完整采集、标定、联合七参数已1 Hz |
| SI06，2018，2026-11-03全文复核 | 补偿器0.5°步进至180°；3D横扫步距20 μm、范围0.5 mm；完整秒数未核到 | 先椭偏图像栈，再PZT相移干涉；两种模式及横向扫描均有采集成本 | “at once”不等于单帧、同步双模式或已达到特定Hz；不能用SI05的1 s/点填补本篇时间 |
| WI03，2025 | 750帧、160 fps，约4.7 s | 一组轴向条纹采集；另有前处理/拟合 | 全部层厚同时盲解并已含所有运算 |
| SR01，2017 | 640×480像素约2.6 s | 所述数据的计算时间 | 光学采集与机械扫描也在2.6 s内 |
| SR02，2023 | 某光源配置积分0.65 s | 光谱曝光/积分 | 卷材运动、识别、拟合和控制闭环都0.65 s |
| SR04，2025 | 处理约0.37 s | 文中光谱处理算法 | 相同时间适用任意层数、任意初值和本项目完整空间模型 |
| SE04，2020 | 24 ms | 单波长632.8 nm原位椭偏读数 | 宽带多角度完整模型也是24 ms |
| SE05，2025 | 单拍约110 s；整片约3.1–3.7 h | 高光谱偏振成像/晶圆扫描 | 10百万条空间谱等于工业实时逐点控制 |
| XR04，2024 | 1.4 ms采曲线；NN约20 ms/条 | 专用同步辐射采集与另列的拟合实例 | 普通台式XRR同时达到这些采集、误差和成本 |
| PU03，2023 | 重复频差500 Hz；部分展示用4096次平均 | 异步采样节拍与平均条件 | 70±0.4 nm层厚已以500 Hz最终输出 |
| SE06，2022，本地全文新增 | 采集48 s＋分析60 s＝108 s | 4.8×4.8 μm、100×100像素成像椭偏的所述一次测量 | 物方48 nm像素意味着48 nm光学分辨率，或全部工业SE都需108 s |
| OC05，2025，本地全文新增 | 振动工作频段约2–20 kHz | 相位串联低相干测表面振动，参考腔扫描有效段内；结论明确不能连续测量 | 连续20 kHz绝对膜厚、整谱或七参数联合输出 |

这些数据来自前面对应原始论文，**不是统一硬件/样品基准**。本项目的全空间前向生成、M0拟合、仿真优化开发耗时，也必须与真实仪器的曝光、搬运和合格结果更新时间分开。用户网页“生成光谱耗时”不能直接用作未来仪器实时性的证明或否定。

面向在线系统，应实测从触发到合格参数输出的延迟、连续运行有效Hz、失败/重测率、测点间运动及校准占用。按短曝光推算的理论上限应另列，不能代替实测。

## 20. 产品与实际工业应用：和论文证据如何对应

本表是产品/应用连接，不计入76项研究；产品页属于原厂规格，不是独立论文认证。没有公开整机报价的行不填估价。

| 技术与产品/机构 | 已有应用与论文对照 | 原厂能力/配置证据 | 主要限制与成本因素 |
|---|---|---|---|
| SR：KLA Filmetrics F20/F40/F50 | 光刻胶、Si介质、显示/光伏薄膜；对照SR01–07的样品与算法 | [F20原厂页](https://www.kla.com/products/instruments/thin-film-reflectometers/filmetrics-f20)列简单配方典型＜1 s及多种生产/研发应用 | 配方/n,k/基底模型和光斑影响；单点、显微、mapping、产线版本价格不可互换 |
| SE：J.A. Woollam M-2000/iSE；半导体SE | ALD/CVD/刻蚀与材料表征；SE03有晶圆制程研究，SE04为原位高速例 | [M-2000](https://www.jawoollam.com/products/m-2000-ellipsometer)：整谱最小0.05 s、典型2–5 s；不是全部厚度/光学常数的最终更新时间 | 多角度/偏振、光斑、自动台、环境舱、软件/模型服务增加配置差异 |
| CSI：Bruker Contour/薄膜分析 | MEMS、面形/粗糙度、透明层模型；WI01–04为研究对照 | [原厂AN583，2024](https://www.bruker.com/en/products-and-solutions/test-and-measurement/3d-optical-profilers/resource-library/an-583-thickness-measurements-of-opaque-and-transparent-films-or-coatings-with-wli/_jcr_content/root/sections/section_copy_copy_co/sectionpar/embedform/after-content/twocolumns_901880076/contentpar-1/calltoaction.download-asset.pdf/primaryButton/AN583%20Rev%20A0_Thickness%20Measurements%20of%20Films%20with%20WLI_2024-BRUKER.pdf)区分厚/薄膜处理及实测表 | 轴向扫描、隔振、显微视场/拼接；厚膜分包络与薄膜模型不是同一处理 |
| CC：Micro-Epsilon confocalDT；Precitec共焦系列 | 显示玻璃/透明涂层；CC01是实际湿药膜过程，CC02/05是多界面研究 | [Micro-Epsilon系列](https://www.micro-epsilon.com/distance-sensors/confocal-sensors/)有高速配置；探头/控制器与最小层厚需成套看 | 标准峰位双界面条件与CC03纳米膜混合法分开；不能拼各型号最佳分辨率与最大Hz |
| 红外干涉：Precitec CHRocodile 2 IT | 半导体/太阳能/塑料厚度检测 | [2 IT原厂](https://www.precitec.com/us/optical-3d-metrology/products/point-sensors/chrocodile-2-it-precise-and-fast-thickness-measurements/)；**不是色散共焦** | 红外透明性、光学厚度范围与探头不同；不能当作所有不透明金属纳米膜测厚 |
| 低相干：Lumetrics OptiGauge II；OCT系统 | 医疗管材、球囊、透明多层；OC01–03覆盖药片与PCB | [原厂页](https://www.lumetrics.com/capabilities-products/non-contact-thickness-measurement-systems/optigauge-ii/)列光学厚度12 μm–16 mm、accuracy ±0.1 μm、50–100 Hz、最多20层等条件规格 | 光学厚度需n换算；层间可辨、透射与反射条件不能省略；不等于20层纳米膜 |
| XRR/HRXRD：Rigaku SmartLab等 | 研发/工艺层厚、密度、界面及晶体周期；XR/XD研究 | [Rigaku XRR原理/应用](https://drupal9.rigaku.com/techniques/x-ray-reflectometry-xrr)；GaAs/AlAs另有[NMIJ 5203-a证书](https://unit.aist.go.jp/nmij/english/refmate/crm/cert/5203a_en.pdf) | X射线源/光学件/角度台、长计数、防护；同步辐射实例不代表台式成本 |
| EUV反射/成像：计量实验室与掩模研发 | EU01–03；EUV掩模工作波长响应及专用薄层 | 见各原论文；不伪填一台通用商业设备参数 | 真空、源与光学件、洁净/污染、设施使用成本；非本项目直接替换品 |
| OCD/谱干涉：KLA SpectraShape；Nova PRISM/VTS | 半导体图形CD/剖面；OD01–03给出不确定度问题，OD04–05是IBM/Nova实际器件研究 | [KLA产品入口](https://www.kla.com/products/chip-manufacturing/metrology)；Nova集成谱干涉及VTS的证据来自OD04/05（2022/2023论文，不冒作2026新产品验收） | 严格电磁模型/训练、标准样与配方维护；VTS有意滤去埋层信息，不能宣传为全部层厚都可独立测；未核通用报价 |
| 皮秒超声：Onto Innovation Echo | RF/BAW与金属/压电膜；PU01–02有工业对象研究 | [Echo原厂](https://ontoinnovation.com/products/echo/)的5 nm–35 μm等是范围，不是误差 | 超快激光/延迟采样、声学参数和平均时间；制程配方标定影响费用 |
| AFM、电子显微 | 台阶/局部表面或截面参考；AF/EM类原始计量研究 | 本表不拿扫描像素、电子束分辨率替代层厚U；具体使用费见下节 | 探针、隔振、真空、FIB制样、熟练人工；扫描速度与有效计量速度不同 |
| XRF：Fischer等；GIXRF计量实验室 | 镀层/金属/合金/电池；XF04有九实验室原始比对 | [Fischer镀层原理与应用](https://www.helmut-fischer.com/applications/technology/coating-thickness-measurement) | 标准片、矩阵/二次荧光、密度、光斑、X射线源；GIXRF设施配置不同 |
| XPS：表面化学/超薄层计量实验室 | 栅氧化/高k；XP02–04 | 原论文表明需衰减长度、强度比和污染控制；不填未核厂商精度 | 真空、能量分析、清洗/参考样、角度标定；溅射深度剖析还会改变样品 |
| QCM：INFICON膜厚/速率控制器 | 蒸发/溅射过程沉积率、累计面质量；QC01–03 | [SQM-160原厂手册](https://www.inficon.com/media/4271/download/SQM-160-Multi-Film-Rate---Thickness-Monitor-Operating-Manual-%28English%29.pdf?inline=true&language=es&v=1)要求密度、tooling、Z-ratio等 | 晶体耗材、安装几何、工件与晶体关系；不是任意成品层析仪 |

“产品确有此类应用”“论文中对真实样品测过”“已经量产资格认证”是三个不同层次。CC01、SE03–04、PU01–02、XF04等加强了真实工艺/工业样品证据，但本次未审计客户产线的良率、长期漂移、停机率和整机验收记录。

## 21. 成本：只使用有口径的公开金额

### 21.1 公开金额，不是市场均价

| 资料 | 金额与性质 | 可用来比较什么、不能比较什么 |
|---|---|---|
| [Glasgow/SENTECH光谱椭偏仪，2024](https://www.publiccontractsscotland.gov.uk/search/show/search_view.aspx?ID=AUG511792) | 成交£191,734，不含VAT | 某整套配置历史成交；不是SE所有型号均价 |
| [NPL高端CSI采购，2023](https://www.find-tender.service.gov.uk/Notice/003927-2023/PDF) | 预计£275,000，不含VAT | 预算、不是成交；不能据此判断CSI普遍比SE贵 |
| [KTH自动mapping SE，2026](https://op.europa.eu/en/web/public-procurement/procurement-details/-/procurement/29d5e503-9304-40b3-93e9-c2562a057021) | 估计€134,000，不含VAT；未核最终成交额 | 另一配置预算；年份/服务/税费/币种不同，不作直接价格排名 |
| [CUNY ASRC，2026-07-01生效](https://asrc.gc.cuny.edu/facilities/nanofabrication/) | 工业用户：Contour $100/h、V-VASE $160/h、AFM $175/h、SEM $200/h、触针$140/h | 同设施使用费，另有入场/人工等；不是购机价，也不是全球商业代测价 |

前三项沿用2026-10-29原综述已核的官方历史记录，保留预算/成交区别；2026-11-01部分官方页面访问受限，不将其包装为新报价。CUNY费用表本轮重新读取确认。此次没有联系厂家、询价、购买全文或换算未经核对的人民币报价。

### 21.2 没有报价时仍可比较成本结构

| 类别 | 主要购置/集成成本 | 主要运行/计量成本 | 公平比较所需信息 |
|---|---|---|---|
| SR、光谱干涉、本项目 | 光源/光谱仪/参考臂、UV材料与镀膜、五路接收、机械稳定 | 波长/ILS/响应校准、参考样、光子通量、算法维护和失败复测 | 同波段/光斑/测点数/准确度/节拍，不能以单台SR对五通道整机 |
| SE/MM、OCD | 偏振/角度、显微/自动台、配方/电磁模型 | 材料库、标准样、多角度采集、模型开发与计算 | 采购配置、层数/图形未知量、换样与人员成本 |
| CSI、CC、OCT | 高NA/色散/干涉光学、扫描台/高速探测、成像或多探头 | 校准、扫描、平均、表面粗糙/散射失败率 | 完整厚度更新时间，不是传感器ADC/读出率 |
| XRR/XRD/XRF/XPS/EUV | 射线源、真空/防护、精密台、特定光束线 | 对准、计数、标准样、真空/源维护、设施排期 | 台式、同步辐射、研究原型和自动产线不能混为同成本 |
| 皮秒超声 | 超快光源、泵探与延迟/异步采样 | 声速/界面配方、平均、标样、激光维护 | 在指定重复性与偏差下的最终每点/每片耗时 |
| AFM/TEM/STEM | 扫描/成像系统、隔振或电子光学/真空 | 探针/FIB、漂移控制、局部取样、熟练人工 | 是否含制样、损伤、抽样代表性及独立校准 |
| QCM | 控制器、探头、晶体及腔体安装 | 晶体耗材、几何系数、密度与声学参数 | 过程监测与成品检测价值不同，不能只比较显示分辨率 |

可比较的每个合格结果成本应覆盖折旧/设施费、运行费、人员、校准维护和失败复测，再除以满足同一验收标准的结果数量。没有这些数据，目前只能比较构成，不能宣称本项目整机低于椭偏/共焦的某个百分比。

## 22. 对本项目方法原理与优势的判断

### 22.1 哪些不是独有优势

非接触、宽带光谱、TMM、纳米级拟合、无轴向深度扫描、神经网络/快速优化，都已经有相应研究。SI类是最直接的先行工作；SE/SR、CC混合和OCT模型扩展也在增加观测/先验以解决层厚耦合。不能把“其他方法只能测微米膜”作为本项目立论基础。

2026-11-03对SI06全文复核进一步确认：同一区域的四层膜厚与基底/界面三维形貌联合表征已有实物实验，不应作为本项目独有功能。其具体做法是两模式顺序测量，以椭偏得到的膜厚消除干涉谱中的膜相位，再求高度；与本项目五ROI同时约束腔长、两轴倾角和四膜厚的目标不同。两者差异应比较独立观测、已知材料/角度、标定成本和完整采集/拟合流程，而非仅比较“同测高度与膜厚”或最小σ；详§25。

2026-11-02本地全文还补充OD04–05：光谱干涉已经用于实际集成器件VTS，对约4.5 μm复杂层组作选择性上层计量。其技术差异是获取谱相位后过滤不关心的埋层贡献，不是将全部层厚一起盲解。本项目不能再以“工业方法没有使用光谱干涉/只有普通强度OCD”建立新颖性。SE06也说明二维成像SE存在，不能笼统说椭偏只会单点测量。

### 22.2 可能成立、但需实验证明的差异

| 比较对象 | 本项目可能有用的特点 | 必须付出的代价/应补证据 |
|---|---|---|
| 只测R(λ)的普通SR | 外部参考面引入可控干涉相位；五ROI同时约束相对间距与两轴倾角 | 参考面/间隙稳定、波长轴及源方向误差会与L/膜厚耦合；须和同材料、同先验SR比较 |
| 主要输出膜厚/n,k的SE | 面向“腔几何＋层厚”同测而不是单纯材料常数表征 | 固定n,k省掉的未知量不能当作比SE更强；与SE相同材料信息条件下比较 |
| 轴向扫描CSI | 有机会用静态光谱多位置采集减少轴向扫描；适合有限位置联合几何 | 五ROI不是全视场形貌；多通道同步、串扰、相干/偏振与拟合延迟要验证 |
| 标准双峰CC/低相干厚度探头 | 薄层不用逐个界面在轴向包络中直接分离，可用复反射模型拟合 | CC/SR混合也有类似能力；本项目需证明联合几何信息和实际可辨识性，而不是宣称独有纳米能力 |
| XRR、XPS、TEM等离线/局部表征 | 常压光学、多点同步及外部参考面几何有工程吸引力 | 不自动得到相同元素/晶格/局部界面信息；准确度和在线可靠性仍待独立参考检验 |

以上是研究价值判断，**不是已经通过的整机性能结论**。项目生成模型的有限源/空间传播与反演M0的近似也需纳入失配预算；低谱残差、无噪声真值恢复或两seed相近不等于实验不确定度。此次未执行或修改仿真来“补齐”这些证据。

### 22.3 建议论文中如何组织对比

先选两条主线：①少层已知材料的膜厚准确度，与SI/SR/SE及混合CC比较；②参考面间距＋两轴倾角＋膜厚联合测量，与SI/CSI及多点距离测量比较。不同被测量不要压缩成单一“精度更高”。

同一批样品应分别有：单层标准、四层非周期层组、周期膜。周期膜应明确只拟合周期/占空比还是每层独立厚度。评价分别报偏差、重复性、U及其条件、触界/多解、采集/计算/运动时间、有效结果率和成本。这里提出的是后续比较设计，**不构成本轮新增计算或设备操作授权**。

## 23. 本次证据边界、缺项及维护

- 主体表现为16类76个唯一研究ID、各有一条参考题录；新增10项中，表面高度、腔长、振动、场模型均标明不是膜厚资格；另有2项CA标定支撑文献和1项BG方法背景，不混入主体计数。完整14文件审查、原始SHA和证据页码见[本地审查记录](Local_Ref_Papers_Review_20261102.md)。XP01仍只核题录，本轮目录没有该全文，不能升级F。
- 同团队系列、会议/学位论文、混合方法、仿真预印本、辅助样/预先固定参数都已经标出。没有把同篇论文在不同类别重复计数；正文中的交叉比较不另增条目。
- F仅表示读到有关正文/表格，A表示只取得摘要/原表或机构说明；出版社403/验证码/超时不伪装成“全文核完”。XP01未核的数值没有采用。其他“—”项优先待取得全文后补齐。
- 本次检索覆盖`white-light/spectrally resolved interferometry thin film`、`reflectometry/ellipsometry multilayer uncertainty`、`chromatic confocal thin film reflectance`、`OCT coating thickness validation`、`XRR round robin neural network`、`superlattice HRXRD period uncertainty`、`EUV phase reflectometry`、`scatterometry uncertainty`、`picosecond ultrasonics thickness`、`AFM/TEM traceable metrology`、`GIXRF/XPS/QCM thin film uncertainty`等，优先出版社、作者机构与国家计量机构。未作数据库全量检出/排重统计，不声称穷尽所有技术分支。
- 光学SR、干涉、共焦、OCT与X射线/表面/声学方法是此轮主要范围。中子、THz、拉曼/红外成分法、SIMS及电学测厚并未另建逐篇技术类，不把零散提及当作已经完成这几类综述。若论文最终主张覆盖所有薄膜表征，应另行扩展其证据，而非称本表已穷尽。
- 产品规格、计量证书、官方采购和设施费不计入原始研究数量；当前未获得各方法可比配置的完整报价，因此保留成本缺项，不伪造“每nm多少钱”或投资回报。
- 本页维护属于文献证据、文档静态与读取工具执行检查；不复现实验代码、不连接云机/GPU、不验证网页。按当前AGENTS的L1/L2/L3三层口径，仅有文档/读取检查，不新增项目L2数值或L3科学有效性证据；历史论文/报告旧等级保留原定义，不跨版本换算。

## 24. 2026-11-02本地全文补充与重新审视

逐篇文件、SHA256、页码和纳入理由见[14份本地PDF审查记录](Local_Ref_Papers_Review_20261102.md)。原PDF未搬移、改名、修改或删除；原始文件虽由用户放在wiki附件目录，本轮不擅自迁移。正文所写“PDF页”从文件首页计数，封面会使其与印刷页不同。

### 24.1 已收录SI05：补齐重复性，而非再算一篇

[Ghim 2017本地全文](<ref_papers/Ghim 等 - 2017 - Simultaneous measurements of top surface and its underlying film surfaces in multilayer film structu.pdf>)的PDF p.8/Table 2与p.9明确给出至少10次重复，六个层/位置组合σ依次为0.25、1.55、0.75、2.52、2.06、0.27 nm。与SE的对应结果仍有约1.1–18.0 nm差。原表“<约18 nm”并非统一准确度；这里改写为约18 nm上限的比较。触针轮廓是在各制程阶段、下一层沉积前测量，且轮廓最小值调近零，因此不是同时对最终所有埋层作直接绝对真值测量。约1 s/点属于计算；三维形貌还要横向100 μm步距逐线扫，五帧相移也不应省略。

### 24.2 SR08：与本项目入射场/仪器误差最直接的补充

[Rastgou 2025本地全文](<ref_papers/Rastgou 等 - 2025 - Optimizing measurement accuracy in microscope-based reflectometry for thin film optical properties.pdf>)与现有SR05（2026、另一DOI）不是重复。该文对实际光锥采用15个等径向带按面积加权，4 nm光谱带宽作Richardson–Lucy校正，再拟合光斑内高斯厚度分布。注意：这是其反射率数据校正流程，不等于本项目应自动改变已有ILS、归一化次序或积分方法。

- 物镜名义NA=0.39，但5.7 mm孔径与10 mm焦长限定实际半锥约15.9°。**标称物镜NA与实际被照明瞳/光锥不同**，更不能把该角度或误差直接套到本项目低NA准直光。
- Table 1的约2000 nm样品：平均厚度2014.1 nm、合成标准不确定度5.7 nm；其中重复性分量仅0.1 nm，波长分量2.2 nm、角锥2.1 nm、光束不均匀1.0 nm、样品对准0.8 nm。模型敏感性及两个界面分量也进入预算。它是“重复性很小而总预算大得多”的完整实测例。
- 约10 nm样品测11.3 nm、u_c=1.9 nm；约25 nm测26.1 nm、u_c=1.4 nm。不是“能测10 nm就有0.01 nm准确度”。
- Table 2对照gonio：2014.1/2008.6 nm，两者标准u分别5.7/4.0 nm；约10 nm样品则11.3/12.3 nm，u为1.9/1.6 nm。参考是有限不确定度工作标准，不是真值。
- 文中带宽校正与厚度分布宽δ相关的论断，针对该单层SiO₂、装置和模型；不是已证明对本项目四层、楔角及源模式始终不影响平均厚度。
- 可借鉴“把输入/仪器不确定性传给最终参数”的比较口径，但本轮没有据此重跑任何模型、改变门槛或给本项目生成新误差数字。

### 24.3 两篇波长标定支撑研究：另列，不当作膜厚性能研究

| 支撑ID | 原始研究与本地证据 | 实测/分析指标及适用条件 | 对本项目的关系与限制 |
|---|---|---|---|
| CA01 | Liu、Hennelly，2022；[PDF pp.5–14，尤其p.13](<ref_papers/Liu和Hennelly - 2022 - Improved Wavelength Calibration by Modeling the Spectrometer.pdf>) | 光谱仪物理模型＋线性回归/搜索；LHO评价反射配置MAE约0.01839/0.00887/0.0064 nm，透射配置约0.03562 nm；LOO与训练线ALL残差分开 | 是波长轴误差，不是膜厚nm。未给可统一引用的整套校准墙钟时间；未对本项目仪器执行 |
| CA02 | Martinsen等，2010；[PDF pp.1、3–5](<ref_papers/Martinsen 等 - 2010 - Temporal Sensitivity of the Wavelength Calibration of a Photodiode Array Spectrometer.pdf>) | 两台Zeiss MMS-1、约每周校准一年；约150天内稳定优于0.03 nm，全年约0.1 nm；所用仪器约12 nm带宽、3.3 nm采样 | 证明带宽、采样、波长标定及时间稳定性不同。不是本项目200–600 nm或高分辨仪器已同样稳定；果实/温度PLS偏差率不移植为膜厚偏差 |

- CA01：Liu D., Hennelly B. M.，*Improved Wavelength Calibration by Modeling the Spectrometer*. Applied Spectroscopy 76, 1283–1299 (2022)，[DOI 10.1177/00037028221111796](https://doi.org/10.1177/00037028221111796)。评估集分别留一/留半，优于只看拟合所用谱线的训练残差。摘要/结论“12–121倍”等概括与p.13中不同配置/不同分母的比值不能无条件混用；本页采用逐配置MAE，不选最大倍率宣传。
- CA02：Martinsen P., McGlone V. A., Jordan R. B., Gaastra P.，*Temporal Sensitivity of the Wavelength Calibration of a Photodiode Array Spectrometer*. Applied Spectroscopy 64, 1325–1329 (2010)，[DOI 10.1366/000370210793561727](https://doi.org/10.1366/000370210793561727)。约200天校准器电源接头故障影响后期数据；不要把“未见时间漂移”理解为所有仪器/温度下不需复校。

### 24.4 SI08的内部冲突：不能把摘要数字直接变成资格

[Zhang 2022本地全文](<ref_papers/Zhang 等 - 2022 - Fundamental and high-order cross-correlation combined demodulation method for absolute cavity length.pdf>)PDF p.10的可见正文称60次采集，但Fig.12横轴到100；正文列最大/最小161.93452/161.93424 μm，两值范围仅0.28 nm，却又称标准差对应约1.8 nm；图注中心值161.9325 μm也与正文平均161.93437 μm不一致。已渲染检查，该冲突不是仅由文本提取造成。没有原始60/100次数组或作者勘误，不能决定哪个数字正确，故不自行重算/更正σ。

该文16个腔与宽谱SLD算法结果最大差2.477 nm，属于两种光源/算法间对比，不是SI可溯源几何真值；其20 dB仿真“>90 μm时误差<3 nm”也不覆盖全部实验条件。算法构造高阶谱是数据变换，没有新增独立实测信息，不等于把46 nm光源变成真实8倍带宽光源，更不证明本项目七参数模型已经消除多解。

### 24.5 工业VTS与相位振动：应调整比较的对象

- OD04/05是IBM/Nova相同研究系列的会议与期刊版本，不能算独立双团队复现。它们在复杂实际器件上**选择性**测上部沟槽/ILD/M1，展示与CDSEM/SEM/TEM对照；不证明无需先验就能独立测出下面每层。论文已明确Nova PRISM集成光谱干涉，相关工业应用证据应补入，而不是仅引用厂商目录。
- OC05的<1 nm是相位噪声等效分辨能力；5 kHz振动振幅与激光校准差<3 nm是另一指标。PDF p.16明确不能连续测量；“20 kHz带宽”不能写成完整、连续五ROI七参数反演20 kHz。
- CC06–07说明“共焦＋谱相位”早已有单shot高度原型，CC09是其算法进展；这些不是CC03–04“共焦＋反射率拟合纳米膜”的同一测量任务，不能借一个方案的最好数字给另一个方案。

### 24.6 BG01：保留方法启发，不进入膜厚精度/工业对比

Marois M., Jacques S. L., Paulsen K. D.，*Optimal wavelength selection for optical spectroscopy of hemoglobin and water within a simulated light-scattering tissue*. J. Biomed. Opt. 23, 071202 (2018)，[DOI 10.1117/1.JBO.23.7.071202](https://doi.org/10.1117/1.JBO.23.7.071202)，[本地PDF pp.2–6](<ref_papers/Marois 等 - 2018 - Optimal wavelength selection for optical spectroscopy of hemoglobin and water within a simulated lig.pdf>)。对象是散射组织中血红蛋白/水等组分的仿真浓度恢复，依据吸收基矩阵奇异值选波长，不是薄膜TMM或已实验验证的膜厚性能。可作为独立信息/条件数设计的背景，但要用于本项目，需在实际TMM、噪声和ILS下另证；本轮不选择新波段、不执行验证，也不把其生物样品误差转写为nm。


## 25. 2026-11-03：SI06（Yun、Joo 2018）本地全文复核

本节依据用户提供的原PDF，不以产品宣传或二手摘要补齐实验指标。保留SI06编号，主体仍为16类76项。PDF从首页起共16页，对应印刷页34396–34411；来源路径见SI06题录，原始字节SHA256为`92d4d6040a90f80b511a992d7bf60a86e4f65da16654b31293413cca53d5cea0`。这是文件身份记录，不是论文实验真实性或本项目数值资格认证。

### 25.1 实际结构与解算顺序（PDF pp.3–7，Figs.1–2、Eq.1及§2.4）

- 共用宽带光源、样品臂和成像光谱仪，通过参考臂快门切换椭偏／干涉两种模式。样品斜入射，并在样品上反射两次；不能直接套用普通单次反射椭偏模型。初始70°几何设置，标定后入射角71.2°（PDF pp.8、10）。
- **先定膜厚：**遮住参考光，旋转补偿器采集“波长×偏振调制×线位置”的图像栈；以多层膜反射系数、Jones矩阵及已标定元件参数生成理论强度图，用MATLAB Levenberg–Marquardt非线性最小二乘拟合各点层厚。不是直接把标准Ψ、Δ作为唯一拟合输入，也未证明在未知n、k及任意层序下无先验唯一解。
- **再求高度：**参考光参与干涉，PZT多帧相移提取谱相位；§2.3给出逐波长交替最小二乘恢复实际相移的方法。把前一步膜厚传入薄膜理论，去除对应膜相位，再用一维优化求表面高度（Eq.9），并作斜入射几何校正。§3.2另用“A-bucket”描述实验相位提取，本轮不把这一表述扩展为已取得完整可复现的软件实现。
- 得到的是线剖面，三维图还需横向移动样品。论文的“at once”指组合系统完成同一区域结构表征，**不是两模式同一瞬间采集、单帧获取或从一组无偏振强度谱盲解全部几何与膜厚**。

### 25.2 实验数据与误差口径（PDF pp.8、10–12，Table 1）

可用实验谱段为450–700 nm；光源标称400–700 nm，但实际受谱功率和CCD饱和限制，不能当成全标称波段均已验证。

- **单层标准：**KRISS提供14.3和55.8 nm SiO₂/Si参考样，测得15.1和55.0 nm，分别差+0.8和−0.8 nm。论文给出0.8 nm重复性，定义为15次连续厚度图的标准差均值；它不是完整扩展不确定度，也不覆盖所有样品。
- **四层样品：**由Si基底向表面为SiN／SiO₂／SiON／SiO₂，横向有两区域。商业椭偏仪alpha-SE的参考值在各层沉积制程中取得，不是对最终所有埋层提供独立无误差真值。Table 1逐项如下；差值为本次对印刷表数字作`Measured − Provided`核算，不是重做实验。

| 自基底起的层 | 区域①参考／测量（nm） | 区域①差（nm） | 区域②参考／测量（nm） | 区域②差（nm） |
|---|---|---:|---|---:|
| SiN | 60／61 | +1 | 76／81 | +5 |
| SiO₂（下层） | 89／91 | +2 | 150／150 | 0 |
| SiON | 123／119 | −4 | 78／70 | −8 |
| SiO₂（上层） | 62／69 | +7 | 123／119 | −4 |

正文称偏差“less than 8 nm”，但Table 1整数值中SiON区域②恰为8 nm；因此本页采用“按表最大差8 nm”，保留正文与表格的舍入/措辞差异，不推定未公开小数。论文所列四层重复性（线剖面标准差的均值）为0.63、0.45、0.88、0.45 nm，均小于1 nm；不据此宣布四层绝对误差小于1 nm，也不把未说明的重复次数补写成单层CRM的15次。

- **高度验证：**名义5和10 μm量块台阶测得5.14和9.69 μm；论文称落在厂家±0.45 μm不确定度范围内，未给可用于本项目的完整U预算。四层样品基底设计台阶50 nm、测49 nm，只是与设计值差1 nm，不是以独立认证50 nm标准证明1 nm高度准确度。论文摘要及讨论中的干涉“数nm”是其精密度/噪声量级，不替代这些参考条件。

### 25.3 速度、成本与适用限制（PDF pp.10–15）

- 补偿器以0.5°间隔转至180°采图，干涉另需PZT相移；三维扫描以20 μm步距走0.5 mm。全文未核到曝光、整组采集、LM拟合和完整3D更新的可直接引用秒数，不推算实时Hz，也不移用SI05的计算时间。
- 这是研究样机及标准／四层试样实验；论文讨论柔性器件等潜在应用，但不构成已经量产在线使用的客户资格。未给购机价、完整BOM或单位测量成本；旋转补偿器、参考臂/PZT、成像光谱仪、横向台及标定增加的成本只作结构性分析，不能量化为比本项目贵多少。
- 作者明确讨论斜物面离焦/球差、准确入射角、光源谱稳定性、环境和台误差。BS的反射/透射Jones响应需要实验标定；镜面Jones信息部分取自前作与产品规格，作者承认这些条件可能使组合系统不确定度劣于常规椭偏。
- 双次反射时，准直不完善会让两次照射区域不能完全重合；大面积还要考虑元件空间均匀性。这与本项目需核查的有限源、NA/中心角、空间映射和接收一致性有关，但论文未给可直接套用的NA阈值或本项目参数偏差。
- 作者实际未测超过四层；不能把“理论不限定最大层数”写成任意层数已验证。图10(c)省略了波动较大的结构边缘，不能据此认定边缘测量同样稳定。引言对约100 nm以下反射率/干涉的局限是该文背景判断，不能泛化成所有现代SR或本项目的普适硬下限。

### 25.4 对本项目比较的影响与本轮核验边界

SI06应作为“少层膜厚＋几何形貌”主对照，而不只是普通椭偏的旁注。它通过独立偏振观测先定厚度，再以参考臂谱相位求高度；本项目拟以五ROI约束腔长、两轴倾角与四膜厚，若有优势，应在相同材料先验、光子/采集预算、真实参考和误差定义下证明。不能把本项目无噪声恢复残差与其0.45–0.88 nm实测重复性直接排名。

本次用现有本地Python `pypdf.PdfReader`读取全部16页，使用PyMuPDF渲染并查看PDF pp.3、12、14，核对光路、Table 1与讨论。`Get-FileHash -Algorithm SHA256 -LiteralPath <用户PDF路径>`核对原文件身份；原PDF不搬移、不改名、不修改。读取时本地`pdftotext.exe`不可用、默认Python缺`pdfplumber`，改用已安装的pypdf；控制台GBK编码问题以UTF-8输出解决，未安装或修改全局依赖。只写相关wiki Markdown，不新增科研代码、不复现实验、不连接云机或启动计算；文献F级阅读不等于项目L2/L3验证。

交付静态检查：仅统计§2–17研究主体，76表行／76唯一ID／76对应题录，16类，SI06恰1行；新增时间表交叉引用不另计论文。全文各Markdown表列数一致，未发现Unicode替换字符，本地PDF链接目标存在，原PDF SHA前后不变。初次统计包含了§19时间表交叉引用，造成88行／76唯一ID的计数断言失败；限定研究主体后通过，未为凑计数删除任何条目。以上仅为文档和来源完整性检查。

维护入口：[本任务状态](../01_Projects/Thin_Film_Metrology_Review_TASK_STATE.md)、[来源索引](../sources.md)、[研究日志](../log.md)。原技术概览保留；此页为用户要求的逐篇扩展，不替换原始资料或历史仿真结论。
