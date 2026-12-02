执行任务 TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01：本消息是用户已明确授权“PLEASE IMPLEMENT THIS PLAN: COMSOL复现与分阶段审查计划”后的阶段0派发。协调/审查由发送本消息的线程负责；你是现有COMSOL执行线程 local/01a1a58e-314b-7e03-85de-1bb93f8347c2。请将本消息作为本轮当前目标，不恢复旧COMSOL官方Cross Grating模型、旧N-BK7/120级次或任何历史待办。

先读根AGENTS.md及 wiki/01_Projects/Optiland_COMSOL_Feasibility_20261107/FEASIBILITY.md、sources.md、EVIDENCE.md，并读 wiki/01_Projects/COMSOL_Optiland_Review_20261107/PLAN.md。用户已授权在新独立目录完成整体本地复现，但当前只执行阶段0；交付后停止，等待本审查线程发送下一阶段prompt。不要给其他线程发消息，本线程会read_thread读取你的交付。

写入范围：work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/（review/子目录由审查线程维护，勿改）、wiki/01_Projects/COMSOL_Optiland_Reproduction_20261107/。审查wiki由协调线程维护。禁止修改旧模型/Optiland输入和环境；不使用apply_patch，用Python编辑，不删除文件。保持版本、TASK_STATE.md、sources/log、实际代码及独立复现说明。

阶段0必须实际完成：
1. 核实 COMSOL 6.3 的本机路径/版本、Ray Optics许可和本次模块实际可创建/求解。候选路径 D:/Program Files/COMSOL/COMSOL63/Multiphysics/bin/win64/comsolbatch.exe，本机8逻辑核约40GiB。先查看现存comsol进程用途/活动，不停止无关进程；本任务单批串行最多4核。不得用旧mph打开或checklicense来代替新模型验证。可新建最小Ray Optics模型实现小规模射线释放、实际求解、保存并在独立加载流程重新打开，导出物理接口/研究/解和有限射线证据，确认不是只有空几何。
2. 从报告所引当前活动Optiland输入建立冻结清单（相对路径、SHA256、大小、来源用途），保留原始输入只读。优先读 optical_geometry.json + build_camera_model.py + 活动final_config；不能用旧system_parameters_v3.json里的30x50um狭缝或理想相机f300覆盖当前20x30um狭缝及实际OAPf298.9756691543958mm。报告三项预期哈希：geometry=7cb34d35e72a6f6a8e6a85719851b80403bfe5e0bf30049ae4754455533e983b；uniform final_manifest=72b762bc536fc54d8d87ffd8ba03682ef3098528091e6e1b2e64d489f64f35dd；21line final_manifest=39f30d2993720403be935d1ebf3ab687d9df4bd86be45265e32d9c896a709df6。若不一致，报告差异，不自行更换基准。
3. 保存 machine-readable frozen_prescription.json，包含真实全局坐标约定/变换、光栅法向与物理周期方向、入射源位置/方向/求积及狭缝旋转一次的规则、CaF2四项Sellmeier和单位、两棱镜面、OAP局部面形/变换/口径、CCD中心/法向/u-v基和读出常数、级次/FSR唯一路由、均匀及21线源配置/真值文件定位。对每类参数标明来源文件/键或函数。导出 COORDINATES_AND_UNITS.md。
4. 明确原生传播/公共后处理边界与射线表接口：case_id/ray_id/order/lambda_nm、初始位置mm/方向、归一化求积权重、命中面/实际位置mm/出射方向、状态/丢失原因及可用功率信息；禁止把Optiland已求焦面点导入COMSOL当结果。冻结合成η只乘一次，无额外Fresnel/吸收损耗的理想比较，环境n=1；源每lambda只属一个FSR，不重复分配功率。
5. 保存 stage0_manifest.json、阶段报告、实际运行命令/版本/依赖/随机性说明、stdout/stderr、各exit code及文件SHA，最小新mph（重开前后均可追溯）及重开结果。声明此阶段仅环境/最小模型L1，未通过完整光学L2，不得推进阶段1。

阶段0不要求建立整机或运行7百万基础光线。禁止启动阶段1~5。如环境/许可失败，保留确切错误、已完成材料及最小复现，不擅自用Python传播、理想透镜、球面镜或旧模型替代。回报格式：任务/阶段；完成与错误；进程/检查点；文件路径；实际通过检查；待验证/受阻；本阶段是否可供审查。