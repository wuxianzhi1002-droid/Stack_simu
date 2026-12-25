# 验证 B 阶段 A 独立复现说明

## 环境与执行

在仓库根目录运行 Windows PowerShell。实际环境为 Python 3.12.4、NumPy 1.26.4、SciPy 1.13.1、Matplotlib 3.8.4、Pillow。Python 使用 `-B`，入口在导入数值包前将 BLAS、OMP、MKL、NumExpr 等线程设为 1。脚本均串行运行。

```powershell
$stageACode = 'work/02_analysis_code/visnir_zero_uv_tier0_remediation_20261221_v1'
python -B "$stageACode/common.py" before
python -B "$stageACode/design.py"
python -B "$stageACode/physical_power.py"
python -B "$stageACode/adjust_design.py"
python -B "$stageACode/observe.py"
python -B "$stageACode/verify_numerics.py"
python -B "$stageACode/solve.py"
python -B "$stageACode/score.py"
python -B "$stageACode/diagnose.py"
python -B "$stageACode/publish.py"
```

同一目录的观测文件及积分诊断用于断点继续。复现当前输入时逐例检验归档观测哈希；如果主动改变模型或波长，请使用单独的新输出目录版本，保存归档观测和拟合。拟合缓存键额外覆盖公开计划、求解器代码和 Python/NumPy/SciPy 版本。固定脚本重跑完整拟合时会复用匹配的逐例封存文件。报告的数值表由发布脚本替换标记区块。改变手工报告文字后，`python -B "$stageACode/publish.py" --seal-only` 重验产物哈希。

## 冻结参数和输入

- 原冻结交付 `work/04_results_and_datasets/visnir_prior_commercial_laser_20261221_v1/`。独立审稿为 Orca 条目 38 附件 `visnir_independent_review_53afc99916c3.md`。读取位置写在 `common.py`，用于绑定附件的 SHA-256。科学生成及反演的冻结上游依赖见 `scientific_frozen_inputs.json`。
- 口径 II，Corning 7980 代理 3 mm C79-80，Sultanova PMMA、Johnson–Christy Cu、Siefke ALD TiO₂、冻结 PSS/SOC、Hamamatsu S1337-16BQ。4L 8 参数，T0 无 BARC。公开边界由冻结四层模型导入。可见/近红外 R1 反事实另保留原波长及旧 G1 样本，未纳入零紫外设计。
- 5a 405–905 nm 商用候选、400 nm 长通、2% 边/97% T/99% R、中心距至少 15 nm。5a 裕度实际归档以中心至少 413 nm 为边界。4b 405–900 nm，0.20 nm Gaussian 名义核与独立 C 档像元 LSF。5a OPD 每级为该通道中心的四分之一，4b 六步、每级 154 nm。
- 合成真值种子 `2026122107`，只用于最后两组均匀分布独立样本。其余六组固定覆盖名义、边界、倾角、参考臂、条件强弱。局部轮廓、LHS 与 DE 种子 `2026122108`。无噪声生成。DE 64 个体、45 最高代，真实注入种群、目标历史及终止分列。名义精修保留最多三条已粗拟合的不同分支，TRF 最高 160 次函数评价。
- T0-C 注入路线专用非高斯、复镀膜变差和 5a 有限消光，名义求解核维持 T0-B。物理功率灵敏度是平坦宽带及厂商额定功率模型，同当前路的实际样品面实测等照度要在阶段 B 确认。

## 输出与实际验证状态

输出目录 `work/04_results_and_datasets/visnir_zero_uv_tier0_remediation_20261221_v1/` 包含 R1/R2 数值表、144 组原始帧、角色封存、逐例求解、逐 ROI/通道残差、独立科学冻结清单和产物 manifest。正式结论见 `wiki/04_Experiments/VisNIR_ZeroUV_Tier0_Remediation_20261221_v1.md`。评分前校验拟合及观测，评分真值保存于单独目录。NPZ 字段白名单没有生成态 OPD。本地角色使用不同进程执行，文件访问隔离采用入口约束和哈希。

冻结 PCHIP 在 SciPy 1.13.1 上报告内部除法溢出警告。已归档的数值输出均经过有限值检查。原始帧使用 Simpson 双网格；候选精修使用独立 Gauss–Legendre，并检查收敛。历史 GH-20 的已测最坏差为 $4.42\times10^{-10}$。各配置 T0-A/B/C 的达标数和拟合接受数见报告；整个阶段为 L2 数值证据。
