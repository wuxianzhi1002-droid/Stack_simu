"""Numerical comparison and independent RF power balance for saved P0 controls."""
import json,hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=R/'p0_audit_01';O.mkdir(parents=True,exist_ok=False)
def load(name):
 with np.load(R/name/'p0_main_400.npz') as z:return z['fields'].copy()
a=load('p0_wave_pad4_01');sparse=load('p0_wave_sparse_pad4_01');b=load('p0_wave_sparse_pad8_01');crop=np.s_[:,:,128:384,128:384];pix=8e-3/512
def power(z):return np.real(np.sum(z[:,0]*z[:,3].conj()-z[:,1]*z[:,2].conj(),axis=(-2,-1)))*.5*pix**2
with np.load(R/'rf_control_01/rf_return_central_400nm.npz') as z:E=z['field'].copy();dx=z['x_m'][1]-z['x_m'][0]
m=json.loads((D/'field_400.000000.json').read_text(encoding='utf8'));n=m['medium_index'];k=2*np.pi/400e-9;freq=2*np.pi*np.fft.fftfreq(512,dx);kx,ky=np.meshgrid(freq,freq);kz=-np.sqrt((n*k)**2-kx*kx-ky*ky);E=np.fft.fft2(E,axes=(-2,-1))/512**2;ez=-(kx*E[:,0]+ky*E[:,1])/kz;hx=(ky*ez-kz*E[:,1])/(376.730313668*k);hy=(kz*E[:,0]-kx*ez)/(376.730313668*k);fin=-.5*np.real(np.sum(E[:,0]*hy.conj()-E[:,1]*hx.conj(),axis=(1,2)))*(512*dx)**2
geo=json.loads((R/'return_geometry_03/geometry.json').read_text(encoding='utf8'));r=next(q for q in geo['rows'] if q['wavelength_nm']==400);expected=fin*np.array(r['relative_main_power_s_p'][::-1]);pa=power(a);pb=power(b);ca=power(a[crop]);cb=power(b[crop])
relative=lambda x,y:[float(np.linalg.norm(x[i]-y[i])/np.linalg.norm(y[i])) for i in range(2)]
report={'scope':'400 nm central mode, two polarizations, nominal main branch only; comparison tests this new propagation, not legacy sampling convergence','input_rf_flux_W':fin.tolist(),'plane_wave_chief_fresnel_estimate_W':expected.tolist(),'p0_pad4_flux_W':pa.tolist(),'p0_pad8_flux_W':pb.tolist(),'p0_pad8_vs_chief_estimate_relative':(pb/expected-1).tolist(),'central_4mm_flux_pad4_W':ca.tolist(),'central_4mm_flux_pad8_W':cb.tolist(),'central_4mm_flux_pad4_vs_pad8_relative':(ca/cb-1).tolist(),'pad4_full_vs_sparse_complex_relative_l2':relative(a,sparse),'pad4_vs_pad8_full_complex_relative_l2':relative(a,b),'pad4_vs_pad8_central_4mm_complex_relative_l2':relative(a[crop],b[crop]),'conclusion':'P0 phase-sensitive propagation not converged; do not use as qualified FTS input. Plane-wave estimate assumes central polarization s/p and is not a strict energy closure.'}
(O/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))
