import sys,importlib.util,json,time,hashlib
from pathlib import Path
import numpy as np
from scipy.interpolate import BarycentricInterpolator
R=Path(__file__).resolve().parents[3];p=R/'work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/lct_polar_corrected_v4.py';spec=importlib.util.spec_from_file_location('polar_dynamic',p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);O=m.O;OUT=m.BASE/'corrected_v4';OUT.mkdir(exist_ok=True);w=m.w;rows=json.loads((O/f'field_interface_{w:g}.json').read_text())['rows'];allmodels=m.models;nodes=np.array([0,1,2,3,6,12]);ref=json.loads((m.BASE/f'ray_reference_scan_{w:g}.json').read_text());assert len(ref)==5;m.models=ref+[allmodels[i+1] for i in nodes];phase=np.exp(1j*m.k*np.array([x['chief'][4] for x in allmodels[1:]]));shifts=np.array([-4.,-2.,0.,2.,4.]);cross=np.zeros((5,5,13),complex);pr=np.zeros((5,5));ck=OUT/f'refscan_checkpoint_{w:g}.npz';start=0;signature=hashlib.sha256((O/f'field_interface_{w:g}.json').read_bytes()+Path(__file__).read_bytes()).hexdigest()
if ck.exists():
 d=np.load(ck);assert str(d['signature'])==signature;start=int(d['done']);cross=d['cross'];pr=d['pr'];print('resumed',start,flush=True)
t0=time.perf_counter()
for j in range(start,len(rows)):
 row=rows[j];f=np.load(O/row['output'])['field_bs'].astype(complex);f=np.roll(f[:,:,::-1],1,axis=-1);f[0]*=-1;F,W=m.calc(f,24,64);env=F[5:]/phase[nodes,None,None,None,None];path=BarycentricInterpolator(nodes,env,axis=0)(np.arange(13))*phase[:,None,None,None,None];sample=path*m.co[:,None,None,None,None];wt=row['source_weight']*row['polarization_weight']
 for sh in range(5):
  ref_field=-.5*F[sh];pr[sh]+=wt*np.sum(abs(ref_field)**2*W[None,None],axis=(1,2,3));factor=np.exp(1j*m.k*2*shifts[sh]);
  for i in range(13):cross[sh,:,i]+=factor*wt*np.sum(sample[i]*np.conj(ref_field)*W[None,None],axis=(1,2,3))
 if (j+1)%5==0:
  tmp=OUT/f'refscan_checkpoint_{w:g}.tmp.npz';np.savez_compressed(tmp,done=j+1,cross=cross,pr=pr,signature=signature);tmp.replace(ck);print('w',w,'modes',j+1,'time',time.perf_counter()-t0,flush=True)
np.savez_compressed(OUT/f'gh5_refscan_{w:g}.npz',shifts_mm=shifts,cross_slow=cross,Pr=pr);print('saved',w,'time',time.perf_counter()-t0,flush=True)
