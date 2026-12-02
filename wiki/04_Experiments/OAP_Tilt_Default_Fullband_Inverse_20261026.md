---
type: experiment
status: reviewed
created: 2026-10-26
updated: 2026-10-26
sources:
  - work/02_analysis_code/oap_tilt_default_20261026_v2/
  - work/02_analysis_code/oap_tilt_default_20261026_postprocess_v1/
  - work/04_results_and_datasets/oap_tilt_default_20261026_v2/run_20261026_01/
tags: [OAP, fullband, cavity-tilt, blind-inverse, RTX4090]
---

# 默认腔体倾角 0.01°/0.02°：GH5全谱与M0盲反演

## 一句话结论

按用户批准的单一新倾角算例，云端块1已在 RTX 4090 上完成：93个GH5原生节点、5 ROI×20001点的200–600 nm全谱，以及两个指定seed的七参数M0反演；完整239个云端输出/日志文件已回收并逐文件SHA256核对一致。两个seed得到几乎相同的最佳局部解，但差分进化均到40代上限；全谱holdout、原生采样和窗口资格仍未通过，因此这是无噪声工程算例的条件结果，不是实验精度、全局解或真实设备资格。

## 范围与固定口径

只改变新样品生成值的腔体楔角：βx=+0.01°、βy=+0.02°。生成值为L=100 μm、HSQ/PSS/SOC/TiO₂=30/10/40/40 nm。固定网页工程GH5设置、双偏振、93个原生入腔场、512²/1.6 mm、五个直径200 μm ROI、200–600 nm/0.02 nm、严格ILS、接收NA=0.0125及原M0七参数近似反演。腔体βx/βy在反演中仍是未知量，各自边界±0.05°；腔长[95,105] μm，膜厚边界不变。没有修改8769网页或旧结果。

生成光场是名义工程模型：EQ-99X发光面用100×180 μm FWHM、未截断的独立高斯亮度分布表示，GH5为25个源位置，偏振权重各0.5；OAP为名义抛物面、普通铝材料近似，源面/窗片和传输仍有已登记的工程近似。它不是实测光源集合或实物镀膜模型。

## 版本、执行和回收证据

- 任务：`TASK_OAP_TILT_DEFAULT_20261026_01`；代码冻结版本：`work/02_analysis_code/oap_tilt_default_20261026_v2/`，v1保留且未运行。
- 代码包manifest SHA256：`408e1406638d9ddf7da8dec8e99925c18942a979368ceb52ed6f7e13bd18618e`；`package.sha256`文件SHA256：`14993973b811681b43475c3bb74b49e635d3f234d44f857693bce0ce63db26bf`；冻结前向代码指纹：`87d1a5a72cdf3abfe1fd1886b95409ac8c0462db5aaba8dd7cff450a0ac947ef`；case配置SHA256：`6276ab200e6767260582ab8a3223595f7409e7473531f572bdcd5e96446b9d18`。
- 云端：`GPU-cloud4090`；machine-id=`0e62539d025cd1a765069ab2265665d0`；持久盘UUID=`f6a39a1f-2c71-43c1-af42-23c865183f5d`；RTX 4090 UUID=`GPU-dd85ac2f-a438-da86-2f07-8dfa0e37e58d`。环境：Python 3.11.17、NumPy 1.26.4、SciPy 1.17.1、CuPy 13.6.0、FINUFFT 2.5.1、CUFINUFFT 2.5.1。
- 实际启动命令：`bash /mnt/stack_simu_data/STACK_simu/oap_tilt_default_20261026_v2/code/launch_remote.sh run_20261026_01 01`，tmux会话`oaptilt20261026`，单GPU、单块。开始于2026-10-26 19:48:05.590 +08:00，结束于20:12:31.974 +08:00；worker记录1464.884秒，退出码0，continuation状态`completed`。满足终态后没有启动第二块；不是软预算/硬限中止。
- 收回目录：`work/04_results_and_datasets/oap_tilt_default_20261026_v2/run_20261026_01/cloud_run_20261026_01/`，含`output/`和`block_01/`。本地共239个文件、32,046,373字节；与远端`output/`和`block_01/`逐文件SHA256比较，239/239匹配，无缺项、额外项或哈希差异。输出NPZ的波长轴、五ROI数组、原始/检测后样品与参考、节点Gram均通过有限性检查。
- 输入清单：新观测SHA256=`13a7e3aba3f78ff6e6f28b4d01601a74778930ab5d2081698289a4c7598c55e0`；全谱NPZ SHA256=`98d5a3bf155be86f1bde82414699063fa9c27d3a950d509d0404e57eeffa9ee5`；原生输入manifest SHA256=`10b52ca3c36ddbd26826b7b93afc1de3fc5c98d83e58bde2f9c47542bbc9d27b`；固定参考校准SHA256仍为`3e1870f80456ebb79b8b6b439f4a20eca3ba2126b25ede9f88de53593cd064ca`。反演隔离回执记录：未给优化器传入生成角度、样品raw/Gram或旧拟合值；旧拟合未载入；两个seed均为新独立初始化；M0 bounds/calls未改变。

## 全谱与数值检查

保存的观测为200–600 nm、0.02 nm间隔，波长轴20001点，五ROI数组形状`[5,20001]`，全部有限。观测谱与刚生成的全谱`roi_spectra`逐元素完全一致；全谱含内部细网格、原始/检测后样品与参考、节点Gram等保存数组。

400 nm中心GH5源位置、双偏振的CPU/GPU实现检查通过：反射率最大差`2.516×10⁻¹³`，归一化Gram最大差`2.538×10⁻¹³`，探测器闭合差`8.327×10⁻¹⁶`。M0回调实现检查也通过：CPU/GPU测试最大差约`1.28×10⁻¹⁴`，标量TMM闭合`4.44×10⁻¹⁶`，Jacobian相对L2差`4.41×10⁻¹¹`。这些只说明指定实现之间的数值闭合，不代表真实仪器准确性。

全谱holdout资格未通过。八个holdout里最大绝对反射率差为`3.897699×10⁻⁵`，在201.113 nm；其余为：238.713 nm `4.929×10⁻⁷`、287.319 nm `1.6537×10⁻⁶`、347.137 nm `1.1110×10⁻⁶`、409.271 nm `3.4879×10⁻⁷`、473.113 nm `1.0649×10⁻⁶`、531.731 nm `7.0821×10⁻⁷`、598.317 nm `2.4609×10⁻⁷`。回执`holdout_gate_pass=false`。工程状态还记录原生场采样资格=false、窗口资格=false、有限源积分收敛未评估、真实仪器/实际设备资格=false；阈值未改写。GH5阶数固定，本任务没有运行GH收敛比较。

## 两个独立seed的盲反演

残差定义为保存的`predicted − observed`，逐点闭合差为0；下表参数偏差定义为“恢复值−名义生成值”。RMSE对五ROI的20001点合并计算，单位为反射率。

| 参数 | 名义生成值 | Seed 2026102601恢复值 | Seed 2026102602恢复值 | 偏差（恢复−生成） |
|---|---:|---:|---:|---:|
| 腔长 L (μm) | 100 | 100.0000455445 | 100.0000455444 | +0.045544 nm |
| βx (°) | +0.010000 | +0.0101488351 | +0.0101488351 | +0.000148835° |
| βy (°) | +0.020000 | +0.0201091100 | +0.0201091100 | +0.000109110° |
| HSQ (nm) | 30 | 30.0085913 | 30.0085912 | +0.008591 nm |
| PSS (nm) | 10 | 10.0404621 | 10.0404622 | +0.040462 nm |
| SOC (nm) | 40 | 39.9783248 | 39.9783249 | −0.021675 nm |
| TiO₂ (nm) | 40 | 39.9920426 | 39.9920426 | −0.007957 nm |

| Seed | 合并五ROI RMSE | 最大绝对残差 | 最佳局部拟合 | DE状态 | 局部候选 |
|---|---:|---:|---|---|---:|
| 2026102601 | 9.1063052×10⁻⁴ | 2.9914586×10⁻³ | success，`ftol`停止 | 40代到上限，`success=false` | 12 |
| 2026102602 | 9.1063052×10⁻⁴ | 2.9914586×10⁻³ | success，`ftol`和`xtol`停止 | 40代到上限，`success=false` | 12 |

两个seed恢复参数的最大差出现在HSQ，仅`1.38×10⁻⁷ nm`；两次找到同一局部解。每ROI RMSE/最大残差见`work/04_results_and_datasets/oap_tilt_default_20261026_v2/run_20261026_01/analysis_02/roi_residual_metrics.csv`。这说明这两个seed在此无噪声观测和有限搜索预算下稳定落入同一局部盆地，不是全局唯一性的证明。

与旧小角度GH5（生成βx=+0.0008°、βy=+0.0006°，S_both seed 2026102503）的已存局部结果作事后对照：旧RMSE=`1.647295×10⁻⁴`、最大残差=`7.61734×10⁻⁴`；本次约分别为旧值的5.53倍、3.93倍。旧小角度恢复β偏差约`+8.24×10⁻⁶°/+3.32×10⁻⁶°`，本次约`+1.49×10⁻⁴°/+1.09×10⁻⁴°`。这是不同生成角度下的历史结果对照，不是配对实验；加上两次DE均未全局收敛，不能把差异单独归因于倾角，也不能据此判断实验测量精度。

## 结论边界与后续

- **执行完成：**一个全谱和两个指定seed已完成，输出及日志完整回收，hash对照通过。
- **数值实现检查：**中心模式CPU/GPU、探测器闭合、M0回调/TMM/Jacobian检查通过；保存数组有限且残差闭合。
- **未通过/未评估：**holdout全谱门槛、原生场采样、窗口资格仍未通过；有限源积分收敛未评估；DE达到迭代上限；真实光源/镀膜、实际整机及实验精度没有验证。
- 没有放宽或重写任何门槛；没有运行额外GH阶数、窗口、网格、噪声或M1/M2对照。块1正常完成，所以不启动预算中的第二块。
- 若之后要追查201.113 nm holdout或提高采样/窗口资格，应另建新版本和单独范围；本报告不自动延长计算。

## 复现与检查文件

- 冻结生产代码：`work/02_analysis_code/oap_tilt_default_20261026_v2/`；原始执行入口`code/launch_remote.sh`，实际命令与版本清单见`REPRODUCTION.md`、`package_manifest.json`、`package.sha256`。
- 云端完整回收：`work/04_results_and_datasets/oap_tilt_default_20261026_v2/run_20261026_01/cloud_run_20261026_01/`。
- 后处理程序：`work/02_analysis_code/oap_tilt_default_20261026_postprocess_v1/audit_completed_run.py`；从仓库根目录执行`python work/02_analysis_code/oap_tilt_default_20261026_postprocess_v1/audit_completed_run.py --verify-remote`。它只读取保存结果和配置，执行逐文件SHA比较/数组与残差核对/指标汇总，不重跑光学模型或优化；其版本哈希见同目录package manifest。
- 后处理结果：`work/04_results_and_datasets/oap_tilt_default_20261026_v2/run_20261026_01/analysis_02/verification_summary.json`和`analysis_02/roi_residual_metrics.csv`。`analysis_01/`保留最初一次同样的审计输出；未覆盖。
- 生产代码哈希、提交/环境/执行回执、全谱holdout、两个seed候选及原始日志都保存在上述本地目录；云端进程已退出、共享锁已释放。未停止或释放云实例，未删除任何远端/本地原始结果。
