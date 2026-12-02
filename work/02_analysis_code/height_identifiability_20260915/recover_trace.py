"""Export near-feasible stopped pair-search iterates for independent grid guarding.

These raw candidates are explicitly NOT accepted results until guard_pairs.py
rechecks the complete spectra on all three grids and, if needed, contracts the
pair. No feasibility threshold is relaxed.
"""
import argparse,json
from pathlib import Path
import numpy as np
from run import inputs,save_pair,dump

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--traces',type=Path,nargs='+',required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.device='cpu_numba';a.chunk=8
    from cpu_kernels import configure
    configure(2)
    m=inputs(a);out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);rows=[]
    for path in a.traces:
        trace=json.loads(path.read_text(encoding='utf-8'));near=[r for r in trace if r['rho']<=2.05]
        if not near:continue
        r=max(near,key=lambda v:v['Dh_nm']);stage=path.name.split('_joint_pair')[0]
        row=save_pair(m,out,f"{stage}_trace_{r['iteration']}_UNACCEPTED",stage,np.array(r['a']),np.array(r['b']))
        row.update(source_trace=str(path),acceptance_status='NOT_ACCEPTED_PENDING_ALL_GRID_GUARD')
        rows.append(row)
    dump(out/'near_feasible_trace_candidates.json',rows)

if __name__=='__main__':main()
