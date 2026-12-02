"""Validate the narrowly scoped cache repair and preserve original manifest."""
import hashlib
import json
import numpy as np
from pathlib import Path
import run

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()

old=json.loads((run.OUT/'manifest.json').read_text(encoding='utf-8'))
backup=Path(__file__).with_name('run_before_cache_fix_20261010.py')
assert digest(backup)==old['runner_sha256']
for name,expected in old['protected_hashes'].items(): assert digest(Path(name))==expected
truth=np.array([100.173,.0011,-.0007])
integer=run.spatial_cache_key(run.pilot.config(truth,200,600))
floating=run.spatial_cache_key(run.pilot.config(truth,200.,600.))
assert integer==floating=='d1495f14e3eaf1ce1fac'
assert integer!=run.spatial_cache_key(run.pilot.config(truth+[.001,0,0],200,600))
assert integer!=run.spatial_cache_key({**run.pilot.config(truth,200,600),'hsq_nm':31.})
node_dir=run.OUT/('nodes_'+integer)
node_files=sorted(node_dir.glob('node_*.npz'))
assert len(node_files)==643
source_files=[run.OUT/'observations.npz',run.OUT/('spatial_'+integer+'.npz'),
              run.OUT/'generation.json',run.OUT/'manifest.json']
source_hashes={p.name:digest(p) for p in source_files}
node_hashes={p.name:digest(p) for p in node_files}
window=run.FullBand(200.,600.)
actual=window.spatial(truth,'repair_regression_reuse')
with np.load(run.OUT/'observations.npz',allow_pickle=False) as a:
    assert actual.shape==(5,20001)
    assert np.array_equal(actual,a['spectra'])
    assert np.isfinite(actual).all()
assert source_hashes=={p.name:digest(p) for p in source_files}
assert node_hashes=={p.name:digest(p) for p in node_files}
result=dict(validated=True,repair_date='2026-10-10',
    previous_runner_sha256=old['runner_sha256'],repaired_runner_sha256=digest(Path(run.__file__)),
    reason='Normalize start_nm/stop_nm to float for cache identity; preserve original equations, physical parameters and data',
    normalized_key=integer,source_hashes=source_hashes,node_hashes=node_hashes,
    regression=dict(integer_float_same_key=True,changed_geometry_different_key=True,
                    changed_material_different_key=True,cached_observation_max_difference_R=0.,
                    completed_nodes_reused=643,observation_shape=list(actual.shape),original_data_unchanged=True))
run.save('cache_index_repair_20261010.json',result)
new={**old,'runner_sha256':result['repaired_runner_sha256']}
assert run.compatible_manifest(old,new)
assert not run.compatible_manifest(old,{**new,'output_step_nm':.04})
assert not run.compatible_manifest(old,{**new,'runner_sha256':'unexpected'})
print(json.dumps({k:v for k,v in result.items() if k!='node_hashes'},ensure_ascii=False,indent=2))
