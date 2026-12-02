"""Analytic controls for pixel response/profile and lambda-spatial calibration."""
from pathlib import Path
import json,importlib.util,numpy as np
T=Path(__file__).resolve().parents[1];s=importlib.util.spec_from_file_location('p',T/'review/geometric_reference_profile_v1.py');P=importlib.util.module_from_spec(s);s.loader.exec_module(P);tests={};x=np.linspace(-.02,.02,40001)
for a,b in [(.006,.002),(.004,.004),(.005,0.)]:
 y=P.pixel_pdf(x,a,b);tests[f'pixel_area_{a}_{b}']=abs(np.trapz(y,x)-1)<.0003;tests[f'pixel_symmetry_{a}_{b}']=np.max(np.abs(y-y[::-1])[~np.isclose(np.abs(x),a/2,atol=1e-10,rtol=0)])<1e-8;tests[f'pixel_nonnegative_{a}_{b}']=bool((y>=0).all())
p=P.profile(np.array([0.]),np.array([.4]),np.array([.4,.1]),.000001);tests['single_ray_trapezoid_FWHM']=abs(p['FWHM_nm']-.006)<1e-9;tests['single_ray_area']=abs(p['profile_area']-.4)<1e-7
# An affine 2D calibration has exactly known dual gradient, and rejects spatial shifts.
class Affine:
 def __call__(self,L):return np.column_stack((np.arange(5)*.9+2*L,np.arange(5)*2.-.3*L))
 def derivative(self):
  class D:
   def __call__(self,L):return np.tile([2.,-.3],(5,1))
  return D()
cal={'interpolator':Affine()};chief,r=P.wavelength_gradient(cal,400.,3);tests['known_spectral_gradient']=abs(r@np.array([2.,-.3])-1)<1e-12;tests['spatial_invariance']=abs(r@np.array([.9,2.]))<1e-12
tests={k:bool(v) for k,v in tests.items()};out=dict(passed=all(tests.values()),tests=tests,scope='Profile and calibration numerical controls only. Not source/angle convergence or actual spectrometer PSF.');(T/'review/geometric_reference_profile_controls_v3.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out));assert out['passed']
