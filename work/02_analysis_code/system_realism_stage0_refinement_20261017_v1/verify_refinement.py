"""Local immutable NPZ readback only, no optical model evaluation."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
ap=argparse.ArgumentParser();ap.add_argument('--snapshot',type=Path,required=True);ap.add_argument('--previous',type=Path,required=True);a=ap.parse_args()
rows=[];hashes={}
def load(path,key='spectra'):
    hashes[str(path)]=hashlib.sha256(path.read_bytes()).hexdigest()
    with np.load(path,allow_pickle=False) as z:
        assert np.array_equal(z['wavelength_nm'],[200.,251.553117647,400.,600.])
        s=z[key].copy();assert s.shape==(4,5) and np.isfinite(s).all()
    return s
for case in ['interior_A','interior_B','zero_tilt','large_tilt','lower_edge','upper_edge']:
    out=a.snapshot/'output';paths=[out/f'{g}_{case}.npz' for g in [3072,3584]]
    if not all(p.exists() for p in paths):continue
    x,y=[load(p) for p in paths];old=load(a.previous/'output'/f'nodes_{case}_fine.npz')
    row=dict(case=case,delta_2048_to_3072=float(abs(x-old).max()),delta_3072_to_3584=float(abs(y-x).max()))
    row['sampled_grid_pass']=row['delta_3072_to_3584']<=2e-5
    rp=out/f'returns_{case}.npz'
    if rp.exists():
        z=load(rp);ref=load(rp,'returns12')
        row.update(delta_returns_12_to_16=float(abs(z-ref).max()),raw_normalized_12_path_closure=float(abs(ref-old).max()))
        row['sampled_return_pass']=row['delta_returns_12_to_16']<=2e-5
    rows.append(row)
target=a.snapshot/'local_verification';target.mkdir(exist_ok=True)
result=dict(kind='Local readback only; sampled fixed configurations, not full-band or all-bounds qualification',threshold=2e-5,rows=rows,sha256=hashes,stage0_release=False)
file=target/'refinement_readback.json';assert not file.exists();file.write_text(json.dumps(result,indent=2));print(json.dumps(result['rows'],indent=2))
