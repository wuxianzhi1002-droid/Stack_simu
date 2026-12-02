# 2026-11-16 恢复及独立审查

任务：TASK_OPTILAND_THREE_ROUTES_20261114_01。前轮为实质progress，之后三个fork均因usage limit失败；本轮已逐一read_thread确认终止状态，并检查本机无遗留相关Python运行。用户明确继续后，对原A/B/C派发恢复指令，不新增线程，不重跑完整且输入未变的追迹。三个新turn均实际active/inProgress并明确承接新路线ID。

## 已独立核实

A：密度50、q+1的88×17=1496条件、11,489,280历史完整；逐份raw SHA全部匹配，抽4份权重与正向段/单位方向复核。该候选仍A1失败：m44 F2 591.1813003277nm ray1921与m45 F1 575.3133440171nm ray31同像元[4924,2388]，点距8.53197µm。仅排除本候选；不是整个路线不可能。density25的q0/q1/q2不是density50的多级次效率资格。

B：修正版v2审计完成1628raw/12,503,040历史，逐份来源SHA匹配；三通道各抽一个overlay，按其loss_stage定义重算矩阵均无差异。汇总显示三通道全部五纤CCD_after_overlay_weight为0，当前wide布局失败。仍发现unique统计只累积最后文件、同段first-loss按对象枚举而非最小正距离的问题，已明确发送限定修正和新布局试点要求。覆盖失败不能推广为B路线不可能；物理膜层效率尚缺。

C：此前corrected v2端口和三条件试点已存在。本轮已要求从保存v9继续入口间距/固定折叠有界搜索、全88级正式追迹和交付。没有重复原端口几何证明。实际新候选和全带raw尚待。

## 证据及验证范围

- work/01_simulation_models/optiland_three_routes_20261114_v1/review/resume_saved_output_audit_20261116_v1.json：A1496与B1628全输入SHA、有限raw/overlay数值检查。
- 同review/route_A_d50_adjacent_order_alias_audit_v1.json：34raw的12个保留同像元正权重反例（非全碰撞数量）。
- 同dispatch/RESUME_20261116_v1.json：实际本轮恢复prompt。

审查脚本实际运行（L1），适用的有限接口数值一致性证据；尚无整机A1–A7通过、PSF资格或全带0.04nm证明。目标保持active，母线程最终横向汇总尚未启动。

## C入口间距15条件原生试验复核

C已实际试验100/150/200/300/450mm共5个固定入口间距，每个200/400/600nm三个条件，共115200执行历史（非全带正式扫描）。独立15raw SHA及完整7680人口/唯一ID、逐纤1536条、端口pitch.45mm、非负/不增长权重、保留段正向、方向单位化、终止权重和损失原因全部一致。150mm在400nm仍有零功率纤；>=200在三个锚点逐纤有光，不能外推连续覆盖或PSF。UV回穿棱镜遮挡仍在。证据review/route_C_distance_search_native_audit_20261116_v1.json；已发C本路线继续。
