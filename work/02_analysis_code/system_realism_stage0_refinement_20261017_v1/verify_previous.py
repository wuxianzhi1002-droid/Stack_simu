"""Local readback only: validate all v2 spatial NPZ, recompute qualification."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
ap=argparse.ArgumentParser();ap.add_argument('--snapshot',type=Path,required=True);a=ap.parse_args()
out=a.snapshot/'output';state=json.loads((out/'continuation.json').read_text());rows=[];hashes={}
for row in state['sampled_spatial']:
    case=row['case'];values={}
    for level in ['base','grid','pupil','roi','joint','fine','window']:
        path=out/f'nodes_{case}_{level}.npz';hashes[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
        with np.load(path,allow_pickle=False) as data:
            assert set(data.files)=={'spectra','wavelength_nm'}
            assert np.array_equal(data['wavelength_nm'],[200.,251.553117647,400.,600.])
            s=data['spectra'];assert s.shape==(4,5) and np.isfinite(s).all();values[level]=s.copy()
    err={k:float(abs(values[k]-values['base']).max()) for k in ['grid','pupil','roi','joint']}
    err.update(joint_to_fine=float(abs(values['joint']-values['fine']).max()),window_change=float(abs(values['joint']-values['window']).max()))
    assert all(np.isclose(v,row['errors'][k],rtol=0,atol=1e-16) for k,v in err.items())
    passed=err['joint_to_fine']<=2e-5 and err['window_change']<=2e-5
    assert passed==row['sampled_pass']
    rows.append(dict(case=case,errors=err,sampled_pass=passed))
result=dict(kind='local readback, not new simulation',all_42_spatial_arrays_finite=True,hashes=hashes,
    cases=rows,threshold=2e-5,stage0_release=False)
target=a.snapshot/'local_verification/spatial_readback.json';assert not target.exists()
target.write_text(json.dumps(result,indent=2));print(json.dumps(dict(cases=len(rows),sampled_pass=sum(r['sampled_pass'] for r in rows),stage0_release=False)))
