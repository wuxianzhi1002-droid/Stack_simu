# C2a PREP v1 复现与状态

任务：TASK_OPTILAND_MAROONX_UNSLICED_20261116_01；阶段：C2a_PREP_ONLY。

## 输入与范围

- Frozen配置：`dispatch/stage_C2A_red_convergence_prep_v1.json`。
- 源采样：`review/refined_source_quadrature_v1.py`；父冻结哈希由该配置记录。
- C1b门槛：`review/C1b_final_closure_v1.json`，passed=true。
- 本目录三份v1脚本仅作为prep候选；不代表可执行通过。

## 本轮实际检查

- 使用项目环境 `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`。
- 对三份Python文件执行AST语法解析：通过。
- 静态解析三个脚本的ROOT/TASK解析结果：符合本项目目录。
- B2的source_row_id显式写出一次，值取ray_id；静态检查通过。
- B2/B3若干光学建模函数AST相同；B3 run_exit_increment身份比较未通过/未解决。
- B3 v1仍硬编码23445行，且runner没有传expected_rows：失败，不能用于新采样native运行。
- 两次AST审核器尝试分别因审核器自身语法错误和tuple/list比较错误退出；这些失败不是光学计算。

## 未执行

未加载运行native追迹；没有运行任何五个新采样case，没有生成新B2/B3原始追迹。Prep-only主入口需要`--execute`和单独授权文件；本轮没有此授权。

## 父审查

父审查文件 `review/C2a_root_code_audit_v1.json` 报告父侧v2候选全部11项检查通过。v2脚本未复制、未运行；本交付仍归档v1失败状态，等待后续明确执行阶段。

准确的本地v1源码SHA256写入 `C2a_source_and_scope_manifest_v1.json`。
