# TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01

阶段1执行完成、等待独立审查；**停止，不启动阶段2**。

已完成：冻结处方上建立原生单周期光栅、CaF₂实体、精确二次离轴镜及原生圆孔条件、真实CCD冻结面；8个λ×4704条科学射线，8×480角点诊断，以及8组收敛和32次逐面停止诊断。全部科学和角点在本次CCD面内终止并与Optiland原生参考比较；最大差及收敛结果见 `STAGE1_REPORT.md`。二次圆面近似失败版本保留。

关键路径：`work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/stage1/`；模型、源数据、逐面数据、状态和可复现说明由stage1_manifest记录。原处方及17个输入未改变。

待审查：独立检查原始日志、实交点/方向计算、孔外状态及结果哈希。逐面采用独立Freeze运行，不是主轨迹完整事件日志；圆孔外逃逸光线在整机后续是否到达CCD未直接评估。未完成全带核、标定和分辨率评估。

## 阶段2运行检查点 2026-11-08
阶段1经独立审查通过后执行本阶段；只运行阶段2。数据与代码均在 `work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/stage2/`。已核对88个级次17波长与冻结Optiland原生anchor完全一致，准备4704科学+480标定源，44级2个科学端点复用阶段1。44级pilot和45级原生核/留出已有成功检查点；44级pilot缺少逐波长路径证据，因此当前以补充诊断目的独立重算其余相同源并标注，不把它重复计入原生科学条件。

当前串行进程/级次/已完成case以 `stage2_live_checkpoint_v1.json` 和当前COMSOL日志为准；`run_stage2_orders_v1.py` 每次只使用一个4核批处理，保留每个成功case标记；失败时仅重跑未完成case。路径状态由轨迹采样推断镜面转向，不能声称直接事件历史。阶段2尚未完成；待全88级、留出、独立标定、完整光束和87邻级检查、报告及审查。禁止提前执行阶段3。


## 阶段2续跑与代表模型保存 2026-11-08
已完成并保留44、45、46、47级检查点；44级原始数据与补充诊断坐标逐项一致，合并来源见 `work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/stage2/order_044_merge_provenance_v1.json`。第48级前8个采样点有效；首次采用Java文件存在性检查时受到COMSOL文件访问限制，尝试01至03及错误日志保留，文件检查移至Python生成器；第04次只恢复缺失采样点。当前runner及后处理监视器以实时进程和 `stage2_live_checkpoint_v1.json`、`stage2_postprocess_status_v1.json` 为准。每次尝试代表模型单独命名，旧代码版本和原始结果保留。后处理仅在88级完成后自动执行并停在独立审查，阶段3不启动。原生路径为采样转向推断或阶段1停止诊断，非完整事件日志。复现说明 `work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/stage2/REPRODUCE_STAGE2_v1.md`。阶段2仍在执行，不能作为完整覆盖或分辨率结论。


## 阶段2后处理
阶段2原生批次和后处理完成，见 STAGE2_REPORT.md；等待独立审查，阶段3未启动。


## 阶段3执行中
阶段2经独立审查通过；阶段3独立目录 `work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/stage3/`。88级科学前向已完成，平场使用独立1e-12 W/nm源逐级生成；初始44、45级缺失粗网格电子数，仅补算该数据并保留版本。运行状态以 `stage3_run_state_v2.json` 和日志为准；待盲提取、门槛、功率账目及独立审查。阶段4未启动。


## 阶段3交付
阶段3计算完成，见STAGE3_REPORT.md；等待独立审查，阶段4未启动。


## 阶段4交付
阶段4计算及采样敏感性诊断完成，见STAGE4_REPORT.md；等待独立审查，阶段5未启动。


## 阶段4局部收敛补充
阶段4完成局部0.00025/0.000125nm及4窗口自适应加密；见 STAGE4_REFINEMENT_REPORT.md。等待独立审查，阶段5未启动。


## 阶段5最终归档
阶段5最终归档完成，入口 `work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/README_FINAL.md`；等待独立终审及原生模型重开，不启动新任务。
