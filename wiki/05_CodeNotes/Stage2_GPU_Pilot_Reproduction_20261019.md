---
type: code_note
status: draft
created: 2026-10-19
updated: 2026-10-19
sources:
  - ../../work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v1/
  - ../../work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v1/
tags: [stage2, GPU-pilot, fixed-receiver, raw-power, not-fullband-qualified]
---

# 阶段2 GPU先导：部署、切换与本地读回

## 一句话结论

19:27最新：新v2/job1714087已13:54:06 COMPLETED0:0（3分44秒），完整包/本地verify_pilot及精确输入-设备-来源审计实际6/6通过，RTX5090、旧场Gram最大差6.106226635438361e-16。仅两个锚点×三波长有效理想端口先导，不是全谱/模式数/真实OAP/生产资格；旧v1失败完整保留。用户要求只等待输出，定时跟进0-6已删除，本轮未再提交作业。[结果、数据与复现](../04_Experiments/Stage2_GPU_Pilot_Results_20261019.md)，以下旧RUNNING/PENDING/UNKNOWN为历史。

13:08最新：1714013已12:51:07 FAILED1:0/2分46秒，完整30720字节包/环境失败读回为cudaErrorNoDevice，0科学点/无闭合，不是科学门槛失败。原verify_pilot因缺报告实际拒绝，完整失败/hash保留。独立v2设备探针、原物理核/输入不变，8本地测试/14部署hash通过；运维v4唯一提交1714087，13:07:37提交，sacct/squeue当前PENDING(Priority)。新回执在pilot_v2/submission_pilot_001.json，不再重提v1。临时避开失败分配节点不当根因确认或修复成功；[完整恢复复现](Stage2_GPU_Pilot_v2_Recovery_20261019.md)。以下v1运行/UNKNOWN为历史。

12:52状态增补：本次原ops status查询1714013 SSH255，当前调度UNKNOWN；最近成功sacct/squeue为RUNNING约2分25秒，启动/环境日志无新增已验收光学结果。失败原始status日志同名results保存，未取消/迁移/重提或热改；下一次查同一正式回执。以下12:48为成功启动历史，网络失联不说明科学失败/终态。

### 最新12:48：阶段2唯一科学job已实际RUNNING

- 正式回执`work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v1/submission_pilot_001.json`，**job1714013**；Slurm提交12:48:10、启动12:48:21、排队11秒，gpu_5090/8CPU/1h/wqd10nbj01g1，当前sacct/squeue均RUNNING。CUDA12.8及旧/新依赖hash启动日志已见，**尚无三波长结果/本地GPU读回验收**，不称阶段2科学通过。
- 唯一提交来自独立submit_ops_v3/attempt_001，源hash、8本地测试、真实1713766快照/两报告hash、当前旧终态/无活跃realism、四候选权限/全部旧依赖+v5+十二文件hash均通过。当前平台资源表完整：公共5090/4090均0，hp5090为12、hp4090为0；公共test-only允许、两HP拒绝，故只保留公共5090一个作业，随后11秒实际启动。test-only打印的远期日期不是可信ETA，也不是已创建科学副本。
- 本次`resource_source=platform complete free/total table`：v3原生Slurm备用解析只有本地结构测试和先前实际只读原始记录，**未在该成功提交中走备用分支**，不扩张运行验证。原十二科学文件/manifest dda3691bca2aa23eed9f0613fd2daffe696739498a0db77213f7c7d067391c0c完全未改；运维不是光学加速或科学门槛豁免。
- 前驱1713766已完整验收12/30，所有旧块/失败/cache保留，不续chunk010。当前job运行中不取消/迁移/热改，不创建第二科学副本。终态仍原ops collect完整包→旧安全长路径工具→verify_pilot.py --snapshot实际读回，已有报告不得覆盖。
- 执行证据：submit_ops_v3同名results/attempt_001*.request.json、tests.stderr/stdout、environment.json、stdout/stderr与attempt_001.json；远端pilot/submit_ops_20261019_v3/attempt_001/含每步原始日志和持久回执；当前pilot_v1 results/status/queue/logs_20261019_1248*。科学仍运行在pilot_v1/output。

当前状态/回收入口（项目根）：

```powershell
python work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v1/ops.py status --receipt work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v1/submission_pilot_001.json
python work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v1/ops.py collect --receipt work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v1/submission_pilot_001.json
```

第二条只在真实终态后执行；第一条已实际执行确认RUNNING。不要再次执行任何submit/run或把部署准备当成新增结果。三波长先导通过后仍须正式同源多模式3/5/7/9阶、有限孔径/窗口/偏振/全谱与留出、五单因素方案，才逐步推进后续3–6。

### 2026-10-19 12:30后：前驱已验收、单会话运维入口

运维后续独立v3：平台sinfo包装器实际读取`/data/apps/sinfo/sinfo.log`，多次返回码0但只有标题；不将空表当零空闲。只读查询原生`/usr/local/bin/slurm/sinfo -N ... -O Partition:20,NodeList:30,Gres:60,GresUsed:100,StateLong:30`已得到四分区逐节点记录。新`system_realism_stage2_submit_ops_20261019_v3`保留v2，加入严格固定宽度/GRES类型/重复节点/四分区完整性检查；仅idle/mixed无状态后缀节点的总GPU减已分配GPU计入保守物理空闲，down/draining/mixed-等不计可用。该物理空闲不是账号准入、CPU/内存保障或预计启动时间；仍逐一四分区test-only。平台表完整时优先其表；不完整则必须新取原生记录，不能复用旧空闲数。v3八项本地运维测试实际通过，不是模型/GPU资格。所有旧v2attempt已明确PRECHECK_FAILED（003经独占锁栅栏），才可进行v3；未知或已有科学job仍不重提。

v3复现/协调入口：

```powershell
python work/02_analysis_code/system_realism_stage2_submit_ops_20261019_v3/submit_once.py run --attempt attempt_001
python work/02_analysis_code/system_realism_stage2_submit_ops_20261019_v3/submit_once.py reconcile --attempt attempt_001
```

前者已实际调用，存在attempt不再run，下一动作以真实attempt与官方pilot回执为准。四文件逐项见索引：submit_once.py为本地调度和证据门禁；remote_preflight.py为上述原生资源备用及单SSH持久调度；partition_policy.py仍是技能原样副本；test_submit_ops.py为原六项加原生格式/缺表/异常节点两个控制。科学十二文件完全未改。

前驱1713766于11:49:21 COMPLETED0:0（53分37秒），完整76492800字节归档unpacked_20261019_123004两个verify实际通过，归档SHA256 7af3be7783b3dccd3a2eb2787a38f0c6c17a145652fc6210d17211588ddbf841。新增large_tilt:roi最大差8.870681966755001e-14、17留出2.8002076035704704e-7，累计12/30；8×643完整cache及122窗口部分节点完整性通过，部分不签谱资格。**不续v5/chunk010，下一科学作业仍阶段2先导**。

原ops.py三次前置分别因不完整资源表、依赖hash查询SSH255和公共4090 test-only连接255停止，均未到sbatch、无新回执。为减少逐项建立SSH的网络故障面，另存`system_realism_stage2_submit_ops_20261019_v2/`，不修改/重部署原十二文件及任何科学方程。新入口一次SSH内只做调度、文件hash和元数据；光学计算仍仅由原Slurm脚本运行。6项本地安全/原证据测试实际通过，完整日志/源码hash/环境在同名results。v2的attempt_001/002资源表只有头、四候选不完整，被正确拒绝且远端持久PRECHECK_FAILED；无sbatch。后续状态以本页最新回执段为准，不把接口准备冒充GPU运行。

运维逐文件：

| 文件（相对work/02_analysis_code/system_realism_stage2_submit_ops_20261019_v2） | 接口与边界 |
| --- | --- |
| submit_once.py | run/reconcile --attempt attempt_NNN；本地精确12文件manifest/hash、1713766真实Slurm/环境/两验收报告/continuation无失败检查；执行本地6测试并留存日志、请求源码、环境，再单SSH请求。已有请求仅reconcile，未知状态不另建副本；真实新job才生成与原ops兼容的submission_pilot_001.json。 |
| remote_preflight.py | 仅Linux登录节点元数据：独占锁/独立attempt目录与请求/持久状态、旧终态、无活跃realism、四候选完整资源表、四次有界test-only、旧/v5/新部署全部hash；在sbatch前原子持久SUBMITTING_UNKNOWN，未知不可重试。无光学/基准/优化执行。 |
| partition_policy.py | 技能原文件未修改复制，SHA256 97227f57e40e29f58e72023ca2381c945673c51a03d96b0c10a09e0a2779f0b0；四分区完整free/total解析与CPU/account约束来源，不是自行猜测空闲表。 |
| test_submit_ops.py | 6项本地运维控制：可用优先/HP拒绝、全忙单候选、缺表/超时拒绝、原子状态、实际本地前驱/部署hash、持久回执先于sbatch。非GPU科学资格。 |
| diagnose_session.py | 只读识别sinfo平台包装器及Python子进程/DEVNULL查询，实际日志保留在pilot_v1 results/diagnose_child_metadata_*；确认包装器直接cat平台sinfo.log，返回码0不保证有四分区数据，不修改服务器或科学文件。 |
| fence_absent_attempt.py | 仅协调attempt_003：首次SSH响应未知、只读协调ABSENT后，在远端独占锁内重查global仍attempt_002/PRECHECK_FAILED、无活跃realism及003目录不存在，再独占建003目录作为迟到请求栅栏并保存PRECHECK_FAILED。实际执行成功；不取消或提交任何Slurm作业，不把ABSENT直接当安全重试。 |

已有attempt不再run；先以同一attempt协调：

```powershell
python work/02_analysis_code/system_realism_stage2_submit_ops_20261019_v2/submit_once.py reconcile --attempt attempt_001
```

仅所有旧attempt明确PRECHECK_FAILED（确定未到sbatch）、官方submission_pilot_001.json不存在且无未知sbatch时，才允许新独立attempt，仍重做全部前置。REQUEST_UNKNOWN/PRECHECKING/SUBMITTING_UNKNOWN不自动清除；远端`submit_ops_20261019_v2/attempt_NNN/state.json`、global receipt及sbatch日志优先协调，不能因本地缺job就重提。此运维改进来自paratera技能的四分区、账号准入及持久回执约束，不降低数值门槛。

以下为11:25部署时历史：用户明确“开始阶段2吧”，下一科学作业改为**阶段2先导优先**，不再串行等待阶段0剩余全部补验。8个新文件和4个已有端口依赖已本地保存/冻结，5项本地检测链测试、AST与A/zero基线证据校验通过；12文件实际远端部署/hash全通过。当时已部署、尚未sbatch提交、无阶段2 job/GPU结果。原1713766本块完成及本地验收后提交先导，不中断/热改运行，也不提交并行科学副本；阶段0剩余结果/缓存保留，正式生产数值门槛未豁免。最新状态以上方段落和真实回执为准。

## 科学范围与边界

- 两锚点interior_A/zero_tilt，已有五项阶段0局部固定点全谱资格；200/400/600nm，3072/1.6mm，瞳512×2048，ROI96×384，原五ROI/NA0.0125/12返回、float64/complex128/eps1e-12。
- 关闭新增照明，逐值复制旧端口；在同一原离散点上比较原储存式接收Gram与新固定轴/原始功率接收，再用原逐路径载波复原；闭合最大绝对误差≤1e-9。
- 单离轴源点取假设高斯源的(+1σx,+1σy)，f203.2mm/1mm理想成像孔径、两确定偏振各1/2。每模式自身角度/载波，接收轴固定(.1°,0°)；保留完整腔路径交叉项，原始样品/参考分别加权和。
- RawDetector保持冻结源谱/QE/光子权重→严格ILS→原采样的**线性**部分；样品/参考分别过响应后才比值。GPU使用合成密谱检查单位参考时与旧response闭合，不把三个光学波长插值冒认全谱。
- 禁用新增模块时仍保持旧归一化参考定义。开启原始空间参考的新链不应假装与旧“先ROI比值再谱卷积”在任意波长相关参考下完全一致；两者差别需独立归因。
- 三波长不是5×20001+17留出资格，不是模式数/窗口/网格收敛，不是实际OAP/镜面Jones/ZBF/绝对源通量或实机精度。仍沿用用户豁免改进的原名义材料，不称材料身份已验证。
- 该轮无优化/反演，不使用旧恢复作初值；真值仅配置/评分。完整阶段2后续仍需同源3/5/7/9阶、有限孔径/偏振/空间/谱控制与五单因素比较。

## 逐文件接口

代码目录`work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v1/`：

| 文件 | 功能、输入输出与执行位置 |
| --- | --- |
| config.json | 三波长/两锚点/原空间参数、单源点与偏振假设、1e-9/2e-5门槛、未放行标记。非真实OAP处方。 |
| pilot.py | --output DIR，仅Slurm GPU；读取冻结旧快照/v5方程，调用旧场/原始接收/理想端口/单源点，保存逐点精确inputs、Gram/功率/载波NPZ、JSON、运行时与失败；已存在启动回执拒绝重跑。CPU只元数据/IO/控制，GPU前向；尚未GPU执行。 |
| detector_port.py | RawDetector.apply是无参考除法的原密轴权重/ILS/采样；ratio分别应用同算子后按原曝光比作比值，显式拒绝坏轴/精度/功率。需实际GPU单元闭合。 |
| ops.py | prepare/submit/status/collect，有界SSH/日志。prepare READY只校验原部署，INCOMPLETE拒绝盲上传；submit硬要求1713766成功终态及其真实Slurm/环境文件、两本地读回报告/无失败、无活跃科学副本、四候选/test-only/全部hash，预存UNKNOWN回执后sbatch。 |
| remote_batch.sbatch | 1GPU/1h，SLURM_SUBMIT_DIR根；校验新包与旧/v5依赖，CUDA12.8、原tmm5090派生临时venv/已有离线wheels，完整pip freeze与原始日志；无登录节点计算。 |
| test_pilot.py | 5本地测试：原线性算子对显式矩阵；单位参考与旧检测比值；功率和可交换而归一化不可；错误输入；范围门槛/未放行标记。非光学前向。 |
| local_preflight.py | --output DIR，AST/5测试、读取已实际验收A/zero五控制，保存源码hash/证据/环境/日志，存在拒绝；不运行GPU。 |
| verify_pilot.py | --snapshot DIR，终态完整归档读回6点NPZ/hash/精确inputs、有限性/形状/dtype/Hermitian、原始Gram/路径载波/偏振功率和/旧场闭合与GPU运行时控制；保存pilot_readback.json，存在拒绝。尚未实际验收先导结果。 |

部署中的4个既有代码副本为power_contract.py、receiver_port.py、incident_port.py、mode_tables.py；原来源分别为ports_v1、incident_v1、modes_v1，未改写。deployment_manifest.json逐项保存本地来源相对路径及远端code/映射/hash，不把复制部署副本冒充新科学实现。旧来源与失败/结果不删除。

## 实际保存与部署证据

- 本地结果`work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v1/`，preflight_20261019_v1/preflight.json与tests.stderr记录5/5、本地AST成功、A/zero证据齐，GPU_executed=false。环境Python3.12.4/NumPy1.26.4/SciPy1.13.1/Windows11，无随机种子。
- 远端`/data/run01/scxl838/system_realism_stage2_gpu_pilot_20261019_v1`，输出output/。实际prepare完成新目录/上传包hash/解包及12文件hash逐项OK；原始deployment_probe/create_version/upload/unpack/deployed_hashes日志全部本地保存。
- 冻结manifest SHA256：`dda3691bca2aa23eed9f0613fd2daffe696739498a0db77213f7c7d067391c0c`。部署后不热改；执行失败需保留并另立新版本。
- 原运行1713766（v5/chunk009）11:25查询RUNNING29分41秒、ROI523/643至525.25nm。最后完整本地资格仍11/30；该进度不是新增本地验收。原冻结manifest不变。

## 从项目根复现

```powershell
python work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v1/local_preflight.py --output work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v1/preflight_20261019_v1
python work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v1/ops.py prepare
```

第一条已执行/目录存在，重审须用新目录；第二条已实际执行，再次只校验既有READY包，不创建科学job。

先按原v5入口对chunk009作status；终态后collect→旧fullgrid/unpack_longpaths.py安全解包→verify_results.py与verify_partial_cache_v2.py --snapshot实际读回。不得把下面SNAPSHOT占位符原样执行或随意用旧快照替代：

```powershell
python work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v1/ops.py submit --previous-receipt work/04_results_and_datasets/system_realism_nominal_qualification_20261019_v5/submission_chunk_009.json --previous-snapshot SNAPSHOT --receipt work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v1/submission_pilot_001.json
```

新回执存在不重复提交，SUBMITTING_UNKNOWN先协调真实sbatch回执。当前无新回执，不称排队/运行。四候选公共/HP每次重查权限，5090各8CPU/4090各6CPU，单GPU1h/唯一科学作业；运行中不迁移，取消PENDING须先确认CANCELLED。

先导终态按新ops collect --receipt实际回执回收完整归档，旧安全长路径工具解包后`verify_pilot.py --snapshot ACTUAL_PILOT_SNAPSHOT`。COMPLETED不等验收；无pilot_report时先查failure.json/原始日志，不跳过失败。完整通过也仅签发本轮有限先导范围，不能放行全谱/全参数/真实系统。
