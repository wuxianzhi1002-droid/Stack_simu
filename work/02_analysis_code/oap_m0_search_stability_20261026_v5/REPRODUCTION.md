# M0搜索策略与seed差值分析 v5（本机只读后处理）

读取v4完成的数组审计JSON，不访问网络/云机、不执行科研模型，不修改v4审计结果。

环境：`D:/Users/wuxianzhi/anaconda3/python.exe`，Python 3.12.4、NumPy 1.26.4；本机只读JSON后处理，不使用GPU。工作目录为仓库根目录，输入是v4审计JSON。

```powershell
D:/Users/wuxianzhi/anaconda3/python.exe work/02_analysis_code/oap_m0_search_stability_20261026_v5/code/compare_strategy_results.py --input D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu/work/04_results_and_datasets/oap_m0_search_stability_20261026_v3/analysis_01/inverse_strategy_audit.json --output-dir D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu/work/04_results_and_datasets/oap_m0_search_stability_20261026_v3/analysis_02
```

输出同时比较同观测同seed的profile-start和dedup策略，并比较每种GH设置下两个独立seed。结果仅说明M0有限预算搜索稳定性。
