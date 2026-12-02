---
type: experiment
status: draft
created: 2026-10-20
updated: 2026-10-20
sources:
  - ../../work/02_analysis_code/external_beam_spectrum_bridge_20261020_v1/
  - ../../work/04_results_and_datasets/external_beam_spectrum_bridge_20261020_v1/
  - ../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/app.py
  - ../../work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/simulator.py
  - Commercial_OAP_EQ99X_Validation_20261019.md
tags: [external-beam, ZBF, low-NA, RF-port, spectrum, reproducibility]
---

# 低NA复光场文件 → 8769光谱核：本地实际接入

后续已按用户选择建立新的商用名义照明链，实际连接OAP/有限光阑/取光楔窗/RF厚玻璃，修复功率与重复裁边，三波长局部复场→腔/ROI及加密检查已执行；不再将本页旧理想耦合冒充真实光路。全谱与有限源尚未生成，实际DUV复参数缺失的工程近似选择待确认。见[新光路结果与复现](Commercial_Optical_Train_20261020.md)。

## 一句话结论

**原网页没有光线/复场上传入口；现在新增的本地独立适配已实际跑通Zemax复场文件→原腔/TMM→五ROI→严格仪器响应。** 现有网页、冻结CPU/GPU核和远程作业均未修改。只有位置、方向和功率的光线清单不足以唯一确定相干场，不能直接拿来生成可信干涉谱；应导出ZBF复场或提供本页定义的已登记RF复场文件。

已实际生成400–402nm、0.02nm步长、5×101点光谱，包含ILS所需的波段外输入。6个留出波长最大差7.241929278478665e-12<原2e-5门槛。它是**短波段/单个合成相干点模式/N256的文件接口控制**，不是200–600nm、真实EQ-99X ensemble、完整OAP/RF光路或生产计算资格；没有降低这些原有门槛。

## 1. 检查了哪个模型

- 8769入口是`optical_spectrum_web_unknown_film_20261011/app.py`，复用`optical_spectrum_web_multi_roi_20261009/simulator.py`的CPU核，远端分支用独立GPU核。
- 原`validate()`只接收预定义表单键，照明形状只允许hard/supergaussian8；`direct_grams()`直接构造内置`Cavity.incident`，没有外部波前输入。
- 原`/api/gpu/upload-inverse`接收的是五路**观测光谱**NPZ，不是光线或入射光场，不能用该按钮上传ZBF替代光束。
- 2026-10-20本轮只读GET `127.0.0.1:8769/api/gpu/resource-policy`返回连接拒绝，服务当前未运行。这里验证的是磁盘上实际后端，不冒充网页在线测试；没有为了检查而启动、重启服务或恢复远端任务。

## 2. 实现的数据链

```text
Zemax POP ZBF（逐精确波长、单个确定偏振）
  → 显式相位符号/SI单位/坐标重采样/耦合假设
  → 已登记RF复场NPZ（保留Ex、Ey的复数值）
  → 新建同载波Cavity，attach_file读取；原传播/TMM与13条路径不改
  → 固定接收轴，五ROI原始样品功率及参考功率
  → 两者分别经过原源谱/QE/光子权重/完整ILS及采样
  → 最后相除，输出五路光谱
```

对已转换的RF文件可直接从第二步之后开始，不再运行Zemax，不再变换介质/裁切/重采样/补相位。新的本地`run_local_v3.py --bundle ...`入口已实际完成这一直接读取复算。

本地独立接口复用了先前登记的RFIncidentPort/attach_port、固定接收轴raw_receiver及原仪器方法。不是把新场拟合成旧hard光斑，不是把不同模式的电场相加，也不是将每模式比值先平均。**当前端到端入口只开放一个权重为1的相干模式；多个mode/重复波长/非单位概率明确拒绝**，不把单模运行称为非偏振扩展源。

## 3. 文件合同与限制

### 单个RF复场NPZ

`rf_field_file.py`规定schema=`rf-incident-complex-field-20261020-v1`，只接受四个数组/字段，`allow_pickle=False`：

| 字段 | 含义与检查 |
|---|---|
| `x_m`、`y_m` | float64、一维均匀方网格、单位m；必须与新建Cavity完全相同，读入时不自动改网格 |
| `ex_ey_V_m` | complex128、形状(2,Ny,Nx)、峰值相量V/m，全部有限且非零；不是强度图或单独相位图 |
| `metadata_json` | UTF-8 JSON；真空波长nm、RF介质折射率、RF z=0全局切向Ex/Ey、exp(-iωt)、载波kx/k0与ky/k0、单位、来源/hash及耦合假设 |

模式概率和源谱权重必须在电场之外，禁止重复计权。介质/波长/网格/载波不符时拒绝，不能偷偷覆盖c.kcentral、phi或wafer_phase。未登记波前面/相位符号、只含光线位置与方向的文件也拒绝。NPZ解压大小上限600MB；不支持任意第三方ZRD/DAT格式，更不对缺失相位做猜测。

### 多波长文件清单

`field_bundle_manifest.json`使用schema=`rf-field-bundle-20261020-v1`，逐记录保存波长、mode_id、外部概率、RF文件绝对路径与SHA256。当前控制含9个求解节点399/399.5/.../403nm及6个**实际独立POP导出、实际腔计算**的留出点400.01462、400.26、400.62、401.06、401.46、401.98274nm。

没有从三波长文件伪造200–600nm场，也没有在不同ZBF相位之间随意插值。传播在各输入精确波长执行；密谱构造复用原`central_factors`分离快速腔相位/膜系系数，插值慢变的载波分离Gram和原始参考功率，最后按每个密谱波长重建。六留出点单独复核这一短波段插值，门槛仍2e-5。

## 4. 这次从OAP到RF采用了哪些明确假设

这部分是**可运行的实验性连接方案，不是完整真实光路已校准**：

1. 原始场由本机Zemax实际计算，沿用名义EFL203.2mm OAP、显式I.0理想反射、镜面处约8mm高斯点模式束半径、x偏振、每波长设置1W。计算镜面仍为大口径控制，不冒充商品真实有效边缘/DUV复镀膜/实际EQ-99X源。
2. ZBF的近束腰平面参考满足|pilot_z|<Rayleigh_range，两轴都检查；超出则拒绝，**未实现/未资格的参考球补偿不默默省略**。原始时间符号由此前实际自由空间控制确定，显式共轭至exp(-iωt)。整体公共piston未登记，但单模式内各腔路径共享同一入射piston，不影响其相对干涉；真实光路的空间波前登记仍需另验。
3. 将ZBF随光束的局部xy面通过**假设的单位倍率、对齐理想中继**登记到RF前的空气平面。不是已验证实际OAP到RF的全局机械坐标。按已声明的线性相位斜坡建立本例0.1°空气等效横向载波，不能把它说成真实转向镜的矢量追迹。
4. 原始ZBF点功率幅值乘`sqrt(2 Z0/(dx dy))`得到近轴空气峰值V/m，然后实部/虚部分别用显式二维三次样条采样到RF目标网格；不做空间外推。输出1mm圆孔在目标网格上用原circle_weights的面积反走样幅值构造，**不是恢复原粗ZBF中并不存在的硬孔边缘**。
5. 再以**零传播距离、未镀膜的空气→石英单界面控制**，在角谱中逐s/p分量应用切向Fresnel透射，检查入射=反射+透射功率。没有虚构真实RF上表面厚度/镀膜/多次反射；这些因素没有被本轮放行。只要未来有真实RF平面场文件，就应跳过此控制耦合。
6. 裁切、圆孔和界面后均不归一化补功率。ZBF的设置1W仅是场形状控制，原名义EQ-99X源谱仍只在仪器权重中作用一次；这不是实测绝对辐亮度/光子数。

这些假设与待资格项均保存在每个RF文件的metadata中。原生OAP/ZBF的空间采样、目标复场重采样、真实中继/窗口/镀膜、完整光源模式与全谱资格均为false。

来源：[Ansys ZBF Import/Export](https://optics.ansys.com/hc/en-us/articles/23239731653139-ZBF-Import-Export)说明ZBF的复场、坐标/纵向分量/近轴及Rayleigh范围外参考球边界；本轮通过拒绝不支持情形和明确耦合假设遵守这些限制，而不是只凭文件可读就称真实光路通过。

## 5. 实际数值结果

主结果目录：`../../work/04_results_and_datasets/external_beam_spectrum_bridge_20261020_v1/`。

| 检查 | 实际结果 | 可说明什么 |
|---|---|---|
| 8项独立格式/界面控制 | tests_01全部通过，夹具永久保留 | 裸光线、错符号/介质/帧/重复权重等拒绝；平面与全网格矢量界面能量闭合 |
| 旧场经文件写入/读回再接入 | incident逐值完全相同，原/新接收Gram最大差0 | 入口能保留旧模型，不暗改光谱核 |
| 15个实际ZBF→RF→腔节点 | 全部读入并完成五ROI计算 | 非凭空构造R或只生成输入文件 |
| 400–402nm严格仪器输出 | 5×101点，0.02nm，有限、非负 | 真实执行源/QE/ILS/采样及原始样品/参考分别处理 |
| 6个独立谱留出 | 最大7.241929278478665e-12，门槛2e-5 | 本例短波段谱插值通过，不是实验精度或全谱保证 |
| 只读保存的RF输入重新计算 | file_replay_01与local_run_02光谱最大差0 | 无需再次启动Zemax即可复现该本地输入 |
| 改电场幅值为1/2 | 样品与参考原始功率均严格变1/4，比例不变 | 没有暗中重新归一化输入或ROI功率 |
| 只增加f=1m二次相位 | 光谱/ROI比值最大变化2.3899413885913878e-4，输入光强仅浮点变化 | 模型实际使用相位，不是只读强度图；不是拟合/实机性能指标 |
| 严格仪器实际数组独立读回 | 最大差0 | 保存的raw sample/reference确实形成交付光谱 |

最终局部审计见`audit_02/delivery_audit.json`。功率为SI入场结合原接收器共同省略的1/(2Z0)因子，最终样品/参考比值抵消；不把保存的中间相对功率直接标成实测W。图已实际目视检查：

![输入复场文件得到的实际五ROI光谱](../../work/04_results_and_datasets/external_beam_spectrum_bridge_20261020_v1/local_run_02/external_beam_spectrum.png)

### 保留的失败与独立修复

- `local_run_01/integration_report.json`：旧GPU source_bridge的冻结guard拒绝当前网页simulator。实际比对原始冻结snapshot后确认只有角度校验范围扩到±0.2°及探索警告/状态不同，科学函数未变。新增`local_runtime_v2.py`固定当前完整hash，并对validate、roi_layout、parameters、instrument、WebCavity、central_factors、direct_grams、direct_gram、reconstruct_current九定义做AST逐项同一性检查。**没有修改/关闭旧GPU guard**；本例β=.0008/.0006°仍在原范围。
- `audit_01/failure.json`：首审计器用系统GBK读取包含中文路径的UTF-8 JSON而失败；新增verify_delivery_v2.py显式UTF-8，原失败保留，不属于科学失败。
- 首版test_bridge.py的合成临时夹具已执行；v2改为永久保存明确输出目录、不再自动清理夹具，后续复现均用v2。未删除/覆盖原始资料、结果或用户文件。
- export_series_v2.py把原生ZBF前缀改为包含完整输出路径hash，防止多次复现的子目录均叫native时发生名字冲突；不改变光学计算。

## 6. 可复现入口

代码目录：`work/02_analysis_code/external_beam_spectrum_bridge_20261020_v1/`。本轮17个代码/配置/入口逐文件登记在[代码索引](../05_CodeNotes/Analysis_Code_Function_Index.md)。

工作目录为项目根`D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu`。Zemax原生导出使用先前`virtuallab_python_probe_20260924/env/Scripts/python.exe`；实际8769数值后端使用`work/06_environment/open_optics_validation_20261001/Scripts/python.exe`，已有finufft，无安装/复制环境。Python及NumPy/SciPy/finufft版本、所有依赖hash写入integration_report；原生导出另记录OpticStudio版本、模型builder/connector/catalog/config hash。唯一随机数为接口单元测试固定seed20261020的合成矢量场，不进入光源/光谱。

### 仅从已保存输入文件重算（不启动Zemax）

```powershell
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' 'work/02_analysis_code/external_beam_spectrum_bridge_20261020_v1/run_local_v3.py' --bundle 'work/04_results_and_datasets/external_beam_spectrum_bridge_20261020_v1/local_run_02/field_bundle_manifest.json' --output 'work/04_results_and_datasets/external_beam_spectrum_bridge_20261020_v1/my_file_run_01'
```

同一导入逻辑可以供未来网页调用，当前不必启动Flask。已有文件读取入口为`read_field/attach_file`，本地运行函数为`run_local_v3.main(native=None, output=<new Path>, bundle=<manifest Path>)`；每次构建新Cavity并校验整个文件合同。

### 全部复现（含原生Zemax导出）

```powershell
& 'work/02_analysis_code/external_beam_spectrum_bridge_20261020_v1/reproduce_v3.ps1' -OutputRoot 'work/04_results_and_datasets/external_beam_spectrum_bridge_20261020_v1/my_reproduction_01'
```

可加`-UseRetainedNative`复用`native_series_01`的原始ZBF，仍实际执行转换、原模型前向、文件独立重算和审计；不重新生成原始光场。所有命令要求全新输出目录，绝不覆盖已有证据。

本轮已实际逐项运行导出→转换→文件重算→审计；自动入口reproduce_v2使用保留ZBF，输出`reproduction_01/`。修正唯一原生前缀后的reproduce_v3完整流程输出`reproduction_02/`，**已实际全部完成且最终九项审计pass=true**，见`reproduction_02/audit/delivery_audit.json`，不是仅进程启动。各步骤stdout/stderr单独保存，无SSH/Slurm作业号，不对现有服务作变更。当前命令入口固定使用已保存的400–402nm/网格/控制配置；改变波段/网格需独立版本配置和相应实际输入文件，不可假装任意缺失波长已支持。

### 交付数据

- `native_series_01/`：15个实际原生ZBF、逐波长ZMX/CFG、series_manifest.json。
- `local_run_02/rf_fields/`及`field_bundle_manifest.json`：真正可供新接口读取的低NA点模式复场输入，不是反演观测。
- `local_run_02/multi_roi_external.npz`：实际输出光谱及密谱raw sample/reference、检测后样品/参考和配置。
- `local_run_02/result.json`、`spectrum.csv`、`external_beam_spectrum.png`：未来页面可消费的五通道结果与本地图。
- `file_replay_01/`：只读输入文件的独立运行；`audit_02/`保存幅值/相位控制输入及审计。

## 7. 尚不能直接声称的能力

1. 原8769网页的上传按钮尚未改，不能直接在现有网页上传光束文件；本地新接口已实现。
2. 当前runner明确只支持单个相干模式，真实非偏振扩展源需要多个确定偏振/源模式、外部权重与模式数收敛，按原始功率求和，不可拿单例代替。
3. 200–600nm完整二维五ROI密谱、空间/窗口/接收积分和全输入波前收敛未在本轮验收，原资格和其他运行任务保持独立。
4. 实际OAP到RF的坐标/中继、源窗、真实镀膜、源辐亮度仍需数据和单独数值验证，本轮显式控制耦合不能变成“真实光路已通过”。
