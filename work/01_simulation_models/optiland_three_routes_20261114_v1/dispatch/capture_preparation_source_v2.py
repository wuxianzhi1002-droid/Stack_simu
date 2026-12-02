from pathlib import Path
import json,re
R=Path.cwd();D=R/'work/01_simulation_models/optiland_three_routes_20261114_v1/dispatch'
p=Path(r'C:/Users/wuxianzhi/.codex/sessions/2026/11/14/rollout-2026-11-14T23-42-34-01a1dab9-87b3-7c73-a882-d7d59311c9d6.jsonl')
found=False
for line in p.open(encoding='utf8'):
 rec=json.loads(line);payload=rec.get('payload',{})
 if payload.get('type')!='custom_tool_call' or payload.get('name')!='exec':continue
 a=payload.get('input','')
 if isinstance(a,str) and "T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1'" in a and 'assert not dst.exists(),dst' in a:
  m=re.search(r'\bcmd:\s*("(?:\\.|[^"\\])*")',a)
  if not m:continue
  cmd=json.loads(m.group(1));start=cmd.index("@'\n")+3;end=cmd.index("\n'@ |",start)
  (D/'prepare_dispatch_v1.py').write_text(cmd[start:end],encoding='utf8');found=True;break
print(json.dumps({'saved_actual_preparation_source':found}))
