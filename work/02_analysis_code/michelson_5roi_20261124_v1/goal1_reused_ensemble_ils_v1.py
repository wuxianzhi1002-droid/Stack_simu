"""Monochromatic ILS from previously completed, incoherently summed GH5 Gram."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.fft import rfft,rfftfreq,next_fast_len
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';p=argparse.ArgumentParser();p.add_argument('--aggregate',required=True);p.add_argument('--run',required=True);a=p.parse_args();src=R/a.aggregate;O=R/a.run
if O.exists():raise FileExistsError(O)
report=json.loads((src/'report.json').read_text());wl=report['wavelength_nm']
with np.load(src/'node.npz') as z:
 v=np.exp(1j*np.arange(13)*float(z['phi']));slow=z['slow_opd_m'];pa=np.einsum('i,rij,j->r',v,z['gram_a'],v.conj()).real;pb=np.einsum('i,srij,j->sr',v,z['gram_b'],v.conj()).real;cs=np.einsum('i,srij,j->sr',v,z['gram_cross_slow'],v.conj())
opd=np.arange(-100000,100001)*80e-9;C=CubicSpline(slow,cs,axis=0)(opd);PB=CubicSpline(slow,pb,axis=0)(opd);dc=pa+PB;fringe=2*np.real(C*np.exp(-2j*np.pi*opd[:,None]/(wl*1e-9)));mod=2*abs(C)/dc;L=next_fast_len(8*len(opd));freq=rfftfreq(L,80e-9);wave=1e9/freq[1:];Y=abs(rfft(fringe,n=L,axis=0))[1:];idx=np.argsort(wave);wave=wave[idx];Y=Y[idx];rows=[]
for ch in range(5):
 ids=np.flatnonzero(abs(wave-wl)<.12);i=ids[np.argmax(Y[ids,ch])];half=Y[i,ch]/2;l=i;r=i
 while l>0 and Y[l,ch]>half:l-=1
 while r+1<len(wave) and Y[r,ch]>half:r+=1
 def cut(i,j):return float(wave[i]+(half-Y[i,ch])*(wave[j]-wave[i])/(Y[j,ch]-Y[i,ch]))
 rows.append({'channel':ch,'fwhm_nm':cut(r-1,r)-cut(l,l+1),'center_shift_nm':float(wave[i]-wl),'min_visibility':float(np.min(mod[:,ch])),'zpd_visibility':float(mod[len(opd)//2,ch])})
O.mkdir();sel=abs(wave-wl)<.15
with (O/'data.npz').open('xb') as f:np.savez_compressed(f,opd_m=opd,interferogram=(dc+fringe).astype('float32'),fringe=fringe.astype('float32'),visibility=mod.astype('float32'),wavelength_nm=wave[sel],spectrum=Y[sel])
r={'scope':'Reuse of previously completed 25 GH5 source positions and both polarizations at this one wavelength, 13 sample paths coherently within each mode, mode powers incoherently summed. Frozen unqualified engineering upstream, approximate relay, no ghost. Not a fullband result; no new full-source propagation.','wavelength_nm':wl,'aggregate':a.aggregate,'reference_check_missing_modes':report['reference_check_missing_modes'],'rows':rows};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
