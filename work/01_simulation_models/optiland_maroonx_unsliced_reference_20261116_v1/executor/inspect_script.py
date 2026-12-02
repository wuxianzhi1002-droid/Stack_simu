from pathlib import Path
s=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/stage_a_scan_v2.py').read_text(encoding='utf-8')
print('calc',s.find('def calc('),'subsequent',s.find('start=time.time()',s.find('def calc(')),'len',len(s))
print(s[-80:].encode('unicode_escape').decode())
