from pathlib import Path
p=Path('work/01_simulation_models/optiland_three_routes_20261114_v1/mother/synthesis/THREE_ROUTE_SYNTHESIS_v2.md')
s=p.read_text(encoding='utf-8')
needle='- **A候选：**'
para='''受限近Littrow规划估算（不是原生验收）：假设均匀全芯200µm圆芯、NA=0.22、入口接受率40%、入射角46°且不做像切分。150mm投影光栅长度时，准直焦距约370.8mm、束径约104.2mm，600nm理想均匀圆芯几何FWHM约0.1353nm；不切分而达到0.04nm，估算需准直焦距约1254.5mm、束径约352.5mm、投影光栅约507.5mm。若投影光栅仍限制150mm，等效狭缝宽度需压缩约3.38倍。该值不是通用下界；3.38倍是宽度压缩系数，不代表通道数或简单四切片必通过，切片条带profile、PSF和etendue需验证；507.5mm是该组假设下的规划值，不代表所有架构必须放宽150mm。来源为review/paraxial_resolution_screen_v1.json和dispatch/PARAXIAL_SCREENING_NOTE_v1.md。\n\n'''
assert needle in s and '受限近Littrow规划估算' not in s
p.write_text(s.replace(needle,para+needle,1),encoding='utf-8')
