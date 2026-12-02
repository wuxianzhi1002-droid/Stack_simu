from pathlib import Path
b=Path('work/01_simulation_models/optiland_three_routes_20261114_v1');w=Path('wiki/01_Projects/Optiland_Three_Routes_Review_20261114')
s='''# A/B交付与C全带实体光路复核 — 2026-11-16

任务TASK_OPTILAND_THREE_ROUTES_20261114_01。完整目标仍未完成，特别是C真实实体遮挡修正和三路线最终横向比较。

## A/B交付核验

实际read_thread读取A/B已完成回复及母线程两份审查，实际读报告/清单；独立重算A的18项交付artifact和5984份正式raw全部SHA，B的18项artifact和1628份正式raw全部SHA，无差异。PNG已独立查看：A为六面板稀疏0.1mm几何分箱，B为三探测器独立坐标轴、全局遮挡前质心图，明确不是接收谱/PSF。HTML列于清单且存在，本轮未浏览器交互测试。原包不是整目录哈希清单，未掩盖pilot不纳入的范围。

母线程实际只读核验记录在mother/synthesis/route_A_independent_review_v1.md、route_B_independent_review_v1.md，以及两个supplement_review_v1.md。A/B补充仅新增版本未覆盖原报告/manifest。A补充90%几何等效谱宽最大.688238nm、R90代理最低约846.65，非FWHM或仪器R；B原厂数据边界和3CCD面积3,511.517184mm²已整理。补充物理效率/PSF仍不合格，不改变负结果。

## C完整1496条件

C上一final串线旧M1再次被拒；限定新任务后修正原v14字面反斜杠n语法错误、runner漏scene参数，实际使用v15+run_route_c_fullband_camera_fold_v2.py完成1496条件/11,489,280历史，engine SHA 0adb6930b8c002a57041bf22f79dee43263886ab1fb368ec19f4933deb5a52f4。实际网格linspace(lo,hi,17)最后nextafter，与母/A/B对应；配置文字尚有j/17旧标签需另存纠正。

独立全1496raw SHA、完整7680人口/唯一源ID、每纤1536、源坐标/权重恒定、不负不增长权重、保留段正向、单位方向、终止权重、条件损失原因、CCD映射全部一致，0个离散纤×波长CCD零输出。**这些检查仅证明保存接口一致性，不能说明实体光路成立。**

## C新增折镜先行遮挡反例

实际v15没有在折镜之前所有路径检查该实体；root对全部1496份raw做150×150×8mm折镜OBB独立相交检查，发现11,026,692条原CCD正权重ray-condition在上游先穿折镜。该计数是跨波长/级次的条件光线历史，不是唯一光子或功率比例。

明确无厚度依赖见证：m44/588.241733770nm/ray0，prism_exit(index3)→camera_OAP(index4)线段在t=.6383262753打中折镜薄镜面，局部uv=[-6.4007529,16.0880364]mm，位于±75mm以内；该光线原报CCD权重.00034620035。OBB中心穿透/外侧/应有终点/反射离开/背面等5个控制均符合预期。由此拒绝以当前顺序追迹的正CCD作为物理接受证据。需保留v2并修正真实上游首交点mask，或限定新固定布局试点。已通知C与母线程，不做宽泛“C路线不可能”判断。

本次还独立检查早CCD平面，包括原代码j<5漏掉的cam→fold段，当前保存样本未发现早CCD命中；仍须代码/报告版本披露。固体包络测试假设背衬沿入射normal正向0..8mm；上述薄镜面反例不依赖此厚度假设。

## 证据

- review/route_AB_final_manifest_independent_audit_20261116_v1.json
- review/route_C_full_population_independent_audit_20261116_v1.json
- review/route_C_fold_occlusion_independent_audit_20261116_v1.json
- review/route_C_fold_witness_controls_20261116_v1.json

路径均相对work/01_simulation_models/optiland_three_routes_20261114_v1/。本轮root只写review及wiki，未修改分支原数据。L1实际审查执行及有限数值接口检查；实体失败反例成立，整体光学资格尚未建立。
'''
(w/'HANDOFF_AND_C_PHYSICAL_REVIEW_20261116_v1.md').write_text(s,encoding='utf-8')
with (b/'review/REPRODUCE.md').open('a',encoding='utf-8') as f:f.write('\n新增实际执行：audit_route_AB_final_manifest_20261116_v1.py对A18+B18交付项和A5984+B1628正式raw逐份重算SHA；全部匹配。audit_route_C_full_population_20261116_v1.py读取C完整1496条件，SHA/源人口/权重/正向/单位方向/损失终止/CCD索引检查全部一致，但不含全局物体遮挡资格。audit_route_C_fold_occlusion_20261116_v1.py实际读取全部1496raw，检查新增150x150x8mm折镜OBB上游挡光和早CCD；audit_route_C_fold_witness_controls_20261116_v1.py通过AST只复用box_hit函数并验证5控及薄镜面字面见证。输出同名JSON详见HANDOFF_AND_C_PHYSICAL_REVIEW_20261116_v1.md。全部原数据只读，依赖NumPy/SciPy/Optiland/threadpoolctl及原C只读参考raw，命令/解释器同本页。无新的native求解。\n')
with (w/'sources.md').open('a',encoding='utf-8') as f:f.write('\n- work/01_simulation_models/optiland_three_routes_20261114_v1/review/route_AB_final_manifest_independent_audit_20261116_v1.json：A/B最终清单及全正式raw独立SHA。\n- 同review/route_C_full_population_independent_audit_20261116_v1.json：C1496raw完整数值接口核验，非实体通过。\n- 同review/route_C_fold_occlusion_independent_audit_20261116_v1.json及route_C_fold_witness_controls_20261116_v1.json：C新增镜挡上游beam的全量与不依赖厚度的薄镜面反例/控制。\n')
with (w/'log.md').open('a',encoding='utf-8') as f:f.write('\n2026-11-16交付阶段：A/B原包和补充已回传母审查，root独立全文件哈希通过并查看PNG。C真实1496条件接口一致性全过，但root新增折镜实体遮挡检查发现约11.03M原CCD正权重条件光线先穿折镜，另给薄镜面字面反例及5控；已拒当前实体通过并限定C修正。完整目标仍active。\n')
with (w/'TASK_STATE.md').open('a',encoding='utf-8') as f:f.write('\n当前交付阶段：A/B最终包及补充已收到，母只读审查有记录；root A/B全部交付artifact+7612正式raw SHA全匹配。C从旧M1串线再次限定恢复，v15/fullband_camera_fold_v2实际1496条件已完成，接口核验全过但新增折镜上游实体遮挡约11.03M原CCD正权重条件光线，薄镜面亦有反例，等待C真实mask/候选修正。见HANDOFF_AND_C_PHYSICAL_REVIEW_20261116_v1.md；不得因此将C接受率或整体目标标为通过，等待C交付及母最终对照。\n')
print('handoff and physical rejection evidence recorded')
