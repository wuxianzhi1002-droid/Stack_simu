"""Two equal lines separated by 0.06 nm using 400nm saved FTS slow envelope.
Controlled lines, frozen transfer at 400nm; not two independently computed upstream fields.
"""
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.fft import rfft,rfftfreq,next_fast_len
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'folded_two_line_400_01';O.mkdir(parents=True,exist_ok=False)
with np.load(R/'fiber_400_folded_02/fiber_data.npz') as z:
 opd=z['opd_m'];slow=z['slow_opd_m'];C=.5*(z['cross_slow_pol0']+z['cross_slow_pol1']);PA=.5*(z['arm_a_W_pol0']+z['arm_a_W_pol1']);PB=.5*(z['arm_b_slow_W_pol0']+z['arm_b_slow_W_pol1'])
C=CubicSpline(slow,C,axis=0)(opd);pb=CubicSpline(slow,PB,axis=0)(opd);wl=np.array([399.97,400.03])*1e-9;carrier=np.exp(-2j*np.pi*opd[:,None]/wl[None,:]).mean(axis=1);fringe=2*np.real(C*carrier[:,None]);I=PA[None,:]+pb+fringe
L=next_fast_len(8*len(opd));freq=rfftfreq(L,80e-9);v=abs(rfft(fringe,n=L,axis=0));wave=1e9/freq[1:];v=v[1:];rows=[]
for channel in range(5):
 a=np.flatnonzero((wave>399.95)&(wave<399.99));b=np.flatnonzero((wave>400.01)&(wave<400.05));i=a[np.argmax(v[a,channel])];j=b[np.argmax(v[b,channel])];lo,hi=sorted((i,j));valley=float(np.min(v[lo:hi+1,channel]));peak=float(min(v[i,channel],v[j,channel]));rows.append({'channel':channel,'peak_nm':[float(wave[i]),float(wave[j])],'valley_over_smaller_peak':valley/peak})
np.savez_compressed(O/'data.npz',opd_m=opd,raw_interferogram=I,fringe=fringe,wavelength_nm=wave[(wave>399.8)&(wave<400.2)],spectrum=v[(wave>399.8)&(wave<400.2)])
r={'scope':'Two prescribed equal 399.97/400.03nm lines, both use saved 400nm full-system slow envelope, source spectrum and field not recomputed at either wavelength. Numerical independent line test only.','rows':rows}
(O/'report.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
