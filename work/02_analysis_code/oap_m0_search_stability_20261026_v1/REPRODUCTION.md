# M0 搜索差异审计 v1

此版本完成阶段A的本地后验数组审计；不执行TMM、光学模型、反演、GPU或远端操作。

复现命令（仓库根目录）：

```powershell
& 'D:/Users/wuxianzhi/anaconda3/python.exe' 'work/02_analysis_code/oap_m0_search_stability_20261026_v1/code/audit_historical_searches.py'
```

Python 3.12.4、NumPy 1.26.4。脚本核验6个已保存反演输出的波长轴、输入观测逐元素相同、有限性、`predicted-observed=residual`、RMSE和最大残差；计算6×3交叉残差以及GH7 seed 2026102501预测对GH9观测的三角不等式上界。输出写入独立目录`work/04_results_and_datasets/oap_m0_search_stability_20261026_v1/audit_01/`。

本次B/C未执行：GPU-cloud4090别名解析至36.103.199.179，SSH 22端口连接超时，尚未完成远端身份/GPU/持久盘/进程核验；没有上传文件或提交计算。完整输入、输出与SHA见`audit_01/audit_manifest.json`。历史资格失败不作为停止条件；这里只因远端不可达而暂停新的GPU反演。
