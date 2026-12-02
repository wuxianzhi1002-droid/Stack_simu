import sys,importlib.util,json,time
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];p=R/'work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/lct_polar.py';spec=importlib.util.spec_from_file_location('polar_lct',p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);O=m.O;w=m.w;rows=json.loads((O/f'field_interface_{w:g}.json').read_text())['rows'];gram=np.zeros((5,13,13),complex);cross=np.zeros((5,13),complex);pr=np.zeros(5);t=time.perf_counter()
for j,row in enumerate(rows):
 f=np.load(O/row['output'])['field_bs'].astype(complex);F,W=m.calc(f,24,64);sample=F[1:]*m.co[:,None,None,None,None];ref=-.5*F[0];wt=row['source_weight']*row['polarization_weight'];pr+=wt*np.sum(abs(ref)**2*W[None,None],axis=(1,2,3))
 for i in range(13):
  cross[:,i]+=wt*np.sum(sample[i]*np.conj(ref)*W[None,None],axis=(1,2,3))
  for h in range(13):gram[:,i,h]+=wt*np.sum(sample[i]*np.conj(sample[h])*W[None,None],axis=(1,2,3))
 if (j+1)%5==0:print('wave',w,'mode',j+1,'elapsed',time.perf_counter()-t,flush=True)
np.savez_compressed(O/f'gh5_{w:g}_polar_gram.npz',gram=gram,cross=cross,Pr=pr);Ps=gram.sum(axis=(1,2)).real;C=cross.sum(axis=1);V=2*abs(C)/(Ps+pr);assert np.all(abs(C)**2<=Ps*pr*(1+1e-8));out={'wavelength_nm':w,'source_modes':25,'polarizations':2,'elapsed_s':time.perf_counter()-t,'Ps':Ps.tolist(),'Pr':pr.tolist(),'C_real':C.real.tolist(),'C_imag':C.imag.tolist(),'amplitude':(2*abs(C)).tolist(),'visibility':V.tolist(),'quadrature':'24 radial Gauss Legendre x 64 angular over finite 200um core','basis':'GH5 modes from saved pre-stop complex field with paraxial source-position transport; mode and polarization incoherent sum; sample 13 paths summed before power; common P0 source and shared BS','limits':'scalar ideal BS, no strict NA filter, OAP source-mode shift-invariant proxy and 512 pixel crop; relative normalisation per source mode 1W'};(O/f'gh5_{w:g}_polar.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps(out,indent=2))
