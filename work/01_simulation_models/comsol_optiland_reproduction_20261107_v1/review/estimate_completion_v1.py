"""Operational ETA from current task checkpoints and recent actual batch durations."""
from pathlib import Path
from datetime import datetime,timezone
import json,statistics
p=Path(__file__).resolve().parent;s=p.parent/'stage2'
live=json.loads((s/'stage2_live_checkpoint_v1.json').read_text());done=[]
for m in range(44,132):
 q=s/f'order_{m:03d}_checkpoint_'+Path('v2p3.json') if False else s/f"order_{m:03d}_checkpoint_{'v2p3' if m==45 else 'v4p3'}.json"
 if q.exists():done.append((m,q.stat().st_mtime))
recent=done[-20:];effective=[b[1]-a[1] for a,b in zip(recent,recent[1:]) if b[0]==a[0]+1]
runs=[]
for m,_ in recent:
 q=s/f'order_{m:03d}_v4_attempt01_run.json'
 if q.exists():
  r=json.loads(q.read_text())
  if r['exit_code']==0 and len(r['selected_cases'])==18:runs.append(r['elapsed_s'])
remaining=88-len(done)
r={'observed_local':datetime.now().astimezone().isoformat(),'completed_orders':len(done),'current_order':live.get('current_order'),'remaining_orders_including_current':remaining,'recent_native_run_seconds_median':statistics.median(runs),'recent_effective_seconds_per_order_median':statistics.median(effective),'recent_effective_seconds_per_order_range':[min(effective),max(effective)],'rough_native_remaining_minutes_without_credit_for_current_progress':remaining*statistics.median(effective)/60,'scope':'Operational extrapolation, not a completion guarantee; later CCD implementation, convergence, independent audits and corrections are additional.'}
out=p/'completion_estimate_20261108_v1.json'
if out.exists():raise FileExistsError(out)
out.write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
