from pathlib import Path
import hashlib,json,numpy as np
p=Path(__file__).resolve().parent
old=p/'order_044_native_v1.npz'; diag=p/'order_044_native_v4p3.npz'; out=p/'order_044_native_merged_v1.npz'; meta=p/'order_044_merge_provenance_v1.json'
assert not out.exists() and not meta.exists()
a=np.load(old); b=np.load(diag)
for key in ('wavelength_nm','ray_id','ray_weights','source_position_mm','holdout_lambda_nm'):
 assert np.array_equal(a[key],b[key]),key
for key in ('valid','holdout_valid'):
 assert np.array_equal(a[key],b[key]),key
for key in ('path_status','holdout_path_status'):
 assert np.isin(b[key],[1,2]).all(),key
stats={}
for key in ('coords_mm','holdout_coords_mm','calibration_coords_mm'):
 stats[key+'_max_difference_mm']=float(np.max(np.linalg.norm(a[key]-b[key],axis=-1)))
 assert stats[key+'_max_difference_mm']<1e-7,(key,stats)
data={k:a[k] for k in a.files}
for key in ('path_status','holdout_path_status','ccd_hit','loss_status'):
 data[key]=b[key]
np.savez_compressed(out,**data)
def sha(x): return hashlib.sha256(x.read_bytes()).hexdigest()
meta.write_text(json.dumps({'primary_cache':old.name,'primary_sha256':sha(old),'supplemental_path_diagnostics':diag.name,'diagnostics_sha256':sha(diag),'merged_cache':out.name,'merged_sha256':sha(out),'statistics':stats,'interpretation':'Original science and calibration coordinates retained. Diagnostics repeat 16 conditions including holdout, while endpoint science is reused from stage1. Path 1 is sampled OAP turn inference; path 2 is stage1 stop diagnostic.'},indent=2),encoding='utf8')
print(meta.read_text())
