# 405–905 nm 光机 v2 复现

在仓库根目录用 PowerShell 和指定 Python 执行。单线程 BLAS、归档 Optiland 0.6.1 路径、Numba 与图形缓存通过脚本锁定，缓存置于系统临时目录。完整命令及 UTC 在结果目录 execution_logs 中。

    $py = 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe'
    $d = 'work/02_analysis_code/visnir_405_905_optiland_3d_20261225_v2'
    $env:PYTHONUTF8 = '1'
    $env:OMP_NUM_THREADS = $env:OPENBLAS_NUM_THREADS = $env:MKL_NUM_THREADS = '1'
    & $py -B "$d/runtime_lock.py" before
    & $py -B "$d/runtime_lock.py" spectral_audit.py
    & $py -B "$d/runtime_lock.py" laser_combiner_3d.py
    & $py -B "$d/runtime_lock.py" run_m1_m2_m3.py
    & $py -B "$d/runtime_lock.py" run_m4_m5_m6.py
    & $py -B "$d/runtime_lock.py" build_contract.py
    & $py -B "$d/runtime_lock.py" run_layer2_gate.py 4b --thermal
    & $py -B "$d/runtime_lock.py" run_layer2_gate.py 5a --thermal
    & $py -B "$d/runtime_lock.py" dependency_probe.py optics
    & $py -B "$d/runtime_lock.py" dependency_probe.py stage
    & $py -B "$d/runtime_lock.py" score_film_redline.py
    & $py -B "$d/runtime_lock.py" check_contract.py
    & $py -B "$d/runtime_lock.py" make_figures.py
    & $py -B "$d/runtime_lock.py" retry_thermal_fit.py
    & $py -B "$d/runtime_lock.py" write_results.py
    & $py -B "$d/seal_manifest.py"
    & $py -B "$d/verify_readonly.py"

5a 的差温也可用不重叠的六个进程运行。每个机制 air_only、etalon_only、both 分别执行 run_layer2_gate.py 5a --thermal-slice <机制> <-1 或 1>，其余步骤一致。当前归档采用分片，并保存行式和共用光谱投影在探针温度的等价结果。

生产流程从空结果目录开始，每一步检查退出码。只有一套生产档案可用同一目录执行一次封存。验真只调用最后一行，审计钩子阻止写盘及调用子进程。

M4、合束及主机 Sobol 从 20261225 派生，独立批次具体种子见源码。共同光线色散的种子仅依赖芯号。两路线的功率和权重归一使用 Stage B 冻结观察档，参考面定义、ROI/芯映射与有效域见 v2 传递 JSON。生产输出在 work/04_results_and_datasets/visnir_405_905_optiland_3d_20261225_v2/。
