# 阶段3A实际复现说明

从仓库根目录使用PowerShell，`$env:OPENBLAS_NUM_THREADS='4'`。Python为`work/06_environment/open_optics_validation_20261001/Scripts/python.exe`；参数`-B -X utf8`。Python3.12.4、NumPy1.26.4、Optiland发行版0.6.2/模块0.6.1、SciPy1.13.1；Matplotlib用于静态图。确定性求积，无随机种子，不使用GPU/远程。

实际执行顺序（输出已有时无需重复运行原生追迹）：

1. calculate_etendue_resolution_tradeoff_v1.py：读取旧stage2a/effective_config_v2.json核实固定输入；生成理想边界3D源展宽/展量和口径比较JSON及PNG，PNG已目视检查。
2. trace_native_entrance_acceptance_v1.py：建镜面缺显式z参数失败，保留脚本和log，未完成光线追迹。
3. trace_native_entrance_acceptance_v2.py：修正显式z=0；实际2档共311040原生入口光线，输出native_entrance_acceptance_v1.json、两份NPZ和模型JSON。采样角NA全.22、圆芯.2mm、p.8mm；每纤输入权重和1。两档角向采样没有收敛，保留差异。
4. integrate_entrance_solid_angle_v1.py：同一物理OAP几何上作三档投影固角积分，没有新的原生追迹；输出约84.25%入口接受率与加密差。
5. trace_physical_collimator_grating_v1.py：112源芯点(96正权+16rim)、624镜面点(576正权+48rim)、五纤；接受域求积权重以完整NA光纤功率归一，每纤和约.8425，未归一成1；原生镜面一次、三个原生光栅条件，共1397760条原生条件。源/瞳guard为零物理权重，但计算强度置1以保留几何探针。保存唯一源/镜面坐标、入/出方向、绝对权重、有限口径和逐段命中。
6. audit_physical_frontend_v1.py：只读原始数据重算反射与光栅矢量关系/功率/传播根界，0新原生。
7. audit_executor_v2_v1.py：只读执行端v2数据核对完整源、方向和权重，0新原生。执行端v2原生46080条，历史失败/重跑不与本线程1708800相混计。

运行示例：`& work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_high_throughput_20261109_v1/review/audit_physical_frontend_v1.py`。

本线程原生共1708800条件；积分样本、缓存检查、88级解析下界不叫原生求解。孔径与所有位置以mm，波长nm/工具内部um，几何方向单位向量，功率为每纤单位输入归一的无量纲比例；真实W标度未测量。

只有入口L2接受域积分与有限前端一致性检查，没有完整交叉色散器/相机/CCD/PSF或全带分辨率结果。599.9nm等效λ全跨度不等于FWHM，直方图FWHM未收敛，不能据细输出箱宣称分辨率。

最终执行端字段命名更新后，使用audit_executor_v2_v2.py只读再核验并输出executor_v2_independent_audit_v2.json，未增加原生光线。audit_executor_v2_v1.py旧字段版首次检查成功，后续再读新字段时KeyError，日志audit_executor_v2_final.log保留；以v2审计为最终依据。最终代码SHA fe5263289c4aa4a0e526c8805bf97177f5a1091894ac42185cf13789e558727f、汇总dc72455cc82b35d6abd806650d43282c045aa5bd15936d21c3745e840f1f28f3、原始数组16845e4b284f0879abfba1ce119e983f819a7051b10045ffed8dc890bce71fc7。
