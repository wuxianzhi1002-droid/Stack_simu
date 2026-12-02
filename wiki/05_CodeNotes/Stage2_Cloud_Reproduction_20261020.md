---
type: code_note
status: draft
created: 2026-10-20
updated: 2026-10-20
sources:
  - ../../work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/
  - ../../work/04_results_and_datasets/system_realism_stage2_cloud_20261020_v1/
tags: [stage2, cloud-gpu, migration]
---

# 原阶段2迁移到直连云GPU：实际执行与阻碍

## 当前结果与失败原因

### 2026-10-21 10:16：003终态122组5232cache完整读回，导出610行实际结果

run20261020172611及guard均退出0；科学循环3102.41381945s，含控制3134.965398296s，按冻结预算自然结束不是失败。10:13:06GPU0%/0MiB且无计算进程。本轮按用户“当前结果”仅检查/收回/数据分析，不启动新的GPU任务。

实际执行`collect_resume_v3.py --sequence 003`：收回46,330,210 B包SHA256 `f1d8aceac9fdc1e1efa046e6e1182c0726466f45f3aec7735d12262dd765a023`，原安全长路径解包和verify_migration/verify_modes通过122/150、5232cache、精确输入/shape/hash/有限性/Gram功率重建，cloud CPU/GPU和finished检查也通过。快照`../../work/04_results_and_datasets/system_realism_stage2_cloud_20261020_v1/collection_20261020172611_20261021T021312Z/unpacked/`保留完整原始输出和读回报告，非只读文档。

新增本地纯数据导出`summarize_collection.py --snapshot <上述快照>`，只读取已验收原数组/报告，不执行物理模型、拟合或网络；生成physical_summary/actual_sample_reference_ratio.csv（610行）与summary.json。CSV行数/两组9阶中心比值已实际读回，7目录静态测试通过；代码SHA及原migration读回SHA在summary内，所有34源文件hash在static_tests_20261021T021541Z/report.json。

点源/3/5/7阶各30齐，9阶2/30、剩28组。首两组f203.2/D1/200nm注册7→9最大五ROI差：A为1.6455960112349288e-6，zero为1.2692269434344539e-6；两者此前5→7亦过2e-5，因此该两组sampled_mode_converged=true。A中心ROI样品/参考比0.315746910501362，有限源减匹配点源+4.8839812152146056e-5；zero中心比0.23026287800514458、差-1.0715610156844524e-4。这是各自固定材料/几何下的有限源差，不是A/zero差归为纯倾角，也不是L/膜厚反演误差。下一A/f203.2/D1/400/q9只有52/162模式，未签完整组。全谱/OAP/实验精度/完整模式资格仍未通过。

复现（仓库根、原本地Python、PYTHONUTF8=1）：

```powershell
# 这次003完整collection已存在，勿重复收回或覆盖其验算报告。
python work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/collect_resume_v3.py --sequence 003
python work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/summarize_collection.py --snapshot work/04_results_and_datasets/system_realism_stage2_cloud_20261020_v1/collection_20261020172611_20261021T021312Z/unpacked
```

原数据/代码/配置/缓存/环境/失败均保留，已存在physical_summary拒绝覆盖。独立NA任务此前只确认预约创建，当前无可核验开发或实验结果，不能用本阶段首两组9阶收敛冒充NA×中心角反演矩阵；也不将另一OAP分支06:15工作混入。

### 2026-10-21 01:27：用户明确启动GPU，003唯一云运行实际启动

01:27:50实际补核：全尺寸原缓存重放max3.793360900133368e-15≤1e-9，GPU94%，远端已118闭合组/4672cache；新增zero/D1.5/400/q7中心比0.2615303739718749、7对5阶max2.925969934453043e-6过2e-5，下一A/D1.5/600/q7为4/98。新118组未终态本地全读回，正式已验收仍117组；没有把远端输出当生产资格。

先核117组/4666cache原终态读回，再只读实查GPU空闲/共享锁空闲、原磁盘UUID和GPU UUID；未改冻结科学入口/CPU物理/精度/门槛/种子/配置。新增独立`resume_cloud_v3.py`参数化显式sequence/snapshot及一次等待授权、`resume_guard_v3.sh`持有同一全局flock并检查前驱/14,308文件hash/环境pip freeze、`test_resume_v3.py`4安全测试、`collect_resume_v3.py`当前manifest/guard的终态全输出收回。4新测试+原目录7测试实际通过，source hash见同名results/static_tests_20261020T172622Z/report.json；collector本轮仅AST，待003终态实际执行。

云run`20261020172611`，sequence003，server约01:26:39启动，守护7733、GPU Python7752；回执`cloud_run_003.receipt.json`及intent`launch_authority_003.json`已持久化，不能再次launch。01:26:52 GPU100%/10444MiB计算进程；新CPU/GPU路径3.186367981191646e-13、Gram2.031153023551724e-13≤1e-9，小控制已过；全尺寸复核后原模式继续。非Slurm、无调度重复/定时任务，无新执行失败；弃用警告不归为失败。

实际本地命令（工作目录仓库根、PYTHONUTF8=1）：

```powershell
# 以下prepare/launch已完成，不得重跑已有003意图。
python work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/resume_cloud_v3.py prepare --sequence 003 --snapshot work/04_results_and_datasets/system_realism_stage2_cloud_20261020_v1/collection_20261020144402_20261020T171047Z/unpacked --wait-anchor 2026-10-20T17:22:00+00:00
python work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/resume_cloud_v3.py launch --sequence 003
# 查询/终态收回；collector未在运行中执行。
python work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/resume_cloud_v3.py status --sequence 003
python work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/collect_resume_v3.py --sequence 003
```

仍原Python3.11.17/CuPy13.6.0/cuFINUFFT2.5.1、float64/complex128、原9660唯一模式精确key合同；117组/4666旧cache不重算（必要小控制独立重放不计生产新模式）。科学软预算3100s，硬限3550+10s＜1h；本次连续等待授权保守锚点01:22–02:22，不因重连刷新，也不自动启动下一块。SSH响应UNKNOWN须只核持久receipt/intent，禁止盲重提；旧失败/原始资料/另一商用任务均不改、不取消、不释放云机。计费/释放规则未核实，不宣称自然退出会停止实例费用。

### 2026-10-21 01:12：002终态本地实际通过117/150，未续提

运行20261020144402与guard实际退出0，科学循环3100.422151361s正常预算结束，包含控制3126.317587262s，无新执行失败。01:10:40GPU0%/0MiB、无GPU计算进程；本次为用户查询进度，未启动下一块。既有`collect_resume_v2.py`本次首次实际执行：完整41,357,953 B包SHA256 `9d24e024d2dce10956eafdd86276620cce983cd5e05dd5f96d0697d066f20acb`收回、安全长路径解包，原verify_migration/verify_modes逐数组/精确输入/hash/有限性/Gram功率重建实际通过117组、4666cache；CPU/GPU控制与cloud_finished也通过。快照`../../work/04_results_and_datasets/system_realism_stage2_cloud_20261020_v1/collection_20261020144402_20261020T171047Z/unpacked/`内migration_readback.json、mode_readback.json和完整原始output保留。原源码/配置/环境未改；非新模型或重跑。

新增A/D.75/600、zero/D.75/600、A/D1.5/200、zero/D1.5/200、A/D1.5/400五个q7组，五ROI的7对5阶max分别4.591064568515435e-7、2.414006938789015e-7、3.971798049118291e-6、2.4952259741750638e-6、6.764494750455263e-7，均过2e-5。当前点源/3阶/5阶各30组、7阶27/30、9阶0/30；剩33组，zero/D1.5/400/q7的96/98只属部分缓存。不能以78%组数当作耗时78%或最终模式收敛；三波长设计假设和材料豁免界限不变。旧560行CSV是112组版本，本轮仅原始组数组/读回报告更新，不冒称已生成117组CSV。

### 22:46用户明确恢复：112组终态读回通过，002已实际续算

上一块自然达到原3100s预算后退出0（3101.640498s），不是暂停信号/模型失败。本轮先完整回收35,771,705 B归档，SHA256 `fbed671534f2666aaef7e659272da4b3b016109a0f3470ea002e0add8aafdf77`；原安全解包、verify_migration及verify_modes实际逐数组/精确输入/hash/形状/有限性/Gram功率重建验证通过112/150、4098模式。快照`../../work/04_results_and_datasets/system_realism_stage2_cloud_20261020_v1/collection_20261020124417_20261020T143827Z/unpacked/`内migration_readback/mode_readback已保存，不覆盖；原analyze导出560行`physical_results/actual_sample_reference_ratio.csv`和JSON/图。最后新增zero/D.75/400/q7中心比0.26153744101377346，7对5阶五ROImax1.3211997945683507e-6通过2e-5；尚缺9阶，不签最终模式收敛。

新的独立`resume_cloud_v2.py`/`resume_guard_v2.sh`复用原入口/配置/环境，不修改科学源码：前驱终态读回、112组4098cache、12,590项冻结/当前输出hash、实际pip freeze、原data盘UUID、GPU UUID及空闲均核对；持有与另一商用任务同一共享flock inode，绝不删除或替换锁、不强停别人的进程。22:44:30服务器实际启动run`20261020144402`，持久回执`cloud_run_002.receipt.json`，守护PID36250、计算PID36267。22:45:45GPU95%；CPU/GPU路径3.1877556994928436e-13/Gram2.0300428005270987e-13，全尺寸缓存控制max2.6694021149086664e-15，均低于1e-9。已进入原600nm/A/D.75/q7组14/98，新增8精确模式；远端4106cache不冒认都已本地读回。

3项resume安全静态测试与更新目录7项原静态测试实际通过；后者记录`static_tests_20261020T144544Z/report.json`含全部29源文件hash。`collect_resume_v2.py`本轮仅AST通过，待002终态才执行，不冒称已完成002全数组读回。原材料豁免、理想RF设计假设及3物理波长而非全谱的界限不变。

本地工作目录仓库根，环境为原Anaconda Python（读回/分析，不跑本地光学前向）；远端原Python3.11.17、CuPy13.6.0、cuFINUFFT2.5.1、complex128配置不变。实际入口：

```powershell
$env:PYTHONUTF8='1'
# 已执行prepare与launch，存在intent/receipt不得再次launch。
python work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/resume_cloud_v2.py prepare
python work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/resume_cloud_v2.py launch
# 后续只查当前002回执；终态再收回。
python work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/resume_cloud_v2.py status
python work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/collect_resume_v2.py
```

实际GPU科学软预算仍3100s；外层3550s+10s＜3600s。用户本次明确恢复的新等待授权22:37:57起至23:37:57；网络重试不刷新锚点。无定时任务、无自动后续块、无Slurm；已有意图SSH未知须只读核对远端持久回执，不能再次launch。所有历史失败/原始结果保留。

21:20只读ETA增补：`estimate_remaining.py`只运行源点/模式key元数据（非光学模型），同配置9660个唯一模式，已缓存3915，尚5745；本云已新算385模式/2111.4s，实测有效5.484s/模式。维持此速度剩余8.752纯GPU小时，±25%粗规划6.56–10.94h；未计另一commercial占卡/排队/分块额外开销/失败或追加收敛，q9尚无实测，所以不是完工承诺。当前块软预算还约989s，预计北京时间21:37左右正常保存结束；本地等待仍21:32止，不自动续块。原始请求/JSON在同名results/readonly_eta_20261020T132030929944Z及eta_20261020T132032Z.json；新远端110组尚未本地验收，不覆盖已验收107组口径。

### 20:55本地实际验收107/150，535行物理CSV；云运行仍未终态

`../../work/04_results_and_datasets/system_realism_stage2_cloud_20261020_v1/checkpoint_20261020T125411Z/unpacked/`：只读收回32,067,695B不可变闭合组包，安全解包，原完整audit/analyze实际通过；107闭合组/3612个闭合组引用精确模式，原始Gram重建最大相对差1.0530182843533847e-15，未发现模式收敛失败。该cache计数仅闭合组依赖集合，故不等于远端包含在算部分组的全cache数量；没有删缓存。

新增`interior_A_f152.4_D1_600nm_q7`：中心ROI原始样品/参考比0.2942593271690406，有限源减匹配点源比为-7.402319358651432e-5；7对5阶五ROI最大差5.74266082914443e-6，通过2e-5，但9阶未完成，非最终模式数收敛。全部5 ROI原始样品/参考功率与比值在`physical_results/actual_sample_reference_ratio.csv`，535行，JSON/图与checkpoint_readback均本地保存，checkpoint_delivery明确`terminal_collection=false`。

20:55远端运行仍20261020124417：下一zero组27/98、107完整组/3639总cache，未终态。数据为三个物理波长的理想RF设计范围，不是全谱ILS/真实OAP/实验精度；原材料豁免界限不变。阶段0剩余与另一commercial分支不恢复/混用。没有发生新的执行失败，先前SSH/别名失败保留为历史。

### 20:46起已实际在新云续算，前述连接失败均为历史

唯一运行编号 **20261020124417**（非Slurm作业），父PID16771/首Python16780，GPU-cloud4090→36.103.199.179，主机cvm-para-ubuntu-20261020195904，单RTX4090。回执同名results/cloud_run_001.receipt.json；远端根`/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1`，实际科学输出`payload/output`。启动前GPU空闲，独占本地/远端意图先写，不会盲重提。

用户明确授权后仅初始化准确20GB `/dev/vdb`（容量/无签名/非系统盘均先检查），ext4 UUID=f6a39a1f-2c71-43c1-af42-23c865183f5d挂载/mnt/stack_simu_data；备份fstab单文件后加UUID项，系统盘未格式化，没有删除原结果。原106组/3530cache共10863文件逐项SHA通过，新包32,179,274B SHA256=ef66379cab163077bfcd1822984390de2131ca3d01a0aece8d8f9e0453172b83；4派生源仅3入口依赖根和执行编号SLURM_JOB_ID→CLOUD_RUN_ID，反向归一AST等同，完整实际副本在results/derived_sources。科学config SHA076587622dac3056f2f99ef6a0e105edec07fc8d9c524a06163f7c50de7e5b9e不变，原cache_key不变。

原Python3.11.17/23固定科学库、独立CUDA12.0轮包（官方SHA核验）在数据盘离线安装，pip check/import实际通过；系统CUDA11.8/驱动525未改。micromamba2.9.0仅安装工具；原完整Conda/PyPI包hash链保留，不屏蔽本地显式包工具checksum告警、不关闭safety_checks，prysm弃用警告保留。7/7纯本地AST/配置/hash/范围测试通过，不当数值模型通过。

实际云端数值控制：

| 范围 | 实际最大相对差与结果 |
|---|---|
| 同冻结CPU方程：n128/小瞳与ROI/12返回，NumPy-FINUFFT对CuPy-cuFINUFFT | paths=3.187262409058708e-13，Gram=2.032263246576349e-13，通过1e-9；仅小离散语义控制 |
| 原200nm +1σ源点双偏振先导重放 | 6.319142070159487e-16，通过 |
| 400nm A原尺寸精确缓存模式全数组 | 1.7698494341190428e-15，通过；输入和cache_key相同 |
| 600nm zero原尺寸精确缓存模式全数组 | 3.65286605198028e-15，通过；3072/1.6mm、512×2048瞳、96×384 ROI、5 ROI/NA.0125/12返回/eps1e-12不改 |

小控制约30.08s、原尺寸控制约30.89s；不称CPU/GPU完整数据集配对速度比较或实验精度。CPU参考在云主机同一nohup中运行，本地Windows仅文件/元数据/已存数组代数读回。控制后才进入原mode.main，20:45:49新云progress从14/98接续到19/98，新5模式/3535完整cache；远端新整组尚需后续本地完整数组读回才能计入交付。旧106组复用，9阶/完整150组/全谱/真实OAP未完成，阶段0仍12/30，不混入另一commercial分支。

本次实际入口顺序：initialize_data_disk（获准仅一次）→build_cloud_bundle→prepare_environment→stage_core_files→deploy_cloud→run_static_tests→launch_cloud（仅一次）→wait_cloud。原科学源保留，float64/complex128、1e-9与2e-5、固定接收轴和原始样品/参考模式功率先和后比不变；材料名义输入为用户豁免，理想RF/OAP与相对孔径前通量仍设计假设，不冒认实机精度。

```powershell
# 仓库根，仅只读状态；不要重新运行launch_cloud.py
python work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/status_cloud.py
# 仅已有run.exit终态后完整收回；原verify_migration/verify_modes读回
python work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/collect_cloud.py
# 运行中只收不可变闭合组，原audit/analyze导出真实CSV；不是终态资格
python work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/checkpoint_cloud.py
```

实际云入口`nohup timeout -k 10s 3550s bash run_cloud.sh 20261020124417`，单GPU0/2线程编排，原3100s软预算不改。前台wait_cloud固定UTC12:32:04→13:32:04（北京时间21:32:04），重连不重置；到时只停止本地等待，不取消/重提GPU，无定时任务。完整收回须终态稳定包/SHA/安全长路径解包；闭合组收回独立标记非终态，原formal-source manifest仅本地源参考，不冒称云派生文件与旧绝对路径字节同一。

厂商停机/释放保留盘和停止计费不能仅凭SSH证明；不会把OS shutdown冒称平台停止计费。当前另有commercial工作流等待本运行，不干涉其任务，不能擅自关机或释放实例/磁盘。完整代码逐文件登记在分析索引，配置/入口/环境/输入/源码hash/回执/原始流均本地保存。

### 20:22最新：用户新别名36.103.199.179，曾连通后SSH端口连续超时，未启动

用户明确要求启动并指定 `ssh -F C:/Users/wuxianzhi/paratera_config GPU-cloud4090`。技能和别名当前解析为 `ubuntu@36.103.199.179:22`、`id_ed25519_paratera_shared`、IdentitiesOnly=yes；此前111.14.140.117和旧集群全部为历史，本轮未连接。别名另有HostKeyAlias=gpu-cloud4090，而known_hosts已有IP记录没有别名记录：首次严格别名检查失败，保留原始证据；独立cloud_ops使用已记录IP作为HostKeyAlias、仍StrictHostKeyChecking=yes，不禁用或自动接受新主机密钥。

本地20:20左右fresh_cloud_inventory成功：主机 `cvm-para-ubuntu-20261020195904`，RTX4090/23028MiB/驱动525.105.17（CUDA最高兼容12.0），当时无GPU计算进程；Python3.10.12、tmux/nohup。**这是另一实例，不继承17:14旧机的驱动/数据盘结论。** 系统盘49GB/约34GB可用，vdb存在但lsblk未显示文件系统或挂载；尚未检查其容量/签名，不能当空盘格式化。新数据盘持久与计费停止行为未确认。

接着三次 `storage_runtime_readonly`（本地UTC 12:20:36、12:21:03、12:22:08发起）均SSH255、`connect to host 36.103.199.179 port 22: Connection timed out`，脚本未执行。当前连接及GPU状态UNKNOWN，不凭早先空闲当现况；未上传、创建远端目录、安装、格式化、运行数值或创建任何云GPU进程。已经请求用户确认开机状态/当前公网IP/同一SSH命令是否仍成功；不能把超时解释为余额、GPU或科学门槛失败。

证据在同名results/`fresh_cloud_inventory_20261020T122008361779Z/`及三个`storage_runtime_readonly_*`的请求、原始流和record.json；严格别名主机键失败为`probe_20261020T121921Z/`。106/150组、3530cache仍完整本地保留，新GPU闭合未执行。无定时任务，没有等待器或自动重试后台任务。启动授权未执行成功，待连接/存储前置恢复后按原门槛推进。

### 17:14更新：显式指定用户给定密钥，SSH已经成功

用户提供准确命令后，保存并执行 `probe_with_shared_key.py`：加入 `IdentitiesOnly=yes` 和本地 `id_ed25519_paratera_shared` 路径，其余公钥专用和严格主机校验不变。实际SSH返回0，身份ubuntu，主机 `cvm-para-ubuntu-20261020164832`；RTX4090/24564MiB，驱动595.58.03，nvidia-smi所示CUDA最高兼容13.2，GPU0%且无计算进程。Python3.10.12、tmux/nohup可见；这不等于科学依赖或新GPU闭合通过。

独立 `/dev/vdb`、ext4/LABEL=STACK_SIMU_DATA 挂载 `/mnt/stack_simu_data`，20GB/约19GB可用；系统盘49GB/约24GB可用。独立挂载不自动证明释放实例后的磁盘保留或停止计费规则，已向用户请求确认，尚未进行关机/释放/上传/安装/科学运行。探针是只读检查，不接触其他tmux会话。

新证据：同名results/`probe_20261020T091421Z/{probe.json,stdout.txt,stderr.txt}`。上次默认身份拒绝是本地未选择用户指定密钥导致的连接前置问题，不应解释为必须重新注册公钥。以下17:07记录保留为已被成功连接更新的历史。

用户最新要求和更新GPU技能指定唯一目标 `ubuntu@111.14.140.117:22`，覆盖此前集群默认。不得继续连接旧scvk/scxl/scxm账号，不使用Slurm，不自动创建定时任务。未修改旧科学源、106组结果或3530精确模式缓存。

2026-10-20 17:07:18北京时间，本地保存后实际执行公钥只读探针。已知主机密钥匹配；SSH返回255、`Permission denied (publickey,password).`。本次仅允许公钥，禁用密码交互；没有进入远端脚本，没有上传/安装/启动新GPU进程，也没有新科学输出。SSH agent不可用，默认解析采用本机id_rsa等默认身份；不能据此断定服务器GPU或驱动故障。已请用户提供可用私钥的本地路径或先绑定公钥，不收取密码/私钥内容。

证据：`../../work/04_results_and_datasets/system_realism_stage2_cloud_20261020_v1/probe_20261020T090718Z/` 的 `probe.json`、`stdout.txt`、`stderr.txt`。云主机GPU型号、磁盘持久性、计费停止行为、其他进程和Python环境均尚未实查，不能以技能中的预配4090/24GB当作实际检测。

旧实际科学结果来自 `../../work/04_results_and_datasets/system_realism_stage2_account_migration_20261020_v1/collection_277286_20261020_155819_352787/unpacked/migration_readback.json`，本轮重新读取确认通过：106/150组、3530缓存；剩44组、9阶未完成，`production_release=false`。这是旧GPU结果，不是云端重新验证通过。

## 实际入口与复现

工作目录为仓库根；本地Python仅做SSH调度和记录，不运行数值模型：

```powershell
$env:PYTHONUTF8='1'
python work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/probe.py
```

成功连接使用的实际入口为：

```powershell
python work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/probe_with_shared_key.py
```

`probe_with_shared_key.py` 是本轮用户指定密钥的薄封装，仅向SSH传本地文件路径，不读取、打印、上传或保存私钥内容；保留原失败探针版本。

20:22后最新入口（旧IP探针只留历史、不再执行）：

```powershell
python work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/cloud_ops.py
python work/02_analysis_code/system_realism_stage2_cloud_20261020_v1/inspect_cloud_storage.py
```

`cloud_ops.py` 每次先解析用户别名并核对HOST/User/Port，固定新IP已知密钥严格校验；SSH只使用公钥，每次查询保存完整请求/时间/退出码/流。上传助手使用明确文件名、独占新文件、上传后SHA核查；本轮没有调用上传函数。`inspect_cloud_storage.py`仅只读签名/挂载/容量/CUDA/网络元数据，禁止格式化或模型运行；三次均未到远端。

- `probe.py`：标准库调用固定目标SSH，BatchMode、公钥专用、严格已知主机检查、连接8秒/总55秒；每次独立结果目录保存命令、时间、脚本SHA256和原始流，记录SSH真实退出码。
- `probe_host.sh`：只读身份/GPU/磁盘挂载/Python/本用户进程摘要，禁止Slurm、安装或数值模型。本轮因认证失败，远端内容未执行。

认证恢复后先实际核查持久数据盘/计费/其他GPU进程，再以明确白名单复用106组种子；新云GPU严格CPU/GPU闭合与精确缓存控制通过才原参数续算。仍单GPU、float64/complex128、原1e-9与2e-5，不把迁移准备当作科学通过。任何连续等待最多1小时，重试不重置计时；没有设置自动化。
