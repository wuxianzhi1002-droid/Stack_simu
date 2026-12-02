import numpy as np,csv
from pathlib import Path
from scipy.interpolate import CubicSpline
R=Path(__file__).resolve().parents[3];src=R/'work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_diagnostic_v4.py';e={'__file__':str(src),'__name__':'window_direct'};exec(compile(src.read_text(encoding='utf8').split('dnu=1/32.')[0],str(src),'exec'),e);D=e['D'];O=D/'eq_band_dc_corrected_v4';scan=np.load(e['OUT']/'scan_13_2_mirror_path0_path1.npy',mmap_mode='r');opd=np.load(e['OUT']/'opd_mm.npy');n=len(opd);V=np.polynomial.legendre.legvander(np.linspace(-1,1,n),4);coef=np.load(O/'dc_legendre_coeff.npy');F=np.load(O/'fft_complex_full.npy',mmap_mode='r');freq=np.fft.fftshift(np.fft.fftfreq(n,.00008));rows=[]
for w in [200.05,200.5,202.,204.,400.123,599.95]:
 nu=1e6/w;ind=np.argmin(abs(freq-nu));fc=freq[ind];wave=1e6/fc;nv=e['nfun'](np.array([wave]));co,ref=e['coeff'](np.array([wave]));act=CubicSpline(e['X'],e['acts'],axis=0)(nv);fac=co[:,None,:]*np.exp(2j*np.pi*fc*act);C=(CubicSpline(e['X'],e['Cnorm'],axis=0)(nv)*fac)[0];truth=-C.sum(axis=1)/(-C[:,0]/ref[0]);phase=np.exp(2j*np.pi*fc*opd);phaseoff=np.exp(2j*np.pi*nu*opd)
 for j in range(5):
  spectra=np.array([np.dot(np.asarray(scan[k,j])-V@coef[k,j],phase) for k in [0,2]]);off=np.array([np.dot(np.asarray(scan[k,j])-V@coef[k,j],phaseoff) for k in [0,2]]);ratio=-spectra[0]/spectra[1];rat_off=-off[0]/off[1];rows.append(dict(roi=j,requested_nm=w,grid_nm=wave,std_abs=float(abs(spectra[1])),sample_abs=float(abs(spectra[0])),amp_err=float(abs(ratio)-abs(truth[j])),phase_err_rad=float(np.angle(ratio*np.conj(truth[j]))),fft_direct_abs_diff=float(abs(spectra[0]-F[0,j,ind])),offgrid_std_abs=float(abs(off[1])),offgrid_ratio_abs=float(abs(rat_off))))
with (O/'same_window_direct_dft.csv').open('w',newline='',encoding='utf8') as f:
 wr=csv.DictWriter(f,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
print('max FFT-direct difference',max(r['fft_direct_abs_diff'] for r in rows));print('saved independent direct grid/offgrid same-window evaluations')
