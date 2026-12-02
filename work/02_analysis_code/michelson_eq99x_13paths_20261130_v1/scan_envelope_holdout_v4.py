import sys,importlib.util,json
from pathlib import Path
import numpy as np
from scipy.interpolate import BarycentricInterpolator
R=Path(__file__).resolve().parents[3];p=R/'work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/lct_polar_corrected_v4.py';spec=importlib.util.spec_from_file_location('pol',p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);O=m.O;w=m.w;models=m.models;nodes=np.array([0,1,2,3,6,12]);anchor=json.loads((m.BASE/f'ray_reference_scan_{w:g}.json').read_text());test=json.loads((m.BASE/f'ray_reference_holdout_{w:g}.json').read_text());m.models=anchor+test+[models[i+1] for i in nodes];shift=np.array([-4,-2,0,2,4,-3,-1,1,3]);phase=np.exp(1j*m.k*np.array([x['chief'][4] for x in models[1:]]));rows=[]
for mode,pol in [('2_2',0),('2_1',1),('0_0',0)]:
 f=np.load(O/f'mode{w:g}_{mode}_{pol}.npz')['field_bs'].astype(complex);f=np.roll(f[:,:,::-1],1,axis=-1);f[0]*=-1;F,W=m.calc(f,24,64);env=F[9:]/phase[nodes,None,None,None,None];path=BarycentricInterpolator(nodes,env,axis=0)(np.arange(13))*phase[:,None,None,None,None];sample=np.einsum('i,ircyx->rcyx',m.co,path);values=[]
 for i,sh in enumerate(shift):
  ref=-.5*F[i];c=np.sum(sample*np.conj(ref)*W[None,None],axis=(1,2,3))*np.exp(1j*m.k*2*sh);values.append(c)
 values=np.array(values);poly=np.polynomial.polynomial.polyfit(shift[:5]/4,values[:5],4);pred=np.polynomial.polynomial.polyval(shift[5:]/4,poly);truth=values[5:].T;err=abs(pred-truth);den=np.max(abs(values),axis=0);rows.append(dict(mode=mode,polarization=pol,max_abs_error=float(err.max()),max_error_over_peak=float(np.max(err/den[:,None])),max_relative_error=float(np.max(err/np.maximum(abs(truth),1e-30)))));print(mode,rows[-1],flush=True)
(m.BASE/'corrected_v4'/f'scan_polynomial_holdout_{w:g}.json').write_text(json.dumps(rows,indent=2))
