from pathlib import Path
import json,hashlib
p=Path(r'work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/executor/supplement_v1')
report=p/'route_A_supplement_v1.md'; t=report.read_text(encoding='utf-8'); t += '\nReproduction instructions: `REPRODUCE.md`.\n'; report.write_text(t,encoding='utf-8')
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as s:
  for b in iter(lambda:s.read(1048576),b''): h.update(b)
 return h.hexdigest()
files=['build_supplement_v1.py','finalize_supplement_v1.py','route_A_supplement_v1.md','REPRODUCE.md','results/route_A_supplement_v1.json','results/route_A_geometric_widths_v1.csv']
entries=[]
for rel in files:
 f=p/rel; entries.append({'path':rel,'bytes':f.stat().st_size,'sha256':sha(f)})
j=json.loads((p/'results/route_A_supplement_v1.json').read_text(encoding='utf-8'))
m={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01_A','version':'supplement_v1','created_date':'2026-11-16','artifact_files':entries,'input_branch':'d25 q=+1','input_conditions':j['conditions'],'raw_sha_verified':j['raw_sha_verified_count'],'raw_hashes':j['raw_sha256'],'manifest_scope':'versioned addendum only; does not replace main report or main manifest','validation':'1496 existing native raw files SHA-256 rechecked against their summary; no new Optiland trace; artifact SHA self-check below','self_check':[]}
for x in entries:
 f=p/x['path']; m['self_check'].append({'path':x['path'],'passed':f.stat().st_size==x['bytes'] and sha(f)==x['sha256']})
assert all(x['passed'] for x in m['self_check'])
(p/'results'/'route_A_supplement_manifest_v1.json').write_text(json.dumps(m,indent=2)+'\n',encoding='utf-8')
# Update only the route_A root state reference to the supplement manifest.
st=Path(r'work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/TASK_STATE.md')
s=st.read_text(encoding='utf-8'); s=s.replace('`executor/supplement_v1/results/`','`executor/supplement_v1/results/` (manifest: `results/route_A_supplement_manifest_v1.json`)'); st.write_text(s,encoding='utf-8')
print(json.dumps({'manifest_entries':len(entries),'all_passed':all(x['passed'] for x in m['self_check']),'raw_hashes':len(m['raw_hashes'])}))
