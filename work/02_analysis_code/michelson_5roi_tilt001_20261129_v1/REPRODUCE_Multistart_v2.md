# 五路全带七参数多起点解算复现

## 核心结论与适用边界

- 本流程复用 0.01° 算例已保存的五路 200–600 nm 光谱。初值由光谱和固定采样规则生成，评分另行读取生成参数。
- 七个拟合参数的范围沿用前一版。光谱条纹只用于缩小腔长的起始范围，每次拟合仍在完整参数范围内寻优。
- 多起点拟合用于检查本算例如何受初值影响。有限扫描求解只对残差最低的结果进行，适用范围由评分记录给出。

## 术语与符号

| 缩写 | 含义 |
|---|---|
| PEC | 理想导体，用于生成光谱比值的参考 |
| RMS | 残差均方根 |

## 环境与输入

本地 CPython 3.12.4、NumPy 1.26.4、SciPy 1.13.1、Matplotlib 3.8.4，数值库限用两线程。需要原七参数模型及其依赖、已收集的五路 8× Filon 光谱、接收几何、仪器权重和独立理想导体参考。观测、模型、几何、权重及参考节点的 SHA-256 记录在 fit.json。

- 腔长全搜索范围为 95–105 µm。五路光谱按名义入射角校正后的条纹频率做傅里叶变换，对各路振幅取平方和开根。将范围内的峰值位置作为腔长估计，并取峰值两侧各 0.25 µm 生成腔长初值。
- 两个倾角分量的各自范围为 −0.05° 至 +0.05°。四层膜厚按 HSQ、PSS、SOC、TiO₂ 顺序使用 20–40、1–20、30–50、30–50 nm。
- 采用扰动的 Sobol 序列同时生成七个初值，共 64 组，固定随机种子 24681。初步拟合每隔 24 个原生波数点取一个点，各通道等权。随后用原生波数格和 ±8 mm 光程差模型求解。
- 评分先校验保存的拟合结果与初始点记录，再读取生成值。计数时，初步拟合须报告收敛，且与选定解的腔长差不超过 1 nm、各角分量差不超过 0.00001°、各层膜厚差不超过 0.01 nm。

## 命令与输出

从仓库根目录执行。重新运行时使用一个新的输出目录。

```powershell
$env:OPENBLAS_NUM_THREADS='2'
$env:OMP_NUM_THREADS='2'
python -B -u "work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/fit_seven_multistart_v2.py" --output "work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_multistart_02"
python -B "work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/finish_seven_multistart_v2.py" "work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_multistart_02"
```

## 实际验证状态

两条命令均正常退出。拟合耗时 172.86 秒。拟合结果、初值记录与评分校验值一致。64 组初值均逐参数核对，生成值只用于评分。初步拟合有 54 组达到停止条件，只有第 35 组达到所选低残差解。全带残差为 0.001605996。复核等级为 L2，限于当前仿真数据和模型。新版图已目视核对。

## 产物与复现索引

- 输出目录为 `work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_multistart_02/`。
- `gap_estimate.npz` 保存从五路条纹估算腔长的曲线。`multistart.json` 保存 64 组起点、拟合参数、残差和状态。
- `fit_arrays.npz` 保存波长、观测和拟合光谱。`fit.json` 与 `fit.sha256` 保存拟合结果及校验值。`score.json` 与 `fit.png` 保存生成值对照及新版图。
