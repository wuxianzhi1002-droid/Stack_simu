from pathlib import Path
wd=Path('work/01_simulation_models/optiland_three_routes_20261114_v1/mother/synthesis')
wi=Path('wiki/01_Projects/Optiland_Three_Routes_Review_20261114/mother')
for p in [wd/'THREE_ROUTE_SYNTHESIS_v1.md',wd/'THREE_ROUTE_SYNTHESIS_v2.md',wi/'THREE_ROUTE_SYNTHESIS_20261116.md',wi/'THREE_ROUTE_SYNTHESIS_20261116_v2.md',wd/'TASK_STATE.md',wd/'sources_v2.md',wi/'sources.md',wi/'log.md']:
 print(p.exists(),p.as_posix(),p.stat().st_size)
s=(wd/'THREE_ROUTE_SYNTHESIS_v2.md').read_text(encoding='utf-8')
w=(wi/'THREE_ROUTE_SYNTHESIS_20261116_v2.md').read_text(encoding='utf-8')
checks={
 'label':'路线/仿真候选' in s,
 'clearance':all(v in s for v in ['−1.157115mm','1.197615mm','−1.376208mm','1.416708mm']),
 'archive':'4788项' in s and 'd59afdf6584b912f3751feb1b22029b91797b68645dcecae58cfcbdfc4bfe067' in s,
 'paraxial':all(v in s for v in ['370.8mm','104.2mm','0.1353nm','1254.5mm','352.5mm','507.5mm','3.38倍']),
 'complexity_cost':all(v in s for v in ['A | 很高 | 很高','B | 很高 | 高至很高','C | 高 | 高','不等于成本倍率']),
 'c_changes':all(v in s for v in ['100→200mm','150mm折镜','1.6534598214倍']),
 'wiki_sync':'507.5mm' in w and 'C | 高 | 高' in w,
 'no_auth':'只有在任务再次授权后' not in s
}
print(checks)
