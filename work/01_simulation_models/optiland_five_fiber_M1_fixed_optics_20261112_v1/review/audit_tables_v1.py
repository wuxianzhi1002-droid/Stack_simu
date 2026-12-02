from pathlib import Path
import csv,json,numpy as np
R=Path(__file__).resolve().parent;E=R.parent/'executor'
def read(n):
 with (E/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
a=read('results_per_surface_power_v4.csv');keys=[tuple(x[k] for k in ['order','lambda_index','fiber_id','surface_index']) for x in a];assert len(a)==44880 and len(set(keys))==44880;c=read('results_ccd_per_order_fiber_v4.csv');assert len(c)==7480 and len({tuple(x[k] for k in ['order','lambda_index','fiber_id']) for x in c})==7480;local=read('results_local96_same_wavelength_v3.csv');dlam=max(abs(float(x['lambda_nm'])-float(x['coarse_lambda_nm'])) for x in local);assert dlam<1e-12
A=np.zeros((5,6));B=np.zeros(5)
for m in range(44,132):
 for f in range(1,6):
  for s in range(6):
   q=sorted([x for x in a if int(x['order'])==m and int(x['fiber_id'])==f and int(x['surface_index'])==s],key=lambda x:int(x['lambda_index']));A[f-1,s]+=np.trapz([float(x['transmitted_conditional_weight']) for x in q],[float(x['lambda_nm']) for x in q])
  q=sorted([x for x in c if int(x['order'])==m and int(x['fiber_id'])==f],key=lambda x:int(x['lambda_index']));B[f-1]+=np.trapz([float(x['in_active_CCD_weight']) for x in q],[float(x['lambda_nm']) for x in q])
ref=json.loads((R/'native_formal_independent_audit_v1.json').read_text());err=float(np.max(abs(A-np.array(ref['band_integrated_stage_conditional_weights_nm']))));errCCD=float(np.max(abs(B-np.array(ref['band_integrated_physical_CCD_conditional_weights_nm']))));assert err<1e-8 and errCCD<1e-8
res=dict(task_id=ref['task_id'],power_rows=len(a),power_unique_keys=len(set(keys)),CCD_rows=len(c),local_comparison_lambda_difference_max_nm=dlam,stage_integral_max_abs_difference_nm=err,CCD_integral_max_abs_difference_nm=errCCD,old_M01_reported_weight_max=float(max(float(x['M0p1_transmitted_weight']) for x in a)),old_M01_note='Legacy float32 reductions can exceed unity by about1.2e-5; do not interpret as gain or high accuracy physical efficiency. M1 float64 ledger checked independently.',pass_M1_tables=True);(R/'delivered_table_independent_audit_v1.json').write_text(json.dumps(res,indent=2),encoding='utf8');print(json.dumps(res,indent=2))
