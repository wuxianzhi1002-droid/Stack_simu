# Michelson 阶段二 GPU 复现与运行记录

工作区根为 STACK_simu，原CPU模型及冻结输入不变。主技能路径 `C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation/SKILL.md`；应用于非反演单GPU前向仿真，不执行优化或释放资源。

2026-11-25：指定云主机 `GPU-cloud4090`（严格已知主机密钥），持久盘UUID `f6a39a1f-2c71-43c1-af42-23c865183f5d`，GPU `GPU-bccc87f0-7909-edcf-5855-2c46c541b0eb`，驱动525.105.17；工作根 `/mnt/stack_simu_data/STACK_simu/michelson_5roi_gpu_20261125_v1`。既存环境 Python3.10、CuPy13.6、cuFINUFFT2.5.1、complex128/float64。输入93场哈希见本地 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/freeze_01/manifest.json` 与 `remote_input_audit_01`。

`gpu_numerics_new_instance_v1.py` 经 `run_new_instance_smoke_v1.sh` 在 tmux `m5roi_new_instance_smoke_01` 运行，远程 `output/new_instance_smoke_01/report.json`：ZoomFFT相对误差2.373e-14，NUFFT相对误差2.293e-12，进程退出0，种子20261125，合成数值门不代替物理验证。代表 CPU/GPU 四模式×双偏振 13路径Gram/参考相对L2最大2.848e-10，详见本地 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/gram_cpu_gpu_audit_01/report.json`；代表模式q=0.006→0.008改变有限，其他模式和鬼像仍为限制。

`gpu_production_controller_v1.py` 无随机数，在远端持久单tmux会话 `m5roi_gpu_fullband_01` 运行：

```
export PROJECT_ROOT=/mnt/stack_simu_data/STACK_simu/michelson_5roi_gpu_20261125_v1
cd "$PROJECT_ROOT"
/mnt/stack_simu_data/STACK_simu/commercial_optical_train_cloud_20261020_v5/.venv_gpu_v2/bin/python -B -u work/02_analysis_code/michelson_5roi_gpu_20261125_v1/gpu_production_controller_v1.py
```

日志 `logs/gpu_fullband_production_01.log`、退出码 `logs/gpu_fullband_production_01.exit`（完成后），模式输出/检查点和带锁账本 `output/gpu_fullband_01/`，每波长 Jones 在 `work/04_results_and_datasets/michelson_5roi_20261124_v1/gpu_prod_jones_*`。每个模式包含双偏振与13路径样品Gram及PEC参考，扫描从5/9/17/33节点自适应；误差以该样品或参考对应臂A归一，限值1e-3，失败模式隔离并保留。控制器 manifest 哈希验证后允许继续，不能与现有会话重复运行；每个源场、检查点自带哈希。当前P0 16mm窗、q<=0.006数值截断、13mm主镜数值瞳、不含鬼像，不能宣称真实硬件。原上游OAP及GH未收敛不重跑。

199nm两模式先导在同生产目录保存，24.68s（含10.21s Jones），正式执行自动核验复用；全程ETA随自适应情况变化。`gpu_aggregate_node_v1.py` 已完成199、200nm局部汇总控制，完整连续谱/FFT任务尚未完成。GPU生产输出完成后须全数回收、验模式/偏振及哈希、验证聚合和谱间相位，并给出效率、鬼像、绝对SNR边界。不得删除失败记录或覆盖旧检查点。


## 阶段二下游局部控制

`gpu_aggregate_node_v1.py` 现已实际在远程对199、200nm各25模式×2偏振运行，输出 `output/aggregate_199_control_01`、`output/aggregate_200_control_01`，本地回收同名结果。各模式5/9/17/33节点以三次样条插值到33个共同OPD点，未覆盖各模式原始节点及检查；加权去相位闭合各为1.88e-15、8.98e-15。`audit_aggregate_cpu_v1.py` 从回收的199nm全部模式检查点独立用CPU求各通道样品/参考功率及复交叉、再与GPU汇总比，最大差/对应通道臂A 2.51e-15；仅验证加权、相位及同一插值方法，不验证节点间真实误差或全带。执行：仓库 `work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/02_analysis_code/michelson_5roi_gpu_20261125_v1/audit_aggregate_cpu_v1.py`；输出 `aggregate_cpu_audit_199_01/report.json`，不覆盖已有输出。

`gpu_spectral_integration_audit_v1.py` 与 `run_spectral_integration_audit_v1.sh` 对合成五通道平滑谱进行62.5与31.25 m^-1频率网格比较、裁至相同±8mm和独立选点直接积分；最大样品干涉图差/峰值6.20e-15，细网格直接积分差/峰值3.20e-14，恢复比值最大绝对差5.38e-12（仅参考谱大于峰值1e-4区间）。输出 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/spectral_integration_synthetic_01/`。这是算法合成控制，绝不替代真实五路谱的独立频率积分及波长留出检查，后两项仍未完成。


## 2026-11-25 下游批处理和真实深紫外局部控制

`cpu_aggregate_node_v1.py` 是已有GPU聚合公式的CPU实现；远端199nm 50项结果对 GPU 各数组最大相对差 3.63e-17（极小矩阵项的范数差及相位参见数据），本地独立逐模式直接求和差/各通道臂A ≤2.51e-15。`cpu_batch_aggregate_v1.py` 单次扫描93个冻结元数据，缺模式记pending、完成者检查50项及哈希后聚合、已有结果验证后复用，不调用GPU；生产结束后可在已有远程根目录执行：

```
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /mnt/stack_simu_data/STACK_simu/commercial_optical_train_cloud_20261020_v5/.venv_gpu_v2/bin/python -B -u work/02_analysis_code/michelson_5roi_gpu_20261125_v1/cpu_batch_aggregate_v1.py
```

该脚本不会持续等待；检查 `output/aggregate_cpu_fullband_01/ledger.jsonl` 的93项，存在failed或pending不得进入全带恢复，重复执行会复核已生成节点。`collect_gpu_results_v3.py --aggregate-only` 从已完成聚合逐节点收取并检查哈希；`collect_gpu_wave_archives_v1.py` 每波长一次SSH归档原始25模式，并在tar内检查50个偏振检查点哈希和扫描门。两者都可选 `--wavelength 199` 等测试、不覆盖已有文件；199nm单波长实测成功。无参数会遍历全部93波长；连接失败/未完成会列为失败，保留结果和未完成片段。使用原严格SSH配置，不修改主机。

`holdout_201_cpu_v3.py` 用199、200、204、209nm四个聚合实际节点预测独立201.113nm，分别按各芯样品或参考臂A归一输出功率和33位置交叉误差；样品臂A/PEC臂A比值最大绝对差 **4.79372e-4**，未通过旧`2e-5`比值门。样品臂B最大差/样品臂A **0.006559**、参考复交叉最大差/参考臂A **0.002050**。属于局部四邻点控制；全带85支撑节点重做8留出后才有全带误差证据。结果 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/holdout_201_local_02/`。

`uv_local_fts_recovery_v4.py` 和 `v5.py` 使用相同实际节点、冻结 `instrument.npz` 的名义 `electron_weight`（仅在已保存支持内插值、按峰值归一），对比200nm硬切与199.854027nm守护支持；报告200–204nm，两者长波均在209nm硬截，是**局部**控制。±8mm、80nm OPD、2x/4x波数网格，直接选点积分和独立PEC参考；结果 `uv_local_fts_recovery_04/`、`uv_local_fts_recovery_05/` 及 `uv_boundary_compare_01/`。硬切时五芯恢复谱最大2x/4x差/报告带峰约0.1033（样品）/0.1125（参考），最大幅度比绝对差0.000981；加入支持后分别0.0002113/0.0002288和0.00003831，边缘显著改善但未关闭谱间留出问题。`uv_local_fts_recovery_v1.py` 把直接积分绝对误差误标为相对误差，保留失败标签；v2修复归一。v3测试2x/4x、v4/v5使用名义权重。图表 `uv_boundary_compare_01/uv_boundary_grid_comparison.png` 已目检。

`fullband_recovery_gpu_v2.py` / `run_fullband_recovery_v1.sh` 是未来全带CuPy恢复候选：强制93节点哈希、8个真实留出、正功率及非负干涉图检查，名义权重严格限制在199.854027–600.146027nm支持，选`--boundary hard`或`guard`，两种积分边界独立结果；使用33个共同慢OPD点、2x/4x波数积分、选点直接和、200001点扫描及独立PEC复谱相位投影与参考阈值掩膜。不能在生产GPU上另行运行；它仅完成语法检查及同源NumPy局部控制，**尚未做GPU运行/CPU对照或全93节点验证**。CPU同算法 `fullband_recovery_cpu_control_v2.py` 已对真实深紫外5节点+独立留出执行（结果 `fullband_recovery_cpu_control_02/`），局部直接积分差/AC峰≤2.36e-13；`plot_recovery_v1.py` 和 `evaluate_quality_v1.py` 已对局部/故意缺节点数据运行，质量程序正确列出88个缺节点而不宣布通过。该CPU控制不赋予GPU版本通过。

生产结束后先仅在指定单GPU上运行 `fullband_recovery_gpu_control_v1.py` / `run_recovery_gpu_control_v1.sh`，输入 `output/aggregate_cpu_fullband_01`、输出新唯一目录、`--boundary guard`，回收与本地CPU控制 `fullband_recovery_cpu_control_02` 以 `compare_recovery_backends_v1.py` 按每数组比较。只有对照通过、全部节点及哈希完整后才可运行GPU全带 `run_fullband_recovery_v1.sh --nodes output/aggregate_cpu_fullband_01 --output output/<新唯一目录> --boundary guard`；再用新的输出目录做hard对照。用 `plot_recovery_v1.py --input <结果目录> --output <新图目录>` 和 `evaluate_quality_v1.py --nodes <节点目录> --recovery <结果目录> --output <新验收目录>`；不能将频率网格误差或8留出失败忽略。PEC相位校准是样品FFT投影到同一芯独立PEC FFT相位，再除以PEC功率；参考低于峰值1e-3掩膜。实际光源、镀膜、导模及绝对SNR仍未知。完整93节点及真实GPU后处理未执行，不得声称本阶段已完成。


## 生产后自动依赖作业（2026-11-25）

远端当前唯一生产 `m5roi_gpu_fullband_01`；独立依赖等待会话 `m5roi_postdep_05`，实际脚本 `postproduction_dependency_v6.py`，SHA-256 `9bf959a07d370e3d5e3082251f00c0d42001ee2ce7c964b445650b2796d03ce6`。完整远端根 `/mnt/stack_simu_data/STACK_simu/michelson_5roi_gpu_20261125_v1/`，实时状态 `output/postproduction_dependency_01/state.json`，依赖哈希 `output/postproduction_dependency_01/dependency_manifest_v6.json`，事件 `output/postproduction_dependency_01/events.jsonl`，stdout `logs/postproduction_dependency_05.log`，退出码 `logs/postproduction_dependency_05.exit`（退出后才有）；阶段独立日志、锁和done哈希均在 `output/postproduction_dependency_01/`。本地 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/postproduction_setup_03/` 是启动时WAITING快照，不是实时状态。

等待期间每120秒读取生产账本；只有93波长正式控制器启动之后的`controller_finished`、对应退出码0、生产锁释放且 `nvidia-smi`无其他GPU进程才继续。先逐一核验93冻结波长、25×2完整模式、原输入和检查点哈希、13×13数据形状/有限性、自适应5/9/17/33和低秩/扫描门；高P0边缘功率只记录为限制，不当作收敛。再依次做既存5节点CPU/GPU对照（每数组最大差/峰≤1e-5）、CPU全部节点汇总并再次核查每个聚合的50源检查点哈希、hard和guard各自2x/4x频率积分/直接对照/8留出、SVG五路谱及干涉图、质量台账。硬切和守护都各有独立目录；只在既定范围内使用名义源/QE，独立PEC参考提供复谱相位，不叠加旧高斯ILS。SVG不依赖Matplotlib，因该GPU环境未安装Matplotlib；SVG输出由已保存数组生成。状态为 FINISHED 时仍需检查每边界classification；留出或频率比值对照不满足2e-5、或直接积分误差/AC峰≥1e-5时明确标为 `ENGINEERING_CANDIDATE_WITH_UNPASSED_CHECKS`；即使这些局部检查通过也只标 `ENGINEERING_CANDIDATE_REVIEW_REQUIRED`。上游窗口/GH未收敛、鬼像、q截断、真实镀膜/光纤及绝对SNR的限制不变。

产出依次为 `output/postproduction_dependency_01/cpu_control/`、`gpu_control/`、`backend_compare/`、`aggregate_complete.json`、`recovery_hard/`、`recovery_guard/`、`figures_hard/`、`figures_guard/`、`quality_hard/` 和 `quality_guard/`，完整原始节点仍在 `output/gpu_fullband_01/`，聚合节点在 `output/aggregate_cpu_fullband_01/`。生产/依赖任一关键门失败或阶段命令异常时为 `STOPPED_REVIEW_REQUIRED`，记录错误、阶段日志及保留输出；不会跳过缺节点或把不合格结果标通过。可先核对状态、tmux和锁，已退出且失败原因处理后，以 **新的日志文件** 在远端根中执行 `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 <现有GPU虚拟环境>/bin/python -B -u work/02_analysis_code/michelson_5roi_gpu_20261125_v1/postproduction_dependency_v6.py --resume`；已有完成阶段复查报告及data哈希。若存在未完成阶段输出目录，不自动覆盖或删除，须先人工核验并以新版本/新路径处理。不要同时启动第二个依赖实例。用户授权仅使用现有资源，任务不关机、不释放GPU。

逻辑自检确认先导`controller_finished`不能触发后处理；`--check-once`在真实生产进行时为WAITING。199nm实际50模式/偏振的检查点形状、哈希、SVD及5/9点扫描门通过。v2–v5分别在自身WAITING期间停止并保留日志，以加固账本末尾、聚合源哈希、依赖哈希及状态分类；没有停止生产。v6已启动且仅生产Python占用GPU。小带CPU控制和SVG逻辑已运行；v6完整生产后链与小带GPU对照**尚未执行**，这不是全带结果或GPU后处理已验证的声明。


## 原始谱导出准备（生产计算后）

`export_raw_spectrum_gpu_v1.py` 可在93节点聚合完成和GPU可用时，以0.002nm步长从去载波Gram恢复样品/PEC臂A、ZPD臂B、ZPD复交叉及样品/PEC臂A比值；导出不含FTS FFT或旧高斯ILS，源/QE按已保存名义电子权重归一，不代表绝对功率。先以 `raw_spectrum_gpu_control_v1.py` / `run_raw_spectrum_gpu_control_v1.sh` 使用已聚合的199、200、201.113、204、209nm和新目录做GPU小带控制，再与已保存的 `raw_spectrum_cpu_control_01/` 比较；CPU控制 `raw_spectrum_cpu_control_v1.py` 已执行成功。只有GPU同输入控制通过后才以 `run_export_raw_spectrum_v1.sh --nodes output/aggregate_cpu_fullband_01 --output output/<新唯一目录>` 生成全带结果；全部控制和正式导出目前尚未运行GPU。避免与现有生产和依赖后处理争抢GPU。


## 2026-11-25 阶段二执行、回收与验收

生产 `m5roi_gpu_fullband_01` 完成93/93个波长、2325双偏振模式，无失败，退出0；依赖v6在聚合后因变量 `nodes` 被列表覆盖而在恢复入口报TypeError，日志 `postproduction_final_01/postproduction_dependency_05.log` 留存。修复为 `postproduction_dependency_v7.py`（独立manifest），核验并复用93聚合和小带CPU/GPU控制，未重跑生产；完成hard/guard恢复及质量结果。全带原始臂A/PEC、ZPD臂B/复交叉另由 `export_raw_spectrum_gpu_v1.py` 完成；先用 `raw_spectrum_gpu_control_v1.py` 对5节点200–204nm与CPU同输入对照，所有数组最大差/峰 3.67e-15。`fullband_recovery_grid_4x8x_v1.py` 对guard在同一固定模型做4x/8x频率积分，远端 `output/grid_guard_4x8x_01/`，退出0，原guard的4x数组与本次4x完全一致；代码通过 `run_grid_4x8x_v1.sh --nodes output/aggregate_cpu_fullband_01 --output output/<新唯一目录> --boundary guard` 执行，勿覆盖。

`guard_grid_endpoint_audit_v2.py` 对guard使用全200001点在200000点频率格精确加上最后端点，独立评估比值；也保留奇数FFT格插值的额外误差。`grid_4x8x_region_audit_v1.py` 根据已回收数组输出全带和去边最大/RMS及位置。`plot_stage2_channels_v1.py`、`plot_stage2_interferograms_v1.py` 绘制实际样品/PEC原始和恢复谱与五路扫描；`export_stage2_csv_v2.py` 导出压缩CSV，12位有效数字有舍入，NPZ为完整精度。`final_integrity_manifest_v1.py` 对交付的543个文件生成SHA-256；`write_stage2_report_v1.py` 从实际报告数据写 `wiki/04_Experiments/Michelson_FTS_Stage2_20261125.md`。这些本地脚本从仓库根目录用 `work/06_environment/open_optics_validation_20261001/Scripts/python.exe` 运行；无随机数，脚本拒绝覆盖已存在输出，复现使用新副本/新输出路径。

完整模式 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/collected_wave_archives_01/` 93份tar、每份25模式×2偏振逐检查点验证，清单 `manifest_1795601240037369900.json`；93节点 `.../collected_production_01/nodes/` 及同目录collection manifest。生产逐波长日志189项与远端SHA清单全部匹配，集中在 `.../postproduction_final_01/`；全带恢复、原始谱、图、质量、积分及端点对照同目录。全带留出8点仅201.113nm未通过旧2e-5，最大6.025e-4；guard 2x/4x与4x/8x最大比值差1.368e-4/9.516e-5，主要在599.970nm；原样保留工程候选与失败门，非硬件L3。用户授权未包含关机或释放，本次未改变实例状态。

最终补充回收CPU/GPU恢复小带对照 `postproduction_final_01/cpu_control/`、`gpu_control/` 及原始谱小带对照和全部后处理阶段日志；对应done哈希已匹配。最终报告与数据、93模式归档和本任务完整源码的661项以上最新清单为 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/final_integrity_03/manifest.json`。`write_stage2_report_v2.py` 对应最终清单路径；v1实际生成报告后仅更新过清单路径。

旧未卷积对照 `compare_legacy_raw_receiver_v1.py` 仅读 `collection_20261021_111120/output/fullband_job_stream01/fullband_GH5.npz` 的 raw_sample/raw_reference 与新物理臂A/PEC比值，另存图/数据/两个输入哈希于 `postproduction_final_01/legacy_raw_receiver_comparison_01/`；不同接收器及旧取光回程不完整，不能视作数值验证。`stage2_add_legacy_v1.py` 将该独立对照补入报告。最新完整文件清单 `final_integrity_04/manifest.json`。
