"""Freeze exact existing optics/inputs locally before an explicit cloud deploy."""
import json,shutil,tarfile
from settings import *
if __name__=='__main__':
    OUT.mkdir(exist_ok=False);bundle=OUT/'bundle';bundle.mkdir();code=bundle/'code';code.mkdir()
    old=PRIOR/'bundle'
    for name in ('model.py','cloud_runtime.py','receiver_port.py','power_contract.py'):
        shutil.copy2(old/'code'/name,code/name)
    for p in (old/'frozen_snapshot').rglob('*.py'):
        target=bundle/p.relative_to(old);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
    inv=bundle/'inverse_code';inv.mkdir()
    for name in ('inverse_backend_v2.py','qualification_v2.py','run_inverse_v2.py','source_bridge.py'):shutil.copy2(old/'code'/name,inv/name)
    shutil.copy2(HERE/'run_inverse_v2.py',inv/'run_inverse_v2.py')
    for p in (old/'frozen').glob('*.py'):
        target=bundle/'inverse_frozen'/p.name;target.parent.mkdir(exist_ok=True);shutil.copy2(p,target)
    input_rows=[]
    for p in sorted((PRIOR/'data').glob('field_*.json')):
        md=json.loads(p.read_text(encoding='utf-8'));assert sha(PRIOR/'data'/md['file'])==md['sha256']
        input_rows.append({'wavelength_nm':md['wavelength_nm'],'file':md['file'],'metadata':p.name,'sha256':md['sha256'],'metadata_sha256':sha(p)})
    assert len(input_rows)==93
    save(HERE/'inputs.json',{'native_model_sha256':'1f5f50d90fe26dcc90253b4a5b7c08908718891e5a14ca872a1e2d572c08eebc',
          'records':input_rows,'base_data_root':BASE_REMOTE+'/data','base_config_sha256':sha(PRIOR/'bundle/code/config.json'),
          'baseline_fullband_sha256':'e1d0efb72eb333c9a9605559caddd56ae3fa29435b5721c35bd95d603f7a6646',
          'reference_calibration_sha256':sha(PRIOR/'collection_20261021_111120/data/reference_calibration.npz'),
          'instrument_sha256':sha(PRIOR/'data/instrument.npz')})
    runtime_files=('settings.py','engine.py','model.py','geometry.py','remote_run.py','remote_control.py','launch_job.sh','inverse_entry.py','inputs.json')
    for name in runtime_files:shutil.copy2(HERE/name,code/name)
    records={str(p.relative_to(bundle)).replace('\\','/'):sha(p) for p in bundle.rglob('*') if p.is_file()}
    (bundle/'code.sha256').write_text(''.join(h+'  '+n+'\n' for n,h in sorted(records.items())),encoding='utf-8',newline='\n')
    archive=OUT/'deployment_01.tar'
    with tarfile.open(archive,'x') as t:
        for p in bundle.rglob('*'):
            if p.is_file():t.add(p,arcname=str(p.relative_to(bundle)),recursive=False)
    save(OUT/'deployment.json',{'time':now(),'files':records,'archive_sha256':sha(archive),'remote':REMOTE,
                              'optics_sources':'Exact previous frozen model/receiver/TMM/ILS; no CPU fallback',
                              'large_native_inputs_referenced_by_verified_hash_not_duplicated':True})
    print('Prepared',len(records),'files /',len(input_rows),'native input pairs')
