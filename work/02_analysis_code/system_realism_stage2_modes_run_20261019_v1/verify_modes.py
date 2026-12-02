"""Independent local readback of physical powers and exact partial-mode caches."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np


def read(path):return json.loads(path.read_text(encoding='utf-8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--snapshot',type=Path,required=True);args=ap.parse_args()
    target=args.snapshot/'mode_readback.json';assert not target.exists()
    out=args.snapshot/'output';config=read(out/'configuration.json');control=read(out/'frozen_pilot_control.json')
    assert control['passed'] and control['maximum_relative_error']<=1e-9
    assert not list(out.glob('failure_*.json')), 'Uninvestigated execution failure: retain and diagnose'
    modes={}
    for directory in (out/'mode_cache').iterdir():
        meta=read(directory/'result.json');inputs=read(directory/'inputs.json');npz=directory/'response.npz'
        key=hashlib.sha256(json.dumps(inputs,sort_keys=True,allow_nan=False,separators=(',',':')).encode()).hexdigest()
        assert directory.name==meta['key']==key and sha(npz)==meta['npz_sha256']
        assert sha(directory/'inputs.json')==meta['inputs_sha256'] and inputs['run_configuration']==config
        with np.load(npz,allow_pickle=False) as z:
            assert all(np.isfinite(z[n]).all() for n in z.files)
            assert z['raw_gram'].shape==(5,13,13) and z['raw_gram'].dtype==np.complex128
            assert z['sample'].shape==z['reference'].shape==(5,) and np.all(z['sample']>=0) and np.all(z['reference']>=0)
            a=z['carrier'];rebuilt=np.einsum('i,rij,j->r',a,z['raw_gram'],a.conj()).real
            scale=max(float(np.max(z['reference'])),np.finfo(float).tiny)
            assert np.max(abs(rebuilt-z['sample']))/scale<=1e-9
            modes[key]=dict(sample=z['sample'].copy(),reference=z['reference'].copy(),sha256=meta['npz_sha256'])
    groups=[]
    for path in (out/'groups').glob('*.json'):
        group=read(path);weights=np.array([m['weight'] for m in group['modes']])
        assert abs(weights.sum()-1.)<1e-12
        sample=sum(w*modes[m['cache_key']]['sample'] for w,m in zip(weights,group['modes']))
        ref=sum(w*modes[m['cache_key']]['reference'] for w,m in zip(weights,group['modes']))
        scale=max(float(np.max(ref)),np.finfo(float).tiny)
        assert max(np.max(abs(sample-np.asarray(group['sample']))),np.max(abs(ref-np.asarray(group['reference']))))/scale<=1e-9
        assert np.max(abs(sample/ref-np.asarray(group['ratio'])))<=1e-9
        assert group['instrument_applied'] is False
        groups.append(dict(group=group['group'],order=group['order'],ratio=group['ratio'],
            extended_minus_point_ratio=group.get('extended_minus_point_ratio'),
            mode_delta_max_abs=group.get('mode_delta_max_abs'),sampled_mode_converged=group.get('sampled_mode_converged')))
    result=dict(mode_cache_entries=len(modes),groups=groups,all_shapes_inputs_hash_verified=True,
        no_uninvestigated_execution_failure=True,mode_npz_sha256={k:v['sha256'] for k,v in modes.items()},
        control=control,continuation=read(out/'continuation.json'),fullband_qualified=False,production_release=False)
    with target.open('x',encoding='utf-8') as stream:json.dump(result,stream,indent=2,allow_nan=False)
    print(json.dumps({k:v for k,v in result.items() if k not in ['groups','mode_npz_sha256']},indent=2))


if __name__=='__main__':main()
