# DE60 输出数组核查 v3

读取GPU返回的每个 `joint_spectra.npz`，检查五ROI×20001点、波长端点、有限性、`predicted-observed=residual`闭合，并将重算RMSE与summary比较；不执行模型或优化器。

在仓库根目录运行：

```powershell
& 'D:\Users\wuxianzhi\anaconda3\python.exe' work/02_analysis_code/oap_tilt_de60_audit_20261026_v3/audit_result_arrays.py --run work/04_results_and_datasets/oap_tilt_default_20261026_v3/run_20261026_01 --out work/04_results_and_datasets/oap_tilt_default_20261026_v3/run_20261026_01/analysis_03
```
