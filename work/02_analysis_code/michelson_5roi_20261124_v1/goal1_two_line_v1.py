"""0.06nm separated equal lines sharing frozen measured slow transfer; control only."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.fft import rfft,rfftfreq,next_fast_len
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';p=argparse.ArgumentParser();p.add_argument('--line-run',required=True);p.add_argument('--run',required=True);a=p.parse_args();src=R/a.line_run;O=R/a.run
if O.exists():raise FileExistsError(O)
r=json.loads((src/'report.json').read_text());wl=r['wavelength_nm'];q=np.array(r['angle_q']);qz=np.sqrt(1-np.dot(q,q));k=2*np.pi/(wl*1e-9)
with np.load(src/'data.npz') as z:slow=z['slow_opd_m'];cs=z['cross_slow'];pa=z['arm_a'];pb=z['arm_b_slow']
opd=np.arange(-100000,100001)*80e-9;phase=lambda s:np.exp(1j*k*(1-qz)*s);C=CubicSpline(slow,cs/phase(slow)[:,None],axis=0)(opd)*phase(opd)[:,None];dc=pa+CubicSpline(slow,pb,axis=0)(opd);lines=np.array([wl-.03,wl+.03]);carrier=.5*np.exp(-2j*np.pi*opd/(lines[0]*1e-9))+.5*np.exp(-2j*np.pi*opd/(lines[1]*1e-9));fringe=2*np.real(C*carrier[:,None]);L=next_fast_len(8*len(opd));freq=rfftfreq(L,80e-9);wave=1e9/freq[1:];Y=abs(rfft(fringe,n=L,axis=0))[1:];ix=np.argsort(wave);wave=wave[ix];Y=Y[ix];rows=[]
for ch in range(5):
 left=np.flatnonzero(abs(wave-lines[0])<.02);right=np.flatnonzero(abs(wave-lines[1])<.02);i=left[np.argmax(Y[left,ch])];j=right[np.argmax(Y[right,ch])];i,j=sorted((i,j));rows.append({'channel':ch,'peaks_nm':[float(wave[i]),float(wave[j])],'valley_over_smaller_peak':float(np.min(Y[i:j+1,ch])/min(Y[i,ch],Y[j,ch]))})
O.mkdir();sel=abs(wave-wl)<.16
with (O/'data.npz').open('xb') as f:np.savez_compressed(f,opd_m=opd,interferogram=(dc+fringe).astype('float32'),wavelength_nm=wave[sel],spectrum=Y[sel])
rep={'scope':'Two equal prescribed monochromatic lines 0.06nm apart; both use the SAME saved center-wavelength slow optical transfer, not separate full physical wavelength propagations. FFT padding only interpolates.','center_nm':wl,'line_run':a.line_run,'lines_nm':lines.tolist(),'rows':rows};(O/'report.json').write_text(json.dumps(rep,indent=2));print(json.dumps(rep,indent=2))
