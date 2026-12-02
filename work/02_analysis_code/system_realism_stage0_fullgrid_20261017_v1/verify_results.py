"""Local NPZ readback, including full-band cross-grid differences; no simulation."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
ap=argparse.ArgumentParser();ap.add_argument('--snapshot',type=Path,required=True);a=ap.parse_args()
rows=[];pairs=[];arrays={}
for path in sorted((a.snapshot/'output').glob('*.npz')):
    meta=path.with_suffix('.json')
    if not meta.exists():continue
    result=json.loads(meta.read_text())
    if 'spectral_holdouts' not in result:continue
    with np.load(path,allow_pickle=False) as z:
        assert set(z.files)=={'wavelength_nm','spectra'}
        assert np.array_equal(z['wavelength_nm'],200+np.arange(20001)*.02)
        values=z['spectra'].copy();assert values.shape==(5,20001) and np.isfinite(values).all()
    maximum=max(result['spectral_holdouts']);assert len(result['spectral_holdouts'])==17 and np.isfinite(maximum)
    assert result['spectral_holdouts_passed']==(maximum<=2e-5)
    case,grid=result['task'].split(':');arrays[(case,int(grid))]=values
    rows.append(dict(task=result['task'],shape=list(values.shape),finite=True,axis_exact=True,
        holdout_max_abs=maximum,holdouts_passed=maximum<=2e-5,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
for case in sorted(set(c for c,g in arrays)):
    if all((case,g) in arrays for g in [2048,3072]):
        difference=arrays[(case,2048)]-arrays[(case,3072)]
        idx=np.unravel_index(abs(difference).argmax(),difference.shape)
        pairs.append(dict(case=case,max_abs=float(abs(difference).max()),worst_roi=int(idx[0]),
                          worst_wavelength_nm=float(200+idx[1]*.02),passed=float(abs(difference).max())<=2e-5))
out=a.snapshot/'local_verification';out.mkdir(exist_ok=True);dest=out/'fullgrid_readback.json';assert not dest.exists()
dest.write_text(json.dumps(dict(kind='Local readback only',completed_arrays=rows,grid_pairs=pairs,stage0_release=False),indent=2))
print(json.dumps(dict(completed_arrays=rows,grid_pairs=pairs,stage0_release=False),indent=2))
