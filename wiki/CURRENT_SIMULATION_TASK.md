---
type: project
status: reviewed
created: 2026-09-07
updated: 2026-09-12
sources:
  - ../work/04_results_and_datasets/v18_combined_in_spec_50_gpu_job1566102_20260907/results/v18_combined_in_spec_results.json
  - ../work/04_results_and_datasets/v19_wavelength_nuisance_50_gpu_job1569717_20260908/results/v19_wavelength_nuisance_analysis_zh.md
  - ../work/04_results_and_datasets/v20_independent_pool_marginalized_50_gpu_job1572914_20260909/results/v20_independent_pool_analysis_zh.md
  - ../work/04_results_and_datasets/static_stackrt_v18_angle_sweep_200_600_in_spec_50_20260911_121512/analysis/v18_angle_sweep_analysis_zh.md
  - ../work/04_results_and_datasets/static_stackrt_v18_angle_sweep_200_600_in_spec_50_20260911_121512/oracle_angle/analysis/v18_oracle_angle_comparison_zh.md
  - ../work/02_analysis_code/gpu_acc/v18_optimizer/
  - ../work/02_analysis_code/gpu_acc/v19_optimizer/
  - ../work/02_analysis_code/gpu_acc/v20_optimizer/
tags:
  - current-task
  - project-context
  - strict-TMM
  - StackRT
  - combined-in-spec
  - EQ-99X
  - reference-flat
---

# STACK_simu 当前项目上下文（新对话唯一入口）

## 2026-10-21 10:16 原阶段2已验收122/150，首两组9阶收敛通过；独立NA验证无可核验产物

用户本次仅问结果。10:13:06实查run20261020172611及guard退出0、GPU0%/0MiB/无计算进程；科学循环3102.41381945s、含控制3134.965398296s，原预算正常保存结束，未新启动。完整46,330,210 B包SHA256 `f1d8aceac9fdc1e1efa046e6e1182c0726466f45f3aec7735d12262dd765a023`已本地安全解包，原verify_migration/verify_modes通过122组5232模式cache、全部形状/输入/hash/有限性/Gram重建，无未调查失败。快照`../work/04_results_and_datasets/system_realism_stage2_cloud_20261020_v1/collection_20261020172611_20261021T021312Z/unpacked/`；physical_summary/actual_sample_reference_ratio.csv共610行，实际重新读取行数和两组9阶中心数据一致，summary.json含原读回和导出源码SHA。

原点源/3阶/5阶/7阶各30组完成；9阶2/30，剩28组。200nm/f203.2/D1两组：A中心比0.315746910501362、有限源减匹配点源+4.8839812152146056e-5，9对7阶五ROImax1.6455960112349288e-6；zero中心比0.23026287800514458、有限源减点源-1.0715610156844524e-4，9对7阶max1.2692269434344539e-6。两组7对5及9对7均过2e-5，只有这两组三波长设计中的200nm样本完成注册模式收敛，不是全谱/所有几何/OAP/反演精度。下一A/D1/400/q9为52/162，仅部分cache。

另：此前用户授权06:15开发的独立NA×中心倾角模块，本次未查到新代码/结果、本线程亦无该06:15执行turn。计划卡可查看，但当时本地automation目录已不可见；只能确认此前创建预约，不能确认如期执行或声称有NA反演误差矩阵，原因未定位，不归为科学计算失败。本轮没有补建定时任务或擅自开始新模块/科学作业。其他OAP06:15记录属于另一分支，不混用。

## 2026-10-21 01:27 用户要求启动GPU：原阶段2续块003已运行

01:27:50补核：全尺寸原缓存复核已过，max3.793360900133368e-15≤1e-9；GPU94%/PID7752。远端已闭合118组、4672cache（本块新6），新增zero/D1.5/400/q7，7对5阶max2.925969934453043e-6≤2e-5；下一A/D1.5/600/q7为4/98。新118组仅远端结果，尚未终态全数组本地验收，不提升已验收117组口径。

用户明确“启动GPU任务”，已从117组4666cache终态本地验收快照唯一续算；不是重跑或商用工程分支。新云run`20261020172611`、回执同名cloud results/`cloud_run_003.receipt.json`，服务器约01:26:39实际启动，守护PID7733/计算PID7752。共享锁/空GPU/原GPU和磁盘UUID、前驱run+guard退出0、14,308项完整源码/输入/缓存/环境hash及pip freeze前置通过；冻结科学源/配置不改，直接复用缓存。01:26:52实查RTX4090 GPU100%，小CPU/GPU控制max3.1864e-13过1e-9，全尺寸控制正在继续。

独立新增4个v3运维文件，4项安全测试及原目录7项静态测试已通过（static_tests_20261020T172622Z含33文件hash）；不创建定时或自动后续块，3100s科学预算、3550s+10s硬限＜1h不变。等待锚点保守固定01:22至02:22，重连不重置；终态由collect_resume_v3.py --sequence 003完整回收/原验算。前驱117组全部本地验收状态不变，新运行输出未当本地终态资格；9阶未齐，不称全谱/OAP/实验精度。

## 2026-10-21 01:12 原阶段2本块终态读回通过117/150，当前GPU空闲

本次用户仅问进度，未创建新科学作业。云run20261020144402及guard均退出0，原3100s软预算正常结束（科学循环3100.422151361s/含控制3126.317587262s）。01:10:40实查GPU0%/0MiB，无GPU计算进程；非执行失败，也非全任务完成。完整41,357,953 B包SHA256 `9d24e024d2dce10956eafdd86276620cce983cd5e05dd5f96d0697d066f20acb`已安全解包，原verify_migration/verify_modes本地实际通过117/150、4666模式cache。快照`../work/04_results_and_datasets/system_realism_stage2_cloud_20261020_v1/collection_20261020144402_20261020T171047Z/unpacked/`；migration_readback.json和mode_readback.json为验收证据。

相较112组新增5组/568精确模式；新增5组7对5阶五ROI最大差范围2.414e-7至3.972e-6，均低于2e-5。点源/3阶/5阶各30组齐，7阶27/30，9阶0/30，剩33组；另zero/D1.5/400nm/q7仅96/98模式完整缓存，未算完整组。未发现执行或已执行收敛门槛失败；未齐9阶不能称最终模式收敛，不称全谱/OAP/实验精度。旧112组CSV仍为112组版本，本次未冒称已导出117组CSV。

## 2026-10-20 22:46 原阶段2已验收112/150，云端实际续算002

用户“继续仿真”后，先完整收回旧云运行20261020124417：退出0，35,771,705 B归档SHA256 `fbed671534f2666aaef7e659272da4b3b016109a0f3470ea002e0add8aafdf77`，安全解包及原verify_migration/verify_modes实际通过112组、4098模式cache；560行实际五ROI原始样品/参考功率与比值已导出。位置：`../work/04_results_and_datasets/system_realism_stage2_cloud_20261020_v1/collection_20261020124417_20261020T143827Z/unpacked/physical_results/actual_sample_reference_ratio.csv`。未发现执行或已完成收敛检查失败，但9阶未齐，不称最终模式收敛/全谱/OAP/实验精度。

新云运行`20261020144402`（不是Slurm号）回执`cloud_run_002.receipt.json`：服务器22:44:30左右实际启动，GPU RTX4090 UUID不变；共享GPU锁、空卡、磁盘UUID、12,590项运行/输入/缓存/环境文件hash及pip freeze前置通过后，复用原冻结科学入口和全部cache。22:45:45实查GPU95%、Python PID36267，CPU/GPU小控制max3.188e-13、全尺寸原缓存控制max2.670e-15＜1e-9；当前A/f203.2/D0.75/600nm/q7为14/98、112完整组、4106远端cache（后8个尚未本地读回），无新失败。与商用工程分支分开，不中断或热改其任务。

本次仅续一个3100s科学软预算块，外层3550s+10s硬上限＜1h；不创建定时任务、不自动续下一块。新的明确用户等待授权锚点22:37:57，连续等待最晚23:37:57，不因重连重置。原25文件均未热改，新增独立运维4文件；终态使用`collect_resume_v2.py`全量回收并原验算。具体命令见[[05_CodeNotes/Stage2_Cloud_Reproduction_20261020]]。

## 2026-10-20 20:55 原阶段2云端新增1组本地通过：107/150

唯一云运行20261020124417仍计算，checkpoint_20261020T125411Z实际只读收回/安全解包/原audit-analyze通过107闭合组、3612闭合组依赖精确模式（不含正在算的部分cache）；535行真实物理CSV。新增A/f152.4/D1/600nm/q7，中心比0.2942593271690406，有限源减点源-7.402319358651432e-5，7对5阶max5.74266082914443e-6≤2e-5，9阶未完成，不称最终模式收敛/全谱/OAP/实验精度。原始Gram重建max1.053e-15，未见新增执行失败。

实际结果`work/04_results_and_datasets/system_realism_stage2_cloud_20261020_v1/checkpoint_20261020T125411Z/unpacked/physical_results/actual_sample_reference_ratio.csv`；同snapshot checkpoint_readback/physical_comparison/图及来源SHA齐。20:55远端下一zero组27/98，总cache3639，不能当本地全部验收。运行与固定21:32:04等待截止不变，不创建自动化/第二副本，不干涉等候的commercial任务。[实际复现](05_CodeNotes/Stage2_Cloud_Reproduction_20261020.md)。

## 2026-10-20 20:46 原阶段2新云实际续算，唯一20261020124417

GPU-cloud4090→36.103.199.179连接恢复，用户许可初始化准确20GB vdb，独立数据盘UUID f6a39a1f-2c71-43c1-af42-23c865183f5d挂载；系统盘未格式化。原106组/3530cache的10863文件逐项核SHA，4源仅根位置/云ID接口的归一AST等同，原config/hash/缓存键/float64+complex128/1e-9与2e-5不改。独立原3.11.17/23科学库+CUDA12.0环境pip check/import通过；7本地测试不当科学通过。

唯一nohup **20261020124417**（云运行编号，非Slurm作业）、父16771/首Python16780，RTX4090。云内同CPU原方程小控制paths3.1873e-13/Gram2.0323e-13、200先导6.3191e-16、400/600原尺寸模式全数组max3.6529e-15通过1e-9后才原mode.main；20:45:49首未完组19/98、新5模式3535cache。新完整组计数以闭合组/终态原数组读回为准，旧106/150尚非9阶/全谱/真实OAP/实验精度。回执同名cloud结果cloud_run_001.receipt.json，远端/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/payload/output。[完整实际入口/控制/复现](05_CodeNotes/Stage2_Cloud_Reproduction_20261020.md)。

wait_cloud保留UTC12:32:04原恢复起点，UTC13:32:04/北京时间21:32:04止，不重连重置/取消/重提；GPU入口3550+10s上限、原软预算3100s。无自动化/定时任务。另一commercial工作流等候本GPU，不干涉或关机；阶段0补验仍暂延、旧分支不恢复。下方20:22失联、17:14旧云及旧集群均历史。

## 2026-10-20 20:22 最新启动未成功：新GPU-cloud4090曾连通，随后SSH端口超时

用户要求开启/继续，最新技能及别名为 `GPU-cloud4090`→ubuntu@36.103.199.179:22（paratera_config/shared key），不再连接此前111.14.140.117或旧集群。新实例fresh_cloud_inventory实际查到RTX4090/23028MiB/驱动525.105.17、当时空闲；与旧机不是同一实例，系统49GB，vdb存在但未见fs/挂载。严格IP已知密钥核验成功，没有关闭主机键检查。后3次SSH255/22端口timeout，当前UNKNOWN，未上传/安装/格式化/启动科学进程。已请用户核实例开机/公网IP/同一SSH连接；非科学失败，106/150、3530cache保留。只读/上传助手本地保存、上传未调用，无自动化/后台等待器，等待不因重连重置。[入口与实际失败](05_CodeNotes/Stage2_Cloud_Reproduction_20261020.md)。以下17:14旧云成功仅历史。

## 2026-10-20 17:14 更新：云主机SSH成功，4090与独立数据盘实查

按用户明确命令使用 `id_ed25519_paratera_shared` 加 `IdentitiesOnly=yes`，实际公钥SSH返回0；此前默认身份失败不能当成主机/公钥未授权。新主机RTX4090/24564MiB、驱动595.58.03、无GPU计算进程；独立vdb/ext4数据盘 `/mnt/stack_simu_data` 20GB/约19GB可用，Python3.10.12及tmux/nohup可见。证据同名cloud结果 `probe_20261020T091421Z/`。尚未上传/安装/启动新科学任务，GPU闭合未执行；已请求确认停机/释放保留数据盘及计费规则。原106/150、3530cache不变，下一步仅新云环境与原门槛验算，不切回旧集群。[实际入口](05_CodeNotes/Stage2_Cloud_Reproduction_20261020.md)。

## 2026-10-20 17:07 最新目标：直连云GPU；SSH公钥认证待解决

用户已更新并明确调用GPU技能，唯一新目标为 `ubuntu@111.14.140.117:22`，不再连接旧Paratera账号，不用Slurm。独立 `system_realism_stage2_cloud_20261020_v1` 只读探针实际返回SSH255/公钥拒绝；未进入主机、未上传、未启动云GPU，已请用户提供可用私钥本地路径或绑定公钥，不要求秘密。不能冒称云4090/磁盘/环境已核。旧实际106/150组、3530cache重新读回确认，剩44组/9阶未完成；与另一商用全谱分支分开。认证恢复后先持久盘/计费/现有进程检查、新GPU实际闭合，再原参数接续。无自动化，等待仍≤1h。[实际失败证据及入口](05_CodeNotes/Stage2_Cloud_Reproduction_20261020.md)。下方scxm规则为历史，不继续旧连接。

## 2026-10-20 16:57 最新实际：106/150；scxm685新GPU未提交，控制器DOWN

当前确证结果仍为277286完整验收的106组/3530cache、530行物理CSV；7对5阶16组最大7.090793004205231e-6，9阶未完成。用户已批准新scxm685/gpu_5090。原版本环境在临时盘安装/导入/打包成功，新计算整包/实际node_v6入口5hash/语法已核；计算节点将全种子哈希/仅路径AST后再原driver，尚未执行，不冒认新GPU通过。16:50/53/55三次mgt01 DOWN，queue/sinfo124，真实sbatch均未到、无新submission回执；按GPU技能规则停止尝试，需平台恢复调度，禁止盲重提/换CPU或账号。当前无本项目本地等待器/自动化。机器事实同名results/attempt_outcome_20261020_v1.json；完整26代码/失败/源hash/原始流及[实际复现](05_CodeNotes/Stage2_Scxm685_Reproduction_20261020.md)保留。原v1/v3固定共享环境入口已历史，最新run_node_v6；原资源等待起点16:50不因重连重置、最多1h。

## 2026-10-20 16:00 原阶段2实际106/150与新scxm685

277286已15:57:43 COMPLETED0:0（55分32秒），完整回收并原两读回验收通过106组/3530cache/530行物理CSV，16组7对5阶差最大7.090793004205231e-6，9阶尚无，完整资格未通过。新用户要求更新技能继续，并明确批准scxm685/gpu_5090，不能再用技能错误gpu名或自动回旧账号。独立system_realism_stage2_scxm685_migration_20261020_v1包/15本地门禁通过，run300GB/环境准备；当前新GPU真实状态以新回执/原始日志为准。[实际结果/代码/复现](05_CodeNotes/Stage2_Scxm685_Reproduction_20261020.md)。旧14:28未提交等均历史：本次新鲜证据优先，等待仍≤1h无自动化。

## 2026-10-20 用户最新：所有任务等待不超过1小时

当前原阶段2本地等待器已从12小时版替换为`foreground_wait_1h.py`，保留14:05:12.572618原起点，最晚15:05:12.572618（北京时间）停止等待，不重置计时、不自动重启/重复提交、不擅自取消GPU作业。14:13只终止本项目旧本地PID23308，新入口已实际运行；最新新入口查询仍277248/PENDING(Priority)，本模式尚无新GPU提交/数值。原科学包/95组/2519cache/1e-9与2e-5不变。[实际入口与本地测试](05_CodeNotes/Stage2_New_Account_Reproduction_20261020.md)。以下14:04“12小时”仅为已停用历史，不得照此继续等待。

## 2026-10-20 14:04 原阶段2换账号执行状态

用户授权改用scvk030@NC-N50R5继续原95/150组有限源验算。独立system_realism_stage2_account_migration_20261020_v1迁移7815文件/95组/2519cache远端hash实际通过，Python3.11.17及23固定科学库安装、pip check/导入通过；源/配置/缓存键与1e-9/2e-5不改，新GPU门禁未执行。正式续提前发现新账号另有277248/commercial-v3-smoke/PENDING(Priority)，原模式在sbatch前停止无新回执，未取消另一商用任务/未创建第二等待job。本地deferred_foreground.py实际前台等队列空后按原守卫续算（最多12小时、30秒只读轮询、无定时任务）；本次迁移尚无新物理结果。[本地实际复现和失败链](05_CodeNotes/Stage2_New_Account_Reproduction_20261020.md)，当前机器状态在同名results/migration_ready_and_deferred.json。以下旧账号运行段均历史，不凭旧记录冒认新GPU运行或全谱资格。

## 2026-10-17 当前执行增补：系统完善阶段0–1

20:21用户明确纠正：要继续实际仿真，交付物理输出与失败原因，不接受停在六点先导/状态文档。此前把“不要定时任务、等待输出”解释成先导后停止是执行判断错误。0-6保持删除；新独立system_realism_stage2_modes_run_20261019_v1已实际唯一提交1715988并RUNNING，计算同高斯源GH0/3/5/7/9、5个f/D单因素、A/zero×三波长的原始功率和/匹配点源基准/模式收敛；不是重复先导。原空间/返回/complex128/eps与门槛不改，3点不做虚构全谱ILS；当前为有效理想RF设计假设，非真实OAP/绝对源通量。7文件manifest 2b7dca79e84dae407dc03944410471ab036f7a5acbaa591aef7ba4219314bad6，回执同名results/submission_chunk_001.json。前台只读等待与分块cache，不建定时任务；结果将直接导出物理CSV/图和失败原因，不以索引页代替交付。

**19:27本轮输出已交付：阶段2三波长先导6/6通过。** v2/job1714087实际13:50:22启动、13:54:06 COMPLETED0:0（排队42分45秒、运行3分44秒），wqd10nah11g1/NVIDIA RTX5090，单可见GPU。完整307200字节包unpacked_20261019_192725与原verify_pilot、本地精确配置/字段类型/设备/十四冻结源码hash审计通过；旧场Gram最大差6.106226635438361e-16。仅A/zero×200/400/600nm及单离轴源双偏振有效理想RF端口，不是全谱/模式数/OAP/生产/实机精度资格，阶段0仍12/30。用户最新明确“不要定时任务，等待输出即可”：0-6已实际删除，本次只等待/回收/验收，不自动新提交或推进新科学作业。完整结果、原始数据与复现见Stage2_GPU_Pilot_Results_20261019；以下PENDING/旧UNKNOWN为历史。

13:08最新阶段2：旧1714013已查实12:51:07 FAILED1:0、2分46秒，完整30720字节包/失败专用读回证明cudaErrorNoDevice、0科学点/未执行闭合、scientific_pass=false。原v1不改。独立pilot_v2设备探针、原三核逐字节和配置除version完全不变，8本地测试/AST/14部署hash通过；运维v4旧失败完整读回/无副本/四权限/全部hash后唯一提交**1714087**，13:07:37提交，最新sacct/squeue **PENDING(Priority)**，不是运行。当前回执system_realism_stage2_gpu_pilot_20261019_v2/submission_pilot_001.json，先查同一回执，不重提。5090临时避开失败分配节点wqd10nbj01g1，根因节点/分配/环境未证明，不能称已修复成功。阶段0仍12/30、不chunk010。完整源码/失败/复现见Stage2_GPU_Pilot_v2_Recovery_20261019。

12:52本轮状态查询1714013时SSH255，最新调度状态UNKNOWN；最近成功sacct/squeue为RUNNING（约2分25秒），本轮不能以旧状态冒称仍运行或已终态。原status stdout/stderr/JSON已保留，未重提/迁移/取消/热改，无新增本地科学验收。下一次仍查同一pilot_v1/submission_pilot_001.json；网络失败不当科学失败，不创建副本。

**12:48阶段2已实际启动**：唯一新科学job1714013，stage2_gpu_pilot_v1/submission_pilot_001.json；12:48:10提交、12:48:21启动，排队11秒，gpu_5090/8CPU/1h/wqd10nbj01g1，sacct/squeue均RUNNING。新独立运维v3单SSH重核旧终态/完整本地证据/无副本、四分区（公共5090/4090空0，HP5090空12但拒绝）、两公共test-only允许/两HP拒绝、旧/v5及十二部署全部hash后唯一提交；本次平台表完整，原生备用解析未在本次提交流程启用。科学十二文件manifest仍dda3691bca2aa23eed9f0613fd2daffe696739498a0db77213f7c7d067391c0c。当前只是有限三波长先导运行，尚无验收结果；不热改/迁移/并发，也不续v5/chunk010。终态后完整collect/安全解包/verify_pilot实际读回。代码、运维修复/失败及复现见Stage2_GPU_Pilot_Reproduction_20261019。

12:30本地验收更新：1713766已11:49:21 COMPLETED0:0（53分37秒），完整76492800字节包unpacked_20261019_123004两个verify实际通过，SHA256 7af3be7783b3dccd3a2eb2787a38f0c6c17a145652fc6210d17211588ddbf841。新增large_tilt:roi全谱差8.870681966755001e-14/17留出2.8002076035704704e-7，累计**12/30**、余18；8×643完整cache与large_tilt:window122节点至274.625nm仅完整性通过。阶段0剩余暂延后调度，不提交chunk010，正式资格未豁免。阶段2先导提交前置遇SSH255/不完整sinfo，均尚未到sbatch，不能称排队或运行；后续调度状态以阶段2新复现页及真实回执优先。

用户最新“开始阶段2吧”：当前1713766本块完成/完整回收验收后，**下一科学作业优先阶段2GPU先导，不续提阶段0 chunk010**。独立system_realism_stage2_gpu_pilot_20261019_v1的8新文件+4原端口依赖已本地冻结，5本地测试/AST/A与zero基线证据通过，12文件实际远端部署/hash全通过，manifest dda3691bca2aa23eed9f0613fd2daffe696739498a0db77213f7c7d067391c0c。尚无阶段2sbatch回执/job/GPU结果。提交硬要求chunk009成功终态/真实新snapshot及两个读回报告/无未调查失败、无副本、四候选权限/hash，再ops submit显式submission_pilot_001.json。当前11:25同chunk009实查1713766 RUNNING29分41秒，ROI523/643；原11/30资格与精确缓存保留，不中断/热改/并发。详见Stage2_GPU_Pilot_Reproduction_20261019。正式全谱门槛未豁免，阶段0剩余暂延后调度。

11:12更新：同chunk009回执11:09实查1713766 RUNNING（14分20秒），大倾角ROI288/643至378.375nm；先前SSH255/UNKNOWN被新成功查询更新，未重提/迁移，累计11/30。并行阶段2新增system_realism_stage2_incident_20261019_v1三文件，理想RF介质偏振复场/同网格载波绑定及孔径前相对通量合同，6项本地8×8代数控制/NPZ读回通过，非实际腔/NUFFT/GPU旧场回归或全谱资格。原design/ports/modes/v5保留，下一步原始仪器链与集成控制，详见阶段2复现页。

11:02：当前唯一回执仍1713766/chunk009。最近sacct成功确认RUNNING（4分31秒），随后queue SSH255、再次status SSH255，最新调度状态UNKNOWN，日志保留；不重提、不迁移、不声称已终态/失败，累计11/30不变。阶段2继续独立元数据准备：system_realism_stage2_modes_20261019_v1三文件/20表1640行，6项高斯矩/概率/方向映射结构控制与JSON读回实际通过，GPU/光学模式收敛未执行；原设计/ports/v5未改，详见Stage2_Illumination_Design_Reproduction_20261019。

10:57当前唯一续块1713766 RUNNING，v5/chunk009/submission_chunk_009.json，10:55:43提交/10:55:44启动、排队1秒，gpu_5090/8CPU/1h/wqd10nbj01g3。旧终态/完整验收/无副本、四候选（公共5090空29/4090空0）、两公共允许两HP拒绝、全部依赖/部署hash通过后同冻结源唯一续提，不重提旧1713603。

10:55本地验收：1713603于10:49:27 COMPLETED0:0（51分55秒），完整68894720字节包unpacked_20261019_105031两个verify实际通过，SHA256 6e9a8b0d4351583ab6ab98843cbf08f861da8d0d0289c70ca4c9dbf89cad98bd。新增large_tilt:pupil谱差4.845013279464183e-13/17留出2.800207677955413e-7，累计11/30剩19；7×643完整cache及large_tilt:roi144部分节点至288.375nm完整性通过，部分不签资格。

阶段2并行接口推进：独立system_realism_stage2_ports_20261019_v1四文件已保存，固定接收轴/原始路径Gram及参考通量/模式功率求和合同，8项本地代数和微型有限和控制实际通过（contracts_20261019_1055）；非GPU闭合或光学资格，无外部照明复场与实际原始仪器适配。原设计3文件/v5冻结4文件未改，详见Stage2_Illumination_Design_Reproduction_20261019。

用户最新要求：阶段0补验继续，同时**立即开启阶段2仿真设计**，设计/接口不再串行等待其余4点。独立system_realism_stage2_design_20261019_v1三文件已本地保存，5单因素光路与模式/端口/功率合同冻结为设计清单，4结构测试及manifest实际生成通过，GPU物理尚未执行。详见Low_NA_Illumination_Design_20261019及Stage2_Illumination_Design_Reproduction_20261019。仍唯一1713603运行，最新实查大倾角pupil远端完成、ROI54/643，未新增本地验收（10/30）；不取消/热改/并发第二科学副本，不将阶段2准备当资格放行。

**09:58当前唯一续块1713603 RUNNING**，v5/chunk008/submission_chunk_008.json，09:57:20提交/09:57:32启动、排队12秒，5090/8CPU/1h/wqd10nbj04g1。同冻结manifest不变，旧终态/完整验收/无副本、四候选权限与全部hash通过后唯一续提；公共5090汇总空56（单卡列48）/4090空0、两公共允许/两HP拒绝。累计10/30，从large_tilt:pupil146节点继续，旧1713435已完成。

09:57：1713435已09:49:11 COMPLETED0:0（51分55秒）；61112320字节完整包unpacked_20261019_095503两个verify实际通过。新增zero_tilt:returns谱差5.5285998001863845e-11、raw/normalized闭合5.2458037913538647e-14，instrument累积差8.486196504453591e-6/重放0，累计**10/30**：A与zero_tilt两个固定点五控制齐，剩四固定点20项，整体未放行。6×643完整cache及large_tilt:pupil146部分节点至289.625nm完整性通过。包SHA256 dbb7b909e08704bd6abdacf3ec7c93b4ce587017c2675db31fe18e116bdf62e2；同冻结v5继续chunk008，不重提旧1713435。

**08:58当前唯一续块1713435 RUNNING**，v5/chunk007/submission_chunk_007.json，08:57:02提交/08:57:16启动、排队14秒，5090/8CPU/1h/wqd10nah09g1。完整旧终态/验收/无副本、四分区公共5090空59/4090空0、两公共允许/两HP拒绝及全部hash通过后唯一提交，同冻结manifest不变。累计8/30，从zero_tilt:returns142节点继续，旧1713387已完成。

08:57：1713387已08:52:10 COMPLETED0:0（52分38秒），完整47667200字节包unpacked_20261019_085502两个verify实际通过。新增zero_tilt:window全谱差1.6880385977913193e-10/17留出2.2027834334359397e-8，累计**8/30**、剩22；5×643完整缓存及zero_tilt:returns142部分节点至287.125nm完整性通过，不签返回谱资格。归档SHA256 c456557d5234d6f4895f697d7c70cbe1fa19c22973a3a3aa3c860b25338ae37b。原四冻结源/hash/门槛不变，按chunk007独立回执完整前置续块；旧1713387不当当前运行。

08:07确认1713387 RUNNING，07:59:32启动、排队29秒，wqd10nbm09g5；窗口进度回调2/643。本地新只读inspect_progress核对原精确cache根f732e36c...仍315节点、其他四根各643，输入配置及小GPU闭合日志未见异常；回调较小不当缓存丢失/重算证据，下一轮继续核查推进，未迁移/重提/热改。累计7/30不变。

**07:59当前唯一续块1713387 PENDING(Priority)**，v5/chunk006/submission_chunk_006.json，07:59:03提交，5090/8CPU/1h，同冻结manifest不变。旧终态/完整验收/无副本、四候选公共5090空60/4090空0、两公共test-only允许/两HP拒绝、全部依赖与四部署hash通过后唯一提交。累计7/30，zero_tilt:window从315节点续算；排队不作运行，不重复提交。

07:56：1713351于07:47:35 COMPLETED0:0（51分54秒），40837120字节完整包unpacked_20261019_075459两个verify实际通过；新增zero_tilt:roi全谱差1.3206102877916237e-13/17留出2.2027791368728344e-8，累计**7/30**，剩23。4×643完整缓存及zero_tilt:window 315部分节点至395.25nm完整性通过。归档SHA256 bb2e4c7feff71ec42e4f90dbcc4b0654c9882f2377fa2c9049d4d829210f00c1；原门槛/四冻结文件不变，按chunk006新回执完整前置续块，不重提已完成前驱。

**06:56当前唯一续块1713351 RUNNING**，v5/chunk005/submission_chunk_005.json；06:55:36提交/06:55:41启动、排队5秒，5090/8CPU/1h/wqd10naf02g1。网络前置恢复，旧1713338终态/无副本、四分区公共5090空58/4090空0、两公共允许/两HP拒绝及依赖/四部署hash全部通过后唯一提交；原manifest不变。累计6/30，从zero_tilt:roi 431节点继续，旧失败保留，以下“无已确认新作业”为历史。

06:48续块接口状态：chunk005两次旧终态前置SSH255，均未到sbatch，submission_chunk_005.json不存在；**当前无已确认新作业**，不称排队/运行。1713338已完成并完整本地验收，累计6/30；下次先查新回执，再在无未知提交时完整重做前置续块。原始失败保留，0-6已更新，未重提已完成前驱。

06:47：1713338于06:45:59 COMPLETED0:0，52分07秒。完整34273280字节包unpacked_20261019_064545已两个verify实际读回通过：新增zero_tilt:pupil完整谱差2.4091839634365897e-14、17留出2.2027791035661437e-8，累计**6/30**；3×643完整节点及zero_tilt:roi 431部分节点至467.75nm完整性通过。包SHA256 f3e92c71ba5994b60a871c7be8e93b18be4890796e60b2f8e042bf35eaea7219。整体未放行，剩24项，按同冻结版本chunk005新回执续块，不重提已完成1713338。

**05:54当前唯一续块1713338 RUNNING**，v5/chunk004，05:53:31提交/05:53:52启动、排队21秒，5090/8CPU/1h/wqd10naf02g1，显式submission_chunk_004.json，冻结manifest不变。第一次续块旧终态SSH255未到sbatch/无回执；重核旧1713314 COMPLETED/无副本、四分区公共5090空21/4090空0、两公共允许/两HP拒绝及全部依赖/部署hash后唯一提交。累计5/30，zero_tilt:pupil从379节点继续，不重提已完成前驱。

05:52：1713314于05:37:13 COMPLETED(0:0)，51分55秒；首次collect SSH255/0字节保留，重取完整25978880字节包unpacked_20261019_055035，本地全谱verify及修复后的部分缓存verify_v2实际通过。新增A:returns最大差3.68691743801719e-11、raw/normalized闭合最大1.3100631690576847e-14；A:instrument .002→.00025累积差8.493709148404971e-6、重放0、逐级差均通过2e-5。累计**5/30**，A五控制全部通过但仅一个固定点，剩25项；zero_tilt:pupil部分379节点到435.25nm不签资格。包SHA256 e6cab6d499fb8a9e7c1e190df4a769eed322b15ab0f7c69a8d55e28e79115222。原verify_partial_cache误选无版本号的instrument配置作模板，新增仅本地verify_partial_cache_v2.py修复，冻结四文件/原工具均保留，后续用v2部分缓存工具。

04:52同chunk003回执确认1713314 RUNNING：04:44:55提交/04:45:18启动、排队23秒，5090/8CPU/1h/wqd10nbj04g1，返回16补验449/643节点至479nm。上一UNKNOWN已由实查更新，累计3/30；运行中不迁移/热改，不重提已有回执。

**04:45当前唯一新提交1713314（v5/chunk003），即时调度状态UNKNOWN**：旧1713284完整验收后，首次续块前置SSH255未到sbatch/无新回执；重新完整核查旧终态/无副本、四分区公共5090空22/4090空0、两公共test-only允许/两HP拒绝、全部依赖/部署hash后唯一提交成功，当前回执submission_chunk_003.json。同冻结manifest不变、5090/8CPU/1h；首次提交后状态SSH255，不冒称排队或RUNNING、不重提。累计3/30，395返回节点继续，1713284已完成前驱。

04:42：1713284于04:36:23 COMPLETED(0:0)，52分03秒。完整13905920字节包unpacked_20261019_044224已两个verify实际本地验收：A:window全谱/643节点通过，最大差1.6621837239938486e-10，17留出最大1.3684873095831662e-7；返回16控制部分395节点至445.25nm通过缓存完整性，未签资格。累计**3/30**，剩27项；v5该固定点大窗口完整运行不再OOM，不扩张为所有配置内存保证。包SHA256 865cc343bd567f5d8e73d143ccacb4be284f4929475d90adc859e291f9cb6f1d。按同冻结版本chunk003新回执前置续块，不能重提1713284。

**03:44当前唯一续块1713284 RUNNING**，v5/chunk002，03:44:11提交/03:44:20启动、排队9秒，gpu_5090/8CPU/1h/wqd10nbj04g1，当前回执submission_chunk_002.json。同冻结manifest 5e1399efaa670ec071bf49f216b0ef05d3164e1b742134ae26f557a81fc7b8c6，旧1713218终态/完整本地验收/无副本、四候选（公共5090空15/4090空0）、两公共允许/两HP拒绝及依赖/部署hash均通过后唯一续提。465节点精确缓存继续，不重提已完成前驱；累计2/30不变。

03:42：1713218于03:36:49 COMPLETED(0:0)，运行51分56秒，到内部3100秒预算正常保存465/643窗口节点（至489nm），无OOM、无完整新谱。完整4556800字节包unpacked_20261019_034225已安全解包及两个verify读回通过0完整谱/465部分节点，SHA256 880fcdde67c048f044de1c5d5fa81c4cf6d9c8a26fd4d1fbb285f715be187133。小路径/Gram闭合5.003707553108401e-16/3.885780586188048e-16、有限和1.3348408441191698e-12/分批差0；仅数值实现小控制，不代表完整窗口资格，累计2/30。pending非空且无科学失败，按原冻结v5及独立chunk002回执续块，不重算已缓存节点、不跨实现借用。

02:52同回执确认1713218 RUNNING，已运行7分53秒，窗口进度51/643节点、230.25nm；已超过v4第二节点OOM位置，但不代表全窗口或全谱资格。无新增完整任务，累计2/30；源码不改、作业不迁移，终态后完整回收核验。

**02:45当前唯一作业v5/job1713218 RUNNING**：02:44:33提交/02:44:53启动、排队20秒，gpu_5090/8CPU/1h/wqd10nah09g1，同名results/submission_chunk_001.json。旧1713185终态/无副本、四分区（公共5090空8/4090空0）、两公共test-only允许/两HP拒绝、全部依赖及四文件部署hash通过。manifest SHA256 5e1399efaa670ec071bf49f216b0ef05d3164e1b742134ae26f557a81fc7b8c6。独立v5惰性路径实现，小GPU闭合和正式窗口资格尚待核实；累计2/30。旧v4仅历史，以下旧PENDING/UNKNOWN不当当前状态。

02:42查实1713185于02:26:20 FAILED(1:0)，02:24:04启动、运行2分16秒。v4小路径/Gram闭合分别5.026748538604307e-16/4.996003610813204e-16，有限和1.3348071267438193e-12；完成199nm一个窗口节点后，第二节点预分配全路径8,833,204,224字节失败（已分配19,566,543,872字节）。完整51200字节归档unpacked_20261019_024223已读回，两个verify通过0完整谱/1部分节点，不签发窗口资格，累计仍2/30。独立v5改成惰性逐路径生成并即时积分，保留完整Gram交叉项，节点前回收不可达对象/闲置池；原窗口/采样/精度/门槛不变，GPU验证待执行，旧v4保留。

02:32有界查询同一v4/job1713185，SSH255：服务器无响应，当前状态仍UNKNOWN；证据v4结果/status_20261019_023225_174179.{json,stdout,stderr}。未重提、迁移或修改冻结代码，累计2/30不变，小闭合/窗口进展待连接恢复核实。

v4/job1713185提交后首次sacct/squeue确认PENDING，随后一次状态SSH255，**后续即时状态UNKNOWN**；已存在有效提交回执，不重提、不迁移。以下PENDING仅首次确认快照，不冒称后续仍排队或已运行，下一heartbeat查同一回执。

**2026-10-19 02:24当前唯一新作业1713185 PENDING(Priority)**，02:23:49提交，gpu_5090/8CPU/1h，独立v4，同名结果submission_chunk_001.json。旧1712995终态/无副本、四分区（公共5090空10/公4090空0）、两公共test-only允许/两HP拒绝、全部冻结依赖与v4四文件hash均通过，部署manifest e9ac60040686e52acfc204857d013643432b74c8423e452f1c94aafa02dacecb。接口恢复后实际唯一提交，GPU流式闭合及大窗口是否可运行尚待核实；累计2/30保留，不称修复已成功。pending尚无output导致progress读取非零只是日志缺项，不否定有效sacct/squeue排队、不重提。以下“未提交”为历史。

**2026-10-19 本轮最新：1712995已02:06:36 FAILED(1:0)，当前无已确认新提交。** A:roi完整全谱与2×643节点已随15646720字节完整包unpacked_20261019_021312本地核验通过，累计2/30；随后4608/2.4mm窗口在原paths复制/堆叠明确CuPy OOM（已分配27292395008字节、再申请679477248字节失败），不是数值门槛失败。独立 `system_realism_nominal_qualification_20261019_v4` 已保存路径预分配/逐路径Gram实现与小GPU闭合，保持原采样/窗口/门槛，余28项，不重算v3已通过两项。三次v4前置查询分别旧终态SSH255、hp_4090 test-only连接255、旧终态255，均未到提交步骤且无submission_chunk_001.json；没有新作业可查询，不冒充排队。后续先确认回执不存在，再以v4 ops submit --receipt新回执重做旧终态/无副本/四分区权限/hash；若远端目录已存在，先查部署证据，不盲重提。v3冻结代码/全部失败和已通过结果原样保留，以下RUNNING为历史。

**2026-10-19 01:24当前唯一续块1712995 RUNNING**，chunk002，01:24:35提交/01:24:38启动，排队3秒，gpu_5090/8CPU/1h，节点wqd10nbj02g1。同冻结v3/固定output，显式回执submission_chunk_002.json，旧1712866已01:21:14 COMPLETED(0:0)，运行51分55秒。完整8007680字节归档unpacked_20261019_012223已本地验收：interior_A:pupil全谱加密最大差7.749356711883593e-14，17留出最大1.368487519415318e-7，小有限和相对差1.0656249179042382e-12/分批差0；643完整pupil缓存及17节点ROI部分缓存形状/参数/有限性/波长/hash通过。累计1/30项通过，剩29；不等于整体数值资格。旧终态/无副本/四分区/test-only/hash重查后才续，源码未改，以下1712866 RUNNING为历史。

**2026-10-19 00:29当前唯一作业1712866 RUNNING**，00:29:17提交/00:29:19启动，排队2秒，gpu_5090/8CPU/1h，节点wqd10nah09g1；代码/结果 `system_realism_nominal_qualification_20261019_v3`，当前回执submission_chunk_001.json。v2/job1712863于00:28:01 FAILED，44秒，分批包装漏转发Plan接口（执行适配错误，不是数值失败）；完整30720字节包已本地unpacked_20261019_002748保留。v3修复Plan转发，并对小闭合点在全域均匀选点；采样/物理/门槛不变、各版独立且不热改。旧终态/无副本/四分区及权限/hash再次通过，新manifest aeffae168a11fc07cae3f6957cddb9c0a493874ec950cc3836dfa34e221fdeab。尚无完整新谱资格，以下v1/v2状态均历史。

**2026-10-19 00:27当前唯一新作业1712863 PENDING(Priority)**，00:26:53提交，gpu_5090/8CPU/1h，分支改为 `system_realism_nominal_qualification_20261019_v2`、显式回执submission_chunk_001.json。v1/job1712859已00:24:09 FAILED(1:0)，仅完成首节点，cuFINUFFT setpts报错；完整40960字节归档和stderr已本地回收unpacked_20261019_002435，保留失败，不算数值门槛失败。v2只分批独立NUFFT变换及释放闲置池，精度/采样/门槛不变，加入小有限和/未分批对照闭合。旧终态/无副本/四分区权限/hash复查成功，未热改v1或迁移运行作业；v2尚无科学通过结论。以下1712859 RUNNING为历史。

2026-10-19当前实际运行 **1712859**（新nominal_qualification分支chunk001），00:20:35提交、00:20:42启动，gpu_5090/8CPU/1h，排队7秒；00:22:44确认RUNNING/CUDA加载正常，尚无任务完成。显式回执`work/04_results_and_datasets/system_realism_nominal_qualification_20261019_v1/submission_chunk_001.json`，用新ops.py status/collect；旧fullgrid仅只读参照。后台0-6已更新到最新授权，不能再因材料缺项停止推进。运行中不热改源码、不迁移、不重提。

**2026-10-19 用户最新授权覆盖旧材料等待策略**：跳过材料改进，沿用原名义材料/源谱/QE/ILS设置，继续剩余全谱数值补验，通过后阶段2低NA照明，再依计划推进2–6。材料阶段是用户豁免，不标为验证通过；不等待PMMA全文、不导入未合格代理，不降低数值门槛。新独立分支 `system_realism_nominal_qualification_20261019_v1`，六固定点3072/fine参照，逐项加密pupil、ROI、同间距窗口、返回16及仪器.00025；新输出/缓存和独立回执，旧fullgrid不再续提。低NA初始光路与验证合同见[设计页](04_Experiments/Low_NA_Illumination_Design_20261019.md)。以下08:24等材料先行要求仅历史。

08:24资格账本已补至主报告：fullgrid六点全谱网格通过不等于全项资格；瞳面/ROI/窗口与返回截断仍仅四波长证据，严格仪器加密仅两基线几何。先冻结覆盖保护区的具名材料，再补缺项全谱复核，不移植旧材料证书、不降低门槛。无新材料输入或GPU提交，0–1仍未放行。

08:16访问核实：Roychowdhury2020的登记PDF入口重定向出版社购买页（不是PDF全文）；无完整振子/数值表，不买文献或绕过限制。已向用户请求如有学校权限可提供原文及补充数据；仍可自主做剩余资格梳理/其他公开来源核查，不把等待某单一文献当全部任务结束。fullgrid已完成不再重提，0–1未放行，2–6未执行。

08:06下一材料路线：Roychowdhury等2020 DOI10.1116/1.5095422的出版社登记摘要报告PMMA191–1688nm，可能补齐保护区；Crossref原始响应已本地保存，AIP正文403保留。下一步核对Crossref给出的公开PDF/补充表（URL见主报告08:06），不能从摘要拼n/k或称已资格通过；不重复运行已存在报告的probe。fullgrid已结束，无新GPU作业；整体0–1仍未放行。

07:56增补：Chen/Lee原始PDF已本地保存、Fig6/7实际渲染/视觉核对；多材料短波n曲线靠近/交叉，k粗纵轴不支持精密吸收误差界，因此未数字化或替换Hong输入。代码/证据在system_realism_material_review_20261018_v1同名分析与结果目录，逐文件索引已同步；0–1仍未整体放行，无新GPU作业。避免重复下载（脚本目标存在即拒绝）。

07:47材料筛查增补：找到Chen/Lee2000原始论文（DOI10.1295/polymj.32.67，机构全文）含纯MMA配方E及190–900nm n/k研究，可作为新具名代理来源候选；尚无原始数值表/定量误差，不把k近零当精确零、不拼接成已验证边缘输入。详见主报告07:47记录。无新作业，fullgrid保持结束，0–1未整体放行；下一步核实可用数据及其误差，而非继续轮询已完成job。

07:37最新：**全谱空间审计12/12任务、6/6配对全部完成并本地读回通过**。1708536于07:26:54 COMPLETED(0:0)，排队24秒、运行18分36秒，continuation.pending为空，**不再提交fullgrid续块**。终态完整归档unpacked_20261018_073503及84,613,120字节full_archive_1708536_20261018_073503.tar已回收并核验全部全谱/12×643缓存/日志。最大配对差1.104918868743976e-5（原门槛2e-5），最后lower_edge差7.109866732912806e-6。此为六个固定点、fine pupil/ROI、2048→3072的全谱检查，不是全bounds认证，不能反写默认512核合格。整体stage0_release仍false，**下一步汇总阶段0剩余收敛边界及处理阶段1材料边缘/插值/代理替换资格**，未放行前不进入2–6。以下运行状态均历史；后台仍跟进整体任务，尚未最终交付。

07:08:48确认当前1708536 **RUNNING**，Start07:08:18，排队24秒，节点wqd10nbj04g1；chunk008唯一副本，CUDA加载正常，以下PENDING为历史。一次跟查SSH失败仅记UNKNOWN，再查成功确认，不重提。

07:08最新：当前唯一续块 **1708536**（chunk008，gpu_5090/8CPU/1小时），07:07:54提交、07:08:04 PENDING(Priority)。旧1708488于07:00:02 COMPLETED(0:0)，排队27秒、运行51分53秒；完整归档unpacked_20261018_070436已核验十一组全谱/五配对及缓存，最后lower_edge:3072保存456/643节点至483.375nm。两次前置SSH255均未产生chunk008回执，重查旧终态/无副本/四分区权限/四项hash后才唯一续提。整体0–1仍未放行，下文旧job仅历史，当前查询回收指定submission_chunk_008.json。

06:45最新：1708488继续RUNNING（36分49秒），science_20261018_064433已回收并实际核验11/12组完整谱；新增lower_edge:2048留出最大差2.0956798912896701e-7通过。配对仍5/6，仅余lower_edge:3072；阶段0–1未整体放行，无新提交或源码改动。

06:25最新：1708488仍RUNNING（16分50秒），science_20261018_062435已取回并实际本地核验10/12组完整谱、5/6组全谱网格配对。新增zero_tilt的2048→3072最大差1.761360068353035e-6（ROI0，232.82nm）通过原2e-5门槛；余lower_edge两网格。阶段0–1仍未整体放行，2–6未执行；运行中不迁移或重提。

06:08:21确认当前1708488 **RUNNING**，Start06:08:09，实际排队27秒，节点wqd10nah09g5；chunk007唯一运行副本，以下PENDING为提交后瞬时记录。

06:07最新：当前唯一续块 **1708488**，gpu_5090/8CPU/1小时，回执submission_chunk_007.json；06:07:49确认PENDING(Priority)，06:07:42提交。旧1708384已05:59:28 COMPLETED(0:0)，运行52分31秒、排队13秒。完整归档unpacked_20261018_060444已实际核验9组全谱/4配对，zero_tilt:3072缓存621/643节点至586.5nm；同冻结源/固定output恢复。首次续提前置gpu_4090权限查询SSH255，无新回执；重查旧终态/无副本/四分区及权限/四项hash后才唯一提交。阶段0–1仍未放行，以下旧状态为历史。

05:35最新实时确认1708384 **RUNNING**（28分07秒），当前唯一chunk006，运行中不迁移。science_20261018_053444已实际取回并本地核验9/12组完整谱；新增zero_tilt:2048留出最大差2.2040845704118794e-8通过，配对仍4/6。余zero_tilt:3072及lower_edge两网格；阶段0–1仍未放行。首次非原子快照归档遇progress文件替换失败，保留后重取成功。下文05:07为历史提交记录。

**05:07后当前唯一续块1708384已提交**，gpu_5090/8CPU/1小时，当前回执 `work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/submission_chunk_006.json`，所有查询回收需显式指定chunk006。1708343于05:00:15 COMPLETED(0:0)，排队13秒、运行51分57秒；完整归档unpacked_20261018_050433及八组全谱/四配对/缓存本地核验通过，zero_tilt:2048缓存177节点至309nm。终态/无活跃副本/四分区/test-only/部署hash全部重查成功后才同冻结源续提。累计8/12任务、4/6配对通过，仍余zero_tilt和lower_edge两网格；0–1未整体放行，2–6未执行。

04:55最新：1708343仍RUNNING，interior_B两网格完整全谱配对已本地回收核验通过，最大差6.7592334570543144e-6（原门槛2e-5）；新增3072留出最大差1.942040170899162e-7。science_20261018_045439保存八组完整谱及local_verification，累计8/12任务、4/6配对通过，余zero_tilt/lower_edge各两网格。仍用chunk005；未签发阶段0–1，运行中不迁移或重提，终态再取完整缓存。

04:25例行核验：1708343仍RUNNING，新增interior_B:2048完整谱已回收science_20261018_042442并本地读回通过；累计7/12任务，配对仍3/6，interior_B:3072尚未完成，不能签发该算例空间配对资格。新增谱5×20001、精确轴/有限性/hash/17留出核验通过，留出最大差1.9543668855481755e-7。唯一回执仍chunk005，无新提交或源码改动；整体0–1未放行。

04:08:46实时确认当前1708343 **RUNNING**，Start04:08:18、排队13秒，节点wqd10nah10g5；唯一查询回执chunk005。首次跟查SSH失败仅记UNKNOWN，再查确认运行，未重提。以下PENDING为历史瞬时状态。

**04:08最新：唯一第五块1708343已提交，04:08:10为PENDING(Priority)**；回执 `work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/submission_chunk_005.json`，单gpu_5090/8CPU/1小时。同冻结版本/固定output恢复interior_B:2048的434节点缓存，当前6/12任务、3/6配对通过。1708259已COMPLETED(0:0)，排队27秒、运行52分35秒；完整归档unpacked_20261018_040453及全谱/缓存/日志已验证。两次SSH前置失败均无实际提交，确认无chunk005后完整重查旧终态/无副本/四分区/权限/hash才成功提交。当前查询必须指定chunk005；0–1未整体放行，2–6未执行。

03:45实时核查1708259仍RUNNING；新增interior_A:3072完整谱已取回science_20261018_034434并本地读回核验，累计6/12任务、3/6全谱配对通过。interior_A网格差3.518761202192522e-6低于2e-5、17留出最大差1.3684876254416167e-7；其余六任务未完成。当前唯一回执chunk004，完整缓存待该块终态回收；阶段0–1尚未整体放行。

03:06:32实时确认1708259 **RUNNING**，Start03:06:09，排队27秒，节点wqd10naf02g2；当前唯一回执chunk004，不迁移运行中作业。16个本地Python语法通过，冻结核未改。

**03:06最新：第四块1708259已唯一提交，PENDING(Priority)**，提交03:05:42，gpu_5090/8CPU/1小时；当前回执同名fullgrid结果目录submission_chunk_004.json，查询必须显式指定该回执。旧1708188终态及完整缓存已核验，squeue恢复返回空活跃列表后重新查四分区/权限/四部署hash，resume_chunk_v2.py才提交；不将早前UNKNOWN当无副本。scontrol只读替代探测也确认唯一1708259排队，local_squeue探测SSH255不据此否定有效结果。科学仍5/12任务、2/6配对通过，0–1未放行、2–6未执行。

02:55后续查：仍未提交第四块，chunk004回执不存在。原8秒合并前置查询再次124；另存本地resume_chunk_v2.py逐项独立30秒远端界限/45秒SSH界限，确认旧1708188终态正常，明确卡在squeue活跃作业查询，30秒仍124。probe_scheduler.py核实远端squeue/sinfo/sacct解析到/usr/bin及/bin，未证明存在另一可靠接口。当前活跃列表UNKNOWN，不等于排队；继续接口诊断，禁止绕过无副本检查。冻结GPU源四项hash不变，原失败入口均保留。

**02:47后最新：1708188已COMPLETED(0:0)，当前无已确认新提交。** 第三块排队24秒、运行52分37秒，五组全谱/完整缓存及日志已归档至unpacked_20261018_024458并本地核验；累计5/12任务、2/6配对通过，余7项。interior_A:3072缓存55节点至232.75nm。两次续块前置资源/活跃任务查询返回124超时，均在实际提交前停止，chunk004回执不存在；状态UNKNOWN不能当排队，不可声称新作业运行。下次先完整核查无活跃副本/旧终态/四分区权限/hash，再用resume_chunk.py --previous-receipt <chunk003> --receipt <chunk004>续同冻结版本；已有回执时先协调，禁止重复提交。0–1仍未整体放行。

02:25核查：1708188仍RUNNING，新增upper_edge:3072完整谱已回收并本地读回通过；当前4/12任务完成、两个全谱网格配对通过。上边界2048→3072最大差9.632587524621705e-6（原门槛2e-5），17留出最大差2.5699623451558296e-7。科学快照science_20261018_022459，非原子运行中取回；完整缓存/终态归档留待该块结束。仍使用chunk003回执，0–1未整体放行，2–6未执行。

01:50:36最新实时确认：1708188 **RUNNING**，01:49:37提交、01:50:01启动，排队24秒，节点wqd10nah11g1；不迁移运行作业。当前chunk003回执为唯一查询入口。

**2026-10-18 01:50后最新：唯一续块1708188已提交**，同冻结fullgrid_v1、gpu_5090/8CPU/1小时；当前回执 `work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/submission_chunk_003.json`，状态用chunk_ops.py显式指定该回执核对。1708056已COMPLETED(0:0)，排队25秒、运行52分39秒；已完成3/12任务，余9项。首个大倾角完整全谱2048→3072差1.104918868743976e-5，通过2e-5门槛；不代表0–1整体放行。完整归档及三组全谱已回收校验，upper_edge:3072缓存273节点保留续跑。两次前置查询失败（SSH255、资源表不一致）均未到提交，未创建副本；成功重查旧终态/四分区/权限/源码hash后才续提。材料边缘等资格仍未通过，2–6未执行。

**10月18日00:04后最新：当前唯一续块1708056**，仍为 `system_realism_stage0_fullgrid_20261017_v1` 冻结版本/固定remote与output。原1707897于22:52:12完成，内部截止保留未完成3072任务；终态完整归档、科学NPZ及643/518有效cache节点已本地验证。当前独立回执 `work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/submission_chunk_002.json`，查询用同代码目录chunk_ops.py --receipt <该路径>；轻量回收用collect_chunk_science.py --receipt <该路径>。原submission.json只指旧作业，不覆盖。阶段0–1仍未整体放行，详细记录见阶段页，不重提任何已有回执或热改核。

最新21:58后：1707885严格仪器内部网格对照终态完成、两同算例全谱各级差与累计差均过2e-5。当前唯一新作业 **1707897**，`system_realism_stage0_fullgrid_20261017_v1`（同名work/02代码与04结果，远端/data/run01/scxl838/同名）；做六点2048/3072完整全谱空间对照，逐节点缓存续块。先核对该目录submission.json和job_ops.py/pending_resources.py，不重提旧作业。材料边缘、全谱空间等仍未全部合格，不放行2–6；细节汇总至阶段记录。

最新21:38后：1707860已完成，六点更细网格及返回截断采样通过（不改旧粗网格失败），阶段0–1仍未整体放行。当前唯一后续作业 **1707885**，代码/结果 `system_realism_stage0_instrument_20261017_v1`，查该目录job_ops.py/submission.json；只隔离两同算例完整200–600nm内部仪器网格加密，原几何缓存只读。不要重提1707783或1707860。当前运行/等待以有界实时查询为准，完整记录见阶段页。

2026-10-17晚间后台更新：1707783已COMPLETED(0:0)，两全谱重放通过，但六点空间采样有两点未过2e-5；未放行0–1或2–6。独立补充审计作业 **1707860**，代码/结果 `system_realism_stage0_refinement_20261017_v1`，检查3072/3584网格及12→16返回，不改旧冻结核。当前查询/回收使用该目录job_ops.py及submission.json，具体状态以实时有界查询为准，超时UNKNOWN。后台heartbeat 0-6继续；不要因旧1707783已完成就反复提交或恢复旧28组任务。完整证据仍汇总至下方阶段记录。

用户已批准先执行[系统完善计划](04_Experiments/System_Realism_Upgrade_Plan_20261017.md)的0–1，通过后才推进2–6；本轮优先开源系统设计、低NA照明与实体接收输入。独立作业1707779因worker模块入口失败退出并保留；独立v2作业1707783已提交。最新状态、来源缺口和放行条件统一见[阶段记录](04_Experiments/System_Realism_Stage01_20261017.md)，[本地复现入口](05_CodeNotes/System_Realism_Reproduction_20261017.md)。不将提交/运行/优化器成功当作科学资格，不热改冻结核，不自动恢复此前28点扩展或替换网页内核。下文正式TMM历史基线保留，不因本增补改写。

> [!IMPORTANT] 使用方式
> 新开对话时优先读取本页。除非任务明确要求追溯历史，不要从 V1–V17 或旧版项目上下文重新推导当前方案。

## 一句话结论

当前项目采用 **200–600 nm、EQ-99X、0.1° nominal angle、0.01° 测角不确定度、combined in_spec、固定测量角的五结构参数 strict TMM GPU 反演**；下一阶段重点已从继续调 wavelength nuisance 或增大角度，转向自由空间 reference-flat 实验系统设计和真实光谱闭环验证。

## 当前目标

\[
\mathbf p=[L_{\rm Air},d_{\rm HSQ},d_{\rm PSS},d_{\rm SOC},d_{\rm TiO_2}]
\]

通过宽带反射光谱联合反演约 \(100\,\mu\mathrm m\) Air cavity 绝对腔长以及四层薄膜厚度。Air cavity 的另一端作为绝对高度参考面，因此 \(L_{\rm Air}\) 是绝对高度测量核心。

## 当前正式仿真配置

| 项目 | 当前口径 |
|---|---|
| 数据生成 | 本地 StackRT；生成端与反演端保留必要 model mismatch |
| 反演模型 | strict TMM；source、QE、ILS、材料色散均建模 |
| 波段 / 步长 | **200–600 nm / 0.02 nm** reported wavelength step |
| 光源 | **EQ-99X** |
| 数值后端 | GPU CuPy float64/complex128；batched TMM、full ILS、GPU local/Jacobian |
| 自由参数 | Air、HSQ、PSS、SOC、TiO2 共 5 个结构参数 |
| 角度处理 | 独立测量角作为 forward model 固定输入；不拟合 Angle，不使用 MAP 角度先验 |
| nominal angle / 测角不确定度 | **0.1° / 0.01°** |
| 默认噪声 | **combined_in_spec**；除非特别说明，不再默认 typical |
| 正式统计 | 同 realization 严格配对；通常 50 realizations |

## 已锁定的关键决策

1. 正式波段固定为 **200–600 nm**。220–580 nm、200–800 nm 等仅保留为历史敏感度或方案比较。
2. 当前暂不采用多角度联合拟合，也不使用难以实现的 0° 作为 nominal angle。
3. 单角度 nominal angle 保留 **0.1°**；增大单一角度没有结构精度收益，并会放大测角误差传播。
4. wavelength nuisance 方向暂时搁置；V19/V20 保留为方法验证，不继续作为近期主线。
5. 实验结构主方案为 **自由空间 reference-flat**；fiber-end Fabry–Pérot 仅作为紧凑化备选。
6. 不能把 spectral RMSE 或 Fisher 信息指标的改善直接等同于 Air/film 反演精度改善。
7. 所有模式比较必须复用相同 realization、结构真值和噪声种子；oracle 信息必须与普通优化严格隔离。

## 当前主要仿真结论

### V18：combined in_spec 基线

50 realizations：Air mean absolute error **3.31296 nm**，film MAE **3.56984 nm**。这是后续 wavelength nuisance 配对比较的 baseline。

### V19：三参数低维 wavelength profile nuisance

反演端使用

\[
\delta\lambda(\lambda)=a_0+a_1x+a_2x^2
\]

生成端仍使用 high-order wavelength calibration residual，未将当前 realization 的真实 residual 用于 profile 初始化、搜索或 ranking，避免 inverse crime。

| 模式 | Air mean abs error (nm) | film MAE (nm) | spectral RMSE |
|---|---:|---:|---:|
| baseline | 3.31296 | 3.56984 | 0.0264977 |
| profile nuisance | 3.81745 | 2.87482 | 0.0192687 |
| oracle wavelength | 1.22419 | 1.03792 | 0.0107878 |

- profile 的 film MAE 改善约 **19.5%**，但 Air 误差恶化。
- spectral RMSE 改善约 **27.3%**，50/50 realizations 均下降。
- Air 过拟合 **31/50**；nuisance 控制量触界 **27/50**。
- 结论：存在明显 Air–wavelength degeneracy，低维 profile nuisance 不能可靠自校正未知波长误差。

### V20：独立 residual pool 的 marginalized 方法验证

- 独立 seed 生成 **32 条** residual curves；不含当前 realization 的真实 residual，也不含 oracle residual。
- Air mean absolute error：3.31296 → **2.7027 nm**，改善 **18.42%**。
- film MAE：3.56984 → **2.3957 nm**，改善 **32.89%**。
- 但 ESS 均值约 **1/32**，实际接近选择 pool 中一条 curve，并非稳定的概率边缘化。

因此 V20 仅作为纯方法验证；没有真实标定 residual 分布前，不作为正式反演方案。

### V18 单角度扫描与 oracle-angle 对照

固定 \(\sigma_\theta=0.01^\circ\) 时：

| nominal angle | measured-angle Air mean abs error (nm) |
|---:|---:|
| 0.1° | 3.276 |
| 0.5° | 5.353 |
| 0.8° | 7.523 |
| 1.0° | 9.044 |
| 1.5° | 13.315 |

film MAE 基本不随角度改善。使用 true angle 的 oracle-angle 对照中：

- 0.1°–1.5° Air mean absolute error 始终约 **2.91–3.04 nm**；
- film MAE 约 **3.58–3.64 nm**；
- \(\sigma_{\min}\) 和 logdet 均不支持“大角度结构信息更多”；
- 五个角度均通过 50/50 strict closure。

\[
\boxed{\text{增大单一入射角没有结构精度收益}}
\]

大角度恶化主要来自 0.01° 测角误差传播，因此 nominal angle 保留 0.1°。

## 当前实验结构主方案

\[
\text{EQ-99X}\rightarrow\text{OAP 反射式收集/准直}
\rightarrow\text{空间/孔径光阑}
\rightarrow45^\circ\text{宽带分光镜}
\rightarrow\text{reference flat}
\rightarrow100\,\mu\mathrm m\text{ Air cavity}
\rightarrow\text{wafer multilayer}
\]

- 45° 分光镜只负责入射/返回光分离，不构成测量腔。
- 真正测量腔是 **reference flat 下表面 ↔ 光刻胶顶表面**；下表面同时作为绝对高度基准。
- reference flat 优先 UV-grade fused silica；上表面采用 AR 或小楔角抑制 ghost；下表面先采用低反射 Fresnel reference，保持 low finesse。
- 样品处采用低 NA、近似准直照明，不采用强聚焦光斑。
- 光斑尺寸由允许 angular spread 反推；通过 sample-plane imaging + ROI aperture 将测量区域限制在约 **100–200 μm**，减少大范围表面起伏平均。

## 光纤备选方案

\[
\text{fiber endface}\leftrightarrow100\,\mu\mathrm m\text{ Air}\leftrightarrow\text{wafer}
\]

200–600 nm 全波段稳定单模光纤实现难度高；裸 fiber endface 发散角远大于 0.1°；forward model 还需角谱积分和 recoupling efficiency。端面反射率不能默认 50%，后续应比较裸端面约 4%、5–10% 和 50%。因此 fiber-end FP 仅作备选/验证方案。

## 当前模型边界

现有仿真尚未显式包含：有限光斑与样品面空间平均、angular spread/NA、光斑移动/重叠/形变、角度变化导致的 footprint、接收孔径与回耦、reference-flat 上表面 ghost、样品横向膜厚和腔长不均匀性。

因此角度扫描结论只适用于“单一平面波角度 + 当前光谱噪声模型”，不能替代真实光机系统验证。

## 暂停或不再默认采用

- 增大单一入射角或近期开展多角度联合拟合；
- 继续调三参数 wavelength profile nuisance；
- 将 V20 synthetic pool 当作正式概率边缘化；
- 使用 0° nominal angle；
- 默认 typical 噪声等级；
- 混合不同噪声等级或类型后报告一个总均值。

## 下一阶段重点

1. 设计自由空间 reference-flat 实验系统和机械结构。
2. 明确 EQ-99X → OAP → sample 的实际 angular distribution。
3. 根据 angular spread、ROI 和信噪比确定 illumination beam diameter。
4. 确定 100–200 μm ROI 的 sample-plane imaging 与孔径方案。
5. 明确 reference-flat 材料、楔角/AR、下表面反射率、安装方式和 100 μm cavity 稳定性。
6. 获取真实 sample/reference/dark 光谱，验证 strict TMM forward model closure。
7. 获取真实 wavelength calibration residual 后，再评估 PCA、外部 sample pool 或 marginalized nuisance。

## 未解决问题

- OAP、光阑和样品位置形成的实际角度分布。
- 0.01° 测角能力在安装和长期漂移下的可持续性。
- reference flat 的面形、平行度、楔角、反射率和安装稳定性要求。
- 100 μm cavity 的倾斜、振动、热漂移误差预算。
- ROI、光斑直径、NA 与收光效率/SNR 的折中。
- 真实 wavelength residual 的统计结构和跨次稳定性。
- V20 likelihood 尺度、pool 尺寸与 ESS 退化。
- 实测光谱能否通过 sample/reference/dark 校正与 strict TMM 达成 closure。

## 后续执行约束

- 新任务开始前先读取本页，以这里的最新决策为默认值。
- 数据集在本地用 StackRT 生成；远端只上传当前任务所需代码和数据。
- GPU 正式仿真保留配置、seed、哈希、Slurm job、closure 和结果审计信息。
- Air error、film MAE、spectral RMSE、boundary/quality 分别报告。
- oracle 信息不得进入普通模式的初始化、搜索、candidate ranking 或优化。
- 原始数据和历史结果不删除、不覆盖；新版本输出使用独立目录。

## 关键来源路径

- V18 baseline：`work/04_results_and_datasets/v18_combined_in_spec_50_gpu_job1566102_20260907/results/`
- V19 wavelength nuisance：`work/04_results_and_datasets/v19_wavelength_nuisance_50_gpu_job1569717_20260908/results/`
- V20 independent pool：`work/04_results_and_datasets/v20_independent_pool_marginalized_50_gpu_job1572914_20260909/results/`
- V18 measured-angle sweep：`work/04_results_and_datasets/static_stackrt_v18_angle_sweep_200_600_in_spec_50_20260911_121512/analysis/`
- V18 oracle-angle：`work/04_results_and_datasets/static_stackrt_v18_angle_sweep_200_600_in_spec_50_20260911_121512/oracle_angle/analysis/`
- GPU 代码：`work/02_analysis_code/gpu_acc/v18_optimizer/`、`v19_optimizer/`、`v20_optimizer/`

## 历史上下文说明

`wiki/01_Projects/STACK_simu_project_context.md` 是 2026 年 7 月动态时间序列/FFT 任务的历史页面，已标记 stale，不再是当前项目入口。
