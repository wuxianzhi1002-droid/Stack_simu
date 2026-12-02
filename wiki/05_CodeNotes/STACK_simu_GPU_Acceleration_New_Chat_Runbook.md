---
type: code_note
status: reviewed
created: 2026-10-10
updated: 2026-10-17
sources:
  - ../../work/02_analysis_code/gpu_acc/
  - ../../work/02_analysis_code/gpu_acc/v18_optimizer/V18_FREEZE_MANIFEST.json
  - ../../work/02_analysis_code/gpu_acc/run_v18_combined_in_spec_50.sh
  - ../../work/02_analysis_code/gpu_acc/cluster_modules.sh
  - ../../work/02_analysis_code/gpu_acc/setup_cluster_env.sh
  - ../CURRENT_SIMULATION_TASK.md
tags:
  - GPU
  - CuPy
  - Slurm
  - Paratera
  - strict-TMM
  - onboarding
---

# STACK_simu GPU 加速：新对话上手与执行指南

## 2026-10-17 当前分区选择覆盖说明

用户已指定默认同时候选 `gpu_5090`、`hp_5090`、`gpu_4090`、`hp_4090`，有空闲且账号检查通过就用，不固定公共5090等待600秒。四者全忙保留一个队列；等待时约30秒复查，运行中不转交，原作业确认CANCELLED前不提交替代，UNKNOWN不重提。两类5090各8CPU、两类4090各6CPU；物理/数值资格门槛不变。

HP可见空闲不等于账号可提交，必须核实专用账户与无提交试检。本轮HP试检未过，公共gpu_5090对照成功，不能声称HP已可跑。[证据、完整本地代码与复现](../../work/04_results_and_datasets/four_partition_policy_20261017/README.md)。安装技能与项目AGENTS/两个网页已同步；下文V18历史入口与旧分区记录不是当前默认策略，不热改冻结版本或自动取消现有作业。

## 用途

这是一份给新 Codex 对话读取的 GPU 操作说明。目标不是从头重新设计 GPU 后端，而是让新对话快速理解现有模块、保持物理模型冻结、完成小规模闭环验证，并安全提交正式 Slurm 任务。

> [!IMPORTANT] 新对话读取顺序
> 1. 先读 [[../CURRENT_SIMULATION_TASK|当前项目上下文]]，确认最新科学目标和默认配置。
> 2. 再读本页，理解 GPU 模块、集群边界和执行步骤。
> 3. 最后读取目标版本的 freeze manifest、runner 和 Slurm 脚本；不要依据历史聊天猜参数。

## 与现有 GPU skill 的关系

直接使用现有 **`paratera-gpu-simulation`** skill，不再为本项目新建第二个 GPU skill：

- skill 负责通用能力：CuPy 迁移架构、SSH/Slurm、资源检查、5090→4090 pending fallback、监控、日志、结果回收和报告门槛；
- 本页负责仓库适配：当前正式版本是 V18、模块依赖、freeze manifest、数据契约、实际 runner 和结果路径；
- [[../CURRENT_SIMULATION_TASK|当前项目上下文]] 负责科学口径：波段、噪声、角度、参数和已锁定结论。

因此新对话的正确组合是：**调用 skill + 读取两份 wiki 页面 + 检查实际代码/manifest**。只调用 skill 而不读本页，可能会落回历史 V10 验证入口；只读本页而不调用 skill，则容易漏掉集群安全和完整验收流程。

## 可直接发给新对话的开场指令

```text
请使用 $paratera-gpu-simulation skill，并先读取：
1. wiki/CURRENT_SIMULATION_TASK.md
2. wiki/05_CodeNotes/STACK_simu_GPU_Acceleration_New_Chat_Runbook.md
3. work/02_analysis_code/gpu_acc/v18_optimizer/V18_FREEZE_MANIFEST.json
4. work/02_analysis_code/gpu_acc/run_v18_combined_in_spec_50.sh

按现有 strict TMM/CuPy/Slurm 架构工作。保持正式物理模型、参数定义、边界、source/QE/ILS、loss、candidate ranking、truth isolation 和输出审计不变。先检查实际文件、数据集和远端资源，再进行 1-case smoke；只有 smoke、GPU 数值闭环和输出审计通过后才能提交 50-case 正式任务。登录节点只做文件、环境、资源检查和 sbatch，不运行数值仿真。不要使用 fast_no_ils、CPU scalar global objective、float32、混合精度或破坏性同步。所有结论必须引用实际日志和持久化结果。
```

## 当前正式基线

截至 2026-10-10，宽带五参数 strict TMM GPU 的正式复用入口仍是 V18：

| 配置 | 当前口径 |
|---|---|
| 波段 | 200–600 nm |
| reported step | 0.02 nm |
| 光源 | EQ-99X |
| 噪声 | combined_in_spec |
| realization | 正式 50；smoke 1 |
| 参数 | Air、HSQ、PSS、SOC、TiO2 |
| 角度 | 独立测量值固定；不拟合 Angle，不使用 MAP 角度先验 |
| nominal angle | 当前优先 0.1°；历史 V18 数据也包含 0.1°–0.2° 采样配置 |
| 测角不确定度 | 0.01° |
| global | strict full ILS、GPU population batch、SciPy DE 仅负责调度 |
| local | GPU strict residual + GPU center-difference Jacobian；SciPy `least_squares` 调度 |
| 精度 | CuPy float64 / complex128 |
| 已验证设备 | V18 正式基线为 RTX 4090；脚本也接受 RTX 5090，但每次仍需 closure |

V19/V20 是 wavelength nuisance 方法验证，当前已暂停，不应作为默认生产入口。

## 模块地图

### 1. 正式物理与 CPU 语义来源

| 路径 | 职责 | 修改原则 |
|---|---|---|
| `work/01_simulation_models/01_Lumerical_Workflow/main_v15.py` | StackRT 数据生成与当前 EQ-99X/200–600 nm 输入语义 | 数据生成端；除非明确要求，不改 |
| `work/02_analysis_code/tmm_joint_inversion_v12.py` | 五结构参数、固定测量角、边界与候选排序语义 | 正式 CPU 语义来源，默认冻结 |
| `work/02_analysis_code/gpu_acc/v18_optimizer/V18_FREEZE_MANIFEST.json` | V18 配置、依赖文件哈希、GPU 合同 | 每次先读；用于发现源文件漂移 |

### 2. 可复用 GPU 基础层

| 路径 | 职责 |
|---|---|
| `work/02_analysis_code/gpu_acc/v10_gpu/backend/` | NumPy/CuPy strict TMM 后端、延迟 CuPy 导入和设备接口 |
| `work/02_analysis_code/gpu_acc/v10_gpu/spectrometer/` | strict spectrometer response、source/QE/ILS GPU 路径 |
| `work/02_analysis_code/gpu_acc/v10_gpu/jacobian/` | batched center-difference Jacobian 合同 |
| `work/02_analysis_code/gpu_acc/v10_gpu/cluster_machine_info.py` | 记录 GPU、CUDA、CuPy、Python、Slurm 和主机信息 |
| `work/02_analysis_code/gpu_acc/v12_optimizer/fixed_angle_gpu.py` | 固定测量角的 GPU global/local 优化入口 |
| `work/02_analysis_code/gpu_acc/v16_optimizer/eq99x_spectrometer.py` | EQ-99X strict CPU/CuPy spectrometer backend |
| `work/02_analysis_code/gpu_acc/v16_optimizer/band_runner.py` | V15 数据读取、审计、JSONL 和通用辅助函数 |
| `work/02_analysis_code/gpu_acc/v16_optimizer/information.py` | Jacobian/whitened information 指标 |

### 3. V18 当前入口

| 路径 | 职责 |
|---|---|
| `work/02_analysis_code/gpu_acc/v18_optimizer/generate_v18_stackrt_inputs.py` | 本地调用 StackRT 生成 V18 输入；支持 `--combined-only` 和指定真实角 |
| `work/02_analysis_code/gpu_acc/v18_optimizer/build_in_spec_detector_calibration.py` | 构建 detector_in_spec 多帧标定数据 |
| `work/02_analysis_code/gpu_acc/v18_optimizer/noise_covariance.py` | 从标定数据估计对角噪声尺度 |
| `work/02_analysis_code/gpu_acc/v18_optimizer/combined_in_spec_runner.py` | 正式 GPU 反演、审计、统计和结果写出 |
| `work/02_analysis_code/gpu_acc/run_v18_combined_in_spec_50.sh` | Slurm 计算节点入口；验证数据、环境、GPU 型号和输出目录 |

`combined_in_spec_runner.py` 的关键参数：

```text
--input-dir
--noise-calibration-dir
--output-dir
--machine
--count {1,50}
--require-production-count
--global-maxiter 40
--max-nfev 600
--angle-source {measured,oracle_true}
```

正式任务默认 `angle-source=measured`。`oracle_true` 只允许作为诊断对照，不能混入普通拟合。

### 4. 集群环境与操作脚本

| 路径 | 职责 |
|---|---|
| `work/02_analysis_code/gpu_acc/requirements-cuda12x.txt` | Python 3.11、NumPy/SciPy/Pandas/Matplotlib、CuPy CUDA 12 依赖 |
| `work/02_analysis_code/gpu_acc/cluster_modules.sh` | 初始化 Environment Modules、CUDA 12.8 和 Miniforge |
| `work/02_analysis_code/gpu_acc/setup_cluster_env.sh` | 创建/检查 `tmm5090`；只做环境和 import 检查，不做数值计算 |
| `work/02_analysis_code/gpu_acc/cluster_status.sh` | 历史通用状态检查入口 |
| `work/02_analysis_code/gpu_acc/cluster_runs/<JOBID>/` | 历史阶段任务的机器信息、日志和验收结果 |

当前已知集群默认值必须在提交前现场核对：

- SSH alias：`Paratera-scxl838`
- SSH config：`C:\Users\wuxianzhi\paratera_config`
- 首选 partition：`gpu_5090`
- 备选 partition：`gpu_4090`
- CUDA：`12.8`
- Conda env：`tmm5090`
- Python：`3.11`
- 远端 GPU 代码根目录通常为：`/vast/scxl838/phase5_workspace_20260828/02_analysis_code/gpu_acc`

这些是历史已知默认值，不是永久常量。先执行 `sinfo`、`module avail`、`pwd` 和文件存在性检查。

## GPU 架构合同

“全 GPU 反演”在本项目中的准确含义：

1. SciPy 仍在 CPU 上负责 differential evolution / least-squares 的流程控制。
2. strict TMM、source/QE/throughput/photon response、ILS、残差、robust loss reduction、局部有限差分批次在 CuPy 上计算。
3. global DE 必须以 population batch 方式调用 GPU，使用 strict full ILS、`vectorized=True`、`updating="deferred"`。
4. local 使用 GPU strict residual；对 \(N\) 个参数，一次构建 \(1+2N\) 的中心差分 batch。五结构参数对应 B=11。
5. wavelength、材料、source、QE、ILS 等不可变数组只上传一次，并在 global/local 与多个兼容 case 之间复用 resident backend。
6. GPU 只返回必要的标量 objective、residual 或 Jacobian；不要在每次 callback 反复上传常量。
7. 不得擅自改成 `fast_no_ils`、CPU scalar global、float32、mixed precision、JAX、PyTorch 或多 GPU。

## 执行流程

### Gate 0：明确任务与冻结边界

先回答并记录：

- 使用哪个版本、数据集、噪声等级、realization 数量？
- 是否仍是 200–600 nm、combined_in_spec、fixed measured angle？
- 哪些文件允许改，哪些正式物理源必须冻结？
- 运行是 smoke、诊断还是正式生产？
- 预期输出目录是否全新且不会覆盖历史结果？

先运行只读检查：

```powershell
git status --short
Get-FileHash work/02_analysis_code/gpu_acc/v18_optimizer/V18_FREEZE_MANIFEST.json -Algorithm SHA256
python -m py_compile work/02_analysis_code/gpu_acc/v18_optimizer/combined_in_spec_runner.py
python -m py_compile work/02_analysis_code/gpu_acc/v18_optimizer/generate_v18_stackrt_inputs.py
```

本地无 NVIDIA/CuPy 时，`py_compile` 和 import 成功不等于 GPU 已验证。

### Gate 1：本地生成和审计数据

数据集在本地用 StackRT 生成，再上传远端。不要在远端重新实现生成物理。

模板命令：

```powershell
Set-Location work/02_analysis_code/gpu_acc
python -m v18_optimizer.generate_v18_stackrt_inputs `
  --output-root "<新的本地输出目录>" `
  --combined-only `
  --true-angle-deg 0.1
```

生成脚本会按自身文件位置定位 `work/01_simulation_models/01_Lumerical_Workflow/main_v15.py`；不要通过复制脚本或修改物理算法来迁就导入路径。

上传前至少核对：

- 文件数为 1（smoke）或 50（production）；
- `noise_case=combined_in_spec`、`noise_level=in_spec`；
- 波长轴 200–600 nm、20,001 点、0.02 nm；
- realization index 和 seed 连续且唯一；
- angle sigma 为 0.01°；
- StackRT/API backend、generator version、EQ-99X 配置正确；
- 生成 manifest 和 SHA-256 保存完整。

### Gate 2：只上传显式 allowlist

只同步本次需要的代码、NPZ、标定文件和 manifest。禁止使用带 `--delete` 的镜像同步，禁止恢复已删除的历史批次。

本地 PowerShell 连接示例：

```powershell
ssh -F "C:\Users\wuxianzhi\paratera_config" Paratera-scxl838
```

上传时应显式列出目标目录。不要上传整个 `work/04_results_and_datasets/`，也不要覆盖远端已有结果目录。

### Gate 3：登录节点检查

登录节点允许：文件检查、环境创建、依赖安装、import、`sinfo`、`squeue`、`sacct`、`sbatch`、`scancel` 和结果收集。

登录节点禁止：strict forward、benchmark、reference replay、optimizer、CPU/GPU closure 或任何正式仿真。

```bash
cd /vast/scxl838/phase5_workspace_20260828/02_analysis_code/gpu_acc
pwd
sinfo
squeue -u "$USER"
module avail 2>&1 | head -100
bash setup_cluster_env.sh
```

若 `sinfo` 不存在或 `sbatch` 报 I/O/quota 错误，先检查当前登录节点、个人 quota、inode 和 Slurm 状态；不要反复盲提。

### Gate 4：提交 1-case smoke

先设置远端路径；下面只是模板，必须替换为本次实际目录：

```bash
cd /vast/scxl838/phase5_workspace_20260828/02_analysis_code/gpu_acc
export TMM_V18_PROJECT_DIR="$PWD"
export TMM_V18_DATASET="/vast/scxl838/<本次数据目录>/combined_in_spec"
export TMM_V18_CALIBRATION="/vast/scxl838/<本次标定目录>"
export TMM_V18_RUN_ROOT="/ssd/$USER/v18_in_spec_runs"
export TMM_V18_CASE_COUNT=1

JOBID=$(sbatch --parsable \
  -p gpu_5090 --gpus=1 --cpus-per-task=8 \
  --export=ALL \
  run_v18_combined_in_spec_50.sh)
echo "$JOBID"
```

不要使用 `--export=NONE`，否则脚本需要的 `TMM_V18_*` 变量可能不可见。

监控：

```bash
squeue -j "$JOBID"
sacct -j "$JOBID" --format=JobID,State,Elapsed,ExitCode,Partition,AllocTRES
```

任务运行后查看：

```bash
RUN_DIR="/ssd/$USER/v18_in_spec_runs/$JOBID"
tail -n 100 "$RUN_DIR/stdout.log"
tail -n 100 "$RUN_DIR/stderr.log"
cat "$RUN_DIR/exit_code.txt"
cat "$RUN_DIR/machine_info.json"
```

smoke 必须确认：

- Slurm exit code 为 0；
- 只看见 1 张 GPU，型号与 partition 一致；
- CuPy/CUDA 初始化成功，无 NaN/Inf；
- global 和 local 均实际使用 GPU strict 路径；
- final strict closure 通过；
- JSON/CSV/MD 输出完整且能重新读取；
- 输入数据、freeze manifest 和代码哈希已记录。

### Gate 5：资源回退

首选 5090。如果任务仅保持 `PENDING`，先看 `squeue` 的 reason。历史策略是在约 600 秒后取消仍未运行的 5090 job，再以相同输入改投 4090；不得同时运行两个相同正式任务。

```bash
scancel "<仍处于PENDING的明确JOBID>"
export TMM_V18_CASE_COUNT=1
sbatch --parsable -p gpu_4090 --gpus=1 --cpus-per-task=6 \
  --export=ALL run_v18_combined_in_spec_50.sh
```

不得切换已经 RUNNING 的任务。换卡后仍需重新检查 GPU 型号和 closure。

### Gate 6：提交 50-case 正式任务

只有 smoke 全部通过后：

```bash
export TMM_V18_CASE_COUNT=50
JOBID=$(sbatch --parsable \
  -p gpu_5090 --gpus=1 --cpus-per-task=8 \
  --export=ALL \
  run_v18_combined_in_spec_50.sh)
echo "$JOBID"
```

正式 runner 会加入 `--require-production-count`。不要为了让任务通过而降低 count、迭代数、精度、ILS 或 closure 门槛。

### Gate 7：结果回收与本地审计

结果首先写入 `/ssd/$USER/.../$JOBID`，通常是临时高速盘，任务完成后应尽快回收到本地新的结果目录。只复制，不做远端 destructive mirror。

必须保存：

- 原始 Slurm stdout/stderr；
- `stdout.log`、`stderr.log`、`exit_code.txt`；
- `machine_info.json`、`nvidia-smi.txt`；
- dataset/calibration SHA-256；
- 主结果 JSON、逐 case CSV/JSONL、分析 Markdown；
- job ID、partition、GPU 型号、提交命令和实际环境；
- freeze manifest 与本次实际源文件哈希。

回收后核对本地文件可读、case 数量、哈希和结果统计，再讨论是否删除远端输入。删除必须由用户明确授权，并且只能逐个明确文件处理。

## 结果报告最低要求

新对话最终报告至少包括：

- smoke/production 状态；原 job ID 和 fallback job ID（若有）；
- partition 与实际 GPU；
- requested、processed、completed、optimizer success、nonconverged、failed 数量；
- wall-clock、每 case 平均时间和 throughput；
- global GPU、local GPU、端到端时间分别报告；
- DE population、generation、vectorized/deferred、batch/chunk、fresh population；
- resident backend 初始化次数和数组是否复用；
- peak GPU memory（如有）；
- final strict closure 通过数；
- 输出目录和机器可读/人可读文件；
- 失败或不收敛 case 及原因；
- 正式源代码未变或哈希证据。

注意：optimizer formal nonconvergence 不自动等于 GPU 数值错误；GPU closure 通过也不自动证明整个 CPU/GPU 优化轨迹完全相同。

## 常见错误

| 症状 | 优先检查 |
|---|---|
| `sinfo: command not found` | 是否登录正确集群节点，Slurm 命令是否在 PATH；不要直接假设无 GPU |
| `sbatch ... I/O error writing script/environment` | quota、inode、Slurm spool、环境变量体积、当前节点；不要连续重复提交 |
| job 很快失败 | `stderr.log`、`exit_code.txt`、`SLURM_SUBMIT_DIR`、项目/数据/标定路径 |
| 找不到 conda/CUDA | `cluster_modules.sh`、`module avail`、Miniforge/CUDA 实际版本 |
| GPU 型号检查失败 | partition 与申请 GPU 是否匹配；不要删掉型号 gate |
| CuPy import 成功但运行失败 | compute node 上检查 driver/runtime/CUDA 和实际 kernel；登录节点 import 不代表计算可用 |
| 结果收集脚本行为不同 | 收集阶段也激活 `tmm5090`，使用与计算任务相同的 Python 依赖 |
| global 很慢 | 确认不是 CPU scalar objective，确认 population batch、strict full ILS、resident arrays |
| 局部拟合很慢 | 确认 residual/Jacobian 共用 B=11 GPU center-difference batch 和 exact-key cache |
| 光谱 RMSE 下降但结构误差变差 | 单独检查 Air/film 误差和过拟合；不能只按 spectral objective 宣称改善 |

## 禁止事项

- 不在登录节点运行数值仿真或 benchmark。
- 不把 `fast_no_ils` 当生产 global objective。
- 不把 GPU 改写成新的物理模型。
- 不修改材料、source、QE、ILS、bounds、loss 或 candidate ranking 来“修复”运行。
- 不使用 float32/mixed precision。
- 不把 oracle truth 用于普通初始化、搜索或 ranking。
- 不上传整个历史结果库，不使用 `rsync --delete`。
- 不覆盖既有结果目录，不批量删除远端或本地数据。
- 不以命令返回成功代替结果 JSON、closure、哈希和日志验证。

## 当前状态边界

- V18 是当前正式五参数 fixed-angle GPU 基线。
- V19 profile wavelength nuisance 和 V20 synthetic residual pool 仅是已暂停的方法验证。
- 该指南描述 strict TMM/CuPy/Slurm 路径，不代表 2026-10 月新增的空间传播/多 ROI CPU 试验已经迁移到 GPU。
- 若新任务属于新的 forward model，必须先做 CPU freeze、语义分类、代表性 forward/Jacobian closure 和 1-case smoke，再谈生产迁移。
