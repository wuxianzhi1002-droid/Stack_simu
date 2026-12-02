# P4 v5 拟合结果评分复现说明

## 用途与边界

`score_p4_results.py`只对已经封存且通过完整性审计的六份P4拟合结果进行真值评分、ROI残差汇总、双seed差值和旧基线描述性比较。它不调用前向光学模型、不运行优化器、不连接GPU/SSH，也不修改六份拟合输入。执行前会检查每组任务/版本/case/seed、continuation完成状态、局部拟合数、summary哈希、数组形状、有限性和逐点残差闭合；任何一组审计未通过都会终止。

## 输入与冻结身份

- 仓库根目录：`D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu`
- P4结果：`work/04_results_and_datasets/receiver_roi_integration_20261028_p4_v5/`
- 六组目录：`cases/{A_D47,B0,A_Yp}/seed_{2026102601,2026102602}/`
- 评分真值：`work/02_analysis_code/receiver_roi_integration_20261028_accel_v4/receiver_config.json`，SHA256 `5754191338fee698af4d30db1e10928ffeac283167732f6e14696bb8c4da7346`
- 参数定义：`work/02_analysis_code/receiver_roi_integration_20261028_p4_v5/code/inverse_backend_v2.py`，SHA256 `a6b5162bf329fed687021b639e2280d141cd552a001c5538eb89184689787361`
- 旧理想基线清单：`work/04_results_and_datasets/oap_tilt_default_20261026_v3/run_20261026_01/run_manifest.json`；仅作描述性比较，非配对观测。

拟合使用固定参数顺序`L_um,beta_x_deg,beta_y_deg,hsq_nm,pss_nm,soc_nm,tio2_nm`。真值只在拟合summary与完整性审计封存后由本脚本读取，不进入搜索或初值。

## 命令与环境

在仓库根目录执行：

```powershell
python work/02_analysis_code/receiver_roi_integration_20261028_p4_postfit_v1/score_p4_results.py
```

已执行环境：Python 3.12.4、NumPy 1.26.4。脚本路径固定从自身位置解析仓库根目录；执行成功时生成本任务专用的`postfit_score.json`和`postfit_score.csv`。已核对六组输入summary/continuation/NPZ与审计均存在，脚本成功处理6/6；输出显示所有best local fits成功、所有DE未收敛。

## 输出

- `work/04_results_and_datasets/receiver_roi_integration_20261028_p4_v5/postfit_score.json`
- `work/04_results_and_datasets/receiver_roi_integration_20261028_p4_v5/postfit_score.csv`

这两个输出是评分表，不是新的反演结果。报告解释DE代数上限、局部拟合失败、M_R缺少独立全带空间标定数据以及无噪声仿真的适用边界。
