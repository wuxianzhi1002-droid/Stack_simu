---
type: code_note
status: draft
created: 2026-10-20
updated: 2026-10-20
sources:
  - ../../work/02_analysis_code/commercial_optical_train_cloud_20261020_v5/
  - ../../work/04_results_and_datasets/commercial_optical_train_cloud_20261020_v5/
tags: [GPU, cloud, reproduction, engineering-reference]
---

# 商用全谱 v5：直连云主机复现与执行记录

> **2026-10-21新增基础几何问题：**已核原400nm入射场导出ZMX的OAP镜后为虚传播，后续面位于真实反射方向的反侧（主光线有向距离−50mm）。本页全谱“成功”指原模型数值生成/回收，不再可作为真实OAP光路验证；CPU/GPU闭合不能排除双方共享的建模错误。原数据/冻结代码保留，尚未修模重算，见[诊断证据](../06_Issues/OAP_Virtual_Propagation_Diagnosis_20261021.md)。

## 范围和当前状态

2026-10-21新增：[首次七参数反演结果](../04_Experiments/Commercial_Spectrum_Inverse_20261021.md)。原 GH5 谱不改，用独立近似 TMM 反演；实际退出0、约115秒，腔长单次偏差−0.00994nm、膜厚最大偏差0.03376nm，全谱RMSE1.644e-4。原有限源收敛仍未通过，非实验精度或唯一性；本页下文“未反演”仅描述2026-10-20生成任务。

### 21:58最终本轮状态：工程参考全谱已生成并完整回收

**`fullband_20261020_2158_utf8`实际退出0**，远端同一时钟记录21:58:03–21:58:19（完整阶段约16秒，含初始化/文件读写；不是189节点重算时间，也不是CPU/GPU提速倍率）。用户本轮要求本任务先用GPU时，旧占用任务已自然退出、GPU空闲；没有中断其他任务。

此前队列自动等待后，`smoke_20261020_2048`于21:38:00–21:38:38执行成功，模型计时36.532464367秒。原队列从20:47:29到单点启动约50分31秒；这属于本地等待流程，不是Slurm排队。完整NPZ已回收并在Windows再次逐数组验收，`smoke_20261020_2048_readback.json pass=true`：比值最大差1.8707257964933888e-14，归一化Gram差1.4543921622590652e-14，严格仪器差8.326672684688674e-16，均低于原门槛。

原工作流随后在全谱读取含中文的JSON时发生`UnicodeDecodeError: ascii`（21:38:40退出1），不是CUDA计算失败。完整异常栈/设备/环境/原退出码已回收至`fullband_20261020_2048_failure_v2/`；首次按“成功全谱目录存在”的回收入口返回非0，原部分归档保留。独立`run_utf8_v1.sh`仅设置`PYTHONUTF8=1`和`C.UTF-8`，保留原科学文件/SHA与原输入，确认旧job终态后用新运行号重启全谱，不重复smoke或189节点。

本地与远端资格JSON初次原始SHA不同，原因已完整复核为Windows CRLF/Linux LF；解析JSON及所有数值精确相等，换行规范化后字节亦相等，证据`qualification_serialization_reconciliation.json`。没有改写任一资格文件、忽略数组差异或降低门槛。

#### 产物与验证边界

- 本地终态目录：`work/04_results_and_datasets/commercial_optical_train_cloud_20261020_v5/fullband_20261020_2158_utf8_collection/`。
- 连续谱：其中`output/fullband_job_fullband_20261020_2158_utf8/spectrum.csv`及`fullband_GH3.npz`、`fullband_GH5.npz`、`fullband_report.json`；五ROI×20001点，200–600nm、0.02nm，严格ILS；每阶另存5×200147原始样品/参考功率和85个节点Gram。CSV逐值读回等同GH5 NPZ。
- `fullband_20261020_2158_utf8_readback.json`：所有数组shape/dtype/有限性、正参考功率、detected样品/参考比闭合为0、CSV读回通过；GH5八个独立波长最大差8.61405564452078e-6＜2e-5，GH3最大1.3030947173614527e-5亦通过。
- **有限源收敛明确未通过**：GH3→GH5全带最大差4.6292406797027175e-4；GH5→GH7三个原始比值锚点差分别8.948995250784852e-5（200nm）、4.960861084313262e-5（400nm）、3.737854441177024e-5（600nm），均高于2e-5。不是仅“GH7全带未计算”的信息缺失，已有锚点也显示阶数仍不足。保留`finite_source_convergence_pass=false`及整体科学资格false，不降低门槛。
- 本轮没有反演/全局或局部优化，不给出优化耗时、恢复精度或唯一性认证。该名义模型的完整工程参考谱已经生成，但不代表有限源收敛或真实整机/实验精度通过；后续需独立加密源积分验证。

GH5 NPZ SHA256 `3763abdf9e43d9d9c0146f10a1a63361fa51927e7fbe208a55bdfff952c92015`；GH3 NPZ SHA256 `a052077a91ea063992697afe052e51a8837121657a17a084cbf4147a5249bf87`。本地绘图仅重读这些保存数组，使用`D:/Users/wuxianzhi/anaconda3/python.exe`（NumPy1.26.4/Matplotlib3.8.4），不执行CPU光学模型；bundled Python缺matplotlib的初次失败保留，未修改全局环境。

![工程参考全谱与局部细节：有限源收敛尚未通过](../../work/04_results_and_datasets/commercial_optical_train_cloud_20261020_v5/fullband_figure_01/fullband_GH5_engineering_reference.png)

下方20:47等待记录为历史，当前本轮重建已结束，未创建新跟进自动化；云主机供其他仿真后续使用，不擅自关机/释放共享实例。

### 20:47真实启动回执：当前等待现有GPU任务

20:50交付检查：4个实际bash工作流文件`bash -n`全部通过；完整环境中CuPy13.6.0、cuFINUFFT2.5.1与cuBLAS/cuSOLVER模块导入通过（仅导入，不执行物理模型）。一次本地PowerShell变量展开使语法检查命令误传空文件名，原失败回执保留；固定显式文件列表后验证通过，不属于工作流源码语法错误。`local_source_inventory_20261020_2048.json`记录本地44文件SHA/全部Python AST/逐文件分析索引检查通过。新GPU科学资格仍待实际smoke，不用导入成功冒充。

运行号`20261020_2048`，tmux会话`commercial-20261020_2048`已真实创建，`workflow_20261020_2048_confirmed.json`与后续`workflow_confirmed_status_*`复核存活。远端报告启动时间20:47:29（服务器钟比本机约快27秒，不能把这个差当作排队时间）。当前`WAITING_FOR_EXISTING_GPU pid=16771`；该监督进程的GPU子进程16780正在运行另一项仿真。**本任务尚未进行新GPU光学计算，不冒称全谱已经完成或新云单点已通过。**没有终止或改变现有进程。

当前实际入口是冻结的`wait_and_compute.sh`→`compute_pipeline.sh`→`run_wrapper_v4.sh/run_cloud_v4.sh`。等待既有监督进程退出（而不抢它逐case间的空隙）且GPU无计算进程后取得共享锁，再串行执行：`smoke_20261020_2048`→完整NPZ/CPU参考门禁→`fullband_20261020_2048`。CPU门禁只机械改导入与参考路径，数学AST与已用v4门禁完全一致，原CPU参考字节hash未改；任一阶段失败即停并保留产物。

队列等待最多3600秒，实际GPU组合计算另有3600秒硬上限；不是定期自动化、不会反复重提。原job和其他用户会话保持不动。工作流源码包SHA256 `2dbaf99dcf70ea2e2d88cf66a5256b852072f40df4d1a5cdd9d9f520f184bfb1`；完整环境v2安装退出0/pip check通过，实际freeze SHA256 `599454de3f91075d668397ed4bb35b6b2f9a949881dfccbf58d8fda7b1c7f764`。

远端状态入口：项目根`workflows/20261020_2048.state`、`.started`、`.compute_started`、`.stdout`、`.stderr`、`.exit`。子阶段保留`logs/smoke_20261020_2048.*`及`logs/fullband_20261020_2048.*`，设备/环境/NPZ在`output/job_<运行号>/`，连续谱在`output/fullband_job_fullband_20261020_2048/`。不要因暂时没有`.exit`而重复创建任务。

```powershell
ssh -F C:\Users\wuxianzhi\paratera_config GPU-cloud4090 "cd /mnt/stack_simu_data/STACK_simu/commercial_optical_train_cloud_20261020_v5; cat workflows/20261020_2048.state; test ! -f workflows/20261020_2048.exit || cat workflows/20261020_2048.exit"
```

用户2026-10-20指定新任务使用云主机、旧远程运行任务保持不动，随后明确要求“启动仿真”。这里仅处理商用光路连续谱，不混入另一任务的原阶段2共150组有限源计算。

本地代码：`work/02_analysis_code/commercial_optical_train_cloud_20261020_v5/`。结果和全部原始连接/安装/启动流：同名`work/04_results_and_datasets/`。主机为`GPU-cloud4090`别名当前指向的`ubuntu@36.103.199.179:22`，不是Slurm目标。

### 已实际通过

- 原1718321完成节点快照回收：478个显式归档成员、11,634,878B，归档SHA256 `d7d51b6a088b2198484a6841c9aa285a3a8adf75ab43d54a34a7c381390c3ddf`。`nodes_readback.json`完整读回189份NPZ、93份元数据、精确输入key/代码/配置/文件SHA、float64/complex128、形状、有限性、正参考功率、比值与Gram重相位闭合均通过。**原job终态仍未可靠确认，不把节点完成写成调度终态完成。**不重算189组，不给新反演提供初值。
- 云端入口与原科学入口的数学AST等价：`mechanical_port_audit.json`。仅变更直接云运行上下文、导入位置、原前向代码清单位置。原forward指纹`a5b95dd7b7b1535c985516ba0351e2b9c2e1974cd73fd101c4ee29b383bfdc99`与新云入口冻结分别保留，不伪造Slurm环境变量或改写缓存key。
- 离线包`deployment_cloud_v5_01.tar`：502,999,040B、517成员全部逐字节读回，SHA256 `a7183050fe29622c035630caceaff331eba8482f7c1d256e36de6915042dac31`。包含93份元数据/189节点缓存、原400nm CPU控制、原生400nm场、仪器、7个冻结依赖和精确cp310 wheels。未重复上传1.5GB全部原生场；重建仅需要已核验的Gram缓存与元数据。
- 20:32后公钥连接恢复；实际实例`cvm-para-ubuntu-20261020195904`，RTX4090 UUID `GPU-02ebce16-ed3c-d8c7-f158-7ba133a7b389`，驱动525.105.17，23028MiB，Python3.10.12；初始无GPU计算进程。系统CUDA是11.8，不冒用旧云CUDA12.8环境。
- 新盘用户明确授权后，在保护检查期间已由另一准备流程挂载；本流程拒绝重复格式化（退出2，证据保留）。随后`adopt_mounted_disk.py`核实20GiB `/dev/vdb`、ext4、UUID `f6a39a1f-2c71-43c1-af42-23c865183f5d`、挂载`/mnt/stack_simu_data`、19GB可用及本项目可写目录。原UUID `512de354-80a6-49bc-a0a5-751e7167721b`不在当前机上，本流程没有重格式化原盘。

### 不应混淆的历史失败

- 初次节点回收因Windows命令行过长WinError206，在SSH启动前失败；原脚本/零字节归档保留，v2用stdin传显式路径列表完成回收。
- 旧集群控制器DOWN、实时队列查询超时；旧1718321的continuation为189/189、无failed、数值阶段1797.10秒、`full_spectrum_generated=false`。会计RUNNING记录可能滞后，未取消/重提旧job。
- 新云20:20曾连接成功，之后直连和本地HTTP CONNECT均未收到有效SSH响应；20:32恢复。不能由timeout反推欠费、关机、GPU忙或公钥错误。
- `HostKeyAlias`导致的初次主机校验问题已独立解决：当前IP的已信任ed25519公钥与远端握手一致，追加同一公钥的`gpu-cloud4090`条目；未关闭主机校验、未读取私钥内容。

## 科学参数与门槛

200–600nm、0.02nm输出、5×20001，内部0.002nm、严格Gaussian ILS FWHM0.02nm；固定空间/ROI/薄膜/倾角沿用v4。EQ99X厂家尺寸约束的非相干高斯名义源，100×180µm FWHM、两偏振各0.5；不是实测ensemble。确定性GH，无随机噪声/搜索种子。原93λ提供GH3/5完整节点与GH7三个锚点，共189组。

CPU/GPU比值与归一化Gram门槛1e-8、严格仪器1e-9、Gram/功率闭合1e-10、独立光谱holdout门槛2e-5；不降门槛。GH7只有200/400/600nm时，**不能称完整有限源收敛通过**。工程参考不代表真实DUV镀膜、整机或实验精度。

## 环境与执行入口

20:37第一环境离线安装/pip check与freeze成功。启动前静态检查发现原`NotAKnotSpline`使用`xp.linalg.solve`，还需要cuBLAS/cuSOLVER/cuSPARSE，因此在第一次GPU数值运行前准备**独立.venv_gpu_v2与run_cloud_v3.sh/run_wrapper_v3.sh**。补充依赖为cuBLAS12.0.2.224、cuSOLVER11.4.3.1、cuSPARSE12.0.1.140、nvJitLink12.0.140；pip无约束下载的nvJitLink12.9轮保留但不部署。原环境、科学8文件、全部门槛不变；新增运维`operations_v2.sha256`/环境`environment_v2.sha256`与原code.sha256分别核验，不能把安装完成当科学闭合。

`linalg_ops.py`保存独立环境安装与早期单阶段启动入口，**实际提交最终使用launch_workflow.py的单一顺序工作流**；回收仍可用`deploy_and_launch.py collect`。初次补包构建在下载未结束时因manifest尚不存在而停止，未进入远端；后续待全部依赖回执成功才构建。当前用户重新明确启动，本轮连续本地等待起点保守取20:32、截止21:32，重连/安装不重置；到时保留远端任务，不自动取消或后台新定时器。

远端项目根：`/mnt/stack_simu_data/STACK_simu/commercial_optical_train_cloud_20261020_v5`。

NumPy1.26.4、SciPy1.13.1、CuPy13.6.0/cuda12x、cuFINUFFT2.5.1、FINUFFT2.5.1、threadpoolctl3.6.0与原版本相同，Python ABI换为cp310。当前机仅系统CUDA11.8，因此独立venv使用精确CUDA12.0用户态runtime/nvrtc/nvcc与cuFFT wheels；不修改系统驱动或`/usr/local/cuda`。官方说明CUDA12.x可在满足最低版本的525驱动上有限兼容，PTX有额外限制，**实际资格仍须本机smoke读回**：[NVIDIA兼容说明](https://docs.nvidia.com/deploy/cuda-compatibility/minor-version-compatibility.html)、[cuFINUFFT安装要求](https://finufft.readthedocs.io/en/latest/install_gpu.html)。

`deploy_and_launch.py`的`deploy/install/smoke/finalize/status/collect`显式动作每次记录命令/时间/真实返回码。首个离线包不覆盖，运维补充`operations_overlay_01/overlay.tar`独立SHA。`finish_environment.py`冻结实际pip环境；`run_cloud_v2.sh`同时核原科学/新增运维/输入/环境清单，并持有共享GPU锁、检查无现存GPU进程。所有计算在tmux中运行，单GPU、每阶段硬上限3600秒；不并发重复。未知回执先核查，不能直接重复执行创建、上传、初始化或启动。

本地执行示例（在仓库根，使用本机带NumPy的Python）：

```powershell
python work/02_analysis_code/commercial_optical_train_cloud_20261020_v5/deploy_and_launch.py status
python work/02_analysis_code/commercial_optical_train_cloud_20261020_v5/deploy_and_launch.py smoke --run-id smoke_YYYYMMDD_HHMMSS
python work/02_analysis_code/commercial_optical_train_cloud_20261020_v5/deploy_and_launch.py collect --run-id smoke_YYYYMMDD_HHMMSS
```

部署、安装、初始化是一次性入口，已有回执时不要直接重跑。`finalize`要求本地完整smoke读回通过后才把同一资格JSON上传到`qualification.json`；只存在smoke文件不等于通过。

## 相关入口

- [实际源—OAP原生Zemax模型与3D布局图](Zemax_Native_OAP_Visualization_20261021.md)：2026-10-21直接读取原400nm ZMX，原入瞳和扩展入瞳观察副本分开；不是自绘网格或拟合图，不改变原全谱资格边界。

- [主实验记录](../04_Experiments/Commercial_Engineering_Fullband_20261020.md)
- [原v4复现](Commercial_Fullband_Scxm685_Reproduction_20261020.md)
- [逐文件索引](Analysis_Code_Function_Index.md)
