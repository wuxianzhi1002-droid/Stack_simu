"""Frozen input inventory and ideal scalar FTS sampling controls; not system model."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from scipy.fft import rfft, rfftfreq, next_fast_len
ROOT=Path(__file__).resolve().parents[3]
DATA=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data'
OUT=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1/baseline_01'
OUT.mkdir(parents=True,exist_ok=False)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
rows=[]
for m in sorted(DATA.glob('field_*.json')):
 d=json.loads(m.read_text(encoding='utf-8')); p=DATA/d['file']
 rows.append({'wavelength_nm':d['wavelength_nm'],'file':str(p.relative_to(ROOT)).replace('\\','/'),'expected_sha256':d['sha256'],'sha256':sha(p),'gh5_modes':len(d['source_tables']['5']),'gh5_weight_sum':sum(x['weight'] for x in d['source_tables']['5'])})
assert len(rows)==93 and all(x['sha256']==x['expected_sha256'] and x['gh5_modes']==25 and abs(x['gh5_weight_sum']-1)<1e-12 for x in rows)
m=200000; dx=80e-9; x=np.arange(-m//2,m//2+1)*dx; N=len(x)
assert N==200001 and np.isclose(x[-1],.008)
# Exact discrete, symmetric sampled cosine response around a carrier. The image-frequency
# term is included; root-finding evaluates the DFT continuously, not padded-bin width.
def response(nu,nu0,window):
 return np.sum(window*np.cos(2*np.pi*nu0*x)*np.cos(2*np.pi*nu*x))
controls=[]
for wl in (200.,400.,600.):
 nu0=1/(wl*1e-9); signal=np.cos(2*np.pi*nu0*x); window=np.ones(N)
 length=next_fast_len(N*4); f=rfftfreq(length,dx); spectrum=np.abs(rfft(signal*window,n=length)); j=np.argmin(abs(f-nu0)); sl=slice(j-10,j+11)
 direct=np.array([abs(response(q,nu0,window)) for q in f[sl]])
 fft_err=float(np.max(abs(spectrum[sl]-direct))/np.max(direct))
 peak=brentq(lambda v: (response(v+1e-3,nu0,window)-response(v-1e-3,nu0,window)),nu0-2,nu0+2,xtol=1e-6)
 h=response(peak,nu0,window)/2
 a=brentq(lambda v:response(v,nu0,window)-h,peak-50,peak,xtol=1e-7)
 b=brentq(lambda v:response(v,nu0,window)-h,peak,peak+50,xtol=1e-7)
 fwhm_nm=(1/a-1/b)*1e9
 controls.append({'wavelength_nm':wl,'fwhm_nm':fwhm_nm,'center_error_pm':(1/peak-wl*1e-9)*1e12,'fft_direct_relative_error':fft_err})
report={'scope':'Ideal scalar monochromatic cosine. No optical field, five-channel instrument or physical hardware qualification.', 'opd_m':[-float(x[-1]),float(x[-1])],'step_m':dx,'samples':N,'nyquist_wavelength_nm':2*dx*1e9,'apodization':'rectangular','controls':controls,'input_count':len(rows),'all_field_hashes_match':True,'fields_finite_checked':['field_400.000000.npz'], 'historical_gates_rerun':False,'optiland_version_reported_by_local_probe':'0.6.2'}
(OUT/'input_inventory.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding='utf-8')
(OUT/'controls.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(report,indent=2))
