---
type: experiment
status: reviewed
created: 2026-09-30
updated: 2026-09-30
sources:
  - ../CURRENT_SIMULATION_TASK.md
  - VirtualLab_Manual_Model_Requirements_20260928.md
  - FreeSpace_CAD_v008_1mm_Bundle_Source_Names_20260922.md
  - ../../work/01_simulation_models/04_Mechanical_CAD/free_space_v008/beam_envelope_1mm/outputs/20260922T155327Z_5c8d73/
tags:
  - open-source
  - physical-optics
  - finite-beam
  - multilayer
  - reference-flat
  - research-only
---

# 自由空间 RF—100 μm 腔—多层膜系统：开源工具、模块配套与跨尺度仿真调研

本页保留首轮调研，第 14–18 节为 2026-09-30 补充：具体包的配套关系、整机模块清单、跨尺度物理接口、2023–2026 年相关研究及更新后的取舍。仍然只做调研，未安装或运行候选模型。

## 0. 结论与本轮边界

**可以转向不依赖商用光学软件的工作流，但没有查到一套已公开验证、可直接加载、同时满足本项目所有要求的整机模型。最合理的路线是保留现有 TMM/ILS/反演，增加几何设计与有限场传播两层，而不是换一个薄膜反射率计算器。**

建议下一轮优先验证：

1. **主线 A：Optiland + 现有复振幅 TMM + prysm/NumPy-CuPy 场传播适配层 + 现有 ILS。** Optiland 负责 OAP、孔径、窗口、RF 及谱仪几何；新增的项目专用往返算子负责相干腔。prysm 不是开箱即用的腔求解器，其相位约定必须修正/封装后使用。
2. **独立物理对照 B：Optiland 或 RayOptics + HCIPy + 同一薄膜接口。** 用另一传播实现核对相位、偏振与孔径效应；不同时长期维护两套整机前端。
3. **最相近现成算例：dtmm 的有限光束多次反射模型。** 值得先做局部、窄带可行性验证；不因其名称和功能相近就直接替换主线，原因是维护较旧、默认会忽略反射/干涉、迭代与非均匀结构精度需核查。

PyPO 适合 OAP 反射传播的专项对照；Raypier 的 Michelson 示例适合研究分支合束；Finesse/OSCAR 是腔建模的重要参考，但都不是本项目最省改造的整机主平台。

**补充结论：将 Chromatix 纳入重点波动层候选 D。** 它的 2026 年论文、SAS/偏移传播例子和 JAX 架构值得认真验证，但双向腔、真实 OAP 几何、薄膜复系数和 ILS 仍需配套；不能直接替换整机。新增 xrt、WOFRY/OASYS、SAS、TMMax、TORCWA/FMMAX 的分工与风险，见第 14 节。主线 A 暂不因新论文而换栈，D 通过相位和部署验收后才考虑替换波动层。

**本轮完成的是文档、源码和发布信息调研，不是运行认证。** 没有安装候选包，没有运行候选光学模型，没有修改 `work/`，没有重新启动 VirtualLab，也没有产生新的高度精度仿真结果。以下“可行、优先、风险、工作量”均为证据支持下的工程判断，不代表本机已经跑通。

### 证据标记

- **[项目]**：当前仓库已有需求或历史结论；并非本轮重新验证。
- **[外部]**：官方文档、官方仓库、源代码、作者论文或发布页面。
- **[推断]**：将外部能力映射到本项目的物理/工程分析。
- **[建议]**：后续路线与验收标准；本轮尚未执行。

检索日期：2026-09-30。开发分支与发布版严格区分；本报告不把某个 `latest` 文档中的新接口默认视为 PyPI 发布版已有功能。

## 1. 对照的究竟是哪一套系统

### 1.1 冻结需求

以 [当前状态基线](../CURRENT_SIMULATION_TASK.md) 和 [2026-09-28 建模需求](VirtualLab_Manual_Model_Requirements_20260928.md) 为准。后者的物理要求继续有效，只有“用 VirtualLab GUI 实现”被本次开源目标替代。

| 项目 | 本次采用口径 | 对选型的约束 |
|---|---|---|
| 测量对象 | RF 下表面到 HSQ 顶面的局部绝对间距 | 不是某个最强反射峰到仪器的距离 |
| 波段 | 200–600 nm，真空波长 | 材料、镀膜、源和探测器数据必须覆盖，软件能输入不等于数据可信 |
| 核心层序 | RF 下界面 ↔ 近真空 Gap ↔ HSQ/PSS/SOC/TiO2/Cu | Cu 为光学半无限终止，支持后续可修改 |
| 结构范围 | Gap 95–105 μm；四膜分别 20–40、1–20、30–50、30–50 nm | 样品只有 bounds，没有绝对标准厚度 |
| 名义腔内入射角 | 0.1°；正式反演仍固定 measured angle | 不恢复 Angle 自由拟合，不改成 MAP 先验 |
| 三种角 | 入射 θ；两腔面相对楔角 β；RF 自身楔角 γ | 必须作为不同物理参数 |
| 照明 | EQ-99X 有限、非完全相干源；1 mm 照明孔径 | 不是把每段光束强制画为 1 mm，也不是单一相干激光，宽带近准直光束 |
| ROI | 样品约 200 μm；像面圆孔 50 μm；倍率约 0.25 | 需要返回场与空间接受，不能只算总反射率 |
| 前后级 | M1/M2/M3 EFL 203.2/203.2/50.8 mm | OAP 应为真实离轴反射几何 |
| RF | 直径 25.4 mm、中心厚 6.1 mm、自身楔角 0.5° | 上下表面与 ghost 不可无条件合并 |
| 系统范围 | 300 mm 硅片包络，固定单点 | 不做全片扫描、不新增夹持/装配误差设计 |
| 光谱数值 | 内网格 0.002 nm；输出 0.02 nm；基线 ILS FWHM 0.02 nm | 三者不同；不可把扫描步长当仪器分辨率 |
| 已有 CAD | v008 参数、光学接口、STEP | 延用坐标与参数，不把 STEP 外形当光学处方 |

**[项目] 已有名义 n/k 是计算模型，不是实测样品数据库。** 历史反演还使用过约 `n=5.8284` 的理想参考半空间；这与裸熔石英 RF 不同。任何跨软件比较必须先匹配参考界面，不能将差异归咎于传播包。

**[项目] 当前谱仪内部为功能代理。** 其棱镜/中阶梯光栅/镜面/CCD 布局不能声称是厂家处方，也尚未完成 200–600 nm 全覆盖、真实效率和 ILS 验证。新工具不能补出未知的真实尺寸或色散。

### 1.2 本次不重新开启的方向

不恢复 FFT/MUSIC/峰位高度估计；不建议增大 nominal angle；不继续堆叠 wavelength polynomial nuisance；不把 synthetic residual pool 当真实概率先验。新工作是补全 forward 的空间、角度、相干性与探测链。

本文提到的 **FFT 传播** 是利用傅里叶变换求解复场衍射，不是此前效果不好的“反射谱 FFT 峰值直接估高”。二者用途不同。

## 2. 软件必须解决的四层问题

| 层级 | 需要计算 | 合适工具类型 | 不能替代的东西 |
|---|---|---|---|
| G：几何设计 | 真实曲面交点、方向、OPL、孔径、像差、谱线到 CCD 的位置 | Optiland / RayOptics / Raypier | 普通光线强度不能自动产生相干腔谱 |
| T：纳米薄膜 | 各波长/角度/偏振的复反射与透射、吸收 | 现有 TMM / 独立 TMM / dtmm | 一维平面层不能自动给出有限束与楔形走离 |
| W：波传播与腔 | 有限孔衍射、倾斜、往返、叠场、模式混合、ROI | 场网格或 Gaussian beamlets，加腔网络 | 单程衍射工具不是现成多端口干涉求解器 |
| D：探测与反演 | 模式/波长积分、ILS、像素、QE、计数与拟合 | 保留现有框架 | 更低谱残差不等于更准的高度 |

**[推断] 应用规模决定采用混合模型：厘米级元件用曲面/光路描述，毫米级光场用横向采样，纳米膜用解析层矩阵。不要用同一纳米体网格填满整机。**

## 3. 候选工具对比

表中“需开发”是本项目所需适配，不是已完成能力；“未核实”不等于软件绝对不支持。

| 工具 | 有来源的核心能力 | 与本项目的匹配点 | 主要缺口/限制 | 建议定位 |
|---|---|---|---|---|
| **Optiland** | 曲面几何、反射/折射、镀膜偏振、光栅、OPD/成像分析；NumPy/PyTorch 后端 | 官方已有 OAP、OAP 扩束、折叠光谱仪完整代码例子 | 单程物理传播仍见路线图；NSQ 为开发中功能，不能当偏振相干腔 | **首选几何设计层** |
| **prysm** | 场传播、瞳/像面、Jones 扩展、薄膜模块、可切换 CuPy | 与既有 NumPy/CuPy 计算组织衔接较自然 | 默认传播核有近轴及公共相位约定；腔网络/倾斜面/源模式需开发；发布与开发版差异大 | **主线波动层候选，必须封装验收** |
| **HCIPy** | 波前、Fresnel/Fraunhofer/角谱、偏振光学组件 | 场对象清晰，适合独立检查孔径与偏振；角谱源码含完整传播相位 | 不提供本项目整机腔；GPU 跨模块覆盖不可仅凭后端源码保证 | **独立传播基准/备选主核** |
| **dtmm** | Berreman 4×4、分步衍射、层状非均匀介质、反射迭代 | 已有有限束多次反射与走离示例，最接近核心问题 | 默认忽略干涉/反射；收敛与有效介质近似需核查；维护较旧 | **最先考察的局部独立模型** |
| **Raypier** | 序列/非序列、偏振、相位、Gausslet/E 场、STEP 导出 | 官方 Michelson 示例包含分束、反射、合束和场探测 | 文档不完整，Cython/Traits/Mayavi/VTK 依赖较重；薄膜腔与硬边衍射精度需验证 | 分支干涉/beamlet 备选 |
| **RayOptics** | 几何及近轴设计、OPD/像差、Python/Qt、处方文件 | 几何核对和成像继电，结构清晰 | 不等于完整相干多次反射场引擎；本轮未核实原生 GPU 全链 | 几何备选与交叉检查 |
| **PyPO** | 反射面上的 E/H 场、几何/物理光学、C++/CUDA | 真正的离轴反射面传播，适合核对 OAP 波前/偏振 | 默认 PEC 边界不能代替 UV 金属膜、熔石英 RF 和介质多层膜；高频积分成本需估算 | OAP 专项对照 |
| **TorchOptics** | PyTorch Fourier optics、ASM/DIM、偏振、空间相干 | GPU 与部分相干表达方便 | 不是镜面腔网络；四维互相干矩阵内存极大；引入 Torch 不自动改善可辨识性 | 若后续统一 Torch，再考虑 |
| **POPPY** | 成熟 Fresnel/Fraunhofer 成像、PSF；NVIDIA GPU 选项 | 返回继电、孔径/像面传播参考 | 官方明确并非高保真几何设计替代品；腔/薄膜/返回坐标需开发 | 成熟单程衍射对照 |
| **Diffractio** | 标量/矢量 RS、PWD、BPM/WPM、CZT、扩展源 | 焦区、ROI 重采样、孔径衍射很实用 | 含多种传播算法不等于任意双向薄膜腔；本轮未核实官方完整 GPU 路径 | 小问题快速原型/对照 |
| **Finesse 3** | 频域干涉网络、平面波/HG 模、腔与失调分析 | 平行腔幅相和反射端口的独立物理检查 | 硬孔/开放近平行腔需模式收敛；多层膜色散与全光谱需适配 | 腔网络独立基准 |
| **OSCAR** | FFT 场网格、FP 腔、面形/衍射、GPU 选项 | 空间往返腔的算法结构高度相关 | MATLAB 工作流，页面列 Optimization Toolbox；未核实免商用运行方案 | 算法与文献参考，不作主依赖 |
| **Poke** | 偏振光线追迹、Gaussian beamlets、薄膜 | 射线到复场的桥接思想相关 | 官方主工作流使用 Zemax/CODE V 等追迹接口；开源几何适配仍需开发 | 参考模块，不直接选整套 |
| **Meep** | FDTD、材料色散、复杂结构和局部 EM | 验证强散射/局部边界近似 | 整机尺度不可承受；官方当前不支持 GPU；Windows 常走 WSL | 局部严格对照，不建整机 |
| **RayFlare** | 太阳电池结构的 ray/TMM/RCWA 组合 | 方法分层有借鉴价值 | ray 与薄膜查表组合传递 R/T/A 概率，不保留本测量所需的跨腔相干相位 | 不作为相干腔主核 |

以上能力来源：[Optiland](https://github.com/optiland/optiland)、[prysm](https://github.com/brandondube/prysm)、[HCIPy](https://github.com/ehpor/hcipy)、[dtmm](https://github.com/IJSComplexMatter/dtmm)、[Raypier](https://github.com/bryancole/raypier_optics)、[RayOptics](https://ray-optics.readthedocs.io/en/latest/)、[PyPO](https://pypo-dev.github.io/PyPO/)、[TorchOptics](https://torchoptics.readthedocs.io/en/latest/)、[POPPY](https://github.com/spacetelescope/poppy)、[Diffractio](https://diffractio.readthedocs.io/en/latest/readme.html)、[Finesse](https://finesse.ifosim.org/docs/latest/)、[OSCAR 作者发布页](https://www.mathworks.com/matlabcentral/fileexchange/20607-oscar)、[Poke](https://github.com/Jashcraf/poke)、[Meep FAQ](https://meep.readthedocs.io/en/latest/FAQ/)、[RayFlare ray/TMM 接口](https://rayflare.readthedocs.io/en/latest/Ray_tracing/ray_tracing.html)。各列中的项目取舍为 [推断]，不是软件作者的背书。

## 4. 最值得复用的相近模型

### 4.1 Optiland：OAP 与光谱仪，不只是一个软件名称

**[外部]** [Off-axis Parabola](https://www.optiland.org/docs/gallery/reflective/off_axis_parabola.html) 给出了反射抛物面、离轴偏心、孔径和光线的代码；[OAP Laser Beam Expander](https://www.optiland.org/docs/gallery/reflective/laser_system.html) 给出了组合反射系统。可复用的是曲面、坐标变换、追迹与可视化写法，不是其焦距/波长照搬。

**[外部]** [Folded Czerny–Turner Spectrometer](https://www.optiland.org/docs/gallery/diffractive/Czerny_Turner_Spectrometer.html) 有入口、准直凹面镜、反射光栅、成像镜和探测面的完整示例代码；作者明确它是未优化示例。

**[推断] 与本系统的差距：** 现有目标是 CaF2 棱镜双程加中阶梯光栅，不是该例的一阶 Czerny–Turner。应复用建模方法，仍从 v008 的局部法线、槽线方向和坐标建本项目子系统；不能直接替换目标拓扑。几何落点只证明通光，不证明光栅效率或 0.02 nm ILS。

**[外部] 特别核查：** Optiland 的 NSQ 文档明确该功能尚未进入 tagged release，并且未实现偏振追踪。序列引擎的镀膜/偏振能力不能迁移性地宣称为 NSQ 同样具备。来源：[NSQ 能力边界](https://www.optiland.org/docs/gallery/nonsequential/limitations_and_roadmap.html)。

**[建议]** 第一次使用只依赖可冻结的序列主光路与显式返回路径。不要一开始依赖 NSQ 自动枚举所有 ghost，更不能依赖其光线探测强度计算腔干涉。

### 4.2 dtmm：有限光束在层状介质中的多次反射

**[外部]** 教程的 [Surface reflections](https://dtmm.readthedocs.io/en/stable/tutorial.html#surface-reflections) 展示有限光束、走离与多次反射；可读源码是 [examples/3D/reflection_isolayer.py](https://github.com/IJSComplexMatter/dtmm/blob/08c66ddf55f9/examples/3D/reflection_isolayer.py)。例中显式设置 `npass`、`reflection`、`diffraction`，并查看输出残余反向场。

**源码核查提醒：** 教程文字与当前示例参数未必完全同步；示例采用 96×96 网格、9 个 400–700 nm 波长。它不是本项目 1 mm 光束、200–600 nm 密集谱、吸收多层膜的性能证明，也不能直接把其 `beta` 参数理解为本项目以 degree 表示的腔楔角。

**[推断] 最有价值的复用方式：** 先做“已知平行平板的有限束反射”，再把介质与层序换成匹配的 RF/gap/film；将其输出与独立场算子核对。斜面若通过分层体素表达，需要控制阶梯误差，不能因软件可定义非均匀层就认为纳米高度自动准确。

**[建议] 不立刻采用其作为整机主核。** 官方教程提示多次通过的收敛、有效介质与 `reflection` 模式选择会影响结果；默认配置还会忽略反射和干涉。加上默认分支最近提交为 2021 年，须先验证现代 Python/Numba 兼容与吸收结构稳定性。

### 4.3 Raypier：有真正分束合束的 Michelson 示例

**[外部]** [Michelson 示例源码](https://github.com/bryancole/raypier_optics/blob/6b79bf23e7ef1785eda41150ef725de1480674c0/examples/michelson_interferometer_example.py) 包含 Gausslet 源、分光立方体、两臂反射面、Gausslet 捕获面和 E 场计算。不能把它归类成“只画光线、不处理相位”的工具。

**[推断]** 它能提供“非共线几何到合束复场”的参考结构，但 Michelson 两臂不等于 RF/wafer 的多往返腔；有限硬孔需要足够 beamlets，TMM 膜相位与多阶路径管理仍需适配。相较主线，其 GUI/编译依赖和调试面更大。

### 4.4 Finesse 与 OSCAR：腔模型的两种成熟表达

**[外部]** Finesse 提供 [高阶模与腔示例](https://finesse.ifosim.org/docs/latest/examples/index.html)，以频域网络与 HG 模处理干涉；OSCAR 作者的 [SoftwareX 工作及软件入口](https://www.mathworks.com/matlabcentral/fileexchange/20607-oscar) 则以空间网格处理真实面形腔。

**[推断]** 本项目是外部照明、有限 ROI、近似平行低 finesse 的开放测量间隙，不应强行赋予一个稳定激光谐振腔本征 Gaussian 模。平行平面腔处于几何稳定性边界，HG 基底仍可作为展开工具，但模式截断的收敛不能省略。OSCAR 的网格往返更接近本项目空间描述，却不符合当前免商用运行目标。

Finesse 的激光载频附近频率扫描也不等于直接扫描 200–600 nm：应逐波长更新材料、复边界与模式/传播参数。将 RF sideband 扫频当成整个 UV–VIS 波段会用错物理口径。

### 4.5 PyPO：OAP 专项，而非“整机 Maxwell 全解”

**[外部]** [PyPO 论文入口](https://joss.theoj.org/papers/10.21105/joss.05478) 和 [物理光学说明](https://pypo-dev.github.io/PyPO/pobasics.html) 提供真实反射面上的电磁场/表面电流传播，其默认表面电流边界为 PEC。

**[推断]** 对离轴反射、遮挡和矢量效应有价值。但真实 UV OAP 镀层有复数 s/p 反射，RF 又是可透介质；都不能沿用默认 PEC。PO 是具有适用条件的高频近似，不因输出 E/H 就成为任意结构的严格全波求解。它更适合作为少量波长的 OAP 对照，不作为几十万个波长的默认往返引擎。

## 5. 源码级发现：比“支持衍射”更重要的接口细节

### 5.1 prysm 默认传播核缺少用于本腔的绝对传播相位

**[外部]** 已检查 [angular_spectrum.py](https://github.com/brandondube/prysm/blob/5008f47803af/prysm/propagation/angular_spectrum.py)。默认传递函数为近轴形式：

\[
H_{\rm default}(f_x,f_y)=\exp[-i\pi\lambda z(f_x^2+f_y^2)] .
\]

它没有公共因子 `exp(i k z)`。函数还存在单位混用约定：波长输入 μm，横向采样和距离输入 mm。

**[推断]** 单路光强成像中去掉公共相位通常不影响该路强度；但比较 RF 直接反射与不同往返次数的光时，各路径累积相位不同，不能删除。直接把这一核当作完整空气层传播，可能得到看似正常的衍射光斑，却失去正确的腔长光谱响应。

**[建议]** 使用统一单位、统一时间因子的项目适配接口。可利用该函数接受外部 `tf` 的能力，提供经过验证的完整角谱核；或用独立 NumPy/CuPy FFT 实现：

\[
H(k_x,k_y;L)=\exp\!\left[iL\sqrt{(n k_0)^2-k_x^2-k_y^2}\right],
\quad k_0=2\pi/\lambda_0 .
\]

上述为采用 `exp(-iωt)` 且局部轴沿传播方向的约定；有吸收时选择衰减支。不能把全部软件的传播距离、反射法线和吸收符号机械照搬。

### 5.2 “backward”或“adjoint”不一定是腔内反向实际传播

**[外部]** [HCIPy 角谱源码](https://github.com/ehpor/hcipy/blob/1fadcca92d05/hcipy/propagation/angular_spectrum.py) 的正向核包含 `exp(i kz distance)`；其反向接口经 FourierFilter 处理。不同库的 backward/adjoint 定义不能只看名字。

**[推断]** 若以正向传播后接其数学逆算子作为“往返”，可能把光程相位抵消。物理反射后必须更新传播方向、局部坐标、偏振基和边界系数，再计算回程。最简验收是正常入射往返必须产生 `2kL` 的相位积累，而不是恒等算子。

### 5.3 GPU、偏振和发布版必须分开核查

- **[外部]** [prysm GPU 文档](https://prysm.readthedocs.io/en/latest/how-tos/GPU%20and%20Exascale%20Computing.html) 说明 CuPy 后端；[Jones 传播文档](https://prysm.readthedocs.io/en/latest/how-tos/Polarized%20Propagation.html) 说明扩展接口及支持函数。**[建议]** 不能把文档吞吐率套到本项目，更不能未经测试将 complex128 降为 complex64。
- **[外部]** 本轮 PyPI 查询 prysm 最新发布仍是 0.21.1，而开发文档为 0.22。**[建议]** 选定 commit 后把配套源码、文档、测试一起冻结，不能 `pip install` 发布版后直接运行开发版示例。
- **[外部]** [HCIPy backend 源码](https://github.com/ehpor/hcipy/blob/1fadcca92d05/hcipy/_math/backends.py) 已有 Array API/多后端相关接口。**[判断]** 因此不能武断写成“完全不支持 GPU”；但本轮也未找到足够证据认定本项目的传播、偏振、重采样链全都能无修改在 CuPy 运行。按 CPU 基准、GPU 待验证处理。
- **[外部]** [TorchOptics 空间相干文档](https://torchoptics.readthedocs.io/en/latest/user-guide/spatial_coherence.html) 使用 `(H,W,H,W)` 互相干张量。**[推断]** 1024×1024 场对应约 1.1×10¹² 个复元素，complex128 仅该张量就约 17.6 TB；不能因为支持部分相干就直接构造全矩阵。优先源点/低秩相干模式求和。

## 6. 三套可实施组合及取舍

### A：分层混合模型——推荐主线

| 功能 | 采用方式 | 仍需做什么 |
|---|---|---|
| 三维参数与光学处方 | 复用现有 CAD 参数/接口，Optiland 解析曲面 | 参数转接、坐标校验、真实 OAP 曲面与方向 |
| 照明/接收几何 | Optiland 主路径；返回路径显式列出 | 有限源采样、OPL/瞳映射、窗口/RF 折射 |
| wafer 复边界 | 现有 TMM 计算 `r_s,r_p,t_s,t_p` | 不只暴露 R/T；定义局部 s/p 与返回基变换 |
| 核心腔传播 | prysm 基础能力 + 项目自有完整角谱/往返适配 | 相位载波、两面倾斜、孔径、复叠加、停止准则 |
| 非完全相干 | 独立源成员与偏振成员，强度加权 | 权重、源谱、模式收敛；未表征项保留为假设 |
| 观测输出 | ROI 接受谱 → 既有 ILS/QE/计数模型 | 统一功率口径、防止源谱和 ILS 重复计入 |
| 结果审查 | 场图、角谱、每阶路径功率、谱与反演偏差 | 不能仅看 STEP 或合束图 |

**优势 [推断]：** 不推翻已验证薄膜链；全链可脚本化；主要数组体系延续 NumPy/CuPy；几何与光谱误差可分别诊断。商业软件不再是执行依赖。

**代价 [推断]：** 要自己实现一个有清晰边界的相干腔模块，并维护跨包接口。不是零开发的软件替换。射线到场网格的振幅映射需要面积/Jacobian 权重与统一相位原点，不能对光线方向随意插值后就声称得到完整复场。

**使用条件：** 先做低 NA、局部平滑结构；倾斜/高 NA/复杂散射超出验证范围时，用专项模型检查，不能默认相位屏近似无限有效。

### B：HCIPy 物理基准优先

组合为 `Optiland 或 RayOptics + HCIPy + 现有 TMM + 现有仪器层`。

**优势 [推断]：** 波前/光学元件/偏振表达适合审查，现有角谱实现可用于检查主线的完整传播相位。先用 CPU 和少量模式建立可信小模型，避免同时调几何、CUDA 和反演。

**代价 [推断]：** 仍需双向腔及薄膜接口；本项目全链 GPU 支持未核实。外部系统也不是直接输入 STEP 自动完成场追迹。

**推荐用途：** A 的独立传播对照，或者当 prysm 版本/适配成本过高时替代 A 的波动层。是否选择主核应由小模型的相位闭合与计算成本决定，而非功能清单长短。

### C：dtmm 核心优先，几何层外置

组合为 `Optiland + dtmm + 现有 ILS/反演`；现有 TMM 留作平面层对照，不在 dtmm 已计入的结构外再重复传播同一腔。

**优势 [推断]：** 现成有限束反射算例接近问题；可减少第一轮局部模型的手写往返逻辑。

**代价 [推断]：** 要验证吸收材料、薄膜厚度/角谱、半无限终止、迭代边界和斜面表示；复杂空间结构可能受分步近似与体素化影响。不是 OAP/棱镜/光栅的整机设计软件，不能承担所有层。

**推荐用途：** 先做一个短小物理验证作为 A/B 的外部证据；只有通过测试后才考虑升级为主腔核。

### 三方案决策表

以下是相对工程判断，不是计时实测。

| 项目 | A：项目算子 + prysm | B：HCIPy | C：dtmm |
|---|---|---|---|
| 延续现有 CuPy/TMM | 最自然 | 需适配；GPU 待验 | CPU/Numba 链，GPU 待验 |
| 现成有限束多反射例子 | 本项目腔需新增 | 本项目腔需新增 | 最接近 |
| 往返相位/坐标可审查 | 显式控制，责任也在项目 | 较清楚，但仍须封装 | 接口较高级，需理解迭代细节 |
| 纳米膜与毫米横向尺度解耦 | 清楚 | 清楚 | 平行层较合适，复杂斜面需核查 |
| 硬孔、ROI 与返回继电 | 可组合 | 可组合 | 需与外层衔接 |
| 主要风险 | 自研接口错误、prysm 版本/载波 | 双向接口与全链性能 | 维护、反射收敛、非均匀近似 |
| 首轮定位 | 主线候选 | 独立基准/备选 | 最近似案例的独立验证 |

## 7. 推荐模型的物理结构

### 7.1 计算链，而非概念性的一条光线

```text
有限源：波长 λ、互不相干源成员 j、偏振成员 p
                  │
                  ▼
OAP / 1 mm 孔径 / BS / 窗口 / RF 入射侧
几何处方 + 振幅/OPL/偏振映射 → RF 下表面入射复场
                  │
       ┌──────────┴───────────┐
       │ RF 直接反射          │ 透入 Gap
       │                     ▼
       │               Gap 空间传播
       │                     ▼
       │          wafer 薄膜复反射 + 表面几何
       │                     ▼
       │               回到 RF 的场
       │                 ┌───┴────┐
       │                 │        │ RF 内反射后再次往返
       │                 │        └───────────────↺
       └────── 相干叠加各阶出射场 ───┘
                  │
                  ▼
返回窗口 / BS / M2-M3 / 像面 field stop
                  │
                  ▼
每个 λ 的接受功率：不同 j,p 按相干模型统计合成
                  │
                  ▼
谱仪响应 / QE / 像素或 ILS / 计数 → 原有反演与偏差分析
```

RF 上表面、窗口两面、BS 背面 ghost 在扩展版中加入相应分支；核心版暂略去时必须在配置中声明。

### 7.2 腔算子定义

**[推断/建议]** 在 RF 腔内侧定义向 wafer 的场 `a`，将一次“wafer 反射并返回 RF”的算子记为

\[
\mathcal K=\mathcal P_{\leftarrow}\mathcal R_{\rm wafer}\mathcal P_{\rightarrow}.
\]

`R_RF,in` 是 RF 从腔内看的反射；`T_in/T_out` 是两方向透射；`R_prompt` 是从照明侧看的直接反射。则

\[
a=T_{\rm in}E_{\rm in}+R_{\rm RF,in}\mathcal K a,
\]

\[
E_{\rm return}=R_{\rm prompt}E_{\rm in}+T_{\rm out}\mathcal K a.
\]

低反射条件可按往返级数迭代；若谱半径接近 1，则迭代次数和线性求解策略另评估。每个算子包含坐标、偏振、相位与孔径，不把它们简单替换成标量反射率。

**不能重复计数：** 此时 `R_wafer` 只含 HSQ/PSS/SOC/TiO2/Cu，不能再次包含 Gap。反之若用含 Gap 的完整 TMM，外面不再显式传播同一 Gap。

### 7.3 角谱不是“多角度强度随便平均”

- 横向均匀平行薄膜可在角谱域对每个 `(kx,ky)` 使用复 `r_s,r_p`；同一相干成员的角谱分量重建后才求强度。
- 两腔面相对倾斜产生方向改变和横向走离，不能只改变 TMM 入射角。小坡度相位屏可作为近似，但应与倾斜平面传播/几何位移做误差检查。
- 膜厚随 `(x,y)` 改变时，位置与角谱响应不能一般地独立相乘；局部平面近似要明确横向变化尺度，强散射/亚波长结构转为局部 EM 问题。
- EQ-99X 源成员若互不相干，先对每个成员完整求腔，再按权重合成强度；不把所有 plasma 源点默认锁相。
- 接收 ROI 的有效权重可能随波长和结构改变。不能先假设测得高度就是固定权重的几何平均高度。

## 8. 尺度与计算成本：哪些“看起来更严格”的方法不值得直接用

### 8.1 不采用整机 FDTD

**[推导]** 即使只算 `1 mm × 1 mm × 100 μm` 的 gap，以 10 nm 三维均匀网格离散，也有约 `10¹⁴` 个体素。仅 6 个实 double E/H 分量就约 **4.8 PB**，尚未包括介质、PML、色散、监视器和缓存；10 nm 还不能直接解析 1 nm 薄层。

这不是 Meep 的实测占用，而是一个简化下界。官方 [Meep 内存说明](https://meep.readthedocs.io/en/latest/FAQ/#what-is-an-estimate-of-the-memory-requirements-of-a-simulation-given-only-its-cell-size-and-resolution) 给出的实际基本存储估算还包括更多分量。增加 GPU 或缩成二维不能宣称保留了完整三维源/ROI 物理。

Meep 值得用于微小局部结构和边界对照；宽带时需要因果色散模型，不能直接将一条任意复 n 表当作无色散时域材料。

### 8.2 场网格可行，但必须按波长/源模式分块

**[推导]** 一个 1024² complex128 标量场为 16 MiB；2048² 为 64 MiB。多偏振、多缓冲、padding、往返及源模式会进一步放大占用。200001 个波长全部保存 1024² 场，单分量已约 **3.36 TB**。

**[建议]** 只保存选定波长的场诊断；正式波段按块计算并保存 `P_ROI(λ)`，保留少量 checkpoint。空腔快速相位应精确计算；只有通过收敛检验后，才考虑对慢变包络/接口响应插值。不能对原始细条纹粗采样后宣称与 0.002 nm 基线等价。

### 8.3 横向采样由角谱与孔径决定，不由 1 nm 膜厚直接决定

**[推导]** 对直接采样横向场，粗略 Nyquist 条件为 `Δx ≤ λ0/(2 NA)`。200 nm、物方接受 NA=0.0125 时约 8 μm；像方 NA≈0.05 时约 2 μm。这仅是角谱带宽条件，不保证硬孔边缘、相位、焦区或 ghost 已收敛。

**[建议]** 分别做扩大窗口、减小步长、增加 padding、增加源成员、增加往返次数的收敛检查；不同传播面允许不同网格，但重采样应守恒且保相位。大转角用局部随光轴坐标，不能在全局平面上用不足的网格硬采样光学载波。

## 9. 维护、版本、许可证和部署风险

### 9.1 2026-09-30 官方仓库快照

以下为 GitHub 官方仓库 API 返回的默认分支最近提交，日期以 UTC 日记录；不是最近 release，也不是可靠性评分。所列仓库当时均未标记 archived。

| 项目 | 提交日期 | commit 前缀 | 许可证核查 | 风险解释 |
|---|---|---|---|---|
| Optiland | 2026-09-17 | `d53132102552` | MIT | 发展活跃；新 NSQ API 尚不稳定 |
| prysm | 2026-07-26 | `5008f47803af` | MIT | 开发与 PyPI 发布差距显著 |
| HCIPy | 2026-09-09 | `1fadcca92d05` | MIT | 新后端能力逐模块验收 |
| dtmm | 2021-05-26 | `08c66ddf55f9` | MIT | Python/Numba 兼容及维护风险较高 |
| Raypier | 2026-07-08 | `6b79bf23e7ef` | COPYRIGHT 明示 GPL-3.0-or-later | 不能因 GitHub API 未自动识别许可证就写“无许可证” |
| RayOptics | 2026-09-23 | `e25bc579116d` | BSD-3-Clause | 适合几何层；不因活跃就声称具备完整腔能力 |
| PyPO | 2026-09-06 | `2a05f845822b` | MIT | C++/CUDA 编译及边界适配 |
| TorchOptics | 2026-04-02 | `34fe9c40f874` | MIT | Torch 依赖及相干矩阵成本 |
| POPPY（spacetelescope） | 2026-08-25 | `5e76d377bd27` | BSD-3-Clause | 不应误用较旧个人仓库判断其维护状态 |
| Diffractio | 2026-05-13 | `a67c3a3c1562` | 官方文档写 GPLv3 | API 自动识别不充分，按实际许可证文件再冻结 |
| Poke | 2025-05-05 | `2e4a29ecce32` | BSD-3-Clause | 主要 ray API 商用依赖未消除 |
| Meep | 2026-09-27 | `b79435934d9d` | 仓库 API 标识 GPL-2.0 | 局部 EM；不纳入主线 GPU 加速承诺 |
| OSCAR | 2026-06-19 | `8032389ff4b0` | 本轮未确定完整软件许可口径 | 默认根目录没有统一 LICENSE；不据此直接搬运源码 |

可复查接口例：[Optiland commits](https://api.github.com/repos/optiland/optiland/commits?per_page=1)、[dtmm commits](https://api.github.com/repos/IJSComplexMatter/dtmm/commits?per_page=1)、[prysm commits](https://api.github.com/repos/brandondube/prysm/commits?per_page=1)；其余使用各官方仓库同类接口。许可证证据见各仓库 LICENSE/COPYRIGHT 与前述官方文档。

另外，Finesse 当前文档/发布页为 **3.0.2**。[PyPI 页面](https://pypi.org/project/finesse/) 的 GPL 标注与 [仓库 LICENSE.md 中 AGPL v3 文本](https://gitlab.com/ifosim/finesse/finesse3/-/raw/master/LICENSE.md) 存在不一致；在确定具体版本/发布方式前，记录为许可证口径待核，而不把它当 MIT 类宽松组件。

此处只记录许可证据，不作法律适用结论。对外发布/分发时需复核锁定版本及依赖许可证。开源并不等于可以删除版权或自由改变许可。

### 9.2 发布版核对

| 包 | 本轮 PyPI 返回版本 | 上传日期 | 与开发文档的关系 |
|---|---|---|---|
| Optiland | 0.6.2 | 2026-08-19 | 部分网页为 post-release 开发文档；NSQ 不在 tagged release |
| prysm | 0.21.1 | 2022-08-15 | 当前开发文档为 0.22，不能混用 |
| HCIPy | 0.7.1 | 2026-09-04 | 开发分支仍有后续变化 |

来源：[Optiland PyPI JSON](https://pypi.org/pypi/optiland/json)、[prysm PyPI JSON](https://pypi.org/pypi/prysm/json)、[HCIPy PyPI JSON](https://pypi.org/pypi/hcipy/json)。这些是查询时快照，不是下一轮免检查的安装锁定文件。

### 9.3 Windows/GPU 选择

- A/B 的纯 Python 数值层可规划 Windows 与 Linux 同配置，但本机兼容未实测；几何 GUI 和科学计算环境应分开，避免 Qt/VTK 依赖影响正式 TMM。
- prysm 有明确 CuPy 接口文档；Optiland 有 PyTorch 后端；PyPO 有 CUDA 代码和跨平台动态库构建说明；POPPY 有 [NVIDIA GPU 支持说明](https://poppy-optics.readthedocs.io/en/latest/gpu_acceleration.html)。都不等于已验证本项目 GPU 模型。
- Raypier 的官方 Windows 环境配置可以作为入口，但 Cython/VTK/Mayavi 组合的安装风险高于单纯数组库。
- Finesse 有 [Windows 源码构建说明](https://finesse.ifosim.org/docs/3.0b3/install/source/windows.html)；本轮 3.0.2 PyPI 文件列表未见 Windows wheel，不能承诺直接 pip 即用。
- Meep 官方给出 Windows 下 WSL 路径，FAQ 明确当前没有 CUDA/OpenCL GPU 支持。不能把第三方 GPU FDTD 的能力写成 Meep 本身能力。
- 第一阶段只选一个主数组后端，避免 NumPy/CuPy/Torch 逐元件来回拷贝。先 CPU complex128 对照正确，再对可批处理的波长/源模式加速；本轮不做速度承诺。

## 10. 下一轮最小验证计划——只列计划，本轮未执行

**目标不是先画完整三维图，而是证明有限束 forward 在退化极限回到已知物理，并能量化新增物理对高度的影响。**

| 优先级 | 验证问题 | 输入与独立对照 | 必须输出 / 放行条件 |
|---|---|---|---|
| P0-1 | 单界面与薄膜复幅相是否正确 | 真空/介质、吸收 Cu；现有 TMM 对独立 TMM/解析 Fresnel | 复 r/t、R/T/A、吸收符号、角度与偏振基一致；不能只看 R |
| P0-2 | 平行 100 μm 腔相位闭合 | 无空间截断；完整 TMM 对显式往返；400 nm 与窄带 | 随 gap 的相位斜率、约 0.8 nm FSR、往返截断收敛；排除载波丢失和 double count |
| P0-3 | 有限束多反射是否合理 | dtmm 原例复现后，构造相同物理的项目算子对照 | 反射场、残余场、走离、复场/功率收敛；保留原例与改造例区别 |
| P1-1 | 1 mm 孔径与源角度分布 | 单源点、有限源成员；理想 OAP 到解析估计 | 样品 I(x,y)、角谱、通光率；1 mm 不被人为固定到所有平面 |
| P1-2 | θ、β、γ 是否真正解耦 | 固定 θ=0.1°；β=0、±0.001°；γ 单独控制 | 局部 gap 图、每阶方向/足迹、相位、谱；不把 β 填成入射角 |
| P1-3 | ROI 与测量位置如何改高度 | 200 μm ROI，改变中心/尺寸；固定物理高度定义 | 有效空间响应、接受谱、误差相对 ROI 中心真实高度；不预设固定权重均值 |
| P1-4 | 源的相干性是否合理 | 单相干成员与源点强度和；逐级增加源采样 | 可见度/谱收敛，源模型假设和权重保留 |
| P2-1 | RF/窗口/BS ghost | 逐个加入界面，基线不变 | ghost 场重叠、ROI 接受与 ILS 后谱；哪些可忽略有数值依据 |
| P2-2 | 谱仪是否需要精细化 | 先用旧 ILS，再建 v008 几何/像差/像素响应 | 阶次覆盖、像素映射、线形；不双重 ILS，不冒称厂家处方 |
| P2-3 | 旧模型的高度偏差 | 新物理生成，原固定角 TMM 拟合，配对真值/噪声 | Air/film 偏差、谱残差、失败/触界率分别报告 |
| P3 | 参数是否仍可辨识 | 正确 forward 下 bounds 全局非线性搜索 | 不可区分参数对、D_h、跨级次、区间覆盖；局部 SVD 只定位退化 |

### 10.1 数值验收尺度

**[建议，非已达到指标]**

- 解析极限优先用无噪声 float64/complex128；功率守恒、复振幅差异需给绝对与相对误差，反射零点附近不只用相对误差。
- 空间/模式/路径截断导致的谱误差，应显著小于正式噪声，同时其反演高度偏差小于分配的数值误差预算。只通过“谱差小于噪声”还不够，因为系统相关误差可累积成偏差。
- 若把允许数值高度误差设为 `ε_h`，近正常入射的相位预算约为 `ε_φ = 4π n ε_h cosθ/λ`。例如 `ε_h=0.1 nm`、400 nm 时约 0.00314 rad；这只是示例预算，不是已确认仪器指标，也不能直接当作全系统充分条件。
- 不可区分高度跨度 D_h 需要明确噪声协方差、标定不确定度、检验阈值和高度定义。不能把任意一个 RMSE 门限当成统计置信区间。
- 历史 StackRT 数据可以只读保留做回归；新流程不再依赖调用商用软件。也不能把同一程序生成并反演的闭合视为实验证明；用独立传播核、解析解与不同模型层级分离代码错误和 model mismatch。

### 10.2 下一轮建议只实现的最小包

先完成 **P0-1 至 P0-3 加 P1-2 的小规模版本**：400 nm/399–401 nm、平行与一个微小楔角、单源成员、指定小网格，输出复场、反射谱、收敛报告。几何层只需从 RF 附近起步；Optiland OAP/谱仪示例作为独立可复用模块整理。

不应第一天就对 200001 波长、几十源模式、全部 ghost 和光谱仪做全参数反演。这会使任何误差都难以定位。

## 11. 不推荐继续投入的方向

1. **寻找“把 STEP 导入后自动得到可信薄膜干涉谱”的开源软件。** CAD 没有完整相干源、膜层、镀膜复相位、探测口径与材料定义。
2. **只换 tmm 包，期待自然解决光斑/楔形。** 一维 TMM 本身不是错，缺失的是空间传播与观测链；[独立 tmm](https://github.com/sbyrnes321/tmm) 更适合作验证，不是整机替代。
3. **用非相干 ray/TMM 的 R/T/A 查表直接产生高度谱。** RayFlare 类工具适合其设计任务，但跨厚层的概率传播不能保留本腔关键相位。
4. **用单程 BPM/WPM 直接冒充双向腔。** 必须证明回波反馈与同源路径干涉确实被求解。
5. **用全域 FDTD/RCWA 取代厘米光路和纳米膜混合模型。** 成本与目标不匹配；RCWA 更适合局部周期结构/光栅效率问题，不是整机默认核。
6. **为了可微/GPU/AI 重写正式反演。** 当前优先补独立物理，自动微分不增加观测信息。
7. **把 Finesse 的模式基底或 OSCAR 的代码公开误解为“可直接免商用复现全系统”。** 前者需确认适用性，后者需处理运行环境与许可。
8. **用更漂亮的光束图代替验证。** 正确图像是诊断工具；绝对高度依赖复相位、边界和探测链的一致性。

## 12. 最终建议与仍缺失的信息

### 明确推荐

**以 A 为开发主线，以 B/独立薄膜解为数值对照，以 dtmm 原例作为最接近问题的局部验证入口。** 不再投入 VirtualLab 自动化；也不同时安装所有候选包试错。

进入下一轮时首先决定的是“哪套传播核能在明确相位约定下正确闭合本项目腔”，不是谁的 GUI 最接近商用软件。如果 A 的适配成本或 prysm 版本风险过高，换成 HCIPy 波动层，不影响 TMM/ILS、参数表和 CAD。

### 软件无法替代的输入缺口

- EQ-99X 光谱辐亮度、随波长源形状与实际空间相干性；现有源尺寸仅名义输入。
- 真实 RF/窗口/BS/OAP 镀膜的复振幅与色散；尤其 200 nm 端。
- 样品 n/k 与横向膜厚/面形；只有 bounds，不等于已知标准。
- 实际 ROI/pupil 接受、谱仪线形、波长标定 residual 与原始计数噪声。
- 最终要求的高度误差及置信覆盖，不能由软件选型替用户擅自冻结。

**因此，本轮结论是开源仿真路线在物理表达和工程组织上可行；不是已经证明绝对高度精度可达到某个 nm 数。** 更完整的 forward 能找出真实偏差来源和退化，不能凭空增加观测信息，也不能用模型复杂度替代波长/材料/参考面的独立知识。

## 13. 重点阅读来源

建议阅读顺序如下；本文主要核查 HTML 文档与公开源码，论文入口不代表已逐页复核全文。

1. [Optiland OAP 示例](https://www.optiland.org/docs/gallery/reflective/off_axis_parabola.html)：核对真实反射几何。
2. [Optiland 折叠光谱仪示例](https://www.optiland.org/docs/gallery/diffractive/Czerny_Turner_Spectrometer.html)：可复用的元件/槽线/探测面定义。
3. [dtmm 多反射教程](https://dtmm.readthedocs.io/en/stable/tutorial.html) 与 [对应示例源码](https://github.com/IJSComplexMatter/dtmm/blob/08c66ddf55f9/examples/3D/reflection_isolayer.py)：最接近有限束层状反射。
4. [prysm 传播核](https://github.com/brandondube/prysm/blob/5008f47803af/prysm/propagation/angular_spectrum.py) 与 [HCIPy 传播核](https://github.com/ehpor/hcipy/blob/1fadcca92d05/hcipy/propagation/angular_spectrum.py)：理解载波、近轴和相位约定差异。
5. [Raypier Michelson](https://github.com/bryancole/raypier_optics/blob/6b79bf23e7ef1785eda41150ef725de1480674c0/examples/michelson_interferometer_example.py)：分支合束到场探测。
6. [Finesse 当前手册](https://finesse.ifosim.org/docs/latest/)：频域干涉网络与高阶模参考。
7. [OSCAR 作者发布及 SoftwareX 论文信息](https://www.mathworks.com/matlabcentral/fileexchange/20607-oscar)：网格往返腔参考，不作为免商用依赖。
8. [PyPO JOSS 论文入口](https://joss.theoj.org/papers/10.21105/joss.05478) 与 [物理边界说明](https://pypo-dev.github.io/PyPO/pobasics.html)：反射面物理光学及 PEC 限制。
9. [Poke 论文摘要](https://arxiv.org/abs/2309.04649) 与 [官方仓库](https://github.com/Jashcraf/poke)：混合 ray/field 思路及商业 ray API 边界。
10. [TorchOptics 论文摘要](https://arxiv.org/abs/2411.18591) 与 [空间相干文档](https://torchoptics.readthedocs.io/en/latest/user-guide/spatial_coherence.html)：相干表达与内存风险。

## 14. 具体能用哪些包：单独能力、配套关系和推荐程度

### 14.1 不是把所有包串起来，而是每层选一个主实现

**[推断] 本轮没有找到能单独完成“EQ-99X → 真实 OAP/BS/RF → 楔形多层膜腔 → 返回 ROI → 校准后的探测光谱 → 高度反演”的现成开源包。** 但其中大部分基础算法已经有开源实现。项目需要开发的是相位一致的连接层和测量模型，不是从头编写 Maxwell 求解器。

下表“需要配套”指完成本项目的功能依赖，不是这些包安装时的全部依赖。前 13 节已有详细证据的包，此处仅归纳工程分工。

| 作为主包时 | 单独适合完成什么 | 为本系统还需配套什么 | 不能直接获得的关键结果 | 建议 |
|---|---|---|---|---|
| [Optiland](https://github.com/optiland/optiland) | OAP/窗口/光栅/像面几何、孔径与像差分析 | 现有复 TMM；prysm 或 HCIPy/Chromatix；自建双向腔；现有 ILS/反演 | 有限束相干多反射与源平均后的高度谱 | **主几何层**，不要依赖未发布 NSQ 完成全部相干网络 |
| [prysm](https://github.com/brandondube/prysm) | 网格复场、衍射、PSF/成像与数组后端 | Optiland 几何映射；TMM；保完整传播相位的腔算子；源模式/ILS | 默认传播核不等同于绝对光程核；没有本项目 RF 腔 | **主线 A 波动工具箱**，关键算子需要封装 |
| [HCIPy](https://github.com/ehpor/hcipy) | 场传播、瞳面/像面、偏振元件与探测 | Optiland；TMM；反射端口与腔反馈；真实源/谱仪数据 | 任意曲面整机几何及样品层状边界不会自动生成 | **独立对照 B**，也可替换 A 波动层 |
| [Chromatix](https://github.com/chromatix-team/chromatix) | JAX 波动计算、可组合元件、多波长/偏振、尺度变换传播 | Optiland；复 TMM；双向腔；源统计；现有 ILS/反演 | 不等于任意 3D 反射系统或完整薄膜腔设计器 | **重点新增候选 D**；先验证复相位，不先重写反演 |
| [dtmm](https://github.com/IJSComplexMatter/dtmm) | 非均匀/各向异性层状介质中的有限场与多次反射 | OAP 几何、源模型、返回成像、探测器；网格/迭代验收 | 不能从现有 CAD 自动生成可验证的全部层和光路 | **局部腔对照 C**，不是优先整机平台 |
| [Raypier](https://github.com/bryancole/raypier_optics) | ray/gausslet、分支反射和干涉例子 | 自定义薄膜复响应、宽带源平均、ROI/ILS | 现有 Michelson 例子不自动等价于多层膜腔 | 备选集成前端；环境较重 |
| [PyPO](https://pypo-dev.github.io/PyPO/) | 反射面物理光学、OAP 波束传播 | 真实 UV 镀膜响应、TMM 腔边界、源/探测链 | 默认 PEC 边界不能代表真实介质/金属薄膜 | OAP 专项交叉验证 |
| [xrt](https://xrt.readthedocs.io/) | ray/波动混合光束线、相干模式与 3D 布局 | EQ-99X 源、UV n/k、复 TMM、腔反馈、ILS | 同步辐射源/材料不能直接代入 UV 等离子源 | **比一般纯 ray 包更接近混合系统**，但领域适配量较大 |
| [WOFRY/OASYS 算例](https://github.com/oasys-esrf-kit/paper-multioptics-resources) | 部分相干模式传播、源/狭缝影响与模块化光束线 | 本项目几何/TMM/双向腔/探测；二维非可分源适配 | 论文的横纵可分 1D 模型不保证适用于本系统 | 借鉴相干源模块，不整套搬迁 GUI |
| [TorchOptics](https://torchoptics.readthedocs.io/) / [POPPY](https://poppy-optics.readthedocs.io/) / [Diffractio](https://diffractio.readthedocs.io/) | 各自的波动、衍射或成像问题 | 同样需要几何、TMM、双向反馈与测量链 | 不会因已有传播模块就自动处理多程腔相干 | 同层备选，不与三套波动库重复建设 |
| 现有 TMM / [Byrnes tmm](https://github.com/sbyrnes321/tmm) / [TMMax](https://github.com/bahremsd/tmmax) | 平面层状边界的光学响应 | 有限场、坐标/偏振变换、腔外系统、ROI/ILS | 有限光斑、楔形走离、实际空间接受 | **保留已有 TMM**；其余作独立核或加速候选 |
| [TORCWA](https://github.com/kch3782/torcwa) / [FMMAX](https://github.com/invrs-io/fmmax) | 局部周期结构的电磁衍射与散射通道 | 宏观 ray/field、源、腔、探测链 | 单元/周期结构的解不等于整台仪器 | 光栅效率/图形化样品的可选专项模块 |

### 14.2 新增候选的证据与不能省略的限制

**Chromatix：最值得补测的新候选，但不是“安装后整机即用”。**

- **[外部]** 官方文档已有 ASM、SAS、band-limited ASM、偏移及变采样传播例子。[SAS 示例](https://chromatix.readthedocs.io/en/latest/examples/sas/) 与 [偏移传播示例](https://chromatix.readthedocs.io/en/latest/examples/off_axis_propagation/) 可作起点。
- **[外部]** 后一个例子是平行观察面的横向偏移，不是任意倾斜反射面求解。不能据“off-axis”就认为腔面 β 和 OAP 反射已解决。
- **[源码核查]** 在 `ce1482906fc663298613bb252bbf425e3be59839` 的 [propagation.py](https://github.com/chromatix-team/chromatix/blob/ce1482906fc663298613bb252bbf425e3be59839/src/chromatix/functional/propagation.py) 中，ASM 含完整纵向相位；但默认保留倏逝分量的分支有显式 `complex64` 转换。仅开启 JAX x64 不能保证整个核都为 complex128。此为静态发现，**尚未量化其高度影响，不宣布它已造成精度不合格**。
- **[建议]** 先审查 dtype、角谱单位、负距离和坐标定义，再接腔。传播的逆运算/共轭不是一次物理镜面反射；仍须独立定义回程端口。
- **[推断]** D 的优势是变采样和批处理；风险是迁移 JAX、接口适配和验证成本。不能因可微分就恢复已暂停的复杂 nuisance 拟合。

**xrt：补上“具有实际 beamline 组织方式的混合 ray/wave 平台”。**

**[外部]** 有几何与 Kirchhoff 衍射混合、源模式传播、光束线 GUI 和 OpenCL 路径。但其 [模式文档](https://xrt.readthedocs.io/raycing-modes.html) 特别区分 wave/hybrid/ray：某些按强度重采样的 ray 模式丢失传播相位，不能回头拿来做相干衍射。**[建议]** 若使用，必须沿 wave/hybrid 可保相位路径接入复 TMM，不使用强度 ray 表代替本项目场端口。官方源模型以同步辐射为主，需另写 EQ-99X 输入；这也是它暂不取代 A 的原因。[官方功能](https://xrt.readthedocs.io/)、[波动原理与实现](https://xrt.readthedocs.io/raycing-waves.html)。

**TMMax：现代 TMM 加速工具，不是新空间物理。**

**[外部]** 2025 年 JOSS 论文与 MIT 代码可用；JAX 提供批处理和自动微分。README 的主调用示例返回 R/T，所以接入场链之前必须另外核查并暴露相位一致的复 r/t 接口。**[建议]** 不替换已验证 TMM，只在确有吞吐瓶颈时评估；不要把“非相干厚层”选项用于需要保留相位的 100 μm 测量腔。[论文](https://joss.theoj.org/papers/10.21105/joss.09088)、[代码](https://github.com/bahremsd/tmmax)。

**TORCWA/FMMAX：仅局部器件需要时启用。**

**[外部]** TORCWA 是 PyTorch RCWA，FMMAX 是 JAX Fourier modal/scattering-matrix 实现，后者有局域源/有限束相关例子。但 FMMAX 的 `invrs-io` 仓库与旧 `facebookresearch` 仓库当前都已归档；不能被简介中的“official maintained repo”误导。TORCWA README 标 LGPL，FMMAX README 标 MIT，具体分发版本仍须锁定许可。[TORCWA](https://github.com/kch3782/torcwa)、[FMMAX 新仓库](https://github.com/invrs-io/fmmax)、[旧仓库](https://github.com/facebookresearch/fmmax)。

**[推断]** 平面、横向均匀的纳米薄膜不需要因为“薄到纳米”就升级 RCWA。反而当前约 31.6 lines/mm 的 echelle 周期约 31.65 μm，在 200 nm 时约 158 个波长；全矢量 RCWA 也不一定便宜。只有需要计算真实槽形/镀膜导致的效率和相位时，才建立局部单元模型，不能仅用槽线密度补出未知槽形。

### 14.3 本次新增包的维护和部署快照

2026-09-30 查询官方仓库 API；`pushed_at` 是仓库推送时间，**不是默认分支最后提交日期，更不是稳定版发布时间**。

| 仓库 | archived | pushed_at（UTC 日期） | 额外说明 |
|---|---|---|---|
| chromatix-team/chromatix | false | 2026-08-20 | 默认分支头 `ce1482906fc66` 的提交日期为 2026-07-01；MIT |
| kklmn/xrt | false | 2026-09-29 | MIT；OpenCL 路径仍需设备/驱动验证 |
| bahremsd/tmmax | false | 2026-02-11 | MIT；新依赖环境与现有正式环境隔离 |
| kch3782/torcwa | false | 2024-06-15 | 未归档不等于近期活跃；README 标 LGPL |
| invrs-io/fmmax | true | 2025-10-21 | 页面标 2025-10-24 归档；README 标 MIT |
| facebookresearch/fmmax | true | 2026-02-10 | 页面标 2026-03-08 归档；MIT |

证据入口为各仓库及 [Chromatix API](https://api.github.com/repos/chromatix-team/chromatix)、[xrt API](https://api.github.com/repos/kklmn/xrt)、[FMMAX API](https://api.github.com/repos/invrs-io/fmmax)。

**JAX 部署必须单独说明：** 官方支持表中 NVIDIA GPU 的原生 Windows 为不支持，WSL2 为实验性，Linux 支持。因此 Chromatix/TMMax/FMMAX 的“GPU 支持”不能直接解读为本机 Windows 安装即可用 CUDA。首轮小规模 CPU 验证可与后续 Linux GPU 分开。[JAX 官方平台表](https://docs.jax.dev/en/latest/installation.html#supported-platforms)。

## 15. 要搭成完整系统，具体还需要哪些模块

### 15.1 功能模块清单：已有、适配和必须自建分别列出

以下为 **[建议] 架构设计**，不是已经存在的可执行接口；候选名之间的“或”表示替换关系。

| 编号/模块 | 主实现或依赖 | 状态 | 必须交付的物理接口/结果 |
|---|---|---|---|
| M0 参数、单位与坐标 | 现有 CAD JSON/参数 + Python/NumPy | 复用并适配 | 统一右手坐标、真空波长、局部法线；独立 θ/β/γ；RF 下表面定义 |
| M1 材料/镀膜 | 项目 n/k + 复 TMM；官方材料数据作有来源的补充 | 已有内核，补元数据 | 各方向复 r/t、适用波段、吸收号约定、未知参数 bounds；不是只有 R |
| M2 宏观光路 | Optiland；RayOptics 可替代 | 新建处方/适配 | OAP 真反射、光程、瞳映射、截光、窗口/RF/BS 表面；CAD 不能代替处方 |
| M3 源统计 | NumPy/SciPy；参考 WOFRY/xrt 方法 | 自建本源输入 | 每个 λ 的相干成员/模式与权重，随波长源形状、偏振；记录统计假设 |
| M4 有限场传播 | prysm 自定义完整核；HCIPy 或 Chromatix 可替代 | 核复用，接口适配 | 复场、空间/角谱、传播相位、采样和功率；不只返回光斑图 |
| M5 RF—wafer 双向腔 | 复 TMM + M4 + SciPy/数组运算；dtmm 对照 | **核心自建** | 往返多反射、楔角走离、局部高度图、收敛剩余量、RF 外侧返回复场 |
| M6 偏振与端口转换 | 局部 s/p Jones 响应 + 坐标旋转 | **必须适配** | 反射前后基变换、光程基准与场归一化；45° BS 的偏振选择不能被标量常数替代 |
| M7 返回成像与 ROI | M2 + M4 + 真实 pupil/field stop | 新建 | 样品 200 μm ROI 对应像面 50 μm 接受；位置/λ/结构相关的空间权重 |
| M8 光谱探测 | **先保留现有 ILS/source/QE/noise**；后续可接几何谱仪 | 已有，接口适配 | 每像素预期计数、ILS 后谱、波长误差；避免源/QE/ILS 重复乘或卷积 |
| M9 高度与可辨识性 | 现有固定 measured-angle 反演与全局参数对搜索 | 保留，不换策略 | 相对 RF 的高度偏差、D_h、跨级次/触界、覆盖与模型失配 |
| M10 验证与复现 | pytest、NumPy/NPZ 或 h5py；Matplotlib | 新增测试/记录 | 锁定版本、场/功率/相位回归、误差预算、输入与结果来源 |
| M11 可选展示 | 既有 CadQuery；按需 PyVista/VTK | 与计算核解耦 | 元件/光线/场切片可视化；STEP 不存储完整波动边界条件 |

**最小依赖组合 A：** 一个几何前端 Optiland + 一个波动工具箱 prysm + 已有 TMM/ILS/反演 + NumPy/SciPy + 本项目 M3/M5/M6/M7 连接层。HCIPy 是对照依赖，不要求生产时同时运行。CuPy 在 CPU 验证后才加；不需要同时装 Torch、JAX、Meep、RCWA 和 OASYS。

**组合 D：** 将 A 的波动层换为 Chromatix/JAX，其余物理职责不变。第一版 TMM 可以仍作为独立 CPU 模块/复系数数据接口；这样不宣称端到端自动微分。只有未来确有需要且通过交叉验证，才评估将 TMM 一并迁到同一后端。

**专项可选项：** PyPO 检查 OAP；SAS/Chromatix 处理不同尺寸场平面；TORCWA/FMMAX 检查光栅；xrt/WOFRY 检查源和部分相干。它们都不是首版必须模块。

### 15.2 最容易出错的不是算法名，而是包之间传什么

**[建议]** 定义三个稳定数据对象，具体 Python 类名可后定：

1. **GeometryPort**：原点、右手局部基、法线、介质、传播方向、光学路径基准及有效孔径。
2. **FieldPort**：复矢量场或两横向分量、空间坐标/像素面积、真空 λ、源模式 ID/权重、偏振基、单位、dtype、时间因子约定、是否已移去载波。可分离保存包络与参考光程，但合束前必须恢复相对相位。
3. **BoundaryOperator**：输入输出端口、从两侧入射的复反射/透射响应、角谱坐标、材料数据来源。不要根据其他包的 `S11` 名称猜反射/透射定义；例如 FMMAX 的约定与部分网络工具不同。

角度可以在用户参数层用 degree，但传入 TMM/传播核前统一转为明确的单位；空间频率 cycles/mm 和波矢 rad/mm 不可混用。跨包缓存应保存物理端口元数据，不能只有一张没有相位零点的 `E.npy`。

### 15.3 整机的数据流与反馈位置

```text
几何/材料参数 ──→ 源到腔口的复场映射 ──→ 各 λ、各源模式的入射场
                                                 ↓
                         RF 直接反射 ←→ RF—Gap—wafer 多程反馈
                                                 ↓ 同模式内相干合成
                                      返回光学系统 + field stop
                                                 ↓
                                  不同源模式/独立偏振分量加权强度和
                                                 ↓
                                  光谱像素响应 + QE + ILS + 噪声
                                                 ↓
                               原反演 / 模型失配 / D_h 与覆盖分析
```

图中模式加权仅适用于已分解为互不相干的模式/源成员；一个相干模式内部的角谱分量及腔多程不能逐项变成强度。常规谱仪不同光频间按探测时间平均，没有必要仿真光学载频随时间振荡。

**[推断]** 谱仪可分两级实施：先以原 ILS 保持可比较的测量算子；只有评估 ROI、狭缝照明或入射角变化对谱线形的影响时，再求相应的空间—光谱探测映射。后一映射若已包含仪器展宽，就不能再次卷积完整旧 ILS。

## 16. 跨尺度的正确拆法：不把整机放进同一个纳米网格

### 16.1 本项目有哪些不同尺度

| 尺度/区域 | 项目量级 | 合适的表示 | 需要保留的信息 |
|---|---|---|---|
| 宏观收光、OAP、BS、谱仪 | 数十至数百 mm；具体依处方 | 几何光学 + 局部复场/beamlet 或瞳面映射 | 实际光程、像差、偏振、通光和截断 |
| 照明与接收 | 约 1 mm 孔径、200 μm ROI、50 μm 像面孔 | 局部二维场/角谱；必要时不同采样率 | 光斑、相位、相干性、空间接受 |
| 测量腔 | 约 100 μm，微小相对倾斜 | 双向复场传播与边界反馈 | 多程相位、走离、重叠、局部 gap |
| 波长 | 200–600 nm | 逐频率或分批频域求解 | 色散、复相位、光谱仪积分 |
| 均匀多层膜 | 1–50 nm 的层厚范围 | 解析层内传播/TMM 或稳定散射矩阵 | 复 r/t 与其结构、角度、波长依赖 |
| 输出精度 | 待确认的 nm 级高度误差预算 | 相位与观测误差验收 | 不是要求整条毫米光束按 1 nm 切网格 |

**[推断]** 对横向均匀平面层，薄膜层内的 Maxwell 边界由 TMM 解析处理，厚度直接进入复相位，不需要 1 nm 体素。有限束在横向如何传播，是另一项任务；这正是混合方法的收益来源。

### 16.2 五项必须同时成立的物理条件

1. **子模型交换复振幅而非仅能量。** 薄膜的强度反射率不能重建顶表面绝对相位；近真空 gap 的传播相位不能当公共常数丢弃。
2. **宏微接口有双向反馈。** 对本腔“入射一次到薄膜再返回一次”只是一阶近似，必须证明余下阶次可以忽略；不能把反射型系统当成全部单向级联。
3. **倾斜是几何操作。** β 改变高度分布、反射方向和后续足迹；局部 TMM 的 θ 只解决该次相互作用的边界响应。
4. **源统计在场传播之外组织。** 可用独立源成员求和或相干模展开，但源尺寸不唯一决定角度分布和空间相干性。模式个数由收敛决定，不能照搬别的论文的十几个模式。
5. **抽样与误差预算各自收敛。** 薄膜厚度、横向场网格、λ 采样、模式数、往返阶数和 ROI 像素是不同离散问题，不能通过单独加密其中一个证明系统准确。

### 16.3 可量化的规模与精度判断

**[推导，非运行结果]** 对均匀介质中的传播分量，若需要保留的横向 NA 为 `NA_keep`，简单 Nyquist 条件为 `Δx ≤ λ_min/(2 NA_keep)`。例如把接收 NA=0.0125 作为一个待验证的带限条件，200 nm 时得 Δx≤8 μm；这说明不必按 1 nm 对 1 mm 光束离散。但该 8 μm **不是最终推荐网格**：硬孔径边缘、斜载波、频谱填充、实际场带宽及衍射进入 ROI 的贡献仍需加密/零填充测试；不能把接收 NA 当照明 NA。

1 mm 孔径内、100 μm 单程的近轴场传播可能非常接近几何局部模型，**仍不能先假设无需衍射**。尤其返回成像孔径、非共轴 ghost 和多阶走离会改变接受场。合适流程是用完整局部场验证简化条件，再对大量反演调用采用有误差上界的简化；不是整机永久使用最重求解器。

第 10.1 节的 `ε_h=0.1 nm` 示例对应 400 nm 下约 0.00314 rad 往返相位预算。SAS 插值、ray→field 重采样、偏振基转换和路径截断都应分配预算。**强度 PSF 好看、能量守恒或自动微分正确，都不能替代绝对相位验收。**

计算加速优先作用在独立波长批、源成员和结构样本，避免一次驻留全部 `λ×mode×x×y`。对高频条纹不能直接稀疏插值最终光谱；可以研究缓存慢变的几何/复响应并显式保留快速腔相位，但必须与现有严格 0.002 nm + ILS 对照后才放行。

## 17. 相关前沿研究：哪些能直接借鉴，哪些只是方法参考

### 17.1 文献与开源成果对照

以下按与本项目的相关性组织，**不把经典 TMM/ASM 说成新发明**。2023–2026 年成果是近期方法与软件发展；2022 年工作列为已较成熟的相干源基础。部分论文只核查了作者摘要、公开 HTML 或仓库，不声称全部复现。

| 研究/年份与原始来源 | 已有研究证据与公开实现 | 对本项目可迁移的内容 [推断] | 不能据此声称什么 |
|---|---|---|---|
| **Chromatix: a differentiable, GPU-accelerated wave-optics library**，Deb、Both 等，Nature Methods，2026；[论文 DOI](https://doi.org/10.1038/s41592-026-03121-x)、[作者仓库](https://github.com/chromatix-team/chromatix) | 开源 JAX 波动模块，面向计算成像的组合与并行；本轮核查文档/源码 | 统一有限场、变采样、偏振和批处理的波动层 | 未验证我们的 RF/薄膜双向腔；论文速度不是本项目速度，GPU 不增加独立信息 |
| **A Generalized Expression for Accelerating Beamlet Decomposition Simulations**，Ashcraft 等，Optics Express 32，18068–18086，2024；[DOI](https://doi.org/10.1364/OE.524434)、[作者全文](https://arxiv.org/html/2404.12454v1) | 对倾斜平面上的 beamlet 求值进行改进；数据/代码在 Poke，论文 ray 数据来自 Zemax | 离轴 OAP、倾斜观察平面与复场转换；作为几何—波动接口参考 | 不免除开源 ray 适配，也不直接提供楔形 FP 反馈 |
| **Hybrid propagation physics for the design and modeling of astronomical observatories: a coronagraphic example**，Ashcraft 等，2023；[作者稿](https://arxiv.org/abs/2310.20026) | GBD 从 ray 数据构建相干场，与解析/传统物理光学比较；Poke 实现 | 宏观几何/像差与小尺度衍射的分层组织 | 这里 GBD 的 transfer matrix 不是薄膜 TMM；高对比度成像指标不能换算成本项目 nm 高度保证 |
| **Scalable angular spectrum propagation**，Heintzmann、Loetgering、Wechsler，Optica 10，1407–1416，2023；[DOI](https://doi.org/10.1364/OPTICA.497809)、[作者代码](https://github.com/bionanoimaging/Scalable-Angular-Spectrum-Method-SAS) | 带尺度变换的角谱传播；Python/PyTorch 与 Julia 实现，Chromatix 有移植 | 大孔径、细 ROI、像面之间减少不必要的统一网格与填充 | 不是无条件任意缩放，也不是薄膜或多反射求解器；传播距离/带宽限制须核查 |
| **A fast and lightweight tool for partially coherent beamline simulations in fourth-generation storage rings based on coherent mode decomposition**，Sanchez del Rio 等，J. Synchrotron Rad.，2022；[全文/DOI](https://journals.iucr.org/s/issues/2022/06/00/ay5600/)、[复现材料](https://github.com/oasys-esrf-kit/paper-multioptics-resources) | WOFRY1D 与 SRW-ME、COMSYL 等对照，有脚本/工作流 | 为 EQ-99X 建立可收敛的模式或源成员平均，避免存巨大四维互相干矩阵 | X-ray 源并非 EQ-99X；1D 可分、源模式权重和模式数不可直接迁移 |
| **TMMax: High-performance modeling of multilayer thin-film structures using transfer matrix method with JAX**，Danis、Zayim，JOSS 10(114)，9088，2025；[论文](https://joss.theoj.org/papers/10.21105/joss.09088) | 公开加速/自动微分层状模型 | 多波长、多角谱 TMM 批处理的实现参考 | 这是算力/软件进展，不是新增可辨识信息或完整跨尺度空间解 |
| **Fast hybrid multiple scattering theory for full-wave simulation of metasurface with substrate**，npj Metamaterials，2025；[论文](https://www.nature.com/articles/s44455-025-00006-5) | 用平面波/球面波表示不同子系统并耦合多重散射；本轮核查出版社可检索正文，未确认可直接安装的开源包 | 借鉴“各区域用合适基底、以散射算子连接”的思想；若未来有图形化结构可深入 | 当前平面膜无需因此升级复杂纳米散射器；论文中的多层扩展潜力不等于已交付本项目模型 |
| **Fast large scale full-wave multiple-scattering computation for three-dimensional random rough surfaces**，Borah、Tsang、Kim，Scientific Reports，2026-06-21；[论文](https://doi.org/10.1038/s41598-026-58417-x)、[出版社目录](https://www.nature.com/srep/articles?page=564&type=Article) | 近期大面积/多尺度粗糙面全波散射研究；本轮核查题录和公开摘要，全文/代码可复用性未完成核查 | 若以后粗糙/图形散射证明不可忽略，可作为局部高保真分支 | 目前不列入推荐依赖，不根据题录承诺可运行或适用微小楔形计量 |

**[外部] 已有真正的跨包接口可参考：** Poke 的 [Jones pupil → HCIPy/POPPY 教程](https://poke.readthedocs.io/en/latest/notebooks/jonespupils.html) 已演示偏振复瞳到场传播，而不是只有框图。**[推断]** 可复用的是数据结构与转换思路；Poke 默认商用 ray API 的入口仍需替换成 Optiland/自有 ray 数据。转换代码与项目参数之间没有现成免适配保证。

### 17.2 对本系统最重要的研究趋势，不是“换更强优化器”

**第一类：ray/beamlet/field 混合。** 对长距离和曲面使用几何/局部束表示，在孔径、焦区或腔口转为复场。适合 OAP 与返回成像；但 beamlet 在硬截断附近的收敛仍需要检查。它不是以单条光线代替衍射。

**第二类：变采样、带限和局部窗口传播。** SAS、CZT/变采样 ASM 等让大尺寸场与小 ROI 不必共享同一个大矩阵。适合降低后端成本；偏移 ROI 不能偷换成物理表面倾斜，数值截断也不能丢掉会返回 ROI 的多程光。

**第三类：部分相干的低秩/模式表达。** 目标是在每个相干成员内正确保留干涉，再做统计求和。对于 EQ-99X 可能比更精细的单一 Gaussian 更重要；是否低秩、可分，必须由源及接受条件决定。

**第四类：局部全波与散射算子耦合。** 纳米/波长尺度结构用 TMM/RCWA/局部 EM，宏观空间用传播算子。关键不是所有区域都“全波”，而是接口保留相位、偏振和反向通道。对当前均匀膜，TMM 已是合适的局部严格解。

**第五类：可微与 GPU 统一软件。** 有助于梯度检查、误差传播和吞吐，不能消除 Air–wavelength 或 Air–film 退化。项目优先级仍是物理闭合、独立信息与不确定度，不因软件能训练就引入神经网络反演。

### 17.3 哪些证据仍然没有

截至本轮检索，未找到公开包/论文已经端到端验证 **本项目层序、200–600 nm、约 100 μm 楔形近真空腔、EQ-99X 有限源、RF 高度基准与实际 ROI** 的组合，更没有在“样品只有 bounds、没有绝对标准”的条件下给出可直接移用的高度保证。

这不等于该路线不可行；它意味着整机拼接后的相位正确性、材料/标定失配及可辨识性仍是本项目自己的验收任务。也不应把任意光伏“多尺度 ray + TMM/RCWA”研究直接用于本腔：若跨厚层只传能量概率，最关键的测距相位已经丢失。

## 18. 更新后的取舍：下一轮应验证哪一套

**[建议] 保留 A 的物理分层，同时将 D 加入短名单；先检验核心腔，不先构建全功能 GUI。**

| 顺序 | 下一轮具体问题 | 候选/输出 | 为什么优先 |
|---|---|---|---|
| 1 | 能否复现平行腔的复场和 gap 相位斜率 | 现有复 TMM + NumPy 完整传播；HCIPy 作独立对照 | 确立接口物理，不与一套新前端绑定 |
| 2 | 主线 A 与新增 D 哪个更适合有限场 | 相同输入比较 prysm 适配核与 Chromatix；检查 complex128、单位、采样、时间/内存 | 是物理和成本的对照，不比谁拟合 RMSE 更小 |
| 3 | 微小 β + 1 mm 孔径 + 200 μm ROI 如何影响高度 | 双向腔、有限源成员、返回成像；dtmm 局部对照 | 直接回答现模型缺失的空间误差 |
| 4 | 宏观 OAP/窗口/RF ghost 是否需要更高阶波动模型 | Optiland 接腔口；必要时 PyPO/GBD 对照 | 避免先在谱仪细节消耗全部工作量 |
| 5 | 通过验证后如何加速/细化 | 分批计算、缓存慢变算子；必要时 SAS、真实谱仪/局部光栅 | 加速不能破坏原严格光谱/ILS 比较口径 |

这张表仅补充第 10 节计划，本轮没有执行。主线 B/C 的既有定位保留，新增 D 是可替换的波动后端，不是第四套必须长期维护的整机软件。

**给本项目的直接答案：可用开源包很多，但最小可行系统不是“单包安装”，而是“一个几何层 + 一个复场层 + 现有 TMM/ILS/反演 + 明确的源/偏振/双向腔/ROI 接口”。最值得借鉴的前沿是相位一致的多尺度耦合，而不是整机纳米网格或更复杂的拟合策略。**

