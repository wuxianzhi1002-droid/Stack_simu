from pathlib import Path
import hashlib,json
T=Path('work/01_simulation_models/optiland_three_routes_20261114_v1')
W=Path('wiki/01_Projects/Optiland_Three_Routes_Review_20261114/mother')
a=T/'mother/synthesis/THREE_ROUTE_SYNTHESIS_v1.md'
b=T/'mother/synthesis/THREE_ROUTE_SYNTHESIS_v2.md'
c=W/'THREE_ROUTE_SYNTHESIS_20261116_v2.md'
assert not b.exists() and not c.exists(), 'Preserve any existing v2; inspect instead'
s=a.read_text(encoding='utf-8')
s=s.replace('# 三路线横向审查与阶段结论','# 三路线横向审查与阶段结论 v2',1)
s=s.replace('路线/实测候选','路线/仿真候选')
s=s.replace('相邻级余量−1.157115mm，跨级纤间余量−1.416708mm','相邻级边缘净空−1.157115mm、对应缺口1.197615mm；跨级纤间边缘净空−1.376208mm、对应缺口1.416708mm')
s=s.replace('只有在任务再次授权后，才可尝试','后续可评估')
s=s.replace('当前四支路返程命中审计并不授权无限重设计；它仅指出固定设计传播缺失。','当前四支路返程命中审计只指出固定设计传播缺失；未执行新重设计。')
s=s.replace('硬件成本至少高于单CCD，但无报价','大面积CCD有供应及成本风险，但无报价，面积倍率不是成本倍率')
s=s.replace('本母线程已将C manifest 4785项重新计算SHA/bytes，全部匹配；','母线程先期核验C manifest 4785项。最终C manifest为4788项，SHA256 d59afdf6584b912f3751feb1b22029b91797b68645dcecae58cfcbdfc4bfe067，root最新全量SHA/bytes核验全部匹配（review/final_C_and_frozen_archive_independent_audit_20261116_v1.json）；')
s += """
## v2补充：复杂度与成本定性评级

| 路线 | 复杂度 | 成本风险 | 依据 |
|---|---|---|---|
| A | 很高 | 很高 | 大口径UV交叉光栅、148mm OAP与139.968mm见方探测器；需处理寄生级次及二次光栅交互。 |
| B | 很高 | 高至很高 | 三套光谱链/CCD/电控与同步热稳、跨通道拼接，UV分色膜可能定制。 |
| C | 高 | 高 | 完整光纤重排、FRD/损耗标定、额外回折镜及加高CCD，固定光路仍需重设计。 |

以上为结构及供应风险的定性评级，没有采购报价；有效探测面积倍率不等于成本倍率。C相对基线实际将OAP至光栅参考间距100→200mm，新增150mm折镜，CCD由24.192×48.384增为24.192×80.001mm，面积1935.384192mm²（1.6534598214倍）；不能表述为后续全部器件未改变。

## v2补充：限定模型下的分辨率与通量尺寸预算

来源为review/paraxial_resolution_screen_v1.json及dispatch/PARAXIAL_SCREENING_NOTE_v1.md。在200µm全芯、NA0.22、40%角向接受、46°近Littrow、均匀圆芯且不切分的规划模型下，150mm投影光栅对应准直焦距约370.8mm、束径104.2mm，600nm理想几何FWHM约0.1353nm。若同类不切分布局达到0.04nm，规划值约为f_col=1254.5mm、束径352.5mm、投影光栅507.5mm；另一表达是等效狭缝宽度压缩约3.38倍。

这只是限定假设的规划估算，不是所有架构的普遍下界，也不是证明必须放宽150mm或简单4切片必通过。3.38是等效宽度压缩系数，不是分路通道数量。真实条带亮度分布、PSF、像元积分、切分后级次/光纤布局均需重新验证。

本v2为已有v1负结果的文档修正；不新增原生追迹、不改原raw、冻结母基线或子路线包。最终比较研究交付可以完成，合格仪器设计仍未完成。
"""
b.write_text(s,encoding='utf-8')
c.write_text(s,encoding='utf-8')
for name,line in [('sources.md','2026-11-16 最终v2：mother/synthesis/THREE_ROUTE_SYNTHESIS_v2.md；C最新4788项root归档核验和受限近轴筛查来源见正文。'),('log.md','2026-11-16 v2修正候选标签、净空/缺口、C清单数、复杂度成本评级与近轴预算；v1保留，无新追迹。'),('TASK_STATE.md','最终v2已交付；三当前候选均未通过，完成允许负结果的横向比较，未获得合格仪器；停止本轮。')]:
 with (W/name).open('a',encoding='utf-8') as f:f.write('\n'+line+'\n')
with (T/'mother/synthesis/TASK_STATE.md').open('a',encoding='utf-8') as f:f.write('\n2026-11-16 最终v2已保存，原v1保留；未新增光学追迹。比较研究交付完成，整机性能未通过。\n')
print(json.dumps({'work':str(b),'wiki':str(c),'sha256':hashlib.sha256(b.read_bytes()).hexdigest()},ensure_ascii=False))
