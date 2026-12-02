"""Read-only ETA from exact mode-key catalog and current-run measured timing.

Only metadata/quadrature construction is evaluated, never an optical model.
No submissions, restarts, cancellation, configuration changes or GPU calls.
"""
import datetime as dt
import json
import cloud_ops as ops

def main():
    run=json.loads((ops.OUT/'cloud_run_001.receipt.json').read_text())['run_id']
    request=f'''set -eu
cd {ops.REMOTE}
environment/bin/python - <<'PY'
from pathlib import Path
from collections import Counter,defaultdict
import importlib.util,json,sys,time
root=Path('{ops.REMOTE}')/'payload';out=root/'output';run='{run}'
spec=importlib.util.spec_from_file_location('catalog_only',root/'modes/code/mode_run.py')
mode=importlib.util.module_from_spec(spec);spec.loader.exec_module(mode)
sys.path.insert(0,str(mode.PILOT))
from mode_tables import source_points,ideal_direction
config=json.loads((root/'modes/code/config.json').read_text());base=json.loads((mode.PILOT/'config.json').read_text())
keys={{}};references=Counter()
for order in config['orders']:
 for design in config['designs']:
  for wave in config['wavelengths_nm']:
   for case in config['cases']:
    for point in mode.points(config,order,source_points):
     direction=ideal_direction(point['source_xy_m'],design['focal_length_mm'],config['relay_magnification'],config['chief_direction_deg_xy'])
     for pol in (0,1):
      key=mode.cache_key(mode.mode_input(config,base,case,design,wave,point['source_xy_m'],pol,direction))
      keys[key]=wave;references[order]+=1
complete=set();times=defaultdict(list)
for path in (out/'mode_cache').glob('*/result.json'):
 try:meta=json.loads(path.read_text())
 except json.JSONDecodeError:continue
 complete.add(meta['key'])
 if meta['job_id']==run:
  inputs=json.loads((path.parent/'inputs.json').read_text());times[inputs['wavelength_nm']].append(meta['elapsed_seconds'])
progress=json.loads((out/'progress.json').read_text());assert progress['job_id']==run
elapsed=time.time()-(out/('started_'+run+'.json')).stat().st_mtime
per_mode=elapsed/progress['new_modes_this_job']
remaining=[key for key in keys if key not in complete]
exitfile=root.parent/('run_'+run+'.exit')
result=dict(run_id=run,exitcode=int(exitfile.read_text().strip()) if exitfile.exists() else None,
 progress=progress,total_unique_mode_keys=len(keys),existing_matching_cache=len(set(keys)&complete),
 remaining_unique_modes=len(remaining),remaining_by_wavelength=dict(Counter(keys[k] for k in remaining)),
 registered_mode_references_by_order=dict(references),
 measured_new_modes=sum(map(len,times.values())),mode_loop_elapsed_seconds=elapsed,
 observed_effective_seconds_per_new_mode=per_mode,
 observed_mean_evaluation_seconds_by_wave={{w:sum(t)/len(t) for w,t in times.items()}},
 remaining_stage2_GPU_hours=len(remaining)*per_mode/3600,
 current_chunk_remaining_seconds=max(0,config['time_budget_seconds']-elapsed),
 assumptions='Same measured throughput; no queue/other-task/network/failure time; unmeasured q9 extrapolated',
 metadata_only=True,configuration_changed=False)
print(json.dumps(result))
PY
'''
    value=json.loads(ops.query('readonly_eta',request,timeout=55))
    value['client_utc']=dt.datetime.now(dt.timezone.utc).isoformat()
    value['rough_hours_range_25_percent']=[value['remaining_stage2_GPU_hours']*.75,value['remaining_stage2_GPU_hours']*1.25]
    path=ops.OUT/('eta_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'.json')
    ops.save(path,value)
    print(json.dumps(value,indent=2),flush=True)

if __name__=='__main__':main()
