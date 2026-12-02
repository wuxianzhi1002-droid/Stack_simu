import os,json,csv
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
R=Path(__file__).resolve().parents[3];src=Path(__file__).with_name('eq_band_new.py');rows=[]
for case in ['wedge','parallel_aligned']:
 os.environ['RF_CASE']=case;e={'__file__':str(src),'__name__':'p0_holdout'};exec(compile(src.read_text(encoding='utf8').split('X=nfun(nodes.astype(float))')[0],str(src),'exec'),e);nodes=sorted([200,209,214,219],key=lambda w:e['nfun'](np.array([w]))[0]);X=e['nfun'](np.array(nodes,dtype=float));arr=[]
 for w in nodes:
  z=np.load(e['D']/f'gh5_{w}_polar_fast_gram.npz');act=e['actions'](w);co,_=e['coeff'](np.array([float(w)]));fac=co[0][None,:]*np.exp(2j*np.pi/(w*1e-6)*act);arr.append(z['cross']/fac)
 w=204;z=np.load(e['D']/f'gh5_{w}_polar_fast_gram.npz');act=e['actions'](w);co,_=e['coeff'](np.array([float(w)]));fac=co[0][None,:]*np.exp(2j*np.pi/(w*1e-6)*act);pred=CubicSpline(X,np.array(arr),axis=0)(e['nfun'](np.array([float(w)])))[0]*fac;actual=z['cross'];
 for j in range(5):rows.append(dict(case=case,roi=j,actual_path0_abs=abs(actual[j,0]),abs_error=abs(pred[j,0]-actual[j,0]),relative_error=abs(pred[j,0]-actual[j,0])/abs(actual[j,0]),train_nm='200,209,214,219',holdout_nm=204))
with (R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1/holdout_204_path0_dense2.csv').open('w',newline='',encoding='utf8') as f:
 wr=csv.DictWriter(f,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
print(rows)
