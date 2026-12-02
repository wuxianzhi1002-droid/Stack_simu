---
type: code_note
status: draft
created: 2026-10-17
updated: 2026-10-17
sources:
  - ../../work/02_analysis_code/system_realism_stage01_20261017_v1/
  - ../../work/02_analysis_code/system_realism_stage01_20261017_v2/
  - ../../work/02_analysis_code/system_realism_inputs_20261017_v1/
tags: [reproducibility, frozen-source, GPU]
---

# 系统完善0–1：本地复现与恢复入口

## 代码、输入、结果

19:27当前作业已交付：pilot_v2/job1714087于13:54:06 COMPLETED0:0，完整307200字节归档SHA256 6d866415ce0671b926766cfb10867afab9ef65308c30fbe3bb6a083ac80cbeb7安全解包unpacked_20261019_192725；原verify_pilot生成pilot_readback.json，独立system_realism_stage2_pilot_readback_20261019_v1/verify_delivery.py生成delivery_audit.json，六点及精确输入/设备/来源hash实际通过。不是全谱/模式数/OAP/生产放行；阶段0仍12/30。用户要求仅等输出，已删除0-6定时跟进、不自动续提。实际命令/环境/代码和报告见Stage2_GPU_Pilot_Results_20261019。

12:48新当前科学回执切换为stage2_gpu_pilot_v1/submission_pilot_001.json/job1714013，已RUNNING（12:48:21启动、gpu_5090/8CPU/1h/wqd10nbj01g1）。旧v5/chunk009完成且完整验收，不再当运行回执、不自动chunk010。新独立submit_ops_v3八本地测试/当前四分区权限/全依赖hash/唯一副本门禁通过后实际唯一提交；运行科学文件仍原pilot_v1十二冻结文件，v3只运维不算光学。终态collect→安全解包→verify_pilot.py实际验收，完整入口见Stage2_GPU_Pilot_Reproduction_20261019。

12:30最新前驱已完整回收：v5/submission_chunk_009.json/job1713766 COMPLETED0:0，53分37秒。full_archive_1713766_20261019_123004.tar为76492800字节，SHA256 7af3be7783b3dccd3a2eb2787a38f0c6c17a145652fc6210d17211588ddbf841；安全解包unpacked_20261019_123004及两个verify实际通过，已有local_verification/readback.json、cache_readback.json不得覆盖。新增large_tilt:roi，累计12/30，8×643+122窗口部分节点；部分不签谱资格。正式阶段0未放行，剩余暂延后调度，禁止自动chunk010；下一科学作业阶段2先导，旧冻结源/回执/失败保留。前驱snapshot精确路径供新阶段2提交检查，详见Stage2_GPU_Pilot_Reproduction_20261019。

用户要求启动阶段2：chunk009/job1713766当前11:25 RUNNING，完成后按原完整回收/两个verify；接着优先独立stage2_gpu_pilot_v1 submit，不直接续提v5 chunk010。新12文件已部署hash校验，尚无sbatch回执/执行，完整本地代码/CLI/manifest及提交前驱snapshot要求见[阶段2GPU先导复现](Stage2_GPU_Pilot_Reproduction_20261019.md)。旧v5冻结四文件、科学门槛/缓存均不变，剩余补验暂延后调度而非签发资格。

11:12：v5 ops status --receipt submission_chunk_009.json（同名results完整路径）11:09成功确认1713766 RUNNING/ROI288节点，新status/queue/progress日志已保存，更新先前UNKNOWN，无重新提交。独立阶段2incident_v1三文件/6本地控制/实际微型NPZ读回及完整复现路径见Stage2_Illumination_Design_Reproduction_20261019；无实际GPU/腔/NUFFT结果，不进入v5冻结部署。

11:02当前仍用v5/submission_chunk_009.json。1713766最近sacct RUNNING后queue与再次status SSH255，最新UNKNOWN，原status/queue日志保存；不重提/取消/迁移。阶段2新模式表三文件/20表1640行及6本地解析结构测试/JSON读回已保存，复现入口见Stage2_Illumination_Design_Reproduction_20261019；无GPU或全谱资格，未进入v5部署。

10:57当前v5/submission_chunk_009.json，1713766 RUNNING，10:55:43提交/10:55:44启动、排队1秒，5090/8CPU/1h/wqd10nbj01g3；全部前置通过，同冻结四文件manifest不变。后续status/collect用chunk009，不重提已完成chunk008。

10:55：1713603完整68894720字节tar（SHA256 6e9a8b0d4351583ab6ab98843cbf08f861da8d0d0289c70ca4c9dbf89cad98bd）安全解包unpacked_20261019_105031，原verify_results/partial_v2实际通过9组v5任务及7×643+144大倾角ROI节点；新增large_tilt:pupil差4.845013279464183e-13/留出2.800207677955413e-7，累计11/30，已有报告不覆盖。阶段2独立4文件端口包8项本地控制通过，入口及未验证边界见Stage2_Illumination_Design_Reproduction_20261019，不进v5部署清单。

09:58当前v5/submission_chunk_008.json，1713603 RUNNING，09:57:20提交/09:57:32启动、5090/8CPU/1h/wqd10nbj04g1；原四文件manifest 5e1399efaa670ec071bf49f216b0ef05d3164e1b742134ae26f557a81fc7b8c6不变，全部前置通过后实际续提。后续status/collect用新回执，从大倾角瞳面146节点精确继续，累计10/30。

09:57：v5/unpacked_20261019_095503完整61112320字节包（SHA256 dbb7b909e08704bd6abdacf3ec7c93b4ce587017c2675db31fe18e116bdf62e2）安全解包及verify_results/partial_v2实际通过8组v5任务与6×643+146大倾角部分节点，累计10/30。zero_tilt五控制齐，原四文件/hash不变、已有报告不覆盖；后续chunk008以前驱chunk007回执继续大倾角瞳面精确缓存。

08:58当前v5/submission_chunk_007.json，1713435 RUNNING，08:57:02提交/08:57:16启动、5090/8CPU/1h/wqd10nah09g1。全部前置通过、同四文件manifest不变，从返回142节点继续；当前status/collect使用新回执，旧1713387已完成/完整本地验收，累计8/30。

08:57：v5/unpacked_20261019_085502完整47667200字节tar（SHA256 c456557d5234d6f4895f697d7c70cbe1fa19c22973a3a3aa3c860b25338ae37b）安全解包及verify_results/partial_v2实际通过6组v5完整任务（新增zero_tilt:window）与5×643+142部分节点，累计8/30；已有报告不覆盖。原四文件/hash未改，chunk007用chunk006前驱及独立新回执从返回精确cache续算。

08:07当前chunk006/job1713387 RUNNING（07:59:32启动，wqd10nbm09g5）。新增仅本地inspect_progress.py --receipt同回执，保存有界只读worker日志/输入/节点数；实查原窗口315节点仍在、小闭合通过，当前回调2/643，无资格更新。脚本不在四文件部署清单，运行代码/hash未改；终态仍collect/解包/verify_results与partial_v2。

07:59当前回执v5/submission_chunk_006.json，job1713387 PENDING(Priority)，07:59:03提交、5090/8CPU/1h；全部前置通过后同冻结版本续提，manifest不变，累计7/30，旧1713351已完成。状态/完整回收均用新回执，原窗口315节点精确续算，不重提。

07:56：v5/unpacked_20261019_075459完整40837120字节包（SHA256 bb2e4c7feff71ec42e4f90dbcc4b0654c9882f2377fa2c9049d4d829210f00c1）安全解包/两个verify实际通过5组v5任务（新增zero_tilt:roi）及4×643完整+315窗口部分节点，累计7/30。两个报告保存、不重跑；原四冻结文件/hash未改，chunk006用chunk005前驱及独立新回执续算。

06:56当前入口v5 ops status/collect --receipt submission_chunk_005.json（同名results完整路径），1713351 RUNNING，06:55:36→06:55:41、排队5秒，5090/8CPU/1h/wqd10naf02g1。四文件manifest仍5e1399efaa670ec071bf49f216b0ef05d3164e1b742134ae26f557a81fc7b8c6，全部前置恢复通过后唯一提交；旧1713338已完整回收，6/30，原ROI精确缓存续算。

06:48当前chunk005尚未提交：两次前置旧终态SSH255，均未到sbatch、新回执不存在。下一步先核对回执，再v5 ops submit --previous-receipt submission_chunk_004.json --receipt submission_chunk_005.json重做完整前置；不可把旧1713338当运行或重复提交。累计6/30，原代码/hash不变。

06:47：v5/unpacked_20261019_064545来自1713338完整34273280字节tar，SHA256 f3e92c71ba5994b60a871c7be8e93b18be4890796e60b2f8e042bf35eaea7219。原安全解包/verify_results/verify_partial_cache_v2实际通过4组v5完整任务（新增zero_tilt:pupil）和3×643+431部分节点，累计6/30。local_verification/readback.json及cache_readback.json保留，已有报告不覆盖，原四文件/hash不变，chunk005从原ROI精确缓存继续。

05:54当前v5/submission_chunk_004.json，job1713338 RUNNING，05:53:31提交/05:53:52启动、排队21秒，5090/8CPU/1h/wqd10naf02g1；同四文件manifest 5e1399efaa670ec071bf49f216b0ef05d3164e1b742134ae26f557a81fc7b8c6。完整回收验收与全部前置通过后实际续块，使用原output/精确cache；后续partial工具用verify_partial_cache_v2.py，四冻结文件未改。

05:52：v5/unpacked_20261019_055035完整25978880字节包（SHA256 e6cab6d499fb8a9e7c1e190df4a769eed322b15ab0f7c69a8d55e28e79115222）已安全解包、verify_results和新verify_partial_cache_v2.py --snapshot实际通过；旧partial工具误选无audit_version的instrument元数据，原文件/失败保留，新本地v2只选有版本配置，不进冻结部署。两个643节点及379部分节点至435.25nm已读回；A:returns/仪器新增通过，累计5/30。后续部分缓存验收使用verify_partial_cache_v2.py，已存在报告不覆盖，不改四文件/hash。

04:52同v5/submission_chunk_003.json实际ops status确认1713314 RUNNING（04:44:55提交/04:45:18启动），返回控制449/643；原始status/queue/progress本地保存。前次UNKNOWN已被实查更新，CLI/冻结hash不变。

04:45当前显式回执v5/submission_chunk_003.json，job1713314已唯一提交；首次提交后status SSH255，状态UNKNOWN，不重提。首次续块前置255无回执/未到sbatch，重核完整前置后提交，日志全部保留。manifest仍5e1399efaa670ec071bf49f216b0ef05d3164e1b742134ae26f557a81fc7b8c6，当前status/collect须用新回执，1713284已完成。

04:42：chunk002/job1713284已COMPLETED，完整13905920字节tar（SHA256 865cc343bd567f5d8e73d143ccacb4be284f4929475d90adc859e291f9cb6f1d）安全解包unpacked_20261019_044224，两个verify实际验收1完整谱/643窗口节点及395返回节点；local_verification/readback.json与cache_readback.json保存。A:window最大谱差1.6621837239938486e-10/留出1.3684873095831662e-7通过，累计3/30。后续同冻结v5用chunk002作--previous-receipt、chunk003作新--receipt，先终态/无副本/权限/hash再续；窗口已完成不重算，部分返回节点精确续算。

03:44当前v5显式回执切换submission_chunk_002.json，1713284 RUNNING，03:44:11提交/03:44:20启动、排队9秒，gpu_5090/8CPU/1h/wqd10nbj04g1；同manifest 5e1399efaa670ec071bf49f216b0ef05d3164e1b742134ae26f557a81fc7b8c6。旧1713218完整本地验收及所有前置通过后实际同冻结版本续块，465节点继续；后续status/collect用新回执，不重提旧回执。

03:42：v5首块1713218已COMPLETED，完整4556800字节包unpacked_20261019_034225用原长路径解包与两个verify实际验收0完整谱/465部分节点至489nm；local_verification/readback.json与cache_readback.json保留，已有报告不重跑。小GPU闭合已通过，内部预算到期未完成全部窗口。原v5四文件/配置/hash不改，同CLI submit --previous-receipt submission_chunk_001.json --receipt submission_chunk_002.json前置检查后续算；累计2/30，部分cache不当完整谱资格。

02:52以v5原回执实际ops status取得RUNNING及A:window 51/643（230.25nm）；同名results保存status/queue/progress三组原始查询。暂无完整新谱可验收，不改冻结实现或回执，待终态完整collect与两个verify。

02:45当前入口v5 ops.py status/collect --receipt work/04_results_and_datasets/system_realism_nominal_qualification_20261019_v5/submission_chunk_001.json，1713218 RUNNING，02:44:33提交/02:44:53启动，gpu_5090/8CPU/1h，manifest 5e1399efaa670ec071bf49f216b0ef05d3164e1b742134ae26f557a81fc7b8c6。四文件冻结、同版本续块必须终态完整回收验收并新回执；旧版本结果保留且不借部分cache，v5尚待GPU闭合/谱资格。

02:42：v4/job1713185终态FAILED，完整51200字节归档unpacked_20261019_024223及两验收报告已保存，0完整谱/1窗口节点；第二节点全路径预分配OOM。新独立本地目录system_realism_nominal_qualification_20261019_v5，六文件CLI相同（ops submit/status/collect及显式回执、两个verify --snapshot），新audit_version隔离cache，前驱1713185；节点前垃圾回收/闲置池释放及LazyPaths消除全路径驻留，GPU小控制仍须实际通过。无随机种子，确定性原输入/双精度/eps1e-12/原门槛。旧版本和全部日志不改。

02:32实际执行v4 ops status --receipt原submission_chunk_001.json，SSH255/server not responding；status_20261019_023225_174179.json/stdout/stderr完整本地留存。当前UNKNOWN，有效1713185回执不可重提；未改变冻结实现或产生新数值验收。

02:24当前实际v4/job1713185 PENDING，02:23:49提交；当前显式回执v4/submission_chunk_001.json，四文件冻结manifest e9ac60040686e52acfc204857d013643432b74c8423e452f1c94aafa02dacecb。同CLI ops status/collect，后续完整解包再用v4两个verify；新28项与v3两项分别验收，不能跨实现读写cache。pending无output的进度查询非零已保存，不作重提依据，实际数值/小闭合尚待GPU运行。

当前无已确认新科学作业：v3/job1712995已FAILED，v4三个前置尝试在SSH255中断，均无submission_chunk_001.json。下次先检查回执/远端部署记录，再用v4 ops submit --receipt <v4结果目录/submission_chunk_001.json>完成所有前置；已有回执禁止重跑。v4目前仅本地AST通过，流式小GPU闭合和完整窗口运行均尚未验证，不能将代码保存称修复成功。执行/操作失败日志均在各版本同名results，旧v3两完整谱/2×643节点本地核验完成。

02:18补充：v3/chunk002/job1712995终态FAILED，真实原因见unpacked_20261019_021312/output/interior_A_window.stderr.log的CuPy OOM（原paths复制/堆叠），不是科学判定。完整包15646720字节/hash f862715eb0a00fc03dfb7535df43f7b5a2b3cc950b5e42264af10999a776ba83及两读回报告已保存；累计A:pupil/A:roi两项全谱通过、2×643缓存完整核验。

新v4目录system_realism_nominal_qualification_20261019_v4，CLI仍ops submit/status/collect与显式回执；部署allowlist audit.py/ops.py/remote_batch.sbatch/streaming.py四文件，verify_results与verify_partial_cache仅本地后处理。原30减去v3已通过两项共28项，不热改旧包，不跨版本借用不完整cache。streaming保存GPU小独立实现闭合，正式数值资格仍待结果。首次前置SSH255未产生回执，后续重查而非重试未知提交。

01:24当前回执换v3/submission_chunk_002.json，job1712995 RUNNING（01:24:35提交/01:24:38启动，排队3秒），三文件manifest仍aeffae168a11fc07cae3f6957cddb9c0a493874ec950cc3836dfa34e221fdeab。chunk001终态完整包8007680字节、SHA256 1280efdc06f2480e9f83f4717338cce13f5aa72f04de8cedb0434a8ced17b4c7，安全解包unpacked_20261019_012223，verify_results --snapshot及新verify_partial_cache --snapshot实际通过；后者首次因推导配置把film浮点写为整数导致hash不符，已仅本地修正保持原类型后成功（未改变远端cache或冻结源）。local_verification/readback.json与cache_readback.json保存全谱和643+17节点读回。单项通过不是全部资格；无需重跑已存在读回报告。

当前v3/job1712866：00:29:17提交、00:29:19启动，排队2秒，gpu_5090/8CPU/1h，ops status确认RUNNING。代码与结果目录均`system_realism_nominal_qualification_20261019_v3`，同CLI/显式submission_chunk_001.json；manifest aeffae168a11fc07cae3f6957cddb9c0a493874ec950cc3836dfa34e221fdeab。v2包装Plan遗漏的44秒失败完整包/子日志已回收解包unpacked_20261019_002748，v3修复转发，不改变采样或门槛；本地verify_results加长路径适配、尚未实际验收。下面v1/v2执行状态为历史，禁止重提。

00:27当前使用 `system_realism_nominal_qualification_20261019_v2` 的ops.py与同名results/submission_chunk_001.json（job1712863），同CLI。v1/job1712859 FAILED，完整40960字节tar由v1 ops collect回收、既有fullgrid/unpack_longpaths.py实际解包至unpacked_20261019_002435，stderr为cuFINUFFT setpts。v2三文件新冻结，manifest e8a0dac08491f9da456307a9022e3e3a4b2f52d2032c68251c44d6c593380474；小GPU有限和/批次闭合在计算节点执行，不称静态检查已通过。v2 verify_results本地后处理不进部署包。pending期间output尚无可能使ops进度读取非零，但sacct/squeue有效PENDING已经保存，不能据此重提。

2026-10-19实际首块1712859：submission_chunk_001.json，00:20:35提交/00:20:42启动、排队7秒、gpu_5090/8CPU/1h；00:22:44新ops状态返回RUNNING。deployment_manifest.json SHA256 `5103eb107dd3501aafb3cc0d2c9929a3e1c60bbd700c8a94736f4477337441ce`，三文件冻结，后加本地verify_results.py不改远端包。完整tar安全解包后执行新verify_results.py --snapshot DIR，读取旧unpacked_20261018_073503/output作精确参照，输出只新增local_verification，禁止覆盖旧读回；尚无已完成新任务，未宣称实际验收通过。

2026-10-19新分支（用户跳过材料改进，保留原名义设置）：`work/02_analysis_code/system_realism_nominal_qualification_20261019_v1/`与同名results。项目根执行 `python work/02_analysis_code/system_realism_nominal_qualification_20261019_v1/ops.py submit --receipt work/04_results_and_datasets/system_realism_nominal_qualification_20261019_v1/submission_chunk_001.json`；状态用同入口`status --receipt`，完整归档`collect --receipt`。同冻结源续块须旧终态/本地全结果核验后`submit --previous-receipt OLD --receipt NEW`；已有回执拒绝重提，UNKNOWN先协调，不热改已部署文件。

本地仅AST/运维，物理计算在单GPU/1h Slurm；cuPY float64/complex128，沿用tmm5090+cuda12.8与原冻结requirements，本地输出部署tar/hash、四分区及test-only、旧终态/无副本、stdout/stderr、独立回执。无随机种子（确定性前向），参数六点见audit.py；旧3072缓存只读、新变体独立精确输入缓存。补验使用30项全谱单因素比较而非旧28组任务；详细门槛/设计边界见主报告和低NA设计页。旧版本失败不覆盖，材料未验证与数值资格分开。

08:24仅资格证据梳理，未新增/修改/执行科学代码；主报告新增剩余门槛账本，依据stage01_v2原audit.py及既存spatial_readback.json。四波长积分/窗口/返回证据与完整全谱网格证据不可互换，新材料定义需新冻结与对应资格；没有新增作业，fullgrid不续提。

08:16无代码执行变更：登记PDF入口网页核实为出版社购买/摘要页，未取得PDF或补充常数，不存在“已下载Roychowdhury全文”的本地文件。原Crossref/403证据仍保留，不重跑旧probe、不把HTML另存成PDF。整体0–1仍未放行。

08:06来源访问入口：`python work/02_analysis_code/system_realism_material_review_20261018_v1/probe_roychowdhury.py` 已实际执行，目标存在拒绝覆盖。本地Python3.12.4，固定两URL各25秒，结果同名results目录roychowdhury_access.json及.response，记录源码/响应hash。Crossref200给出出版社摘要与PDF入口，AIP正文403；尚无数值表/全文下载，不是科学仿真或材料资格。原始记录保留供后续核查公开PDF/补充材料。

07:56文献审读本地入口：项目根运行 `python work/02_analysis_code/system_realism_material_review_20261018_v1/review_chen.py`，实际Python3.12.4、Poppler绝对路径见源码/manifest，输入固定机构URL；输出同名results目录972495字节原PDF、page_6.png、来源hash与render日志。已实际执行与视觉审读，无数字化n/k或科学仿真。输出存在拒绝重跑，历史PDF不覆盖；stage1_release=false，未改变原输入。首次网页截图接口失败，改用本地Poppler，未将网页失败当数据缺失证明。

07:47仅文献筛查：新候选Chen/Lee2000机构全文与原始来源链接在主报告，未下载/数字化为数值输入、未新增或执行仿真代码。不得把候选文献当已通过材料表；fullgrid已结束，无新作业可续提，后续处理阶段1输入资格。

07:37最新：fullgrid分支已结束，chunk008/job1708536 COMPLETED(0:0)，continuation.pending为空，**禁止再续提该分支**。完整证据 `work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/unpacked_20261018_073503/`；归档84,613,120字节full_archive_1708536_20261018_073503.tar，SHA256 baaf0603d527d3f8fe4ce5c23cbf94c1e62c4f5ba669214093c901243d0be76a。既有download_archive/unpack_longpaths/verify_results/verify_cache均实际执行，12组完整谱/6配对及12×643缓存通过本地核验，报告位于local_verification。所有部署源保持冻结；stage0_release=false是整体资格边界，不因本分支完成而改为true。下一步阶段0剩余范围与阶段1材料资格，不执行2–6或恢复旧扩展；下面运行状态为历史。

07:08:48最新：chunk008/job1708536 RUNNING，Start07:08:18、排队24秒，节点wqd10nbj04g1；一次查询SSH失败保留后重新确认成功，禁止据UNKNOWN重提。下文PENDING为历史瞬时记录。

07:08当前唯一job1708536，显式回执 `work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/submission_chunk_008.json`；07:08:04 PENDING(Priority)，查询/回收指定chunk008，不得重跑已有回执。旧chunk007完整证据unpacked_20261018_070436及82,001,920字节full_archive_1708488_20261018_070436.tar（SHA256 34f6cea4ff324ba34967925b8c7fbdfcd91c61b56a34fa02bd82e8d8835bc989）。既有下载/安全解包/全谱/缓存核验均实际通过，lower_edge:3072保留456节点；两次前置连接失败证据保留、未实际提交，重做全部检查后才唯一续提。科学四文件冻结版本和固定output不变，stage0_release=false。

06:45增补：chunk007/job1708488运行中；science_20261018_064433已由既有collect_chunk_science.py回收、verify_results.py实际读回十一组完整谱及五个配对，结果见local_verification/fullgrid_readback.json。新增lower_edge:2048留出最大差2.0956798912896701e-7通过，3072尚缺，stage0_release=false；无代码修改，非终态完整归档。

06:25增补：chunk007/job1708488仍RUNNING；既有collect_chunk_science.py实际取回science_20261018_062435，verify_results.py读回十组完整谱和五组配对，报告位于该快照local_verification/fullgrid_readback.json，新增zero_tilt配对最大差1.761360068353035e-6通过原2e-5。非终态完整缓存归档，stage0_release=false，未新增或修改代码。

06:08:21最新：chunk007/job1708488 RUNNING，Start06:08:09、排队27秒，节点wqd10nah09g5。下文PENDING只历史快照，运行中不重提或迁移。

06:07当前唯一作业1708488，显式回执 `work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/submission_chunk_007.json`，06:07:49 PENDING(Priority)。查询/回收均指定chunk007，禁止再次运行已有回执续提。旧chunk006终态完整证据unpacked_20261018_060444及69,498,880字节full_archive_1708384_20261018_060444.tar（SHA256 a93ffac585c127e3e55c46372af3b08dee671056690ebb845fcdf5b6d34f4b07）。download_archive/unpack_longpaths/verify_results/verify_cache已实际执行通过：9组完整谱、4配对、九组完整缓存及zero_tilt:3072的621节点。resume_chunk_v2前置SSH失败证据保留，确认无新回执后重做全部检查，才唯一提交；同冻结源和固定输出，未新增代码，stage0_release=false。

05:35增补：chunk006/job1708384继续RUNNING；既有collect_chunk_science.py取回science_20261018_053444，verify_results.py实际读回九组完整谱及四组配对，报告在该快照local_verification/fullgrid_readback.json。首次非原子归档progress文件消失导致失败，保留后重取通过；不是科学失败。zero_tilt:2048单谱通过不等于该算例空间收敛，stage0_release=false；未新增或修改代码。

05:07:13状态确认：当前chunk006/job1708384 RUNNING，05:06:57启动、排队13秒，节点wqd10nah09g5。

05:07后当前唯一作业1708384，回执 `work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/submission_chunk_006.json`；当前chunk_ops/collect_chunk_science/download_archive均显式指定chunk006，旧chunk005只历史，不重跑已有回执续提。第五块完整证据在unpacked_20261018_050433及58,142,720字节full_archive_1708343_20261018_050433.tar，既有回收/解包/全谱及缓存核验均实际执行通过，zero_tilt:2048保留177缓存节点。同配置续跑非其他反演初值，科学源码不变，stage0_release=false。

04:55科学快照science_20261018_045439及local_verification/fullgrid_readback.json已实际取回/读回；八组完整谱、四组全谱网格配对通过。当前仍chunk005/job1708343运行中，快照非原子、不含完整缓存；stage0_release=false，无源码变更。

04:25运行中快照science_20261018_042442及local_verification/fullgrid_readback.json已实际回收/核验；七组完整谱通过形状/轴/有限性/hash和留出读回，仅三个完整网格配对通过。沿用原保存工具与chunk005回执，没有源码修改，不代表阶段0–1放行。

04:08:46状态增补：当前chunk005/job1708343 RUNNING，04:08:18启动，排队13秒，节点wqd10nah10g5。运行中不迁移；下文PENDING为提交后历史快照。

04:08当前唯一作业1708343，显式回执 `work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/submission_chunk_005.json`（04:08:10 PENDING/Priority）。当前chunk_ops.py/collect_chunk_science.py/download_archive.py均须指定chunk005；chunk004只查询历史。已经实际提交，禁止重跑同回执resume_chunk_v2.py；后续旧终态确认再用新回执续块。运行入口、环境与冻结源不变。

第四块1708259终态数据已回收：同名fullgrid结果目录unpacked_20261018_040453，归档full_archive_1708259_20261018_040453.tar及配套hash JSON/stderr。既有download_archive/unpack_longpaths/verify_cache/verify_results全部实际执行通过；六组完整谱、三配对及六组643节点/一组434节点缓存可复核，stage0_release=false。下一块同配置恢复interior_B:2048，不改初值或科学门槛。

03:45增补：当前chunk004/job1708259仍RUNNING；科学快照science_20261018_034434已用既有collect_chunk_science.py取回、verify_results.py实际本地核验六组完整谱和三个全谱网格配对。报告local_verification/fullgrid_readback.json保留hash，stage0_release=false；非终态完整归档，未改运行源码。

03:06:32状态增补：当前chunk004/job1708259已RUNNING，03:06:09启动、排队27秒，节点wqd10naf02g2；下文03:06:03 PENDING是历史瞬时状态。

03:06当前唯一作业1708259，回执 `work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/submission_chunk_004.json`，PENDING(Priority)，03:05:42提交；chunk003现在仅历史。恢复入口resume_chunk_v2.py实际完成所有前置核查才提交，保留失败原版与日志。当前查询用chunk_ops.py --receipt <chunk004完整路径>，回收同理，不能再次运行已有chunk004续提命令。新增probe_scheduler_alternatives.py无参数、只读本地squeue/scontrol备选探测，成功scontrol输出及失败SSH分别留存，不修改科学核。

02:55后本地运维新入口resume_chunk_v2.py与原版同--previous-receipt/--receipt接口，仅拆分/延长有界前置查询，不改部署核；已实际执行，旧终态通过、活跃列表超时，**未成功续提**。probe_scheduler.py是无参数只读命令解析诊断，保存scheduler_probe_时间戳.stdout/.stderr，已执行；没有替代调度器或证明可提交。当前仍无chunk004；下一次先解决或核实活跃状态，保留两版失败证据。

02:47后注意：chunk003对应1708188已终态；续提两次在前置查询超时124停止，chunk004尚不存在，没有新作业可查询。下一次仅在确认无chunk004回执时重做resume_chunk.py --previous-receipt <chunk003完整路径> --receipt <同目录submission_chunk_004.json>；如果回执已存在，先协调状态，不重跑。所有查询超时输出已自动本地留存。

第三块1708188终态：fullgrid同名结果目录 `unpacked_20261018_024458/`，完整tar为 `full_archive_1708188_20261018_024458.tar`，下载/安全长路径解包/两项读回工具均实际执行通过。五组完整谱、两组全谱网格配对、五组643节点与一组55节点缓存可复核；stage0_release=false。chunk_timeout.json指interior_A:3072，仅按同冻结配置恢复，不用作其他反演初值。

02:25运行中科学快照：同名fullgrid结果目录 `science_20261018_022459/`，以现有collect_chunk_science.py指定chunk003回执取回，再用verify_results.py --snapshot <该目录>实际读回，local_verification/fullgrid_readback.json记录4组完整谱及2个全谱网格配对通过，stage0_release=false；该快照不含完整checkpoint，不等同终态归档。未改源码。

2026-10-18第三块当前回执为 `work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/submission_chunk_003.json`，job1708188；原submission.json和chunk002仅作历史。项目根目录执行下列只读查询/回收；下载完整tar后另用unpack_longpaths.py --archive <tar> --target <新目录>，避免Windows路径长度错误。download_archive.py仅下载不解包，150秒内界，工具异步返回；超时保留partial而不称完整。

```powershell
python work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/chunk_ops.py --receipt work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/submission_chunk_003.json
python work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/download_archive.py --receipt work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/submission_chunk_003.json
```

第二块终态完整数据在同名结果目录unpacked_20261018_014510，verify_results.py与verify_cache.py均已实际读回，3组全谱和首个全带宽网格配对通过；stage0_release仍false。download_archive.py为后加本地运维辅助，不在原四文件部署清单内，不冒充冻结数值源码。续提工具遇UNKNOWN/不一致资源表停在实际提交前，只有确认新回执不存在时才能重做前置核查；已有SUBMITTING_UNKNOWN必须先协调回执，不能重复提交。

- 项目工作目录：`D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu`。
- 原始冻结来源：`work/04_results_and_datasets/system_realism_stage01_20261017_v1/frozen_snapshot/`，保持原始 `work/...` 树；tar与source_manifest保留。五个固定CPU哈希匹配，不使用已发生变化的当前网页源码替换旧冻结文件。
- v1脚本：`work/02_analysis_code/system_realism_stage01_20261017_v1/`，部署包中实际用过的5个代码文件另有deployment_manifest，后续排障工具不冒充当时已部署版本。
- v2脚本：`work/02_analysis_code/system_realism_stage01_20261017_v2/`，独立修复worker的source_bridge路径；不改v1运行/历史源码。
- 可用材料与尺寸候选：`work/04_results_and_datasets/system_realism_inputs_20261017_v1/`；公开YAML和nm单位CSV、manifest、design_feasibility.json。
- 本地交付静态检查：同目录 `delivery_validation.json` 已核对26个Python文件语法、两版实际部署源未改变、最初Cu/TiO₂原始材料hash一致；代理材料hash另见proxy_materials_manifest及收集器校验。这不运行数值worker，不赋予科学资格。
- [阶段记录与放行条件](../04_Experiments/System_Realism_Stage01_20261017.md)。代码保存不等于数值资格通过。

## 执行顺序及复现边界

1. 原始取回入口是v1 `remote_ops.py fetch`，随后 `prepare.py`；现目录已存在，两者故意拒绝覆盖。原始bundle是源和同算例历史观测快照，不包含大环境/密码。
2. v1 `deploy.py`冻结本地allowlist、明确上传、源码校验、唯一提交回执。已有失败及源码版本保留。v2另做新bundle，提交前核对1707779终态；各次部署及恢复操作stdout/stderr都写入对应结果目录。
3. 再次计算应建立**新独立版本/结果路径和新提交回执**，引用同一冻结snapshot，不直接重跑已有deploy脚本，不热改运行中的audit。恢复相同未完成块可用同一源码及固定output，但应另留作业回执；当前工具未自动承诺跨块续提。
4. 查v2状态（只读、有界，超时为UNKNOWN）：

```powershell
Set-Location 'D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu'
python -u work/02_analysis_code/system_realism_stage01_20261017_v2/job_ops.py
```

5. v2输出回收（每次新建带时间戳的本地目录/压缩包，不覆盖旧结果）：

```powershell
python -u work/02_analysis_code/system_realism_stage01_20261017_v2/job_ops.py --collect
```

运行中推荐 `python -u work/02_analysis_code/system_realism_stage01_20261017_v2/collect_results_v2.py`，排除可再生成Gram缓存，保留全部科学NPZ和日志；仅接受明确列出的进度文件变化tar警告，并标注非原子快照。初版collect_results.py的并发变化失败已保留。作业结束须再取最终日志及完整结果。已完成数据验证/绘图入口：

```powershell
python work/02_analysis_code/system_realism_stage01_20261017_v2/verify_and_plot_replay.py --snapshot work/04_results_and_datasets/system_realism_stage01_20261017_v2/science_20261017_211146
```

材料代理入口 `collect_proxies_v2.py`读取已固定原始表，9/10列正确映射；`material_audit.py`是本地CPU独立平面膜参考诊断，`fit_pmma_proxy.py`是固定三起点的本地材料预处理探索，不是GPU整机结果，当前拟合未释放。各自参数、输入路径与验证状态保存在同名结果JSON/NPZ中。不要覆盖原始收集器失败或把其当成功执行版本。

6. 材料收集脚本 `system_realism_inputs_20261017_v1/collect_materials.py` 先解析数据库上游commit，再使用该commit原始URL、保存来源/hash/许可及YAML/CSV。现结果拒绝覆盖；严格复现已有数据应使用materials_manifest中**已固定commit**，而非再次解析新的main头。材料下载需要联网。
7. `design_inputs.py`只做尺寸/采样可行性计算；本次Windows Python3.12.4已执行。不是波动传播、噪声ensemble或盲反演，不能把它当阶段2–6结果。

## 计算节点环境

- Slurm：一GPU，5090申请8CPU、4090申请6CPU，时限1小时；当前HP试检被拒，未拿真实作业试权限。
- 源码数值类型继承float64/complex128；CuPy/cufinufft，CPU只负责调度/文件/不可变初始化及显式CPU诊断；无GPU不可用时的隐式CPU回退。
- 原tmm5090 Python3.11作为基础；计算节点tmp内venv继承system-site-packages，从既有只读wheels安装requirements。精确包版本见逐job `environment_JOBID.txt`，bootstrap与pip完整日志保留。没有复制整环境到wiki。
- fullband生成无随机噪声；此审计无优化初值/搜索seed。材料与设计参数是来源/设计输入，不是统计样本；后续盲反演的搜索seed、噪声seed必须分开登记。
- backend保留13路径、0.625nm空间节点、0.002nm严格内部仪器网格、0.02nm报告点距/名义ILS。返回次数、内部网格进一步加密尚须独立审计，当前不签发stage0通过。

## 当前验证状态

### 10月18日00:04后：同版本续块1708056（当前）

原1707897内部3100秒截止后COMPLETED，排队8秒、运行51分55秒；1任务完成、11待继续。完整归档job_1707897_20261018_000556.tar已保存，原普通解包失败目录保留，以unpack_longpaths.py独立解包至unpacked_20261018_000556；Windows长cache路径须用扩展路径参数供verify_cache.py读回。已验证2048的643节点和3072的518节点连续有效，科学NPZ重新验证；没有全谱配对结论。

```powershell
python work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/chunk_ops.py --receipt work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/submission_chunk_002.json
python work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/collect_chunk_science.py --receipt work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/submission_chunk_002.json
```

第二条排除可再生成缓存，只取科学结果/日志；终态完整归档用第一条加--collect（130秒有界），在工具持续工作时保持可交互，不阻塞等待一整小时。若WinError206，完整tar不丢失，用 `unpack_longpaths.py --archive <tar> --target <新目录>`，不得覆盖旧失败目录；再运行verify_results.py及verify_cache.py。

本次实际续提入口 `resume_chunk.py --previous-receipt <原submission.json> --receipt <submission_chunk_002.json>`，已成功1708056；再次执行将拒绝已有回执。未来chunk003应明确previous-receipt指chunk002、receipt指全新chunk003，必须先终态回收校验及核实无活动副本，不能在1708056运行中调用。源码/配置不变，无随机初值/旧逆解使用。辅助脚本都本地保存，不在原部署包，不修改已部署4文件；当前状态用新回执，原job_ops.py仅查最初1707897。

### 最新完整空间网格审计（1707897）

已完成数组读回入口：`python work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/verify_results.py --snapshot <science或collected目录>`，只做本地检查，无新光学计算。222737运行中快照包含large_tilt:2048完整五路20001点，形状/轴/有限性/hash及17留出检查通过（最大2.79976e-7）；3072为62/643节点，尚无全谱配对资格。快照非原子，完整日志/缓存须终态再取；旧粗网格失败不被覆盖。

运行中轻量回收入口：`python work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/collect_science.py`，排除可再生成checkpoint；仅取科学产物、progress和日志，每次新快照，不能视为原子终态。22:18运行中快照science_20261017_221804只有大倾角2048进度486/643，worker stderr空，尚无完整科学NPZ可判资格。完整缓存/最终日志仍在终态用job_ops.py --collect取回。辅助脚本在部署后新增、不改运行源码；语法及已部署hash检查通过。

- 1707885终态完成，排队12分41秒、运行3分43秒；终态快照 `system_realism_stage0_instrument_20261017_v1/collected_20261017_215748`，本地新增verify_results.py已验证两算例四级网格全部完整数组及累计差，instrument_readback.json记录hash。此辅助文件不在已部署包，不修改冻结audit。
- 独立代码 `work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/`，同名04结果目录与remote，唯一回执1707897。实际部署audit.py/deploy.py/job_ops.py/remote_batch.sbatch四文件；后加pending_resources.py仅本地查询。六算例、2048与3072、每个643个空间谱节点、五路各20001点；阈值2e-5不变，17个离节点原始场留出。
- 一小时块内部截止3100秒，未完成任务缓存写在新output/checkpoints_算例_网格/精确配置digest中；作业终态后核验continuation及NPZ，再以同冻结版本不同回执续提。源码不变，禁止重跑现deploy.py；它会拒绝已有receipt。各cache文件只属于同算例同配置恢复，不作其他反演初值。

```powershell
python work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/job_ops.py
python work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/pending_resources.py
python work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/job_ops.py --collect
```

回收包含新完整科学结果、缓存和日志，逐次新目录不覆盖。运行中的tar若文件变化返回非零会保留归档、拒绝当作完整回收；终态再取。新整机/材料资格尚不成立。

### 最新独立仪器网格审计（1707885）

21:42:12 `pending_resources.py`只读复核：1707885 PENDING Priority、公共5090/4090均0空闲，HP有空闲但权限拒绝；无替代副本。两补充代码目录11个Python语法及实际部署hash未改检查通过。已部署5文件之外的reconcile_submit.py、pending_resources.py仅为本地辅助，不冒充远端运行源码。

- 1707860全部18项完成；终态快照 `system_realism_stage0_refinement_20261017_v1/collected_20261017_213830`，`verify_refinement.py --snapshot <该目录> --previous <v2 science_20261017_212734>`已实际执行，六点加密及返回采样通过，完整stage0=false。
- 新代码 `work/02_analysis_code/system_realism_stage0_instrument_20261017_v1/`，同名04结果目录；实际部署5文件包括audit.py、deploy.py、deploy_v2.py、job_ops.py、remote_batch.sbatch，reconcile_submit.py是后加本地恢复工具，不冒充原包内文件。部署manifest/hash、各次失败及唯一submission.json保留。
- 运行入口为相同一GPU一小时Slurm，依赖旧v2冻结snapshot、同算例完整643个节点精确缓存；没有复制原大环境或给其他算例提供初值。新增各级内部grid完整五路20001点输出，保持固定geometry，不当作加密空间全谱资格。缺节点拒绝继续，原缓存不得修改。

```powershell
python work/02_analysis_code/system_realism_stage0_instrument_20261017_v1/job_ops.py
python work/02_analysis_code/system_realism_stage0_instrument_20261017_v1/job_ops.py --collect
```

已有回执后不能重跑deploy/reconcile_submit；未完成的冻结块续跑须新回执、先核对旧终态。材料PMMA边缘/拟合及整机其他资格仍待处理，不能因本块结束自动放行2–6。

- 1707783已终态完成；本地最终科学快照 `system_realism_stage01_20261017_v2/science_20261017_212734`，两组全谱重放通过、42个空间数组有限；六算例采样检查4过2未过，不签发stage0。`local_verification/spatial_readback.json`保留逐文件hash及重新计算的差。
- 独立补充版本 `work/02_analysis_code/system_realism_stage0_refinement_20261017_v1/`；部署时仅audit.py、deploy.py、remote_batch.sbatch三文件在包内，后加本地job_ops.py/verify_previous.py不冒充已部署源码。旧snapshot明确只读引用v2，当前提交1707860，固定输出路径与源码hash见对应结果submission.json/deployment_manifest.json。不得重跑deploy.py造成第二副本。

```powershell
python work/02_analysis_code/system_realism_stage0_refinement_20261017_v1/job_ops.py
python work/02_analysis_code/system_realism_stage0_refinement_20261017_v1/job_ops.py --collect
```

`verify_previous.py --snapshot <v2快照目录>`仅做本地结果读回，已执行；补充GPU审计未完成，不混为已验证。新块保留原六算例参数及四波长、不含随机优化，12/16返回原始场对照，不改历史核。3584网格600nm方形角谱传播检查失败会报错，不允许截断倏逝项兜底。

- 已执行：源码取回、五项固定CPU哈希和全部上传文件hash校验、v1作业内存储写入及依赖安装、公开表结构/覆盖检查、傍轴/像素采样尺寸计算。
- v1未进入数值核：source_bridge模块路径错误，保留1707779 FAILED(1:0)完整异常栈。
- v2数值状态应与对应job的closure.json、full_*.npz、nodes_*.npz、continuation.json及日志一起核对，不能只看Slurm结束码。
- 任何新物理模块、真实噪声或实物接收替换均未在本页宣称通过。
