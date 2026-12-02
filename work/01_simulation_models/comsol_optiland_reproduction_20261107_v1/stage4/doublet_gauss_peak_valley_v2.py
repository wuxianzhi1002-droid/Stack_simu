from pathlib import Path
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='4'
import numpy as np,json,sys
from scipy.signal import find_peaks
P=Path(__file__).resolve().parent;root=P.parents[3];sys.path.insert(0,str(root/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1'));from extract_spectrum_v7 import extract_flat_response,extract_spectrum
wins=json.loads((P/'fine_windows_v1.json').read_text());flat=np.load(P.parent/'stage3/flat_frame_v1.npz')['expected_electrons'];science=np.load(P/'science_ccd_stage4_v1.npz')['expected_electrons'].ravel();results=[]
for name,lo,hi in [('0.04',588.52,588.72),('0.10',589.02,589.28)]:
 w=next(w for w in wins if w['lo_nm']<=lo and w['hi_nm']>=hi);tag=f"comsol_window{w['id']:02d}_step0010_v1";z=np.load(P/(tag+'_transfer.npz'));cal={k:z[k] for k in z.files};step=.001;settings={'pixel_count':2048,'pixel_pitch_mm':.0135,'lambda_min_nm':w['lo_nm'],'delta_lambda_nm':step,'n_lambda_bins':round((w['hi_nm']-w['lo_nm'])/step),'science_exposure_s':.1,'flat_exposure_s':.1,'flat_W_per_nm':1e-12,'minimum_response_e_per_J':0.,'dark_e_per_pixel_s':.02,'read_noise_e_rms':3.};resp=extract_flat_response(flat,cal,settings)
 for g in (64,128,256,512):
  frame=science.copy()
  if g!=64:
   for m in (44,45):
    for n,sgn in ((64,-1),(g,1)):
     z=np.load(P/f'order_{m:03d}_g{n}_lines_v1.npz');np.add.at(frame,z['pixel_id'],sgn*z['expected_electrons'])
  r=extract_spectrum(frame.reshape(2048,2048),cal,resp,settings);x=w['lo_nm']+(np.arange(settings['n_lambda_bins'])+.5)*step;y=r['power_W_per_nm'];mask=(x>=lo)&(x<=hi);xx=x[mask];yy=y[mask]-(1e-12*(1+.25*np.sin(2*np.pi*(xx-200)/160)+.15*(xx-400)/200));peaks,_=find_peaks(yy,prominence=.05*np.max(yy));strong=sorted(peaks[np.argsort(yy[peaks])[::-1]][:2]);valley=float(np.min(yy[strong[0]:strong[1]+1])) if len(strong)==2 else None;mean=float(np.mean(yy[strong])) if len(strong)==2 else None;results.append({'doublet_nm':name,'gauss_nodes':g,'step_nm':step,'peak_count':int(len(peaks)),'peaks_nm':[float(xx[i]) for i in sorted(peaks)],'valley_over_mean_peak':valley/mean if mean else None,'contrast':1-valley/mean if mean else None})
(P/'doublet_gauss_peak_valley_v2.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))
