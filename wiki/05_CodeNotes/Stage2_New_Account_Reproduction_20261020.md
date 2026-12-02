---
type: code_note
status: draft
created: 2026-10-20
updated: 2026-10-20
tags: [stage2, account-migration, GPU, reproducibility]
---

# 原阶段2有限源验算：新账号迁移与复现

## 范围与实际边界

当前等待策略已按用户最新要求改为**最多1小时**，重试、重连和进程替换都不重置起点。原等待器PID23308于14:13实际停止，仅停止本项目本地等待进程；未取消任何GPU作业。新入口`foreground_wait_1h.py`已实际运行，保留原14:05:12.572618起点，截止**15:05:12.572618（北京时间）**，不是从替换时间再等一小时。到时停止本地资源/排队/输出等待，不自动重启/重复提交；远端作业若已提交则保留并报告，不把本地超时当科学失败。GPU运行上限仍独立为1小时。原12小时脚本和历史记录不改，已停用。

14:15实际新入口只读查询仍为`277248/commercial-v3-smoke/PENDING(Priority)`，本模式分支没有新submission_chunk回执、新GPU数值或新资格；新环境安装/依赖和原95组/2519cache迁移已通过。替换原始记录为同名results/waiter_1h_replacement_20261020.json，新前台运行证据在同名results/foreground_wait_1h_*/，历史14:04机器汇总保留不覆盖。

14:04历史：当时原`deferred_foreground.py`配置12小时，现已停用，由上述1小时入口取代，不再作为运行命令。原流程因另一条商用作业在sbatch前停止，没有取消其他任务或创建第二等待GPU副本。

用户明确授权改用`scvk030@NC-N50R5`继续原仿真。本入口仅接续原`system_realism_stage2_modes_run_20261019_v1`的150组理想RF有限源/五个f-D单因素/两固定几何/三波长GH0/3/5/7/9验算，不混同另一商用OAP光路研究。原科学配置字节/输入类型/缓存键不改，1e-9闭合与2e-5模式收敛门槛不改；不改材料，不作全谱/实机/真实OAP资格声明。

代码：`../../work/02_analysis_code/system_realism_stage2_account_migration_20261020_v1/`；结果：同名`../../work/04_results_and_datasets/`。新远端根为`/data/run01/scvk030/system_realism_stage2_account_migration_20261020_v1`。新集群实际`gpu`分区允许单GPU/8CPU/1h，原四5090/4090分区均不存在，1g用户组拒绝；每次提交重新核查旧四候选及实际gpu权限，不把干跑编号/远期预计日期当作真实job或ETA。用户禁止新定时任务；workflow是直接前台进程，不是自动化/定时器。

## 已执行准备

14:01实际环境更新：原网络pip下载NumPy超时124，独立离线修复从本地下载22个官方wheel并核SHA；旧prysm轮SFTP/SSH补取失败保留，改从官方0.21.1 sdist构建纯Python通用wheel（不是原wheel逐字节副本）。23轮390,932,480B归档上传/hash通过；CRLF清单失败以独立LF清单修复，全部wheel逐项hash、离线安装及pip check通过。旧prysm导入依赖pkg_resources，而新setuptools84已移除该模块；独立v6固定80.9.0后全部科学库导入通过，ENVIRONMENT_READY实际写回。[官方移除说明](https://setuptools.pypa.io/en/stable/deprecated/pkg_resources.html)。所有安装修复只作用于新独立环境，原物理库版本仍原固定版本，尚不能替代新GPU闭合。

11项本地门禁（6结构+5mock前台安全）实际通过。14:01已启动`start_foreground_v2.py --chunk 1`直接前台流程，无定时任务；只对旧只读传输失败最多重试3次，不重试未知真实提交。旧实时守卫13:58再次通过（原1716673 COMPLETED0:0/无旧realism活动副本），没有使用失败的归档证书原型替代实时检查；证书v2/v3失败保留且不是正式运行入口。当前是否已取得新回执/启动/新设备闭合以随后原始证据为准。

- 旧snapshot `system_realism_stage2_modes_run_20261019_v1/unpacked_20261020_091822_447384`实际验收报告证明95/150组、2519精确mode；所有原始result/config/NPZ/hash/旧Slurm记录保留。
- `test_migration.py`6项本地结构/原始配置/原始验收/源码门禁实际通过。只是本地门禁，不是GPU科学通过。
- 第一打包入口WinError206长路径失败，原build.py及部分payload/失败JSON保留；新build_v2.py只为本地构建使用扩展路径和payload_attempt002，不修改科学代码。
- 已本地生成并上传24,212,854字节gzip包，SHA256 `71e5c089082b6a513e2bc8c666e9e1198b455eb73349e030b433a32ac024330f`；7815文件包含全部95组/2519缓存、冻结源和必要端口/输入。远端tar/hash逐文件检查实际通过，PACKAGE_READY已存在。
- 三个派生运行文件只改`/data/run01/scxl838/`到新独立依赖根的字面路径：v5/audit.py、pilot_v2/pilot.py、modes/mode_run.py。规范化路径后AST逐项相等；原文件/原配置不改，完整原→新文件hash与位置保存在bundle_manifest.json。其余冻结CPU/材料/接收/积分源码及输入逐字节复制并核hash。
- 独立环境位于新run300GB文件系统的environment/，不把大型环境写进home1GB或wiki；实际Python3.11.17及pip可用，正在安装原版本核心依赖，尚不能据此称GPU计算通过。ENVIRONMENT_READY和真实Slurm回执才分别证明环境/提交阶段。

## 运行控制

正式作业加载cuda/12.8，严格单可见GPU、complex128/float64。driver先运行原+1σ两偏振200nm实际pilot控制，再用原400/600nm缓存模式重算输入/原始Gram/载波/样品/参考通量，最大相对差必须≤1e-9；失败写migration_failure_JOB.json并停止，不能带失败继续。通过后才原模式runner继续剩余组，原95组及部分61/98模式直接复用，不降采样/不跨实现拼接近似缓存。

workflow每次从已完整本地验收的前驱继续：查询真实终态、无活动副本、实际分区test-only、冻结源/种子hash；持久SUBMITTING_UNKNOWN回执与远端flock/独占chunk目录在真实sbatch之前保存。未知提交只协调，不盲重试。终态完整压缩回收output/原始Slurm日志/环境，不打包整个Python环境；安全长路径解包后，verify_migration调用原verify_modes实际重建Gram/功率/组积分，再导出原始物理CSV/JSON/图。有执行或模式收敛失败即停止调查，不降门槛。

## 本地实际入口

工作目录为仓库根，Python3.12标准库作运维；本地验算需NumPy/Matplotlib。无随机种子（确定性物理前向）。核心依赖按原实际环境显式固定，安装源码install_env.sh与原始请求/输出均保存；不保存任何密码/私钥。

```powershell
$env:PYTHONUTF8 = '1'
python work/02_analysis_code/system_realism_stage2_account_migration_20261020_v1/test_migration.py
python work/02_analysis_code/system_realism_stage2_account_migration_20261020_v1/workflow.py setup
```

环境/包未READY不能提交；已有回执不得重新执行首提交。已冻结bundle不得重建覆盖；环境/上传前置失败先检查原始日志/实际目录，不盲重跑。首次直接前台接续入口（执行前需检查无既有chunk回执）：

```powershell
python work/02_analysis_code/system_realism_stage2_account_migration_20261020_v1/start_foreground_v2.py --chunk 1
```

实际状态以同名results中submission_chunk_NNN.json、原始status、migration_control_JOB.json、终态归档及migration_readback.json为准。文件存在、静态测试、登录节点import、干跑、GPU一致性、完整150组模式收敛及全谱/实验精度必须分开。

当前实际串行等待入口（旧12小时入口不再启动）：

```powershell
python work/02_analysis_code/system_realism_stage2_account_migration_20261020_v1/foreground_wait_1h.py --anchor-record work/04_results_and_datasets/system_realism_stage2_account_migration_20261020_v1/waiter_1h_replacement_20261020.json
```

已经有该前台进程时不要再次启动；先核当前进程/队列和本轮回执。它不会取消277248、不会改另一任务优先级，当前仍只有277248这一等待GPU作业。所有网络下载/旧连接/清单/安装导入失败是运维失败，完整保留，不称科学失败；失败的归档证书原型没有用于实际接续。

## 一小时等待策略的代码与本地验证

- `foreground_wait_1h.py`：本地版本化适配原workflow，原UTC起点+3600秒绝对截止、单调时钟防回拨、查询超时/30秒睡眠按剩余预算截断；守卫、排队、作业输出和网络重试共享原预算。新/未知提交回执附相同截止，不因confirmed替换或重连重置。到时不取消远端作业、不生成自动重启任务。原workflow与远端科学冻结包不改，实际科学门槛不变。
- `retire_waiter_12h.ps1`：一次性核实PID23308完整命令、无子进程和无本轮回执后，只停止该本地旧等待器，保存原CreationDate/截止和不取消声明；不是通用批量进程终止器，不重复执行。
- `test_wait_1h.py`：15项纯本地mock测试（超额拒绝、3599/3600秒边界、恢复不重置、时钟回拨、查询/睡眠截断、真实终态解析、PENDING/RUNNING/UNKNOWN均有界、回执截止保留及超时拒绝新回执），不联网/不提交/不取消。实际结果保存在`同名results/wait_policy_tests_20261020_v1/`；只是运维控制测试，不是新GPU数值验证。

```powershell
python work/02_analysis_code/system_realism_stage2_account_migration_20261020_v1/test_wait_1h.py --report work/04_results_and_datasets/system_realism_stage2_account_migration_20261020_v1/wait_policy_tests_20261020_v1
```

已存在报告不覆盖。上述替换保留所有旧源码/失败/数据，无文件删除；等待截止不宣称Slurm自动取消或已完成仿真。
