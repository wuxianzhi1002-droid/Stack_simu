import sys,importlib.util,json,time,hashlib
from pathlib import Path
import numpy as np
p=Path(__file__).with_name('lct_blind_private.py');sp=importlib.util.spec_from_file_location('polar_new',p);m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m);O=m.O;OUT=m.BASE/'full13_scan';OUT.mkdir(exist_ok=True);w=m.w;priv=next(v for v in json.loads((m.BASE.parent/'blind_cases_private.json').read_text())['cases'] if v['id']==__import__('os').environ['ABCD_BLIND']);nn=m.it.indices([w],reference=1.);rw=m.it.rt([w],nn[1:],priv['film_nm'],polarization='s')[0][0];m.co=np.r_[.5*m.tout*m.r,np.array([.5*m.tout*4*m.n/(1+m.n)**2*rw*(-m.r*rw)**(j-1) for j in range(1,13)])];meta=O/f'field_interface_{w:g}.json';rows=json.loads(meta.read_text())['rows'];model=m.models;refpath=m.R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1'/f'ray_reference_scan_{w:g}.json';refbytes=refpath.read_bytes() if refpath.exists() else b'';refs=json.loads(refbytes) if refbytes else [model[0]];shifts=np.array([-4.,-2.,0.,2.,4.]) if len(refs)==5 else np.array([0.]);nref=len(refs);m.models=refs+model[1:];g=np.zeros((5,13,13),complex);cross=np.zeros((nref,5,13),complex);pr=np.zeros((nref,5));ck=OUT/f'checkpoint_{w:g}.npz';sig=hashlib.sha256(meta.read_bytes()+Path(__file__).read_bytes()+p.read_bytes()+(m.BASE/f'ray_lct_all_{w:g}.json').read_bytes()+refbytes).hexdigest();start=0
if ck.exists():
 d=np.load(ck);assert str(d['signature'])==sig;start=int(d['done']);g=d['gram'];cross=d['cross'];pr=d['pr'];print('resume',w,start,flush=True)
t0=time.perf_counter()
for j in range(start,len(rows)):
 row=rows[j];f=np.load(O/row['output'])['field_bs'].astype(complex);f=np.roll(f[:,:,::-1],1,axis=-1);f[0]*=-1;F,W=m.calc(f,24,64);sample=F[nref:]*m.co[:,None,None,None,None];wt=row['source_weight']*row['polarization_weight']
 for sh in range(nref):
  ref=-.5*F[sh];pr[sh]+=wt*np.sum(abs(ref)**2*W[None,None],axis=(1,2,3));factor=np.exp(1j*m.k*2*shifts[sh]);cross[sh]+=factor*wt*np.sum(sample*np.conj(ref)[None]*W[None,None,None],axis=(2,3,4)).T
 for a in range(13):
  for b in range(13):g[:,a,b]+=wt*np.sum(sample[a]*np.conj(sample[b])*W[None,None],axis=(1,2,3))
 if (j+1)%5==0:
  tmp=OUT/f'checkpoint_{w:g}.tmp.npz';np.savez_compressed(tmp,done=j+1,gram=g,cross=cross,pr=pr,signature=sig);tmp.replace(ck);print('w',w,'mode',j+1,'time',time.perf_counter()-t0,flush=True)
i=nref//2;np.savez_compressed(OUT/f'gh5_{w:g}_polar_fast_gram.npz',gram=g,cross=cross[i],Pr=pr[i]);
if nref==5:np.savez_compressed(OUT/f'gh5_refscan_{w:g}.npz',shifts_mm=shifts,cross_slow=cross,Pr=pr)
Ps=g.sum(axis=(1,2)).real;C=cross[i].sum(axis=1);assert np.all(abs(C)**2<=Ps*pr[i]*(1+1e-8));out={'wavelength_nm':w,'source_modes':25,'polarizations':2,'elapsed_s_this_run':time.perf_counter()-t0,'Ps':Ps.tolist(),'Pr':pr[i].tolist(),'C_real':C.real.tolist(),'C_imag':C.imag.tolist(),'amplitude':(2*abs(C)).tolist(),'visibility':(2*abs(C)/(Ps+pr[i])).tolist(),'model':'all 13 physical paths directly propagated for every mode; shared reference geometry; five scan shifts where saved', 'reference_shift_count':nref,'signature':sig};(OUT/f'gh5_{w:g}_polar_fast.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
