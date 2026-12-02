"""Read back all saved full spectra and independently recompute grid errors."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
ap=argparse.ArgumentParser();ap.add_argument('--snapshot',type=Path,required=True);a=ap.parse_args();rows=[]
for case in ['interior_A','zero_tilt']:
    p=a.snapshot/'output'/f'{case}.npz'
    with np.load(p,allow_pickle=False) as z:
        wave=z['wavelength_nm'];assert np.array_equal(wave,200+np.arange(20001)*.02)
        keys=['step_0_002','step_0_001','step_0_0005','step_0_00025'];arrays=[z[k].copy() for k in keys]
        assert all(v.shape==(5,20001) and np.isfinite(v).all() for v in arrays)
    checks=[float(abs(y-x).max()) for x,y in zip(arrays[:-1],arrays[1:])]
    saved=json.loads((a.snapshot/'output'/f'{case}.json').read_text())
    assert all(abs(v-r['max_abs'])<1e-16 for v,r in zip(checks,saved['rows']))
    total=float(abs(arrays[-1]-arrays[0]).max())
    rows.append(dict(case=case,pairwise_max_abs=checks,total_002_to_00025=total,
        all_pairs_and_total_pass=all(v<=2e-5 for v in checks+[total]),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
out=a.snapshot/'local_verification';out.mkdir(exist_ok=True);file=out/'instrument_readback.json';assert not file.exists()
file.write_text(json.dumps(dict(rows=rows,threshold=2e-5,kind='Local readback only',stage0_release=False),indent=2));print(json.dumps(rows,indent=2))
