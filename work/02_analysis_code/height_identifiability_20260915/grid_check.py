"""Numerical grid convergence only; formal production grid remains unchanged."""
import argparse,copy,json
from pathlib import Path
import numpy as np
from model import Model,BASE
from run import dump

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    with np.load(a.input) as f:
        c=json.loads(str(f['config_json']));w=f['axis'];sig=f['sigma'];margin=float(f['margin'])
    fine=copy.deepcopy(c);fine['INTERNAL_WAVELENGTH_STEP_NM']=.001
    coarse=Model(c,w,sig,margin,'cpu');fine_model=Model(fine,w,sig,margin,'cpu')
    rows=[]
    for stage in ['structure','material_axis','geometry']:
        p=BASE.copy();p[:5]=[104319.37,23.8,17.2,37.1,46.3]
        if stage!='structure':p[5]=.0003;p[9]=-.008;p[12]=1.2;p[13]=.0041;p[14]=7.1;p[15]=-.0037
        if stage=='geometry':p[18]=.071;p[19]=1.27;p[20]=193;p[21]=.24;p[22]=.3;p[24]=-.2
        y,J=coarse.jacobian(p,stage,np.arange(5));yf=fine_model.predict(p,stage)[0]
        d=yf-y;shift=np.linalg.lstsq(J/sig[:,None],d/sig,rcond=1e-12)[0]
        rows.append({'stage':stage,'spectral_RMSE':float(np.sqrt(np.mean(d*d))),
                     'grid_difference_rho':float(np.linalg.norm(d/sig)),
                     'equivalent_five_structure_shift_nm':shift,
                     'pass_rho_lt_0p1':bool(np.linalg.norm(d/sig)<.1)})
    dump(a.output,{'grid_nm':[.002,.001],'rows':rows,'pass':all(r['pass_rho_lt_0p1'] for r in rows),
                   'scope':'Numerical discretization check with identical continuous physics; not experimental validation'})
    print(json.dumps([{'stage':r['stage'],'rho':r['grid_difference_rho'],'Air_shift_nm':float(r['equivalent_five_structure_shift_nm'][0])} for r in rows]),flush=True)

if __name__=='__main__':main()
