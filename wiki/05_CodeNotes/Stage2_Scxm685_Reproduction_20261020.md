---
type: code_note
status: draft
created: 2026-10-20
updated: 2026-10-20
tags: [stage2, scxm685, continuation, reproducibility]
---

# 阶段2原有限源验算：scxm685接续

## 16:57本轮实际终态：准备就绪，控制器故障，未提交新GPU作业

最终机器记录`同名results/attempt_outcome_20261020_v1.json`：已实际验收106/150组、3530cache与530行CSV，仍缺最终9阶；新独立科学库/import/环境归档及压缩计算包hash已通过，但新账号GPU物理执行数为0、新科学资格false。16:50、16:53、16:55三次scontrol报告mgt01 DOWN；第二次squeue/sinfo均超时124。第一次/第三次完整前置在控制器检查即止步，所有submission*.json均不存在，没有真实sbatch/未知提交/新job，也没有账号或CPU回退。按paratera-gpu-simulation控制器规则停止尝试，需平台恢复调度；不将控制器/文件系统前置失败当数值门槛失败。

当前已冻结的正式入口为**run_node_v6.py / remote_batch_node_v6.sbatch**：只对共享盘上的完整科学/环境包和辅助源码做5个扁平文件hash，在计算节点/tmp解包；10864种子文件的逐字节hash及3个依赖根路径的归一AST等同检查在计算节点执行，再运行原driver。原科学config/全部3530输入与cache键不改。输出和实际路径派生科学源码在正常/失败退出时整包回写`full_node_JOB.tar.gz`及SHA，源/输入/日志完整保留。尚未真正提交，因此这些计算节点门禁**未实际执行**，不能说已通过新GPU闭合。

共享盘原GNU tar及后续逐文件复制均出现文件系统等待（原始WCHAN=request_wait_answer），底层原因未完全定位。独立v4/v5已保留失败/部分部署，v6不再依赖共享盘逐文件解包；只结束本项目旧等待器/准确tar3428191/元数据复制3580115，未取消GPU或另一commercial分支。v5允许最多一个在途半文件移入显式保留目录，无批量删除；v6保留整包、不重传或覆盖原包。

原资源等待起点16:50:55.839460与17:50:55.839460截止由submit_guarded_v7保存，传输/前置重试不重置；当前没有继续运行的本地等待器/定时任务。以后恢复需先核控制器、资源/队列和全部回执；未知状态不提交，过截止不能自动开新等待窗口。

## 已有真实结果

旧scvk030作业277286于15:57:43 COMPLETED0:0，55分32秒（15:02:11开始）。完整30,728,136字节gzip包回收、安全长路径解包、原verify_modes和verify_migration实际读回通过：106/150完整组，3530精确模式缓存，新增1011模式/11完整组，无执行失败或最终模式收敛失败记录。0/3/5阶各30组，7阶16组，9阶0组；16组7对5阶最大绝对差7.090793004205231e-6，门槛2e-5；最终9阶双步收敛尚未完成，不能称106/150就是70.7%计算用时或完整资格。

物理CSV为`../../work/04_results_and_datasets/system_realism_stage2_account_migration_20261020_v1/collection_277286_20261020_155819_352787/unpacked/physical_results/actual_sample_reference_ratio.csv`，530行；同目录JSON/图保留。`migration_readback.json`保存新旧设备控制：旧场最大相对差4.212761381624653e-16，原400/600nm缓存数组最大相对差2.9503918112148417e-15，均低于1e-9。仅数值一致，非输入真实性/实机精度或全谱结论。

归档SHA256：`03bd691fb57aaf7baad015c704168504c8bfda8c7a1c8ba1cb06a3413376cb96`。这次是旧账号只读回收，没有旧账号新增提交/重算。

## 最新账号与已调查失败

用户要求使用更新GPU技能；技能现指定Paratera-scxm685/scxm685@BSCC-N56R5。15:58实查ln01/mgt01 UP、队列空；技能中的gpu分区不存在，scontrol明确Partition gpu not found、sbatch --test-only报Invalid partition name（非余额/GPU科学故障）。用户随后明确批准gpu_5090，单GPU/8CPU/运行1h，等待最多3600秒，不自动切换账号/HP/4090。

新根`/data/run01/scxm685/system_realism_stage2_scxm685_migration_20261020_v1`，已核run配额300GB；home及vast个人配额约1GB，不用于环境/大结果。首探针set -u后source profile触发XDG_DATA_DIRS未定义，失败保留；后独立partition探针set +u读取profile成功，不把探针shell错误当权限或科学失败。

## 本地代码与运行入口

**16:33实际环境就绪更新**：原在线/共享盘离线两次均达到600秒SIGTERM、本地680/660秒UNKNOWN且未创建Python前缀；完整失败保留，第二次也仅核身份停止本项目安装器3045680。独立v3在ln01本地/tmp创建原Python3.11.17/23科学包、Setuptools80.9.0，pip check和全部import实际通过；conda-pack0.9.2官方wheel核SHA，仅用于环境打包，非物理库替换。可迁移环境归档SHA256 `514103fbdf66525797e254af015808dd8a4496a6c4748b87ba4ba435921f8d70`，原始环境freeze/hash与ENVIRONMENT_READY已保存。临时盘方案成功不能独自证明共享盘/网络根因，只说明该安装路径有效。

当前实际提交入口改为`run_node_v3.py`/`remote_batch_node_v3.sbatch`：GPU节点先校环境归档hash、解到独占/tmp、conda-unpack修前缀，再原driver；输出保存实际batch副本和环境hash。原remote_batch.sbatch/continue_run.py submit为保留历史入口，**不可按旧固定environment前缀执行提交**。科学包仍原33MB冻包，没有重建/热改科学依赖。新增8项node入口本地门禁通过，与原15项分别保存；不当新GPU科学通过。

环境失败与独立修复：原在线conda创建600秒收到SIGTERM后仍未退出，本地680秒得到UNKNOWN_TIMEOUT；诊断时目标Python前缀尚不存在，原因未进一步定位，不能简单归因余额/网络/模型。保存原始流后，只核实并终止本项目安装器PID2744964（非GPU作业/另一commercial安装器）。`offline_python.py`按旧环境只读conda-meta的26个精确包URL/SHA下载、逐项核SHA，生成46,161,920B离线Python包；`recover_environment_v2.py`确认原创建已超时/新prefix不存在/无重叠安装后执行显式离线创建，再复用原23轮固定科学库与80.9工具安装链。原失败/缓存保留，不覆盖旧环境或改科学依赖。实际就绪仍以PYTHON_OFFLINE_READY、ENVIRONMENT_READY和导入日志为准。

代码`../../work/02_analysis_code/system_realism_stage2_scxm685_migration_20261020_v1/`；结果同名`../../work/04_results_and_datasets/`，原始probe/终态/回收/包/env/回执/job日志均保留。无密码/私钥，无定时任务，不删除任何原始/旧失败。

- probe.py/probe_new.sh：最初只读身份/配额/资源探针，profile失败记录保留。
- probe_partition.py/probe_partition.sh：独立精确分区/test-only与module/配额复核，实际确认gpu名称错误；不真实sbatch。
- recover_previous.py：旧277286新鲜终态确认后调用原冻结collector/verify/analysis，完整3530缓存实际读回，不在旧账号提交。
- config.json：用户批准账号/5090、明确新root/CPU/1h和已验收106/3530种子；不是物理输入改版。
- ops.py：新账号元数据/唯一环境bootstrap/已核23科学wheel离线安装/Setuptools80.9兼容、原始stdin/输出/hash保存。登录节点仅环境/import，没有模型计算。
- build.py：从原冻结包allowlist取依赖、从最新已验收snapshot取全部数组/精确inputs；仅audit.py/pilot.py/mode_run.py账号依赖根变化，归一化AST相等；原科学config/seed键不改。生成10863文件、33,127,664B包，SHA256 `d4bdded6656f02582804a996245e339caf00ff5ab91d9afe301ea38a96b1758a`。
- remote_batch.sbatch：从SLURM_SUBMIT_DIR定位、单GPU5090/8CPU/1h，包hash/环境/实际设备/原始日志，执行**逐字节相同原driver.py保存副本**。driver先200nm原关闭/离轴双偏振及400/600nm缓存闭合≤1e-9，再原mode_run接续；不热改旧包。
- continue_run.py：部署hash、最新前驱验收/终态、无活动副本与精确test-only后保存SUBMITTING_UNKNOWN再flock独占目录/真实sbatch；未知响应先协调。status/wait/collect读取同一回执；等待以保存deadline计算≤3600秒，重连不重置，到时不取消/不自动重提。
- test_preflight.py：15项本地结构/源字节/配置/路径AST/3530数组和inputs保留/失败不当成功/回执防重复测试实际通过；不是新GPU科学通过。
- offline_python.py：旧Python3.11.17精确26包官方URL/SHA本地下载/归档及离线bootstrap适配，不借用旧账号环境、不改科学库；prepare已实际46MB通过，install以真实日志为准。
- recover_environment_v2.py：核实原680秒UNKNOWN/准确安装器身份，仅停止该本项目卡住PID，禁止重叠环境创建；接续全离线Python和原wheel安装，不能因源码存在称安装成功。
- node_environment_v3.py/build_node_environment_v3.sh：独立临时盘Python/科学wheel安装与conda-pack归档，仅环境操作；实际pip check/import/归档hash通过，不在登录节点跑模型。
- remote_batch_node_v3.sbatch：明确单GPU5090/8CPU/1h、实际Slurm根、环境/科学双hash、计算节点/tmp解环境、原driver，实际batch和环境hash随output保留。
- run_node_v3.py：新环境实际入口的独立冻结/唯一回执/锁提交与原≤1h等待；其他commercial作业不是此原模式副本，不取消/改动其他分支，拒绝同账号任何active realism-stage2副本。
- test_node_v3.py：8项新入口/资源/hash/原driver字节/回执防重/本地AST控制实际通过，无SSH/提交，不是物理通过。
- finish_deployment_v4.py：只协调原tar，不再上传/二次解包；从16:34原起点累计≤1h，后被v5明确替代，历史保留。
- repair_archive_v5.py/finish_deployment_fast_v5.py：只做文件管理，逐字节验原已传包/现有文件、最多保留一个在途半文件后复制，避免owner/mtime；未完成门禁，不当通过，后由v6停止旧元数据复制。
- node_prepare_v6.py：GPU节点上先验证10864原种子文件，再3源码依赖根字面路径替换/归一AST等同；输出实际源码hash/节点根。不执行物理核，本轮尚未运行。
- remote_batch_node_v6.sbatch：1GPU5090/8CPU/1h，节点本地环境和全数据包、原driver，退出时整包持久化；新实际入口，原v1/v3保留但不再提交。
- run_node_v6.py：5文件hash部署/前驱实际成功验收/唯一持久回执/锁提交；两次完整前置在mgt01 DOWN即停止，无真实job。
- submit_guarded_v7.py：从首次16:50前置累计1h、不重置的单次前置重试适配；本次仍DOWN、无回执；不盲重试真实提交。
- finalize_attempt.py：实际26本地源hash、原结果/控制器失败/无回执/新环境/未新GPU的机器交付记录，已实际保存。

工作目录为仓库根；本地Python3.12.4作运维/NumPy读回，远端独立Python3.11及原科学固定版本，无新增随机输入或随机种子（确定性前向）。只运行配置指定的原150组，不是商用OAP另一分支，不复活旧28组扩展。

```powershell
python work/02_analysis_code/system_realism_stage2_scxm685_migration_20261020_v1/probe_partition.py
python work/02_analysis_code/system_realism_stage2_scxm685_migration_20261020_v1/test_preflight.py
python work/02_analysis_code/system_realism_stage2_scxm685_migration_20261020_v1/test_node_v3.py
python work/02_analysis_code/system_realism_stage2_scxm685_migration_20261020_v1/run_node_v6.py status
```

status仅在真实回执存在后使用，本轮尚无回执。已完成的deploy/build/环境不能重做覆盖；新资源前置需平台恢复后、先查回执和队列。当前提交尝试为run_node_v6.py submit及submit_guarded_v7.py，均未到真实sbatch，原始失败保存；不能因脚本存在就称已排队。已存在bundle/环境/回执不得覆盖或重复submit；运行中科学文件不改。

## 科学范围

两几何A/zero、5个f-D设计、200/400/600nm、GH0/3/5/7/9、原3072/1.6mm/瞳512×2048/ROI96×384/五ROI/12返回/complex128/eps1e-12不变。固定全局接收轴；模式内路径干涉，模式间样品/参考原始功率分别加权求和再作比。三离散波长不是完整200–600nm谱/ILS资格，最终9阶与空间/窗口/偏振/全谱留出仍未全部完成。

名义材料改进为用户豁免，不是身份验证通过；理想RF/高斯源和五UV多模接收为设计假设；真实OAP/镀膜复相位/输入不确定性和实验精度未实测，不作唯一性认证。
