---
type: experiment
status: reviewed
created: 2026-10-23
updated: 2026-10-23
sources:
  - ../../work/02_analysis_code/oap_incident_collimation_20261023_v3/
  - ../../work/02_analysis_code/oap_incident_collimation_20261023_v4/
  - ../../work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data/
  - ../../work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/fields_06/
tags:
  - OAP
  - collimation
  - illumination-NA
  - angular-spectrum
---

# OAP 光束进入 RF–样品腔前的准直指标

## 一句话结论

**在当前保存工程模型、3.2mm分析窗口和100μm腔长条件下，束径变化绝对值不超过0.0082%，支持“短腔内近似准直”的工程判断；但光束不是零NA的单一平面波，且尚不能认证真实装置准直已通过。** 三波长空气侧有效NA95约0.00107/0.00166/0.00241，中心方向也明显随波长变化；200nm源积分最后一次加密仍差1.72%，原生场远角长尾二阶矩未收敛。文档已核对不等于这些科学资格已通过。

## 口径与边界

本次读取修正真实反射后的 Zemax 原生双偏振复场，不用光线图或 Gaussian 拟合代替原生场。分别报告 **RF 下表面玻璃侧入射场**与**同一平面界面折射进入空气腔的前向场**，z=0 为 RF 下表面，+z 朝样品。未施加接收 NA=.0125 或五 ROI 掩膜，测量的是入射光束，不是已筛选的接收光束。

- 波长为真空波长 200/400/600 nm，玻璃名义折射率分别约1.55058/1.47013/1.45804。
- 本轮主诊断扩大到3.2mm RF平面、1024²复场，再补零到2048²用于角谱和传播。v3保留网页当前1.6mm/512²窗口及2/4倍补零对照。**补零不是新的原生采样，也不能补回原窗口已丢失的光场。**
- 有限源仍是名义100×180μm FWHM、未截断二维Gaussian，双原生偏振各0.5；每个源位置仍使用既有“chief/Jones精确名义几何＋局部平移不变衍射”的工程近似，不宣称逐点原生POP或实测EQ99X亮度。
- v4由同一分布加密至GH15，200nm另GH21（441个位置、882个位置-偏振组合）。本次诊断加密不自动更新网页仍使用的GH5或旧全谱。
- RF界面沿用冻结腔模型的无损平面玻璃—空气边界，无新增镀膜。没有运行新的全谱、反演、Zemax优化或修改旧网页。

## 指标定义

每个源点/偏振模式内保持相干，模式之间只加功率：

\[
P(\mathbf k_\perp)=\sum_{j,p}w_j\,w_p\,S_{z,j,p}(\mathbf k_\perp),\qquad
E_z=-\frac{k_xE_x+k_yE_y}{k_z}.
\]

角谱以矢量Poynting法向功率计权，不直接以裸FFT振幅或源点数量计权。中心方向为各平面波方向的功率加权平均后单位化；与几何chief分别保留，不以中心偏转冒充发散。

\[
\hat{\mathbf d}_c=\frac{\sum P\hat{\mathbf d}}{|\sum P\hat{\mathbf d}|},\qquad
\theta=\operatorname{atan2}(|\hat{\mathbf d}\times\hat{\mathbf d}_c|,
\hat{\mathbf d}\cdot\hat{\mathbf d}_c),\qquad
NA_{95}=n\sin\theta_{95}.
\]

这里的`NA95`是**围绕光束自身中心方向、包含95%前向角功率的有效NA定义**，不是厂商标注的硬孔径NA，不表示其余5%功率不存在。θ95均为半角，全角为其两倍；分箱1μrad，仅分箱误差±0.5μrad，不能拿它代替实际采样/源模型误差。

束径使用法向功率空间二阶矩：`D4σ_x=4 sqrt(<(x-<x>)²>)`，y同理，逐面重新计算重心，中心走偏不会被误计成束径增长。该直径不是FWHM，也不是硬光阑直径。[Ansys对任意POP光束二阶矩宽度的说明](https://optics.ansys.com/hc/en-us/articles/43071087416339-What-is-the-size-of-my-POP-beam)以半径W=2σ为口径；本页明确使用直径4σ。

实际腔长以当前工程模型的100μm检查，另保存1/10mm均匀空气传播作为诊断。它们不是重新追迹整个实际光路，也不是整机工作距离认证。

## 数值核对

- v3 CPU/GPU角功率/界面最大相对差2.245e−16；无损界面功率闭合4.49e−16；Parseval法向功率闭合2.22e−16。
- 独立云端Gaussian软件控制：解析束径最大相对差约8.11e−7，角RMS最大相对差2.12e−6；单平面波角RMS为0。没有拿Gaussian去拟合实际OAP场。
- v4扩窗前在同一512²物理坐标上验证：CPU/GPU复场相对L2为4.938e−13；与原保存复场相对L2为4.938e−13；相对峰值差7.608e−13。没有相位活塞去除、平移对齐或振幅归一化拟合。
- 所有FFT、NUFFT、模式物理计算、界面和传播在云端RTX4090；CPU只作I/O、沿原冻结函数准备确定性源输入及云端小型语义对照。本地只读回、审计和绘图。

## 不得忽略的未通过项

1. 原生POP场严格采样/窗口资格与完整离轴有限源POP资格仍未通过；原用户允许3%场差继续工程计算，不等于科学门槛通过。本轮不降低旧门槛。
2. 原生400nm中心x偏振从1024到2048，NA95变化约0.77%，但角RMS_x/y变化约41.6%。硬光阑远角长尾对RMS非常敏感，**RMS只保存作诊断，不给高精度发散角认证**。
3. v3当前1.6mm窗口内的200nm GH5→7 NA95变化约−5.65%；所以不把初步GH5数值直接定为最终值，而在独立v4扩大窗口/加密源积分。所有敏感性将完整列在CSV，不以某个更好的数字覆盖失败。
4. 各波长中心方向的变化不应简单归因于OAP镜面的“色差”：当前链条还包含色散玻璃/倾斜界面，并固定在400nm对准。实际结果属于整个冻结入射链条。

## 本地来源与复现

项目根目录：`D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu`。

| 内容 | 项目相对路径 |
| --- | --- |
| 原真实反射光学模型 | `work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/geometry_05/real_reflection.zmx` |
| 原生双偏振场 | `work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/fields_06/w{200,400,600}_{x,y}_n1024/at_rf.zbf` |
| 当前网页入腔复场与源表 | `work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data/field_{波长}.npz/.json` |
| v1–v2失败与修复代码 | `work/02_analysis_code/oap_incident_collimation_20261023_v1/`、`..._v2/` |
| 当前窗口对照及解析控制 | `work/02_analysis_code/oap_incident_collimation_20261023_v3/`；同名results含collection_01、additional_checks、failed_v2 |
| 扩窗/加密实际代码 | `work/02_analysis_code/oap_incident_collimation_20261023_v4/` |
| 云端输入清单/冻结/部署回执/环境/日志/返回数组 | `work/04_results_and_datasets/oap_incident_collimation_20261023_v4/` |

原模型SHA256：`1f5f50d90fe26dcc90253b4a5b7c08908718891e5a14ca872a1e2d572c08eebc`。逐输入/逐源码SHA见各版本`input_manifest.json`、`inputs.sha256`、`code.sha256`；远程以实际GPU-cloud4090别名、盘UUID及GPU UUID校验，未改连接配置，未关机或释放他人实例。

本地后处理环境：`D:/Users/wuxianzhi/anaconda3/python.exe`，NumPy1.26.4/Matplotlib3.8.4。云端使用已有`commercial_optical_train_cloud_20261020_v5/.venv_gpu_v2`，确切Python/CuPy/cuFINUFFT/CUDA版本见回收environment.json，不安装或改动全局环境。无随机抽样和随机seed，Gauss-Hermite节点完全确定性。

已回收时只需本地重画，不重算光学：

```powershell
Set-Location 'D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu'
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 'work/02_analysis_code/oap_incident_collimation_20261023_v4/readback.py' --record readback_02
```

本次实际执行为默认`readback_01`；上述复现命令另写`readback_02`。输出目录采用exclusive创建，已有同名目录时不会覆盖，需再指定新的`--record`，保留旧产物。

云端运行入口（**不直接重跑已完成目录**）：

```text
cd /mnt/stack_simu_data/STACK_simu/oap_incident_collimation_20261023_v4
nohup bash code/launch.sh > launch.stdout 2> launch.stderr < /dev/null &
```

`launch.sh`检查started.txt、源码/输入SHA、盘与GPU UUID及共享锁，单GPU/3400s硬限。真正重新计算需新独立目录/回执，不删除旧started.txt绕过单副本保障。输入身份、依赖与源表必须一致；数值一致性不等同跨硬件二进制逐位相同。

## 最终结果

### 入射角分布

主表为3.2mm RF窗口，200nm用GH21、400/600nm用GH15。中心角是相对RF法线的**有符号X方向角**；空气侧|Y中心角|均低于1.8e−6°。角分布半角围绕各自功率中心，不围绕固定0.1°接收轴。

| 真空波长 | 玻璃侧中心X角 | 空气侧中心X角 | 玻璃侧θ95半角 | 空气侧θ95半角 | 空气侧NA95 |
| --- | --- | --- | --- | --- | --- |
| 200nm | −0.003678° | −0.005702° | 0.6875mrad | 1.0665mrad（0.06111°） | 0.00106650 |
| 400nm | 0.068017° | 0.099994° | 1.1295mrad | 1.6605mrad（0.09514°） | 0.00166050 |
| 600nm | 0.079525° | 0.115951° | 1.6495mrad | 2.4055mrad（0.13782°） | 0.00240550 |

小数位用于追溯实际输出，不代表同等物理精度。实用摘要宜取NA95约0.0011/0.0017/0.0024。玻璃侧与空气侧角度不同，n sinθ定义的NA95在当前小角条件下近似相同，但不能把玻璃角直接当空气角。

这回答了“不同波长是否一样”：**不一样**。在本模型中，中心方向从200nm的−0.0057°到600nm的+0.116°，不能把全谱都理解为固定0.1°入射。冻结光路在400nm对准且包含色散玻璃与倾斜界面；这里是整条入射链的结果，不是OAP反射面单独的色差判断。

### 100μm实际腔长内的束径变化

| 波长 | RF处D4σ_x/y | 传播100μm后D4σ_x/y | X/Y相对变化 | X重心走偏 |
| --- | --- | --- | --- | --- |
| 200nm | 1039.834 / 1076.048 μm | 1039.808 / 1076.049 μm | −0.002515% / +0.000105% | −0.00994μm |
| 400nm | 1091.570 / 1124.615 μm | 1091.508 / 1124.579 μm | −0.005671% / −0.003135% | +0.17442μm |
| 600nm | 1140.447 / 1171.239 μm | 1140.354 / 1171.172 μm | −0.008131% / −0.005654% | +0.20234μm |

轻微收缩不等于零发散；一个具有角分布、处于缓慢会聚段的波束也可能在短距离几乎不改变束径。**束径几乎不变与光谱可忽略NA/中心角是两回事。** 本次不重新计算其反演偏差，也不以短程束径稳定否定既有NA—中心角耦合结果。

### 收敛与空间窗口敏感性

| 波长 | 最后源积分比较 | NA95相对变化 | 同GH5时1.6→3.2mm窗口的NA95变化 | 1.6mm相对3.2mm的前向功率保留估计 |
| --- | --- | --- | --- | --- |
| 200nm | GH15→21 | +1.7167% | +4.2393% | 99.3137% |
| 400nm | GH11→15 | +0.1810% | +22.1728% | 98.4919% |
| 600nm | GH11→15 | +0.0416% | +40.5890% | 97.6717% |

1.6mm窗口只遗漏相对3.2mm约0.69/1.51/2.33%的空间功率，却会明显改变包含衍射远翼的角分布和二阶矩。这里的保留估计是在相同源/偏振权重与像素间距下，按FFT归一化比较玻璃侧总前向功率，**不是接收NA滤波效率**。

因此本页不用旧1.6mm窗口值代替较大窗口结果；同时，3.2mm也只是本轮更大的分析范围，未自动认证无限窗口/任意远翼收敛。源加密变化不是总误差条，200nm不宣称1%或更高物理精度。原生400nm1024→2048角RMS仍变化约41.6%，不应将RMS或pilot beam参数当作最终高精度准直指标。

RF单次平面界面前向功率传输约95.3403%/96.3776%/96.5276%，仅对应本次无损玻璃—空气边界，不是整机吞吐率，更不是接收NA造成的损耗。

### 图与完整数值

![入腔准直指标与积分敏感性](../../work/04_results_and_datasets/oap_incident_collimation_20261023_v4/readback_01/incident_collimation.png)

- [矢量图SVG](../../work/04_results_and_datasets/oap_incident_collimation_20261023_v4/readback_01/incident_collimation.svg)
- [主指标CSV](../../work/04_results_and_datasets/oap_incident_collimation_20261023_v4/readback_01/main_metrics.csv)
- [完整传播CSV](../../work/04_results_and_datasets/oap_incident_collimation_20261023_v4/readback_01/beam_propagation.csv)
- [积分敏感性CSV](../../work/04_results_and_datasets/oap_incident_collimation_20261023_v4/readback_01/sensitivity.csv)
- [空间窗口敏感性CSV](../../work/04_results_and_datasets/oap_incident_collimation_20261023_v4/readback_01/window_sensitivity.csv)
- [逐数组、输入身份与模式表核对](../../work/04_results_and_datasets/oap_incident_collimation_20261023_v4/readback_01/verification.json)

### 实际运行与交付核对

- v3当前窗口对照退出0：云端23:01:00–23:02:26 CST，约86s；单独Gaussian控制约1.41s。首次启动SSH响应超时后，独立核实实际进程存在，未重复启动。
- v4唯一nohup回执PID473747，实际数值进程PID473758；云端2026-10-23 23:13:03–23:20:38 CST，约455s，退出0，16个诊断案例完整。没有运行新全谱/反演。
- 云端Python3.10.12、NumPy1.26.4、CuPy13.6.0、cuFINUFFT2.5.1、RTX4090；复场映射与传播使用float64/complex128。CPU FINUFFT线程数量提示被保留，不是未捕获异常；数值控制实际通过。
- v4返回传播功率最大相对漂移2.565e−14；局部负Poynting功率绝对占比最大1.263e−11，未截负或重新归一化掩盖它。全部返回数组有限性、输入身份、重新准备的GH5位置/权重/平移/carrier/Jones与旧元数据一致通过。
- 归档回收中SSH reset，首次续传时22端口超时；保留失败回执与`partial_01`完整成员恢复记录。按用户要求一分钟后再次查询，主机身份相同且退出0；先核已下载部分与远端前缀SHA，再分块续传，不重算、不覆盖失败、不重置原等待时限。
- 最终723,544,155字节归档SHA256：`017867837fa77feac5836193da917152ba86de28fc60df02bf7f257a98b33634`；完整整包SHA通过后安全解包，`partial_01`不再用作最终数据源。v3归档SHA为`8ed0abd993dc3a11be9bc19d79b0d6e5929450a30a57d0f8a0af0fcec8b61bc4`。
- 本地完整源、环境、输入路径/身份、逐版本失败、回执、NPZ、CSV、图及复现入口全部保留；逐文件索引、sources与log同步。不改网页8769、原光学模型、旧全谱、旧反演，不取消其他进程，不自动关机/释放云实例。

## 当前工程判断与后续边界

对“100μm腔长内束径是否基本不变”，本工程模型给出肯定的短程近似；对“是否可以按一个方向/零NA/所有波长固定0.1°计算”，答案是否定的。若需要真实装置的定量准直验收，还需明确可接受的NA/波前/束径变化指标，并补足原生场远翼、窗口与离轴源传输资格；本轮不把未知真实源/镀膜参数虚构为已知，也不因此停止当前已授权的工程诊断。
