import sys,importlib.util,json,time,hashlib
from pathlib import Path
import numpy as np
from scipy.interpolate import BarycentricInterpolator
R=Path(__file__).resolve().parents[3];source=R/'work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/make_bs_modes_v2.py';text=source.read_text(encoding='utf8');prefix=text.split('rows=[];modes=')[0];G={'__file__':str(source),'__name__':'stop_generator'};exec(compile(prefix,str(source),'exec'),G);p=R/'work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/lct_polar_stream.py';spec=importlib.util.spec_from_file_location('stream_lct',p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);O=m.O;OUT=O/'frame_v3';OUT.mkdir(exist_ok=True);w=m.w;allmodels=m.models;nodes=np.array([0,1,2,3,6,12]);ref=json.loads((m.BASE/f'ray_reference_scan_{w:g}.json').read_text());assert len(ref)==5
models=ref+[allmodels[i+1] for i in nodes];combined=[]
for x in models:
 c=dict(x);jac=np.array(c['jacobian']);jac[:4,2:4]+=30*jac[:4,:2];c['jacobian']=jac.tolist();chief=np.array(c['chief']);chief[4]+=30;c['chief']=chief.tolist();combined.append(c)
m.models=combined;phase=np.exp(1j*m.k*(np.array([x['chief'][4] for x in allmodels[1:]])+30));shifts=np.array([-4.,-2.,0.,2.,4.]);gram=np.zeros((5,13,13),complex);cross=np.zeros((5,5,13),complex);pr=np.zeros((5,5));modes=G['geo'].modes(5,[100.,180.]);ck=OUT/f'stream_checkpoint_{w:g}.npz';start=0;signature=hashlib.sha256(source.read_bytes()+p.read_bytes()+Path(__file__).read_bytes()+(m.BASE/f'ray_lct_all_{w:g}.json').read_bytes()+(m.BASE/f'ray_reference_scan_{w:g}.json').read_bytes()).hexdigest()
if ck.exists():
 d=np.load(ck);assert str(d['signature'])==signature;start=int(d['done']);gram=d['gram'];cross=d['cross'];pr=d['pr'];print('resume',w,start,flush=True)
t0=time.perf_counter()
for ix in range(start,50):
 mode=modes[ix//2];pol=ix%2;hit,d,J=G['stop_ray'](mode['xy_mm']);shift=(hit-G['h0'])[:2]*1e-3;q=(d-G['d0'])[:2];mix=np.conj(np.linalg.solve(G['J0'],J));ramp=np.exp(-1j*G['k']*(q[0]*G['X']+q[1]*G['Y']));pre=[]
 for z in range(2):
  comps=[]
  for comp in range(2):
   re,im=G['splines'][z][comp];comps.append((re(G['axis']-shift[1],G['axis']-shift[0])+1j*im(G['axis']-shift[1],G['axis']-shift[0]))*G['dx'])
  pre.append(np.array(comps))
 E=np.conj((mix[0,pol]*pre[0]+mix[1,pol]*pre[1])*ramp*np.sqrt(G['coverage']));E=np.roll(E[:,:,::-1],1,axis=-1);E[0]*=-1;F,W=m.calc(E,24,64);env=F[5:]/phase[nodes,None,None,None,None];path=BarycentricInterpolator(nodes,env,axis=0)(np.arange(13))*phase[:,None,None,None,None];sample=path*m.co[:,None,None,None,None];wt=mode['weight']*.5
 for i in range(13):
  for j in range(13):gram[:,i,j]+=wt*np.sum(sample[i]*np.conj(sample[j])*W[None,None],axis=(1,2,3))
 for sh in range(5):
  ref_field=-.5*F[sh];pr[sh]+=wt*np.sum(abs(ref_field)**2*W[None,None],axis=(1,2,3));factor=np.exp(1j*m.k*2*shifts[sh]);
  for i in range(13):cross[sh,:,i]+=factor*wt*np.sum(sample[i]*np.conj(ref_field)*W[None,None],axis=(1,2,3))
 if ix in (24,25):np.savez_compressed(OUT/f'stream_representative_stop_{w:g}_{pol}.npz',field_stop=E.astype(np.complex64),source_xy_mm=mode['xy_mm'],weight=mode['weight'],pitch_m=G['dx'])
 if (ix+1)%5==0:
  tmp=OUT/f'stream_checkpoint_{w:g}.tmp.npz';np.savez_compressed(tmp,done=ix+1,cross=cross,gram=gram,pr=pr,signature=signature);tmp.replace(ck);print('stream wave',w,'modes',ix+1,'elapsed',time.perf_counter()-t0,flush=True)
np.savez_compressed(OUT/f'gh5_stream_{w:g}.npz',shifts_mm=shifts,gram=gram,cross_slow=cross,Pr=pr,signature=signature);print('stream complete',w,'elapsed',time.perf_counter()-t0,flush=True)
