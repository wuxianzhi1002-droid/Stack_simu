"""Single 400nm GH5 mode: sample and independent ideal-PEC reference."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'sample_reference_400_01';O.mkdir(parents=True,exist_ok=False)
def read(name):
 with np.load(R/name/'mode_data.npz') as z:
  return {'opd':z['opd_m'].copy(),'raw':.5*(z['raw_pol0']+z['raw_pol1']),'A':.5*(z['arm_a_W_pol0']+z['arm_a_W_pol1']),'B':.5*(z['arm_b_slow_W_pol0'][4]+z['arm_b_slow_W_pol1'][4]),'C':.5*(z['cross_slow_pol0'][4]+z['cross_slow_pol1'][4])}
s=read('fast_sample_400_mode22_01');r=read('fast_reference_400_mode22_01');assert np.array_equal(s['opd'],r['opd']);assert np.all(abs(r['C'])>0)
ratio=abs(s['C'])/abs(r['C']);np.savez_compressed(O/'data.npz',opd_m=s['opd'],sample_interferogram=s['raw'],reference_interferogram=r['raw'],sample_cross=s['C'],reference_cross=r['C'],normalized_line_response=ratio)
report={'scope':'400nm GH5 central source mode ONLY, two polarizations summed incoherently, ideal PEC reference replacing sample at RF lower glass side. Both computed with same working fast model; separate reference not actual measurement. Ratio uses magnitudes of phase-calibrated complex cross at ZPD, not full-band reflectance and not absolute SNR.','sample_cross_real':s['C'].real.tolist(),'sample_cross_imag':s['C'].imag.tolist(),'reference_cross_real':r['C'].real.tolist(),'reference_cross_imag':r['C'].imag.tolist(),'ratio':ratio.tolist(),'warnings':['Fast transfer still requires 600nm and independent-mode validation.','No ghost, source ensemble, true coating, detector or bulk absorption.']}
(O/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))
