# 三组复 FFT 盲反演：本机复现

依赖 Windows 本机 `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`、Python 3.12.4、NumPy、SciPy 和冻结 `interfaces.py`。输入为 RF 窗对照保存的样品/标准镜 FFT 与实扫描；源文件 SHA-256 见输出 `input_manifest.json`，不读取生成样品的路径真值系数。先在新的隔离副本中将代码中的结果根目录改为新目录，避免覆盖；`run_blind_v2.py` 对既有结果目录拒绝运行。

```powershell
$py='.\work\06_environment\open_optics_validation_20261001\Scripts\python.exe'
$env:OPENBLAS_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
& $py -B -X utf8 work/02_analysis_code/michelson_rf_blind_inverse_20261201_v1/prepare_observations.py
& $py -B -X utf8 work/02_analysis_code/michelson_rf_blind_inverse_20261201_v1/qualify_forward.py
& $py -B -X utf8 work/02_analysis_code/michelson_rf_blind_inverse_20261201_v1/synthetic_recovery.py
& $py -B -X utf8 work/02_analysis_code/michelson_rf_blind_inverse_20261201_v1/run_blind_v2.py wedge_full
& $py -B -X utf8 work/02_analysis_code/michelson_rf_blind_inverse_20261201_v1/run_blind_v2.py parallel_full
& $py -B -X utf8 work/02_analysis_code/michelson_rf_blind_inverse_20261201_v1/run_blind_v2.py wedge_cut
# 仅在三份 sealed_fit.json 均存在后执行：
& $py -B -X utf8 work/02_analysis_code/michelson_rf_blind_inverse_20261201_v1/score_after_seal.py
```

三个搜索均 seed=20261011；每组 3×501 个 bounds 派生粗候选、56 个群体、最多 40 代 DE、最多 12 个不同腔长分箱局部起点和每起点最多 100 次函数迭代。搜索使用原生 FFT 频点每16点抽取；全部局部候选再按全原生频率评分，最优候选在全网格最终优化。完整实际候选、调用数和逐代日志在 `run_v2/{case}/`。DE 达到最大代数，不是全局收敛证明。

观测是背景去除后的复 FFT，目标为 `(F_sample+F_standard*r_candidate)/sigma` 的实部和虚部，标准镜 −1；σ 使用同一示例 T 下观测样品与标准镜的积分泊松、暗电流和读噪固定权重，不除以弱标准镜。候选 TMM/均匀圆盘复平均是点频代理，不使用候选特异的真实空间传播修正。独立合成的有限窗检查和参数闭合仅验证代理算法及相位方向；无噪观测不能证明装机精度。220–580nm 是原楔窗整带扫描后的频率截取，没有重新模拟带通源。
