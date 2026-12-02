"""Independent double-grid and direct quadrature benchmark; synthetic, not source data."""
import json,time
from pathlib import Path
import numpy as np,cupy as cp
OUT=Path('output/spectral_integration_synthetic_01')
if OUT.exists():raise FileExistsError(OUT)
N=200000; step=80e-9; ns=cp.arange(-100000,100001,dtype=cp.int64); op=ns*step; selected=cp.asarray([-100000,-81371,-55017,-12345,0,11327,65119,99999,100000],dtype=cp.int64); offsets=selected+100000
# Smooth independently defined sample/reference spectra, five channels, with a 200um fast spectral phase.
def density(s,kind):
 lo=1/(600e-9);hi=1/(200e-9);u=(s-lo)/(hi-lo);win=cp.where((u>0)&(u<1),cp.sin(cp.pi*cp.clip(u,0,1))**4,0);pulse=1+0.12*cp.cos(2*cp.pi*s*.0002) if kind=='sample' else cp.ones_like(s);scale=1+cp.arange(5,dtype=cp.float64)*.07;return (win*pulse)[None,:]*scale[:,None]*(1+0.03j*cp.sin(s[None,:]*1e-6+scale[:,None]))
def calc(n,kind):
 ds=1/(n*step);s=cp.arange(n,dtype=cp.float64)*ds;density0=density(s,kind);base=cp.fft.ifft(density0,axis=1)*n*ds;arr=2*cp.real(base[:,cp.mod(ns,n)])*(1+.02*op[None,:]/.008);return arr,ds
t=time.time();reports={};arrays={}
for kind in ('sample','reference'):
 coarse,dc=calc(N,kind);fine,df=calc(2*N,kind);s=cp.arange(2*N,dtype=cp.float64)*df;f=density(s,kind);direct=[]
 for n in selected:
  x=float(n)*step;direct.append(2*cp.real(cp.sum(f*cp.exp(2j*cp.pi*s*x)[None,:],axis=1))*df*(1+.02*x/.008))
 direct=cp.stack(direct,axis=1);den=cp.maximum(cp.max(cp.abs(fine),axis=1),1e-300);reports[kind]={'coarse_vs_fine_max_abs_per_channel_over_fine_peak':cp.asnumpy(cp.max(abs(coarse-fine),axis=1)/den).tolist(),'fine_vs_direct_max_abs_per_channel_over_fine_peak':cp.asnumpy(cp.max(abs(fine[:,offsets]-direct),axis=1)/den).tolist()};arrays[kind+'_coarse']=cp.asnumpy(coarse);arrays[kind+'_fine']=cp.asnumpy(fine);arrays[kind+'_direct']=cp.asnumpy(direct)
freq=cp.fft.rfftfreq(N,step); band=(freq>1/(590e-9))&(freq<1/(210e-9));rc=cp.abs(cp.fft.rfft(cp.asarray(arrays['reference_coarse'][:,:-1]),axis=1));rf=cp.abs(cp.fft.rfft(cp.asarray(arrays['reference_fine'][:,:-1]),axis=1));sc=cp.abs(cp.fft.rfft(cp.asarray(arrays['sample_coarse'][:,:-1]),axis=1));sf=cp.abs(cp.fft.rfft(cp.asarray(arrays['sample_fine'][:,:-1]),axis=1)); valid=band[None,:]&(rf>cp.max(rf,axis=1)[:,None]*1e-4); ratioerr=cp.where(valid,abs(sc/cp.maximum(rc,1e-300)-sf/cp.maximum(rf,1e-300)),0);reports['recovered']={'sample_spectrum_max_abs_over_fine_peak_per_channel':cp.asnumpy(cp.max(abs(sc-sf),axis=1)/cp.max(sf,axis=1)).tolist(),'reference_spectrum_max_abs_over_fine_peak_per_channel':cp.asnumpy(cp.max(abs(rc-rf),axis=1)/cp.max(rf,axis=1)).tolist(),'ratio_max_abs_per_channel_reference_gt_1e-4_peak':cp.asnumpy(cp.max(ratioerr,axis=1)).tolist()}; OUT.mkdir();np.savez_compressed(OUT/'data.npz',opd_m=cp.asnumpy(op),check_indices=cp.asnumpy(selected),**arrays);report={'scope':'Synthetic optical cross-spectrum validates independent frequency oversampling and direct quadrature mechanics only; not full-field or real spectrum validation.','opd_step_m':step,'samples':int(len(op)),'frequency_step_coarse_m_inv':dc,'frequency_step_fine_m_inv':df,'checks':reports,'seconds':time.time()-t};(OUT/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
