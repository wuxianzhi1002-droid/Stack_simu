# PMMA + BARC 五层膜九参数对比复现

## 运行环境与路径

Windows 11，本机 Anaconda Python 3.12.4，NumPy 1.26.4，SciPy 1.13.1，pandas 2.2.2，Matplotlib 3.8.4，threadpoolctl。CPU 为八核 Intel Core i7-9700。下列命令在主仓根目录执行，默认从主仓只读加载冻结 v1–v4、光学常数、辐射度与仪器契约。`BARC_OUTPUT` 和 `BARC_REPORT` 应指向单独的复现目录。原交付文件的校验入口为 `python -B "$code/publish.py" verify`。

### 从空结果目录运行

~~~powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONUTF8='1'
$python='D:/Users/wuxianzhi/anaconda3/python.exe'
$code='work/02_analysis_code/pmma_barc_9p_compare_20261216_v1'
$env:BARC_FROZEN_ROOT=(Get-Location).Path
$env:BARC_OUTPUT=Join-Path $PWD 'outputs/pmma_barc_9p_compare_20261216_repro'
$env:BARC_REPORT=Join-Path $env:BARC_OUTPUT 'report/PMMA_BARC_9Param_Comparison_20261216_v1.md'
& $python -B "$code/fit_barc.py"
& $python -B "$code/design.py"
& $python -B "$code/audit.py"
& $python -B "$code/run_cases.py" plan
& $python -B "$code/run_cases.py" bench-acquire
& $python -B "$code/run_cases.py" bench
& $python -B "$code/run_cases.py" acquire --workers 2 --seconds 600 --case-seconds 60
& $python -B "$code/run_cases.py" seal
& $python -B "$code/run_cases.py" solve --workers 2 --seconds 3600 --case-seconds 120
& $python -B "$code/score.py"
& $python -B "$code/figures.py"
& $python -B "$code/report.py"
~~~

复现实验时报告图链按交付目录生成，复现目录中的图件位于 `$env:BARC_OUTPUT/figures/`。正式交付由独立工作树中的 `publish.py seal` 编目并由 `publish.py deliver` 仅安装任务授权的代码目录、结果目录和报告，随后用 `publish.py verify` 从主仓读取并复验。重跑时记录耗时与平台字段可变，逐例种子、输入以及计算路径固定。

## 输入、参数及随机种子

- 冻结 `sparse_wavelength_phase_shift_20261214_v4` 的几何、真值、盲评封存与 v4 物理函数。v4 冻结清单及实际只读指纹见 `frozen_input_hashes.json`。光学材料取冻结 `interfaces.py`。本专项的 BARC 物理模型、PMMA 公式和参数次序见 `physics.py` 与报告。
- M1 250–600 nm 每 1 nm 候选。两膜系各做 K10/12/15 的 D/E 设计，并作四膜波长移植、同厚同实部的透明 BARC 和固定 BARC 厚度反事实。雅可比步长为缩放参数 2.5 × 10⁻⁵，并减半检查。缩放承袭冻结 v3，其中新增的 BARC 列为 10 nm。
- 差分进化与 LHS 种子 20261011，64 个体、45 代。采用完整 1600 点腔长和 1600 点参考臂扫。A00 至多 14 个有界 TRF 起点，每个最多 250 次 SciPy nfev，并保存 njev 及停止码。SciPy nfev 不计入数值差分雅可比的附加函数调用。
- M3 使用冻结 v3 种子序列基数 20261211，观测种子为 0–19。环境序列为 [20261211, 7777, i]，工艺先验共有层为 [20261211, 9999, i]，BARC 为 [2026121605, 9999, i]。名义层厚 PMMA/ BARC/ PSS/ SOC/ TiO₂ 为 30/50/10/40/40 nm。
- M4 冻结真值沿用 ID 10–19。新增 BARC 从 [40,60] nm 生成，序列 [2026121604, case_id]，该层模拟标定用 [2026121605, case_id] 生成误差。观测种子为 1000 + case_id。M2 用 ID 11 与 17 分别对应 K10/K15，使用同一 BARC 抽样规则，无噪声及 RF 上表面项。
- 同 K 使用五膜优选波长作头对头对照。C1/C2 使用 v2 采集参数。M3 全扰动使用 v3 20 s、单色仪效率 0.30 工作点，M4 全扰动使用 v4 1 s 等总功率。M3/M4 的 A00/A01/A11 搜索起点与损失采用 v4 支路的相应结构。四膜和五膜都将 v4 的 48 模板扩展到 64。

## 断点、盲化与已验证项目

每个观测和求解使用原子写入。重启对应命令时跳过已有断点。监督器用两个低于正常优先级的本机进程及单线程 BLAS，观察单例基准后设置超时。调度中断或外部终止时，已完成断点可续跑。数值收敛失败、触边和跳纹作为结果留存。

观测生成读取真值，求解阶段仅读取公开计划、观测散列与允许使用的 A11 外部先验。A00/A01 不使用 A11 先验。基准阶段的两份观测先行单独哈希，分别在独立的采集与求解进程中完成。全量评分在登记全部求解散列后才读取真值。C4 名义先验中心源于已公开名义工艺条件，M4 A11 先验含真值衍生信息。

实际输出为 12 套 M1 优化结果，4 份 M2 零噪声结果，240 份 M3 物理观测与 400 条评分，20 份 M4 物理观测与 60 条评分。报告、3 幅 300 dpi 图、全部 NPZ/CSV/JSON、运行日志和 SHA-256 清单共同保存。数值验证限定为 L2，适用条件与未测材料常数见报告。
