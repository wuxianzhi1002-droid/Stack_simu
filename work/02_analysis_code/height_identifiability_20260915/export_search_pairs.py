"""Preserve full spectra for all nuisance-stage globally discovered local fits."""
import argparse,json
from pathlib import Path
import numpy as np
from run import inputs,dump,save_pair

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--search',type=Path,nargs='+',required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.device='cpu_numba';a.chunk=8
    from cpu_kernels import configure
    configure(1);m=inputs(a);out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);rows=[]
    for folder in a.search:
        for path in folder.glob('*_global.json'):
            g=json.loads(path.read_text(encoding='utf-8'))
            if g['stage']=='structure':continue
            svd=json.loads((folder/(g['tag']+'_svd.json')).read_text(encoding='utf-8'));anchor=np.asarray(svd['anchor'])
            for i,fit in enumerate(g['fits']):
                r=save_pair(m,out,g['tag']+f'_globalfit{i}','geometry' if g['stage']=='geometry' else 'material_axis',anchor,np.asarray(fit['parameters']))
                r.update(global_source=str(path.resolve()),local_optimizer_success=fit['success'],local_nfev=fit['nfev']);rows.append(r)
    dump(out/'global_pair_summary.json',rows)

if __name__=='__main__':main()
