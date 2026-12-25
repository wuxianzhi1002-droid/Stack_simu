# 验证 B 阶段 B v2 复现

在 STACK_simu 主仓运行。正式入口运行前要求 v2 结果根目录没有生产输入或输出，已有发展自测子目录 development 可以保留。复验完整 SHA 清单使用最后一个命令。

    python -B work/02_analysis_code/visnir_stage_b_screening_20261223_v2/run_clean.py 8
    python -B work/02_analysis_code/visnir_stage_b_screening_20261223_v2/verify_and_report.py --manifest-check

Windows 本地 Anaconda Python 3.12，依赖 NumPy、SciPy、Matplotlib 和 Pillow。正式入口设单线程 BLAS，每个观察和求解批次使用 8 个分片。所有 Python 入口及导入模块遵守 python -B 和 sys.dont_write_bytecode=True。复现应在独立副本上执行，避免更改正式封存结果。

真值种子 2026122201、观测主种子 2026122202、求解主种子 2026122203、配对重采样基准种子 2026122299、重放乱序种子 61223。真值和先验分别由 SeedSequence 子流生成，沿用历史 T0 八例作为固定校准样本。M1、M2、M3 异网格和 M6 各用 48 例。M3 同八波长及 M4/M5 各档用事前分层子集 24 例。数据包参数以 protocol_stage_b_exec_v3.json 为准。

输入包含五份合成 CSV 校准、三种源谱、两条路线硬件和光功率配置、UV 预算、各散斑核的 Cholesky 因子和核审计。校准为名义解析模型采样。4b 和 5a 的有限积分支持为 405–905 nm。监测噪声用比值一阶传播的逐帧条件方差。5a 轨 2 缩放采用在名义电子匹配点设置的固定 TIA 量程。同八波长匹配逐 ROI 逐通道协方差迹，异网格匹配五 ROI 平均逆迹之和，缩放先于串扰混合。

生产数据与日志位于 work/04_results_and_datasets/visnir_stage_b_screening_20261223_v2/。execution_logs 逐步记录命令、UTC、代码摘要、执行及跳过数量。development 保留正式封存前的输入试建及首轮 T0 重放自检的失败留痕。首轮在重放顺序判别处停止。第二轮的重放通过，但求解白名单缺两份冻结材料表，未产生有效拟合。两轮均未评分。正式运行使用四个 T0 重放算例。正式运行的首次输入和代码冻结以根目录 code_and_inputs_freeze.json 为准。各批次阶段在输入与源码冻结后运行。观察与拟合分片均指定 --overwrite。T0/B 分批独立封存并运行 G_replay.py，T0-C2/C3 硬门禁由 run_clean.py 在 B 批前检查。得分结果、零跳过、门禁和自检状态以盘上 JSON/CSV、日志、selfcheck_verification.json 及最终中文报告为准。

私库逐例记录模型实际扰动、聚合电子数和协方差。公开观测 NPZ 保留指定六字段。角色白名单和探针适用于同一 Windows 用户下的进程边界。数值验证范围限本地模型 L2，实际硬件校准、外部独立审计结论和 L3 实验另行验证。

## 本批末端验证与封存

正式生产的观察、拟合、评分、图件和后快照均完成。原末端自检的逐元素容差在 12 份 4b QTH 矩阵的近零非对角项上拒收，已保留失败日志。以下复核按每个 $2\times2$ 矩阵最大绝对元素归一，用双精度机器精度的 8 倍作容差，复算全部 1,296 例并检查五图。该入口在科学封存后独立归档。前置绑定的 Python 源、观测、拟合和评分维持原字节。

    powershell -NoProfile -ExecutionPolicy Bypass -File work/02_analysis_code/visnir_stage_b_screening_20261223_v2/verify_roundoff_recovery.ps1
    python -B work/02_analysis_code/visnir_stage_b_screening_20261223_v2/render_figures_and_manifest.py --manifest-only
    python -B work/02_analysis_code/visnir_stage_b_screening_20261223_v2/verify_and_report.py --manifest-check

图 1 末组图例与可见柱形无重叠，图 2b 标题及纵轴使用 max-5ROI。图 1、3、4 模型压力档标签和五图 300 dpi 元数据由复核入口验证。
