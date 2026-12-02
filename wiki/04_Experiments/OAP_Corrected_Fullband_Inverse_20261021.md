---
type: experiment
status: draft
created: 2026-10-21
updated: 2026-10-21
sources:
  - ../../work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/
  - ../../work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/
tags: [OAP, Zemax, POP, GPU, TMM, engineering-reference]
---

# 真实反射修正后的工程全谱与七参数近似盲反演

## 一句话结论

已按用户授权，在独立版本中完成修正OAP真实反射后的原生光场→五ROI全谱→七参数近似盲反演，并完整回收与读回。腔长后验偏差−0.0496645 nm，四膜厚最大偏差0.0402462 nm；不是实测精度或唯一性认证。原虚传播光路的谱/Gram未用作本次重算结果或初值。原失败台账保留，最终原生/映射台账为 `native_resume02/series.json`、`pack_resume03/pack_state.json`，完整回收为 `collection_20261021_111120`，最终读回为 `readback_02/readback.json`。

新光场/物理坐标接口已在 RTX 4090 上实际通过独立 CPU/GPU 核对：一个离轴源位置、双偏振，谱最大差 `2.071676163950542e-13`、归一化 Gram 最大差 `2.0328183580887182e-13`，严格探测器闭合 `8.326672684688674e-16`。这不是光场采样或有限源积分收敛证明。

## 本次放宽的具体含义

将复场相对 L2 的**工程继续门**从 `0.001` 放宽到 `0.03`，允许依据现有约 2.5% 的 1024→2048 复场差继续工程计算。原来的 `1e-3` 采样失败保留；实际 OAP 空间加密的单点 RF 差约 1.785%、扩大窗口的中间模型对照约 7.23% 及其适用限制，也不改写为通过。不是将真实反射、传播方向、有限性、功率、CPU/GPU、Gram 或仪器闭合门一起降低。

源积分 GH3→5、GH5→7 及波长独立留出点仍按原 `2e-5` 检查。未通过也可输出**明确标记未收敛的工程参考谱和近似拟合**，不得改称科学资格或实验精度。此次不等待真实源参数，继续已批准的名义铝镜、名义玻璃、源尺寸约束高斯分布和理想接收端。

## 模型、光场与坐标

- 科学模型为 `oap_real_reflection_field_20261021_v1/geometry_05/real_reflection.zmx`，SHA256 `1f5f50d90fe26dcc90253b4a5b7c08908718891e5a14ca872a1e2d572c08eebc`。保留真实 D1 mm 圆孔、OAP 203.2 mm 有效焦距和既有物理窗口/入射角，空参考面移动后的源参考距离为 183.2 mm。
- 每个响应节点和独立留出波长均通过原生 POP 产生中心源双偏振复场；93 个波长、186 个偏振算例。200/400/600 nm 六个锚点仅复用**同一最终 geometry_05** 的字节验证过的 N1024 原生 ZBF，不复用旧反演值或旧 Gram。
- 输入计算窗 0.6 mm、下游 3.2 mm、原生网格 1024；圆孔边缘保持原 8×8 面积权重和复场重采样，不对损失重新归一。运行同时保存 `.zmx`、CFG、ZBF、每算例 `case.json`。
- 单次反射后原生带符号折射率的 +z 轴不能直接当实际前向轴。本次 RF 右手基底 `B = R_native @ diag(-1,+1,-1)`；原生横坐标 x 与 Ex 同时反号，方向使用 `-D * d_raw`，并保留原生平面矩阵与变换后的矩阵。
- 场映射保留纵向分量、角谱方向旋转、FINUFFT 与 exp(-iωt) 约定；不另外拟合转向角或波前。每个波长用原生 chief 与解析真实反射/折射中心核对，位置误差门 `1e-9 mm`、carrier 门 `1e-11`。这是中心/代数闭合；不是已经认证所有离轴 POP 场的完整三维坐标资格。
- 512×512、1.6 mm 场进入现有 Python 空间前向模型；扩展源各模式为名义光线/Jones 加局部平移不变衍射近似，非每个源点重新执行完整 Zemax POP。保留该近似限制。

## 全谱与反演流程

实际节点计划由 `initial_plan.json` 的 5 nm 间隔、199–601 nm 支持、200/400/600 锚点和 8 个独立留出点决定，共 93 波长；`config.json` 中继承的 `native_knots_step_nm=2.5` 不是本次实际调度间隔，不应据此误报节点数。波长插值只作用在去除中心膜系因子和相位后的 raw Gram/参考功率，**不插值复场**。

每波长 GH3/GH5，三个锚点另加 GH7，共 189 组节点；名义源 FWHM 100×180 μm，独立高斯、双偏振各 0.5，不是实测 ensemble。5 个直径 200 μm ROI，中心和 ±250 μm 十字，NA 0.0125；输出 5×20001、200–600 nm、0.02 nm。内部 200147 点、0.002 nm，ILS FWHM 0.02 nm；样品与独立参考分别乘电子权重、滤波与采样后再作比值，不省略 ILS。

反演继续原七参数、13 返回路径 TMM、局部楔角与均匀圆 ROI 平均。不是每个候选都重跑完整空间源模型。参数范围 `[95,105] μm`、βx/βy 各 ±0.05°、四膜厚 `[20,40]/[1,20]/[30,50]/[30,50] nm`。seed `2026102101`；56 个新均匀候选，三个边界分数模板各扫 501 腔长，DE 40 代 vectorized/deferred、无 polish，局部最多 100 nfev。

网页后续入口已追加七参数独立上下限编辑，默认仍为上列范围；新任务的初始化、腔长扫描、DE和局部拟合共同使用用户提交范围。见[[05_CodeNotes/Optical_Web_Cloud_OAP_8769_20261021]]。本段记录的是本历史批次实际范围，不随网页修改而追溯改变；扩大搜索域不是精度/唯一性认证。

只提供新观测谱、独立参考通道校准和已知材料/ROI/几何/仪器响应；不供样品 raw/Gram、生成未知参数或上一恢复值作为初值。独立反演进程不读取前向 `config.json` 的生成参数，结果封存哈希后，本地只读后处理才作后验参数比较。DE 预算退出与局部停止要如实分别记录；有限搜索不证明唯一性。

## 执行环境、保存与复现

仓库根工作目录。代码全部保存在 `work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/`；输入、原生输出、冻结依赖、部署包及回执保存在对应 `work/04_results_and_datasets/`。

原生光学使用既有 Windows Python3.12.4/pythonnet 与 OpticStudio2024R1。本地场映射原环境缺 FINUFFT 的首次失败保留；独立创建 `work/06_environment/oap_frame_map_20261021_v1/`，继承 Anaconda 系统包，仅新增 FINUFFT2.5.1，不修改原生或全局环境。

云主机稳定别名 `GPU-cloud4090`，实际主机 `cvm-para-ubuntu-20261020195904`、RTX4090 UUID `GPU-02ebce16-ed3c-d8c7-f158-7ba133a7b389`。数据盘 `/mnt/stack_simu_data` UUID `f6a39a1f-2c71-43c1-af42-23c865183f5d`。沿用已经实际核对的旧 GPU venv，不重装：Python3.10.12/NumPy1.26.4/SciPy1.13.1/CuPy13.6.0/FINUFFT与cuFINUFFT2.5.1。共享 GPU 锁、tmux 独立会话 `oap-fullband-20261021`、软预算3300秒/硬限3500秒，唯一副本。

本次连续本地等待起点 10:17、最迟 11:17；重连不重置。GPU 块时间独立计时。没有取消旧任务、自动关机、释放实例或删除旧结果。旧一次性 `06-15-oap` 保持 PAUSED，不新建周期任务。

实际入口如下（均拒绝覆盖已有一次性输出；复现请在新版本/新记录名下执行，不重启运行中的任务）：

```powershell
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/init_run.py
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/build_ports.py
& 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe' -B -X utf8 -u work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/native_series.py --run-id native_run01 --budget 2500
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/prepare_mapping_env.py
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/cloud_ops.py deploy
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 -u work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/pack_watch_v2.py --native native_run01 --record pack_run01 --upload
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/cloud_ops.py status
```

`pack_watch.py --record pack_smoke_01 --limit 1` 实际处理了当时整批15个可用波长后退出，并非仅一个；v2 验证并上传这批不可变结果后继续新增波长，没有覆盖。缺包失败、smoke 与正式版本均保存。远端运行前 `deployment_01.json`/包内 SHA 清单冻结代码和依赖，代码修改须新版本，不能热改当前远端或原生生产源码。

### 原生状态写入失败与独立恢复

`native_run01` 已完成179个原生算例（最后594nm x的 `case.json` 已成功保存），但把 `series.tmp` 替换为 `series.json` 时出现 `PermissionError [WinError 5]`，原进程退出1；finally随后成功保存完整错误台账。文件访问拒绝是已知直接原因，具体占用句柄来源没有确认，不能将其归因于光学模型或CUDA。映射进程收到该失败也退出1，89份已提交新场保留。

确认两个本地进程退出后，另存 `native_series_v2.py`，验证全部179个已完成算例的原生ZBF哈希，只补7个缺失算例到 `native_resume02`；原始光学源码、配置、源与物理面不改。新状态写入最多1秒有界重试，原失败台账不改。`pack_watch_v3.py` 合并两原生目录，验证既有上传回执，跳过已提交89波长，再写 `pack_resume02`；云端原worker继续计算，没有热改、重启或复制GPU任务。整体本地等待仍最迟11:17，不重置起点。

```powershell
& 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe' -B -X utf8 -u work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/native_series_v2.py --run-id native_resume02 --budget 180
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 -u work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/pack_watch_v3.py --native native_resume02 --record pack_resume02 --upload
```

恢复入口只适用于这次精确失败状态，不是通用任意续算；拒绝不一致哈希或没有已确认上传回执的缓存，不能忽略未知提交状态直接重复。

映射v3随后在第90份场已确认上传后，因初始化回执循环的 `receipt` 路径变量覆盖原状态字典而报 WindowsPath JSON 序列化错误；这是本地恢复脚本自身的记录逻辑错误，非光学结果或云GPU错误，退出1和控制台日志保留。独立v4改用一次性成功回执索引，核对并跳过两次运行已经确认的90份场，只补最后3波长，`pack_resume03/pack_state.json` 实际93波长全部完成、退出0。云端原worker仍未重启或热改。

```powershell
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 -u work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/pack_watch_v4.py --native native_resume02 --record pack_resume03 --upload
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/audit_delivery_v3.py --name delivery_01
```

`audit_delivery_v2.py` 为中间未执行入口，最终用v3选择实际完整恢复台账。`native_resume02` 原生补算81.172秒、退出0；关闭自有原生实例时控制台仍有 `FRU__delta_init(): Attempt to start when running!` 信息，字段导出的原生分析messages为空，不能把关闭信息隐去，也不能据此抹去完整数组的实际读回结果。

## 相关记录

- [最终反射与光场控制](OAP_Real_Reflection_Field_Validation_20261021.md)
- [旧光路问题诊断](../06_Issues/OAP_Virtual_Propagation_Diagnosis_20261021.md)
- [旧近似反演，仅用于流程追溯](Commercial_Spectrum_Inverse_20261021.md)
- [分析代码逐文件索引](../05_CodeNotes/Analysis_Code_Function_Index.md)

## 最终参数与谱残差（已实际执行）

反演结果封存哈希后才读取生成配置作下表评分；生成值不进入初值。最优起点 `[100,0,0,30,10.5,40,40]` 来自固定的边界中点模板和观测驱动腔长扫描，不是读取生成参数。

| 参数 | 生成值，仅后验评分 | 最优反演值 | 反演−生成 |
|---|---:|---:|---:|
| L / μm | 100 | 99.999950335484 | −0.049664516 nm |
| βx / ° | 0.0008 | 0.000808243229 | +8.2432292e−6° |
| βy / ° | 0.0006 | 0.000603315477 | +3.3154772e−6° |
| HSQ / nm | 30 | 30.005481215 | +0.005481215 |
| PSS / nm | 10 | 10.040246214 | +0.040246214 |
| SOC / nm | 40 | 39.983168228 | −0.016831772 |
| TiO₂ / nm | 40 | 39.993333176 | −0.006666824 |

全谱 RMSE `1.6472949564333477e-4`，最大绝对残差 `7.617340877876799e-4`。五ROI的RMSE依次为 C `2.21833028e-4`、X− `1.90900010e-4`、X+ `1.95801412e-4`、Y− `8.23748740e-5`、Y+ `7.00179589e-5`。残差明显非零；近似反演未包含完整空间/有限源耦合，不能只凭参数接近就消除模型误差。

DE达到40代预算，`success=false`；8个局部候选5个达到停止条件、3个达到预算。最优局部为xtol停止，nfev6/njev5，未触边界。单个固定seed与有限候选不是全局唯一性证明。反演共94.679秒，其中资格/初始化20.503秒、DE14.974秒、局部合计49.094秒；10201个前向候选，没有完整空间候选调用。

![修正OAP工程参考全谱、近似拟合与残差](../../work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/readback_02/inverse_spectra.png)

## 完整性、数值检查与未通过项目

- 最终186原生算例/93波长、372份上游与RF原生ZBF逐数组有限性/形状/波长/功率/哈希通过，六锚点确为同最终模型复用。真空波长最大读回差 `1.14e-13 nm`。全部93注册场为2偏振×2分量×512×512 complex128；原生chief与解析位置最大差 `4.593e-14 mm`、carrier差 `4.596e-16`，映射不支持的角谱能量最高 `6.887e-6`。原严格复场采样、窗口及完整离轴POP框架资格仍false。
- 全谱5×20001 float64，200–600 nm、步长0.02 nm；所有保存数组有限，raw样品功率非负/参考正，完整CSV与NPZ精确一致，`residual=predicted-observed`精确闭合。回收189组节点/完整NPZ及全部候选、初值总体、日志；校准与样品数据隔离记录保留。
- 新反演三非生成参数点CPU/GPU最大差 `1.277e-14`，标量TMM最大差 `4.441e-16`，Jacobian相对L2差 `4.407e-11`，实际通过。仅为实现一致性，不是完整空间物理资格。
- 最终GH5独立留出最大差 `1.950045266e-5`，在201.113 nm，**按原2e−5通过，接近界限**；GH3为 `2.658036032e-5` 未通过。未把GH3失败改成通过，也不把稀疏留出检查当任意波长的严格误差上界。
- GH3→5全带差 `4.663350142e-4`，未通过2e−5；GH5→7锚点差200/400/600 nm分别 `5.58744e-5 / 4.89074e-5 / 5.39085e-5`，均未通过，且未执行GH7全带。有限源积分仍未收敛，不是实测ensemble。

### 本地读回检查的单位修复

初版 `readback_01` 在额外增加的CPU探测器核对中，将原始电子计数的绝对舍入差错误地和无量纲谱比的1e−9门比较，断言失败；该失败及已封存结果保留，未改云端计算或求解器。独立 `readback_and_plot_v2.py` 同时报告计数绝对差40/80、逐点相对差 `1.0034e-15 / 9.8288e-16`，无量纲CPU/GPU谱比差 `8.882e-16`，仍按原1e−9谱比门通过，并额外要求计数相对误差<1e−12。不是将40/80个电子计数错误当成40/80反射率，也不是降低科学数值门。最终成功记录为 `readback_02`；绘图只读取保存数组，没有本地重算CPU光学模型。

## 最终产物、时间与复现说明

云端同一时钟10:32:48.468651启动、11:11:21.965210结束、退出0，约38分33.50秒，含等待新原生场、独立核对、节点、重建与反演；没有Slurm排队或第二GPU副本。新环境元数据和完整pip freeze已存 `environment_01`，原生Windows进程/云主机时钟不混用来计算排队时间。全部处理与交付在本地原等待截止11:17前完成，没有擅自关闭或释放实例。

- 全谱 `collection_20261021_111120/output/fullband_job_stream01/fullband_GH5.npz`，SHA256 `e1d0efb72eb333c9a9605559caddd56ae3fa29435b5721c35bd95d603f7a6646`；同目录GH3、CSV、全谱检查报告。
- 反演 `collection_20261021_111120/output/inverse_run01/`：manifest、qualification、initialization、global、local_candidates、summary和joint_spectra；完整谱/候选/源隔离与日志均已本地回收。回收包SHA256 `7193f1ae6c5ca877b2b5b19d413c77484ea72ae645a7327d31de68a6a8bdf08b`。
- `delivery_01/delivery_manifest.json`：原生数组/功率/波长、所有场和源哈希、小型源/连接器/科学ZMX/原始reader冻结，原冻结源码未变；中间失败未删除。
- `readback_02/`：readback.json、frozen_inverse_outputs.json、fitted_spectra.csv、inverse_spectra.png与figure_sources.json。初版失败`readback_01`保留。

```powershell
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/cloud_ops.py collect
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/readback_and_plot_v2.py --collection work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/collection_20261021_111120 --name readback_02
```

这些是实际执行记录，不可覆盖原记录直接重跑。原生和恢复入口依赖完整项目、已保存原始模型/六锚点ZBF、安装的ZOS-API/材料目录；CUDA运行依赖冻结snapshot与记录环境。再次全谱计算应新建独立运行/输出/远端目录，更新固定launch根与唯一会话名和新的等待授权时间；已生成的port/frozen依赖可直接留存复用，不原样执行会独占创建文件的init/build入口。完整代码在本地保存不意味着能脱离这些输入/软件重现，更不意味着原严格采样资格通过。

GPU技能在本轮落实为同主机身份/盘UUID核查、单副本有界运行、实际CPU/GPU核对、冻结代码和完整回收；无量纲闭合/物理门未因用户放宽继续计算而降低。

最终交付封存入口 `seal_handoff.py --collection work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/collection_20261021_111120`，核全部189回收节点的完整NPZ/输入哈希/有限性/功率/Gram闭合，并在 `handoff_01` 保存包含后续只读恢复/审计辅助的最终小型源码副本与本页/索引/sources/log哈希。不更改先前冻结的运行包。
