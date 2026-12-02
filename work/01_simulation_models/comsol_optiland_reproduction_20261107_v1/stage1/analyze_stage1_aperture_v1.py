from pathlib import Path
import json,csv
import numpy as np
p=Path(__file__).resolve().parent;f=json.loads((p.parent/'frozen_prescription.json').read_text());c=f['camera']['native_geometry'];axis=np.array(c['axis']);center=np.array(c['vertex_design_mm'])+35*np.array(c['ex'])-500*axis;lines=(p/'stage1_aperture_reopen_audit_v1_stdout.log').read_text(errors='replace');assert 'APERTURE_REOPEN_COMPLETE' in lines;rows=[]
for line in lines.splitlines():
 if not line.startswith('APERTURE_RAY,'):continue
 a=np.array(list(map(float,line.split(',')[1:])));q=a[1:4];prev=a[4:7];last=a[7:10];rad=np.linalg.norm((q-center)-np.dot(q-center,axis)*axis)
 if not np.isfinite(last).all():state='released_then_nonfinite_consistent_with_disappear'
 else:
  d=last-prev;d/=np.linalg.norm(d);state='reflected' if d@axis<-.5 else 'forward_missed_surface' if d@axis>.5 else 'other'
 rows.append({'ray_id':int(a[0]),'initial_radius_mm':float(rad),'state':state})
counts={k:sum(r['state']==k for r in rows) for k in set(r['state'] for r in rows)};assert len(rows)==37
out={'released':len(rows),'counts':counts,'inner_radius_under_34_reflected':sum(r['initial_radius_mm']<34 and r['state']=='reflected' for r in rows),'outer_radius_over_34_reflected':sum(r['initial_radius_mm']>34 and r['state']=='reflected' for r in rows),'limitations':'No CCD exists in this isolated control. Nonfinite final positions indicate released rays became inactive; attribution to Wall Disappear is consistent with the set boundary but not direct event-log classification. Forward rays miss the square support face; their later interaction with a full system or detector was not tested here.','rays':rows};(p/'stage1_aperture_diagnostic_v1.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='rays'},indent=2))
