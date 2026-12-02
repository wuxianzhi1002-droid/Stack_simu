# DE60结果复核脚本 v2

此辅助脚本不运行光学模型或优化器。它读取本地 v3 的初步 SHA 对账与每个 seed 汇总，并从既有 v2 `de_trace.jsonl` 补入第40代收敛指标，计算 DE 最佳目标值的相对变化，输出独立的 `analysis_02/de60_audit.json`。v1 初审保留在 `analysis/`。

执行（仓库根目录）：

```powershell
& 'D:\Users\wuxianzhi\anaconda3\python.exe' work/02_analysis_code/oap_tilt_de60_audit_20261026_v2/enhance_de60_audit.py --repo 'D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu' --input-audit work/04_results_and_datasets/oap_tilt_default_20261026_v3/run_20261026_01/analysis/de60_audit.json --out work/04_results_and_datasets/oap_tilt_default_20261026_v3/run_20261026_01/analysis_02
```

这只确认同一冻结观测/候选文件的哈希关系和数值优化器状态；不作科学准确性或全局唯一性判断。
