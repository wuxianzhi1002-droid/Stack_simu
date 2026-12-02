import json,csv,sys
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];B=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1';waves=[int(x) for x in sys.argv[1:]];rows=[]
for w in waves:
 for case in ['wedge','parallel_aligned']:
  z=np.load(B/case/'full13_scan'/f'gh5_{w}_polar_fast_gram.npz');G=z['gram'];C=z['cross'];ps=G.sum(axis=(1,2)).real;pr=z['Pr'];ct=C.sum(axis=1);stdC=C[:,0];n=np.sqrt(1+sum(b*(w/1000)**2/((w/1000)**2-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))));r=(n-1)/(n+1)
  for j in range(5):rows.append(dict(wavelength_nm=w,case=case,roi=j,core=[0,1,2,4,3][j],sample_power=ps[j],reference_power=pr[j],C_real=ct[j].real,C_imag=ct[j].imag,normalized_abs_C=abs(ct[j])/np.sqrt(ps[j]*pr[j]),visibility=2*abs(ct[j])/(ps[j]+pr[j]),standard_cross_real=(-stdC[j]/r).real,standard_cross_imag=(-stdC[j]/r).imag))
name='monochromatic_nodes_'+'_'.join(map(str,waves))+'.csv'
with (B/name).open('w',newline='',encoding='utf8') as f:
 a=csv.DictWriter(f,fieldnames=rows[0]);a.writeheader();a.writerows(rows)
print('saved',name,len(rows))
