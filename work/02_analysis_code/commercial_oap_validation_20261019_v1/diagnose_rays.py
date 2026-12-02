"""Persist compact raw ray failure diagnostics without changing the model."""
from pathlib import Path
import argparse,json
import numpy as np

def main(folder):
    rows=[]
    for path in sorted(folder.rglob('*.npz')):
        with np.load(path,allow_pickle=False) as n:
            a=n['raw_rays']
            rows.append(dict(path=str(path),shape=list(a.shape),first=a[:2].tolist(),unique_errors=np.unique(a[:,2]).tolist(),unique_vignettes=np.unique(a[:,3]).tolist()))
    target=folder/'ray_diagnostics.json'
    if target.exists():raise FileExistsError(target)
    target.write_text(json.dumps(rows,indent=2),encoding='utf-8');print(json.dumps(rows[:1],indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);main(p.parse_args().folder)
