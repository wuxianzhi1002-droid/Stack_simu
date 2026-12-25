---
type: project
status: draft
created: 2026-10-28
updated: 2026-10-28
tags: [receiver, GPU, acceleration]
---

# 接收端全谱去重复计算与节点边界切换

## 2026-10-28 11:36执行进展：block_35审计、block_36续算

A_Yp block_35按软预算退出，540/644检查点已回收并通过540/540节点审计；continuation SHA `21e07a503cca45bb92de843deb5796c3f80d0e9d73157cfd7266738e393ffc30`。block_36于11:35:57 +08以同一冻结包恢复，11:36:17进程运行、锁占用，检查点起始540/644。详见任务状态和v4结果块目录；A_Yp全谱及反演仍未完成。

## 2026-10-28 10:36执行进展：A_Yp block_34审计、block_35续算

block_34以exit75在软预算暂停，A_Yp累计284/644节点至375.875 nm；本地已回收所有累计节点与continuation，`verify_A_Yp_block34.py`审计284/284通过。block_35于10:35:18 +08使用同一冻结包/配置恢复；10:36:08为287/644、GPU任务仍运行，单GPU锁持有。结果与证据路径在TASK_STATE及`work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_34/`、`block_35/`。本记录明确尚未完成全谱或盲反演。


原task_id=`TASK_RECEIVER_ROI_INTEGRATION_20261027_01`，现有Executor thread=`01a169a0-5a23-78b1-8f42-4a0560789ec4`、host local。用户2026-10-28明确要求落实去重复计算优化，并询问切换时机。本次决定：先准备独立优化版，在完整节点提交后停止旧版，不等待644节点全谱结束；等价和计时通过后复用缓存续跑。不存在固定修复次数、总块数或14000秒停机上限，既定科学矩阵及数值门槛继续有效。

## 输入与版本

- 冻结基线：`work/02_analysis_code/receiver_roi_integration_20261027_v4r16/`及其同名结果与远端run，P1/P2前驱为v4r12。
- 实际执行基线补核：当前为同任务 `receiver_roi_integration_20261027_v4r17` / block_25（依据Executor最新真实命令及本地身份文件）；v4r17保留校准指标嵌套列表展平修复。优化须继承v4r17实际selection/输入/缓存和该修复，v4r16仅作为最初定位重复计算的源码来源，不回退执行版本。
- 已选A*=A_D47、B*=B0、A_bad=A_Yp，以实际selection.json及SHA确认。00:39最近Executor快照为A_D47 53/644节点、至231.5 nm；停止前须重新核真实PID、块、缓存、continuation、主机/持久盘/GPU和共享锁。
- 新增本任务独立优化目录，例如 `work/02_analysis_code/receiver_roi_integration_20261028_accel_v1/`和同名04_results；若已存在先核实，不覆盖。实际代码、控制/部署/回收脚本、配置、环境/输入SHA、执行命令及REPRODUCTION先保存本地。

## 安全切换

1. 本地准备优化版时，可让旧计算继续提交有效节点，不并发跑GPU测试。若旧块到软预算自然退出，保留真实终态，转优化验证，不继续自动提交旧版慢流程。
2. 新包本地就绪后尽快在完整节点边界停旧任务。旧runner没有节点停止请求接口，不热改运行代码。优先现有正常退出；如需信号停止，核精确task/PID/命令/启动时间，观察一个新节点NPZ、JSON、SHA及continuation均提交后，对该精确计算进程做有记录的正常终止，不广泛pkill、不关闭实例、不抢锁。若已进入下一节点，仅放弃尚未提交的工作；保留所有partial文件并准确记录，不伪写正常完成。旧进程退出且锁释放后才启动GPU验证。
3. 新版增加节点边界停止请求及原子状态保存，使后续切换可正常退出；不新增周期任务或另开执行者。由同一Executor统一控制停旧/测新/恢复。

## 优化顺序

1. **先去掉重复的支路×ROI变换。** v4r16 `receiver_path_gram_polar`将5路×13路径×4分量变换到全部5个ROI，得到`(5,13,4,5,P)`后只取`image[j,:,:,j,:]`。A及B0五路Jones相同，可共同变换一次再分别积分5个ROI；该次NUFFT批量由260降52。参考场亦检查同类重复。不同Jones的B1保留通用正确路径或独立验证等价，不强行合并。保留原矢量通量、介质折射率、相位、极坐标积分、complex128/float64、NUFFT eps及相干交叉项。
2. **同波长共用三配置的返回场。** 三个已选case腔体与照明相同，按波长生成一次25源×双偏振返回场/参考，再计算各case缺少的接收积分，能共用的瞳孔变换也共用。流式或显存安全分组，避免把大场永久写盘。B0仅在现有理想等分模型下可由相应A00的Gram/参考各乘1/5；A00接收积分仍需真实计算，不能从A_D47或A_Yp已积分结果直接推得，B1不可套用。严格保持样品/参考分别过Detector后求比。

先完成第一项并验证；第二项可在下一独立版本继续。若第二项准备较久，可先用第一项已验证版本恢复生产，避免长时间无工作等待。

## 验证与缓存

- 本轮保持0.625 nm节点/644节点、GH5/25源双偏振、512²/1.6 mm、原瞳孔/ROI积分点、13路径、材料/源/QE、严格ILS、20001输出点和原反演设置，不靠减少采样提速。
- 先少量代表模式比较新旧接收算子，覆盖中心/离轴源、双偏振、200/400/600 nm、三个已选配置及不同Jones回退；比较复数Gram、原始参考、重建比值，不能只看归一化谱掩盖功率错误。沿用原1e-10 Gram重建闭合及原适用控制，不放宽门槛。
- 至少一个已保存A_D47节点完整25源双偏振新计算，对照原封存Gram、参考、相位和比值。原P1/P2已完成材料逐SHA继承，不重跑整套校准。保留Detector文件身份及原闭合。
- 同步GPU计时，区分预热/编译、返回场、瞳孔变换、ROI变换/积分、Gram/参考、写盘和整节点耗时，记录峰值显存。260→52只是局部工作量，不冒称实测总加速5倍。
- 旧缓存签名包含版本。旧NPZ/JSON只读，建立新导入索引记录原SHA、物理参数/输入/selection、原版本及等价验证报告，不能改旧JSON伪装新版。完成科学输入核对和等价验证后复用完整节点，混合来源逐项追溯。partial保留并标未完成；新driver按case×波长补缺，不因三case共算而重算有效A_D47节点。
- 验证通过且实测有收益后自动恢复原全谱/holdout/盲反演，原矩阵外不扩算；阶段结束核终态继续，不再因运维计数停下等授权。

## 交付与回执

2026-10-28用户追加每2小时检查直至原任务交付的授权。Research已创建本对话heartbeat `automation-2`并经工具和本地配置回读ACTIVE、2小时周期、正确目标thread；额度不足等待下次检查，正常运行不重复启动，完成交付后暂停。此项是用户新要求，覆盖前文“不新增周期任务”，原两次一次性预约仍PAUSED。

代码/原始输出/停止和恢复回执/新旧等价与计时/缓存导入索引均保存在本地，逐文件同步代码索引、sources/log及主任务状态。在本页追加实际优化版、最后旧节点、实测加速和新生产标识。Research当前只核本地源码及会话快照，尚未发远端停止信号、启动新科学进程或修改旧运行源码；实际操作由同一Executor执行。

2026-10-28派发：已通过原生消息工具向原Executor发送此优先项；同一active turn `01a17da8-5f48-7853-a302-8df589c5f651`明确回复将准备独立优化版、核精确进程和缓存，再节点边界停旧并做新旧对照。未创建新会话或改变模型设置。

补充静态风险：实际v4r17 `run_stage34.py`收尾使用`case['gap_um']`，但此case仅为接收几何，gap实际在合并后的`cfg['case']`。已通知同一Executor在优化版中核实并修复生成/谱重建收尾入口，加入最小收尾检查；未运行到此处，不能写成已有失败，不修改当前运行源码或向反演初值传生成gap。


## 2026-10-28 实际实施回执

- r17/block_25安全停在270.875 nm已提交节点后，精确PID 644650收到SIGTERM；block_25记录exit 143。该节点NPZ/JSON/SHA与continuation登记吻合，无partial；GPU/共享锁复核空闲。未编辑r17运行源码。
- v1比较block_26在光学计算前因`load_native()`返回四元组但脚本按三值解包而exit 1。失败原始日志、机器/数据盘/GPU身份、环境版本、远端逐文件哈希、起止时间和wrapper日志均回收到`work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v1/run_20261028_01/block_26/`；不作为模型结果。
- v2是独立新冻结包；仅修正返回值解包并新增回归测试。25项本地测试、9个Python AST、35个文件manifest/36个checksum与远端hash、shell语法检查均通过。云端block_27比较已单卡启动，运行状态按最新远端检查为准。比较尚未结束，不能称优化通过、不能复用旧节点或重启旧全谱。
- 本轮未做第二阶段“跨case共享25源×双偏振返回场”，未改任何物理门槛、ILS、积分点、采样或反演设置。


## 2026-10-28 实际GPU对照与v4缓存修复

- v2/block_27真实错误：receiver_power_polar()返回shape (5,)的数组，比较脚本却用roi_power字典键取值，exit=1；无光学比较JSON。完整回执在v2结果目录。
- v3在同一冻结优化上加入五元素非负有限数组校验，修正报告中的全模式最大差累积，并完成29项本地测试。RTX4090 block_28、24/24模式和历史A_D47节点均通过原门槛，数值/计时见版本结果页及run_20261028_02/block_28/receiver_accel_compare.json。
- 缓存导入第一次失败原因：新输出没有p2_calibration子目录，copy2(selection,destination)没有先建父目录。没有缓存索引写入。建立独立v4，增加preserve_selection()（先创建父目录、比对源/目标SHA、拒绝覆盖不同文件）、动态比较本包identity与manifest版本，并验证每个已导入节点的case/波长和NPZ gram/reference/base_phi/wavelength_nm有限性/形状；32项本地测试通过。物理光学公式和门槛未改。
- v3远端实际运行的原包已单独归档并还原到本地v3目录；后续缓存修复只在v4目录中。v4目前尚未运行GPU作业。下一块是元数据缓存索引准备，成功后才允许block_29启动A_D47谱延续。


## 2026-10-28 v4 缓存核验与生产续算

- 本地v4 32项测试通过，冻结37文件；远端逐文件SHA及`bash -n`通过。版本、manifest、输入配置均独立于v3。
- 只读核验r17：selection哈希与旧节点记录一致。导入索引登记A_D47 117个已完成节点（199.000–271.500 nm），其余未记录case不复用。索引副本及哈希保存在`work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/cache_import/`。
- 2026-10-28 01:22:47 +08启动block_29（A_D47 spectrum，唯一GPU作业）。启动后检查仍运行，PID 675693；RTX4090约4930 MiB/100%。每块软预算3300秒、硬限3495秒。等待终态并核完整输出后续算；不声称当前已得到全谱。
- 一次启动前检查脚本因PowerShell/远程Shell引号与当前目录假设不匹配而失败，未启动计算；随后改用字面路径命令，身份、37文件哈希、锁与GPU复查均通过。此次仅修正检查命令，不修改冻结代码。


### block_29 terminal audit and local recovery (2026-10-28)

- block_29 A_D47 exited 75 at the configured soft budget (3300 s); continuation status `paused_soft_budget`, 385/644 knots through 439.000 nm, including 117 imported r17 nodes and 268 newly computed nodes. No full spectrum or holdout report exists yet.
- Collected the new node pairs, block receipts and the 117 imported r17 source nodes into the local v4 result tree. The local read-only audit passed all 385 completed knots (NPZ/JSON pair, case/wavelength/signature/SHA, complex128 Gram `(5,13,13)`, float64 reference `(5,)`, finite arrays and no partial files). The audit script/report and exact hashes are stored under v4 postrun-audit/code and block_29 result paths.
- Verified the apparent `package_sha_check.txt` discrepancy was only the local audit JSON included in a wildcard hash listing; remote and local package-check receipt itself matches exactly (SHA256 `155a46c9b05343dc474927f8f421db7346badd3a80a727fcfa1b97ac5c65f88b`). No data mismatch.
- GPU and shared lock are free after terminal state. Next serialized block is `block_30 spectrum A_D47`, same frozen v4 package; no re-run of completed nodes is intended.


### block_30 start (2026-10-28)

After block_29 local audit passed, rechecked exact cloud machine/disk/GPU UUIDs, fresh package SHA, no competing task, free GPU and shared lock, and A_D47 continuation signature/status/count. Started one serialized `block_30 spectrum A_D47` at 2026-10-28 02:23:06 +08 (PID 697755, RTX4090). It resumes from 385/644 nodes under the same frozen v4 package; no code edits or other jobs. Awaiting terminal receipt.

## 2026-10-28 07:06：A_D47全谱已核验，B0启动

block_30于03:18:32 +08 exit0。A_D47 continuation complete 644/644；本地逐节点及最终谱审计通过，shape `(5,20001)`，8个holdout最大绝对差`3.905490342903661e-6`，原门槛`2e-5`。NPZ SHA256 `89a3a05e7fcdb35b79254113b0f8bcd149436d7cfec32912526d1d4736261d8c`。

重新核验主机/盘/GPU、进程、锁和空间后，按已冻结selection(`A_D47/B0/A_Yp`)启动唯一block_31：`bash code/launch_stage34.sh block_31 spectrum B0`，启动时间07:05:50 +08，PID 786977，冻结v4 manifest SHA=`84d77c498b11146f37a2f49a9a90cdbec01aa825cb7b757943c3be381692b276`。07:06检查时进程活跃、GPU约8696 MiB/100%、锁持有。下一步为该块终态、完整回收/本地审计；未完成时同版本按continuation续块。

## block_31终态与block_32续算（2026-10-28）

block_31 B0在3300秒软预算正常暂停，exit75；continuation 283/644节点，199.000–375.250 nm。回执和283个NPZ/JSON对已回收；新增本地审计通过283/283，确认B0身份、v4签名、SHA、`(5,13,13)` complex128 Gram、`(5,)` float64 reference、有限值和无partial/额外节点。GPU/锁空闲、断点和包SHA正确后，08:04 +08启动block_32继续同一B0续算，PID 809750。

## B0 block_32 recovered and audited (2026-10-28)

Block 32 ended normally at the 3300 s soft budget (exit 75), 08:04:00–08:59:09 +08. It left B0 at 539/644 nodes (199.000–535.250 nm), with 105 nodes remaining. The cumulative node archive, continuation, and receipts were recovered under 
uns/run_20261027_01/block_32/. The local read-only audit passed all 539 NPZ/JSON pairs, signatures/SHA, array types/shapes, finite-value and no-partial/extra-file checks. Continuation SHA256 c034a75eb863cf4a4de64cd0a14dd0d834a1a1eb0f03415e2232e8b7a1ef81e3; audit report SHA256 55055d91c740e8bb3f0dfd55ae855c7ab5a440c5adc8e231bfddb0026f0aa34. Script erify_B0_block32.py SHA256 7c560f87e9e75c0e095c9970b0ac3b6bb2c3252ae22b9aae507e0c8789109a65. B0 remains incomplete; resume from this checkpoint, then A_Yp and P4.

## B0 block_33 running (2026-10-28)

After block_32's 539/644 checkpoint passed local audit, SSH briefly timed out during preflight; TCP/SSH recovered and no launch was issued until the host, disk, RTX4090, package hash, checkpoint and free lock were rechecked. Block_33 then resumed B0 at 09:05:41 +08 with the unchanged frozen v4 package. Launcher PID 832266; timeout PID 832291; Python PID 832292. At 09:06:31 it was active at 542/644 through 537.125 nm, GPU 8728 MiB/92%, lock held. Do not duplicate or interrupt.

## B0 block_33 complete (2026-10-28)

Block_33 ran 09:05:41–09:27:50 +08 and exited 0; B0 continuation reached complete 644/644. The recovered five-ROI full spectrum has shape `(5,20001)` over 200–600 nm. All eight holdouts passed the frozen `2e-5` absolute-reflectance gate; maximum `3.134231946311239e-6`. The local full-spectrum/node audit passed 644/644, all arrays finite, and separately processed sample/reference division closes exactly on the stored ratio. Full spectrum SHA256 `fa9863d91e6bcf56e1261ee66e1c03dceef30a4c0b24fe05f1d4c728e08cce03`; report SHA256 `a5fec3e7e6565ce6df67b36caab11a1bed41f3564252b8c2dc48ee21af8122a5`; continuation SHA256 `213b36dd3de6b5b1d24568cf3950737be66b491abffaa0eafc12f438671ca2b3`. Audit report is under v4 `runs/run_20261027_01/block_33/block_33_full_B0_integrity_report.json`. This is an execution/numerical holdout result for the frozen model, not an experimental-accuracy claim. Next: A_Yp full spectrum, then P4 blinded inversions; task remains unfinished.

## A_Yp block_34 running (2026-10-28)

After B0 completed and passed full local audit, the frozen selection hash confirmed A_bad=A_Yp. Preflight verified the same cloud identity, data disk, RTX4090, package hash, B0 complete, no A_Yp continuation, no active process, free lock, and absent block_34. A_Yp started at 09:34:47 +08 using the unchanged v4 package; launcher PID 843293, timeout PID 843318, Python PID 843319. At 09:35:35 it was running at 3/644 nodes (200.250 nm), GPU 8696 MiB/100%, lock held. Continue monitoring this single job; no duplicate launch.


## A_D47 恢复证据与正式 P4 范围

本地回收 `work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_30/` 中有原回执和 `recovered_spectrum_A_D47/`。原运行 02:23:06 至 03:18:32 +08，退出 0，644/644 节点，源网格含 199.000–600.875 nm，合格输出支持 200–600 nm。断点切换先核同一主机/盘/GPU、原锁及 PID、现行配额与回执，在 04:55 发现旧线程因配额终止且无活动作业，06:59 实查允许后仅恢复原线程一次。回读 active 仅证明线程恢复，GPU 新块以随后唯一真实回执为准。

- `full_spectrum.npz` SHA-256 `89a3a05e7fcdb35b79254113b0f8bcd149436d7cfec32912526d1d4736261d8c`，`spectrum_report.json` SHA-256 `0b5b1de308813d521316bfce9ddb1fd8c54a7ae2636a4b93e2ccdc62d5bad9e0`，`continuation.json` SHA-256 `c498f2436542b1bc9b82e75d5980dcebcac1425385aafb456eaa1386c564df99`。
- 原 117 节点导入索引为 `cache_import/accel_cache_import_index.json`，同一结果根，SHA-256 `bbc5712aef59fe040542a1d446a4cc967f80cefc726f1f4293520611c641dd59`。04:55 文件验收与后来逐数组 644/644 检查是两个证据阶段。
- P3 的 A_D47、B0、A_Yp 全谱均为 5×20,001 点，三例 8 留出最大绝对反射率分别为 $3.90549034\times10^{-6}$、$3.13423195\times10^{-6}$、$4.02897430\times10^{-6}$。P4 v5 三工况双种子共六组均退出 0，18 项输出哈希匹配。局部拟合成功、残差精确闭合，六组 DE60 未满足停止条件。M_R 因缺独立全带空间标定数组，按任务书未实现分支处理。
- 12:54 核对时实际运行包为 P6 v1 的首个 1000 代试次，与正式 P4 v5 分开。追加运行由对持续修复授权的误读触发，范围纠正要求保留已运行单块的结果或失败，并等待具体后续授权。预约在原范围交付后确认暂停，已在途的块按原保护自然收尾。后续具体 P6 授权、结果与最终状态见 [接收端状态](Receiver_ROI_Integration_TASK_STATE.md) 中 2026-10-28 的后续更新。
- 正式结果及盲评分见 [接收端反演报告](../04_Experiments/Receiver_ROI_Integration_20261027.md)、`work/04_results_and_datasets/receiver_roi_integration_20261028_p4_v5/` 与 `work/02_analysis_code/receiver_roi_integration_20261028_p4_postfit_v1/REPRODUCTION.md`。


## 早期入口失败与验证范围

- 10 月 27 日 02:00 的检查确认发生上下文压缩后的任务身份混淆，同一执行回合用旧 DE60 状态结束新接收端任务。当时额度仍允许，内部机制根因无独立证据。P0 只核 93 组原生节点和 186 个场与元数据哈希，199/400/601 nm 样例是有限 complex128、形状 (2,2,512,512)。接收草稿目录误留 DE60 清单，接收端专用清单仍缺。另发现同一函数自比较，以及 B1 后表面鬼像未覆盖。原 P0 见 `work/04_results_and_datasets/receiver_roi_integration_20261027_v1/run_20261027_01/p0_preflight.json`。
- P1 的 v3 / block_01 将接收配置误用于完整前向模型，缺 `spatial` 键，约 6.43 s 后退出 1。v2 / block_02 的 CuPy 标量嵌套列表触发隐式 NumPy 转换，约 34.55 s 后退出 1。原始证据在上述 v1 结果根的 `block_01/v3_attempt01_failure.json` 及 `work/04_results_and_datasets/receiver_roi_integration_20261027_v2/run_20261027_01/block_02/block_02_manifest.json`。现存 v3 包有 36 项字节一致，但 `block_01/prelaunch.json` 的旧 `3d653161…` 与当前 `07b5a7cf…` 清单不同，历史绑定未闭合。v2 当前核对 42 项一致。CRLF 早期失败作为入口记录保留。
- v4 / block_03 的 `rotation` 已定义但漏导入，约 30.3 s 后退出 1。v4r1 / block_04 补导入后，29 项文件与脚本语法检查通过，仍因 `validate_package()` 限 v4 清单版本，P1 初始化前约 0.55 s 退出 1。完整源码及 `output/failure.json`、`remote_block/` 回执在版本对应的 `work/02_analysis_code/receiver_roi_integration_20261027_v4{,r1}/` 与 `work/04_results_and_datasets/receiver_roi_integration_20261027_v4{,r1}/run_20261027_01/block_0{3,4}/`。四个块的失败与后续实际成功光学控制分别计账。
