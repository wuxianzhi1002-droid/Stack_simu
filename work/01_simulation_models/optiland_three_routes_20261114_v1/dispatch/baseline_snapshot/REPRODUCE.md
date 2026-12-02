# 复现说明

环境为本机Windows Python 3.12.4，路径`work/06_environment/open_optics_validation_20261001/Scripts/python.exe`，最多4线程串行；没有远程计算或依赖安装。Optiland导入模块版本与distribution metadata版本存在0.6.1/0.6.2差异，见`environment_versions.json`。

冻结输入为`dispatch/candidate_entrance75_v1.json`与`dispatch/frozen_inputs_v1.json`；入口脚本会逐项校验文件大小和SHA-256。完整NA入口用32个圆芯等面积点及q=sin(theta)角盘2048/8192节点；后级粗扫为32芯×48投影镜面节点，88级×3锚点；局部6条件使用32×48、32×1024、32×4096、96×96。

完整执行入口（实际已执行；脚本用固定文件名，禁止在已交付executor上直接重跑覆盖raw）：

```powershell
$python = "work/06_environment/open_optics_validation_20261001/Scripts/python.exe"
& $python "<isolated-task>/executor/run_full_na_acceptance_v1.py"
& $python "<isolated-task>/executor/audit_fullNA_blocking_v2.py"
& $python "<isolated-task>/executor/run_spectral_coarse_v1.py" --pilots --all-orders
& $python "<isolated-task>/executor/run_spectral_refinement_v2.py"
& $python "<isolated-task>/executor/audit_front_geometry_v2.py"
& $python "<isolated-task>/executor/audit_entrance_oap_mask_v1.py"
& $python "<isolated-task>/executor/assemble_results_v1.py"
```

重跑须复制到新的隔离任务目录并同步调整代码中的任务根/输出绑定。原始dispatch与review只读。v1完整NA raw的fiber sidecar为芯级长度，v2 raw修正为ray级fiber ID；v1 refinement scene的辅助mirror-xy sidecar曾有形状问题，v2修复sidecar但光线数据未变化。粗扫48 mirror节点漏掉了入口棱镜边缘遮挡，因此其全带功率只能作为诊断值。

验证等级和限制见`FINAL_REPORT.md`。
