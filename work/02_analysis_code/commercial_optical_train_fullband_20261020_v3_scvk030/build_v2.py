"""Offline builder recovery: use the verified 77-file local source freeze.

Original network failure/payload retained. No need for continued old-account
connectivity. Every pinned equation is selected by its exact frozen hash.
"""
import ast,hashlib,json,shutil,tarfile,zipfile
from build import HERE,ROOT,A,V2,OUT,OLD,REMOTE,FROZEN,sha,save,body

if __name__=='__main__':
    payload=OUT/'payload_local_02';payload.mkdir(parents=True,exist_ok=False)
    freeze=OLD/'source_freeze_01';manifest=json.loads((freeze/'manifest.json').read_text(encoding='utf-8'))
    archive=freeze/'source_snapshot.zip'
    if sha(archive)!=manifest['zip_sha256']:raise ValueError('Local source archive changed')
    frozen=payload/'frozen_snapshot/work/02_analysis_code';frozen.mkdir(parents=True)
    recovered={}
    with zipfile.ZipFile(archive) as z:
        bridge=z.read('work/02_analysis_code/multi_roi_gpu_20261010/source_bridge.py')
        tree=ast.parse(bridge.decode('utf-8'))
        pins=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='FROZEN' for t in n.targets))
        for rel in FROZEN:
            candidates=[n for n in z.namelist() if n.endswith('/'+rel)]
            matches=[n for n in candidates if rel not in pins or hashlib.sha256(z.read(n)).hexdigest()==pins[rel]]
            if len(matches)!=1:raise ValueError('Missing/ambiguous frozen dependency: '+rel)
            member=matches[0];b=z.read(member)
            if hashlib.sha256(b).hexdigest()!=manifest['files'][member]['sha256']:raise ValueError('Archived dependency hash mismatch')
            target=frozen/rel;target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb') as stream:stream.write(b)
            recovered[rel]={'zip_member':member,'sha256':sha(target)}
    if body(V2/'gpu_runtime.py')!=body(HERE/'gpu_runtime.py'):raise ValueError('Runtime AST differs beyond snapshot location')
    for name in ('config.json','initial_plan.json','model.py','gpu_smoke.py','gpu_batch.py','gpu_finalize.py'):
        if (HERE/name).exists():raise FileExistsError(name)
        shutil.copy2(V2/name,HERE/name)
    mapping={'code/'+p.name:p for p in HERE.iterdir() if p.is_file() and p.suffix in ('.py','.json','.sbatch','.sh','.txt')}
    mapping.update({'code/receiver_port.py':A/'system_realism_stage2_ports_20261019_v1/receiver_port.py',
      'code/power_contract.py':A/'system_realism_stage2_ports_20261019_v1/power_contract.py',
      'code/device_probe.py':A/'system_realism_stage2_gpu_pilot_20261019_v2/device_probe.py'})
    for rel in FROZEN:mapping['frozen_snapshot/work/02_analysis_code/'+rel]=frozen/rel
    for name in ('field_400.000000.npz','field_400.000000.json'):mapping['data/smoke/'+name]=OLD/'packed_smoke_01'/name
    for name in ('instrument.npz','instrument.json'):mapping['data/smoke/'+name]=OLD/'instrument_01'/name
    mapping['data/smoke/CPU_reference.npz']=OLD/'cpu_smoke_01/reference.npz';mapping['data/smoke/CPU_reference.json']=OLD/'cpu_smoke_01/reference.json'
    records={rel:{'local':str(p),'sha256':sha(p)} for rel,p in mapping.items()}
    save(OUT/'deployment.json',{'remote':REMOTE,'alias':'Paratera-scvk030','partition':'gpu','files':records,
      'runtime_location_only_AST_equal':True,'recovered_from_local_source_freeze':recovered,
      'local_archive_sha256':sha(archive),'old_network_attempt_preserved':True,
      'unchanged_v2_science':{n:sha(HERE/n) for n in ('config.json','initial_plan.json','model.py','gpu_smoke.py','gpu_batch.py','gpu_finalize.py')}})
    for filename,predicate in (('code.sha256',lambda n:not n.startswith('data/')),('smoke_data.sha256',lambda n:n.startswith('data/'))):
        (OUT/filename).write_text(''.join(v['sha256']+'  '+k+'\n' for k,v in records.items() if predicate(k)),encoding='utf-8',newline='\n')
    with tarfile.open(OUT/'deployment.tar.gz','x:gz') as tar:
        for rel,p in mapping.items():tar.add(p,arcname=rel,recursive=False)
        for name in ('code.sha256','smoke_data.sha256'):tar.add(OUT/name,arcname=name,recursive=False)
    print(json.dumps({'files':len(records),'location_only_AST_equal':True,'local_source_recovery':True,'bundle_bytes':(OUT/'deployment.tar.gz').stat().st_size}),flush=True)
