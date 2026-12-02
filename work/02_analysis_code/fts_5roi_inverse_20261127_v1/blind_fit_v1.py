"""Blind factorized TMM diagnostic. No generation config, sample Gram, source or previous fit."""
from pathlib import Path
import sys,json,hashlib,ast,time
import numpy as np
from scipy.special import j1
from scipy.optimize import least_squares
root=Path(r"D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu")
bundle=root/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle'
known=root/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/collection_20261021_111120/data/known.json'
primary=root/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/guard_filon_correction_01/data.npz'
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
def extract(path,names,namespace):
 t=ast.parse(path.read_text(encoding='utf-8-sig'));n=[v for v in t.body if isinstance(v,ast.FunctionDef) and v.name in names];assert {v.name for v in n}==set(names);exec(compile(ast.fix_missing_locations(ast.Module(body=n,type_ignores=[])),str(path),'exec'),namespace)
ns={'np':np};extract(bundle/'frozen/interfaces.py',{'indices','silica_n','rt'},ns)
geom={};extract(bundle/'code/model.py',{'center_carrier'},geom)
k=json.loads(known.read_text());cent=np.array(k['centers_nm']);
lo=np.array([95.,-.05,-.05,20.,1.,30.,30.]);hi=np.array([105.,.05,.05,40.,20.,50.,50.]);scale=np.array([.1,.001,.001,10,10,10,10])
with np.load(primary) as z:
 freq=np.fft.rfftfreq(200000,80e-9);wave=np.divide(1e9,freq,out=np.full_like(freq,np.inf),where=freq>0);valid=np.all(z['mask_8x'],axis=0);obs=z['ratio_8x'].copy()
ix=np.flatnonzero(valid & (wave>=220) & (wave<=598))[::32];w=wave[ix];y=obs[:,ix];trans=np.linalg.norm(geom['center_carrier'](w,k['planes'],np),axis=1);n=ns['indices'](w);u=(w/1000)**2;n[0]=np.sqrt(1+sum(b*u/(u-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))))
c=np.sqrt(1-(trans/n)**2+0j);q=n/c;r0=(q[0]-q[1])/(q[0]+q[1]);rb=-r0;tt=4*q[0]*q[1]/(q[0]+q[1])**2;Q=4*np.pi*np.sqrt(1-trans**2)/w

def pred(p):
 rw=ns['rt'](w,n[1:],p[3:],trans)[0];paths=[r0];term=tt*rw
 for i in range(12):paths.append(term);term=term*rb*rw
 sl=np.tan(np.deg2rad(p[1:3]));loc=p[0]*1000+cent@sl;radius=100000*np.linalg.norm(sl)
 raw=np.broadcast_to(sum(abs(t)**2 for t in paths),(5,len(w))).copy()
 for m in range(1,13):
  corr=sum(paths[j+m]*paths[j].conj() for j in range(13-m));z=m*Q*radius;disk=np.ones_like(z);np.divide(2*j1(z),z,out=disk,where=abs(z)>1e-14);raw+=2*np.real(corr[None,:]*disk[None,:]*np.exp(1j*m*Q[None,:]*loc[:,None]))
 return raw

def residual(x, target=y):return (pred(x*scale)-target).ravel()
# Seven distinct deterministic starts, chosen from observation periodic peak and broad bounds; no generation parameters.
starts=[[100.22, .012,-.009,23,5,35,47],[100.22,-.017,.013,37,16,47,34],[99.64,.007,.018,27,17,33,46],[100.92,-.013,-.015,35,4,46,35],[97.4,.02,-.02,22,14,48,32],[103.3,-.02,.02,38,6,32,48]]
records=[];t=time.time()
for i,p in enumerate(starts):
 r=least_squares(residual,np.array(p)/scale,bounds=(lo/scale,hi/scale),max_nfev=55,ftol=1e-9,xtol=1e-9,gtol=1e-9)
 records.append({'start':p,'result':(r.x*scale).tolist(),'rmse':float(np.sqrt(np.mean(r.fun**2))),'status':int(r.status),'message':r.message,'nfev':r.nfev,'optimality':float(r.optimality)})
 print(i,records[-1],flush=True)
(out/'blind_fit.json').write_text(json.dumps({'scope':'Pointwise factorized real intensity TMM approximation; no FTS convolution or independent reference complex response. Preliminary only.', 'selection':'220–598 nm each 32nd native frequency point','count_per_roi':len(ix),'scale':scale.tolist(),'runs':records,'elapsed_s':time.time()-t},indent=2),encoding='utf8')
