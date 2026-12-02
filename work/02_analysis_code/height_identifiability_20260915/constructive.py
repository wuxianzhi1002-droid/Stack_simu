"""Independent CPU witnesses; not a duplicate global GPU production run."""
import argparse,json
from pathlib import Path
import numpy as np
from run import inputs,save_pair,dump,BASE,LOW,HIGH

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();a.device='cpu';a.chunk=2
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);m=inputs(a);rows=[]
    for beta in [.003,.01,.03,.1]:
        for mode in ['coordinate_only','reference_only','coordinate_and_reference']:
            pa=BASE.copy();pa[18]=beta;pb=pa.copy()
            if mode!='reference_only':pa[19]=-2;pb[19]=2
            if mode!='coordinate_only':pa[22]=-1;pb[22]=1
            pb[0]=pa[0]+1000*(pa[19]-pb[19])*np.tan(np.deg2rad(beta))+pa[22]-pb[22]
            rows.append(save_pair(m,out,f'{mode}_{beta:g}','geometry',pa,pb))
    # A pure multiplicative wavelength-axis probe within the inherited offset
    # and centered scale bounds. No oracle residual and no sample standard.
    eps=9.999e-6
    pa=BASE.copy();pb=BASE.copy()
    pa[:5]*=1+eps;pb[:5]*=1-eps
    pa[13]=-400*eps;pa[14]=-eps*1e6
    pb[13]=400*eps;pb[14]=eps*1e6
    assert np.all(pa[:18]>=LOW[:18]) and np.all(pa[:18]<=HIGH[:18])
    assert np.all(pb[:18]>=LOW[:18]) and np.all(pb[:18]<=HIGH[:18])
    rows.append(save_pair(m,out,'bounded_axis_scale','material_axis',pa,pb))
    dump(out/'constructive_summary.json',rows)
    print(json.dumps([{'name':r['name'],'Dh_nm':r['Dh_nm'],'rho':r['rho'],'feasible':r['feasible']} for r in rows],indent=2),flush=True)

if __name__=='__main__':main()
