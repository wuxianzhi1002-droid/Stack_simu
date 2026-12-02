# V10 GPU 加速：Phase 0 / Phase 1

## 范围保护

当前只实现 strict TMM：

- 正式 ../tmm_joint_inversion_v10.py 不修改；
- CPU backend 直接调用正式 V10 的 tmm_reflectance；
- CuPy backend 输出 R(B, wavelength)，使用 float64/complex128；
- 不实现 ILS、Jacobian、JAX、自动微分、多 GPU、GPU 优化器或 GPU 全局搜索；
- 数值计算只能由 gpu_5090 分区内的 run_phase1_gpu.sh 执行；
- 登录节点的 setup、submit、status、result、cancel 不运行 reference replay、
  benchmark 或仿真。

## 自动化入口

首次上传后，如果脚本还没有执行权限，运行一次：

    bash cluster.sh setup

setup 会设置其他脚本的执行权限。以后统一使用：

    ./cluster.sh setup
    ./cluster.sh submit
    ./cluster.sh status
    ./cluster.sh result
    ./cluster.sh cancel

各命令职责：

- setup：登录节点创建/检查 tmm5090，安装依赖，只做文件与 import 检查；
- submit：执行 sbatch --gpus=1 -p gpu_5090 ./run_phase1_gpu.sh；
- status：调用 parajobs，并显示当前 JOBID 日志最后 30 行；
- result：合并机器信息、GPU benchmark 与现有 CPU baseline；
- cancel：取消 last_job_id.txt 中记录的作业并调用 parajobs 确认。

## 文件结构

    gpu_acc/
      cluster.sh
      setup_cluster_env.sh
      submit_phase1.sh
      run_phase1_gpu.sh
      cluster_status.sh
      collect_phase1_result.sh
      cancel_last_job.sh
      requirements-cuda12x.txt
      last_job_id.txt                       # 首次 submit 后生成
      cluster_runs/
        JOBID/
          submission.txt
          hostname.txt
          nvidia-smi.txt
          machine_info.json
          reference_validation.log
          phase1_benchmark.json
          benchmark_console.json
          phase1_result.json
          phase1_result_summary.md
          result_validation.json
          stdout.log
          stderr.log
          exit_code.txt
      v10_gpu/
        backend/
          base.py
          numpy_backend.py
          cupy_backend.py
          v10_source.py
        cpu_reference/
          forward_reference.npz
          reference_manifest.json
          cpu_benchmark.json
        cluster_machine_info.py
        cluster_report.py
        reference.py
        validate_reference.py
        benchmark_forward.py
        tests/test_phase1.py

## 集群环境

固定设置：

    partition: gpu_5090
    GPU request: --gpus=1
    CUDA: 从 module -t avail 自动选择 CUDA 12.8 对应模块
    Miniforge priority:
      miniforge3/26.3.2-3
      miniforge3/26.1
      miniforge3/25.11.0-1
    Conda environment: tmm5090
    Python: 3.11

如果当前 shell 已存在 conda，脚本直接使用；否则按上述优先级探测 Miniforge3。\n登录节点允许联网，因此依赖安装由 setup 完成。GPU 节点不执行 pip/conda 安装，
只加载已经准备好的 tmm5090 环境。

## Phase 1 作业行为

run_phase1_gpu.sh 拒绝直接运行，并检查：

- 必须存在 SLURM_JOB_ID；
- 分区必须为 gpu_5090；
- CuPy 必须只看到一张已分配 GPU；
- CPU reference 与现有 CPU benchmark 必须存在。

计算节点依次执行：

1. 记录 hostname、nvidia-smi、GPU/驱动/CUDA/CuPy/Python；
2. 重放冻结的 CPU reference；
3. 执行 CPU/GPU strict TMM 数值闭环；
4. benchmark B=1、7、13、32、64；
5. 生成 machine-readable JSON 和 Markdown summary；
6. 验收失败时以非零状态退出。

验收条件：

    RMSE <= 1e-10
    max abs <= 1e-8
    NaN/Inf = 0
    CuPy visible GPU count = 1
    Slurm partition = gpu_5090

所有作业日志和结果位于 cluster_runs/JOBID/。流程不会自动开始 Phase 2。
