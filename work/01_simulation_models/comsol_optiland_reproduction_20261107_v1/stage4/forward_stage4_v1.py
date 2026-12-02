from pathlib import Path
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='4'
import numpy as np,json,csv,sys,hashlib
from scipy.interpolate import PchipInterpolator
P=Path(__file__).resolve().parent;S=P.parent/'stage2';root=P.parents[3];old=root/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';plan=json.loads((S/'stage2_case_plan_v1.json').read_text());ints=sorted([(r['order'],r['lo_nm'],r['hi_nm']) for r in plan],key=lambda x:x[1]);assert len(ints)==88 and max(abs(a[2]-b[1]) for a,b in zip(ints,ints[1:]))<1e-9
with (old/'truth_lines_phys_v2step002g64.csv').open(encoding='utf-8-sig',newline='') as f:lines=list(csv.DictReader(f));assert len(lines)==21
H=6.62607015e-34;C=299792458.;N=2048;pitch=.0135;sig=.006/(2*np.sqrt(2*np.log(2)))
def continuum(l):return 1e-12*(1+.25*np.sin(2*np.pi*(l-200)/160)+.15*(l-400)/200)
def cache(m):return S/('order_044_native_merged_v1.npz' if m==44 else ('order_045_native_v2p3.npz' if m==45 else f'order_{m:03d}_native_v4p3.npz'))
def render(m,ngauss,continuum_step=.005,include_continuum=True):
 lo,hi=next((lo,hi) for q,lo,hi in ints if q==m);z=np.load(cache(m));valid=z['valid'];good=valid.all(axis=0);assert np.array_equal(valid,np.broadcast_to(good,valid.shape));rw=z['ray_weights'][good];fn=PchipInterpolator(z['wavelength_nm'],z['coords_mm'][:,good,:],axis=0,extrapolate=False);ls=[];ps=[];tags=[]
 if include_continuum:
  n=int(np.ceil((hi-lo)/continuum_step));dl=(hi-lo)/n;wl=lo+(np.arange(n)+.5)*dl;ls.extend(wl);ps.extend(continuum(wl)*dl);tags.extend(['continuum']*n)
 nodes,weights=np.polynomial.legendre.leggauss(ngauss)
 for line in lines:
  mu=float(line['center_nm']);power=float(line['power_W']);wl=mu+nodes*7*sig;pw=weights*np.exp(-.5*((wl-mu)/sig)**2);pw=pw/pw.sum()*power;mask=(wl>=lo)&(wl<hi);ls.extend(wl[mask]);ps.extend(pw[mask]);tags.extend([line['tag']]*int(mask.sum()))
 wl=np.array(ls);pp=np.array(ps);power=np.zeros(N*N);el=np.zeros(N*N);dep=0.;post=0.;
 for st in range(0,len(wl),32):
  l=wl[st:st+32];p=pp[st:st+32];ij=np.floor(fn(l)/pitch+N/2).astype(int);ok=(ij[:,:,0]>=0)&(ij[:,:,0]<N)&(ij[:,:,1]>=0)&(ij[:,:,1]<N);idx=(ij[:,:,1]*N+ij[:,:,0])[ok];eta=.25*(1+.20*np.cos(2*np.pi*(l-200)/400));post+=float((p*eta).sum());vals=p[:,None]*eta[:,None]*rw[None,:];np.add.at(power,idx,vals[ok]);np.add.at(el,idx,(vals*(.8*.1*(l*1e-9)/(H*C))[:,None])[ok]);dep+=float(vals[ok].sum())
 ids=np.flatnonzero((power!=0)|(el!=0));return ids,power[ids],el[ids],{'order':m,'gauss_order':ngauss,'continuum':include_continuum,'samples':len(wl),'input_W':float(pp.sum()),'eta_output_W':post,'deposited_W':dep,'invalid_weight':float(z['ray_weights'][~good].sum()),'line_nodes':len([x for x in tags if x!='continuum'])}
if __name__=='__main__':
 m=int(sys.argv[1]);order=int(sys.argv[2]);cont=sys.argv[3]=='yes';suffix=f'g{order}_'+('science' if cont else 'lines');out=P/f'order_{m:03d}_{suffix}_v1.npz';meta=P/f'order_{m:03d}_{suffix}_v1.json';assert not out.exists() and not meta.exists();ids,p,e,report=render(m,order,include_continuum=cont);np.savez_compressed(out,pixel_id=ids.astype(np.uint32),pixel_power_W=p,expected_electrons=e);report['sha256']=hashlib.sha256(out.read_bytes()).hexdigest();meta.write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
