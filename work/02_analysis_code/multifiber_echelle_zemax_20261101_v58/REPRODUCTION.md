# v58 Huygens 网格轴向核对

任务：`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。

## 目的

只读分析 v57 已保存的六组原生 400 nm、56级 Huygens 输出，不连接 ZOS-API、不启动 Zemax。将每份 `.txt` 中的“中心坐标”和“中心偏移”与 `.npz` 的 `Grid.Values` 强度一阶矩比较，检验二维数组轴顺序/正负号；另将文本中心与同字段固定探测面主光线的局部坐标比较。

依据：OpticStudio Huygens PSF 用户指南说明，关闭 `Use Centroid` 时网格中心对应该视场主光线，文本同时报告 Huygens PSF 质心相对网格中心的偏移。官方文档：<https://ansyshelp.ansys.com/public/Views/Secured/Zemax/v251/en/OpticStudio_User_Guide/OpticStudio_Help/topics/Huygens_PSF.html>。

## 输入、执行与输出

输入为 `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v57/field_shift_validation.json` 及其列出的六对 Huygens `.txt/.npz`。运行：

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v58/audit_huygens_grid_axis_mapping.py'
```

输出：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58/grid_axis_audit.json` 与 `delivery_manifest.json`。

此脚本验证的是数组轴约定和 Huygens 主光线参考坐标，不证明光学线宽、芯面积分、像元积分、通量收敛或最终 FWHM。v57 的原始数组不改动；其中按“axis 0=X”算出的质心矩仅作为失败的轴向诊断保留，不作为后续积分输入。
