import json,hashlib,sys,importlib.util,argparse
from pathlib import Path
import numpy as np
from scipy.interpolate import RectBivariateSpline
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1'/'corrected_v2';O.mkdir(parents=True,exist_ok=True);ROOT=R/'work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/fields_06';bundle=R/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/code';sys.path.insert(0,str(bundle));import native_zbf_reader as zbf;import geometry as geo
arg=argparse.ArgumentParser();arg.add_argument('--wavelength',type=int,required=True);wave=arg.parse_args().wavelength;src=R/'wiki/02_Literature/Materials/EQ-99X_datasheet_digitized_220_580nm_5nm.csv';series=json.loads((R/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/native_resume02/series.json').read_text(encoding='utf8'));cases=[x for x in series['cases'] if x['wavelength_nm']==wave and x['polarization']=='x'];assert len(cases)==1;planes=cases[0]['planes'];R5=np.array(planes['5']['R']);stoporigin=np.array(planes['5']['origin_mm']);mirror=np.array(planes['3']['origin_mm']);normal=np.array(planes['3']['normal']);polbase=[];stored=[];hashes={}
for pol in ('x','y'):
 d=ROOT/f'w{wave}_{pol}_n1024';before=d/'after_oap.zbf';after=d/'physical_stop_input.zbf'
 if not before.exists():
  base=R/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1'
  candidates=[base/k/f'{wave:.6f}nm_{pol}' for k in ('native_resume02','native_run01')];d=next(v for v in candidates if (v/'oap.zbf').exists());before=d/'oap.zbf';after=d/'stop_input.zbf'
 f=zbf.read_zbf(before);g=zbf.read_zbf(after);assert f['index']==g['index']==1.;polbase.append(f);stored.append(g)
 for p in (before,after):hashes[p.relative_to(R).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
N=1024;dx=3.2e-3/N;axis=(np.arange(N)-N//2)*dx;X,Y=np.meshgrid(axis,axis);coverage=np.zeros((N,N));
for ox in (np.arange(8)+.5)/8-.5:
 for oy in (np.arange(8)+.5)/8-.5:coverage+=((X+ox*dx)**2+(Y+oy*dx)**2<=(.5e-3)**2)/64
splines=[]
for f in polbase:
 a=[]
 for key in ('Ex','Ey'):
  t=f[key]/np.sqrt(f['dx_m']*f['dy_m']);a.append((RectBivariateSpline(f['y_m'],f['x_m'],t.real),RectBivariateSpline(f['y_m'],f['x_m'],t.imag)))
 splines.append(a)
def stop_ray(pos):
 origin=mirror+np.array([pos[0],pos[1],-203.2]);di=geo.unit(mirror-origin);nn=normal*np.sign(np.dot(di,normal));ci=di@nn;dr=di-2*ci*nn;t=(stoporigin-mirror)@R5[:,2]/(dr@R5[:,2]);h=R5.T@(mirror+t*dr-stoporigin);dv=R5.T@dr
 ei=geo.unit(np.array([1.,0.,0.])-di*di[0]);E=np.stack((ei,np.cross(di,ei)),axis=1).astype(complex);ss,pi=geo.bases(di,nn);po=np.cross(ss,dr);nm=.7+7j;ct=np.sqrt(1-(1-ci*ci)/(nm*nm));rs=(ci-nm*ct)/(ci+nm*ct);rp=(nm*ci-ct)/(nm*ci+ct);J=rs*ss[:,None]*(ss@E)[None]+rp*po[:,None]*(pi@E)[None];return h,dv,(R5.T@J)[:2]
h0,d0,J0=stop_ray([0.,0.]);freq=np.fft.fftfreq(N*2,dx);fx,fy=np.meshgrid(freq,freq);w=wave*1e-9;k=2*np.pi/w;rad=1-(w*fx)**2-(w*fy)**2;tf=np.exp(1j*k*.03*np.sqrt(np.maximum(rad,0)));tf[rad<0]=0
# Scalar angular spectrum, centered embedding; no source-mode interference.
def forward(a):
 z=np.zeros((2*N,2*N),complex);z[N//2:N//2+N,N//2:N//2+N]=a;u=np.fft.ifft2(np.fft.fft2(z)*tf);return u[N//2:N//2+N,N//2:N//2+N],np.sum(abs(u)**2),np.sum(abs(u[N//2:N//2+N,N//2:N//2+N])**2)
rows=[];modes=geo.modes(5,[100.,180.]);assert len(modes)==25;center_error=[]
for ix,mode in enumerate(modes):
 hit,d,J=stop_ray(mode['xy_mm']);shift=(hit-h0)[:2]*1e-3;q=(d-d0)[:2];mix=np.conj(np.linalg.solve(J0,J));phase=np.exp(1j*k*(q[0]*X+q[1]*Y));pre=np.empty((2,2,N,N),complex)
 for pol in range(2):
  for comp in range(2):
   re,im=splines[pol][comp];pre[pol,comp]=(re(axis-shift[1],axis-shift[0])+1j*im(axis-shift[1],axis-shift[0]))*dx
 for pol in range(2):
  f=(mix[0,pol]*pre[0]+mix[1,pol]*pre[1])*np.conj(phase)*np.sqrt(coverage)
  if mode['id']=='2_2':
   gold=np.stack([stored[pol]['Ex'],stored[pol]['Ey']]);center_error.append(float(np.linalg.norm(f-gold)/np.linalg.norm(gold)))
  # Native local phase is conjugated once, as in frozen RF-registration convention.
  physical=np.conj(f);bs=np.empty_like(physical);full=0.;crop=0.
  for c in range(2):bs[c],v,t=forward(physical[c]);full+=v;crop+=t
  edge=np.zeros((N,N),bool);edge[:16]=True;edge[-16:]=True;edge[:,:16]=True;edge[:,-16:]=True;stop=float(np.sum(abs(physical)**2));bsnorm=float(np.sum(abs(bs)**2));edgefrac=float(np.sum(abs(bs[:,edge])**2)/bsnorm)
  dest=O/f'mode{wave}_{mode["id"]}_{pol}.npz';np.savez_compressed(dest,field_bs=bs.astype(np.complex64),pitch_m=dx,wavelength_nm=wave,source_xy_mm=mode['xy_mm'],source_weight=mode['weight'],polarization_weight=.5,stop_power_per_W=stop,bs_power_per_W=bsnorm)
  rows.append(dict(id=mode['id'],source_xy_mm=mode['xy_mm'],source_weight=mode['weight'],polarization=pol,polarization_weight=.5,stop_shift_mm=(shift*1000).tolist(),direction_delta=q.tolist(),stop_power=stop,bs_power=bsnorm,crop_fraction=bsnorm/full,edge16_power_fraction=edgefrac,propagation_norm_rel_error=abs(full/stop-1),output=dest.name))
 print('saved mode',mode['id'],flush=True)
source=np.genfromtxt(src,delimiter=',',names=True,encoding='utf-8-sig');select=(source['wavelength_nm']>=200)&(source['wavelength_nm']<=600);np.savetxt(O/'eq99x_200_600_nodes.csv',np.column_stack([source['wavelength_nm'][select],source['approx_spectral_radiance_mW_mm2_sr_nm'][select]]),delimiter=',',header='wavelength_nm,radiance_mW_per_mm2_sr_nm',comments='')
summary=dict(wavelength_nm=wave,mode_count=len(rows),source_mode_count=25,polarizations=2,source_weight_sum=sum(m['weight'] for m in modes),two_polarization_weights_sum=1.,FWHM_um=[100,180],stop_diameter_mm=1.,distance_stop_to_bs_mm=30.,new_P0_to_bs_mm=100.,P0_physical_note='P0 is 70mm before stop; these fields are on the BS interface, not the true pre-stop field at P0.',fields='input native OAP ZBF, real chief shift and GH5 tilt/Jones applied with conjugation-consistent sign; once stop, physical complex field 30mm angular spectrum to BS',p0_basis='provisional stop transverse x/y mapped to FTS x/y; handedness and polarization mapping must be independently validated',normalization='native 1 W per source-mode polarized upstream control, no renormalization after stop; source radiance not yet converted to absolute input W',stored_center_stop_rel_error=center_error,max_unitarity_error=max(r['propagation_norm_rel_error'] for r in rows),max_crop_lost=max(1-r['crop_fraction'] for r in rows),max_edge_fraction=max(r['edge16_power_fraction'] for r in rows),source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),source_field_sha256=hashes,rows=rows)
(O/f'field_interface_{wave}.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print('center error',center_error,'max crop loss',summary['max_crop_lost'],'edge',summary['max_edge_fraction'],flush=True)
