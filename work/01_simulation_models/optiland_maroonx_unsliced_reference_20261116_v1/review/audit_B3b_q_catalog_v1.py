from pathlib import Path
import numpy as np,json,hashlib
T=Path(__file__).resolve().parents[1];expected=json.loads((T/'review/B3b_q_expected_enumeration_v1.json').read_text(encoding='utf-8'));want={(r['arm'],r['case_id'],b['q']):(r,b) for r in expected['rows'] for b in r['branches']};found={}
for group in ['b3','b3b']:
 for raw in (T/f'executor/{group}/raw').glob('*.npz'):
  js=raw.parent.parent/'results'/raw.with_suffix('.json').name
  if not js.is_file():continue
  m=json.loads(js.read_text(encoding='utf-8'));key=(m['arm'],m['case_id'],int(m['q']))
  if key not in want:continue
  rank=2 if group=='b3b' else 1
  if key in found and found[key][0]>=rank:continue
  found[key]=(rank,raw,js)
rows=[];missing=[]
for key,(case,b) in want.items():
 if key not in found:missing.append(key);continue
 _,raw,js=found[key]
 with np.load(raw) as d:
  valid=d['valid'][:,-1].astype(bool);ctrl=d['is_geometry_control'].astype(bool);w=d['source_weight'];fid=d['fiber_id'];counts=dict(records=int(valid.sum()),controls=int((valid&ctrl).sum()),science=int((valid&~ctrl).sum()));ww=[float(w[valid&(fid==k)].sum()) for k in range(1,6)];ok=counts['records']==b['propagating_records'] and counts['controls']==b['propagating_controls'] and counts['science']==b['propagating_science'] and max(abs(x-y) for x,y in zip(ww,b['geometric_weight_each_fiber']))<1e-12
 rows.append(dict(arm=key[0],case_id=key[1],q=key[2],raw=str(raw.relative_to(T)),summary=str(js.relative_to(T)),sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),counts=counts,weight_each_fiber=ww,expected_propagation_status_and_weights_match=bool(ok)))
out=dict(task_id=expected['task_id'],expected_case_arm_q_count=len(want),actual_unique_case_arm_q_count=len(rows),missing=missing,rows=rows,passed=bool(not missing and len(rows)==173 and all(r['expected_propagation_status_and_weights_match'] for r in rows)),scope='Independently enumerated integer-q completeness and native propagation counts/full-denominator weights. No branch power summation or CCD alias qualification.')
(T/'review/B3b_final_case_q_catalog_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(expected=len(want),found=len(rows),passed=out['passed'],missing=len(missing),bad=[(r['arm'],r['case_id'],r['q']) for r in rows if not r['expected_propagation_status_and_weights_match']]),ensure_ascii=False))
