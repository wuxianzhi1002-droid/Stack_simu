"""Read-only SHA256 comparison of existing remote fields, no job submission."""
import subprocess,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/remote_input_audit_01';M=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/freeze_01/manifest.json'
if O.exists():raise FileExistsError(O)
manifest=json.loads(M.read_text(encoding='utf8'));remote='/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1/data';cmd=['ssh','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=12','GPU-cloud4090',f'sha256sum {remote}/field_*.npz {remote}/field_*.json'];p=subprocess.run(cmd,text=True,capture_output=True,check=True);got={line.split(None,1)[1].split('/')[-1]:line.split(None,1)[0] for line in p.stdout.splitlines()};rows=[]
for f in manifest['fields']:
 for typ in ('field','metadata'):
  e=f[typ];name=Path(e['path']).name;rows.append({'file':name,'expected_sha256':e['sha256'],'remote_sha256':got.get(name),'match':got.get(name)==e['sha256']})
O.mkdir(parents=True);report={'scope':'Read-only hash audit of previously existing remote files; no file sync or physical model run.','remote_data':remote,'count':len(rows),'all_match':all(q['match'] for q in rows),'rows':rows};(O/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in report.items() if k!='rows'},indent=2));
if not report['all_match']:raise ValueError('remote frozen field mismatch')
