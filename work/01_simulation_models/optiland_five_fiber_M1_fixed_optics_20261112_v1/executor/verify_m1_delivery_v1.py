import json, hashlib, pathlib, sys
import numpy as np
root=pathlib.Path(r'work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1')
out=root/'executor'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
base=root/'dispatch/baseline_M1_fixed_v1.json'
frozen=root/'dispatch/frozen_inputs_v1.json'
manifest_path=out/'manifest_M1_v2.json'
manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
fj=json.loads(frozen.read_text(encoding='utf-8'))
checks=[]
for item in fj['inputs']:
 p=pathlib.Path(item['path']); checks.append({'path':item['path'],'exists':p.is_file(),'bytes_ok':p.is_file() and p.stat().st_size==item['bytes'],'sha_ok':p.is_file() and sha(p)==item['sha256']})
base_expected=next(x['sha256'] for x in fj['inputs'] if x['path'].endswith('baseline_M1_fixed_v1.json'))
listed=[]
for item in manifest['files']:
 p=out/item['path']
 listed.append({'path':item['path'],'ok':p.is_file() and p.stat().st_size==item['bytes'] and sha(p)==item['sha256']})
raw=out/'raw'
formal=sorted(raw.glob('M1_m*_formal_v1.npz'))
virtual=sorted(raw.glob('M1_m*_virtual_v1.npz'))
orders=[int(p.name.split('_m')[1].split('_')[0]) for p in formal]
sample=np.load(raw/'M1_m065_formal_v1.npz')
summary={'baseline_actual_sha256':sha(base),'baseline_matches_frozen_manifest':sha(base)==base_expected,'frozen_input_checks':checks,'manifest_file_count':len(manifest['files']),'manifest_listed_all_hashes_ok':all(x['ok'] for x in listed),'manifest_bad_files':[x['path'] for x in listed if not x['ok']],'manifest_sidecar_ok':manifest_path.with_suffix('.sha256').read_text().split()[0]==sha(manifest_path),'formal_order_file_count':len(formal),'virtual_order_file_count':len(virtual),'orders_are_44_to_131':orders==list(range(44,132)),'sample_raw_keys':list(sample.files),'sample_array_shapes':{k:list(sample[k].shape) for k in sample.files},'sample_ray_histories_per_formal_order':int(np.prod(sample['weight'].shape)) if 'weight' in sample else None}
log=out/'logs/delivery_audit_v1.json'
log.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
if not summary['baseline_matches_frozen_manifest'] or not all(x['exists'] and x['bytes_ok'] and x['sha_ok'] for x in checks) or not summary['manifest_listed_all_hashes_ok'] or not summary['manifest_sidecar_ok'] or not summary['orders_are_44_to_131'] or len(formal)!=88 or len(virtual)!=88: raise SystemExit(1)
