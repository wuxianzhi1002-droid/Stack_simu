# 阶段1复现说明

工作目录为本文件所在目录；原始处方 `../frozen_prescription.json` 与 `../frozen_inputs_manifest.json` 必须不变。Windows、COMSOL 6.3.0.290 Ray Optics，`comsolbatch.exe` 与 `comsolcompile.exe` 位于 `D:/Program Files/COMSOL/COMSOL63/Multiphysics/bin/win64/`；主机 Python 3.12.4/NumPy 1.26.4，Optiland使用既有 `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`。无随机数。**在新副本中运行或先修改源码输出名**，避免覆盖本次记录。文件释放的绝对路径由 `Stage1FullBenchmarkV3.java` 固定，迁移路径后须修改为对应的新输入文件。

## 实际模型及版本

- 源：`stage1_export_sources_v1.py` 按冻结处方写4704行 `stage1_source_science_v1.txt/.csv`；`stage1_export_corner_v1.py` 写480行独立诊断源，无科学功率权重。文件位置使用mm。
- 全系统：`Stage1FullBenchmarkV3.java` 写出 `stage1_full_400nm_config_v3.mph` 和 `stage1_full_400nm_solved_v3.mph`。它使用精确二次参数曲面及Wall表达式：圆孔内镜面反射、支持面内圆孔外Disappear；方形支持面以外不会自动吸收。光栅为单周期原生Grating，棱镜n为四项公式，CCD为Freeze真实壁面。`Stage1FullCasesV2.java` 从该配置计算其他7个波长，输出 `stage1_full_case0..6_v2.mph`。
- `Stage1FullEvaluateV2.java` 独立加载400nm解并导出116时间采样及视觉模型；`Stage1ReopenAuditV1.java` 独立重开确认物理/波长/级次/材料/CCD。对应 stdout、COMSOL日志与 `*_run.json` 保存实际参数、进程退出码和耗时，必须检查 `FULL_SOLVED_SAVED`、`FULL_EVAL_COMPLETE`、`ALL_SEVEN_CASES_COMPLETE` 和 `REOPEN_AUDIT_COMPLETE`，不能仅看exit code。
- `Stage1ConvergenceV1.java` 重新打开各原解，将几何rtol从1e-9改1e-11、瞬态rtol从1e-5改1e-8、eventtol从0.01改1e-5，保存8个收敛解；`compare_stage1_convergence_v1.py` 比较终点。打印数位使400nm基准输出的舍入在约1e-9mm量级；不能将零差理解成数学零误差。
- `Stage1CornerCasesV1.java` 计算各波长480条角点/中心诊断，`stage1_optiland_corners_v1.py` 独立原生参考，`compare_stage1_corners_v1.py` 比较。
- `Stage1SurfaceStopsV1.java` 对每个波长独立运行4个“在目标面Freeze”的诊断，各导出4704个实际终止交点。对应输入解和日志绑定见 `stage1_manifest.json`；不是直接在主轨迹上导出的全事件记录。`compare_stage1_surfaces_v1.py` 使用相邻实交点差计算传播方向，以入/出方向推断OAP法向并比较解析法向；法向不是COMSOL直接导出。
- 两个既有m44 native anchor精确覆盖588.2417337702772及600nm，用作CCD对照；其中无逐面数据，因此 `stage1_optiland_missing_surfaces_v1.py` 仅为所缺逐面数据使用相同输入做受限原生复算，保留代码和独立文件。其他参考由 `stage1_optiland_400_native_v1.py`、`stage1_optiland_remaining_native_v1.py` 获取；仅限5个无同λ同ray_id原生锚点及400nm。
- `stage1_weight_accounting_v1.py` 保留输入归一化权重，全部4704条有效时理想几何权重之和为1，η在共同后处理乘一次；COMSOL未求光功率，不把该统计当实际透过率。

## 典型实际命令

先编译需要的类，例如：
```powershell
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolcompile.exe' 'Stage1FullBenchmarkV3.java'
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolbatch.exe' -np 4 -inputfile 'Stage1FullBenchmarkV3.class' -batchlog 'stage1_full_400nm_v4.log' -batchlogout -nosave
```
其余实际批处理调用参数及时间见相应 `*_run.json`，对应的 `.java`、`.class`、stdout/stderr和COMSOL日志完整保留。依赖顺序为 source→400 benchmark→其他case→评估/角点/收敛/逐面停止→Python对照。`analyze_stage1_aperture_v1.py` 是孔外独立控制的只读重开审计。

## 保留失败与限制

`Stage1GratingControlV1` 的材料属性格式错误、`Stage1PrismControlV1` 的材料n未定义、源文件首版访问user.dir错误均保留；COMSOL发生Java错误时仍可能exit 0。圆孔重参数面 V1–V3 的B样条近似使长波端局部误差显著，失败结果和模型均保留；当前改为二次曲面+圆孔条件，未变冻结处方。`stage1_aperture_diagnostic_v1.json` 显示37已释放射线中19反射、6末态非有限（与Disappear一致，非直接事件归因）、12继续正向未碰方形支持面；该独立控制没有CCD，未证明这12条在完整系统中不会碰到CCD。8个科学样本在逐面停止诊断的OAP点都落在圆孔内。

物理和求解均是理想几何射线，无波动PSF、材料真实吸收、真实闪耀效率或探测器实测数据；逐面诊断为各自重算，不能称作原始主轨迹的完整事件日志。无阶段2全带核、标定或0.04nm分辨率结论。
