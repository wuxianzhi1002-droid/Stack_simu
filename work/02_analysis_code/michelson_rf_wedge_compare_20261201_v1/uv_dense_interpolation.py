import os,json,csv
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
R=Path(__file__).resolve().parents[3];src=Path(__file__).with_name('eq_band_new.py');rows=[]
for case in ['wedge','parallel_aligned']:
 os.environ['RF_CASE']=case;e={'__file__':str(src),'__name__':'uv_local'};exec(compile(src.read_text(encoding='utf8').split('X=nfun(nodes.astype(float))')[0],str(src),'exec'),e);nodes=sorted([200,204,209,214,219],key=lambda w:e['nfun'](np.array([w]))[0]);X=e['nfun'](np.array(nodes,dtype=float));cs=[];gs=[];prs=[]
 for w in nodes:
  z=np.load(e['D']/f'gh5_{w}_polar_fast_gram.npz');act=e['actions'](w);co,_=e['coeff'](np.array([float(w)]));fac=co[0][None,:]*np.exp(2j*np.pi/(w*1e-6)*act);cs.append(z['cross']/fac);gs.append(z['gram']/(fac[:,:,None]*np.conj(fac[:,None,:])));prs.append(z['Pr'])
 for w in [206,207]:
  x=e['nfun'](np.array([float(w)]));co,r=e['coeff'](np.array([float(w)]));act=e['actions'](w);fac=co[0][None,:]*np.exp(2j*np.pi/(w*1e-6)*act);C=CubicSpline(X,np.array(cs),axis=0)(x)[0]*fac;G=CubicSpline(X,np.array(gs),axis=0)(x)[0]*(fac[:,:,None]*np.conj(fac[:,None,:]));Pr=CubicSpline(X,np.array(prs),axis=0)(x)[0];Ps=G.sum(axis=(1,2)).real;Ct=C.sum(axis=1);std=-C[:,0]/r[0];assert np.all(Ps>0) and np.all(Pr>0) and np.all(abs(Ct)**2<=Ps*Pr*(1+1e-4))
  for j in range(5):rows.append(dict(case=case,wavelength_nm=w,roi=j,core=[0,1,2,4,3][j],Ps=Ps[j],Pr=Pr[j],C_real=Ct[j].real,C_imag=Ct[j].imag,normalized_abs_C=abs(Ct[j])/np.sqrt(Ps[j]*Pr[j]),visibility=2*abs(Ct[j])/(Ps[j]+Pr[j]),standard_C_real=std[j].real,standard_C_imag=std[j].imag,source_model='cubic interpolated in glass n from native 200/204/209/214/219; fast path phases recomputed from 206/207 ray geometry'))
O=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1';
with (O/'uv_206_207_interpolated_dense.csv').open('w',newline='',encoding='utf8') as f:
 wr=csv.DictWriter(f,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
print(rows)
