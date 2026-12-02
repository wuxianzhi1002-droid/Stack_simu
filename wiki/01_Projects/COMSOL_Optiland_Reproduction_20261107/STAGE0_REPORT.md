# 阶段0交付：环境和冻结处方

任务 `TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01`。执行日期2026-11-07。状态：可供审查，未进入阶段1。

## 环境和过程

- 二进制 `D:/Program Files/COMSOL/COMSOL63/Multiphysics/bin/win64/comsolbatch.exe` 文件版本6.3.0.290。最初存在PID 19944 COMSOL GUI，命令行显示其打开无关模型；未停止或修改该进程。工作期间只运行单批最多4核；最终无本任务COMSOL批处理残留。
- 全新最小模型从空模型创建3D几何和 `GeometricalOptics`，19条实际射线释放、求解后保存 `stage0_minimal_solved.mph`，独立进程加载并检查物理、研究、非空解、起终点有限，并保存 `stage0_minimal_reopened_v2.mph`。首射线从 (0,0,0) mm 到 (0,0,50) mm。实际建模求解及重开支持本次 Ray Optics 可用；不推断其他许可/未来会话状态。
- 首个重开审计对全部519返回槽位强制有限，19条活动射线后碰到500个未启用槽位而抛 `nonfinite`；COMSOL进程依旧返回0。修正V2仅将起终点均非有限的空槽位排除，对19条活动射线逐条检查有限并打印成功标记；首轮失败及所有退出码保留。

## 冻结

- `frozen_inputs_manifest.json`：17个当前输入文件，相对路径、大小、SHA256及用途；预期几何、均匀manifest、21线manifest三项哈希均匹配。输入只读。
- `frozen_prescription.json`：design/Optiland变换、光栅方向、原始源位置方向与 7×7×4×24=4704 射线加权构造、CaF2四项色散及两面、当前f=298.9756691543958 mm OAP、CCD、88级半开FSR、均匀源和21线真值及射线表契约。活动狭缝20×30 μm、旋转−15°只应用一次；未使用旧一阶狭缝和f_cam。
- `COORDINATES_AND_UNITS.md` 给出物理规则和共享后处理边界；η只乘一次、环境n=1、不额外加入Fresnel及吸收。科学提取不读真值。

## 结果边界

`stage0_manifest.json`列出代码、日志、输入/输出、实际运行命令与SHA；`STAGE0_REPRODUCE.md`给出依赖及复现步骤。本阶段仅证明最小原生模型执行和重新加载（L1）；没有完整光学L2对照、像面命中、覆盖或分辨率结论。
