# M0策略运行后审计 v4（仅本机后处理）

本版本只读取 v3 云端回收目录与 v3 冻结输入，不连接云端、不运行前向模型或优化。它修正了v3分析器将云端绝对输出路径误用于本机的路径问题；v3原文件保留不改。

环境：`D:/Users/wuxianzhi/anaconda3/python.exe`，Python 3.12.4、NumPy 1.26.4；不使用GPU。运行目录为仓库根目录，所需输入为已回收的v3运行结果和v3包中的封存观测。

复现命令（仓库根目录）：

```powershell
D:/Users/wuxianzhi/anaconda3/python.exe work/02_analysis_code/oap_m0_search_stability_20261026_v4/code/analyze_strategy_results.py --project-root D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu --run-dir D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu/work/04_results_and_datasets/oap_m0_search_stability_20261026_v3/run_20261026_02 --package-root D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu/work/02_analysis_code/oap_m0_search_stability_20261026_v3 --output-dir D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu/work/04_results_and_datasets/oap_m0_search_stability_20261026_v3/analysis_01
```

输出：逐组数组/观测身份、残差闭合、资格回执检查，以及与存在的同观测同seed历史基线比较。缺少匹配历史基线的组只报告本次搜索结果，不作配对推断。
