from pathlib import Path
import json
R=Path.cwd();D=R/'work/01_simulation_models/optiland_three_routes_20261114_v1/dispatch'
p=Path(r'C:/Users/wuxianzhi/.codex/sessions/2026/11/14/rollout-2026-11-14T23-42-34-01a1dab9-87b3-7c73-a882-d7d59311c9d6.jsonl')
found=False
for line in p.open(encoding='utf8'):
 rec=json.loads(line);payload=rec.get('payload',{})
 if payload.get('type')!='function_call' or payload.get('name')!='functions.exec':continue
 a=payload.get('arguments','')
 if isinstance(a,str) and "T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1'" in a and "assert not dst.exists(),dst" in a:
  start=a.index("@'\\n")+len("@'\\n") if "@'\\n" in a else -1
  end=a.index("\\n'@ |",start) if start>=0 else -1
  if start>=0:
   encoded='"'+a[start:end]+'"'
   source=json.loads(encoded)
   (D/'prepare_dispatch_v1.py').write_text(source,encoding='utf8');found=True;break
print(json.dumps({'saved_actual_preparation_source':found}))
