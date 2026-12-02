# 本机复现（运行中）

在仓库根目录执行；使用 `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`、Python 3.12、NumPy、SciPy、Optiland 0.6.2。原生上游场从先前任务的 corrected_v2 只读复用；孔后传播与 GH5 权重不变。新样品 beta_x=0.008°、beta_y=0.006°，两结构均新追迹。

```powershell
$py='.\work\06_environment\open_optics_validation_20261001\Scripts\python.exe'
& $py -B -X utf8 work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/geometry_control.py
& $py -B -X utf8 work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/geometry_center_validation.py
& $py -B -X utf8 work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/five_roi_geometry.py
& $py -B -X utf8 work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/driver_full13_scan.py wedge 400 200 204 206 207 209 224 600
& $py -B -X utf8 work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/driver_full13_scan.py parallel_aligned 400 200 204 206 207 209 224 600
```

使用独立输出目录重新复现，勿覆盖原始结果。每五个模式保存检查点，签名包含源元数据、传播核、逐路径射线和参考扫描几何。未保存原生 206/207 nm 源场，输出仅射线并在后处理标明插值。原始来源哈希在 `provenance.json` 和各源场元数据中。

完整直接路径与扫描包络实际队列：

```powershell
& $py -B -X utf8 work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/driver_full13_scan.py wedge 400 200 204 206 207 209 224 600 214 219 229 234
& $py -B -X utf8 work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/driver_full13_scan.py parallel_aligned 400 200 204 206 207 209 224 600 214 219 229 234
& $py -B -X utf8 work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/driver_full13_scan.py wedge 239 249 299 324 334 349 364 374 449 474 489 499 509 524 549
& $py -B -X utf8 work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/driver_full13_scan.py parallel_aligned 239 249 299 324 334 349 364 374 449 474 489 499 509 524 549
```

`full13_scan` 每模式直接传播 13 条样品路径；存在已冻结动镜五镜位几何的节点同步传播五个参考场。参考镜零位对应数组居中项，同一模式计算交叉项后再按 GH5 及偏振加权。早期 `full13` 和六路径结果不覆盖历史，不用于正式结果。

为优先获得长波端，已另启动 `driver_full13_scan.py wedge 600` 和 `driver_full13_scan.py parallel_aligned 600`。原队列到达这些节点时只在输出完整存在后跳过；两组不共享检查点。

为缩短长波节点排队，两结构另各启动 `driver_full13_scan.py CASE 549 524`；这两个队列在本机运行，原队列稍后按完成文件跳过同一节点。

524 nm 两组完成后另启动 `driver_full13_scan.py CASE 509`，节点检查点和日志仍按两结构独立保存。

234 nm 两组完成后另启动 `driver_full13_scan.py CASE 499`，避免长波尾部排队；原队列抵达时以完整结果文件跳过。

## 全带后处理与几何控制复现

```powershell
& $py -B -X utf8 work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/geometry_center_validation_outerpivot.py
& $py -B -X utf8 work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/five_roi_geometry_outerpivot.py
& $py -B -X utf8 work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/postprocess_driver.py
$env:RF_CASE='wedge'
& $py -B -X utf8 work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/window_weakpoints_new.py
$env:RF_CASE='parallel_aligned'
& $py -B -X utf8 work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/window_weakpoints_new.py
& $py -B -X utf8 work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/plot_local_fringes.py
& $py -B -X utf8 work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/plot_monochromatic.py
```

`postprocess_driver.py` 先检查每结构 25 个节点与 14 个五镜位包络，再顺序执行统一源频率积分、回波拟合、直流去除、复谱、噪声和离格/半频率步长控制。每点 10 ms、QE 0.8、读噪 3 e RMS、暗电流 0.02 e/s，模拟样品和标准镜两次独立随机序列的固定种子 20261201；仅在此示例中假设200–600nm 外的光被完全抑制。共同源展度、各结构线性化噪声和满阱的限制详见报告。

全部脚本默认写入既定输出目录；验证时请先改为新的隔离目录，保护本次数据。`postprocess.log`、各波长日志、源场元数据及 `provenance_final.json` 保存环境和来源；原生 206、207nm 复场不存在，相关响应只作节点插值。

共同 T 的独立样品/标准镜噪声示例：`& $py -B -X utf8 work/02_analysis_code/michelson_rf_wedge_compare_20261201_v1/common_noise_realization.py`；随机种子 20261201，单次实现不能代替统计验证。
