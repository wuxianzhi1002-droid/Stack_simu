---
type: code_note
status: draft
created: 2026-10-19
updated: 2026-10-19
sources:
  - ../../work/02_analysis_code/system_realism_stage2_design_20261019_v1/
  - ../../work/04_results_and_datasets/system_realism_stage2_design_20261019_v1/preflight_20261019_v1/design_manifest.json
tags: [stage2, illumination, design-only, reproducibility]
---

# 阶段2低NA照明设计：本地准备与验证边界

## 一句话结论

19:27从准备到有限GPU验收：v2/job1714087两锚点×三波长6/6实际读回通过，完整包/精确配置类型/设备/十四源码hash通过；仍非全谱/模式收敛/OAP/生产资格。用户要求只等待输出，0-6已删除，本轮不再新提。[实际结果/本地代码/复现](../04_Experiments/Stage2_GPU_Pilot_Results_20261019.md)。

12:48已从准备进入实际Slurm先导：唯一1714013 RUNNING，gpu_5090/8CPU/1h、12:48:21启动、wqd10nbj01g1；十二科学文件保持原冻结hash，当前未完成本地GPU验收。源码、运维修复和新回执见[GPU先导复现](Stage2_GPU_Pilot_Reproduction_20261019.md)。先导只三波长/两锚点，不代替同源多模式/空间/全谱门槛。阶段0原12/30保留，剩余暂延后而非资格豁免。

12:30前驱状态更新：1713766已COMPLETED0:0、完整76492800字节包及两个verify实际读回通过，累计12/30；不再等待其结束，也不续阶段0 chunk010。阶段2先导仍优先；提交前置SSH/资源表异常的全部失败保留，未取得真实sbatch回执不能称GPU运行。新运维版本与当前调度证据统一见[先导复现](Stage2_GPU_Pilot_Reproduction_20261019.md)，原设计/端口/科学12文件不热改。

用户现明确“开始阶段2吧”，已推进到[独立GPU先导部署与切换](Stage2_GPU_Pilot_Reproduction_20261019.md)：8新文件/4原依赖、5本地测试/AST/锚点证据及12文件远端hash通过，尚无阶段2sbatch或GPU结果。当前1713766本块结束验收后优先提交此先导，不串行等阶段0余项，不热改或并发科学作业。

用户授权阶段0期间并行开始阶段2设计与接口。design_v1的4结构测试、ports_v1的8小控制、modes_v1的6元数据控制、incident_v1的6本地场端口代数控制均实际通过。尚未执行阶段2 GPU光学、旧场GPU回归、全谱或盲反演；各准备包都不是科学资格证书。

## 2026-10-19 RF入射复场与确定偏振端口

独立`work/02_analysis_code/system_realism_stage2_incident_20261019_v1/`三文件及同名results/contracts_20261019_v1已保存，不修改旧design/ports/modes或v5：

| 文件 | 接口/输入输出与边界 |
| --- | --- |
| incident_port.py | RFIncidentPort记录RF z=0全局切向Ex/Ey、原网格/原点、真空波长/介质/载波/归一化；legacy_port逐值复制旧场、不归一化；transverse_basis给指定无损介质中两正交横向E3基；ideal_imaged_aperture_port按显式孔径前相对平面通量构造单模式理想成像孔径场；attach_port只绑定已按同模式角构造的新cavity，拒绝隐式重采样/位移/载波变更或重复模式权重。显式xp，尚未实际CuPy执行。 |
| test_incident.py | 6项本地8×8控制：关闭新增场逐值旧场复制且phi/wafer_phase不变；介质横向性/正交性；两偏振等孔径前通量；孔径削弱不后归一化；载波/网格/介质/相位面错配拒绝；非法瞳/精度拒绝。没有构造实际Cavity/NUFFT前向。 |
| validate_incident.py | --output DIR保存测试stdout/stderr、源码与只读来源hash/环境，生成微型控制NPZ并实际读回shape/complex128/有限性与旧场逐值等同，目录存在拒绝；不是外部光场导入器或GPU运行入口。 |

实际项目根入口：

```powershell
python work/02_analysis_code/system_realism_stage2_incident_20261019_v1/validate_incident.py --output work/04_results_and_datasets/system_realism_stage2_incident_20261019_v1/contracts_20261019_v1
```

6/6通过，tiny_control_fields.npz已实际读回，hash为602e530d41e649345c6f1ae58b13234d9b54eeb9adcdc9009cddb3e3499efd4e。环境Python3.12.4/NumPy1.26.4/Windows11，无随机种子；incident_manifest.json记录完整源码/hash/命令。GPU、cavity_NUFFT、旧场GPU回归、全谱、真实OAP/ZBF和生产均false。已有输出不覆盖。

原Cavity的RF入射端位于石英侧，kcentral仍为空气等效横向k。新理想控制用`kz/k0=sqrt(n_RF^2-nx^2-ny^2)`构造介质内两正交完整E3基，再仅导出切向Ex/Ey；不得把空气传播方向直接当RF介质偏振基。两偏振权重各1/2是理想端口统计假设，没有真实镜子Jones/源窗传输，不能冒认源经真实镜面后仍等权。

新场的plane_wave_flux_density必须明确提供，单位沿旧相对通量口径，仅设定**孔径前**平面波通量密度；裁孔后不再调整幅度保持ROI/总功率。实际源角辐亮度/f相关收集损失尚未给定，单位值仅用于有标签的形状控制，不能据此比较真实f方案的绝对/相对可用光功率。有限孔径场随后交给腔/接收传播，不能再叠Airy模糊。

旧场分支完全旁路上述偏振/功率重定义，逐值保留原x偏振规定场。模式角必须在构造cavity时固定；attach_port不修改kcentral/theta/phi/wafer_phase，防止破坏逐路径载波因子。接收轴仍由独立FixedReceiver固定，不随模式移动。

这只是有效RF端口和微型代数控制，尚无上游真实反射准直传播、外部坐标/公共光程转换或文件导入、实际原始仪器适配/整合GPU先导。下一步优先原始探测线性链与跨接口集成控制，再准备独立GPU关闭回归/单源点先导，不把本地场文件当实机光场。

## 2026-10-19 源点/双偏振模式表准备

独立`work/02_analysis_code/system_realism_stage2_modes_20261019_v1/`新增3文件，不改原设计/ports/v5冻结版本：

| 文件 | 作用与验证边界 |
| --- | --- |
| mode_tables.py | source_points按100×180µm强度FWHM生成同一归一化未截断高斯的3/5/7/9阶tensor Gauss–Hermite点/概率；ideal_direction按临时理想傍轴约定生成方向；build_tables为5方案×4阶数生成20表/1640行双偏振模式元数据。NumPy仅不可变求积表构造，不做光学传播。 |
| test_modes.py | 6项本地结构/解析控制：各阶高斯0/2/4阶矩、模式数/唯一ID/概率与双偏振各半、中心源对应旧chief角、映射符号与1/(fM)缩放、改光阑不改源分布且不冒认通量、拒绝非法输入/放宽门槛。不是光学模式数收敛。 |
| prepare_mode_tables.py | --output DIR核对原设计hash及preflight五方案、运行6测试、保存mode_tables.json并实际读回核对JSON全等、保存mode_manifest.json及日志/hash/环境；目标存在拒绝。无GPU/SSH/光学计算。 |

实际项目根入口：

```powershell
python work/02_analysis_code/system_realism_stage2_modes_20261019_v1/prepare_mode_tables.py --output work/04_results_and_datasets/system_realism_stage2_modes_20261019_v1/metadata_20261019_v1
```

已实际通过6/6测试并读回20表/1640行，输出已存在不可覆盖。Python3.12.4/NumPy1.26.4/Windows11、无随机种子，实际源码与设计/preflight/table hash见mode_manifest.json，状态MODE_TABLE_METADATA_ONLY，GPU/模式光学收敛/全谱/生产均false。

映射仅注册**临时设计坐标假设**：局部源x/y与全局端口轴同向，`delta_theta_xy=-source_xy/(f*M)`加到旧两轴theta参数，再用`kx/k0=sin(theta_x)`、`ky/k0=sin(theta_y)`；这不是一般精确三维旋转或真实反射中继符号/处方。实际处方或外部场坐标可用后必须独立核对，不将符号测试冒认光学验证。

源点概率与两偏振各1/2只表示假设统计分布；表未包含源角辐亮度/收集NA0.47、光阑损耗、源谱、绝对通量，也没有输出实际偏振基或RF复场。不能把每源点重归一化抵消遮挡，不能将1640行当必须全部生产积分或已模式收敛；各阶仍按相同物理分布比较实际ROI谱后才决定模式数。

## 2026-10-19 固定接收轴与原始功率接口

新增`work/02_analysis_code/system_realism_stage2_ports_20261019_v1/`，原design_v1和阶段0冻结四文件不改：

| 文件 | 接口、输入输出与边界 |
| --- | --- |
| power_contract.py | FixedReceiver固定全局接收方向余弦/NA；RawModeResponse保留原始相对路径Gram/参考ROI通量；raw_sample_power采用`a_i G_ij conj(a_j)`保留模式内干涉；ModalPowerSum.add/ratio流式加权原始样品/参考，不平均各模式比值。显式NumPy/CuPy命名空间，无CPU回退。 |
| receiver_port.py | raw_receiver显式依赖xp/transform/disk/c/惰性fields/receiver，从v5连续接收方程独立派生，固定轴不依赖c.kcentral；逐路径积分并返回未归一化Gram/参考。保持eps1e-12/complex128与原导纳/离焦约定，不安装或热改旧模型。未来GPU先导必须显式传原积分参数。 |
| test_ports.py | 8项确定性CPU控制：固定轴解耦、路径Gram对相干复场和、幅度平方缩放、原始功率和不等于比值平均、零参考模式、探测线性算子先于比值、输入形状/精度/有限性/负功率拒绝、空和/非传播瞳拒绝。微型8×8场和2×8积分的显式有限和，不是生产分辨率/GPU闭合。 |
| run_contract_tests.py | --output DIR运行本地测试，目录存在拒绝；保存stdout/stderr、源码及只读来源hash、实际环境、未放行标记。无GPU/SSH/外部光场导入。 |

项目根实际执行：

```powershell
python work/02_analysis_code/system_realism_stage2_ports_20261019_v1/run_contract_tests.py --output work/04_results_and_datasets/system_realism_stage2_ports_20261019_v1/contracts_20261019_1055
```

该输出已存在，重审换新目录。contract_manifest.json/tests.stderr实际记录8/8通过，Python3.12.4/NumPy1.26.4/Windows11，无随机种子；GPU_executed、old_field_GPU_regression_passed、fullband_qualified、production_release均false。完整代码与实际使用hash已本地保存。

模式原始功率先求和，再对样品/参考分别应用同一线性源谱/QE/ILS/采样算子，最后相除；不能把合成比值送入旧response()（其内部已除冻结参考）。现在仅回调合同/代数测试，**实际原始探测器适配仍未实现**。共同物理通量系数按旧方程省略，仅相对通量，不是W或绝对光子数。

Gaussian模式元数据表及有效RF偏振场/严格同网格绑定接口已完成本地控制；实际外部复场文件/公共相位坐标转换、CuPy/cuFINUFFT整合、旧场GPU回归、单源点/有限孔径/模式/空间/谱收敛仍待实现或验收；未执行OAP/POP/ZBF、未连接Zemax或取得处方，不冒认真实光学件验证。

## 文件与入口

- `work/02_analysis_code/system_realism_stage2_design_20261019_v1/design.json`：来源/假设分类，5单因素方案、固定接收端口、模式阶数、谱轴/门槛/输出合同。
- `prepare_design.py --output DIR`：仅结构校验及生成计划；读取v3/unpacked_20261019_021312和v5/unpacked_20261019_095503的真实本地读回报告，确认A/zero五项各通过，保存来源文件及脚本hash、Python环境。输出目录存在即拒绝，不提交作业、不导入GPU光学模型。
- `test_design.py`：4个结构单元测试，检查五单因素方案、模式点数、拒绝放宽2e-5、拒绝平均模式归一化比值。通过不等于物理计算通过。

项目根复现命令见[设计页](../04_Experiments/Low_NA_Illumination_Design_20261019.md)。实际输出`work/04_results_and_datasets/system_realism_stage2_design_20261019_v1/preflight_20261019_v1/`，已有报告禁止覆盖。确定性设计生成，无随机种子；Python/平台及各hash见manifest，测试日志见structural_tests.log。不复制大型原始数据/环境。

## 待实现、待验收

1. 有效RF场/固定接收轴/源点元数据接口已有本地小控制；实际外部场转换与CuPy整合/旧场GPU关闭回归待验，不能把字段逐值复制测试称完整谱回归。
2. 原始模式功率合同已写/代数控制通过；实际原始探测器适配未实现，旧每模式归一化Gram不可直接平均。
3. 单源点相位/偏振/功率，有限孔径传播及空间/谱/模式数收敛；厂商仅平均源尺寸，不是实测高斯或相干矩阵。
4. 新GPU先导及耗时，随后5方案与全谱，相关数值门槛过后才做两个锚点盲反演。未声称半天完成全部0–6。

阶段0已完成1713603并完整本地验收11/30；11:09同chunk009回执重新确认1713766 RUNNING（14分20秒），ROI288节点至378.375nm，先前SSH255/UNKNOWN已由新成功查询更新。仍不重提/迁移/热改，正式全谱/全链资格不因设计并行而豁免。
