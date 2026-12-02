from pathlib import Path
import json,hashlib
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';D=T/'dispatch';m=json.loads((D/'input_manifest_v1.json').read_text(encoding='utf8'));checks=[]
for row in m['inputs']:
 a=R/row['source'];b=R/row['snapshot'];s=hashlib.sha256(a.read_bytes()).hexdigest();t=hashlib.sha256(b.read_bytes()).hexdigest();checks.append({'source':row['source'],'source_hash_matches':s==row['sha256'],'snapshot_hash_matches':t==row['sha256']})
assert all(x['source_hash_matches'] and x['snapshot_hash_matches'] for x in checks)
report={'task_id':m['task_id'],'checks':checks,'conclusion':'11 frozen source/snapshot pairs match expected hashes. Packet integrity only; no simulation or acceptance pass.'}
(T/'review/packet_integrity_v1.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps({'source_snapshot_pairs_pass':len(checks)}))
