# Global Optimizer Comparison

## 1. 项目目的

本项目比较静态反射光谱的 TMM 反演精度、空气腔阶次命中率和在线延迟。理想目标为 100 Hz，即单条光谱从内存输入到拟合结果小于 10 ms。

## 2. 计时边界

在线计时使用 `time.perf_counter_ns()`，覆盖预处理、粗/全局搜索、局部精修和结果封装。`np.load`、StackRT/TMM 数据生成、Python import、绘图、报告和大型文件写入均不计入 `total_online_ms`，并单独记录。

## 3. 100 Hz 定义

分别检查 P50、P95、P99 是否小于 10 ms。首帧看绝对盲反演；连续模式中第一帧使用对应全局方法，后续帧使用上一帧结果和受限空气腔窗口。

## 4. StackRT 和 TMM 约定

结构为 `RefReflector/Air/HSQ/PSS/SOC/TiO2/Cu`。使用 `frequency=3e8/lambda_nominal`、`phase_wavelength=299792458/frequency`、材料在名义波长求值、`n+i*k`、非对角项 `-i`、正入射 `q=n`、首末层半无限和 Rp。

## 5. 静态数据生成

每组参数只生成一条光谱，无时间轴、调制和锁相字段。本报告的正式final数据由FDTD命令行CLI/LSF调用内置`stackrt`生成，元数据标记为`StackRT_CLI`。随机10组、完整6501点的StackRT–TMM闭环最大绝对误差为`8.82711e-12`。 Dataset size: 100 spectra per set; trajectories: random, tracking.

## 6. 光谱采样与混叠

默认 450–580 nm、0.02 nm 间隔，共 6501 点，全光谱拟合且 `stride=1`。对约 1 mm 空气腔，条纹间隔近似从 450 nm 处 0.101 nm 到 580 nm 处 0.168 nm，对应约 5.1–8.4 个采样点/条纹。FFT 的 16 倍零填充只用于峰位插值，不解释为真实分辨率提高。

## 7. 算法流程

- Local：边界中心到 `least_squares`，用于速度下限和跟踪。
- Sobol：低差异全域起点，每个起点局部精修，不插入真值。
- DE：Sobol 种群，比较 `best1bin/rand1bin`，按 Air 聚类后精修。
- CMA-ES：项目内 NumPy IPOP 风格重启，保留不同 Air 簇。
- DIRECT：确定性全局候选档案，按 Air 聚类后精修。
- FFT hybrid：均匀波数重采样，保留多个空气腔峰，再用完整光谱精修。

## 8. 算法参数

本次 final 使用全局预算 240 次量级候选评估、局部 `max_nfev=80`、Air 聚类间隔 0.1 um。预算故意很小，只验证流程，不能据此形成正式算法排名。

## 9. 公平预算

所有算法共用一个预计算 TMM、完整光谱、变量投影强度校正、边界、残差和最终局部精修器。全局算法使用尽可能接近的候选预算；实际前向调用数保留在 CSV 中。

## 10. 初值与真值隔离审计

优化器接口不接收 `air_cavity_um` 或 `film_thicknesses_nm`。真值只在优化结果完成后用于误差统计。Local 的中心点由上下界计算；其与名义值接近不代表读取真值。正确 Air 阶次阈值为 0.25 um。

## 11. 反演精度与阶次命中

| condition                 | algorithm   | run_mode   |   success_rate |   correct_air_order_rate |    Air_MAE |    HSQ_MAE |    PSS_MAE |     SOC_MAE |    TiO2_MAE |   spectral_rmse_mean |   latency_p50_ms |   latency_p95_ms |   latency_p99_ms |   spectra_per_second |
|:--------------------------|:------------|:-----------|---------------:|-------------------------:|-----------:|-----------:|-----------:|------------:|------------:|---------------------:|-----------------:|-----------------:|-----------------:|---------------------:|
| stackrt_cli_ideal_linear  | cmaes       | absolute   |          1     |                    0.89  | 0.078746   |  1.202     | 1.0924     |  1.1529     |  1.2566     |           0.022532   |          1844.4  |          2175.8  |          2393.8  |              0.53657 |
| stackrt_cli_ideal_linear  | de_best1bin | absolute   |          1     |                    1     | 2.0088e-12 |  3.621e-09 | 4.8116e-09 |  3.6436e-09 |  1.1194e-09 |           1.9045e-12 |          2072.4  |          2342.3  |          2440.4  |              0.47672 |
| stackrt_cli_ideal_linear  | de_rand1bin | absolute   |          1     |                    0.995 | 0.0012833  |  0.089223  | 0.05515    |  0.04315    |  0.086592   |           0.0006778  |          2152.4  |          2395.4  |          2557.3  |              0.46422 |
| stackrt_cli_ideal_linear  | direct      | absolute   |          1     |                    0.3   | 0.62058    |  8.1919    | 6.8914     |  7.8163     |  7.4033     |           0.14688    |          2066.4  |          2825.4  |          3510.9  |              0.46977 |
| stackrt_cli_ideal_linear  | fft_hybrid  | absolute   |          1     |                    0.01  | 1.4965     |  9.7665    | 8.3438     |  8.2315     |  9.6516     |           0.26154    |           895.45 |          1653.4  |          1918.9  |              1.0854  |
| stackrt_cli_ideal_linear  | local       | absolute   |          1     |                    0.05  | 1.435      |  8.6767    | 9.6096     |  8.9346     |  9.2435     |           0.23252    |           375.53 |           779    |          1217.2  |              2.5059  |
| stackrt_cli_ideal_linear  | sobol       | absolute   |          0.985 |                    0.35  | 0.37431    |  7.5078    | 6.3411     |  6.7957     |  6.7377     |           0.12174    |          3034.9  |          4064.8  |          4393.3  |              0.3373  |
| stackrt_cli_noisy_linear  | cmaes       | absolute   |          1     |                    0.89  | 0.067174   |  4.0209    | 4.4199     |  3.5913     |  1.7218     |           0.021738   |          1796.8  |          2110.8  |          2287.8  |              0.54624 |
| stackrt_cli_noisy_linear  | cmaes       | tracking   |          1     |                    1     | 0.0018804  |  4.3605    | 4.2895     |  0.21922    |  0.17398    |           0.0011297  |           326.15 |           449.39 |           494.73 |              3.0169  |
| stackrt_cli_noisy_linear  | de_best1bin | absolute   |          0.995 |                    1     | 0.0011356  |  3.2076    | 3.3906     |  2.6168     |  0.46809    |           0.0010512  |          2046.3  |          2274.1  |          2518.7  |              0.48498 |
| stackrt_cli_noisy_linear  | de_best1bin | tracking   |          1     |                    1     | 0.001879   |  4.3634    | 4.2894     |  0.22159    |  0.1743     |           0.0011297  |           318.49 |           442.18 |           493.42 |              3.0431  |
| stackrt_cli_noisy_linear  | de_rand1bin | absolute   |          1     |                    0.995 | 0.0028335  |  3.2355    | 3.4325     |  2.7183     |  0.5432     |           0.0014825  |          2083.4  |          2363.7  |          2544.5  |              0.47539 |
| stackrt_cli_noisy_linear  | de_rand1bin | tracking   |          1     |                    1     | 0.0018811  |  4.3624    | 4.2967     |  0.21384    |  0.17366    |           0.0011297  |           324.78 |           442.84 |           520.62 |              2.9974  |
| stackrt_cli_noisy_linear  | direct      | absolute   |          1     |                    0.29  | 0.66518    |  8.7348    | 7.5493     |  8.0637     |  7.6601     |           0.14967    |          2059.6  |          2675.5  |          3024.6  |              0.47675 |
| stackrt_cli_noisy_linear  | direct      | tracking   |          1     |                    1     | 0.23201    |  3.4445    | 8.2085     |  0.09126    | 17.222      |           0.13899    |           266.83 |           385.36 |           526.56 |              3.55    |
| stackrt_cli_noisy_linear  | fft_hybrid  | absolute   |          1     |                    0.02  | 1.4454     |  9.3096    | 8.5557     |  8.0744     |  9.8454     |           0.26014    |           904.39 |          1688.1  |          1955.7  |              1.0671  |
| stackrt_cli_noisy_linear  | fft_hybrid  | tracking   |          0.99  |                    0     | 1.5675     |  3.7396    | 8.4016     |  1.6891     |  6.7227     |           0.26175    |           315.21 |           782.62 |          1495.9  |              2.7011  |
| stackrt_cli_noisy_linear  | local       | absolute   |          1     |                    0.06  | 1.4745     |  8.9104    | 9.1447     |  8.5706     |  9.177      |           0.23271    |           362.52 |           634.78 |          1234.5  |              2.7143  |
| stackrt_cli_noisy_linear  | local       | tracking   |          1     |                    1     | 0.23201    |  3.4445    | 8.2085     |  0.09126    | 17.222      |           0.13899    |           256.97 |           381.46 |           504.54 |              3.839   |
| stackrt_cli_noisy_linear  | sobol       | absolute   |          0.97  |                    0.355 | 0.3569     |  8.593     | 7.6548     |  7.5441     |  7.1077     |           0.12091    |          2800.8  |          3625.1  |          4086    |              0.36542 |
| stackrt_cli_noisy_linear  | sobol       | tracking   |          1     |                    0.5   | 0.18136    | 10.458     | 7.5475     | 10.057      |  8.6976     |           0.044517   |           227.99 |           370.7  |           453.75 |              4.1601  |
| stackrt_cli_noisy_soft_l1 | cmaes       | absolute   |          0.995 |                    0.875 | 0.085922   |  4.0732    | 4.2355     |  3.4421     |  1.5908     |           0.024859   |          2056.9  |          2486.2  |          2801.9  |              0.47937 |
| stackrt_cli_noisy_soft_l1 | cmaes       | tracking   |          1     |                    0.5   | 0.42451    |  8.906     | 7.2569     |  7.6732     |  7.0352     |           0.12657    |           352.29 |           534.78 |           640.07 |              3.4497  |
| stackrt_cli_noisy_soft_l1 | de_best1bin | absolute   |          1     |                    1     | 0.0011396  |  3.1968    | 3.3683     |  2.6353     |  0.47489    |           0.0010504  |          2298.9  |          2653    |          2824.9  |              0.43316 |
| stackrt_cli_noisy_soft_l1 | de_best1bin | tracking   |          1     |                    1     | 0.0018585  |  4.3781    | 4.3217     |  0.19695    |  0.17034    |           0.0011308  |           538.51 |           817.02 |           942.72 |              1.7586  |
| stackrt_cli_noisy_soft_l1 | de_rand1bin | absolute   |          0.995 |                    0.995 | 0.0028273  |  3.2259    | 3.366      |  2.6872     |  0.54719    |           0.001482   |          2360.4  |          2633.5  |          2777.1  |              0.42359 |
| stackrt_cli_noisy_soft_l1 | de_rand1bin | tracking   |          1     |                    1     | 0.0018594  |  4.3798    | 4.3199     |  0.19861    |  0.17088    |           0.0011308  |           539.09 |           818.1  |           926.04 |              1.7595  |
| stackrt_cli_noisy_soft_l1 | direct      | absolute   |          0.98  |                    0.31  | 0.62023    |  8.5722    | 7.4751     |  7.9467     |  7.2234     |           0.14542    |          2039.1  |          3063.1  |          3417.2  |              0.46717 |
| stackrt_cli_noisy_soft_l1 | direct      | tracking   |          1     |                    1     | 0.23325    |  3.4445    | 8.2085     |  0.09126    | 17.222      |           0.13928    |           203.11 |           387.78 |           463.67 |              4.1645  |
| stackrt_cli_noisy_soft_l1 | fft_hybrid  | absolute   |          0.98  |                    0     | 1.4201     |  9.3085    | 8.6837     |  6.792      |  9.0537     |           0.26154    |           870.62 |          2174.2  |          2381.5  |              0.98296 |
| stackrt_cli_noisy_soft_l1 | fft_hybrid  | tracking   |          0.98  |                    0     | 1.7054     |  8.838     | 9.201      |  8.479      | 16.69       |           0.2626     |           181.31 |          1061.3  |          1726.4  |              3.7514  |
| stackrt_cli_noisy_soft_l1 | local       | absolute   |          0.98  |                    0.06  | 1.5689     |  8.8054    | 9.2861     |  8.892      |  8.9985     |           0.23719    |           264.95 |           947.91 |          1707.7  |              2.821   |
| stackrt_cli_noisy_soft_l1 | local       | tracking   |          1     |                    1     | 0.23325    |  3.4445    | 8.2085     |  0.09126    | 17.222      |           0.13928    |           198.96 |           397.32 |           438.64 |              4.5553  |
| stackrt_cli_noisy_soft_l1 | sobol       | absolute   |          0.75  |                    0.35  | 0.36753    |  8.8589    | 7.5092     |  7.7508     |  7.0159     |           0.12253    |          2766.6  |          3547.2  |          3936.6  |              0.37    |
| stackrt_cli_noisy_soft_l1 | sobol       | tracking   |          0.995 |                    0.5   | 0.2961     |  9.9785    | 9.4532     |  9.9783     | 17.107      |           0.11379    |           180.2  |           335.22 |          1808.2  |              4.2681  |

## 12. 延迟与吞吐率

All P50/P95/P99 values exceed 10 ms, so the current implementation does not reach 100 Hz. The lowest P50 is 180.203 ms (sobol, tracking), or 18.0 times the 10 ms frame budget.

## 13. 首帧绝对反演时间

| condition                 | algorithm   | run_mode   |   total_online_ms |
|:--------------------------|:------------|:-----------|------------------:|
| stackrt_cli_ideal_linear  | cmaes       | absolute   |          1763.83  |
| stackrt_cli_ideal_linear  | de_best1bin | absolute   |          2105.28  |
| stackrt_cli_ideal_linear  | de_rand1bin | absolute   |          2158.14  |
| stackrt_cli_ideal_linear  | direct      | absolute   |          1810.85  |
| stackrt_cli_ideal_linear  | fft_hybrid  | absolute   |           550.527 |
| stackrt_cli_ideal_linear  | local       | absolute   |           412.985 |
| stackrt_cli_ideal_linear  | sobol       | absolute   |          3007.53  |
| stackrt_cli_noisy_linear  | cmaes       | absolute   |          1779.92  |
| stackrt_cli_noisy_linear  | cmaes       | tracking   |          1616.82  |
| stackrt_cli_noisy_linear  | de_best1bin | absolute   |          1928.28  |
| stackrt_cli_noisy_linear  | de_best1bin | tracking   |          1955.08  |
| stackrt_cli_noisy_linear  | de_rand1bin | absolute   |          2046.75  |
| stackrt_cli_noisy_linear  | de_rand1bin | tracking   |          2088.3   |
| stackrt_cli_noisy_linear  | direct      | absolute   |          1951.37  |
| stackrt_cli_noisy_linear  | direct      | tracking   |          1851.23  |
| stackrt_cli_noisy_linear  | fft_hybrid  | absolute   |           453.82  |
| stackrt_cli_noisy_linear  | fft_hybrid  | tracking   |           466.541 |
| stackrt_cli_noisy_linear  | local       | absolute   |           381.175 |
| stackrt_cli_noisy_linear  | local       | tracking   |           376.883 |
| stackrt_cli_noisy_linear  | sobol       | absolute   |          2869.56  |
| stackrt_cli_noisy_linear  | sobol       | tracking   |          2736.66  |
| stackrt_cli_noisy_soft_l1 | cmaes       | absolute   |          2061.82  |
| stackrt_cli_noisy_soft_l1 | cmaes       | tracking   |          2829.56  |
| stackrt_cli_noisy_soft_l1 | de_best1bin | absolute   |          2172.11  |
| stackrt_cli_noisy_soft_l1 | de_best1bin | tracking   |          2461.04  |
| stackrt_cli_noisy_soft_l1 | de_rand1bin | absolute   |          2313.1   |
| stackrt_cli_noisy_soft_l1 | de_rand1bin | tracking   |          2262.96  |
| stackrt_cli_noisy_soft_l1 | direct      | absolute   |          1761.09  |
| stackrt_cli_noisy_soft_l1 | direct      | tracking   |          2073.28  |
| stackrt_cli_noisy_soft_l1 | fft_hybrid  | absolute   |           340.951 |
| stackrt_cli_noisy_soft_l1 | fft_hybrid  | tracking   |          1056.36  |
| stackrt_cli_noisy_soft_l1 | local       | absolute   |           388.649 |
| stackrt_cli_noisy_soft_l1 | local       | tracking   |           298.893 |
| stackrt_cli_noisy_soft_l1 | sobol       | absolute   |          3318.33  |
| stackrt_cli_noisy_soft_l1 | sobol       | tracking   |          2809.02  |

## 14. 连续跟踪时间

| condition                 | algorithm   |   tracking_p50_ms |   tracking_p95_ms |
|:--------------------------|:------------|------------------:|------------------:|
| stackrt_cli_noisy_linear  | cmaes       |           326.983 |           438.544 |
| stackrt_cli_noisy_linear  | de_best1bin |           316.946 |           429.349 |
| stackrt_cli_noisy_linear  | de_rand1bin |           323.627 |           431.81  |
| stackrt_cli_noisy_linear  | direct      |           266.807 |           381.978 |
| stackrt_cli_noisy_linear  | fft_hybrid  |           313.124 |           821.375 |
| stackrt_cli_noisy_linear  | local       |           256.836 |           376.834 |
| stackrt_cli_noisy_linear  | sobol       |           235.508 |           419.235 |
| stackrt_cli_noisy_soft_l1 | cmaes       |           293.263 |           747.948 |
| stackrt_cli_noisy_soft_l1 | de_best1bin |           537.801 |           803.374 |
| stackrt_cli_noisy_soft_l1 | de_rand1bin |           538.09  |           815.723 |
| stackrt_cli_noisy_soft_l1 | direct      |           203.012 |           368.642 |
| stackrt_cli_noisy_soft_l1 | fft_hybrid  |           181.797 |           779.456 |
| stackrt_cli_noisy_soft_l1 | local       |           198.677 |           399.499 |
| stackrt_cli_noisy_soft_l1 | sobol       |           180.74  |           329.145 |

## 15. 单核、多核和批量前向

以下微基准使用相同 32 个候选，不计入算法在线计时。四线程 map 在本机快于单线程；当前 NumPy 批量矩阵占用较大且反而更慢，正式部署不应直接启用该批量路径。

| backend                          |   elapsed_ms |   candidates_per_second |   max_abs_vs_reference |
|:---------------------------------|-------------:|------------------------:|-----------------------:|
| numpy_vectorized_batch           |     228.424  |                 140.837 |                      0 |
| scipy_workers_style_thread_map_4 |      44.4815 |                 721.91  |                      0 |
| single_thread_loop               |     102.399  |                 312.696 |                      0 |
| uncached_model_per_candidate     |     115.676  |                 279.386 |                      0 |

## 16. 速度优化前后

代码已预计算材料、frequency、phase wavelength 和 k0，并使用变量投影消除强度 scale/offset。微基准同时保留 `uncached_model_per_candidate` 与缓存单线程结果；在 6501 点和 32 候选规模下，模型构造不是主要瓶颈，局部有限差分调用和 Python 层优化迭代才是主要成本。

## 17. 100 Hz 可行性

- P50 < 10 ms：否。
- P95 < 10 ms：否。
- P99 < 10 ms：否。
- 首帧绝对盲反演达到 100 Hz：否。
- 连续跟踪达到 100 Hz：否。

The lowest P50 is 18.0 times the 100 Hz frame budget; accurate global reacquisition is slower. Further work requires analytic/automatic-differentiation Jacobians, a compiled TMM kernel, fewer per-frame fit variables, and separate reacquisition/tracking paths.

## 18. 推荐部署路线

当前 final 证据支持两级方案：失锁时先用 `de_best1bin` 重捕获，锁定后只使用上一帧局部跟踪。FFT 多候选是有物理依据的后续优化方向，但本次命中率不足，尚不能替代 DE。下一步优先修正 FFT 候选评分，并实现解析 Jacobian 或 Numba/JAX 内核，再在真实 StackRT final 数据集上验证。

## 19. 已知限制

- Current real StackRT final data: 100 spectra per set and 2 random seeds. This satisfies the configured 100-sample final scale; broader random seeds and noise models remain future validation work.
- 本机本地Python Interop仍受QProcess IPC限制，因此真实数据通过官方CLI/LSF路径生成。
- final 全局预算过低，部分算法失败或错误阶次是预期的流程测试现象。
- 四线程 map 不是进程池部署结论，仍需在目标硬件复测。

## 20. 运行与文件

| condition                 | run_dir                                                                                                                                                      |   npz_read_ms |   cold_start_ms |   disk_output_ms | dataset                                                                                                                                                                            | generator   |
|:--------------------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------:|----------------:|-----------------:|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:------------|
| stackrt_cli_ideal_linear  | D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu\work\04_results_and_datasets\high_speed_static_spectral_inversion_v1\benchmark_runs\20260722_000340 |       29.1695 |          0.5427 |          3200.29 | D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu\work\04_results_and_datasets\high_speed_static_spectral_inversion_v1\datasets\static_stackrt_cli_ideal_final.npz          | StackRT_CLI |
| stackrt_cli_noisy_linear  | D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu\work\04_results_and_datasets\high_speed_static_spectral_inversion_v1\benchmark_runs\20260722_004420 |       26.9481 |          0.4917 |          3206.97 | D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu\work\04_results_and_datasets\high_speed_static_spectral_inversion_v1\datasets\static_stackrt_cli_noisy_final.npz          | StackRT_CLI |
| stackrt_cli_noisy_soft_l1 | D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu\work\04_results_and_datasets\high_speed_static_spectral_inversion_v1\benchmark_runs\20260722_012747 |       30.7606 |          0.6004 |          3232.64 | D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu\work\04_results_and_datasets\high_speed_static_spectral_inversion_v1\datasets\static_stackrt_cli_noisy_final.npz          | StackRT_CLI |
| stackrt_cli_noisy_linear  | D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu\work\04_results_and_datasets\high_speed_static_spectral_inversion_v1\benchmark_runs\20260722_013512 |       26.6064 |          0.6846 |          3103.56 | D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu\work\04_results_and_datasets\high_speed_static_spectral_inversion_v1\datasets\static_stackrt_cli_noisy_tracking_final.npz | StackRT_CLI |
| stackrt_cli_noisy_soft_l1 | D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu\work\04_results_and_datasets\high_speed_static_spectral_inversion_v1\benchmark_runs\20260722_014342 |       26.4871 |          0.5768 |          3241.64 | D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu\work\04_results_and_datasets\high_speed_static_spectral_inversion_v1\datasets\static_stackrt_cli_noisy_tracking_final.npz | StackRT_CLI |

## 21. 完整命令

```powershell
python src\validate_project.py --config config_final.json --stackrt --stackrt-count 10
python src\generate_static_dataset.py --config config_final.json --backend stackrt-cli --noise-level ideal --trajectory random --output datasets\static_stackrt_cli_ideal_final.npz
python src\generate_static_dataset.py --config config_final.json --backend stackrt-cli --noise-level noisy --trajectory random --output datasets\static_stackrt_cli_noisy_final.npz
python src\generate_static_dataset.py --config config_final.json --backend stackrt-cli --noise-level noisy --trajectory tracking --output datasets\static_stackrt_cli_noisy_tracking_final.npz
python src\run_all_benchmarks.py --config config_final.json --dataset datasets\static_stackrt_cli_ideal_final.npz --loss linear --modes absolute
python src\run_all_benchmarks.py --config config_final.json --dataset datasets\static_stackrt_cli_noisy_final.npz --loss linear --modes absolute
python src\run_all_benchmarks.py --config config_final.json --dataset datasets\static_stackrt_cli_noisy_final.npz --loss soft_l1 --modes absolute
python src\run_all_benchmarks.py --config config_final.json --dataset datasets\static_stackrt_cli_noisy_tracking_final.npz --loss linear --modes tracking
python src\run_all_benchmarks.py --config config_final.json --dataset datasets\static_stackrt_cli_noisy_tracking_final.npz --loss soft_l1 --modes tracking
```
