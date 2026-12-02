"""Five-fiber monochromatic ILS and pair control from one actual mode Gram."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.fft import rfft,rfftfreq,next_fast_len
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1'
p=argparse.ArgumentParser();p.add_argument('--pilot',required=True);p.add_argument('--run',required=True);a=p.parse_args();src=R/a.pilot;rep=json.loads((src/'report.json').read_text(encoding='utf8'));wl=rep['wavelength_nm'];out=R/a.run
if out.exists():raise FileExistsError(out)
slow=np.array(rep['slow_opd_m']);opd=np.arange(-100000,100001)*80e-9;C=PA=PB=None
for pol in (0,1):
 with np.load(src/f'pol{pol}.npz') as z:
  v=np.exp(1j*np.arange(13)*float(z['phi'])); c=np.einsum('i,srij,j->sr',v,z['gram_cross_slow'],v.conj());pa=np.einsum('i,rij,j->r',v,z['gram_a'],v.conj()).real;pb=np.einsum('i,srij,j->sr',v,z['gram_b'],v.conj()).real
 C=.5*c if C is None else C+.5*c;PA=.5*pa if PA is None else PA+.5*pa;PB=.5*pb if PB is None else PB+.5*pb
C=CubicSpline(slow,C,axis=0)(opd);PB=CubicSpline(slow,PB,axis=0)(opd);fringe=2*np.real(C*np.exp(-2j*np.pi*opd[:,None]/(wl*1e-9)));I=PA+PB+fringe
L=next_fast_len(8*len(opd));freq=rfftfreq(L,80e-9);Y=np.abs(rfft(fringe,n=L,axis=0));axis=1e9/freq[1:];Y=Y[1:];order=np.argsort(axis);axis=axis[order];Y=Y[order];rows=[]
for k in range(5):
 ids=np.flatnonzero(abs(axis-wl)<.08);i=ids[np.argmax(Y[ids,k])];half=Y[i,k]/2;l=i;r=i
 while l>0 and Y[l,k]>half:l-=1
 while r+1<len(axis) and Y[r,k]>half:r+=1
 def cut(i,j):return float(axis[i]+(half-Y[i,k])*(axis[j]-axis[i])/(Y[j,k]-Y[i,k]))
 fwhm=cut(r-1,r)-cut(l,l+1);rows.append({'channel':k,'center_nm':float(axis[i]),'fwhm_nm':fwhm,'criterion_less_than_0p06':bool(fwhm<.06)})
pair=np.array([wl-.03,wl+.03]);pairfringe=2*np.real(C*np.exp(-2j*np.pi*opd[:,None]/(pair[0]*1e-9))[:,None]*.5+C*np.exp(-2j*np.pi*opd[:,None]/(pair[1]*1e-9))[:,None]*.5);pairY=np.abs(rfft(pairfringe,n=L,axis=0))[1:][order];pairs=[]
for k in range(5):
 ids1=np.flatnonzero(abs(axis-pair[0])<.015);ids2=np.flatnonzero(abs(axis-pair[1])<.015);i=ids1[np.argmax(pairY[ids1,k])];j=ids2[np.argmax(pairY[ids2,k])];lo,hi=sorted((i,j));pairs.append({'channel':k,'peak_nm':[float(axis[i]),float(axis[j])],'valley_over_smaller_peak':float(np.min(pairY[lo:hi+1,k])/min(pairY[i,k],pairY[j,k]))})
out.mkdir(parents=True,exist_ok=False);sel=abs(axis-wl)<.2
with (out/'data.npz').open('xb') as f:np.savez_compressed(f,opd_m=opd,interferogram=I,fringe=fringe,wavelength_nm=axis[sel],spectrum=Y[sel],pair_spectrum=pairY[sel],arm_a=PA,arm_b_slow=PB[::50000],cross_slow=C[::50000])
r={'scope':'One GH5 source mode and two polarizations; 13-path sample with fixed nominal engineering optics. Pair lines reuse same saved slow transfer and source field, not two independently calculated upstream fields. No ghost, detector noise, full source or fullband qualification. 8x padding only interpolates the transform, not improved resolution.','wavelength_nm':wl,'pilot':a.pilot,'opd_step_nm':80,'max_abs_opd_mm':8,'rows':rows,'two_line':pairs}
(out/'report.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
