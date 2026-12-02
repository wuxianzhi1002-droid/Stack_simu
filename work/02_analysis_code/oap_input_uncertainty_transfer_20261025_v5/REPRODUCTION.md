# GH9结果后处理复现（v5）

## 作用范围

本地只读汇总 GH5/GH7/GH9 已封存全谱、GH9 M0 两个seed结果和交付包身份；生成逐ROI差异表、反演汇总、残差表、两张PNG及 `analysis_manifest.json`。不调用光学传播/谱生成/优化，不修改输入、不连接云主机。

## 复现命令

从仓库根目录运行：

```powershell
& 'D:/Users/wuxianzhi/anaconda3/python.exe' 'work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v5/audit_gh9_results.py'
```

环境：Python 3.12.4；NumPy 1.26.4；Matplotlib 3.8.4。输入路径和SHA、归档SHA、输出SHA由结果目录 `analysis_01/analysis_manifest.json` 登记。脚本要求输入产物存在且身份一致；缺失或不匹配时停止，不搜索替代文件。

## 输出

`work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v5/analysis_01/`

- `gh9_transfer_audit.json`
- `spectrum_comparison_by_roi.csv`
- `inverse_seed_summary.csv`
- `gh9_residual_by_roi.csv`
- `quadrature_spectrum_difference.png`
- `gh9_m0_residuals.png`
- `analysis_manifest.json`

检查等级：本地后处理实际执行通过；不代表GH有限源全谱收敛、全局反演收敛或科学有效性通过。GH9 M0的DE达到40代上限，数值门槛与FW/FG全波段缺项见实验报告。
