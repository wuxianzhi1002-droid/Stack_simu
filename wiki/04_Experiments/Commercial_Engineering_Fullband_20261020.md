---
type: experiment
status: draft
created: 2026-10-20
updated: 2026-10-20
sources:
  - ../../work/02_analysis_code/commercial_optical_train_fullband_20261020_v2/
  - ../../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v2/
tags: [OAP, EQ99X, POP, engineering-reference, partial-validation]
---

# 新商用光路工程参考全谱：有限源版本

## 当前结论与用户确认

### 21:58更新：五ROI全谱已完成回收；有限源收敛未通过

`fullband_20261020_2158_utf8`实际退出0，重建阶段约16秒（含初始化/读写，未重算189节点）。200–600nm、0.02nm、五ROI各20001点、GH3/GH5严格ILS连续谱与全部原始功率/节点Gram/日志已保存本地。[CSV](../../work/04_results_and_datasets/commercial_optical_train_cloud_20261020_v5/fullband_20261020_2158_utf8_collection/output/fullband_job_fullband_20261020_2158_utf8/spectrum.csv)、[GH5 NPZ](../../work/04_results_and_datasets/commercial_optical_train_cloud_20261020_v5/fullband_20261020_2158_utf8_collection/output/fullband_job_fullband_20261020_2158_utf8/fullband_GH5.npz)、[完整验证JSON](../../work/04_results_and_datasets/commercial_optical_train_cloud_20261020_v5/fullband_20261020_2158_utf8_readback.json)。

完整数组/schema/dtype/有限性/正参考功率/样品参考比闭合和CSV逐值读回通过；八个独立波长GH5最大差8.61405564452078e-6＜原2e-5。新4090实际400nm单点及本地完整读回通过，CPU/GPU差1.8707257964933888e-14。旧自动工作流的单点成功后，原全谱因ASCII读取中文JSON退出1；独立UTF8启动层修复，原代码/输入/门槛不动，失败和两个回执均保留。

**不能称有限源科学收敛通过**：GH3→5全带差4.6292406797027175e-4；GH5→7在200/400/600nm三锚点分别8.949e-5、4.961e-5、3.738e-5，均超过2e-5，且GH7全带未齐。`finite_source_convergence_pass=false`及整体科学资格false；这是工程参考前向谱，不是实验精度/真实材料验证或反演唯一性认证。[完整复现、参数、异常与图](../05_CodeNotes/Commercial_Fullband_Cloud_Reproduction_20261020.md)。此前等待/PENDING状态均为历史，本轮GPU已释放，未中断其他任务。

### 20:47更新：云端任务已创建，等待现有仿真结束

实际运行号`20261020_2048`，tmux会话`commercial-20261020_2048`，已确认启动并存活。当前另一项仿真监督进程16771/GPU子进程16780正在使用4090，故本任务状态`WAITING_FOR_EXISTING_GPU`，不抢占、不取消、不并发。结束后自动串行400nm单点→完整数组门禁→连续谱重建；失败即停。完整独立环境安装/依赖/pip检查与freeze通过，但**本任务当前尚未新GPU开算，不能宣称云单点或连续谱已完成**。[实际回执](../../work/04_results_and_datasets/commercial_optical_train_cloud_20261020_v5/workflow_20261020_2048_confirmed.json)、[查询命令/代码/输出路径](../05_CodeNotes/Commercial_Fullband_Cloud_Reproduction_20261020.md)。等待与组合计算各最多1h，不重复提交。

### 20:35更新：转直连云主机，原189节点完整核验通过

用户已要求新任务用`GPU-cloud4090`并明确启动仿真。原1718321的189组节点已完整回收到本地并逐数组/输入SHA/功率与Gram闭合核验通过；93λ元数据亦通过。旧控制器DOWN时终态不能确认，**不把过时PENDING/RUNNING记录当最新状态**，原job未取消/重提。完整连续谱此前没有生成；云端仅单点校验+新全谱重建，不重复189组。

当前新实例4090/驱动525.105.17/Ubuntu Python3.10.12，20GB新盘UUID f6a39a1f-2c71-43c1-af42-23c865183f5d已实核挂载、19GB可用；拒绝重复格式化。503MB/517成员本地包已读回通过，上传独立v5持久目录；云单点、全谱、GH7全带有限源资格分别检查，不据旧5090单点替代。[本地v5入口](../../work/02_analysis_code/commercial_optical_train_cloud_20261020_v5/)、[原始证据](../../work/04_results_and_datasets/commercial_optical_train_cloud_20261020_v5/)、[完整复现与失败记录](../05_CodeNotes/Commercial_Fullband_Cloud_Reproduction_20261020.md)。下述16时排队为历史快照。

### 16时更新：scxm685单点通过，全谱首块已提交

**全谱首块真实回执1718321已取得**：[batch_submission_001.json](../../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v4_scxm685/batch_submission_001.json)，gpu_5090/scxm685、1GPU/8CPU/1h、3180秒计算软预算，93λ共189个λ/GH组，FINALIZE=0。最新只读复核：sacct提交时间**16:27:19**，当前**PENDING(Priority)**、Start未知；没有第二等待副本，不据远期试提交时间宣称长久排队。提交前再次核旧1718308终态、完整本地smoke数组hash、账户队列空、原code/新bootstrap/环境/189输入文件hash及精确batch test-only通过。1718320是干跑编号，不是实际job。首次状态SSH255保留为UNKNOWN，随后查询成功，未重提。

新账号真实作业 **1718308 COMPLETED(0:0)**：16:17:01提交、16:17:04开始、16:18:48结束，**排队3秒、运行104秒**。RTX5090/单可见GPU、独立环境/计算节点路径通过；完整NPZ/设备/环境/日志已回收，本地`smoke_readback_1718308.json pass=true`。400nm/GH3五ROI比值CPU/GPU差`1.8596235662471372e-14`、归一化Gram差`1.4488410471359344e-14`、仪器差`8.326672684688674e-16`。这是新环境单点资格，不是全谱或实验精度。

随后按既定全谱任务上传已准备的93λ数据：189个显式输入文件，单tar1512376320B，源字段/元数据按v2原hash不变，未重算光场。上传返回0、远端tar总hash通过，解包超过首次120s本地查询时限；16:24:54实查原tar仍活跃，16:25:59确认原解包完成且无tar进程，保留UNKNOWN记录、没有重叠解包/重新传输。正式提交前完整189文件逐项hash全部通过；不是凭目录存在就开算。

实际结果根固定在本v4目录`output/`：`output/job_JOB/device.json`与environment.txt是设备/环境，`output/node_cache/<输入key>/node_job_JOB.npz`和complete.json保存原始五ROI Gram/功率，`output/continuation_JOB.json`保存完成/失败/软预算状态；不是每job另建一份全cache。完整连续谱只会在后续具备所有节点并明确FINALIZE时生成，当前不称已完成全谱。每块终态后先回收并核全部NPZ/continuation，再独立回执续块，禁止并行重复。

用户要求按更新的GPU技能再次提交，并明确“集群是什么就用什么”。本轮选择`Paratera-scxm685/scxm685@BSCC-N56R5`，不切回旧账号。实查控制器mgt01 UP，实际分区为`gpu_5090/hp_5090/gpu_4090/hp_4090`，不是NC-N50R5的字面`gpu`。公共5090/4090有界test-only返回0，HP两者拒绝；试提交编号1718241/1718242不是实际作业，2038/2079的异常远期估计不作为排队预测。技能中旧分区/模块默认不能代替新集群实查，本轮用户确认允许使用实际分区。

新独立版本：[v4本地代码](../../work/02_analysis_code/commercial_optical_train_fullband_20261020_v4_scxm685/)，[执行证据](../../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v4_scxm685/)，[复现说明](../05_CodeNotes/Commercial_Fullband_Scxm685_Reproduction_20261020.md)。`/data/run01/scxm685`个人工作区显示300GB，home及vast个人配额均约1GB；没有按vast整盘87TB空闲值当个人配额。miniforge3/25.11.0-1实际Python3.12.12与cuda/12.8可用。独立约316.8MB离线包41文件、44归档成员逐字节读回及全部远端hash通过；科学8文件与已通过v3逐字相同，保留原科学guard/输入/CPU参考，不借用旧账号环境。初稿归档/清单保留，最终清单正确提升用于回执，未热改运行代码。

原共享盘venv的本地安装等待600秒超时、远端终态未确认，保留且不使用。独立fastenv_v2在临时盘安装固定依赖/核pip及导入，再打单tar回工作区、另临时目录解包核freeze/导入实际通过；安装退出0。实际环境tar622202880B/SHA256 `fe2d4eeecfcbc4fe1dcbbbd6da0a7ba344eb979bec4a23f292856ce3b85a688c`，新GPU作业在自身临时盘展开同包且版本比较通过；原冻结code未改，附加三脚本有独立hash。ready查询SSH255与早前两连接超时均保留为UNKNOWN，不当成GPU忙/数值失败。本轮连续等待起点保守取15:56、截止16:56，重连/换安装进程不重置；没有新定时器或后台跟进承诺。

上一作业 **277248已COMPLETED(0:0)**：2026-10-20 13:57:01提交、14:36:11开始、14:38:33结束，排队39分10秒、运行2分22秒。原始NPZ/设备/日志已完整回收到[v3终态归档](../../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v3_scvk030/smoke_job_277248/)，本地读回全部数组形状/dtype/有限性、正参考功率和功率比闭合通过。400nm/GH3五ROI：CPU/GPU比值最大差`1.865174681370263e-14`、归一化Gram差`1.448841047136683e-14`、严格仪器差`8.326672684688674e-16`，均保持原门槛。RTX5090、恰好一个可见GPU；不是200–600nm全谱、有限源收敛或实验精度认证，也不能直接代替新账号环境资格。

以下13:57及更早账号/排队记录保留为历史，不代表当前状态。

### 最新执行规则：以后仅使用新账号gpu

13:57实际恢复提交：[新回执smoke_submission.json](../../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v3_scvk030/smoke_submission.json)为真实作业 **277248**，新账号gpu/n50r5，1GPU/8CPU/01:00:00。13:57:01提交，13:57:08实查`PENDING (Priority)`、Start未知，尚未运行；不把试提交号码或远期估计当实际排队时长。已确认提交前新账号队列空，未创建第二科学副本。

独立离线环境实际安装完成、pip check无破损，NumPy1.26.4/SciPy1.13.1/CuPy13.6.0/cuFINUFFT2.5.1/FINUFFT2.5.1导入通过、requirements与environment_02.txt哈希通过；八个离线wheel和三份新增运维文件hash均通过。新作业只使用offline_v2，不使用原在线venv。原在线安装会话尚未给出最终返回记录，保留日志与独立目录，不把它冒称成功/失败；当前无GPU数值结果、未启动正式全谱，也没有在此页承诺未经设置的后台定时跟进。

用户随后明确“以后都使用新账号的gpu分区”。已更新根AGENTS.md、GPU技能/运维参考/默认TOML/脚本模板及默认策略模块：`Paratera-scvk030`、`scvk030@NC-N50R5`、account=`n50r5`、partition=`gpu`，一个GPU/8CPU/一小时，无自动旧账号/旧四分区回退。旧四分区模块保留供历史调用，当前主helper已切新模块。8项无网络语义测试实际通过、技能格式与默认配置验证通过；测试中的123456是mock回执，不是真实作业。更新前8文件和更新后9文件源码ZIP/hash均保存于remote_resume同名results，旧快照读回完整。

新运行代码独立保存为`work/02_analysis_code/commercial_optical_train_fullband_20261020_v3_scvk030/`。v2的config/初始计划/model/单点/批次/重建源码逐字节复制，未改参数、物理或门槛；运行时仅SNAPSHOT定位变为新项目相对路径，剔除该常量与模块说明后的AST逐字等同。初次旧账号只读回收因网络超时失败，payload与stderr保留；新build_v2从早前本地77文件ZIP按冻结hash恢复7份依赖，无需旧账号在线，不关闭原guard。

新目录`/data/run01/scvk030/commercial_optical_train_fullband_20261020_v3_scvk030`已实际上传约24.6MB初始包，29项源码/输入hash全通过。包中只有400nm/GH3对照输入，93λ完整场仍在本地，正式上传/计算应等待新GPU对照通过。原生光场无需重算。

新环境第一版在线下载慢，原安装/日志保留，未修改运行中脚本；另设`.venv_gpu_offline_v2`，使用本地下载的8个Linux wheel/hash离线安装，原`.venv_gpu`不覆盖。依赖固定NumPy1.26.4/SciPy1.13.1/CuPy13.6.0/cuFINUFFT2.5.1/FINUFFT2.5.1/threadpoolctl3.6.0；实际成功与否以`environment_02_install.json`、ready和hash为准，不能把部署和模块import当GPU资格。

同资源`sbatch --test-only`已返回0、但无可调度空卡；其277239是试提交标识，未创建真实作业。调度器给出的2128年远期估计不作为可靠启动时间或百年排队结论。实际新作业只认`smoke_submission.json`中的有效回执，需环境就绪、唯一副本核查、终态回收并验算CPU/GPU后才正式全谱。

### 13:31“已恢复”后的账户核实

用户选择恢复远端后继续、不改CPU，并在13:29告知已恢复。只读核实发现SSH配置同时有原 `Paratera-scxl838`（scxl838@BSCC-N56R5）和新 `Paratera-scvk030`（scvk030@NC-N50R5）。首次旧路线超时，随后重试成功，控制器UP；这是连接瞬态，不能当账户恢复或GPU忙。没有修改SSH配置。

- 原账户：13:30关联MaxSubmit仍为0、队列空；四候选容量表显示5090可用55，但13:31实际同资源文件 `sbatch --test-only` 两公共仍报AssocMaxSubmitJobLimit，两HP仍账户/分区无效。原smoke部署15文件逐项hash全部一致、原1716673终态0:0。未真实提交。
- 新账户：身份scvk030、ln07、mgt05 UP、队列空，关联account=n50r5/MaxSubmit=16；只存在`gpu`分区，不存在此前四候选。缓存可调度空卡0；5个节点中3个ALLOCATED、1个MIXED+DRAIN、1个DOWN+DRAIN，不能把未分配但DRAIN的卡当可调度空闲。GPU具体型号尚未确认，也尚未通过新作业资源test-only。
- 新路径：`/data/home/scvk030`个人区仅1GB；`/data/run01/scvk030`显示300GB可用，`/ssd/home/scvk030`存在但未实测个人配额。原`/vast/scxl838`、环境与冻结snapshot路径不能套到新账户；未往新账户复制数据/环境，未新建作业。

已向用户确认：改用新账户的`gpu`分区，还是继续恢复原四分区账户。切换集群/资源集合不由“已恢复”自动推定；用户选择前不部署或提交，不以目录存在/MaxSubmit元数据冒称计算节点资格。

运维代码与全部命令/原始stdout/stderr：`work/02_analysis_code/commercial_fullband_remote_resume_20261020_v1/`及同名results。当前4个独立辅助文件只读检查，不改v2冻结科学代码、原始输入或门槛。

用户已允许使用普通铝镜、厂家尺寸约束的非相干高斯源和理想接收端先生成工程参考，并进一步明确“之后不用等待真实参数”。**不再以缺少真实参数作为等待条件。** 实测资料以后只作为独立模型更新，不追溯改写本版结果。

当前是全谱输入准备与单波长 CPU 控制阶段，**尚未产生连续五 ROI 光谱**。本页与[上一版三波长检查](Commercial_Optical_Train_20261020.md)分开保存；上一版不自动获得有限源或全谱资格。

09:47 输入实际验收完成：[preparation_audit_01/preparation_audit.json](../../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v2/preparation_audit_01/preparation_audit.json) `input_preparation_pass=true`。93个波长/186偏振全部导出，186份RF原生ZBF哈希重查通过；93份打包NPZ均为complex128、2×2×512×512、有限且非零，各阶源权重归一、中心几何与实际API一致、仪器20001点输出轴检查通过。24份Python语法解析通过；源ZIP实际77文件逐字节读回通过。这里只验收后续计算输入，**全谱、GPU闭合及有限源收敛仍为false**。

原生进程退出码0，最后导出后控制台出现 `FRU__delta_init(): Attempt to start when running!`；没有完整异常栈，原因未定位，不归为CUDA问题。原始逐case POP结果无分析消息，文件读回通过；额外观察保存在 `execution_observations.json`，不伪称完整控制台日志。新组合PowerShell入口仅语法检查，并未二次整套重跑。

2026-10-20 09:36 实际计算资源阻塞：公共 `gpu_5090/gpu_4090` 的 `sbatch --test-only` 均报 `AssocMaxSubmitJobLimit`，账户关联 `MaxSubmit=0`；HP 两分区均报账户/分区组合无效。队列为空。5090 缓存表虽显示39张可用卡，也不能绕过账户限制。本机显示 Intel UHD630，没有 NVIDIA GPU。没有创建真实新作业，没有把“未提交”写成“排队中”；上游为何设为0尚未确认，不能推断欠费。

## 固定工程模型

- 实际光路沿用上一版独立名义设计：EQ99X有效发光面 → #25-469 OAP → D1mm孔 → 45° #34-242取光片 → 楔形RF窗 → 玻璃侧 RF 复场。400nm只做一次机械对准，之后不逐波长重瞄。
- OAP普通铝镜为固定复折射率 `0.7+7i`（Python exp(-iωt)），不是商品增强DUV膜层。C79-80采用透明体材料目录值，未验证实际体吸收。内部源窗/灯泡相位忽略。
- 名义源为100×180µm FWHM独立二维高斯亮度，非相干、非截断，两个正交源偏振各权重0.5。Gauss–Hermite 3/5/7阶为确定积分，无随机种子、非实测ensemble。
- 每个响应节点及留出波长都实际执行中心x/y两偏振 ZOS-API POP。有限源的离轴模式采用局部平移不变复场传播近似，主光线/界面Jones采用名义几何计算；**不是每个离轴点完整原生POP**。离轴POP三维轴/完整衍射对照未完成，不因“无需真实参数”而赋予此项资格。`config.json`中“checked separately”表示拟单独检查的设计意图，不能解读为本次已经完成。
- 腔/接收仍保留二维TMM、13路径，气隙100µm、膜厚30/10/40/40nm、β=(0.0008°,0.0006°)、NA0.0125、五个D200µm ROI、中心基线500µm、N512/W1.6mm、pupil128×512与ROI24×96。
- 每个源模式使用自身载波与腔相位，先按概率累加原始样品/参考功率，再分别经过原源谱/QE/完整ILS后相除。不平均归一化谱，不把非相干模式复场相加。聚合Gram只进行代数等价的公共载波重相位，并检查闭合。
- 目标200–600nm/0.02nm共20001点。原仪器内部200147点、0.002nm步长、Gaussian ILS FWHM0.02nm，源谱仅采用现有EQ99X数字化名义表一次。并非绝对光子预算或商品整机预测。

## 已执行及未执行

原生初始计划为199–601nm范围内85个响应节点（5nm主间隔加200/400/600锚点）和8个独立谱留出，共93个波长/186偏振POP。目标加密计划2.5nm保留在配置，不把初始5nm自动称为已收敛；不插值复光场，只计划对载波/膜因子分离后的原始Gram进行光谱插值。

单波长400nm/GH3本地CPU参考实际完成，含18个源模式，约140.60秒。五ROI原始功率比分别为0.4862054280、0.4769575323、0.4939350505、0.4792066506、0.4921072597；这是无噪声指定名义模型的单点，不是全谱或实验精度。共享几何与新建腔的路径一致性检查通过。其GPU单点对照277248现已终态回收通过，详见本页16时更新；新账号v4另验。

输入完成后的权威读回记录为同名results中 `preparation_audit_01/preparation_audit.json`（只有实际生成且pass才有效）。全谱的独立留出、GH3→5→7、有限源空间加密和完整仪器CPU/GPU闭合仍未赋予资格；门槛保持2e-5和CPU/GPU 1e-8，不降低门槛。

![实际原生中心模式RF输入，不是连续光谱或有限源积分结果](../../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v2/preparation_audit_01/native_center_RF_fields.png)

## 本地材料与执行入口

代码：[commercial_optical_train_fullband_20261020_v2](../../work/02_analysis_code/commercial_optical_train_fullband_20261020_v2/)。逐文件状态见[分析代码索引](../05_CodeNotes/Analysis_Code_Function_Index.md)。

结果：[同名结果目录](../../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v2/)：

- `native_initial_01/`：每λ/偏振的原始OAP/RF/光阑ZBF、上下游ZMX、CFG、case.json与series.json。
- `packed_initial_01/`：实际RF复场NPZ、源模式权重/载波/Jones表与逐文件hash，不是全谱输出。
- `instrument_01/`：原仪器输入轴、源权重、ILS及CPU合成对照；`cpu_smoke_01/`：400nm/GH3原始Gram/功率/比值。
- `smoke_deployment.*`：已上传的单点GPU冻结包及hash。没有 `smoke_submission.json` 有效回执，也没有GPU结果。部署成功不等于数值运行成功。
- `smoke_v*_*.stdout/.stderr/.json`和`account_file_test_*`：所有接口失败和账户试提交原始证据。未删失败、未热改冻结科学文件。

仓库根目录，实际本轮入口：

```powershell
& work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe work/02_analysis_code/commercial_optical_train_fullband_20261020_v2/native_initial.py --output work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v2/native_initial_01
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/02_analysis_code/commercial_optical_train_fullband_20261020_v2/pack_fields.py --native work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v2/native_initial_01 --output work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v2/packed_initial_01 --watch
```

原生与打包已执行，原目录不可重用。新目录复现入口（已静态检查，**未把该新组合入口宣称为二次独立复现**）：

```powershell
powershell -NoProfile -File work/02_analysis_code/commercial_optical_train_fullband_20261020_v2/reproduce_preparation.ps1 -OutputRoot D:/temp/new_commercial_inputs_run01
```

这只重建输入及单点CPU参考，不是全谱入口。使用已安装Zemax2024R1、Python3.12.4、NumPy1.26.4、SciPy1.13.1、finufft2.4.1；不复制软件/环境/秘密，不覆盖原始结果。恢复远端账户后仍须单点GPU闭合、唯一一GPU一小时块、终态读回和全谱科学检查。改用本地CPU是另一执行选择，已向用户询问，不静默切换。
