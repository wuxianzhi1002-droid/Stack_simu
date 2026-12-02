"""Paired monochromatic sample/independent-PEC reference scan and complex FFT ratio."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.fft import rfft,rfftfreq,next_fast_len
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';p=argparse.ArgumentParser();p.add_argument('--pilot',required=True);p.add_argument('--run',required=True);a=p.parse_args();src=R/a.pilot;O=R/a.run
if O.exists():raise FileExistsError(O)
r=json.loads((src/'report.json').read_text());wl=r['wavelength_nm'];slow=np.array(r['slow_opd_m']);opd=np.arange(-100000,100001)*80e-9;sets=[]
for label in ('sample','reference'):
 PA=PB=C=None
 for pol in (0,1):
  with np.load(src/f'pol{pol}.npz') as z:
   if label=='sample':
    v=np.exp(1j*np.arange(13)*float(z['phi']));pa=np.einsum('i,rij,j->r',v,z['gram_a'],v.conj()).real;pb=np.einsum('i,srij,j->sr',v,z['gram_b'],v.conj()).real;cc=np.einsum('i,srij,j->sr',v,z['gram_cross_slow'],v.conj())
   else:pa=z['reference_arm_a'];pb=z['reference_arm_b'];cc=z['reference_cross_slow']
  PA=.5*pa if PA is None else PA+.5*pa;PB=.5*pb if PB is None else PB+.5*pb;C=.5*cc if C is None else C+.5*cc
 PB=CubicSpline(slow,PB,axis=0)(opd);C=CubicSpline(slow,C,axis=0)(opd);fringe=2*np.real(C*np.exp(-2j*np.pi*opd[:,None]/(wl*1e-9)));sets.append((PA+PB+fringe,fringe))
L=next_fast_len(8*len(opd));freq=rfftfreq(L,80e-9);ss=rfft(sets[0][1],n=L,axis=0);rr=rfft(sets[1][1],n=L,axis=0);idx=int(np.argmin(abs(freq-1/(wl*1e-9))));ratio=ss[idx]/rr[idx];O.mkdir()
with (O/'data.npz').open('xb') as f:np.savez_compressed(f,opd_m=opd,sample_interferogram=sets[0][0],reference_interferogram=sets[1][0],sample_fft=ss[idx],reference_fft=rr[idx],selected_frequency_inverse_m=freq[idx],complex_ratio=ratio)
report={'scope':'One actual source mode, independent PEC ideal reflection reference; same exposure, two polarizations incoherently weighted. Complex FFT ratio at nearest nominal frequency, not a recovered continuum or a measured reflectance; differences in angular distributions may shift the peak. Upstream and hardware unqualified.','wavelength_nm':wl,'pilot':a.pilot,'selected_wavelength_nm':float(1e9/freq[idx]),'complex_ratio_real':ratio.real.tolist(),'complex_ratio_imag':ratio.imag.tolist(),'complex_ratio_abs':abs(ratio).tolist()};(O/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
