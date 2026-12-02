# B1 reproduction

工作目录：`D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu`。Windows PowerShell；Python绝对路径：`D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu/work/06_environment/open_optics_validation_20261001/Scripts/python.exe`。Python 3.12环境；Optiland 0.6.2、NumPy 1.26.4、SciPy 1.13.1。无随机数、GPU、网络或依赖安装。

实际成功命令：

```powershell
& "D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu/work/06_environment/open_optics_validation_20261001/Scripts/python.exe" -B -X utf8 "work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/run_grism_B1_v3.py" *> "work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/logs/stageB_grism_B1_v3.log"
```

输入：上游 `executor/results/stageB_upstream_lambda402.696_v3.npz`及同名JSON、`stageB_seed40_native_parameters_v1.json`、`caf2_source_reference.json`、`review/native_relay_cross_smoke_v1.json`。从完整15360条记录恢复末面位置/方向；拒绝分支保留且不传播。C2按474nm参考折射率确定后固定。

输出：`results/stageB_grism_B1_lambda402p695881_v1.npz/.json`和`stageB_grism_B1_fixed_geometry_v1.json`。逐ray原生轨迹对照父线程独立解析NPZ/JSON；残差列于结果JSON。

有效口径是每面360×360 mm。Optiland phase efficiency=1只作分支追迹记账，未知物理效率不参与源权重。父线程另独立审查native raw。

首两版失败尝试保留：v1使用Optiland不支持的显式`interaction_type='refract'`；v2读错M字段key。修正后v3运行成功，失败日志在`logs/`。本复现仅针对B1单波长grism连接，不代表整体系统或全波段验收。
