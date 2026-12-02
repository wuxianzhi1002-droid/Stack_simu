---
type: experiment
status: draft
created: 2026-10-21
updated: 2026-10-21
sources:
  - ../../work/02_analysis_code/commercial_spectrum_inverse_20261021_v1/
  - ../../work/04_results_and_datasets/commercial_spectrum_inverse_20261021_v1/
tags: [inverse, TMM, GPU, Zemax, engineering-reference]
---

# 商用工程参考全谱：首次七参数近似盲反演

> **后续几何审计更正（2026-10-21）：**其上游原Zemax模型OAP镜后真实传播不通过，主光线到下游参考面的实际有向距离为−50mm，属于虚传播。下表仍是原模型谱的数值拟合结果，但不能因参数接近生成值而认为真实光路可行或解算已具实验精度。未修模/未重算，见[镜后虚传播诊断](../06_Issues/OAP_Virtual_Propagation_Diagnosis_20261021.md)。

## 一句话结论

已实际完成一次五 ROI 连续 200–600 nm 全谱反演。七参数最优候选接近生成值，腔长差 −0.00993962 nm、膜厚最大差 0.0337584 nm；但残差没有消失，原有限源积分也未收敛，不能当作实验精度、完整光路反演资格或唯一性认证。

## 数据与模型范围

- 原谱：[商用全谱云端记录](../05_CodeNotes/Commercial_Fullband_Cloud_Reproduction_20261020.md)中的 `fullband_GH5.npz`，SHA256 `3763abdf9e43d9d9c0146f10a1a63361fa51927e7fbe208a55bdfff952c92015`。五 ROI × 20001 点，步长 0.02 nm，无人为加噪；原内部网格 200147 点、约 0.002 nm，Gaussian ILS FWHM 0.02 nm。
- 原谱来自 Zemax 光路输出融合 Python 的名义工程模型：EQ99X 尺寸约束的高斯非相干源、普通铝镜近似、名义透明玻璃和理想接收端，不是真实整机或实测光谱。
- 本次不是每次迭代重跑 Zemax/有限源空间传播。采用原七参数 TMM、13 条返回路径、局部楔角与均匀圆形 ROI 平均；已知主光线方向来自原光学几何，已知玻璃使用相同 Corning C79-80 名义 Sellmeier。
- 严格响应在 GPU 上计算：先把候选反射率乘已知独立参考通道功率，再乘原电子权重、Gaussian ILS、原采样插值，最后除滤波后的参考功率。没有提前归一后再卷积，也没有省略 ILS。参考通道并非样品功率或样品 Gram；它是名义工程模型给定的校准输入，不等同于已完成实验标定。
- 源角分布、空间传播/孔径与偏振等完整耦合没有进入候选前向模型。本次不能分离近似误差、有限源积分误差和有限搜索误差各自的贡献。

## 初值隔离与搜索设置

参数顺序为 `L_um, beta_x_deg, beta_y_deg, hsq_nm, pss_nm, soc_nm, tio2_nm`；范围分别为 `[95,105] µm`、两倾角各 `±0.05°`、膜厚 `[20,40] / [1,20] / [30,50] / [30,50] nm`。

固定 seed `2026102101`，新生 56 候选均匀总体，3 个固定边界分数膜厚模板各扫描 501 个腔长，DE 40 代（vectorized/deferred、无 polish），再对 8 个候选作严格局部最小二乘，最多 100 次评估。原 DE/least_squares 调用 AST 一致；物理数值使用 float64/complex128，GPU 分块 2，局部中心差分逻辑批量 15。

生成参数、上一恢复值、样品 raw power 与 Gram 均未供反演初值或校准。最优候选的起点 `[100,0,0,30,10.5,40,40]` 来自预先固定的范围中点模板及腔长扫描；部分坐标恰与生成值相同，不是读取真值后设置。原初值总体和全部粗扫描保留于 `initialization.npz`。直到反演结果封存 SHA 后，本地后处理才读取原 `config.json` 作下表评分。

## 实际参数结果

| 参数 | 生成值（仅后验比较） | 反演最优值 | 差值（反演−生成） |
|---|---:|---:|---:|
| 腔长 L / µm | 100 | 99.9999900604 | −0.00993962 nm |
| βx / ° | 0.000800000 | 0.000813872878 | +0.000013872878° |
| βy / ° | 0.000600000 | 0.000603296738 | +0.000003296738° |
| HSQ / nm | 30 | 30.011691212 | +0.011691212 |
| PSS / nm | 10 | 9.966241571 | −0.033758429 |
| SOC / nm | 40 | 40.010242326 | +0.010242326 |
| TiO₂ / nm | 40 | 40.001058836 | +0.001058836 |

最优解未触碰参数边界，局部 `xtol` 停止（nfev=6、njev=5）。DE 达到 40 代预算，**其 success=false**；8 个局部候选有 5 个满足停止条件、3 个达到评估预算。第二个局部候选也到达相同低残差附近，其余存在明显较差局部极小。优化器停止不是模型资格或全局唯一性证明；本次只有一个搜索 seed。

## 谱残差及验证

全体点 RMSE `1.6440287146300206e-4`；最大绝对残差 `7.855126042159988e-4`。原前向插值/源积分使用的 `2e-5` 只能作为同量纲参考，不能改称本次反演的统计验收标准；本次最大残差约为其 39.3 倍。

| ROI | RMSE | 最大绝对残差 |
|---|---:|---:|
| C | 2.53641255e-4 | 5.91413428e-4 |
| X− | 2.12829194e-4 | 7.85512604e-4 |
| X+ | 1.24464581e-4 | 3.57156941e-4 |
| Y− | 6.50865058e-5 | 2.06448213e-4 |
| Y+ | 7.60505341e-5 | 1.99853340e-4 |

![工程参考谱、近似拟合与五ROI残差](../../work/04_results_and_datasets/commercial_spectrum_inverse_20261021_v1/readback_01/inverse_spectra.png)

新接口资格在云端实际通过：3 个独立参数点 CPU/GPU 最大谱差 `1.2545520e-14`；与原标量 TMM 闭合最大 `4.4408921e-16`；Jacobian 相对 L2 差 `4.4129830e-11`；总体能量/排序一致，仪器闭合 `8.3266727e-16`。这些仅证明实现一致，不是完整空间物理一致。

完整 NPZ 在 Windows 再次逐数组读回：5×20001、float64、有限性、波长轴与原观测精确一致、`residual=predicted-observed` 精确闭合；CSV 全数值读回亦精确一致。结果 NPZ SHA256 `439a4ed4892ef74be05ca361a56025c1d5cc307a919d51b5c4b5f06594e460b1`。

**科学资格仍为 false**：原 GH3→5 全带差 `4.62924e-4`，GH5→7 三个锚点均未过 `2e-5`。本轮没有降低或重新宣称原源积分收敛。上述单次无噪声偏差不能解释为 10 pm 实验测量精度，也不能证明任意新光谱都能得到同样恢复效果。

## 执行记录与环境

单 GPU RTX 4090，UUID `GPU-02ebce16-ed3c-d8c7-f158-7ba133a7b389`，驱动 525.105.17，主机 `cvm-para-ubuntu-20261020195904`。沿用已验证环境，不改装环境：Python 3.10.12、NumPy 1.26.4、SciPy 1.13.1、CuPy 13.6.0。完整 freeze 与 CUDA 用户库版本已回收至结果 `environment/`，freeze SHA `599454de3f91075d668397ed4bb35b6b2f9a949881dfccbf58d8fda7b1c7f764`。实际 API 报 driver12000/runtime12090，不用包版本字符串代替查询结果。

服务器同一时钟启动 2026-10-21 01:18:12，完成 01:20:09，退出 0；Python 内部总计 114.9998 秒，初始化和新接口资格 41.1204 秒，DE 14.8527 秒，局部拟合合计 49.0258 秒，其余为粗扫描/调度/输出。没有 Slurm 排队；启动前 GPU 空闲，取得共享锁，没有中断别的任务。

远端独立目录 `/mnt/stack_simu_data/STACK_simu/commercial_spectrum_inverse_20261021_v1`，tmux 会话 `commercial_inverse_20261021_v1` 已结束。单次 3000 秒硬限实际未触发；无重复提交、无自动续算。本次不擅自关机/释放共享实例。

本地 Python 3.12.4/NumPy 1.26.4/Matplotlib 3.8.4 仅做数组打包、读回、绘图和后验评分，不执行本地 CPU 光学模型。初版 prepare.py 因 GBK 读取 UTF-8 JSON 失败保留，由独立 prepare_v2.py 恢复；初版 backend/runner/qualification 未用于 GPU，实际部署使用 v2，不热改运行代码。

## 本地代码、产物和复现入口

- 完整代码：`work/02_analysis_code/commercial_spectrum_inverse_20261021_v1/`，15 个文件，逐文件说明见[代码索引](../05_CodeNotes/Analysis_Code_Function_Index.md)。
- 输入/冻结源/部署包/操作回执：`work/04_results_and_datasets/commercial_spectrum_inverse_20261021_v1/`。部署包 SHA `edde648dda28c073adc36167c2dd274b5ae3077a1666a34fc394ba6086198218`，`SHA256SUMS` 记录实际代码/数据逐项哈希。
- 云端完整回收：`collection_20261021_012001/`（另有同名 tar.gz），`output/run01/` 内含 manifest、qualification、initialization、global、local_candidates、summary、joint_spectra；原始 console/起止时间/命令/退出码完整保存。
- 本地验收与图：`readback_01/readback.json`、`frozen_inverse_outputs.json`、`fitted_spectra.csv`、`inverse_spectra.png`。

实际使用的本地命令（仓库根工作目录，解释器 `D:/Users/wuxianzhi/anaconda3/python.exe`）：

```powershell
# 以下是已执行记录；prepare/deploy/collect_environment 创建一次性目录，不可原样覆盖重跑。
python work/02_analysis_code/commercial_spectrum_inverse_20261021_v1/prepare.py
# 上条 GBK 失败后，使用独立修复：
python work/02_analysis_code/commercial_spectrum_inverse_20261021_v1/prepare_v2.py
python work/02_analysis_code/commercial_spectrum_inverse_20261021_v1/cloud_ops.py deploy
python work/02_analysis_code/commercial_spectrum_inverse_20261021_v1/cloud_ops.py status
python work/02_analysis_code/commercial_spectrum_inverse_20261021_v1/cloud_ops.py collect
python work/02_analysis_code/commercial_spectrum_inverse_20261021_v1/readback_and_plot.py --collection work/04_results_and_datasets/commercial_spectrum_inverse_20261021_v1/collection_20261021_012001
python work/02_analysis_code/commercial_spectrum_inverse_20261021_v1/collect_environment.py
python work/02_analysis_code/commercial_spectrum_inverse_20261021_v1/static_audit.py
```

精确远端科学命令保存在回收 `command.txt`，环境初始化/共享锁/校验在 `launch.sh`。再次计算须用新运行号、新输出目录及独立启动文件，沿用冻结科学代码/输入/seed，先核实旧终态与 GPU，不重复运行已有 deploy 或覆盖 run01。确定性数值复现与 PNG 像素级一致是不同要求；本次没有做第二次独立完整重算，不承诺逐位重复。

## 下一步建议

先独立加密有限源积分并保持原门槛，再用匹配的有限源/偏振/接收模型做同一光谱的反演对照；最后开展多 seed、多参数点和加噪测试。没有自动启动这些后续工作。
