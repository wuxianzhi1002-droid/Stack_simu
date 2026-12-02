"""Compare saved GPU/CPU 13x13 Gram arrays at common OPDs and PEC reference."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';B=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1';G=B/'remote_audit_capture_01/output';O=B/'gram_cpu_gpu_audit_01'
if O.exists():raise FileExistsError(O)
cases=[('mode_200_00_01','pilot_200_mode00_v2_01'),('mode_400_22_01','pilot_400_mode22_01'),('mode_600_22_01','batch_gram_00600p000_2_2'),('mode_600_00_01','batch_gram_00600p000_0_0')];rows=[]
def rel(a,b):return float(np.linalg.norm(a-b)/max(np.linalg.norm(b),1e-300))
for gn,cn in cases:
 for pol in (0,1):
  with np.load(G/gn/f'pol{pol}.npz') as z:g={k:z[k].copy() for k in z.files}
  with np.load(R/cn/f'pol{pol}.npz') as z:c={k:z[k].copy() for k in z.files}
  idx=[int(np.argmin(abs(g['slow_opd_m']-s))) for s in c['slow_opd_m']]
  if np.max(abs(g['slow_opd_m'][idx]-c['slow_opd_m']))>1e-14:raise ValueError('OPD mismatch')
  row={'gpu':gn,'cpu':cn,'polarization':pol,'gram_a_relative_l2':rel(g['gram_a'],c['gram_a']),'gram_b_relative_l2':rel(g['gram_b'][idx],c['gram_b']),'gram_cross_relative_l2':rel(g['gram_cross_slow'][idx],c['gram_cross_slow']),'reference_a_relative_l2':rel(g['reference_arm_a'],c['reference_arm_a']),'reference_b_relative_l2':rel(g['reference_arm_b'][idx],c['reference_arm_b']),'reference_cross_relative_l2':rel(g['reference_cross_slow'][idx],c['reference_cross_slow']),'rank_gpu':int(g['rank']),'rank_cpu':int(c['rank'])}
  rows.append(row)
O.mkdir();keys=['gram_a_relative_l2','gram_b_relative_l2','gram_cross_relative_l2','reference_a_relative_l2','reference_b_relative_l2','reference_cross_relative_l2'];r={'scope':'Saved common-OPD 13x13 per-fiber arrays and ideal PEC reference from four mode controls, both polarizations; overall norms do not establish weak individual path accuracy or fullband validity.','rows':rows,'maxima':{k:max(x[k] for x in rows) for k in keys},'gate_1e-5_pass':all(x[k]<1e-5 for x in rows for k in keys)};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps({'maxima':r['maxima'],'gate_1e-5_pass':r['gate_1e-5_pass']},indent=2))
