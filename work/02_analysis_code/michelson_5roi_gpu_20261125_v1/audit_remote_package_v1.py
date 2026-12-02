"""Verify extracted GPU control allowlist against local hashes; read only."""
import json,subprocess,shlex
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];B=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1';O=B/'remote_package_audit_01';remote='/mnt/stack_simu_data/STACK_simu/michelson_5roi_gpu_20261125_v1'
if O.exists():raise FileExistsError(O)
entries=[]
for n in ('control_package_01','control_package_200_01'):entries+=json.loads((B/n/'manifest.json').read_text())['files']
cmd='sha256sum '+' '.join(shlex.quote(remote+'/'+x['path']) for x in entries);p=subprocess.run(['ssh','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','GPU-cloud4090',cmd],capture_output=True,text=True,check=True);got={line.split(None,1)[1]:line.split(None,1)[0] for line in p.stdout.splitlines()};rows=[{'path':x['path'],'expected_sha256':x['sha256'],'remote_sha256':got.get(remote+'/'+x['path']),'match':got.get(remote+'/'+x['path'])==x['sha256']} for x in entries];O.mkdir();r={'scope':'Read-only comparison of explicit extracted control package files.','count':len(rows),'all_match':all(x['match'] for x in rows),'rows':rows};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2));
if not r['all_match']:raise ValueError('extracted control mismatch')
