# v5 复现说明

仓库根目录运行：

```powershell
D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v5/audit_prescription.py
```

环境：现有 POP_V2 Python 3，使用其 NumPy；无新依赖安装。输入为固定 v20/v57/v71 UTF-16 ZMX、v20 原生逐面射线/位姿报告与表面表、v57 原生中心场 detector chief-ray 报告、v71 continuation 报告。代码不调用 OpticStudio 或 ZOS-API。

输出：`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v5/prescription_audit.json`。包括 v20 处方位姿核验、v20 五中心线 400 nm/order 56 几何追迹、v57 当前处方五中心线至探测器核验。初始方向使用原生 R1→R2 全局交点弦线；因此不是独立源面起始追迹。未运行全带扫描、完整芯 Huygens/PSF、像元积分 LSF。失败方向解释的旧产物另存为 `prescription_audit_failed_direction_interpretation.json`。
