"""Combine a verified spectral ambiguity with the exact coordinate gauge.

No optimization or relaxed likelihood threshold. Spatial averaging is checked
afresh; it is not assumed to preserve the material-only spectral distance.
"""
import argparse,json
from pathlib import Path
import numpy as np
from model import NAMES
from run import inputs,dump,save_pair,progress

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True)
    p.add_argument('--material',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--threads',type=int,default=2);a=p.parse_args();a.device='cpu_numba';a.chunk=8
    from cpu_kernels import configure
    configure(a.threads);m=inputs(a);out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    record=max(json.loads(a.material.read_text(encoding='utf-8')),key=lambda r:r['Dh_nm'])
    pa=np.array([record['parameters_a'][n] for n in NAMES]);pb=np.array([record['parameters_b'][n] for n in NAMES])
    if pa[0]>pb[0]:pa,pb=pb,pa
    rows=[]
    for beta in [.003,.01,.03,.1]:
        for width in [100.,200.]:
            aa=pa.copy();bb=pb.copy()
            aa[18:]=[beta,2.,width,0.,1.,0.,0.];bb[18:]=[beta,-2.,width,0.,-1.,0.,0.]
            aa[0]-=2000*np.tan(np.deg2rad(beta))+1
            bb[0]+=2000*np.tan(np.deg2rad(beta))+1
            row=save_pair(m,out,f'combined_beta{beta:g}_width{width:g}','geometry',aa,bb)
            row['material_source']=str(a.material.resolve());rows.append(row)
            progress(out,'composite_witness',name=row['name'],Dh_nm=row['Dh_nm'],rho=row['rho'])
    dump(out/'composite_summary.json',rows)
    dump(out/'backend.json',m.audit())

if __name__=='__main__':main()
