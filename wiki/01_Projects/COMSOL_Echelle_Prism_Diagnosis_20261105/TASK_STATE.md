# TASK_STATE

- 任务：TASK_COMSOL_ORDER_SEPARATION_DIAG_20261105，三个相邻级次经棱镜分离不足的只读诊断。
- 日期：2026-11-05（Asia/Shanghai）。状态：诊断交付完成；没有继续执行模型改造。
- 来源绑定：hostId=local；threadId=01a1a58e-314b-7e03-85de-1bb93f8347c2；最新完成轮01a1a771-a111-7b03-82f5-295fe93fdf68。
- 授权：读取相关原模型/代码/数据和外部文档；仅新增wiki Markdown；不修改原COMSOL/Zemax/Optiland，不重新求解，不向来源对话发消息。
- 当前阶段：独立物理核查、根因分类、候选参数与验收方案均已记录。
- 已完成：根AGENTS.md读取；来源最新五轮读取；主MPH压缩结构直接核查；819条几何路径/两面Snell/矢量光栅一致性；原CSV投影复算；相对/绝对n和双实体对照审计；候选Snell计算；原清单12/12匹配。
- 关键路径：`work/01_simulation_models/comsol_echelle_prism_20261104_v1/step1_beam_grating_prism/`；交付在`wiki/01_Projects/COMSOL_Echelle_Prism_Diagnosis_20261105/`。
- 参数来源：原MPH、BuildBeamGratingPrismV3.java、RunThreeOrdersV1.java；COMSOL6.3官方Edlen及折射率换算；SCHOTT官方Sellmeier。
- 主模型SHA256：c364f5faf9a118b065690ffa0e4d13f9e1e10e542e8fa0da476be67881feacd1。
- 根因：当前2.0045° N-BK7约15.4–15.6μrad，约107mm自由传播仅1.65–1.67μm；对比1.87mm未聚焦束宽高度重叠；不是棱镜不起作用。
- 验证：L1源码保存并执行；局部L2独立方程一致性。未做新COMSOL容差/采样收敛、原生事件表导出、候选改模、连续FSR和整机L3。
- 错误/纠正：初稿CALCULATION.md采用恒定空气和真空n=1近似，已保留并明确由CALCULATION_V2.md取代；V2按官方Edlen、22°C参考空气与20°C环境重新核算。运行封装曾发生变量名冲突，未写入输出，已隔离执行命名空间后成功保存。
- 作业状态：本任务没有启动COMSOL、Zemax、GPU或远程作业；既有运行环境未接管。
- 待办/下一步：若另行授权模型改造，先按P0拆分材料域与严格对照，再建立60° N-BK7候选及可见光30° N-SF11比较；保留1.5mm源束，仍不加入相机/探测器。此处为方案，不自动执行。
