"""Readback of exact-input checkpoint NPZ only; no model evaluations."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
ap=argparse.ArgumentParser();ap.add_argument('--snapshot',type=Path,required=True);a=ap.parse_args()
cases={'large_tilt':[100.37,.0045,-.0043],'upper_edge':[104.94,.0037,-.0031],
       'interior_A':[100.24,.0013,-.0009],'interior_B':[99.87,-.002,.003],
       'zero_tilt':[101.16,0,0],'lower_edge':[95.06,-.0035,.0027]}
rows=[]
for directory in sorted((a.snapshot/'output').glob('checkpoints_*/*')):
    if not directory.is_dir():continue
    name=directory.parent.name.removeprefix('checkpoints_');case,grid=name.rsplit('_',1)
    assert case in cases and int(grid) in [2048,3072]
    files=sorted(directory.glob('node_*.npz'));waves=[];hashes={}
    for i,path in enumerate(files):
        assert path.name==f'node_{i:04d}.npz','Noncontiguous exact-cache prefix'
        with np.load(path,allow_pickle=False) as z:
            assert set(z.files)=={'parameters','wavelength_nm','gram'}
            assert np.array_equal(z['parameters'],cases[case])
            assert z['gram'].shape==(5,13,13) and np.isfinite(z['gram']).all()
            waves.append(float(z['wavelength_nm']))
        hashes[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    assert waves and np.isfinite(waves).all() and np.all(np.diff(waves)>0)
    assert len(files)<=643
    if len(files)==643:assert waves[-1]==601
    rows.append(dict(case=case,grid=int(grid),directory=str(directory),valid_prefix_nodes=len(files),
                     last_wavelength_nm=waves[-1],complete_643_nodes=len(files)==643,sha256=hashes))
assert rows,'No checkpoint directories collected'
out=a.snapshot/'local_verification';out.mkdir(exist_ok=True);p=out/'cache_readback.json';assert not p.exists()
p.write_text(json.dumps(dict(kind='Local exact-input cache readback only',rows=rows,stage0_release=False),indent=2))
print(json.dumps([{k:v for k,v in r.items() if k not in ['sha256','directory']} for r in rows],indent=2))
