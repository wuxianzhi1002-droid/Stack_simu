---
type: code_note
status: draft
created: 2026-10-20
updated: 2026-10-20
sources:
  - ../../work/02_analysis_code/commercial_optical_train_fullband_20261020_v4_scxm685/
  - ../../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v4_scxm685/
tags: [GPU, reproduction, scxm685, engineering-reference]
---

# 商用全谱v4：scxm685本地复现及执行记录

2026-10-20晚当前入口已转[云v5复现](Commercial_Fullband_Cloud_Reproduction_20261020.md)。本页保留原v4历史；1718321节点189/189完成且完整回收到本地/核验通过，但控制器DOWN时调度终态未知。用户要求原已运行job保持不动，本轮不取消、不重提、不重复189组；连续谱是云端独立后续步骤。

## 范围

本轮迁移原工程参考模型、完成新账号400nm/GH3资格作业后，续提正式全谱首个短块；不把资源可用或单点一致性当全谱科学通过。用户允许按新账号实际集群选择分区，公共5090/4090试提交通过、HP拒绝；选择gpu_5090、account scxm685、1GPU/8CPU/01:00:00。不改真值、数值门槛、固定光路、源分布、TMM或严格ILS。

## 已保存的实际版本

- 本地代码：`work/02_analysis_code/commercial_optical_train_fullband_20261020_v4_scxm685/`；结果同名置于`work/04_results_and_datasets/`。
- 运行根：`/data/run01/scxm685/commercial_optical_train_fullband_20261020_v4_scxm685`，计算节点可见性需新作业确认；不是home/vast，也不沿用旧账号目录。
- 最终运行包`deployment_02.tar`，SHA256 `8b62fa02688f8f6a13ebe679cf5d10ccad754afea56f2dfb2f9e8e5cde4de701`；源码清单SHA256 `a5b95dd7b7b1535c985516ba0351e2b9c2e1974cd73fd101c4ee29b383bfdc99`，见`local_audit.json`。初稿`deployment.tar/deployment.json/code_draft_01.sha256`保留，不作为本轮最终清单。
- 最终41文件/44归档成员，本地完整成员读回和远端code/input/wheel逐文件hash通过。`audit.py`、`verify_smoke.py`是部署后保存的本地读回工具，不在远端冻结包内，不改变运行fingerprint。
- 后加本地environment_status.py/environment_detail.py只读诊断确认venv/ensurepip进程仍在；test_submission.py六项fake-query门禁实际全过，网络0、真实job0，测试产物保留在submission_tests_01/。模拟123456/987不是真实GPU作业。
- 8个科学/参数/依赖版本文件与v3完全相同；7份旧模型依赖按原hash保存在results的`frozen_dependencies_01/`，原source_bridge guard未绕过。receiver_port/power_contract/device_probe是v3白名单保存依赖，不是重新推导。
- 初始包只含400nm复场/仪器/原CPU参考及八轮。新单点通过后，full_inputs.py沿原hash读取v2准备的93λ/186打包场文件、两仪器文件及输入manifest，显式189文件/1512376320B，SHA256 `8b5c97b6c30f61c4718f958fffc73854bb76bd36b8d48d24457a0d01773c89bd`；执行任务正常传输，不额外复制原生ZBF/环境到本地。没有重算93λ光场。

## 环境与输入

本地命令在仓库根运行，使用`work/06_environment/open_optics_validation_20261001/Scripts/python.exe`（Python3.12.4、NumPy1.26.4/SciPy1.13.1；这里只打包/SSH/结果读回）。新远端基底模块`miniforge3/25.11.0-1`实际Python3.12.12、`cuda/12.8`。原共享盘逐文件venv等待600秒超时、远端终态未知，保留且不用于作业。另存独立install_fastenv_v2.sh：临时盘安装、pip check/import、单tar保存后另目录重展开，对比freeze一致且导入通过；实际退出0。ready首次只读查询SSH255不伪称环境失败，提交前完整ready/hash重新核实通过。

实际计算环境`environment_fast_v2.tar`为622202880B，SHA256 `fe2d4eeecfcbc4fe1dcbbbd6da0a7ba344eb979bec4a23f292856ce3b85a688c`。计算节点临时盘展开，执行设备探测和原数值代码；逐job保存environment.txt，与原freeze逐字cmp，不能沿用旧账号环境。附加三脚本清单SHA256 `00a24ffde235d5d425b8cf410199f2df1b47a8f65d69f59aaf982fa124f48f5c`，未修改原code.sha256/fingerprint。

固定requirements：NumPy1.26.4、SciPy1.13.1、CuPy-CUDA12x13.6.0、cuFINUFFT2.5.1、FINUFFT2.5.1、threadpoolctl3.6.0；wheel额外fastrlock0.8.4/packaging26.3，哈希在offline_wheels.sha256。无随机种子：确定Gauss–Hermite 3阶、18源模式。CPU参考与400nm输入逐字沿用v2，详见deployment_02.json的显式来源路径/哈希。

## 实际入口与安全重跑

依次执行了preflight.py、check_partition.py（两次SSH255，未创建作业）、available_resources.py（实际分区权限干跑）、verify_previous_smoke.py（旧277248）、build.py、repack.py、ops.py deploy、audit.py、ops.py install。新用户授权资源集合后没有继续硬用不存在的gpu分区。

打包/部署/安装/提交入口均保护既有目录与回执，不能在原目录盲目二次执行。本轮实际最终入口为`fastenv_ops_v2.py submit`，不是原共享venv的ops.py submit。真实smoke_submission.json为1718308；SUBMITTING_UNKNOWN要先读回远端smoke_submit_receipt.txt，不重新提交。后续状态和终态回收：

```powershell
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/02_analysis_code/commercial_optical_train_fullband_20261020_v4_scxm685/fastenv_ops_v2.py status
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/02_analysis_code/commercial_optical_train_fullband_20261020_v4_scxm685/batch_ops.py status
```

已实际用fastenv_ops_v2.py collect回收1718308全日志/设备/NPZ，再用verify_smoke.py完整读回，`smoke_readback_1718308.json pass=true`。2026-10-20 16:17:01提交、16:17:04开始、16:18:48结束，排队3秒/运行104秒，五ROI比值CPU/GPU差1.8596235662471372e-14、Gram差1.4488410471359344e-14、仪器8.326672684688674e-16。只有400nm/GH3，无全谱或实验精度资格。

随后full_inputs.py build/deploy、batch_ops.py submit在全输入/原code/新bootstrap/envhash与旧终态及无活动副本/精确dryrun通过后提交首块，唯一回执batch_submission_001.json；模式batch、3180秒软计算预算、FINALIZE=0，93λ的GH3/5及三锚点GH7共189组。未完成时后续必须先确认此块终态，回收逐job continuation及完整cache NPZ/complete.json重核hash/形状/有限性/闭合后，才用相同冻结版本与独立新回执续块；不复制已有恢复值给反演初值，不热改运行代码。本地纯mock门禁6+6+7项均通过，无网络/真实job，模拟编号不得当回执。

首块实际job为**1718321**，原smoke1718308终态后串行提交；试提交1718320非实际job。首次状态SSH255记录为UNKNOWN而非排队、未重提。原输入解包虽超过120s本地查询、仍在远端继续；input_recovery.py实际两次只读inspect，确认原tar完成后才正式核189项hash。recover分支没有执行、没有重叠解包/删文件或热改源码。delivery_audit.py实际两次通过32个本地文件AST/索引及原冻结/新增入口hash，后一次已记录本轮正式回执。

随后batch_ops.py status实际成功返回：1718321提交时间16:27:19，**PENDING(Priority)**，Start未知、无已运行时间；不据此预测启动时间。保留唯一等待作业，不重排/重复提交。尚无本批完整谱或节点科学判定。

结果路径固定在同一远端v4根：output/job_JOB/device.json与environment.txt、output/node_cache/输入key/node_job_JOB.npz及complete.json、output/continuation_JOB.json，以及commercial_JOB.out/.err。当前首块不会生成最终连续谱，需所有节点、独立留出/GH/采样/严格仪器门槛核验；不可把节点进度当全谱完成。

连续等待起点15:56、截止16:56（Asia/Shanghai），重试不重置；没有启动自动等候器/定时器，不到时自动重启或取消远端。GPU实际运行时限独立1小时。全谱要在新单点通过后再用同冻结版本单GPU短块；后续完整谱留出/GH/空间收敛未核实前不予资格。
