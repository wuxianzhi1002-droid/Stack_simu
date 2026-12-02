import sys,importlib.util,json,time,hashlib
from pathlib import Path
import numpy as np
from scipy.interpolate import BarycentricInterpolator
R=Path(__file__).resolve().parents[3];p=R/'work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/lct_polar_corrected_v4.py';spec=importlib.util.spec_from_file_location('polar_dynamic',p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);O=m.O;OUT=m.BASE/'corrected_v4';OUT.mkdir(exist_ok=True);w=m.w;meta=O/f'field_interface_{w:g}.json';rows=json.loads(meta.read_text())['rows'];allmodels=m.models;nodes=np.array([0,1,2,3,6,12]);m.models=[allmodels[0]]+[allmodels[i+1] for i in nodes];phase=np.exp(1j*m.k*np.array([x['chief'][4] for x in allmodels[1:]]));gram=np.zeros((5,13,13),complex);cross=np.zeros((5,13),complex);pr=np.zeros(5);start=0;checkpoint=OUT/f'fast_checkpoint_{w:g}.npz';meta_hash=hashlib.sha256(meta.read_bytes()).hexdigest();code_hash=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
if checkpoint.exists():
 d=np.load(checkpoint);assert str(d['meta_hash'])==meta_hash and str(d['code_hash'])==code_hash;start=int(d['done']);gram=d['gram'];cross=d['cross'];pr=d['pr'];print('resumed',w,'mode',start,flush=True)
t0=time.perf_counter()
for j in range(start,len(rows)):
 row=rows[j];f=np.load(O/row['output'])['field_bs'].astype(complex);f=np.roll(f[:,:,::-1],1,axis=-1);f[0]*=-1;F,W=m.calc(f,24,64);env=F[1:]/phase[nodes,None,None,None,None];path=BarycentricInterpolator(nodes,env,axis=0)(np.arange(13))*phase[:,None,None,None,None];sample=path*m.co[:,None,None,None,None];ref=-.5*F[0];wt=row['source_weight']*row['polarization_weight'];pr+=wt*np.sum(abs(ref)**2*W[None,None],axis=(1,2,3))
 for i in range(13):
  cross[:,i]+=wt*np.sum(sample[i]*np.conj(ref)*W[None,None],axis=(1,2,3))
  for h in range(13):gram[:,i,h]+=wt*np.sum(sample[i]*np.conj(sample[h])*W[None,None],axis=(1,2,3))
 if (j+1)%5==0:
  tmp=OUT/f'fast_checkpoint_{w:g}.tmp.npz';np.savez_compressed(tmp,done=j+1,gram=gram,cross=cross,pr=pr,meta_hash=meta_hash,code_hash=code_hash);tmp.replace(checkpoint);print('wave',w,'mode',j+1,'elapsed',time.perf_counter()-t0,flush=True)
np.savez_compressed(OUT/f'gh5_{w:g}_polar_fast_gram.npz',gram=gram,cross=cross,Pr=pr);Ps=gram.sum(axis=(1,2)).real;C=cross.sum(axis=1);assert np.all(abs(C)**2<=Ps*pr*(1+1e-8));out={'wavelength_nm':w,'source_modes':25,'polarizations':2,'elapsed_s_this_run':time.perf_counter()-t0,'Ps':Ps.tolist(),'Pr':pr.tolist(),'C_real':C.real.tolist(),'C_imag':C.imag.tolist(),'amplitude':(2*abs(C)).tolist(),'visibility':(2*abs(C)/(Ps+pr)).tolist(),'quadrature':'24 radial x 64 angular finite 200um core','basis':'GH5 same-source OAP BS field; 13 physical paths interpolated only after chief phase removal from physical path indices 0,1,2,3,6,12','frame':'physical right handed diag(-1,1,-1); corrected 2D Fourier map B inverse','limits':'scalar ideal BS; NA only separate numerical controls; 512 crop; geometry quadratic ray-field action; only engineering partial convergence'};(OUT/f'gh5_{w:g}_polar_fast.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
