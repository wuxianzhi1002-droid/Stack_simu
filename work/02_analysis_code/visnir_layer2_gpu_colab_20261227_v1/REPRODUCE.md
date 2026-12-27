# 405–905 nm 第二层 CuPy 迁移与 Colab 阶段 1

在 STACK_simu 仓库根目录启动。代码目录与结果目录使用同一名称 `visnir_layer2_gpu_colab_20261227_v1`。正式输入使用 `frozen_inputs.json` 的逐文件字节数及 SHA-256。光机 v2 原始传递 NPZ 的 SHA-256 为 `ba5e51a7bdc55f393c3a4d17575e881363b083feb562be30634015e4034cc704`，加载时逐次核对首轮清单和冻结值。依据为事项 53 最终 L2 独立审核与光机 v2 首轮清单。

## 粗扫修补复现

根目录的 `cpu_reference_g0.json` 用于修补后的 Colab 对照。原版基准逐字节保存于 `g0_pre_fix/cpu_reference_g0.json`，原始两例封存在 `g1_cpu_sample/`。修补后的最终四例位于 `g1_cpu_smoke/final/`，同目录上层留存了修正候选配额前的过程结果和日志。

固定粗扫调用冻结 Stage B 的 `_PROFILE_FN`，基线网格共 1600 个中心腔长和 1600 个参考臂位点。先在 ROI 0 做倾角不变的复谱剖面，再分开扫 X/Y 倾角。公开膜厚配方、16 个盒角点与 36 组 LHS 组成膜厚候选。P2p0 另外使用截断到公开盒内的独立先验中心。轨 B 只在剖面输入上用逐波长射线功率矩阵的公开左逆解混。精确 DE 和精确 B17 TRF 都用原始观测与完整有损算子，解析轻量 TRF 用正向有损代理排序。

32 个剖面候选与 64 点 LHS 中保留的后 32 个候选构成初始种群。40 代 DE 后，在公开名义、DE 和剖面候选中以 $(L_0,d_z)$ 去重保留 10 个解析盆地。优先评估轻量 TRF 排名前三的互异盆地，解析解重叠时用原盆地补齐，另加 DE 原第一名。所有精确局部拟合最多 120 次评价。精确残差的未加权复谱 RMS 大于 0.045 或首轮 TRF 未接受时，触发一次确定性换种的增强搜索，网格 4800×3200、种群 84、52 代 DE，精确精修六个互异起点。以接受状态和精确加权残差排序。新旧膜厚边界诊断均随评分记录。

```powershell
$code = 'work/02_analysis_code/visnir_layer2_gpu_colab_20261227_v1'
$data = 'work/04_results_and_datasets/visnir_layer2_gpu_colab_20261227_v1'
python -B -u "$code/run_g0_equivalence.py" --backend numpy --out "$data/g0_repair_final"
python -B -u "$code/run_g1_production.py" --backend numpy --sample-smoke --out "$data/g1_cpu_smoke/final"
python -B "$code/summarize_and_plot.py" --out "$data/g1_cpu_smoke/final" --sample-smoke
python -B "$code/seal_manifest.py" --out "$data/g1_cpu_smoke/final" --sample-smoke
python -B "$code/verify_readonly.py" --out "$data/g1_cpu_smoke/final"
python -B "$code/verify_repair.py" --publish-g0
python -B "$code/static_checks.py" --out "$data/g0_repair_final"
python -B "$code/verify_repair.py"
```

复跑已封存样本时换用新的输出路径。G1 四例硬门禁由 `smoke_gate.json` 记录，统计和封存保留全部四例，包括判定未通过的拟合。

### 修补后本机四例

| 路线及条件 | 中心 / nm | 双轴最大 / ° | 五区最大 / nm | 四膜最大 / nm | 粗扫 / s | DE / s | 解析排序 / s | 精确 TRF / s | 复谱未加权 RMS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 轨 A 4b A01 | 0.0975 | 0.000102 | 0.544 | 2.34 | 0.417 | 54.74 | 2.85 | 42.62 | 0.001947 |
| 轨 B 4b A01 | 0.0111 | 0.000104 | 0.465 | 2.28 | 0.371 | 49.45 | 2.64 | 39.47 | 0.001825 |
| 轨 A 5a A01 | 0.535 | 0.000107 | 1.002 | 1.61 | 0.238 | 151.49 | 3.74 | 63.14 | 0.002699 |
| 轨 A 4b P2p0 | 0.470 | 0.000102 | 0.914 | 0.871 | 0.245 | 26.13 | 1.87 | 16.45 | 0.002201 |

全部为典型扰动组试样 000。4/4 综合通过，零跳阶、四次 TRF 都接受、每例均执行四个精确起点，四例均未触发生产增强重搜。轨 B 左逆条件数的跨波长最大值为 1.144。计时为同一台本机在并行验收期间记录的墙钟时间。结果目录保留首轮、增强重搜判据和精确分项残差。静态审计用合成返回状态单独覆盖两种增强重搜触发条件。

## 模型和适用条件

- 反演使用四层 PMMA／PSS／SOC／TiO₂ 口径 II，13 条相干微腔反射路径、圆形取样区平均、3 mm 回光窗 etalon、LP405、口径 II 探测器响应及冻结谐波解调。4b 使用 5 芯各自的非对称线型，5a 使用冻结五纵模及翼、逐路滤光和原消光矩阵。投影系数在主机一次预计算，数值模型每进程按路线驻留。反演权重为 $1/\sqrt{\sigma_r^2+0.01^2}$。
- 光机 v2 的 $H_A$、$H_B$ 是到 B1 光纤入口或 B2 探测器面的单位终端振幅，包含上游透过与返回损耗。归一化模型取 $H_AH_B^*/\lvert H_AH_B^*\rvert$。Stage B 输入的电子调制标定用于幅度归一。该功率处理保留了各臂参考面，避免将光机绝对振幅的损耗重复乘入。生产观察的散斑、探测器统计、监视器、步进误差、空气扰动和材料扰动沿用冻结 Stage B 观测器。4b 观察以独立 Simpson 求积使用同一五芯线型。Tier2_realistic_0speckle 采用联合扰动背景、3 ppm 同号共模空气和零散斑。
- 轨 B 的 $M_{kij}$ 表示 4b 波长 $k$、发射芯 $i$ 到接收芯 $j$ 的几何收集分数。输入来自 Stage B 的标定电子代理，包含原光栅效率因子。冻结矩阵来自几何射线窗口命中，故其通道收集损耗单独应用于散粒噪声前的 DC 和调制电子。对角、非对角和未捕获损耗均保留。逆算中每发射芯的投影按其响应及校准电荷还原，乘完整 $M$ 后以接收芯校准电荷归一。守恒检查比较已收集功率和未捕获功率之和。该轨只验证光机代理矩阵与 Stage B 功率链，实际逐芯标定仍待实物。
- 搜索膜厚边界按公开配方 $\pm15$ nm 且下界至少 0.5 nm。公开配方的选择先于私有真值扰动。膜厚先验是独立随机流模拟的 2 nm 标准差外部测量。观察和反演进程分离，求解入口在读取观察与先验前禁止打开私有真值路径。原上限定义用于计算旧膜厚边界诊断，评分时不参与综合判定。
- SciPy 在 CPU 调度 DE 和 TRF。DE 使用 64 个完整候选、延迟向量化更新、每例独立种群和 40 代预算。CuPy 调用只取回每候选标量能量。TRF 每点用 B17 中心差分，同一点的回调共用精确字节缓存。TRF 接受及中心、双角、区域、膜厚与失败标志共同决定通过。归档保留 DE 预算、TRF 停止状态、多个局部起点和所有排程分母。

## 本机复现

已用 Windows Python 3.12.4、NumPy 1.26.4、SciPy 1.13.1 和单线程 BLAS 执行。下列 PowerShell 变量只指定仓库相对路径。为复跑选择新的输出子目录，保护已封存的样本结果。

```powershell
$code = 'work/02_analysis_code/visnir_layer2_gpu_colab_20261227_v1'
$data = 'work/04_results_and_datasets/visnir_layer2_gpu_colab_20261227_v1'
python -B "$code/audit_inputs.py" before --out "$data/audit_recheck"
python -B -u "$code/run_g0_equivalence.py" --backend numpy --out "$data/g0_recheck"
python -B -u "$code/run_g1_production.py" --backend numpy --sample-two --out "$data/g1_cpu_recheck"
python -B "$code/summarize_and_plot.py" --out "$data/g1_cpu_recheck" --sample-two
python -B "$code/audit_inputs.py" after --out "$data/audit_recheck"
python -B "$code/static_checks.py" --out "$data/audit_recheck"
python -B "$code/seal_manifest.py" --out "$data/g1_cpu_recheck" --sample-two
python -B "$code/verify_readonly.py" --out "$data/g1_cpu_recheck"
```

原 CPU G0 位于 `g0_pre_fix/cpu_reference_g0.json`，内含 B64 输入及能量、B17 步长、残差和雅可比、各注入、两起点与计时。CPU G1 位于 `g1_cpu_sample/`。原始抽样观察及两份拟合均成功写入，首轮评分读取 NumPy 布尔值后序列化失败。修正评分逻辑后通过 `--phase score` 读取原有拟合完成评分，保留初始错误日志、原始拟合与环境记录。该旧样本的拟合签名对应首轮求解代码。新复跑使用独立输出目录。重跑 CPU 样例只需两例，`--sample-two` 限制本机执行范围。

### 原版阶段 1 本机验收摘要

| 检查 | 4b | 5a |
| --- | ---: | ---: |
| 单位退化最大绝对差 | $2.67\times10^{-15}$ | $5.84\times10^{-15}$ |
| 真实算子两起点最坏五区误差 / nm | $5.65\times10^{-12}$ | $5.98\times10^{-12}$ |
| 真实算子两起点最坏膜厚误差 / nm | $3.96\times10^{-12}$ | $6.28\times10^{-12}$ |
| B64 能量、B17 雅可比批量与逐候选差 | 0 | 0 |
| 无噪 DE＋TRF / 秒 | 23.24＋5.99 | 131.40＋24.66 |
| 无噪 DE＋TRF 综合 | 通过 | 通过 |

两路线 ±0.04 K 同施两个热机制，膜厚偏差分别约 0.554 nm 和 0.52 nm，均复现冻结记录。10 µrad X/Y 分别覆盖 4b 六步、5a 四步及共享 32 步，均通过冻结偏差对照。4b 旧口径未标定加法注入测得 5.96144 nm，按 5 nm 门槛越限。5a 从冻结旧终点重试后，−0.625 K 和 −0.700 K 的最大膜厚偏差分别为 2.59324 和 5.58532 nm，两次 TRF 均接受，只有 −0.625 K 通过综合门槛。NaN/Inf 的全局及局部拒绝测试均通过。

轨 B 独立无噪对照将标定前调制电子显式乘 $M$ 后归一，与 GPU 后端的 NumPy 路径最大复响应差 $2.78\times10^{-16}$，最终中心、五区、膜厚误差分别为 0、$6.87\times10^{-12}$、$1.05\times10^{-13}$ nm。几何收集行和为 0.57642–0.99097，对角最小值为 0.55444。

| 本地抽样 | 中心误差 / nm | 最大双轴误差 / ° | 五区误差 / nm | 最大膜厚误差 / nm | DE＋TRF / 秒 | 综合 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 轨 A，4b 典型，000，A01 | 3249.77 | 0.001001 | 3254.13 | 15.94 | 32.66＋18.00 | 未通过 |
| 轨 B，4b 典型，000，A01 | 5353.90 | 0.001298 | 5359.56 | 15.94 | 29.87＋30.24 | 未通过 |

两例 TRF 均以状态 2 退出，中心发生条纹级次跳跃，且五区和膜厚越限。轨 A 触发旧膜厚边界诊断。抽样结果显示当前搜索预算与起点对该试样不足。生产排程保留 1,400 个独立观测配置和 2,896 个拟合记录，其中轨 A 1,000/2,000、轨 B 400/800、同一轨 B 典型观测的前 48 例双解算额外 96 个。48 对用同一有损原始观测、同一 A01、同一求解种子，仅切换拟合矩阵。G0 的 5.96 nm 复核针对旧加法注入。完整有损口径的配对统计等生产数据齐全后计算。

## Colab 传输与核对

单元 1 默认令 `BUNDLE=""`，克隆 GitHub main，读取仓库内代码、冻结清单及 CPU 基准，再输出 HEAD 与 CPU 基准 SHA-256。当前修补只在本机，main 缺资源时使用可选传输归档。先在本机生成归档，再上传到 Colab，填入 `BUNDLE` 和归档 SHA-256。

```powershell
python -B "$code/package_colab_inputs.py" "$data/visnir_layer2_colab_inputs.tar.gz"
```

运行环境锁为 Python 3.13.18、NumPy 2.4.6、SciPy 1.16.3、CuPy 14.0.1、CUDA 13.0。单元 1 先检查已有环境，安装缺失包，校验可导入性、版本和 GPU 上的 float64 测试，最后保存该次实际环境的 `environment.json`。

T4 执行单元 2，保存 GPU G0 文件、摘要 SHA-256 和日志。切换 A100 后重新执行单元 1，上传单元 2 证据，单元 3 以该证据进入两轨分片。分片按排程索引取模，统一用 0 基索引。对同一输出目录使用相同后端、源码、数据和排程，可根据原子提交的 `fits/<case_id>.json` 跳过有效结果。关闭运行后可用下列命令保存完整的断点目录，重启运行时在执行单元 3 前上传该归档。

```text
tar -czf g1_checkpoint.tar.gz -C Stack_simu work/04_results_and_datasets/visnir_layer2_gpu_colab_20261227_v1/g1_a100
```

单元 4 为完整生产排程计算 Wilson 95%、分层同试样配对 bootstrap 95%、精确 McNemar 以及预登记比较族的 Holm 校正，封存后以写操作阻拦验证清单，再导出带执行日志、环境锁和源代码的 tar.gz。Drive 是单元 4 的可选归档目的地。

## 代码与证据索引

| 内容 | 位置 |
| --- | --- |
| 冻结输入、主机兼容层、共同后端 | `inputs.py`、`compat.py`、`gpu_backend.py`、`frozen_inputs.json` |
| SciPy 批量求解和验收 | `fit.py`、`run_g0_equivalence.py` |
| 排程、真值前置承诺和六字段观测 | `design_n200.py`、`gen_truth_n200.py`、`observe_n200.py`、`run_g1_production.py` |
| 统计、四幅中文图、一次封存和只读验真 | `summarize_and_plot.py`、`seal_manifest.py`、`verify_readonly.py` |
| Colab 环境与传输 | `VisNIR_Layer2_GPU_Colab_20261227_v1.ipynb`、`colab_requirements.txt`、`package_colab_inputs.py` |
| AST、冻结输入审计与首次读文件跟踪 | `static_checks.py`、`audit_inputs.py`、`probe.py`、`prepare_input_lock.py` |
| 全代码及 CPU G1 样本文件清单 | 结果目录 `g1_cpu_sample/manifest_sha256.json` |
| 原始输入、缓存及静态验证 | 结果目录 `protected_before.json`、`protected_after.json`、`protected_check.json`、`static_checks.json` |

本机 L2 涵盖 G0 算子闭合、所列受控注入及轨 B 的名义无噪闭合。G1 抽样证明两个完整流程能运行，并暴露两次跳阶。NumPy 2.x 兼容只核对 API 和惰性回退，SciPy 1.16 只核对调用方式。CUDA 数值精度、显存调度、T4/A100 耗时、全 G1 和硬件有效性待验证。
