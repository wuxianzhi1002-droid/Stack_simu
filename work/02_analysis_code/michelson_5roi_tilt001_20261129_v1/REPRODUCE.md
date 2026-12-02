# 0.01° 样品楔角五路全谱复现

## 已冻结的算例

以 2026-11-25 阶段二的可验证输入为基线。用户确认样品合楔角 0.01°，方向沿用上一轮，代码只把 `beta_x_deg` 从 0.0008 改为 0.008、`beta_y_deg` 从 0.0006 改为 0.006。固定入射几何和逐源载波沿用 93 个冻结入射场，腔长 100 µm，HSQ/PSS/SOC/TiO₂ 膜厚 30/10/40/40 nm，五芯几何和探测归一沿用。93 个波长包含 8 个独立留出点与源权重两端保护节点，每点 25 个 GH5 源位置、2 个偏振和 13 条相干样品回反路径。五路输出报告带 200–600 nm，名义源/QE 的 guard 支持为 199.854027–600.146027 nm。OPD −8 到 +8 mm、80 nm 步长，保存 200001 点，取前 200000 点 FFT。样品系统不重做历史 OAP 场和 GH5 收敛；已保存的原上游限制保留。此任务范围为正向仿真。

旧样品 Gram、模式检查点和恢复谱没有进入上传清单。固定光学几何、入射场、源/QE 权重与冻结材料方程按原哈希复用，Jones 在新运行目录生成。旧 PEC 结果留作独立对照，运行内仍由相同入射模式产生参考。新样品计算独立输出。

## 本地准备与上传

在仓库根下用 Python 3.12 运行。以下第一个命令仅在尚未生成 `preflight_01` 的副本运行，目录存在时拒绝覆盖。最后一个命令等新实例可连接后按需执行；它只创建用户指定的 tar，不包含历史输出或虚拟环境。

```powershell
$p = 'work/02_analysis_code/michelson_5roi_tilt001_20261129_v1'
python -B "$p/prepare_run_v1.py" prepare
python -B "$p/prepare_run_v1.py" verify
python -B "$p/prepare_run_v1.py" archive --archive 'D:/<new-transfer-path>/michelson_tilt001_payload.tar'
```

准备结果路径为 `work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/preflight_01/`。其中 `manifest.json` 逐文件记录本地来源、远端相对路径、字节数和 SHA-256，`payload.sha256` 用于目标机核验。230 项约 1.53 GB，其中 93 份原始入射场都仍留在源目录；当前只保存清单和小型覆盖文件。仅配置与部署路径在隔离包内覆盖，老仓库路径不受影响。新 worker 额外记录同一 P0 网格、同一 Jones 角谱截断前的样品/PEC 场落在 q>0.006 的能量比例，样品计算方程保持既有实现。

用户确认新 GPU 可用后，按所给 SSH 别名/主机名、端口和用户通过严格主机密钥校验，核实设备型号/UUID、驱动、显存、已有作业、持久盘挂载及剩余空间。选择满足该驱动的 Python 3.10+、NumPy、SciPy、CuPy 与 cuFINUFFT 环境。上一轮环境仅作参考（Python 3.10、CuPy 13.6、cuFINUFFT 2.5.1）；新实例版本以实际验收为准。用尽量少的传输复用哈希一致的固定输入；上传 tar 时只解包至新的持久盘运行根。运行前在该目录执行 `sha256sum --quiet -c payload.sha256`。维护主机与运行台账时不写入密码或令牌。

## 新主机上的先导与生产

在单 GPU、空闲、已核验的运行目录里，给 `FTS_GPU_PYTHON` 指向那个实例的绝对虚拟环境解释器。源和物理计算无随机种子，ZoomFFT/cuFINUFFT 的合成检查用 seed 20261125。下面两步分别用 tmux 执行，各使用独立日志。先导完成并审核后，在同一运行根启动正式任务。运行根从脚本路径取得，旧主机路径和虚拟环境未写入运行脚本。

```bash
export FTS_GPU_PYTHON=/path/on/confirmed-host/venv/bin/python
bash run_payload_v1.sh pilot
bash run_payload_v1.sh production
```

先导先运行 CPU/GPU ZoomFFT 和独立直接 NUFFT 检查，再用 199、400、600 nm 的 GH5 节点 0_0、2_2、4_4 检查 9 模式、18 偏振。哈希、原 5/9/17/33 扫描误差门与角谱能量记在 `output/pilot_polarizations.json`。更大楔角会改变样品出射角谱和五芯通量；角谱比例只表示当前采样格中实际观察到的截断，审核同时看空间边界 E²、调制度和通量。如发现明显截断敏感性，用同一新楔角做扩展角谱与 P0 支持的代表模式对照，并保留原光路结果。当前准备包不宣称原 q≤0.006、13 mm 数值瞳或固定五芯在新样品下已通过资格。

正式控制器完成其余节点，复用这次新算例的先导模式；日志和检查点分别在 `logs/`、`output/gpu_fullband_01/`。CPU 汇总后由既有后处理控制器在真实新节点完成小带 CPU/GPU 闭合、硬切/保护带恢复、留出检验及 SVG/质量报告，见 `output/postproduction_dependency_01/`。再生成原始谱、4×/8× 保护带对照和 Filon 端点修正版，分别在 `output/raw_spectrum_fullband_01/`、`output/postproduction_dependency_01/grid_guard_4x8x_01/`、`output/guard_filon_correction_01/`。回收后对比旧样品五路谱、干涉调制度和通量，保留异常及失败项；质量门通过情况根据实际计算填写。旧版 201.113 nm 留出失败只是上一算例量测，不能当作本次结论。

生产恢复时先核对会话、控制器日志和退出收据。未完成波长可利用已保存模式检查点；失败、非零退出或半写产物先保留和核验，再在新日志或输出路径续行，避免同时再启一个实例。历史前向算例同一规模在 RTX 4090 主计算约 2 小时 50 分钟；新倾角引起的秩和慢 OPD 点数变化、设备和传输均会影响用时，正式 ETA 等先导后再估计。

## 当前验证状态

本地已生成隔离配置及上传清单，93 入射场和固定输入通过 SHA-256 核验，改动只涉及两项楔角及准备包部署/诊断。Python 与 Bash 语法和路径映射均进行本地检查。没有生成大型传输 tar，也没有连接、同步、提交或运行新 GPU。当前仅为准备工具本地 L1，尚无新倾角的数值或科学结果。实际 GPU 环境、设备、会话、日志、归档哈希在启动后另记。


## 2026-11-29 实际新实例部署

- Linux 主机 jerry-gpu，用户配置的 GPU-cloud4090 别名通过 SSH 严格主机密钥验证。GPU UUID GPU-f3ebf86e-7a2a-35a4-52a2-f0539bd3f00f，RTX 4090，驱动 550.142。数据盘 UUID ee60c01f-1b47-4dad-9b98-a05051dd40db，实际运行根 /mnt/gpu-data/stack_simu/michelson_5roi_tilt001_20261129_v1。
- 部署命令从仓库根目录运行 deploy_payload_v1.py payload --ssh-config C:/Users/wuxianzhi/paratera_config --alias GPU-cloud4090 --target /mnt/gpu-data/stack_simu/michelson_5roi_tilt001_20261129_v1 --disk-uuid ee60c01f-1b47-4dad-9b98-a05051dd40db。230 文件共 1,532,451,794 字节，目标逐件校验通过；本地不保留大 tar。
- 初次在线安装用 deploy_payload_v1.py environment 和 bootstrap_cuda124_v1.sh，因云主机 PyPI 链路与依赖解析失败退出 1。保留 env_tilt001_cu124_v1/install.log；本地首次 pip download 中途超时。继续用 fetch_wheels_v2.py 的断点 HTTP Range，fastrlock 的两个兼容 Linux 包由 fetch_wheels_v3.py fastrlock 固定为 manylinux_2_28，未重复已验证 wheel。
- 读取 requirements_cuda124_v1.txt 固定版本，目标 CPython 3.10 x86_64。14 个官方 wheel 总共 1,242,373,529 字节；wheels.sha256 清单在 work/06_environment/tilt001_cuda124_20261129_v1/。实际离线部署为 deploy_wheels_v2.py --ssh-config C:/Users/wuxianzhi/paratera_config --alias GPU-cloud4090 --base /mnt/gpu-data/stack_simu --disk-uuid ee60c01f-1b47-4dad-9b98-a05051dd40db。它将经过官方元数据 SHA-256 校验的轮子传往 wheels_tilt001_cu124_v2，执行 bootstrap_offline_v2.sh，把环境装到 env_tilt001_cu124_v2/venv，保留 freeze.txt 和 install.log。官方备用文档 [cuFINUFFT 2.5.1](https://pypi.org/project/cufinufft/2.5.1/) · [CuPy 13.6.0](https://pypi.org/project/cupy-cuda12x/13.6.0/) · [NVIDIA CUDA 12.4.1 组件版本](https://docs.nvidia.com/cuda/archive/12.4.1/cuda-toolkit-release-notes/index.html)。
- 远端启动入口 submit_gpu_v1.sh 通过 SSH 的 bash -s 发送，参数依次是运行根、上述绝对 venv Python、盘 UUID、pilot 或 production。已准备的 tmux 会话名为 m5roi_tilt001_pilot_v1 和 m5roi_tilt001_prod_v1，运行级日志 logs/payload_<phase>.log 与退出收据 logs/payload_<phase>.exit；只有生产正常退出并有 Filon 主结果时 collect_payload_v1.py 才将整个新运行的 output 和 logs 做 SHA-256 回收。

2026-11-29 先导/正式运行。离线环境 v2 安装退出 0、pip check 通过；freeze.txt 和 install.log 已保存在本地 work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/deployment_01/。22:01:53 启动 m5roi_tilt001_pilot_v1，18 偏振通过。audit_modulation_v1.py 用已核哈希的先导 pol NPZ，根据 2|C|/(I_A+I_B) 计算各芯/慢 OPD 点调制度，远端输出 output/pilot_modulation.json，并回收本地。22:03:49 启动 m5roi_tilt001_prod_v1，正式控制器持续运行。恢复时只读查上述会话、账本以及 logs/payload_production.exit；不得依据旧任务的相近文件名再提交。


## 2026-11-30 生产完成、回收和图

m5roi_tilt001_prod_v1 主控制器实测 10214.208 s，93/93、2325/2325、4650 个偏振检查点，退出 0。后处理完成，运行根 logs/payload_production.exit 于 01:03:20（UTC+8）写 0。主结果 output/guard_filon_correction_01/data.npz，SHA-256 4e3b8ec3f0e27b5f2abe2bb034063cc9b6ee563a2f99a2c173f4c7343fcd8660。最终质量和停留限制见 wiki/04_Experiments/Michelson_FTS_Tilt001_Fullband_20261130.md。

回收 v1 未写本地输出便退出，原因是 Bash 在 cd 前展开相对锁路径；v2 使用运行根下的绝对锁路径，不重跑 GPU 计算。实际从仓库根运行：
 
    python -B work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/collect_payload_v2.py --ssh-config C:/Users/wuxianzhi/paratera_config --alias GPU-cloud4090 --remote-root /mnt/gpu-data/stack_simu/michelson_5roi_tilt001_20261129_v1 --disk-uuid ee60c01f-1b47-4dad-9b98-a05051dd40db --output work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/collected_01
    python -B work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/compare_tilt_runs_v2.py --collection work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/collected_01 --output work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/comparison_02

v2 回收核 14,477 个远端和本地文件；重复执行应选择新本地目录。比较代码用 NumPy 1.26.4、Matplotlib 3.8.4，未使用随机数。比较 v1 与 v2 均已运行，v2 增加 −0.2 mm 腔往返延迟附近的干涉图和最大逐点变化，正式图取 v2。输出全为已有数据的读回，不改变样品仿真或掩膜。远端设备与数据保留。


## 2026-11-30 五路光谱的单参数中心腔长解算

本机 Windows CPython 3.12.4、NumPy 1.26.4、SciPy 1.13.1、Matplotlib 3.8.4。无随机数。两线程 BLAS/OMP，拟合耗时 250.97 秒。命令从仓库根执行：

    $env:OPENBLAS_NUM_THREADS='2'
    $env:OMP_NUM_THREADS='2'
    python -B -u "work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/fit_gap_v1.py" --output "work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/gap_inverse_01"
    python -B "work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/plot_gap_fit_v1.py" "work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/gap_inverse_01"

模型读取收集到的主 Filon NPZ 的 4×/8× 恢复比和 PEC 参考、85 个独立 PEC 交叉项节点、上游名义 instrument.npz、已知几何和材料函数。输入报告、设置文件和节点哈希写入 fit.json。只固定样品楔角和四膜厚，100 µm 生成值不进入目标、初值或边界。区间 95–105 µm 采用已有名义搜索范围，全带与 220–598 nm 分别求解。机器结果 SHA-256 c514fdc788bdc7727a17a723d703015e6622316023c35b99c19e7d82bb96a75c。重复执行选新的输出目录。已执行两个入口并静态检查。导数差分相对差 5.47e−9，PEC 数值闭合及 4×/8× 再拟合通过。完整空间传播在反演中用 TMM 圆形平均乘 PEC 做近似。



## 2026-11-30 五路七参数盲反演

CPython 3.12.4、NumPy 1.26.4、SciPy 1.13.1、Matplotlib 3.8.4，本机两线程 BLAS/OMP，无随机数。沿用已回收的 8× Filon 观测，4× 作同参数复算，输入谱、几何、仪器权重及参考节点的 SHA-256 见 fit.json。85 个 PEC 节点仅使用独立参考交叉项。生成配置只在 finish_seven_v1.py 第二步评分时读取。实际命令从仓库根执行：

    $env:OPENBLAS_NUM_THREADS='2'
    $env:OMP_NUM_THREADS='2'
    python -B -u "work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/fit_seven_v1.py" --output "work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_01"
    python -B "work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/finish_seven_v1.py" "work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_01"

重复执行使用新的输出目录，保留旧结果。实测拟合 230.47 秒。完成原生点频拟合、4×/8× 可比响应、有限 OPD 裁剪对照、封存后评分和图形核对。最终点频 Jacobian 的小校正步被有限扫描目标拒绝并记录，报告范围为局部工程解。结果和适用范围见 wiki/04_Experiments/Michelson_FTS_Tilt001_Joint_Inversion_20261130.md。

