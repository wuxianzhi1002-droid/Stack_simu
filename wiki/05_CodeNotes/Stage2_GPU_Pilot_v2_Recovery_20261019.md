---
type: code_note
status: draft
created: 2026-10-19
updated: 2026-10-19
sources:
  - ../../work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v2/
  - ../../work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v1/unpacked_20261019_130214/
  - ../../work/02_analysis_code/system_realism_stage2_submit_ops_20261019_v4/
tags: [stage2, GPU-device-visibility, environment-failure, not-scientific-pass]
---

# 阶段2先导v2：设备不可见失败的保留、诊断与新版本重试

## 一句话结论

### 19:27最新：v2有限六点先导已验收通过

1714087于13:50:22启动、13:54:06 COMPLETED0:0，RTX5090/wqd10nah11g1，运行3分44秒；19:27回收307200字节包，SHA256 6d866415ce0671b926766cfb10867afab9ef65308c30fbe3bb6a083ac80cbeb7，安全解包unpacked_20261019_192725。原verify_pilot与独立verify_delivery.py实际通过6/6及精确输入类型/配置/十四源码hash/三位置设备信息；旧场Gram最大差6.106226635438361e-16。本次单GPU可见/有限先导通过，但不证明旧节点硬件根因，不扩张为全谱/模式/OAP/生产资格。用户要求仅等输出，0-6已删除、未自动新提；[结果与实际复现](../04_Experiments/Stage2_GPU_Pilot_Results_20261019.md)。以下为恢复时历史。

1714013于12:51:07 FAILED1:0、运行2分46秒。完整30720字节归档及日志实际读回，错误为`cudaErrorNoDevice`：初始化未发现可用CUDA设备，**0个科学点、未执行数值闭合**，不是光学门槛失败，也不能认定具体节点硬件损坏。节点/分配/环境归因尚未解决。

另存v2及运维v4，不热改v1。原pilot.py/detector_port.py/verify_pilot.py逐字节相同，配置除version完全一致；新增设备可见性记录与fail-fast，暂时排除本次失败分配的wqd10nbj01g1（5090候选），不覆盖CUDA_VISIBLE_DEVICES/不跨可见设备映射/不回退CPU。该排除只是有标签运维绕行，**不是已证明修复成功**。8项本地测试、AST、A/zero基线及14部署文件远端hash通过；实际GPU是否可见及先导结果均须新作业证据。

## 已实际验收的失败包

- 前驱：pilot_v1/submission_pilot_001.json/job1714013，Slurm 12:48:21→12:51:07，gpu_5090/8CPU/1h/wqd10nbj01g1；sacct FAILED1:0。squeue完成后返回1，不否定真实sacct终态。
- 归档：v1/full_archive_1714013_20261019_130214.tar，30720字节，SHA256 `4250181bbee9dd85c6067e0a8db30ae0373cfdab37ad460745346c235f89131e`；首次collect SSH255/0字节失败原样保留，第二次完整回收。
- 安全解包：v1/unpacked_20261019_130214，包含Slurm out/err、output/pilot_started.json、failure.json、environment_1714013.txt；无runtime.json、无NPZ、无pilot_report。原verify_pilot实际因缺pilot_report拒绝，不签科学通过。
- 新verify_failed_predecessor.py实际检查完整包hash/环境CuPy13.6/同job及错误/无科学输出，并捕获原验证器失败stdout/stderr，生成**failure_readback.json**（environment_failure_readback=true、scientific_pass=false、0科学点）。这不是科学验收报告；已有报告不覆盖。

## v2逐文件职责与不变项

目录`work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v2/`，结果同名。10个本地文件+4个原样依赖打包，manifest SHA256 `4b0f8d616890c706f6fe0a14ade5141ae89dc89d55ed4fb01c42c2692fd21e6d`。远端`/data/run01/scxl838/system_realism_stage2_gpu_pilot_20261019_v2`，output/；初次部署tar hash/解包通过、最终hash查询SSH255后以READY只核hash重查，14项全部OK，未重传/热改。

| 文件 | 作用与验证状态 |
| --- | --- |
| config.json | 仅version更新为v2，全部波长/案例/空间/模式/门槛/未放行标记与v1相同，实际本地等同测试通过。 |
| pilot.py | 原v1逐字节副本，原两锚点×三波长/旧场闭合/单离轴源双偏振/原始检测控制，未修方程。 |
| detector_port.py | 原v1逐字节副本，样品/参考分别线性响应后比值，禁止平均模式比值。 |
| ops.py | prepare/status/collect沿用，部署allowlist增设备探针与失败读回工具；旧submit显式拒绝，必须独立v4门禁。 |
| remote_batch.sbatch | 单GPU1h、旧hash/CUDA12.8/原venv离线依赖；profile前仅元数据，module后及venv后设备探针；探针失败即停止模型。不重写CUDA可见性，不擅自切换设备。 |
| device_probe.py | 必须SLURM_JOB_ID；记录白名单分配变量、设备文件、解释器/主机，GPU模式记录nvidia-smi元数据、CuPy count/name，必须恰1可见GPU。无数值模型/基准，也不把nvidia-smi全卡列表当获准计算设备。 |
| test_pilot.py | 原5本地检测/配置测试+配置/核逐字节不变、元数据不改分配、登录执行拒绝，8/8实际通过，无GPU。 |
| local_preflight.py | 原版本复制，实际运行AST/8测试/A与zero五控制证据，输出preflight_20261019_v2，拒绝覆盖。 |
| verify_pilot.py | 原v1逐字节副本；新成功终态完整回收后方可实际读回，现未签科学通过。 |
| verify_failed_predecessor.py | 仅本地验收上述1714013环境失败证据/完整hash并保存失败验证日志；已实际生成failure_readback.json。 |

4个依赖power_contract.py/receiver_port.py/incident_port.py/mode_tables.py仍从原ports/incident/modes包原样取allowlist，来源与hash见deployment_manifest.local_origins，不当新实现。

## v4运维与重试边界

独立`system_realism_stage2_submit_ops_20261019_v4`四文件保留旧v2/v3与全部失败。submit_once.py本地验证14冻结文件、真实1714013回执/失败snapshot/完整归档与逐文件hash、failure_readback确为0科学点环境失败；remote_preflight.py单SSH重核前驱FAILED1:0、无活跃realism、四候选/有界test-only、全部依赖和新部署hash，再持久UNKNOWN回执后唯一sbatch。5090 test-only与真实提交同加`--exclude=wqd10nbj01g1`，4090不需该排除；不预先断言其它节点可用。

partition_policy.py是技能原样副本，test_submit_ops.py八项本地安全测试实际通过；没有修改技能或旧科学核。当前v4 run实际调用后状态以同名results/attempt_001.json与新v2正式submission_pilot_001.json为准。已有请求只能reconcile；UNKNOWN不得另建副本。

```powershell
python work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v2/verify_failed_predecessor.py --snapshot work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v1/unpacked_20261019_130214
python work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v2/local_preflight.py --output work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v2/preflight_20261019_v2
python work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v2/ops.py prepare
python work/02_analysis_code/system_realism_stage2_submit_ops_20261019_v4/submit_once.py reconcile --attempt attempt_001
```

前两已有输出不可覆盖，不要为状态查询重复执行。仅当当前v4请求不存在/所有前置明确未到sbatch时，才允许run新独立attempt；正式回执存在则仅原v2 ops status/collect。终态安全解包/verify_pilot实际验收，不把设备探针通过或Slurm COMPLETED当先导科学通过。

## 适用范围仍不扩张

保持A/zero×200/400/600nm、3072/1.6mm、瞳512×2048、ROI96×384/5ROI/NA.0125/12返回、complex128/eps1e-12、闭合1e-9；三波长不替代全谱/17留出2e-5/模式数/窗口/五方案资格。无优化/盲反演/真实OAP或实机准确度承诺，材料仍原名义豁免。阶段0保留12/30及全部精确cache/失败，不自动chunk010。
