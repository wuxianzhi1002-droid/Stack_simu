import json,sys,importlib.util,os,csv
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1';rows=[]
for case in ['wedge','parallel_aligned']:
 os.environ['RF_CASE']=case;p=Path(__file__).with_name('lct_polar_new.py');sp=importlib.util.spec_from_file_location('m',p);m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m);z=np.load(O/case/f'full13_singlemode_fields_{m.w:g}_2_1_1.npz');F=z['fields'];W=z['weights'];sample=np.einsum('i,ircyx->rcyx',m.co,F[1:]);ref=-.5*F[0];ps=np.sum(abs(sample)**2*W[None,None],axis=(1,2,3));pr=np.sum(abs(ref)**2*W[None,None],axis=(1,2,3));C=np.sum(sample*np.conj(ref)*W[None,None],axis=(1,2,3));
 for i in range(5):rows.append(dict(case=case,wavelength_nm=m.w,mode='2_1',polarization=1,roi=i,core=[0,1,2,4,3][i],Ps=ps[i],Pr=pr[i],C_real=C[i].real,C_imag=C[i].imag,visibility=2*abs(C[i])/(ps[i]+pr[i])))
with (O/'singlemode_200_comparison.csv').open('w',newline='',encoding='utf8') as f:
 d=csv.DictWriter(f,fieldnames=rows[0]);d.writeheader();d.writerows(rows)
print(rows)
