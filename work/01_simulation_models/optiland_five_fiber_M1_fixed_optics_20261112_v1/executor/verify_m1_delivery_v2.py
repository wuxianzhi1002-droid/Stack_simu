import json, hashlib, pathlib
import numpy as np
root=pathlib.Path(r'work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1'); out=root/'executor'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
base=root/'dispatch/baseline_M1_fixed_v1.json'; frozen=root/'dispatch/frozen_inputs_v1.json'; mp=out/'manifest_M1_v2.json'
manifest=json.loads(mp.read_text(encoding='utf-8')); fj=json.loads(frozen.read_text(encoding='utf-8'))
checks=[]
for x in fj['inputs']:
 p=pathlib.Path(x['path']); checks.append({'path':x['path'],'exists':p.is_file(),'bytes_ok':p.is_file() and p.stat().st_size==x['bytes'],'sha_ok':p.is_file() and sha(p)==x['sha256']})
expected=fj['new_baseline']['sha256']; listed=[]
for x in manifest['files']:
 p=out/x['path']; listed.append({'path':x['path'],'ok':p.is_file() and p.stat().st_size==x['bytes'] and sha(p)==x['sha256']})
raw=out/'raw'; formal=sorted(raw.glob('M1_m*_formal_v1.npz')); virtual=sorted(raw.glob('M1_m*_virtual_v1.npz')); orders=[int(p.name.split('_m')[1].split('_')[0]) for p in formal]
sample=np.load(raw/'M1_m065_formal_v1.npz')
summary={'baseline_actual_sha256':sha(base),'baseline_matches_frozen_manifest':sha(base)==expected,'frozen_input_checks':checks,'manifest_file_count':len(manifest['files']),'manifest_listed_all_hashes_ok':all(x['ok'] for x in listed),'manifest_bad_files':[x['path'] for x in listed if not x['ok']],'manifest_sidecar_ok':mp.with_suffix('.sha256').read_text().split()[0]==sha(mp),'formal_order_file_count':len(formal),'virtual_order_file_count':len(virtual),'orders_are_44_to_131':orders==list(range(44,132)),'sample_raw_keys':list(sample.files),'sample_array_shapes':{k:list(sample[k].shape) for k in sample.files}}
(out/'logs/delivery_audit_v2.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); print(json.dumps(summary,ensure_ascii=False,indent=2))
if not summary['baseline_matches_frozen_manifest'] or not all(x['exists'] and x['bytes_ok'] and x['sha_ok'] for x in checks) or not summary['manifest_listed_all_hashes_ok'] or not summary['manifest_sidecar_ok'] or not summary['orders_are_44_to_131'] or len(formal)!=88 or len(virtual)!=88: raise SystemExit(1)
