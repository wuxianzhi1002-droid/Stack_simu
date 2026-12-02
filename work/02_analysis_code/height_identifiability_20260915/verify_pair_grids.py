"""Re-evaluate actual counterexamples at 0.002/0.001/0.0005 nm grids."""
import argparse,copy,json
from pathlib import Path
import numpy as np
from model import Model,NAMES
from run import dump,csvout

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--summaries',type=Path,nargs='+',required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--threads',type=int,default=2);a=p.parse_args()
    from cpu_kernels import configure
    configure(a.threads)
    with np.load(a.input) as f:config=json.loads(str(f['config_json']));axis=f['axis'];sigma=f['sigma'];margin=float(f['margin'])
    records=[]
    for path in a.summaries:
        for r in json.loads(path.read_text(encoding='utf-8')):records.append((path,r))
    rows=[]
    for step in [.002,.001,.0005]:
        c=copy.deepcopy(config);c['INTERNAL_WAVELENGTH_STEP_NM']=step;m=Model(c,axis,sigma,margin,'cpu_numba')
        for path,r in records:
            pa=np.array([r['parameters_a'][k] for k in NAMES]);pb=np.array([r['parameters_b'][k] for k in NAMES])
            y=m.predict([pa,pb],r['stage']);rho=float(np.linalg.norm((y[1]-y[0])/sigma))
            rows.append({'source':str(path),'name':r['name'],'stage':r['stage'],'Dh_nm':abs(float(pb[0]-pa[0])),
                         'internal_grid_nm':step,'rho':rho,'feasible_rho_le_2':rho<=2+1e-8})
            print(f"grid={step} {r['name']}: Dh={abs(pb[0]-pa[0]):.7g}nm rho={rho:.7g}",flush=True)
    dump(a.output,{'rows':rows,'interpretation':'Search uses frozen 0.002nm model; finer grids only audit pair feasibility, not a new formal baseline'})
    csvout(a.output.with_suffix('.csv'),rows)

if __name__=='__main__':main()
