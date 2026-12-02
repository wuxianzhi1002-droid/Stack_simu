---
type: code_note
status: reviewed
created: 2026-10-20
updated: 2026-10-20
tags:
  - gpu
  - account-migration
---

# scvk030 连接验证与调度故障复现

## 13:18 最新实查：调度正常，gpu分区单卡干跑通过

用户要求重新检查后，仍使用同一别名实际落在ln07，`scontrol ping`返回mgt05 UP/0、两次用户队列查询均成功且为空。关联实际为n50r5/n50r5/scvk030，QOS为gpugpu,normal，MaxSubmitJobs=16；此前Munge故障是历史，不代表此刻状态。

新集群不存在原gpu_5090/hp_5090/gpu_4090/hp_4090，四者实际有界test-only均报Invalid partition，不能继续套用旧集群分区。实际允许的`gpu`分区DefCpuPerGPU=8，单GPU/8CPU/1h的`sbatch --test-only`退出0；工具打印277223只是干跑编号，2103年预计开始时间不可作ETA。`1g`虽然出现在底层资源列表，但干跑拒绝User's group not permitted，不能选其空闲节点绕过权限。平台表一刻显示1空闲卡，邻近授权节点元数据全部健康公共节点ALLOCATED，快照非原子/表可能滞后，不承诺立即启动。

新增本地环境脚本`resource_recheck.sh`与`new_cluster_partition_check.sh`仅元数据/有界干跑，无真实作业/远端写入/环境安装或缓存迁移。原始证据分别在同名results下`probe_20261020_131726_971431/`、`probe_20261020_131753_281297/`；新`readiness_20261020_1318.json`记录当前资格与边界，旧account_readiness.json历史原样保留。GPU具体型号/计算节点运行环境/数值一致性尚未核验。环境脚本不纳入分析代码索引。

仓库根可复现（Python标准库+OpenSSH；仅干跑）：

```powershell
$env:PYTHONUTF8 = '1'
python work/06_environment/04_Environment_Config/paratera_scvk030_20261020_v2/probe.py --script work/06_environment/04_Environment_Config/paratera_scvk030_20261020_v2/resource_recheck.sh --timeout 210
python work/06_environment/04_Environment_Config/paratera_scvk030_20261020_v2/probe.py --script work/06_environment/04_Environment_Config/paratera_scvk030_20261020_v2/new_cluster_partition_check.sh --timeout 210
```

## 11:57 节点口径更正

用户报告其手工SSH会话位于ln08。新增只读`route_probe.py`用同一已确认别名进行两次exec命令连接及一次无远程命令的`ssh -tt`交互登录，三次实际hostname均ln07，身份均scvk030，均出现相同Munge认证错误；没有提交/修改远端。原始带标记输出、终端回显及三连接命令/环境/hash在`../../work/04_results_and_datasets/remote_account_switch_20261020_v2/routing_20261020_115620_469924/`。

ln07只代表本轮这些SSH会话的实际落点，不是账号固定节点。用户ln08与此不矛盾；网关/会话分流是待核推断，当前未核ln08调度状态，不能扩张ln07错误为ln08或集群整体故障。复现连接对比：在仓库根用Python执行同目录`route_probe.py`，默认三次连接各45秒上限；只用标准库和OpenSSH，不保存密码/私钥。

## 实际结论

2026-10-20 11:51–11:53本地执行：用户提供的全局SSH别名 `Paratera-scvk030` 使用独立密钥后公钥认证成功，实际用户 `scvk030`，登录节点 `ln07`，home `/data/home/scvk030`。这取代11:05旧密钥候选的认证失败结论，不覆盖当时原始证据。旧别名/密钥/全局SSH配置未由本轮修改。

调度尚不能验证：补载 `/etc/profile`、登录shell及原生Slurm查询后仍报缺少 `/run/munge/munge.socket.2` 与 `Protocol authentication error`。当前命名空间两标准socket均不存在，未发现可见munged进程。四候选各一次有界 `sbatch --test-only` 均返回1/同类认证失败，无真实sbatch。不能据 `scontrol ping` 的DOWN字样证明控制器真的停机，也不能据失败的squeue称队列为空；余额、MaxSubmitJobs、分区存在性/可用性/权限均UNKNOWN。

## 保存的实际代码与证据

代码目录 `../../work/06_environment/04_Environment_Config/paratera_scvk030_20261020_v2/`：

- `probe.py`：固定用户已确认别名、严格主机核验/仅公钥/BatchMode，保存命令、配置及源码hash、stdout/stderr、本地环境；不读私钥，不提示密码，不远端写文件。
- `inventory.sh`：身份/路径/模块及调度元数据检查；新账号 `/data/run01/scvk030` 存在且test-w通过，不等价实际写回成功；无 `/vast/scvk030`，未发现旧同名conda路径。
- `scheduler_login_check.sh`：初始化环境后四候选有界干跑、原生查询和依赖可读性；原生 `-a/-p` 参数冲突原样保留。
- `scheduler_final_check.sh`：移除冲突参数后的原生四分区复核、初始化控制器/队列查询、socket/进程元数据检查，仍相同调度认证错误，无真实提交。

结果目录 `../../work/04_results_and_datasets/remote_account_switch_20261020_v2/`：`account_readiness.json`汇总实际状态；四个 `probe_20261020_*` 保存完整原始输出、执行脚本、参数/环境/hash，必须结合CHECK_RETURN与stderr判断，不能用SSH/script退出0冒充调度通过。

本地依赖Python3.12标准库、Windows OpenSSH；远端只用bash/timeout/平台Slurm元数据命令，无数值模型/随机种子。工作目录是仓库根。复现（仅检查，不恢复服务、不上传、无真实作业）：

```powershell
$env:PYTHONUTF8 = '1'
python work/06_environment/04_Environment_Config/paratera_scvk030_20261020_v2/probe.py
python work/06_environment/04_Environment_Config/paratera_scvk030_20261020_v2/probe.py --script work/06_environment/04_Environment_Config/paratera_scvk030_20261020_v2/scheduler_final_check.sh --timeout 85
```

## 保留与下一步

旧科学manifest仍为 `2b7dca79e84dae407dc03944410471ab036f7a5acbaa591aef7ba4219314bad6`；旧95/150组及2519精确缓存无改动，无新增科学结果。旧账号三项依赖路径从新账号不可读，环境/数据迁移尚未进行，不能直接把旧绝对路径替换后宣称续算成功。

需平台管理员检查ln07的Munge/Slurm登录认证环境或提供已授权且可工作的登录节点；不得自行重启系统服务、绕过账户限制。恢复后重查真实队列/四候选/权限，再建立新账号独立环境/部署及数值一致性控制，才续接旧缓存。环境脚本依目录规则不纳入分析代码索引。没有新建定时任务。
