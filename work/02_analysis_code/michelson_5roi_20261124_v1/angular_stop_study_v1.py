"""400 nm fixed angular-stop study using saved main branch P0 vector field.
Ghost is an explicitly labelled translated-spectrum proxy, NOT its physical field.
"""
from pathlib import Path
import json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[3]; R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1'; O=R/'angular_stop_study_01';O.mkdir(parents=True,exist_ok=False)
g=json.loads((R/'return_geometry_03/geometry.json').read_text(encoding='utf8')); rows=g['rows'];P=g['p0_frame'];axis=np.array(P['z_global']);ex=np.array(P['x_global']);ey=np.array(P['y_global']);ref=next(x for x in rows if x['wavelength_nm']==400.)
with np.load(R/'p0_wave_sparse_pad16_01/p0_main_400.npz') as z: E=z['fields'];x=z['x_m'];dx=x[1]-x[0]
F=np.fft.fft2(E,axes=(-2,-1));f=np.fft.fftfreq(len(x),dx)*400e-9;fx,fy=np.meshgrid(f,f)
spectral=np.real(F[:,0]*F[:,3].conj()-F[:,1]*F[:,2].conj());den=spectral.sum(axis=(1,2));d=np.array(ref['ghost_direction_global']); shift=np.array([d@ex,d@ey]);
result=[]
for radius in [.006,.008,.010,.012]:
 main=(fx**2+fy**2)<=radius**2; ghost=((fx+shift[0])**2+(fy+shift[1])**2)<=radius**2
 result.append({'NA':radius,'main_flux_fraction':(spectral[:,main].sum(axis=1)/den).tolist(),'translated_main_spectrum_ghost_proxy_fraction':(spectral[:,ghost].sum(axis=1)/den).tolist()})
angles=[]
for row in rows:
 if not 200<=row['wavelength_nm']<=600:continue
 dm=np.array(row['main_direction_global']);dg=np.array(row['ghost_direction_global']);angles.append({'wavelength_nm':row['wavelength_nm'],'main_axis_sines':[float(dm@ex),float(dm@ey)],'ghost_axis_sines':[float(dg@ex),float(dg@ey)]})
report={'scope':'Only 400 nm saved central GH5 main P0; intensity Poynting spectra, single fixed P0 axis. Ghost uses shifted main spectrum as a proxy, no independently propagated ghost field, no full source, no 200/600 actual spectrum, no physical pupil, no spatial imaging. A fixed 0.025 input frequency box and 0.0128 output Nyquist already constrain this field.', 'source_sha256':hashlib.sha256((R/'p0_wave_sparse_pad16_01/p0_main_400.npz').read_bytes()).hexdigest(),'p0_periodicity_warning':'pad8-to-16 central complex L2 0.46%, full 1.6%; preliminary only.', 'ghost_chief_axis_sines':shift.tolist(),'trials':result,'chief_rays':angles,'optical_stop_example':'If placed at a 200 mm EFL Fourier plane, stop radius = 200 mm * NA in the paraxial approximation; no physical relay yet.'}
(O/'study.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps({'ghost_chief_axis_sines':shift.tolist(),'trials':result},indent=2))
