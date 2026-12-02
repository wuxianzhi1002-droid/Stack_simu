"""PEC-only finite-OPD factorized check; 2x guard grid, no endpoint-Filon correction.
Reads only reference_cross_slow and slow_opd_m in node archives; no sample arrays/config.
"""
from pathlib import Path
import sys,json,hashlib,time
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.fft import fft,rfft
src=Path(__file__).with_name('blind_fit_v2.py').read_text(encoding='utf8').split('# Data-driven bounded period scan')[0].replace('(wave>=220) & (wave<=598)','(wave>=200) & (wave<=600)').replace('[::32]','')
exec(compile(src,'blind_model_prefix','exec'))
native=Path(sys.argv[2]);best_data=json.loads(native.read_text()); best=next(i for i in best_data['results'] if i['name']=='trim_8x');x0=np.array(best['parameters'])/scale
saved={key:globals()[key] for key in ('w','trans','n','q','r0','rb','tt','Q')}
def configure(wavelength):
 global w,trans,n,q,r0,rb,tt,Q
 w=wavelength;trans=np.linalg.norm(geom['center_carrier'](w,k['planes'],np),axis=1);n=ns['indices'](w);u=(w/1000)**2;n[0]=np.sqrt(1+sum(b*u/(u-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))));c=np.sqrt(1-(trans/n)**2+0j);q=n/c;r0=(q[0]-q[1])/(q[0]+q[1]);rb=-r0;tt=4*q[0]*q[1]/(q[0]+q[1])**2;Q=4*np.pi*np.sqrt(1-trans**2)/w

def restore():globals().update(saved)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
base=root/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1'; nodes=base/'collected_production_01/nodes';data=root/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';holds={201.113,238.713,287.319,347.137,409.271,473.113,531.731,598.317}
paths=sorted(nodes.glob('wave_*/node.npz')); rows=[];hashes={}
for path in paths:
 wave_node=float(path.parent.name.removeprefix('wave_').replace('p','.'))
 if wave_node in holds:continue
 with np.load(path) as z:
  slow=z['slow_opd_m'].copy();cross=z['reference_cross_slow'].copy()
 if rows:assert np.array_equal(slow,rows[0][1])
 rows.append((wave_node,slow,cross));hashes[str(wave_node)]=sha(path)
rows.sort(key=lambda x:x[0]); assert len(rows)==85
knots=np.array([v[0] for v in rows]); node_cross=np.stack([v[2] for v in rows]);slow=rows[0][1]
with np.load(data/'instrument.npz') as z:axis=z['internal_nm'].copy();electron=z['electron_weight'].copy()
N=200000;step=80e-9;mult=2;nfft=N*mult;ds=1/(nfft*step);sigma=np.arange(nfft)*ds;wr=np.divide(1e9,sigma,out=np.full_like(sigma,np.inf),where=sigma>0);ids=np.flatnonzero((wr>=axis[0])&(wr<=axis[-1]));wi=wr[ids];weight=(1e9/sigma[ids]**2)*np.interp(wi,axis,electron)/max(electron);t=np.arange(-100000,100001)*step;nidx=np.mod(np.arange(-100000,100001),nfft);W=CubicSpline(slow,np.eye(33),axis=0)(t)
print('interpolating PEC',len(ids),flush=True); spline=CubicSpline(knots,node_cross,axis=0);cross=np.empty((33,5,len(ids)),complex)
for first in range(0,len(ids),4096):
 sl=slice(first,min(first+4096,len(ids)));cross[:,:,sl]=np.transpose(spline(wi[sl]),(1,2,0))*weight[sl]
del spline,node_cross,rows

def calc(rho):
 ac=np.zeros((5,len(t)));tmp=np.zeros((5,nfft),complex)
 for j in range(33):
  tmp.fill(0);tmp[:,ids]=cross[j]*rho
  vals=fft(tmp,axis=1,workers=1)[:,nidx]*ds;ac+=2*vals.real*W[:,j]
 return ac
start=time.time();ref=calc(1.0);ref_fft=rfft(ref[:,:-1],axis=1);print('reference complete',time.time()-start,flush=True)
archive=base/'postproduction_final_01/recovery_guard/data.npz'
with np.load(archive) as z:
 arc=z['reference_ac_2x'].copy();spec=z['reference_spectrum_2x'].copy()
closure={'ac_max_abs':float(np.max(abs(ref-arc))),'ac_max_over_peak':float(np.max(abs(ref-arc))/np.max(abs(arc))),'spectrum_max_abs':float(np.max(abs(ref_fft-spec))),'spectrum_max_over_peak':float(np.max(abs(ref_fft-spec))/np.max(abs(spec)))}
print('PEC closure',closure,flush=True)
def forward(x):
 configure(wi);rho=pred(x*scale);restore();ac=calc(rho);S=rfft(ac[:,:-1],axis=1);return np.real(S[:,ix]*ref_fft[:,ix].conj())/abs(ref_fft[:,ix])**2

def jac_point(x):
 h=1e-4;eye=np.eye(7);return np.column_stack([((pred((x+eye[j]*h)*scale)-pred((x-eye[j]*h)*scale))/(2*h)).ravel() for j in range(7)])
mask=(w>=220)&(w<=598);mask2=np.broadcast_to(mask,(5,len(w))).ravel()
rmse=lambda v:float(np.sqrt(np.mean(v[:,mask]**2)))
x=x0.copy();trajectory=[];initial=None
for iteration in range(4):
 forward_y=forward(x);initial=forward_y if initial is None else initial
 trajectory.append({'iteration':iteration,'parameters':(x*scale).tolist(),'rmse_trim':rmse(forward_y-y)})
 if iteration<3:
  J=jac_point(x);delta=np.linalg.lstsq(J[mask2],-(forward_y-y).ravel()[mask2],rcond=None)[0];x=np.clip(x+delta,lo/scale,hi/scale)
x1=x;updated=forward_y
syn=np.array([97.83,-.0023,.0031,26.4,14.2,45.2,34.8]);target=forward(syn/scale);xs=(syn+np.array([.001,.0001,-.0001,.1,-.1,.1,-.1]))/scale;syn_trajectory=[]
for iteration in range(3):
 syn_forward=forward(xs);syn_start=syn_forward if iteration==0 else syn_start;syn_trajectory.append({'iteration':iteration,'parameters':(xs*scale).tolist(),'rmse_trim':rmse(syn_forward-target)})
 if iteration<2:
  Js=jac_point(xs);d=np.linalg.lstsq(Js[mask2],(target-syn_forward).ravel()[mask2],rcond=None)[0];xs=np.clip(xs+d,lo/scale,hi/scale)
xs1=xs;syn_fit=syn_forward
np.savez_compressed(out/'finite_scan_arrays.npz',wavelength_nm=w,reference_ac=ref,reference_spectrum=ref_fft,observed=y,initial=initial,updated=updated,synthetic_target=target,synthetic_initial=syn_start,synthetic_updated=syn_fit)
rmse=lambda v:float(np.sqrt(np.mean(v[:,mask]**2)))
result={'method':'2x guard rectangular FFT frequency quadrature, no Filon endpoint correction, 33-node cubic slow interpolation; candidate real TMM ratio times independent PEC cross; 200000-point FFT after -8 mm start.','pec_node_count':len(hashes),'pec_node_sha256':hashes,'instrument_sha256':sha(data/'instrument.npz'),'archive_sha256':sha(archive),'native_fit_sha256':sha(native),'unit_pec_closure':closure,'primary_compare':'2x forward/2x PEC against 8x Filon-corrected phase ratio; integration/endpoint difference remains','initial':{'parameters':(x0*scale).tolist(),'rmse_trim':rmse(initial-y)},'updated':{'parameters':(x1*scale).tolist(),'rmse_trim':rmse(updated-y),'delta_physical':((x1-x0)*scale).tolist()},'synthetic':{'parameters':syn.tolist(),'initial_parameters':syn_trajectory[0]['parameters'],'updated_parameters':(xs1*scale).tolist(),'initial_rmse':rmse(syn_start-target),'updated_rmse':rmse(syn_fit-target),'max_parameter_abs_error':abs(xs1*scale-syn).tolist()},'trajectory':trajectory,'synthetic_trajectory':syn_trajectory,'elapsed_s':time.time()-start}
(out/'finite_scan.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k!='pec_node_sha256'},indent=2),flush=True)
