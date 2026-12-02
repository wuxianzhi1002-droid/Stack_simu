# 均匀输入光谱仿真独立审查

任务TASK_OPTILAND_UNIFORM_SPECTRUM_20261106_01。当前人工授权：source01a1a780-3304-7523-92d7-697e2a9909bb，turn01a1b142-db48-7900-99c8-9bafe05469a8/userMessage01a1b142-dba5-7181-bce3-d0f7efb47782。执行threadlocal/01a1a760-57c7-7fd3-9af7-a5c64904f62b；执行turn01a1b145-2ae0-76b1-877d-4bdb02d9a3bc。

## 当前结论

实际新渲染科学CCD与盲提取光谱通过本阶段预先限定的L2数值门槛。最终配置、图像、复现说明及清单已完成，独立归档核验通过。执行turn01a1b145-2ae0-76b1-877d-4bdb02d9a3bc已completed，实时thread状态idle。

均匀定义为200–600nm内每nm光功率相同：S0=1.2018309886183792e−12W/nm，每个0.01nm区间输入1.2018309886183793e−14W，输入总功率480.732395447pW，与旧人工谱线任务总功率一致。本轮**零附加谱线、零正弦斜坡**。冻结原生Optiland光学核、固定波长解/掩模/像元面积转移、eta、QE、曝光等参数；以新的波长中点积分重新沉积科学CCD，不重追不变光学面、不缩放旧flat代替渲染。

## 细网格主结果

| 独立复算项目 | 最终step0025结果 |
|---|---:|
| 科学前向积分最大步长 | 0.0025nm |
| 实际科学波长积分单元 | 160046 |
| 独立平场积分步长 | 0.005nm，旧冻结标准源 |
| 有效输出区间 | 40000/40000，0.01nm |
| 内部统计范围及区间数 | 200.1–599.9nm，39980 |
| 内部谱功率密度相对起伏RMS | 0.573704% |
| 内部最大绝对相对偏差 | 4.993558% |
| 最差级次内部RMS | 66级，1.258142% |
| 最差级次接缝窗口最大偏差 | 387.803810nm附近，3.827659% |
| 恢复等效输入总功率 | 480.743067260pW |
| 总功率相对误差 | +0.002219907% |
| 原始探测光功率 | 120.183098862pW |
| 原始photoelectrons总量 | 19360503.3318080 |

门槛：内部RMS<2%、最大偏差<5%、总功率误差<1%。最大偏差接近5%边界，必须保留真实残差尖点，不以平滑或重归一化隐藏；本轮结果支持“基本平坦”，不支持“已达到完美平坦/完全收敛”。

## 两档采样的正确解释

0.005nm科学帧与冻结flat使用相同离散波长、相同光学核，仅幅度不同，因此其谱密度RMS约4.49e−15relative，是代数一致性控制，不是独立全物理精度证明。不能把此结果作为本轮主结果。

主结果0.0025nm科学帧已独立运行，像元功率图相对scaled-old-flat的L1差为0.921788%，恢复谱相对粗档L1差0.400443%，二者探测总功率变化6.66e−15relative。说明总量守恒但局部像元分配/平场比值仍存在离散积分敏感性。相较旧21线任务本轮采用不同科学/平场网格，因此两轮连续谱RMS不能直接解释为光学性能变化。未做第三档或狭缝/瞳面求积加密，不宣称完整像元/核收敛；残差不应解释为真实输入窄线。

## 独立审查证据

- 解析预算INDEPENDENT_BUDGET_v1.md实际运行：输入功率480.732395447pW，合成eta积分平均0.25，探测120.183098862pW，预期photoelectrons19360503.3318081。细网格原始数组电子数相对基准误差−1.11e−15，像元光功率与能量预算一致；ADU增益/偏置/暗电流关系通过。
- 原始数组有限/非负、2048²、line_count0、sourceS0、两档实际步长和88级路由逐项核对。逐λ隐含光子能量覆盖约200.00125–599.99875nm，排除统一参考光子能量错误。
- 从实际CCD和冻结flat/转移表重新调用旧extract_spectrum_v7即可精确复算最终CSV，不读取S0或输入真值。文件访问钩子禁止truth/input/renderer/raw-anchor文件访问，核心未触发；0/0.5/2倍输入严格线性。
- 每个CCD像元唯一归属；本轮非零科学电子无掩模遗漏，全球重分配电子账相对残差−1.92e−16。保留全球200–600nm边界under/overflow，不以级次裁断丢弃LSF尾部。
- 理论单箱噪声方差独立重算最大残差6.15e−16；忽略箱间协方差/系统误差，无随机噪声帧。上述起伏是确定性数值采样差异，非实际相机噪声测量。
- 旧manifest SHA保持39f30d2993720403be935d1ebf3ab687d9df4bd86be45265e32d9c896a709df6；旧模型代码与结果保留。本轮未修改work/02_analysis_code，无分析代码索引变更。

全部实际审查代码及输出见INDEPENDENT_UNIFORM_REVIEW_v2.md。v1审查脚本自己的最终源码hash读取被仍启用的访问钩子阻挡，未被计为通过；v2预先hash，保存失败记录，不涉及执行端模型修复。

## 物理含义与边界

输入等光功率密度不等于原始CCD各像元等亮。合成eta、光子能量hc/λ、色散和光斑像元覆盖使原始电子数随波长变化；例如理想0.01nm区间在200/600nm预期约290.4/871.2电子。响应校正后的W/nm应接近S0，而W/bin为W/nm乘0.01。

本轮为原生几何光线核加新光谱积分/CCD模型的无噪声数值验证；使用理想单路FSR、合成η/QE及模型定标。无真实多级效率/串扰/杂散光、波动衍射PSF或实测辐射校准。均匀无特征源不能测定光谱分辨率，本轮不改变先前0.04nm全带目标未通过的结论。

## 当前权威文件

目录work/01_simulation_models/optiland_uniform_spectrum_20261106_v1/：render_uniform_ccd.py、extract_uniform_spectrum.py、science_ccd_uniform_step0025.npz、recovered_uniform_step0025.csv。细网格CSV SHA a0a75c75692f16da2c07f011c2291d4dc9d9d79cc7cbbeef5e1c1b95d3f681dd；科学帧SHA e68bfc1929104739bec6931913f03ccda87acd57362d24649663c5c0a6b908d1。

## 最终图像和归档

已实际查看四张最终PNG：science_ccd_uniform_step0025.png、uniform_recovered_fullband.png、uniform_raw_electrons_and_flat.png、uniform_fsr_joins.png。全带图围绕S0放大纵轴以显示真实约±5%起伏，不是出现原人工窄线的数量级大峰；相对残差未经平滑。CCD线性/对数均标W/pixel，恢复谱标W/nm，原始光电子按0.01nm箱标注；原始响应随λ变化而校正后接近水平。FSR图包含三个代表边界和全87边界中最差者。

最终代码/配置/复现已保存：render_uniform_ccd.py、extract_uniform_spectrum.py、validate_uniform_results.py、make_uniform_figures.py、finalize_uniform_manifest.py、final_config.json、REPRODUCE.md。实际运行日志与两档原始CCD/能量预算/CSV/残差/分级和全部边界指标均列入final_manifest.json。未重复运行不变原生光学，没有GPU/远程任务。

归档独立审查INDEPENDENT_ARCHIVE_REVIEW_v1.md实际执行：347条清单引用、233个唯一路径hash/大小匹配，包含88原生光线缓存和5个冻结相机关键文件；两档均匀输入CSV共40000行的S0、每箱功率、line_count0全部检查。主帧/主CSV/渲染代码/盲提取驱动hash与数值审查时一致。新最终manifest SHA256为`72b762bc536fc54d8d87ffd8ba03682ef3098528091e6e1b2e64d489f64f35dd`；旧manifest及其实际引用文件亦核实未变。主CSV SHA256为`a0a75c75692f16da2c07f011c2291d4dc9d9d79cc7cbbeef5e1c1b95d3f681dd`。

复现说明曾把约8.98e−13的无量纲相对能量残差误标为W，已修正为绝对约4.31e−22W、相对约8.96e−13；像元求和与预算累计的约8.98/8.96e−13差异来自浮点累加顺序，无需重跑科学数据。文件修改后已重新生成最终清单，当前hash与独立归档审查时相同。

环境实时检查Python3.12.4、Optiland发行0.6.2/模块原生缓存来源0.6.1、NumPy1.26.4、SciPy1.13.1、Matplotlib3.8.4。均匀帧渲染复用已存native核；本轮不声称每个波长重新原生追迹或波动模型验证。目标wiki/01_Projects/Optiland_Uniform_Spectrum_Model_20261106/TASK_STATE.md已记录完成。所有本轮要求完成后停止，不自动开展第三档计算、实测标定或分辨率优化。
