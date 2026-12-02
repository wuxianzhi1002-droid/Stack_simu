"""Retain witnesses feasible on all three internal grids with no relaxed cutoff."""
import argparse,copy,json
from pathlib import Path
import numpy as np
from model import Model,NAMES
from run import dump,save_pair,progress

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--summary',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--threads',type=int,default=6);a=p.parse_args()
    from cpu_kernels import configure
    configure(a.threads)
    with np.load(a.input) as f:c=json.loads(str(f['config_json']));axis=f['axis'];sigma=f['sigma'];margin=float(f['margin'])
    models=[]
    for step in [.002,.001,.0005]:
        cc=copy.deepcopy(c);cc['INTERNAL_WAVELENGTH_STEP_NM']=step;models.append(Model(cc,axis,sigma,margin,'cpu_numba'))
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);rows=[]
    for record in json.loads(a.summary.read_text(encoding='utf-8')):
        pa=np.array([record['parameters_a'][n] for n in NAMES]);pb=np.array([record['parameters_b'][n] for n in NAMES]);mid=(pa+pb)/2
        tests=[]
        for factor in [1.,.999,.995,.99,.98,.95,.9,.8,.5,.25,0.]:
            aa=mid+factor*(pa-mid);bb=mid+factor*(pb-mid);rhos=[]
            for m in models:
                y=m.predict([aa,bb],record['stage']);rhos.append(float(np.linalg.norm((y[1]-y[0])/sigma)))
            tests.append({'factor':factor,'rho_by_grid':rhos})
            if max(rhos)<=2:break
        row=save_pair(models[0],out,record['name']+'_grid_guarded',record['stage'],aa,bb)
        row.update(original_Dh_nm=record['Dh_nm'],retained_factor=factor,rho_by_grid=rhos,grids_nm=[.002,.001,.0005],feasible_all_grids=max(rhos)<=2,tests=tests)
        rows.append(row);dump(out/'guarded_witnesses.json',rows)
        progress(out,'guarded_witness',name=row['name'],Dh_nm=row['Dh_nm'],factor=factor,rhos=rhos)

if __name__=='__main__':main()
