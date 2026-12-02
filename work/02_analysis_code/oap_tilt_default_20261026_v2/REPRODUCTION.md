# TASK_OAP_TILT_DEFAULT_20261026_01 — 独立复现包 v2

## 任务与固定口径

- 一份新 GH5 完整五ROI光谱：生成腔长100 μm，βx=+0.01°、βy=+0.02°，膜厚HSQ/PSS/SOC/TiO₂=30/10/40/40 nm；其余沿用正式GH5基线。
- 反演仍是原七参数M0近似（TMM + 局部楔角 + 均匀圆形ROI，不是完整空间模型），bounds/S_both/搜索预算不变；独立seed 2026102601、2026102602。
- 不把生成值、旧小角度恢复、样品Gram/功率或旧观测作为优化器输入；固定参考校准SHA256=`3e1870f80456ebb79b8b6b439f4a20eca3ba2126b25ede9f88de53593cd064ca`。
- 仅复用93个样品前原生POP场/元数据、GH5源表、固定仪器和参考校准；逐文件记录在`data/native_input_manifest.json`。未使用旧的样品相关数组。

## 目录与云端环境

- 本地代码完整包：`work/02_analysis_code/oap_tilt_default_20261026_v2/`。
- 本地回收目录：`work/04_results_and_datasets/oap_tilt_default_20261026_v2/run_20261026_01/`。
- 云端包根：`/mnt/stack_simu_data/STACK_simu/oap_tilt_default_20261026_v2/`。
- 原生输入只读路径：`/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1/data/`。
- Python环境：`/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/environment/`；实际预检版本Python 3.11.17、NumPy 1.26.4、SciPy 1.17.1、CuPy 13.6.0、FINUFFT 2.5.1、CUFINUFFT 2.5.1。CUFINUFFT需启动脚本设置技能中既有CUDA动态库路径；不升级或改装环境。
- 唯一正式入口：`code/launch_remote.sh run_20261026_01 01`。结果/回执写到`runs/run_20261026_01/`；输出数组在其`output/`，每块运行记录在`block_01/`或`block_02/`。

## Windows PowerShell执行命令

在仓库根目录运行。包首次上传前必须确认云端v2目录不存在；本次阶段执行时目录已确认不存在。

```powershell
scp -F C:\Users\wuxianzhi\paratera_config -r work/02_analysis_code/oap_tilt_default_20261026_v2 GPU-cloud4090:/mnt/stack_simu_data/STACK_simu/
ssh -F C:\Users\wuxianzhi\paratera_config GPU-cloud4090 "cd /mnt/stack_simu_data/STACK_simu/oap_tilt_default_20261026_v2 && sha256sum -c package.sha256 && bash -n code/launch_remote.sh"
ssh -F C:\Users\wuxianzhi\paratera_config GPU-cloud4090 "mkdir -p /mnt/stack_simu_data/STACK_simu/oap_tilt_default_20261026_v2/runs/run_20261026_01/block_01 /mnt/stack_simu_data/STACK_simu/oap_tilt_default_20261026_v2/runs/run_20261026_01/block_02"
ssh -F C:\Users\wuxianzhi\paratera_config GPU-cloud4090 "tmux new-session -d -s oaptilt20261026 'bash /mnt/stack_simu_data/STACK_simu/oap_tilt_default_20261026_v2/code/launch_remote.sh run_20261026_01 01'"
```

块2不得预先启动。仅在块1已经有`launcher.exit_code=75`、`output/continuation.json`为受支持暂停状态、锁释放、目标GPU/盘/源码仍匹配且无相关活动进程后执行：

```powershell
ssh -F C:\Users\wuxianzhi\paratera_config GPU-cloud4090 "tmux new-session -d -s oaptilt20261026b2 'bash /mnt/stack_simu_data/STACK_simu/oap_tilt_default_20261026_v2/code/launch_remote.sh run_20261026_01 02'"
```

每块3300秒软预算、3500秒硬限，最多两个块。若返回未知、硬超时、失败或seed目录不完整，先查回执/现场，不自动重复。新版本修复需另立版本，不改正在运行的包。

## v1问题与v2修复

v1未运行。静态检查发现前向模型的历史模块名`source_bridge`与M0来源审计模块同名；v2由运行时按冻结快照绝对路径载入前向模块，并将M0来源审计模块改名为`m0_provenance_bridge.py`。另外，云端新观测在生成后才存在，不能列入运行前固定观测SHA；v2在run输出中生成`observations_GH5.npz`、`known_GH5.json`及`task_input_manifest.json`，反演前验证三者与全谱、输入场、配置、仪器、固定参考校准及seed的SHA/身份。

## 验证边界

已做本地AST/JSON/包SHA及前向接口/M0来源接口分离测试；云端重新核对身份、环境版本和186个原生文件SHA均通过。尚未启动本任务GPU smoke、93节点空间前向、完整ILS全谱或任何反演。执行成功、数组闭合、holdout门槛和科学有效性分别报告；历史空间采样/窗口资格失败不改判，无噪声结果不代表实验精度。
