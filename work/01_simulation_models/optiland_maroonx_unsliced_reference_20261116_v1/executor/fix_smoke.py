from pathlib import Path
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/smoke_stage_a.py')
s=p.read_text(encoding='utf-8').replace("for o in cache[(v[2],v[1])])","for o in cache[(v[2],v[1])][1])")
p.write_text(s,encoding='utf-8')
