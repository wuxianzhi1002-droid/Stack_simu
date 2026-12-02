"""Compare 2D ZoomFFT to selected frequencies from physical centered zero-padded FFT."""
import json,time,hashlib
from pathlib import Path
import numpy as np
from scipy.signal import ZoomFFT
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'zoom_fft_verify_01';O.mkdir(parents=True,exist_ok=False)
with np.load(R/'rf_control_01/rf_return_central_400nm.npz') as z:field=z['field'][0,0].copy();x=z['x_m'].copy()
n=field.shape[0];dx=x[1]-x[0];pad=16;N=n*pad;L=N*dx;dk=1/L;wl=400e-9
# Frequency bounds in k_t/k0, matching main and ghost-tail preselection.
bands={'main':(-.025,.025,-.025,.025),'ghost_tail':(.019,.050,-.0145,.0145)}
def axes(bounds):
 xlo,xhi,ylo,yhi=bounds
 def indices(lo,hi):return np.arange(int(np.ceil(lo/wl/dk)),int(np.floor(hi/wl/dk))+1)
 return indices(xlo,xhi),indices(ylo,yhi)
def zoom(img,ix,iy):
 xx=ZoomFFT(n,[ix[0]*dk,(ix[-1]+1)*dk],m=len(ix),fs=1/dx);yy=ZoomFFT(n,[iy[0]*dk,(iy[-1]+1)*dk],m=len(iy),fs=1/dx)
 z=yy(xx(img,axis=1),axis=0)/(N*N)
 z*=np.exp(2j*np.pi*iy[:,None]*dk*(n//2)*dx)*np.exp(2j*np.pi*ix[None,:]*dk*(n//2)*dx)
 return z
start=time.perf_counter();arr=np.zeros((N,N),np.complex128);offset=(N-n)//2;arr[offset:offset+n,offset:offset+n]=field;full=np.fft.fft2(arr)/(N*N);del arr;elapsed=time.perf_counter()-start
report={'scope':'400nm RF central mode, one input tangential component; compare precisely same padding-16 FFT frequencies and physical-origin phase. Not new physical-field validation.','dx_m':dx,'fft_size':N,'full_fft_seconds':elapsed,'bands':{}}
for name,bounds in bands.items():
 ix,iy=axes(bounds);start=time.perf_counter();z=zoom(field,ix,iy);seconds=time.perf_counter()-start
 ref=full[np.ix_(iy%N,ix%N)];ref*=np.exp(2j*np.pi*iy[:,None]*dk*L/2)*np.exp(2j*np.pi*ix[None,:]*dk*L/2)
 diff=z-ref;report['bands'][name]={'shape':list(z.shape),'zoom_seconds':seconds,'relative_l2':float(np.linalg.norm(diff)/np.linalg.norm(ref)),'max_absolute':float(np.max(abs(diff))),'max_relative_to_peak':float(np.max(abs(diff))/np.max(abs(ref))),'frequency_spacing_cycles_per_m':dk}
 np.savez_compressed(O/f'{name}.npz',zoom=z,full=ref,frequency_x=ix*dk,frequency_y=iy*dk)
(O/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))
