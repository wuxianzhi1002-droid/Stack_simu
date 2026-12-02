---
type: experiment
status: reviewed
created: 2026-10-26
updated: 2026-10-26
sources:
  - work/02_analysis_code/oap_tilt_default_20261026_v3/
  - work/04_results_and_datasets/oap_tilt_default_20261026_v3/run_20261026_01/
tags:
  - OAP
  - differential-evolution
  - convergence
  - M0
---

# 默认倾角算例：DE上限增至60代的收敛检查

## 一句话结论

对原来两次都在40代上限退出的M0反演，使用相同观测、相同seed、相同新初始群体和其他冻结设置，仅把差分进化上限提高到60代。两次仍都在第60代达到上限，SciPy返回`success=false`，最后收敛指标仍高于`tol=1e-8`；因此，**提高到60代仍未使全局差分进化满足收敛条件**。

两次全局种群最佳MSE都有明显下降，但这不等于收敛。之后的局部最小二乘均成功，最佳RMSE与40代版几乎相同；局部拟合成功不能替代全局DE收敛判断。

## 本次改动与控制变量

新增独立运行包`oap_tilt_default_20261026_v3`和独立结果目录，保留v2代码与结果。v3只改DE的`maxiter: 40 → 60`及本次任务标识/输出路径；M0公式、七个参数及边界、`S_both`候选策略、种群大小56、`tol=1e-8`、`atol=0`、deferred/vectorized更新、无polish、局部起点生成/去重、最多12个局部候选和局部拟合配置均与v2相同。

使用同一份GH5五ROI合成观测，SHA256=`13a7e3aba3f78ff6e6f28b4d01601a74778930ab5d2081698289a4c7598c55e0`；known-only配置SHA256=`1722b48397f22a5941a6f73de3a018a6c444ee4c08ec7c5b943b2dfba33136c8`。两个seed为2026102601、2026102602。v3由每个seed从相同规则生成全新的bounds-uniform 56×7初始群体；与v2初始群体逐元素相同，确认是同seed的确定性新起点。v2任何拟合值、候选或检查点都没有传作初值；没有重新生成全谱。

## 结果

| Seed | DE上限 | `success` / `nit` | 最后收敛指标 | 全局最佳MSE | 局部最佳RMSE |
|---:|---:|---|---:|---:|---:|
| 2026102601 | 40 | false / 40 | 2.00052×10⁻⁸ | 4.12327×10⁻⁴ | 9.106305×10⁻⁴ |
| 2026102601 | 60 | false / 60 | 2.01297×10⁻⁸ | 9.61868×10⁻⁶ | 9.106305×10⁻⁴ |
| 2026102602 | 40 | false / 40 | 4.57102×10⁻⁸ | 1.76760×10⁻³ | 9.106305×10⁻⁴ |
| 2026102602 | 60 | false / 60 | 1.86372×10⁻⁸ | 3.08798×10⁻⁴ | 9.106305×10⁻⁴ |

相较40代，60代时种群最佳MSE分别降低约97.67%和82.53%；但两次`nit=60`，消息均为“Maximum number of iterations has been exceeded.”，末代收敛指标分别为2.01297×10⁻⁸和1.86372×10⁻⁸，仍大于阈值1×10⁻⁸。因此两条全局搜索都不能记作收敛。

局部拟合的最佳结果均成功，RMSE约为9.1063×10⁻⁴，与40代运行的局部最佳RMSE仅有数值末位差别。60代结果共保存12个局部候选；seed1有10/12个局部拟合返回success，seed2有9/12个。全局DE未收敛和局部拟合成功是两项不同结果。

## 输出完整性与运行记录

- GPU-cloud4090实际运行RTX 4090；机器ID、GPU UUID、持久盘UUID与该任务冻结记录相同。运行前无同类反演进程，GPU锁可取得。
- 单GPU、单串行任务，tmux会话`oapde60_20261026`；2026-10-26 20:27:08.450 +08:00启动，20:30:41.017结束，墙钟约212.57秒，launcher退出码0。每seed完整运行约115.36秒与95.11秒。
- 远端回收36个输出/日志文件，逐文件与远端SHA清单匹配。两个seed均有summary、DE结果与60行DE轨迹、候选、预测/观测/残差NPZ和确定性初始群体。
- NPZ数组均为五ROI×20001点，200–600 nm，数组有限；重算残差满足`predicted - observed = residual`，最大差为0，重算RMSE与summary完全一致。
- 远端环境：Python 3.11.17、NumPy 1.26.4、SciPy 1.17.1、CuPy 13.6.0、FINUFFT 2.5.1、CUFINUFFT 2.5.1。未安装或升级依赖。

## 解释边界

这次检查只说明：在当前这份合成GH5观测、同一近似M0和这两个固定seed下，60代上限仍不足以满足DE停止条件。最佳种群目标值下降说明搜索仍在改善，但不能据此称为全局最优、唯一解或已收敛。两个seed也不是两次独立噪声实验。

本次没有改变或重新评定原全谱的科学资格。v2已有的全谱holdout、原生采样和窗口资格缺项仍然成立，实际设备也未因此获资格。M0仍为TMM+局部楔角+均匀ROI的近似反演，不是完整空间前向模型。本次不自动延长到更多代数、不增加seed，也不改门槛。

## 复现与文件

- v3运行代码及执行说明：`work/02_analysis_code/oap_tilt_default_20261026_v3/`，入口`code/launch_de60.sh`；package manifest SHA256=`b4b1ab7984f928ac55ea9e17d4f53adedef2d14faa95a456f272ff9f2fe3e031`，checksum文件SHA256=`f804f2c488288afe826c2298181c8f7a0908269382ef96230233a60e2143a0e9`。
- 完整回收与任务清单：`work/04_results_and_datasets/oap_tilt_default_20261026_v3/run_20261026_01/`；delivery manifest SHA256=`476961f49d852a3c40be0a65b30997a3ee0d23ec3981a69d83837a88a33f571b`。
- 两次反演对照：`analysis_02/de60_audit.json`；NPZ有限性、尺寸和残差闭合：`analysis_03/spectral_array_audit.json`。
- 可复现的本地审计脚本分别位于`work/02_analysis_code/oap_tilt_de60_audit_20261026_v1/`至`v3/`，每个目录含脚本与REPRODUCTION说明。
- 本次任务状态：`wiki/01_Projects/OAP_Tilt_DE60_TASK_STATE.md`；任务书：`wiki/01_Projects/TASK_OAP_TILT_DE60_20261026_01.md`。
