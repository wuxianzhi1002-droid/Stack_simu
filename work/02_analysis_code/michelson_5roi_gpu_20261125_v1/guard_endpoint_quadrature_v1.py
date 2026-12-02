"""Correct saved 2/4/8 spectral sums using explicit clipped trapezoid endpoints."""
import json,hashlib,time
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from spectrum_core_v2 import SpectralModel,ROOT,D,B
R=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1';F=R/'postproduction_final_01';NODES=R/'collected_production_01/nodes';O=R/'guard_endpoint_quadrature_01'
if O.exists():raise FileExistsError(O)
cfg=json.loads((B/'code/config.json').read_text());waves=sorted(float(x.stem.split('_')[1]) for x in D.glob('field_*.json'));holds=cfg['native_holdout_nm'];knots=[w for w in waves if w not in holds];paths=[NODES/('wave_'+('%09.3f'%w).replace('.','p'))/'node.npz' for w in knots];model=SpectralModel(knots,paths);inst=np.load(D/'instrument.npz');src_axis=inst['internal_nm'];src=inst['electron_weight'];lo=1e9/src_axis[-1];hi=1e9/src_axis[0];N=200000;step=80e-9;opd=np.arange(-100000,100001)*step;W=CubicSpline(model.slow,np.eye(33),axis=0)(opd);records={};out={'opd_m':opd};start=time.time()
def field(s):
 wl=np.array([1e9/s]);assert src_axis[0]-1e-10<=wl[0]<=src_axis[-1]+1e-10;z=model.evaluate(wl);weight=(1e9/s**2)*np.interp(wl[0],src_axis,src)/np.max(src);return {k:v[0]*weight for k,v in z.items()}
def term(v,s,kind):
 ac=2*np.real((W@v[kind+'_cross_slow'])*np.exp(-2j*np.pi*s*opd)[:,None]).T;dc=v[kind+'_arm_a'][:,None]+(W@v[kind+'_arm_b']).T;return ac,dc
for mult,folder in ((2,'recovery_guard'),(4,'recovery_guard'),(8,'grid_guard_4x8x_01')):
 z=np.load(F/folder/'data.npz');ds=1/(N*mult*step);first=np.ceil(lo/ds)*ds;last=np.floor(hi/ds)*ds;dl=first-lo;dh=hi-last;bounds=[(lo,dl/2),(first,(dl-ds)/2),(last,(dh-ds)/2),(hi,dh/2)];records[str(mult)]={'ds_m_inv':ds,'lower_remainder_m_inv':float(dl),'upper_remainder_m_inv':float(dh),'boundaries_sigma_and_coefficient':bounds};corr={kind:{'ac':np.zeros((5,len(opd))),'dc':np.zeros((5,len(opd)))} for kind in ('sample','reference')}
 for sig,coef in bounds:
  v=field(sig)
  for kind in corr:
   ac,dc=term(v,sig,kind);corr[kind]['ac']+=coef*ac;corr[kind]['dc']+=coef*dc
 for kind in corr:
  ac=z[f'{kind}_ac_{mult}x']+corr[kind]['ac'];dc=z[f'{kind}_dc_{mult}x']+corr[kind]['dc'];out[f'{kind}_ac_{mult}x']=ac;out[f'{kind}_dc_{mult}x']=dc;out[f'{kind}_spectrum_{mult}x']=np.fft.rfft(ac[:,:-1],axis=1)
 S=out[f'sample_spectrum_{mult}x'];Ref=out[f'reference_spectrum_{mult}x'];freq=z['rfft_frequency_m_inv'];mask=(freq[None,:]>=1e9/600)&(freq[None,:]<=1e9/200)&(abs(Ref)>np.max(abs(Ref),axis=1)[:,None]*1e-3);out[f'mask_{mult}x']=mask;out[f'ratio_{mult}x']=np.divide(np.real(S*Ref.conj()),abs(Ref)**2,out=np.full_like(abs(Ref),np.nan),where=mask)
# Shared domain: intersect all masks, then 200–600 nm inclusive.
freq=np.fft.rfftfreq(N,step);wave=np.divide(1e9,freq,out=np.full_like(freq,np.inf),where=freq>0);common=out['mask_2x']&out['mask_4x']&out['mask_8x'];comparisons={}
for a,b in ((2,4),(4,8)):
 d=abs(out[f'ratio_{a}x']-out[f'ratio_{b}x']);rows=[]
 for i in range(5):
  m=common[i]&np.isfinite(d[i]);j=np.nanargmax(np.where(m,d[i],np.nan));rows.append({'channel':i,'max_abs':float(d[i,j]),'wavelength_nm':float(wave[j]),'distance_nm':float(min(wave[j]-200,600-wave[j])),'rms':float(np.sqrt(np.mean(d[i,m]**2))),'count':int(m.sum())})
 comparisons[f'{a}x_to_{b}x']=rows
out['common_mask']=common;O.mkdir();np.savez_compressed(O/'data.npz',**out);report={'scope':'Same saved complex scan fields and nominal source; rectangular frequency samples corrected to clipped composite trapezoid with exact physical band-end evaluations; no new source field; preserves OPD/geometry. Diagnostic 2/4/8 convergence and common 200–600nm mask; not an upstream convergence test.','bounds_nm':[float(src_axis[0]),float(src_axis[-1])],'weights':records,'comparisons':comparisons,'elapsed_s':time.time()-start,'data_sha256':hashlib.sha256((O/'data.npz').read_bytes()).hexdigest()};(O/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
