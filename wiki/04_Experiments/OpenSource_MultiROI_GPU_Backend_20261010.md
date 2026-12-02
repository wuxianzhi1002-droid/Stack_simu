---
type: experiment
status: draft
created: 2026-10-10
updated: 2026-10-11
tags: [GPU, CuPy, cuFINUFFT, multi-ROI, validation]
sources:
  - ../../work/02_analysis_code/multi_roi_gpu_20261010/
  - ../../work/04_results_and_datasets/multi_roi_gpu_build_20261010/cpu_adapter_selftest_04.json
---

# 五 ROI 二维相干腔 GPU 后端

## 当前结论

2026-10-11，RTX5090 单GPU资格任务 **1686832 已完成，前向及反演回调门槛均通过**。完整200–600 nm五ROI光谱与CPU参考最大差4.8661×10⁻¹³，GPU整谱生成162.795秒。预热后的三个非零倾斜节点相对于同计算节点CPU约快19.7–22.4倍；这是节点级配对加速，不是完整反演加速比。

1686466因CuPy的deg2rad不能直接接受角度tuple失败；在独立适配层将ufunc序列输入显式转为设备数组。修复后本地回归`cpu_adapter_selftest_05.json`通过。1686812首节点长时间无输出，保留日志后主动取消以加入阶段计时和120秒定时调用栈；取消不被记为数值门槛失败。替代任务1686832完成实际CUDA验证，原CPU源哈希未变。

连续 200–600 nm CPU 反演已完成，GPU 工作不改 CPU 原代码、不复用其输出目录。新代码只读 CPU 来源和已完成参考数据。

## 保留的物理与反演口径

- RF 下表面为 z=0；wafer 为 z=L0+x tanβx+y tanβy。L0 使用 μm，薄膜使用 nm，内核长度使用 m，输入角度使用 degree。
- 时间约定 exp(-iωt)，场为全局切向 Ex/Ey；往返载波、反射 s/p 基、端口相位和 NUFFT 轴顺序保留。
- 200–600 nm 输出 0.02 nm（每 ROI 20001 点）；内部约 0.002 nm，空间节点 0.625 nm，643 节点。节点谱分离材料因素，保留严格快速腔相位，不直接粗采样腔条纹。
- N512、W1.6 mm、照明直径 1 mm；pupil NA=0.0125、128×512；五 ROI 直径 200 μm，对向基线 500 μm，ROI24×96；12 次返回。
- 五 ROI 共享场，每通道按自身入射法向能流归一化。接收保留 E 与磁场等价量 U 的双线性形式及路径交叉项，不能替换为 |E|²。
- 材料、source/QE、Gaussian ILS、曝光比例和参考通道使用当前名义模型，不增加实验认证声明。
- 默认沿用 501 点粗搜索、八个极小值加六个固定起点、有界 least_squares 和空间残差缺陷修正。GPU 化不同时改成 DE 或完整空间 Jacobian。

## 代码组成

| 文件 | 功能 |
|---|---|
| `source_bridge.py` | 校验冻结 CPU 文件哈希；只编译指定函数/类定义，通过显式 NumPy/CuPy 适配器执行，不执行 CPU 原运行入口 |
| `backend.py` | GPU TMM/复场往返、类型1 NUFFT、连续 pupil/ROI 类型3 NUFFT、Gram、GPU not-a-knot 三次插值、密集载波重建、严格仪器响应 |
| `inverse.py` | 原反演策略的 GPU 计算接口；SciPy 调度保留 CPU；全局代理候选四个一批 |
| `run_gpu.py` | 环境检查、光谱生成、已知膜层反演；强制资格门槛、独立输出与精确参数检查点 |
| `validate_gpu.py` | 有限和 NUFFT 检查、CPU/GPU 节点及整谱闭合、代理批量/导数/排序和局部优化回调对照 |
| `deploy_bundle.py` | 显式依赖白名单打包、逐文件 SHA256，不同步整个 work 或环境 |
| `remote_qualify.sbatch` | Paratera 单 GPU 计算节点资格验证模板，保留 stdout/stderr，不在登录节点做仿真 |

实现不是不受控的字符串替换。桥接器只加载已列出的 AST 定义，旧文件任何哈希变化都会阻止运行。CuPy 的嵌套 device-array 构造及 masked divide 通过显式适配，GPU 去掉 CPU 专用 nthreads。未知兼容性必须由 GPU 对照发现，不能用 NumPy 通过冒充 CUDA 通过。

## 本地已实际验证

来源：`cpu_adapter_selftest_04.json`，诊断 N256、pupil16×64、ROI12×48，400–402 nm 小谱段。它是适配器语义检查，不是正式设置的网格收敛认证。

| 检查 | 结果 |
|---|---:|
| 两套几何（零倾斜与 βx=0.0011°、βy=-0.0007°），各三个波长 400.5/500.3/599.13 nm，原模型与适配器 Gram 最大差 | 0 |
| 自建 not-a-knot 三次插值与 SciPy 对比最大差 | 1.80×10⁻¹³ |
| 严格仪器响应最大差 | 0 |
| 五 ROI 小波段完整输出最大差 | 2.22×10⁻¹⁶ |
| 代理标量与批量接口最大差 | 0 |
| 类型3负号／正号 NUFFT 对显式有限和相对误差 | 5.82×10⁻¹²／4.36×10⁻¹² |
| 类型1轴顺序与中心模态对显式有限和相对误差 | 5.31×10⁻¹³ |

诊断初次选了不在已声明选择中的 N128，被拒绝后改为允许的 N256；另修正 JSON 的 NumPy bool 序列化问题。失败文件保留，不改物理来源。

本地既有环境缺少 CuPy，Windows 检查仅见 Intel UHD630，不能据此测 GPU 加速比。不安装依赖到正在运行 CPU 的环境。

## 远程验证与门槛

远程工作区：`/vast/scxl838/multi_roi_gpu_20261010_v01`。登录节点临时盘只剩约40 MB，持久 vast 配额1 GiB，SSD配额已满；直接安装依赖曾因临时盘满失败。现改为将约186 MB依赖 wheel 显式存入独立工作区，在计算节点的独立 `/tmp/multi-roi-<job>-<随机串>/env` 建 venv，继承既有 tmm5090 只读包，新包仅安装进该临时 venv，不更新原环境。计算节点 /tmp 已核实约250 GB空闲。

优先 gpu_5090、单 GPU，经 sbatch 提交。登录节点仅依赖下载/构建、导入和文件/资源检查，不运行仿真。

- 队列拒绝手工 `--mem`；按调度器提示去掉申请，由每GPU默认内存分配。
- 首个获批作业1686460因 `/etc/profile` 的未定义 LC_BYOBU 与 `set -u` 冲突，在启动阶段退出，未运行物理计算。修复为只在载入系统profile时暂时关闭 nounset，保留原始日志后提交1686466。
- 1686466 stdout/stderr：`multi_roi_gpu_1686466.out` / `multi_roi_gpu_1686466.err`，位于远程工作区根目录。
- 历史失败资格结果：`work/04_results_and_datasets/gpu_qualification_1686466/qualification.json`。该任务未通过；后续通过证据见1686832，不覆盖历史失败结果。
- 计算节点已成功加载实际 CUDA 接口：NVIDIA GeForce RTX5090（约32 GB显存）、CuPy13.6.0、cuFINUFFT2.5.1，visible_devices=1。此为环境可用证据，还不是物理闭合结果。

资格验证包含：

1. 类型1及类型3两种符号对显式有限和；complex128、eps=1e-12。
2. 零倾斜与非零倾斜，200.26/351.793/599.13 nm，完整五 ROI Gram CPU/GPU 对照。
3. 正式连续全谱候选对 CPU 已完成参考缓存；不得仅比较少数像素。参考缓存的波长轴、参数和配置需要一致。
4. 代理批量残差、有限差分导数、候选排序，以及相同配置的局部拟合回调烟雾检查。
5. NaN/Inf、来源哈希、运行包版本、设备、驻留指针门槛。

后端闭合目标最大绝对差 1e-9；导数相对差门槛 1e-6。这些是迁移一致性目标，不是实验噪声，也不替代现有物理离散误差门槛 2e-5。GPU 前向通过且反演回调通过后才能运行正式反演。

## 性能与尚未认证事项

### 2026-10-11 实际CUDA验证结果

来源：`../../work/04_results_and_datasets/multi_roi_gpu_build_20261010/qualification_1686832.json`及对应stdout/stderr。CuPy13.6.0、cuFINUFFT2.5.1，单RTX5090，float64/complex128。

| 项目 | 实际结果 | 判定 |
|---|---:|---|
| 两种几何、三个波长，Gram最大绝对差 | 3.1201×10⁻¹³ | <1e-9，通过 |
| 全谱五ROI输出最大绝对差 | 4.8661×10⁻¹³ | <1e-9，通过 |
| 代理标量/批量响应最大差 | 7.7716×10⁻¹⁶ | 通过 |
| 代理中心差分Jacobian相对差 | 1.0569×10⁻⁹ | <1e-6，通过 |
| 候选能量排序 | CPU/GPU相同 | 通过 |
| 相同局部拟合输出最大差 | 6.6613×10⁻¹⁶ | <1e-9，通过；两者均成功，nfev=5 |
| 驻留数组指针 | 未改变 | 通过 |
| 整谱GPU时间 | 162.795秒 | 包含643个空间节点、三次插值、密集谱重建、严格ILS；不含后端初始化及资格程序其余CPU对照 |
| 资格程序总耗时 | 244.142秒 | 不含Slurm排队、依赖安装、此前失败/取消任务 |

非零倾斜几何`[100.173 μm,0.0011°,-0.0007°]`的配对节点：

| 波长nm | CPU秒 | GPU秒 | CPU/GPU |
|---|---:|---:|---:|
| 200.26 | 3.8261 | 0.17087 | 22.39 |
| 351.793 | 3.7775 | 0.18309 | 20.63 |
| 599.13 | 3.6625 | 0.18599 | 19.69 |

这些节点处于预热后的GPU阶段，包含同步；首次三个零倾斜GPU节点分别为17.76/5.36/3.80秒，不能隐藏首次编译/库预热成本。资格中的全谱输入未使用设备预测缓存，因此162.795秒不是缓存命中时间；CPU参考使用已有完整缓存，只用于数值对照，没有本轮完整CPU整谱配对计时。不得用CPU旧任务9.13小时直接除以这一次GPU整谱时间。

定时调用栈的stderr会出现`Timeout (0:02:00)!`；这是faulthandler定时诊断提示，不表示Slurm超时或数值异常。资格JSON和作业终态才是判定依据。

正式反演任务 **1686841 已COMPLETED（退出码0）**。入口`remote_invert.sbatch`，输出远程`work/04_results_and_datasets/gpu_inverse_1686841/`，本地回收`../../work/04_results_and_datasets/multi_roi_gpu_build_20261010/inverse_1686841/`。只读五ROI观测，不读取生成真值初始化；保留原501点代理搜索、14起点、候选特异空间修正和竞争候选，未同时改用DE或精确空间B7 Jacobian。

计算阶段866.386秒（14.4分钟），Slurm墙钟17分40秒。联合解`[100.17299999993882 μm,0.001099999997764024°,-0.0006999999986196027°]`，RMSE2.21648e-10，最大残差6.82724e-10，与CPU同算例一致；固定粗L的RMSE0.0250633，两个竞争候选约0.113。未重复oracle对照（运行入口无真值输入），也没有相同工作量的完整CPU配对计时，不能宣称整个反演加速了某个确定倍数。

网页独立版本及实际GPU光谱提交/回收验证见 [[../05_CodeNotes/Optical_Web_GPU_Inversion_20261011]]。原模型仍保留，网页GPU首版限制已认证基线配置。

- 复场、pupil、ROI、材料因素、密集谱和 ILS 留在 GPU。优化器需要的残差或少量标量回 CPU；开启持久检查点时每节点只输出约 13 KiB 的 Gram，不输出整幅复场。
- 第一版波长节点与不同几何候选串行，单节点内多路径/分量 NUFFT 批处理。节点并行和复杂计划复用暂未实施，不能宣称已达到最佳 GPU 性能。
- 密集重建分块2048点，避免构造整个内部波段的五通道13×13巨型张量。
- 可选精确空间 B=7 中心差分和严格空间种群能量接口已提供，但未通过其独立 CPU/GPU 闭合，不用于默认缺陷修正策略。没有声称 DE 生产反演已认证。
- 新 runner 不读取真值初始化，也不从生成元数据取角度。oracle 只属于独立验证，不冒充真实测量输入。
- 未知膜厚、真实光源/镀膜、相关噪声、全局唯一性和测角精度均未认证。资格通过也只证明 CPU/GPU 后端一致。

## 操作入口

```text
python work/02_analysis_code/multi_roi_gpu_20261010/run_gpu.py inspect
python work/02_analysis_code/multi_roi_gpu_20261010/validate_gpu.py selftest --output <新文件.json>
python work/02_analysis_code/multi_roi_gpu_20261010/validate_gpu.py qualify --reference-cache <CPU完整参考.npz> --output <新资格文件.json>
python work/02_analysis_code/multi_roi_gpu_20261010/run_gpu.py simulate --qualification <资格文件.json> --parameters 100.173 0.0011 -0.0007 --output <新目录>
python work/02_analysis_code/multi_roi_gpu_20261010/run_gpu.py invert --qualification <资格文件.json> --observations <五ROI观测.npz> --output <新目录> --checkpoint-dir <独立GPU检查点目录>
```

资格文件绑定 CPU/GPU 代码哈希、完整配置和 GPU 运行版本；改变模型或数值配置后必须重新验证。

## 外部实现依据

cuFINUFFT 已提供二维类型3、多变换及 CuPy 数组接口：[官方文档](https://finufft.readthedocs.io/en/v2.5.0/python_gpu.html)。这只证明接口存在，不证明本项目调用已经通过。
