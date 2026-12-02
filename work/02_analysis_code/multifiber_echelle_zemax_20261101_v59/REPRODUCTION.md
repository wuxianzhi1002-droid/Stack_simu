# v59 原生 Huygens 数组轴向和主光线基准审计

任务：`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。

本版本只读读取 v57 的六组 `.txt/.npz`。文件编码根据 BOM 自动识别（本批次文本实际为 UTF-16LE）。将 OpticStudio 文本中记录的 PSF 质心偏移与 API 强度数组的一阶矩比较，枚举轴互换和符号组合；并将文本记载的 Huygens 网格中心坐标与独立几何追迹得到的探测面主光线位置比较。未启动 Zemax、未修改原始数组。

v58 首次读取失败及其 `FF FE` UTF-16LE BOM 证据保存在 `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58/failed_preflight.json`。

## 命令

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v59/audit_huygens_grid_axis_mapping.py'
```

输出：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v59/grid_axis_audit.json` 与逐文件 SHA256 清单。

已核对的官方依据是 Ansys OpticStudio Huygens PSF 帮助：关闭 `Use Centroid` 时图像网格以该视场主光线为中心，文本列出 PSF 自身质心相对该中心的偏移。此轴向审计仅为后续绝对坐标映射提供依据；不表示完整源积分、像元积分或 FWHM 通过。
