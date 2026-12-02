"""Explicit small dependency migration and unchanged-science deployment bundle."""
import ast,hashlib,io,json,shutil,subprocess,sys,tarfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];A=ROOT/'work/02_analysis_code'
V2=A/'commercial_optical_train_fullband_20261020_v2'
OUT=ROOT/'work/04_results_and_datasets'/HERE.name
OLD=ROOT/'work/04_results_and_datasets'/V2.name
REMOTE='/data/run01/scvk030/'+HERE.name
SSH=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2']
FROZEN=['multi_roi_gpu_20261010/source_bridge.py','multi_roi_stage3_stable_sampling_20261012/stable_backend.py',
 'open_optics_tilt_relay_20261002/spatial.py','optical_spectrum_web_multi_roi_20261009/continuous_receiver.py',
 'open_optics_validation_20261002/interfaces.py','optical_spectrum_web_multi_roi_20261009/simulator.py',
 'multi_roi_known_film_fullband_20261009/run.py']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,allow_nan=False)
def body(path):
    tree=ast.parse(path.read_text(encoding='utf-8'))
    tree.body=[n for n in tree.body if not (isinstance(n,ast.Expr) and isinstance(n.value,ast.Constant) and isinstance(n.value.value,str)) and not (isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SNAPSHOT' for t in n.targets))]
    return ast.dump(tree,include_attributes=False)

def main():
    OUT.mkdir(parents=True,exist_ok=True);payload=OUT/'payload';payload.mkdir(exist_ok=False)
    frozen=payload/'frozen_snapshot/work/02_analysis_code';frozen.mkdir(parents=True)
    cmd='cd /data/run01/scxl838/system_realism_stage01_20261017_v2/frozen_snapshot/work/02_analysis_code && tar -czf - '+' '.join(FROZEN)
    proc=subprocess.run(SSH+['Paratera-scxl838',cmd],capture_output=True,timeout=45)
    (OUT/'frozen_dependency_sources.tar.gz').write_bytes(proc.stdout);(OUT/'dependency_recovery.stderr').write_bytes(proc.stderr)
    if proc.returncode:raise RuntimeError('Read-only dependency recovery failed')
    with tarfile.open(fileobj=io.BytesIO(proc.stdout),mode='r:gz') as tar:
        for member in tar:
            if member.name not in FROZEN or not member.isfile():raise ValueError('Unexpected dependency archive member')
            target=frozen/member.name;target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb') as f:f.write(tar.extractfile(member).read())
    tree=ast.parse((frozen/FROZEN[0]).read_text(encoding='utf-8'))
    pinned=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='FROZEN' for t in n.targets))
    for rel,h in pinned.items():
        if sha(frozen/rel)!=h:raise ValueError('Original pinned equation mismatch')
    if body(V2/'gpu_runtime.py')!=body(HERE/'gpu_runtime.py'):raise ValueError('Runtime science changed beyond snapshot location')
    # Unchanged copies are saved locally before upload. No edits to v2.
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
    manifest={rel:{'local':str(p),'sha256':sha(p)} for rel,p in mapping.items()}
    save(OUT/'deployment.json',{'remote':REMOTE,'alias':'Paratera-scvk030','partition':'gpu','files':manifest,
      'runtime_location_only_AST_equal':True,'unchanged_v2_science':{n:sha(HERE/n) for n in ('config.json','initial_plan.json','model.py','gpu_smoke.py','gpu_batch.py','gpu_finalize.py')},
      'old_read_only_recovery_command':cmd,'old_archive_sha256':sha(OUT/'frozen_dependency_sources.tar.gz')})
    code=''.join(v['sha256']+'  '+k+'\n' for k,v in manifest.items() if not k.startswith('data/'))
    data=''.join(v['sha256']+'  '+k+'\n' for k,v in manifest.items() if k.startswith('data/'))
    (OUT/'code.sha256').write_text(code,encoding='utf-8',newline='\n');(OUT/'smoke_data.sha256').write_text(data,encoding='utf-8',newline='\n')
    with tarfile.open(OUT/'deployment.tar.gz','x:gz') as tar:
        for rel,p in mapping.items():tar.add(p,arcname=rel,recursive=False)
        for name in ('code.sha256','smoke_data.sha256'):tar.add(OUT/name,arcname=name,recursive=False)
    print(json.dumps({'files':len(manifest),'runtime_AST_location_only':True,'bundle_bytes':(OUT/'deployment.tar.gz').stat().st_size}),flush=True)
if __name__=='__main__':main()
