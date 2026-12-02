from pathlib import Path
root=Path(r"D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu")
wd=root/'work/01_simulation_models/optiland_three_routes_20261114_v1/mother/synthesis'
wi=root/'wiki/01_Projects/Optiland_Three_Routes_Review_20261114/mother'
extra='''\n## v2补充：复杂度与成本定性评级\n\n| 路线 | 复杂度 | 成本风险 | 依据 |\n|---|---|---|---|\n| A | 很高 | 很高 | 大口径UV交叉光栅、148mm OAP与139.968mm见方探测器；需处理寄生级次及二次光栅交互。 |\n| B | 很高 | 高至很高 | 三套光谱链/CCD/电控与同步热稳、跨通道拼接，UV分色膜可能定制。 |\n| C | 高 | 高 | 完整光纤重排、FRD/损耗标定、额外回折镜及加高CCD，固定光路仍需重设计。 |\n\n以上为结构及供应风险的定性评级，没有采购报价；有效探测面积倍率不等于成本倍率。C相对基线实际将OAP至光栅参考间距100→200mm，新增150mm折镜，CCD由24.192×48.384增为24.192×80.001mm，面积1935.384192mm²（1.6534598214倍）；不能表述为后续全部器件未改变。\n'''
for p in [wd/'THREE_ROUTE_SYNTHESIS_v2.md',wi/'THREE_ROUTE_SYNTHESIS_20261116_v2.md']:
 s=p.read_text(encoding='utf-8')
 if '## v2补充：复杂度与成本定性评级' not in s: p.write_text(s+extra,encoding='utf-8')
with (wd/'TASK_STATE.md').open('a',encoding='utf-8') as f:f.write('\n补充：v2列明A/B/C复杂度与成本风险定性（无报价），并更正C的100→200mm间距、新增150mm折镜及CCD面积变化。\n')
with (wi/'log.md').open('a',encoding='utf-8') as f:f.write('\nv2补充列明A/B/C复杂度和成本风险定性，并注明C的间距、折镜及CCD面积变化。\n')
print('supplement appended')
