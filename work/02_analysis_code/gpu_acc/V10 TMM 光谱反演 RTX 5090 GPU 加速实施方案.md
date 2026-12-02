# V10 TMM 光谱反演 RTX 5090 GPU 加速实施方案

## 1. 项目目标

本项目针对现有 V10 光谱生成与六参数联合反演程序进行 NVIDIA RTX 5090 GPU 加速。

涉及的核心程序为：

- `main_v10.py`
- `tmm_joint_inversion_v10.py`

反演参数保持不变：

```text
[Air_um,
 HSQ_nm,
 PSS_nm,
 SOC_nm,
 TiO2_nm,
 reflector_angle_deg]
```

GPU 改造不得改变现有物理模型，包括：

- reported 波长轴定义；
- 0.002 nm 内部严格绝对波长网格；
- 材料色散；
- 光源谱；
- QE；
- 光子能量权重；
- Gaussian ILS；
- reflector 角度定义；
- 参数边界；
- residual scaling；
- robust loss；
- 收敛与 rank 筛选规则。

项目的核心目标不是简单实现“程序可以调用 GPU”，而是实现：

> GPU 严格前向模型与 CPU 物理结果一致，同时显著降低严格局部拟合和 Jacobian 的计算时间。

---

# 2. 当前程序性能瓶颈

现有 V10 严格前向模型每次候选参数计算需要：

1. 在约 65,000 个内部波长点计算复数 TMM；
2. 计算源谱、光学吞吐率、QE 和光子能量权重；
3. 对 sample/reference 执行 Gaussian ILS；
4. 采样到 reported pixel；
5. 构造最终拟合光谱。

当前优化器使用：

```text
scipy.optimize.least_squares
```

六参数 Jacobian 采用数值方式，因此每次 Jacobian 更新需要进行多次严格前向模型计算。

已有 smoke benchmark 为：

| 阶段 | 耗时 |
|---|---:|
| fast_no_ils 全局搜索 | 0.241 s |
| 严格局部拟合 | 168.362 s |
| 总拟合 | 168.604 s |

因此：

```text
全局搜索 ≈ 0.14 %
严格局部拟合 ≈ 99.86 %
```

GPU 开发优先级必须是：

```text
严格 TMM
  ↓
ILS
  ↓
Jacobian
  ↓
严格局部 least_squares
  ↓
批量数据集
  ↓
全局搜索
```

而不是优先 GPU 化 differential evolution。

---

# 3. RTX 5090 集群资源配置

## 3.1 推荐资源

本项目第一阶段只申请：

```text
RTX 5090 × 1
```

不申请多 GPU。

N50R5 节点每台服务器配置 8 张 NVIDIA RTX 5090 32 GB GPU。集群默认按照每张 GPU 分配 8 个 CPU 核和约 126 GB 内存，因此申请 1 张 GPU 已经能够获得足够的 CPU 和系统内存。

对于本项目：

```text
GPU     RTX 5090 32 GB × 1
CPU     默认 8 cores
RAM     默认约 126 GB
GPU RAM 32 GB
```

已经足够。

暂时没有必要申请：

```text
2 GPU
4 GPU
8 GPU
```

因为当前程序尚未实现多 GPU 分布式计算。

---

# 4. 算力券使用规划

RTX 5090 当前单卡价格：

```text
4.50 元 / GPU·h
```

剩余约：

```text
130 元
```

理论最大 GPU 时间约为：

\[
130/4.5 \approx 28.9\ {\rm h}
\]

建议不要一次性提交长任务，而是分阶段使用。

建议预算：

| 阶段 | GPU 时间 | 预计费用 |
|---|---:|---:|
| 环境验证 | 0.5–1 h | 2.25–4.5 元 |
| GPU forward 开发 | 2–4 h | 9–18 元 |
| batch Jacobian | 2–4 h | 9–18 元 |
| 完整反演验证 | 2–4 h | 9–18 元 |
| 性能调优 | 3–5 h | 13.5–22.5 元 |
| 正式数据集 | 剩余时间 | 约 50–80 元 |

目标是把开发阶段总花费控制在：

```text
30～50 元
```

至少保留约：

```text
80 元
```

用于正式数据计算。

---

# 5. 集群使用原则

N50R5 有一个非常重要的架构特点：

## 登录节点

登录节点：

```text
ln07
```

用于：

- SSH 登录；
- 编辑程序；
- 安装 Python 环境；
- 上传下载数据；
- 编译软件；
- 提交 Slurm 作业。

但不能在登录节点直接进行正式计算任务。用户手册明确要求不要在登录节点直接运行作业。

---

## GPU 计算节点

GPU 作业必须通过：

```text
Slurm
```

申请 GPU 计算节点。

推荐正式计算方式：

```bash
sbatch
```

而不是长期使用：

```bash
salloc
```

用户手册明确说明，正式计算推荐通过作业脚本提交；使用 `salloc` 时，如果 SSH 连接中断或者忘记释放资源，容易产生额外费用。

因此本项目采用：

```text
登录节点：
代码开发 + 环境安装

      ↓ sbatch

GPU 节点：
实际仿真

      ↓

结果写回文件系统
```

---

# 6. Python 与 CUDA 环境方案

## 6.1 集群 CUDA

N50R5 已部署：

```text
CUDA 12.8
CUDA 12.9
```

并提供 module 管理。

本项目第一版建议统一：

```text
CUDA 12.8
```

避免开发过程中切换 CUDA。

---

## 6.2 Python

使用集群已经安装的：

```text
Miniforge
```

不要直接修改系统 Python。

登录节点执行：

```bash
module load miniforge/25.3.0-3
```

然后创建环境：

```bash
conda create -n tmm5090 python=3.11
```

激活：

```bash
source activate tmm5090
```

集群手册本身也推荐通过 Miniforge 创建用户自己的 Python 环境。

---

# 7. GPU 软件技术路线

整个开发分成两个层次。

## 第一技术路线：CuPy

第一版优先：

```text
NumPy → CuPy
SciPy least_squares 保留
```

即：

```text
CPU：
SciPy optimizer

GPU：
TMM
source/QE
ILS
batch Jacobian
```

原因是当前代码已经基于 NumPy/SciPy。

CuPy 与 NumPy API 高度接近，可以最大程度减少物理模型改写。

推荐架构：

```text
                 CPU
         scipy least_squares
                  │
                  │ parameters
                  ▼
        ┌──────────────────┐
        │ GPU ForwardBackend│
        └──────────────────┘
                  │
          ┌───────┼─────────┐
          ▼       ▼         ▼
         TMM     ILS     sampling
          │
          └───────┬─────────┘
                  ▼
               residual
                  │
                  ▼
                 CPU
```

第一版本不要把整个优化器重写到 GPU。

---

# 8. 第二技术路线：JAX

只有 CuPy 版本通过数值验证以后，再考虑 JAX。

目的不是单纯换框架，而是实现：

```text
Automatic Differentiation
```

即：

\[
r(\mathbf p)
\rightarrow
\frac{\partial r}{\partial \mathbf p}
\]

这样 potentially 可以替代数值 Jacobian。

但是 TMM 中存在：

```text
complex sqrt
complex exp
absolute value
complex branch
Snell propagation
```

因此自动微分必须和 CPU 中心差分进行严格验证。

若 Jacobian 不一致：

```text
禁止直接使用 autodiff
```

应退回：

```text
GPU batch finite difference
```

这也是 V10 需求中已经确定的原则。

---

# 9. 最终建议的软件架构

新增：

```python
class ForwardBackend:
    def predict(self, params):
        ...

    def predict_batch(self, params_batch):
        ...

    def residual(self, params):
        ...

    def residual_and_jacobian(self, params):
        ...

    def synchronize(self):
        ...

    def memory_stats(self):
        ...
```

支持：

```text
cpu_numpy
cuda_cupy
cuda_jax
```

命令行接口建议：

```text
--compute-backend cpu_numpy
--compute-backend cuda_cupy
--compute-backend cuda_jax

--gpu-device-id 0
--gpu-batch-size 16
--gpu-dtype float64

--jacobian numeric_cpu
--jacobian numeric_gpu_batch
--jacobian autodiff
```

---

# 10. Phase 0：CPU 基准冻结

这一阶段不使用 GPU。

目的是固定一个不可变化的 CPU reference。

挑选约：

```text
clean
axis
source
material
detector
combined
```

6 类代表性 NPZ。

保存：

```text
CPU forward
CPU residual
CPU Jacobian
fit result
rank1
runtime
```

并记录：

```text
seed
CONFIG
输入文件 hash
程序 SHA256
```

之后 GPU 开发过程中：

```text
禁止修改物理模型
```

否则无法区分：

```text
GPU 数值差异
```

和：

```text
模型改变
```

---

# 11. Phase 1：GPU 严格 TMM

第一阶段只做：

```text
TMM
```

不要同时改：

```text
ILS
optimizer
Jacobian
global search
```

输入：

```python
params_batch.shape = (B, 6)
wavelength.shape = (65000,)
```

输出：

```python
R.shape = (B, 65000)
```

首先支持：

```text
float64
complex128
```

GPU 显存中常驻：

```text
wavelength
material n
material k
source spectrum
QE
throughput
ILS parameters
```

目标函数每次调用只传：

```text
6 个参数
```

不能每次重新把：

```text
65000 wavelength points
```

从 CPU 传到 GPU。

---

# 12. Phase 1 验收测试

测试：

```text
B = 1
B = 7
B = 16
B = 32
B = 64
```

记录：

```text
GPU kernel runtime
CPU→GPU transfer
GPU→CPU transfer
GPU memory
```

数值要求：

\[
RMSE(R_{CPU},R_{GPU})\le10^{-10}
\]

且：

\[
\max|R_{CPU}-R_{GPU}|\le10^{-8}
\]

NaN / Inf：

```text
0
```

这些指标来自 V10 已确定的严格验收要求。

---

# 13. Phase 2：GPU ILS

TMM 验证通过以后，再将：

```text
source
throughput
QE
photon weighting
Gaussian ILS
pixel sampling
sample/reference exposure
```

整体搬到 GPU。

最终形成：

```text
params
 ↓
GPU TMM
 ↓
GPU source weighting
 ↓
GPU Gaussian ILS
 ↓
GPU pixel sampling
 ↓
GPU spectrum
```

CPU 与 GPU 必须保持完全相同的：

```text
Gaussian sigma
truncate
boundary mode
margin
sampling convention
```

特别注意：

```text
不能因为 GPU convolution 更快
就改变 scipy gaussian_filter1d 的边缘定义
```

否则会产生新的 model mismatch。

---

# 14. Phase 3：GPU 批量 Jacobian

这是整个项目最重要的性能优化。

当前六参数数值 Jacobian，本质上需要大量相邻参数前向计算。

例如 forward difference：

```text
p
p + dp1
p + dp2
p + dp3
p + dp4
p + dp5
p + dp6
```

构造：

```python
params_batch.shape = (7, 6)
```

一次送入 GPU。

而不是：

```python
for p in params_batch:
    forward(p)
```

---

如果使用中心差分：

\[
J_i
=
\frac{r(p+\Delta p_i)-r(p-\Delta p_i)}
{2\Delta p_i}
\]

则可以一次构造：

```text
p
p1+
p1-
p2+
p2-
...
p6+
p6-
```

总共：

```text
13 candidates
```

然后：

```python
params_batch.shape = (13, 6)

spectra = forward_batch(params_batch)
```

这一点非常适合 GPU。

---

# 15. Jacobian benchmark

必须单独测试：

```text
CPU numeric Jacobian
GPU sequential Jacobian
GPU batch Jacobian
```

最核心指标不是：

\[
\frac{T_{CPU,forward}}
{T_{GPU,forward}}
\]

而是：

\[
S_J
=
\frac{T_{CPU,Jacobian}}
{T_{GPU,batch\ Jacobian}}
\]

如果：

```text
GPU B=13
```

只比：

```text
GPU B=1
```

慢少量，那么局部拟合将获得非常大的收益。

---

# 16. Phase 4：接回 scipy least_squares

第一版 GPU 优化器结构：

```text
SciPy least_squares
        │
        ▼
 GPU residual
        +
 GPU batch Jacobian
        │
        ▼
 SciPy step
```

也就是说：

```text
优化决策仍由 CPU
昂贵前向计算放 GPU
```

这样最容易保持 V10 原有：

```text
bounds
xtol
ftol
gtol
loss
f_scale
ranking
```

完全不变。

---

# 17. CPU/GPU 同步优化

这里是 RTX 5090 实际性能的关键。

错误写法：

```python
for wavelength in wavelengths:
    cpu_to_gpu()
    gpu_compute()
    gpu_to_cpu()
```

正确写法：

```text
wavelength
source
QE
materials
ILS kernel
```

一次上传 GPU。

每个优化 step 只上传：

```text
6 parameters
```

最终只返回：

```text
residual
Jacobian
```

或者：

```text
objective scalar
```

否则 PCIe 传输和同步会抵消 GPU 加速收益。

---

# 18. Phase 5：JAX 自动微分

只有 batch numeric Jacobian 已经稳定之后才实施。

对至少：

```text
20 组随机参数
```

比较：

```text
JAX autodiff Jacobian
CPU central difference
GPU batch central difference
```

每列计算：

```text
relative error
cosine similarity
```

同时比较：

```text
least squares step direction
```

如果发现：

```text
complex sqrt branch
absolute value derivative
Snell branch
```

存在差异：

```text
禁止使用 JAX Jacobian
```

继续保留：

```text
GPU batch finite difference
```

完全可以接受。

---

# 19. Phase 6：GPU 全局种群

这一阶段优先级较低。

目前：

```text
fast_no_ils
```

已经可以把全局阶段降低到约：

```text
0.24 s
```

因此 GPU 加速 global search 对整体时间意义很小。

只有严格 local 已经优化之后才做。

差分进化整代可以形成：

```python
population.shape = (N_population, 6)
```

然后：

```python
objective = forward_batch(population)
```

而不是逐候选调用 GPU。

---

# 20. Phase 7：完整反演闭环

选取相同：

```text
NPZ
seed
bounds
initial points
```

分别执行：

```text
CPU V10
GPU V10
```

比较：

| 指标 |
|---|
| convergence |
| rank1 |
| Air error |
| film MAE |
| angle error |
| exact RMSE |
| nfev |
| boundary hit |
| condition number |

GPU 不允许因为：

```text
知道 truth
隐藏 wavelength axis
noise realization
```

而获得额外信息。

---

# 21. 性能目标

第一阶段建议目标：

| 指标 | 目标 |
|---|---:|
| 单次 strict forward | ≥ 3× |
| batch forward | ≥ 5× |
| Jacobian | ≥ 5× |
| 完整 local fitting | ≥ 5× |
| 单 NPZ | ≥ 5× |

原 V10 需求中正式目标为：

```text
strict forward ≥ 5×
population ≥ 10×
single NPZ ≥ 5×
```

同时 CPU/GPU 成功率差异不得超过 1 个百分点。

RTX 5090 是消费级 GPU，其 FP64 性能有限，因此：

```text
单 forward 未必达到 5×
```

并不代表 GPU 路线失败。

真正应重点观察：

```text
batch Jacobian
multi-NPZ throughput
```

---

# 22. Slurm 正式运行方式

建议创建：

```text
run_gpu.sh
```

例如：

```bash
#!/bin/bash

#SBATCH --gpus=1
#SBATCH --job-name=tmm_v10_gpu
#SBATCH --output=slurm-%j.out
#SBATCH --error=slurm-%j.err

module load cuda/12.8
module load miniforge/25.3.0-3

source activate tmm5090

echo "========== GPU =========="
nvidia-smi

echo "========== Python =========="
which python
python --version

echo "========== START =========="
date

python tmm_gpu_benchmark.py

echo "========== END =========="
date
```

提交：

```bash
sbatch -p gpu --gpus=1 ./run_gpu.sh
```

用户手册推荐的单节点 GPU 提交方式就是：

```text
sbatch -p gpu --gpus=<GPU数量> 脚本
```

并说明默认每张 GPU 配置 8 个 CPU 核和 126 GB 内存。

---

# 23. 查看作业

使用：

```bash
parajobs
```

查看：

```text
JOBID
partition
status
node
GPU utilization
GPU memory
```

用户手册也提供了 `parajobs` 作为查看 GPU 利用率和节点状态的工具。

---

# 24. 手工 GPU 调试方式

只在短时间调试时使用：

```bash
salloc -p gpu --gpus=1
```

然后平台会分配类似：

```text
g0599
```

节点。

再执行：

```bash
ssh g0599
```

然后：

```bash
nvidia-smi
```

测试 GPU。

测试完成后一定：

```bash
exit
```

并：

```bash
scancel JOBID
```

立即释放 GPU。

否则会继续计费。

用户手册特别提醒 `salloc` 与登录连接异常可能导致资源未释放，因此正式计算应使用 `sbatch`。

---

# 25. 数据存储方案

默认 home：

```text
约 300 GB
```

建议：

```text
代码
conda 环境
小型结果
```

放 home。

较大的：

```text
NPZ
中间结果
dataset
```

放作业存储目录。

用户手册明确区分 home 与作业存储目录，并建议大规模数据放到作业存储区域。

---

# 26. 使用内存文件系统优化 IO

如果正式运行需要频繁读取很多 NPZ，可以考虑在 GPU 节点运行前：

```bash
mkdir -p /dev/shm/datasets
tar -xf datasets.tar -C /dev/shm
```

然后让程序读取：

```text
/dev/shm/datasets
```

N50R5 每节点提供内存文件系统，手册说明可用于减少数据读取时间、降低 IO 瓶颈。

但对于当前单 NPZ TMM，IO 很可能不是主要瓶颈，因此：

```text
Phase 1～3 暂时不用
```

只在全量数据阶段评估。

---

# 27. 推荐项目目录

建议：

```text
V10_GPU/

├── cpu_reference/
│   ├── forward_reference.npz
│   ├── jacobian_reference.npz
│   └── benchmark.json
│
├── backend/
│   ├── base.py
│   ├── numpy_backend.py
│   ├── cupy_backend.py
│   └── jax_backend.py
│
├── benchmark/
│   ├── benchmark_forward.py
│   ├── benchmark_batch.py
│   ├── benchmark_jacobian.py
│   └── benchmark_full_fit.py
│
├── scripts/
│   ├── run_gpu_forward.sh
│   ├── run_gpu_jacobian.sh
│   └── run_full_fit.sh
│
└── results/
```

---

# 28. 每次 GPU 运行必须记录

至少保存：

```text
GPU model
CUDA version
driver version
CuPy/JAX version
Python version

GPU batch size
dtype

forward runtime
ILS runtime
Jacobian runtime
global runtime
local runtime

peak GPU memory
GPU utilization

NPZ path
NPZ hash
program hash
seed
```

同时记录：

```text
CPU verification result
```

---

# 29. 第一轮实际执行计划

第一次 RTX 5090 申请建议只申请：

```text
1 GPU
```

运行约：

```text
30～60 min
```

只做：

### Test A

```text
nvidia-smi
```

确认 RTX5090。

### Test B

```text
CuPy import
```

确认 CUDA 可用。

### Test C

计算：

```text
10000 × 10000
```

简单数组操作确认 GPU 正常。

### Test D

把严格 TMM 的：

```text
1 candidate
```

搬到 GPU。

### Test E

比较：

```text
CPU vs GPU RMSE
```

只有：

```text
RMSE ≤ 1e-10
max error ≤ 1e-8
```

后才继续。

---

# 30. 第二轮执行计划

GPU：

```text
1 × RTX5090
```

测试：

```text
B=1
B=7
B=13
B=32
B=64
```

重点获得：

```text
T_GPU(B)
```

绘制：

\[
T(B)
\]

和：

\[
Throughput(B)=B/T(B)
\]

找到 RTX5090 最合理 batch。

---

# 31. 第三轮执行计划

实现：

```text
GPU TMM
+
GPU ILS
+
GPU batch Jacobian
```

然后接回：

```text
scipy.optimize.least_squares
```

第一次真正做：

```text
完整 V10 inversion
```

记录：

```text
CPU total runtime
GPU total runtime
```

以及：

```text
rank1 consistency
```

---

# 32. 第四轮执行计划

只有前三轮全部通过后：

```text
10 NPZ
```

批量测试。

比较两种方式：

### 方案 A

```text
1 NPZ
GPU 内部高度 batching
```

### 方案 B

```text
多个 NPZ 同时运行
```

RTX5090 32 GB 显存情况下优先：

```text
方案 A
```

因为一个优化过程内部已经存在大量可 batch 的波长和 Jacobian 候选。

---

# 33. 最终全量阶段

当：

```text
forward
ILS
Jacobian
full inversion
```

全部通过以后，再提交：

```text
401 NPZ
```

全量数据。

不要在开发阶段使用：

```text
401 files
```

这是 V10 GPU 需求中已经明确规定的原则。

---

# 34. 最终推荐路线

本项目最推荐的实现顺序最终归纳为：

```text
CPU V10 reference
        ↓
CuPy strict TMM
        ↓
CPU/GPU numerical validation
        ↓
CuPy ILS
        ↓
batch forward
        ↓
batch numerical Jacobian
        ↓
SciPy least_squares + GPU backend
        ↓
single NPZ validation
        ↓
10 NPZ benchmark
        ↓
JAX autodiff experimental branch
        ↓
full dataset
```

其中：

```text
CuPy + batch finite-difference Jacobian
```

应作为第一套正式稳定版本。

而：

```text
JAX automatic differentiation
```

作为第二阶段性能优化，不应该成为 GPU 迁移成功的前提。

---

# 35. 项目成功判据

最终必须同时满足三类指标。

## 数值正确性

```text
forward RMSE ≤ 1e-10
max error ≤ 1e-8
```

## 反演正确性

CPU 与 GPU：

```text
rank1
Air
film thickness
angle
RMSE
```

保持一致。

## 性能

目标：

```text
单 NPZ ≥ 5×
```

若单 forward 加速有限，但：

```text
batch Jacobian
```

显著加速并最终达到：

```text
full inversion ≥ 5×
```

仍视为成功。

---

# 36. 整个项目最核心的技术判断

对于 V10，RTX5090 的正确使用方式不是：

```text
让每一次 CPU forward
单独在 GPU 上执行
```

而是：

```text
把大量波长计算并行化
+
把多个候选参数批量化
+
把 Jacobian 的多个扰动同时计算
+
减少 CPU/GPU 数据交换
```

也就是从：

```text
CPU：
candidate 1
candidate 2
candidate 3
...
```

转变为：

```text
GPU：

             ┌ candidate 1
             ├ candidate 2
Batch ───────├ candidate 3
             ├ ...
             └ candidate N

      × 65000 wavelengths
```

这才是这个六参数 TMM 光谱反演问题能够真正利用 RTX5090 的地方。