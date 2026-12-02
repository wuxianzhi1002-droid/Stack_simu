# 复现说明

任务：TASK_CROSS_PRISM_FIVE_FIBER_ANGLE_20261113_01。
工作目录：仓库根目录。Python3.12.4，NumPy1.26.4；另需SciPy和matplotlib。无随机采样，全部固定网格。

PowerShell环境：`$env:OPENBLAS_NUM_THREADS='1'`。
解释器：`work/06_environment/open_optics_validation_20261001/Scripts/python.exe`，参数`-B -X utf8`。
按以下顺序以该解释器运行本目录文件：

1. `prism_model_v2.py`：材料、固定姿态Snell和一阶预算。
2. `scan_vector_v1.py`：19候选88级扫描、原生交互一致性。
3. `refine_validation_v1.py`：三候选65波长/16边界加密及200 nm有限场临界。
4. `finalize_report_v1.py`：元数据更正副本v2、报告、图、输入核验、清单。

输出位于同任务`results/`及wiki项目目录。参数来自`frozen_inputs_v2.json`列举的本地文件及其SHA256；源文件只读。

`prism_model_v1.py`是保留的失败初稿，存在未匹配括号，未产生有效科学结果；不得作为执行入口。v2修复并实际执行。
`refinement_validation_v1.json`中每例method字符串沿用基础扫描33点，顶层正确记录65点；实际support count8265400与代码一致。finalizer保留原始v1，生成明确标注65点的v2。
本模型使用无限口径棱镜界面和统一理想f450相机；不是新增原生Optiland整机，不计算光学效率、衍射PSF或绝对分辨率。有效代码执行及有限一致性复核完成；详细边界见FINAL_REVIEW.md。
