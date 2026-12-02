"""Build and read back an explicit offline bundle; never launch GPU or connect remotely."""
import ast,json,shutil,tarfile
from pathlib import Path
from collect_nodes import HERE,OUT,OLD,sha,save

if __name__=='__main__':
    assert json.loads((OUT/'nodes_readback.json').read_text())['pass']
    assert json.loads((OUT/'mechanical_port_audit.json').read_text())['pass']
    old=json.loads((OLD/'deployment_02.json').read_text())['files']
    selected={}
    local=OUT/'frozen_dependencies_cloud_01';local.mkdir(exist_ok=False)
    for name,record in old.items():
        if name.startswith('frozen_snapshot/') or name in ('code/receiver_port.py','code/power_contract.py'):
            source=Path(record['local']);assert sha(source)==record['sha256']
            target=local/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
            selected[name]=target
    deployed=('cloud_runtime.py','cloud_smoke.py','cloud_finalize.py','model.py','config.json','initial_plan.json',
              'requirements_runtime.txt','install_cloud.py','device_probe_cloud.py','run_cloud.sh','run_wrapper.sh')
    selected.update({'code/'+name:HERE/name for name in deployed})
    for name,record in old.items():
        if name.startswith('data/smoke/'):
            source=Path(record['local']);assert sha(source)==record['sha256'];selected[name]=source
    snapshot=OUT/'immutable_nodes_1718321_v2'
    allow=json.loads((OUT/'handoff_allowlist.json').read_text())
    for name in allow['paths']:
        if name.startswith('output/node_cache/'):selected[name]=snapshot/name
        elif name.startswith('data/'):selected['data/full/'+name[5:]]=snapshot/name
    selected['frozen_forward_manifest/code.sha256']=snapshot/'code.sha256'
    for receipt,folder in (('wheel_download.json','linux_wheels_cp310_01'),('cuda_wheels.json','cuda120_wheels_01')):
        wheel=json.loads((OUT/receipt).read_text());assert wheel['returncode']==0
        for name,expected in wheel['wheels'].items():
            source=OUT/folder/name;assert sha(source)==expected;selected['wheels/'+name]=source
    records={name:{'local':str(path),'sha256':sha(path),'bytes':path.stat().st_size} for name,path in selected.items()}
    for name,path in selected.items():
        if path.suffix=='.py':ast.parse(path.read_text(encoding='utf-8-sig'))
    for label,prefixes in (('code',('code/','frozen_snapshot/')),('inputs',('data/','output/node_cache/','frozen_forward_manifest/')),('wheels',('wheels/',))):
        target=OUT/(label+'.sha256')
        with target.open('x',encoding='utf-8',newline='\n') as f:
            for name,record in records.items():
                if name.startswith(prefixes):f.write(record['sha256']+'  '+name+'\n')
        selected[label+'.sha256']=target
    archive=OUT/'deployment_cloud_v5_01.tar'
    with tarfile.open(archive,'x') as stream:
        for name,path in selected.items():stream.add(path,arcname=name,recursive=False)
    with tarfile.open(archive) as stream:
        members=stream.getmembers();assert len(members)==len(selected)
        for member in members:
            assert member.isfile() and not member.name.startswith('/') and '..' not in Path(member.name).parts
            assert __import__('hashlib').sha256(stream.extractfile(member).read()).hexdigest()==sha(selected[member.name])
    report={'pass':True,'files':records,'archive':str(archive),'archive_bytes':archive.stat().st_size,
            'archive_sha256':sha(archive),'member_readback_count':len(selected),
            'forward_cache_nodes':189,'raw_field_recalculation':False,'remote_uploaded':False,
            'cloud_GPU_qualification':False,'cloud_full_spectrum_executed':False}
    save(OUT/'deployment_cloud_v5_01.json',report)
    print(json.dumps({k:v for k,v in report.items() if k!='files'}),flush=True)
