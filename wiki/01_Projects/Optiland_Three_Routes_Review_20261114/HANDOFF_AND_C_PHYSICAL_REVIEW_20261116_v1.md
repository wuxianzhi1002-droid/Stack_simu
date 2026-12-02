# A/B交付与C全带实体光路复核 — 2026-11-16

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

## A/B补充root复算

A6补充项/B12文件哈希独立匹配；A1496来源引用与root5984正式raw清单一致，3个实际raw宽度代理复算差为0。最差R90代理846.649在m116/F1/224.6931944444nm；最大Dλ90=.6882384695在m44/F5/588.9766254096nm，二者非同一最差条件、均非FWHM/仪器R。A另增效率公式勘误显式包含入口OAP反射与bulk exp[-alpha L_ray]，两文件独立SHA/bytes吻合；保留原supplement（manifest的preserved reference文字作为注释解析）。已通知母线程。证据review/AB_supplements_independent_audit_20261116_v1.json及A_efficiency_erratum_independent_check_20261116_v1.json。

C交叉账目：root独立累加1496正式checkpoint原CCD正权重计数11,026,692，恰等于root上游折镜body影响原CCD计数11,026,692，差0；故按当前实体mask原保存的每条接受CCD路径均不成立，预期修正接受图全零。不是光子数，也不是包含任意多次反射杂散的完整非顺序总功率。证据review/C_fold_ledger_crosscheck_20261116_v1.json，已发C独立校验。

## A返程再次命中交叉光栅 — 全5984条件

独立用实际d25/v6与d50/v7各自平面/基向量、140×140mm清口径检查camera(index5)→CCD(index6)，四支路每个1496条件均有原CCD路径先再次撞交叉光栅。

| 支路 | 原CCD正权重条件光线历史 | 返回光栅后仍被原程序计CCD | 7480纤×λ中剔除该交互后原单pass路径为零 |
|---|---:|---:|---:|
|d25_q0|8719125|7694245|5511|
|d25_q1|9654755|9325237|6448|
|d25_q2|9969716|9668219|6421|
|d50_q1|8347180|7668380|5918|

这里只否定原single-pass顺序路径。二次光栅会再衍射/反射，不能等同吸收，也不能称完整非顺序总功率为零；剔除后的正权重仅是还需其他全局实体检查的上界。原A1碰撞、几何CCD收光及R90应标反事实，不是实物接收/分辨率。证据review/route_A_return_grating_interaction_audit_20261116_v1.json。A已另存五条件独立样本和勘误，原包保留。

同一d25参考几何中，camera片中心和CCD中心在交叉光栅平面的相反侧，符号距离分别−55.486mm与+114.748mm，解释回程必过该无限平面。沿既定post-grating轴整块刚移、仅令CCD中心到camera侧需再移413.611mm，令整块139.968mm有效CCD到同侧需647.386mm；只是参考半空间避让预算、不是完整新模型或普遍最小光程。总间距本就允许调整，这个失败本身不证明150mm实体约束不可行，不能据此要求放宽上限。来源review/route_A_reference_halfspace_budget_20261116_v1.json。

C producer overlay root全量1496 readback已实际完成，ID/λ/first-segment/修正矩阵/CCDmask无差异，接受原意路径0。来源review/route_C_overlay_full_readback_20261116_v1.json含每overlay SHA。C初版PNG已看，存在字面\n及说明跨轴溢出，已请求保留v1并生成v2。C效率链显式bulk吸收因子补全也已请求，不进行native重算。

## C最终包及共同冻结数据复核

C最终manifest d59afdf6584b912f3751feb1b22029b91797b68645dcecae58cfcbdfc4bfe067、4788文件与母冻结manifest ae7f4abdb19ea5b6699a4ca4699f6a0a4cb05afa948a117b9b5a56a24222182a、4099登记文件，root独立全量size/SHA/sidecar及manifest前后不变检查均通过。C与mother分别有11/9个不在清单中的__pycache__，未删除、不判定生成时点，不作为科学证据；所有登记模型/数据均一致。来源review/final_C_and_frozen_archive_independent_audit_20261116_v1.json。

C图v2实际目视通过：换行真实、红字说明在右轴内不跨左图，原v1保留。C报告笼统“未扩大器件”有歧义，实际CCD高度扩大且新增折镜/重排器，root另做C_BASELINE_CHANGE_CLARIFICATION_20261116_v1.md供最终表引用，未篡改producer原包。母线程已收到全部审查，正在完成最终对照。
