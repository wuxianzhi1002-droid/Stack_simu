# 第二阶段复现说明

在仓库根目录 Windows PowerShell，Python `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`，依赖 numpy、scipy、matplotlib、prysm、optiland（与第一阶段同一环境）。确定性计算无随机种子；专项噪声的种子及执行方式另见 `noise/` 复现说明。

输入：`work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1/{geometry.json,ray_traces.json}`，`work/04_results_and_datasets/michelson_five_roi_fringe_20261130_v1/` 的 `independent_500nm_ray_traces.json`、`broadband_ray_*.json`，`work/04_results_and_datasets/michelson_5roi_20261124_v1/folded_plate_mapping_02/mapping.json`，冻结的 `work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/frozen_snapshot/work/02_analysis_code/open_optics_validation_20261002/interfaces.py`；模型和膜层取该接口。参数：200–600 nm、每 nm 均匀光子谱、五个源方向、35 µm 高斯、机械 ±4 mm、OPD ±8 mm、80 nm OPD 步长、200001 点、源波数网格 1/32 mm⁻¹；详见报告和代码。

```powershell
$py = '.\work\06_environment\open_optics_validation_20261001\Scripts\python.exe'
& $py -B -X utf8 work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/run_v1.py
& $py -B -X utf8 work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/trace_pm2.py
& $py -B -X utf8 work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/scan_motion_v2.py
& $py -B -X utf8 work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/audit_v3.py
& $py -B -X utf8 work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/audit_envelope_v3.py
& $py -B -X utf8 work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/audit_dynamic_v3.py
& $py -B -X utf8 work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/audit_plot_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/plot_scans_v2.py
```

输出均位于 `work/04_results_and_datasets/michelson_five_roi_spectrum_20261130_v1/`；脚本会覆盖各自同名输出，需保留已有文件时先修改代码输出目录并保留该代码版本。前三个脚本是接续时已有版本，本轮没有重跑其大计算；从已有数组运行三个 audit 脚本成功。`audit_v3.py` 在实际 FFT 点重新求值并乘以 −1；旧 `recovered_spectrum*.npz` 的 sample/mirror 比值和旧插值真值保留作历史记录。直接积分采用 1/64 mm⁻¹ 独立计算的频谱，受有限离散积分本身误差约束。

当前验证：双边谱与独立积分、包络插值控制已实际执行；这仅支持工程模型限定条件下的局部 L2，不是实测、真实照明验证或系统 L3。线型和噪声专项状态见对应子目录。
