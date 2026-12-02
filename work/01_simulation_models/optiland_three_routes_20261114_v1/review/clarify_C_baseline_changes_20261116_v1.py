from pathlib import Path
import json
b=Path('work/01_simulation_models/optiland_three_routes_20261114_v1');w=Path('wiki/01_Projects/Optiland_Three_Routes_Review_20261114');area0=24.192*48.384;areaC=24.192*80.001
md=f'''# C相对共同基线的实际改动澄清 — 2026-11-16

本页是协调审查勘误，不更改C原始文件。C报告冻结模型段落的笼统“未扩大器件”不可解释为整个系统未变尺寸；以实际v15原生几何、1496raw和已核对CCD映射为准。

| 项目 | 共同基线 | C候选实际 | 结论 |
|---|---|---|---|
| 全芯/NA | 5×200µm、OD400µm、NA.22 | 相同 | 未缩源/降NA |
| 输出纤中心距 | .8mm | .45mm | 物理重排端口，旋转−59.729059° |
| 入口OAP | f75/D25/off25 | 相同 | 父焦距，不是每段实际传播距离 |
| OAP→echelle参考段 | 100mm | 200mm | 增加100mm自由传播段 |
| echelle清口径 | 50×40mm | 相同 | 不代表镜架/CAD已验证 |
| CaF2面与几何参考段 | 50×40mm、60°、45mm | 相同 | 45mm是玻璃内几何参考长度，非nL光程/厚度 |
| camera OAP | f450/D68/off50 | 相同 | 镜件清口径未增大 |
| 新回折镜 | 无 | 150×150mm清口径、8mm厚度假设 | 新元件、触及尺寸上限，真实造成上游遮挡 |
| CCD像元 | 1792×3584、13.5µm | 1792×5926、13.5µm | **高度扩大** |
| CCD有效面 | 24.192×48.384mm | 24.192×80.001mm | 有效面积{area0:.6f}→{areaC:.6f}mm²，即{areaC/area0:.6f}倍 |
| 重排器 | 无 | 132×10×10mm几何包络 | 导光/FRD/UV损耗未模拟 |

回折镜插在相机后的原焦程内，CCD按一次镜面反射变换，不能简单把150mm再次加到原相机→CCD总光程；实际路径应由raw逐段量距。系统焦距、光程、单元件实体尺寸与整机外壳包络必须分开。

C的实体遮挡修正后原意路径CCD为0，因此扩大有效面没有产生可接受的完整五纤谱；不由此断言所有C设计或150mm上限不可行。原C报告中含混尺寸句在最终横向报告中应由此表的实际变化取代。
'''
(b/'review/C_BASELINE_CHANGE_CLARIFICATION_20261116_v1.md').write_text(md,encoding='utf-8');(w/'C_BASELINE_CHANGE_CLARIFICATION_20261116_v1.md').write_text(md,encoding='utf-8');print(json.dumps({'C_active_area_mm2':areaC,'baseline_area_mm2':area0,'ratio':areaC/area0}))
