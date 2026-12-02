"""Append separate unblurred legacy receiver comparison to stage-2 report."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];p=ROOT/'wiki/04_Experiments/Michelson_FTS_Stage2_20261125.md';s=p.read_text(encoding='utf8');mark='## 与旧未卷积接收结果的独立对照'
if mark in s:raise ValueError('already applied')
insert="""## 与旧未卷积接收结果的独立对照

![旧未卷积接收器与新物理臂A对照](../../work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/postproduction_final_01/legacy_raw_receiver_comparison_01/comparison.png)

旧曲线仅取保存的 `fullband_GH5.npz` 中 `raw_sample/raw_reference`，在旧高斯ILS之前；新曲线为本任务固定物理臂A样品/PEC比值。两者接收孔径、出窗和取光支路、空间耦合及参考定义不同，旧取光回程亦未完整建模，因此这是物理模型差异的对照，不是新模型精度或上游收敛门。各芯全带绝对差最大约0.00122–0.00269、RMS约0.000234–0.000280；逐波长数组及两个原始输入哈希见 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/postproduction_final_01/legacy_raw_receiver_comparison_01/report.json`。

"""
s=s.replace('## 物理限制和未完成项',insert+'## 物理限制和未完成项').replace('final_integrity_03/manifest.json','final_integrity_04/manifest.json');p.write_text(s,encoding='utf8')
