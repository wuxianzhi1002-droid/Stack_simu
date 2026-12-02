import sys,importlib.util,json
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];src=R/'work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/make_bs_modes_v2.py';prefix=src.read_text(encoding='utf8').split('rows=[];modes=')[0];G={'__file__':str(src),'__name__':'stop_generator'};exec(compile(prefix,str(src),'exec'),G);p=R/'work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/lct_polar_corrected_v4.py';spec=importlib.util.spec_from_file_location('lct_dyn',p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);normal=m.models;combined=[]
for model in normal:
 c=dict(model);jac=np.array(c['jacobian']);jac[:4,2:4]+=30*jac[:4,:2];c['jacobian']=jac.tolist();chief=np.array(c['chief']);chief[4]+=30.;c['chief']=chief.tolist();combined.append(c)
rows=[]
for mid,pol in [('2_2',0),('2_1',1),('0_0',0)]:
 mode=next(x for x in G['geo'].modes(5,[100.,180.]) if x['id']==mid);hit,d,J=G['stop_ray'](mode['xy_mm']);shift=(hit-G['h0'])[:2]*1e-3;q=(d-G['d0'])[:2];mix=np.conj(np.linalg.solve(G['J0'],J));ramp=np.exp(-1j*G['k']*(q[0]*G['X']+q[1]*G['Y']));pre=[]
 for t in range(2):
  comps=[]
  for comp in range(2):
   re,im=G['splines'][t][comp];comps.append((re(G['axis']-shift[1],G['axis']-shift[0])+1j*im(G['axis']-shift[1],G['axis']-shift[0]))*G['dx'])
  pre.append(np.array(comps))
 E=np.conj((mix[0,pol]*pre[0]+mix[1,pol]*pre[1])*ramp*np.sqrt(G['coverage']));E=np.roll(E[:,:,::-1],1,axis=-1);E[0]*=-1;m.models=combined;F,W=m.calc(E,24,64);m.models=normal;f=np.load(m.O/f'mode{m.w:g}_{mid}_{pol}.npz')['field_bs'].astype(complex);f=np.roll(f[:,:,::-1],1,axis=-1);f[0]*=-1;H,_=m.calc(f,24,64)
 def metric(X):
  sam=np.einsum('i,ircyx->rcyx',m.co,X[1:]);ref=-.5*X[0];return np.sum(abs(sam)**2*W[None,None],axis=(1,2,3)),np.sum(abs(ref)**2*W[None,None],axis=(1,2,3)),np.sum(sam*np.conj(ref)*W[None,None],axis=(1,2,3))
 a=metric(F);b=metric(H);rows.append(dict(mode=mid,polarization=pol,max_C_rel=float(np.max(abs(a[2]-b[2])/abs(b[2]))),max_Ps_rel=float(np.max(abs(a[0]-b[0])/b[0])),max_Pr_rel=float(np.max(abs(a[1]-b[1])/b[1]))));print(rows[-1],flush=True)
(m.BASE/'corrected_v4'/f'combined_stop_comparison_v4_{m.w:g}.json').write_text(json.dumps(rows,indent=2))
