"""Power-normalized reciprocal bare-dielectric splitter/complement control.
Three glass transits per arm, all other surfaces uncoated and lossless.
"""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1/uncoated_bs_control_01';O.mkdir(parents=True,exist_ok=False)
rows=[]
for p in sorted(D.glob('field_*.json')):
 meta=json.loads(p.read_text(encoding='utf8')); w=float(meta['wavelength_nm']);n=float(meta['medium_index']);ci=2**-.5;ct=np.sqrt(1-(1-ci**2)/n**2);result={}
 for pol in ('s','p'):
  q1=ci if pol=='s' else 1/ci;q2=n*ct if pol=='s' else n/ct
  r=(q1-q2)/(q1+q2);t=2*np.sqrt(q1*q2)/(q1+q2);S=np.array([[r,t],[t,-r]]);R=r*r;T=t*t
  # Common propagation/mirror phase factors omitted: same index and three
  # glass traversals in both branches. Phase pi stems from opposite-side reflection.
  arm_a=r*t**6;arm_b=-r*t**6
  result[pol]={'reflectance':R,'transmittance':T,'one_arm_intensity':arm_a**2,'opposite_phase_combined_max':(abs(arm_a)+abs(arm_b))**2,'unitarity_max_abs':float(np.max(abs(S.T@S-np.eye(2))))}
 rows.append({'wavelength_nm':w,'index':n,**result})
report={'scope':'Nominal uncoated lossless glass, 45 degree, matched arms and identical uncoated compensating plate. Three transmissions through material per arm; 6 surface amplitude transmissions and 1 reflection per arm, ignoring multiple-reflection ghost paths and propagation loss. It is not a measured 50/50 coating or full system efficiency.','phase_note':'Relative pi is a simplified reciprocal power-port convention; common optical and mirror phases omitted, no measured coating phase.','rows':rows}
(O/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps([r for r in rows if r['wavelength_nm'] in (200.,400.,600.)],indent=2))
