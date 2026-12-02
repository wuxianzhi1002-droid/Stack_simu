from pathlib import Path
import json
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';D=T/'dispatch';O=T/'review';W=R/'wiki/01_Projects/Optiland_Three_Routes_Review_20261114'
a=json.loads((O/'pixel_overlap_witness_details_v1.json').read_text())
for x in a:x['positive_ray_points_distance_mm']=x.pop('center_ray_points_distance_mm');x['metadata_note']='v1 field name corrected: points are finite positive-weight sample rays, not chief/center rays; coordinates and distances unchanged.'
(O/'pixel_overlap_witness_details_v2.json').write_text(json.dumps(a,indent=2),encoding='utf8')
ref='''# 已核实的公开来源提示（2026-11-15）

本文件是协调审查的初始资料提示，不是任何路线已完成效率验证，不是采购推荐。子线程仍须对所选实际型号/材料、AOI、偏振、有效口径和全带响应进行建模和检查。

## UV分束镜的证据边界

原厂IDEX/Semrock《High Performance Optical Filter Catalog》，2026年7月Issue1.0，第47页（PDF零起页46）的FF310-Di01-25x36：标称边缘310nm；平均反射>98%的规格区间255–295nm；平均透射>90%的区间315–600nm；尺寸25.2×35.6mm、厚1.05mm。该表没有保证200–255nm的反射，也不能用其保证295–315nm过渡段的最小总效率或无缝拼接。

同目录第55页（PDF零起页54）UV/IR激光分束镜注明45°使用；R266、R325条目从230nm等区间起列。不能将这些条目的激光/平均反射带外推成200nm全带效率。

原厂URL：https://www.idex-hs.com/docs/default-source/catalogs/semrock-high-performance-optical-filter-catalog.pdf 。已实际展开并定位条目，不采用旧代理目录替代当前表。需要200–300nm分路仍需更适合的原厂数据、透明镀膜计算或注明定制/未验证风险。

另查Dichroptics自己的300nm长通页面：https://dichroptics.com/products/DX-DI-300-25x36.html 。页面有典型透射图/CSV和25.2×35.6×1mm、45°信息，但无200–300nm反射最低值、吸收或偏振/角度曲线的明确全带保证。典型T曲线不能自动当R=1−T（可能有吸收和散射）；不将此页面作为UV效率通过证据。

## 工具与公式来源

Newport光栅物理/分辨本领资料：https://www.newport.com/t/grating-physics/f/plane-holographic-reflection-gratings/ 与 https://www.newport.com/n/resolving-power 。公式数值筛查以本任务实际Python等式为准，不把产品光栅理论R=mN当作包含全芯/像差/PSF后的仪器分辨率。

常规web工具本轮数次连接失败；工具发现列表中的search_service_web_run连接器可正常检索及展开原厂PDF。子线程可按工具描述使用system2_search_query/open/find，不要因为一个工具连接失败就编造效率曲线。
'''
(D/'PUBLIC_REFERENCE_NOTES_v1.md').write_text(ref,encoding='utf8')
for route in 'ABC':
 p=D/f'FORK_{route}_PROMPT_v2.md';s=p.read_text(encoding='utf8')+'\n公开来源补充：dispatch/PUBLIC_REFERENCE_NOTES_v1.md（已展开的2026原厂UV分束规格与明确未覆盖区间；只是来源提示）。\n'
 (D/f'FORK_{route}_PROMPT_v3.md').write_text(s,encoding='utf8')
p=D/'thread_registry_v1.json';d=json.loads(p.read_text(encoding='utf8'));d['mother_stage0_turn_id']='01a1dace-9d93-7750-b73b-4ad33b5d36df';d['mother_wait_cursor']='048c97bf-c76c-4f4f-8700-292c6ca23b11:515';d['mother_observed_status']='active: 88x17 native primary scan complete; guards/refinement/report still pending';d['coordinator_review']='review/full_native_population_audit_v1.json: all1496 raw hashes and11489280 source populations independently checked; finite pixel alias witnesses; no full gate pass.';d['scope_correction']='Previous parent turn ended on wrong historical M1 task; coordinator rejected that substitute and sent correction. Current turn explicitly returned to new f75 task, continued saved checkpoints. No fork before actual new READY.';d['pending_fork_prompt_version']='v3';p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
with (W/'TASK_STATE.md').open('a',encoding='utf8') as f:f.write('\n2026-11-15：旧母线程曾误回旧M1归档任务，已明确纠偏并拒绝以旧结果替代新f75基线；新turn为01a1dace-9d93-7750-b73b-4ad33b5d36df。真实主扫描88×17×7680已完成。协调独立核验1496个raw哈希、11489280条件人口、逐面非增长权重和CCD像元mask，全部通过；发现明确同像元跨级/跨纤反例及493个零CCD纤维×波长条件。这是基线失败的有限采样证据，不是PSF/最小间隙连续证明。母线程仍active进行guard/局部加密/报告；COMMON_BASELINE_READY未交付，尚未fork。后续fork必须使用dispatch/FORK_A/B/C_PROMPT_v3.md和统一合同；包括源人口复用、任务身份和原厂UV来源提示。\n')
with (W/'log.md').open('a',encoding='utf8') as f:f.write('\n完成主扫描全人口独立审核；保存解析双光栅倍频别名守卫22对（非原生候选）和原厂UV来源提示。保留元数据v1并生成v2改正“center_ray”命名，数值未改。当前等待共同基线READY，未派发路线。\n')
print('Updated durable continuation state and prepared fork prompt v3.')
