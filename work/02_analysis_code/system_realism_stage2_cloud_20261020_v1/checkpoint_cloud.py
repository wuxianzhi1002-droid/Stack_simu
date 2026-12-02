"""Read back immutable CLOSED groups while the sole cloud process keeps running."""
from pathlib import Path
import contextlib
import datetime as dt
import importlib.util
import json
import os
import shlex
import shutil
import subprocess
import sys
import cloud_ops as ops

BODY=r'''
from pathlib import Path
import hashlib,io,json,sys,tarfile,time
root=Path(ROOT);payload=root/'payload';out=payload/'output'
paths={'output/configuration.json','output/frozen_pilot_control.json'}
groups=[]
for path in sorted((out/'groups').glob('*.json')):
    try:group=json.loads(path.read_text())
    except json.JSONDecodeError:continue
    if not all((out/'mode_cache'/m['cache_key']/'result.json').is_file() for m in group['modes']):continue
    groups.append(group['group']);paths.add(str(path.relative_to(payload)))
    for mode in group['modes']:
        key=mode['cache_key'];assert len(key)==64 and all(c in '0123456789abcdef' for c in key)
        for name in ['inputs.json','result.json','response.npz']:paths.add('output/mode_cache/'+key+'/'+name)
for name in ['cloud_cpu_gpu_'+RUN+'.json','migration_control_'+RUN+'.json','runtime_'+RUN+'.json','cloud_started_'+RUN+'.json']:
    if (out/name).is_file():paths.add('output/'+name)
for path in out.glob('failure_*.json'):paths.add(str(path.relative_to(payload)))
files={name:hashlib.sha256((payload/name).read_bytes()).hexdigest() for name in sorted(paths)}
manifest=dict(job_id=RUN,scheduler='none',groups=groups,files=files,
    accounting='Direct-cloud immutable checkpoint; not a Slurm job or terminal collection',
    collected_epoch=time.time(),terminal_collection=False,remote=str(payload))
with tarfile.open(fileobj=sys.stdout.buffer,mode='w|gz') as tar:
    for name,digest in files.items():
        path=payload/name;tar.add(path,arcname=name,recursive=False)
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest,'Closed file changed'
    for name in ['cloud_manifest.json','seed_verified.json','environment.freeze.txt','cuda_layout.json']:
        tar.add(root/name,arcname='cloud_metadata/'+name,recursive=False)
    data=json.dumps(manifest,indent=2).encode();entry=tarfile.TarInfo('checkpoint_manifest.json');entry.size=len(data)
    tar.addfile(entry,io.BytesIO(data))
'''

def main():
    receipt=json.loads((ops.OUT/'cloud_run_001.receipt.json').read_text());run=receipt['run_id']
    target=ops.OUT/('checkpoint_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ'));target.mkdir()
    body='ROOT='+repr(ops.REMOTE)+'\nRUN='+repr(run)+'\n'+BODY
    (target/'request.py').write_bytes(body.encode())
    archive=target/'closed_groups.tar.gz'
    command=ops.ssh()+['python3 -c '+shlex.quote(body)]
    with archive.open('xb') as stream:
        result=subprocess.run(command,stdout=stream,stderr=subprocess.PIPE,timeout=180)
    (target/'collect.stderr').write_bytes(result.stderr)
    ops.save(target/'collection.json',dict(run_id=run,scheduler='none',returncode=result.returncode,
        command=command,archive_sha256=ops.sha(archive),terminal_collection=False))
    assert result.returncode==0
    unpack=ops.ROOT/'work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/unpack_longpaths.py'
    ordinary=target/'unpacked'
    with (target/'unpack.stdout').open('wb') as out,(target/'unpack.stderr').open('wb') as err:
        subprocess.run([sys.executable,str(unpack),'--archive',str(archive),'--target',str(ordinary)],stdout=out,stderr=err,check=True)
    snapshot=Path('\\\\?\\'+str(ordinary.resolve())) if os.name=='nt' else ordinary
    # Original formal-source manifest is a LOCAL read-only reference, not a claim
    # that the relocated cloud files have the original absolute-path bytes.
    formal=ops.ROOT/'work/04_results_and_datasets/system_realism_stage2_modes_run_20261019_v1/deployment_manifest.json'
    shutil.copyfile(formal,snapshot/'deployment_manifest.json')
    ops.save(snapshot/'formal_source_reference_origin.json',dict(origin=str(formal),sha256=ops.sha(formal),
             role='local frozen formal-source reference; cloud runtime derivations recorded separately'))
    script=ops.ROOT/'work/02_analysis_code/system_realism_stage2_modes_analysis_20261019_v2/collect_and_analyze.py'
    spec=importlib.util.spec_from_file_location('original_closed_group_reader',script)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    with (target/'audit_analyze.stdout').open('w',encoding='utf-8') as stream,contextlib.redirect_stdout(stream):
        groups,readback=module.audit(snapshot)
        cpu=json.loads((snapshot/'output'/('cloud_cpu_gpu_'+run+'.json')).read_text());assert cpu['passed']
        control=json.loads((snapshot/'output'/('migration_control_'+run+'.json')).read_text());assert control['passed']
        module.analyze(snapshot,groups,readback)
    ops.save(target/'checkpoint_delivery.json',dict(passed=True,run_id=run,closed_groups=len(groups),
        exact_mode_entries=readback['exact_mode_entries'],new_groups_over_seed=len(groups)-106,
        terminal_collection=False,fullband_qualified=False,production_release=False,
        physical_csv=str(ordinary/'physical_results/actual_sample_reference_ratio.csv'),
        original_auditor_sha256=ops.sha(script)))
    print('CLOSED_CLOUD_GROUPS_ACTUALLY_VERIFIED',len(groups),ordinary,flush=True)

if __name__=='__main__':main()
