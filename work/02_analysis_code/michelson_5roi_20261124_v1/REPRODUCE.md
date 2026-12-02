# 基线与单色控制复现

仓库根目录执行；输出目录必须不存在，避免覆盖历史记录：

```powershell
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/baseline_controls.py
```

Python 环境为本机 Anaconda，NumPy 1.26.4、SciPy 1.13.1；只读取冻结场的元数据和文件哈希。输入目录为 `work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data/`；输出为 `work/04_results_and_datasets/michelson_5roi_20261124_v1/baseline_01/`。不使用随机数。OPD ±8 mm、步长80 nm，200001点，矩形窗；连续频率上的离散余弦和直接求半高根，FFT补零仅用于核对离散傅里叶值，不作为分辨率来源。仅理想标量单色控制，不包含实际波前、色散、孔径或光纤。复现应先改为新的独立输出路径，不覆盖本次输出。

## 单点 RF 返回场接口控制

```powershell
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/rf_control.py
```

该环境 NumPy 1.26.4、SciPy 1.13.1、FINUFFT 2.5.1；使用冻结 bundle 的哈希校验源及 400 nm 映射场、配置与 GH5 中心模式。两偏振分别计算 13 路同模式相干叠加，输出 `work/04_results_and_datasets/michelson_5roi_20261124_v1/rf_control_01/`；仅检查数组有限与接口。其数值是旧模型 RF 返回平面切向场，未经出窗、取光和坐标变换，不能当 P0；不构成全源与全谱仿真。无随机种子。输出路径必须为新路径。

## 回程几何与矢量波场控制（尚未完成）

所有命令在仓库根目录；路径不得覆盖已有输出。直接复现需将代码里的固定输出名改成新的独立路径，或用参数指定不存在的新名称。

```powershell
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/return_geometry_v3.py
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/return_geometry_v4.py
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/verify_geometry_v2.py
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/p0_angular_v1.py --pad 1 --run p0_wave_pad1_01
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/p0_angular_v1.py --pad 2 --run p0_wave_pad2_01
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/p0_angular_v2.py --pad 4 --run p0_wave_pad4_01
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/p0_angular_v3.py --pad 4 --run p0_wave_sparse_pad4_01
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/p0_angular_v3.py --pad 8 --run p0_wave_sparse_pad8_01
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/p0_angular_v4.py --pad 16 --run p0_wave_sparse_pad16_01
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/p0_audit_v1.py
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/p0_pad8_16_audit.py
```

输入为冻结93场元数据及 `rf_control_01/rf_return_central_400nm.npz`；结果均在 `work/04_results_and_datasets/michelson_5roi_20261124_v1/` 下对应运行号。所有计算确定性，无随机数；环境为 NumPy 1.26.4、SciPy 1.13.1、FINUFFT 2.5.1（波场代码）及记录的本机环境。源代码版本与状态记录见 `wiki/05_CodeNotes/Analysis_Code_Function_Index.md` 和项目 TASK_STATE。输出复场尚未取得相干资格。

## 续算执行记录

在仓库根执行；除带 `--run` 的波场入口外，其他入口输出路径固定，需事先在新副本中修改为不存在的独立目录。运行版本源码需随修改另存，禁止覆盖本次记录。基础 Python、NumPy/SciPy 环境与 Optiland 0.6.2、FINUFFT 2.5.1 环境如前。无随机种子。实际参数/输入输出均可从各程序和同名结果 `report.json`/`audit.json` 读回；一级鬼像和主场均需冻结 `rf_control_01` 与原模型元数据。

```powershell
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/angular_stop_study_v1.py
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/optiland_branch_probe_v1.py
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/optiland_michelson_v1.py
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/optiland_michelson_v2.py
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/optiland_michelson_v3.py
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/optiland_audit_v1.py
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/optiland_fullband_audit_v1.py
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/scan_phase_audit_v1.py
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/angle_ils_400_v1.py
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/angle_ils_400_v2.py
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/fiber_incoherent_control_v1.py
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/fiber_incoherent_control_v2.py
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/uncoated_bs_control_v1.py
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/p0_ghost_v1.py --pad 8 --run p0_ghost_pad8_01
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/p0_ghost_main_band_v1.py --pad 4 --run p0_ghost_main_band_pad4_01
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/ghost_band_support_probe.py --pad 4 --run ghost_band_support_probe_01
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/p0_ghost_main_band_v2.py --pad 4 --run p0_ghost_main_band_sparse_pad4_01
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/p0_ghost_main_band_v2.py --pad 8 --run p0_ghost_main_band_sparse_pad8_01
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/p0_ghost_main_band_v3.py --pad 16 --run p0_ghost_main_band_sparse_pad16_01
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/ghost_tail_audit_v1.py
```

## ZoomFFT、反射镜及五圆原型

固定输出目录的代码需在新副本中指定新目录；`--run` 必须指定不存在的运行名。Python环境、依赖、冻结输入和输出均如前；全部确定性、无随机数。结果为局部计算，不是全系统资格。

```powershell
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/zoom_fft_verify_v1.py
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/p0_main_zoom_v1.py --pad 16 --run p0_main_zoom_pad16_01
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/p0_main_zoom_v2.py --pad 16 --run p0_main_zoom2_pad16_01
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/p0_ghost_zoom_v1.py --pad 16 --run p0_ghost_zoom_pad16_01
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/zoom_and_ghost_bounds_v1.py
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/optiland_reflective_relay_v1.py
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/optiland_reflective_relay_v2.py
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/optiland_reflective_relay_v3.py
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/p1_fiber_prototype_v1.py
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/p1_fiber_prototype_v2.py
```

`zoom_fft_verify_v1.py` 完整补零单分量CPU FFT需要数GB内存，计算出的两个比较频区及报告在 `zoom_fft_verify_01/`；其他输入、输出路径均在对应脚本与TASK_STATE中说明。

## 统一实体布局、折转与分块续算

固定输出名的脚本仅能在输出目录不存在时运行；复现应另存脚本版本并指定新的目录。全部确定性计算；两次板搜索使用seed 20261124，有限迭代并报告未收敛。输入为原 `data/field_*.json/.npz`、前述RF/P0/Jones控制和本项目结果；运行输出路径为 `work/04_results_and_datasets/michelson_5roi_20261124_v1/` 各代码指定的独立目录，详见项目 `TASK_STATE.md`。完整环境分别为本机Anaconda Python/NumPy/SciPy、`work/06_environment/open_optics_validation_20261001` 的 Optiland 0.6.2，及 `work/06_environment/oap_frame_map_20261021_v1` 的FINUFFT 2.5.1。

```powershell
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/unified_geometry_v2.py
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/folded_layout_v2.py
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/fold_pupil_probe_v2.py
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/folded_plate_search_v2.py
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/folded_plate_mapping_v2.py
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/vector_fts_transfer_v1.py
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 -u work/02_analysis_code/michelson_5roi_20261124_v1/fiber_400_folded_v2.py
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/fast_lct_400_v4.py
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 -u work/02_analysis_code/michelson_5roi_20261124_v1/fiber_folded_multi_v1.py --wavelength 200 --p0-run p0_200_mode22_01 --jones-run vector_fts_200_01 --run fiber_200_folded_mode22_01 --stop-after 1
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 -u work/02_analysis_code/michelson_5roi_20261124_v1/fiber_folded_multi_v1.py --wavelength 200 --p0-run p0_200_mode22_01 --jones-run vector_fts_200_01 --run fiber_200_folded_mode22_01 --resume
```

已实际成功读取第一个检查点继续；`--resume` 验证脚本、波长与P0/Jones/几何/玻璃元数据等输入哈希，只复用完好检查点。检测到文件损坏、哈希不一致或运行已经完成时停止，不能手工忽略。`--stop-after` 仅用于有界恢复测试；现存输出不得重跑覆盖。


## 16 mm 计算窗与本机可恢复 Gram 批次

以下只在输出名不存在时执行；数据输入、原冻结 13 路模型和每节点 Jones 路径见各 `manifest.json`。固定 GH5 和两个各 0.5 偏振，无随机数；不修改上游数据。P0 与中继算子需要 `oap_frame_map_20261021_v1` 环境（NumPy、SciPy、FINUFFT）；生成 Jones 使用 `open_optics_validation_20261001`（Optiland 0.6.2）。

```powershell
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 -u work/02_analysis_code/michelson_5roi_20261124_v1/pilot_svd_gram_mode_v2.py --wavelength 200 --mode 0_0 --jones-run vector_fts_200_16mm_01 --run NEW_PILOT
& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 -u work/02_analysis_code/michelson_5roi_20261124_v1/batch_svd_controller_v1.py --run NEW_BATCH
# 验证控制器及其子进程均已退出后，使用相同运行名加 --resume
```

批次各模式独立目录、逐偏振检查点、13 路 Gram、慢 OPD 节点、PEC 参考与误差，汇总清单在批次 ledger；`--limit N` 可有界运行 N 个新模式。不保证断点写入中断时自动修复：如仅出现一个偏振文件且缺配套 JSON，保留文件并人工诊断，勿覆盖。先前单路径弱项、P0边缘和未建模物理限制见状态页。

完整单波长 25 模式各双偏振完成后才可执行：`& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/aggregate_gram_node_v1.py --wavelength 400 --run NEW_AGGREGATE`。缺模式入口已实际拒绝并不生成结果；完整汇总、频谱插值与 FTS 恢复尚未通过验证。


五节点扫描不合格的既存模式可保留旧节点并补算：`& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/pilot_svd_gram_mode_v3.py --wavelength 200 --mode 0_0 --jones-run vector_fts_200_16mm_01 --run NEW_REFINEMENT --refine-from pilot_200_mode00_v2_01`。单模式 ILS：`& 'work/06_environment/oap_frame_map_20261021_v1/Scripts/python.exe' -B -X utf8 work/02_analysis_code/michelson_5roi_20261124_v1/pilot_ils_v2.py --pilot batch_gram_00400p000_0_0 --run NEW_ILS`。v3 运行和全节点合并验证未完成。


`fts_scan_synthesis_test_v1.py` 在本地 oap_frame_map Python 中运行，确定性合成控制不使用源数据；`profile_gram_stages_v1.py` 使用400nm冻结场和 `vector_fts_400_16mm_01`，输出固定新目录，只能在不存在时执行；计时受本机其他任务影响。

当93个 `aggregate_node_XXXXXXXXX` 完整产出并通过各模式质量门后，在 oap_frame_map Python 调用 `fullband_fts_working_v1.py --run NEW_FULLBAND`；当前只执行过缺节点拒绝，完整运行需独立检查中心因子、权重单位、臂 B 插值、全部留出误差与相位标定。

`relay_batch_probe_v1.py`、`p0_batch_probe_v1.py` 和 `ghost_fiber_partial_v2.py` 均使用本地 oap_frame_map Python 与源码内固定输入，固定输出目录必须不存在；首两者并发计时不可视为独占CPU基准，鬼像仅8mm片段。

`gram_rephase_audit_v1.py` 读取两个已完成400nm模式的两个偏振 Gram，以不同形式核对载波重相位，固定输出路径须不存在。

`detector_noise_scenarios_v1.py --run NEW_SCENARIO` 的各假设均可用命令行指定，不能解释为实测；`spatial_crosstalk_400_v1.py` 读取400nm已存RF与16mm Jones固定输入和单一输出路径，耗时/状态以实际日志为准。

`slow_power_audit_v1.py` 基于3组已保存13镜位全传播文件比较臂B扫描功率，Python环境同上、无随机数、固定新输出目录。

`p0_ghost_zoom_v2.py --pad 16 --run NEW_16MM_GHOST` 只扩展本次新传播计算窗，复用原有400nm RF样品场；`ghost_fiber_window16_v1.py` 读取16mm主束/鬼像和固定Jones，输出固定目录。`pilot_reference_fft_v1.py --pilot pilot_200_mode00_refined_01 --run NEW_PAIR` 提供单模式配对干涉图；以上使用 oap_frame_map Python。

`ghost_window_audit_v1.py` 读取既存两个P0鬼像窗口与对应纤端控制，输出固定 `ghost_window_audit_01`，不修改源文件或重跑上游。


## 阶段1：固定布局受控线型

先用 Optiland 环境运行 `vector_fts_transfer_multi_v2.py --wavelength W --grid 512 --side-mm 16 --run NEW_JONES`，再在 oap_frame_map 环境运行 `goal1_line_node_v1.py --wavelength W --jones-run NEW_JONES --run NEW_LINE`；`goal1_controlled_grid_audit_v1.py` 输入200/400/600nm对应512及1024 Jones。当前全带控制器为 `goal1_fullband_controller_v1.py --run goal1_fullband_working_01`，需要续跑时先确认旧控制器及子进程均已退出，再加 `--resume`；其输出仅限受控单色线，非样品全谱。角度范围测试用 `goal1_line_angle_v2.py --wavelength W --jones-run NEW_1024_JONES --run NEW_ANGLE --qx 0.0055 --qy 0.0002`。全部无随机数，模型实际脚本、固定输入、节点检查及哈希见对应报告和TASK_STATE。

`aggregate_gram_node_v3.py --wavelength 400 --run NEW_AGG` 可复用先前完整50模式；`goal1_reused_ensemble_ils_v1.py --aggregate NEW_AGG --run NEW_ILS` 为单波长线型。`goal1_two_line_v1.py --line-run goal1_angle_0055_600_01 --run NEW_PAIR`、`goal1_direct_dtft_v1.py`、`goal1_opd_window_audit_v1.py` 在本地 oap_frame_map Python 运行；后两者固定输出名不可覆盖。全带控制器完成后 `goal1_fullband_summary_v1.py --run NEW_SUMMARY` 核验全部节点并输出CSV/图/报告。

独立双线依次用 Optiland 环境 `goal1_jones_arbitrary_v2.py --wavelength 599.97 --grid 1024 --side-mm 16 --run NEW_JONES`，oap_frame_map 环境 `goal1_line_arbitrary_v2.py --wavelength 599.97 --jones-run NEW_JONES --run NEW_LINE`；600.03同理，`goal1_two_line_physical_v1.py` 使用其代码所列已保存独立结果。`goal1_pec_actual_mode_v1.py --wavelength 299 --mode 2_2 --jones-run goal1_jones_299_1024_01 --run NEW_PEC` 使用冻结源文件及元数据，不运行样品13路径。

带内独立双线：`goal1_jones_arbitrary_v2.py`/`goal1_line_arbitrary_v2.py` 分别计算599.94与600.00nm固定光路，`goal1_two_line_physical_v2.py` 按代码内保存路径加和。汇总用 `goal1_fullband_summary_v5.py --run NEW_SUMMARY`；独立图表脚本 `goal1_p0_angular_plot_v1.py`、`goal1_layout_figure_v1.py`、`goal1_beam_planes_v1.py`、`goal1_examples_figure_v1.py` 使用源码所示保存输入及固定新输出路径。

阶段1最终汇总实际版本为 `goal1_fullband_summary_v7.py --run goal1_fullband_summary_01`（既有目录不得覆盖），`goal1_write_report_v1.py` 读取该汇总生成阶段1报告。`goal1_angular_mixture_v1.py`、`goal1_pol_ils_audit_v1.py` 均只读取已保存单色数据与固定新输出，具体输入见各脚本，无随机数；旧大批次恢复必须等阶段1审核与新指令。


## 2026-11-25 阶段一原生光线及五通道图

- 最终脚本：`goal1_optiland_native_figures_v4.py`、`goal1_review_spectra_interferograms_v4.py`；使用仓库 `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`（Optiland 安装包 0.6.2，模块自报 0.6.1，NumPy、Matplotlib）。无随机种子。
- 从仓库根目录执行：`work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/02_analysis_code/michelson_5roi_20261124_v1/goal1_optiland_native_figures_v4.py`；以及相同解释器执行 `work/02_analysis_code/michelson_5roi_20261124_v1/goal1_review_spectra_interferograms_v4.py`。脚本拒绝覆盖现有输出；复现时先在脚本副本中指定新的不存在的输出目录，保留既存结果。
- 输入为保存的阶段一 `unified_geometry_02/geometry.json`、`folded_layout_02/layout.json`、`folded_plate_mapping_02/mapping.json`、400nm 场元数据及三条单线、双线、两条双线构成信号的 NPZ/报告；见图目录 `figure_manifest.json` 与 `report.json` 的逐文件路径和哈希。没有重新计算历史上游收敛门、样品全谱或 GPU 生产。
- 输出 `goal1_optiland_native_final_04/` 和 `goal1_review_spectra_interferograms_03/`；前者 Optiland 原生双臂及折转追迹、校正片局部、单独五芯叠加，后者 5×4 恢复谱、全扫描及 ZPD 图和图用数据。PNG+SVG/PDF。追迹交点最大差 6.86e-13 mm，双线 DC+AC 闭合误差 1.14e-7（按总信号峰值归一）；图片已人工目视检查。图本身为 L1 生成；几何对照及复用的阶段一受控数值依据属限定范围 L2，不是硬件 L3。
- 原型脚本/目录予以保留：Optiland v1–v3 和谱图 v1–v3；谱图 v1 的 OPD 浮点比较容差过紧导致执行中止，v2 将容差改为 2e-18 m；v3/v4 仅调整标签及独立输出目录，最终报告链接 v4 输出。旧图和数据未覆盖。


## 2026-11-25 单张连续三维光路图

- 最终 `goal1_optical_continuous_3d_v5.py`；从仓库根目录运行 `work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/02_analysis_code/michelson_5roi_20261124_v1/goal1_optical_continuous_3d_v5.py`，依赖相同 Optiland/NumPy/Matplotlib 环境，无随机数。脚本拒绝覆盖已有输出；复现请复制脚本并指定新的输出目录。
- 输出 `work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_optical_continuous_3d_04/`：PNG、PDF、SVG、报告。报告保存输入及输出哈希、两臂和后续逐面连续追迹点、P1闭合和保存几何核验。两条实际顺序臂与同一组中继表面使用 Optiland 实际追迹；渲染是根据 Optiland 的表面 sag 和全局变换构造网格并由 Matplotlib 绘制，五芯为叠加标注。原型 v1 因未显式指定 UTF-8 读取失败，v2–v4 为独立图形版本，均保留；v5 已执行、目检。
- 两臂P1差1.22e-13 mm，连续链与单独中继点差≤1.17e-12 mm、与保存几何≤6.86e-13 mm。图形生成 L1，局部几何一致性 L2；仅 400nm 名义中心线，未验证空间净空、完整波场或硬件性能。阶段二保持暂停。
