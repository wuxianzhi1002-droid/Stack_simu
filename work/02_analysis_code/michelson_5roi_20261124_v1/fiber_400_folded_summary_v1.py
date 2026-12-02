"""Incoherently sum the saved central GH5 two-polarization fibre controls."""
import json
from pathlib import Path
import numpy as np
from scipy.fft import rfft,rfftfreq,next_fast_len
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'fiber_400_folded_summary_01';O.mkdir(parents=True,exist_ok=False)
meta=json.loads((ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data/field_400.000000.json').read_text(encoding='utf8'));w=next(x['weight'] for x in meta['source_tables']['5'] if x['id']=='2_2')*.5
with np.load(R/'fiber_400_folded_02/fiber_data.npz') as z:
 opd=z['opd_m'];raw=w*(z['raw_pol0']+z['raw_pol1']);pa=w*(z['arm_a_W_pol0']+z['arm_a_W_pol1']);pb=w*(z['arm_b_slow_W_pol0'][4]+z['arm_b_slow_W_pol1'][4]);cross=w*(z['cross_slow_pol0'][4]+z['cross_slow_pol1'][4]);
L=next_fast_len(8*len(opd));frequency=rfftfreq(L,80e-9);spec=abs(rfft(raw,n=L,axis=0));near=(frequency>1/400e-9-300)&(frequency<1/400e-9+300);f=frequency[near];V=spec[near];lines=[]
for j in range(5):
 v=V[:,j];m=np.argmax(v);h=v[m]/2;lo=m;hi=m
 while lo>0 and v[lo]>=h:lo-=1
 while hi<len(v)-1 and v[hi]>=h:hi+=1
 a=np.interp(h,[v[lo],v[lo+1]],[f[lo],f[lo+1]]);b=np.interp(h,[v[hi],v[hi-1]],[f[hi],f[hi-1]]);lines.append({'fwhm_nm':float((1/a-1/b)*1e9),'center_nm':float(1e9/f[m])})
np.savez_compressed(O/'central_pair.npz',opd_m=opd,interferogram=raw,arm_a=pa,arm_b_at_zpd=pb,cross_at_zpd=cross,frequency_m_inverse=f,fft_magnitude=V)
r={'scope':'400nm GH5 central point only; polarizations weighted incoherently. Five core integrals in fixed-fold working engineering model with nominal source; not whole source or system qualification.','mode_weight_including_each_polarization':w,'arm_a_W_nominal':pa.tolist(),'arm_b_zpd_W_nominal':pb.tolist(),'dc_zpd_W_nominal':(pa+pb).tolist(),'cross_zpd_real':cross.real.tolist(),'cross_zpd_imag':cross.imag.tolist(),'visibility_zpd':(2*abs(cross)/(pa+pb)).tolist(),'lines':lines}
(O/'summary.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
