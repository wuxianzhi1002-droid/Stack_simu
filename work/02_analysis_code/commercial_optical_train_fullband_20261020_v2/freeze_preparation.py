"""Small-source ZIP snapshot; large inputs referenced, not copied.

This is a code snapshot, not a portable Zemax installation/environment.
"""
import argparse,importlib.metadata,json,platform,sys,zipfile,hashlib
from pathlib import Path
from common import HERE,ROOT,sha,save
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    previous=ROOT/'work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v1/source_freeze_05/source_environment_manifest.json'
    old=json.loads(previous.read_text(encoding='utf-8'));files={Path(v['source']) for v in old['sources'].values()}
    files.update(p for p in HERE.iterdir() if p.is_file())
    analysis=ROOT/'work/02_analysis_code'
    extras={'external_beam_spectrum_bridge_20261020_v1':['local_runtime.py','local_runtime_v2.py'],
      'system_realism_stage2_ports_20261019_v1':['receiver_port.py','power_contract.py'],
      'system_realism_stage2_incident_20261019_v1':['incident_port.py'],
      'system_realism_stage2_gpu_pilot_20261019_v2':['device_probe.py'],
      'multi_roi_gpu_20261010':['source_bridge.py'],
      'multi_roi_stage3_stable_sampling_20261012':['stable_backend.py']}
    for folder,names in extras.items():files.update(analysis/folder/name for name in names)
    instrument=ROOT/'work/04_results_and_datasets'/HERE.name/'instrument_01/instrument.json'
    meta=json.loads(instrument.read_text(encoding='utf-8'))
    files.update(analysis/name for name in meta['frozen_sources']['verified_bytes'])
    files.add(Path(meta['frozen_sources']['original_simulator_snapshot']))
    manifest={}
    with zipfile.ZipFile(a.output/'source_snapshot.zip','x',compression=zipfile.ZIP_DEFLATED) as archive:
        for file in sorted(files):
            if not file.is_file() or file.stat().st_size>10*1024**2:raise ValueError('Unexpected missing/large dependency: '+str(file))
            rel=file.relative_to(ROOT).as_posix();digest=sha(file)
            archive.write(file,arcname=rel);manifest[rel]={'path':str(file),'sha256':digest}
        archive.write(previous,arcname='prior_source_environment_manifest.json')
    with zipfile.ZipFile(a.output/'source_snapshot.zip') as archive:
        for rel,row in manifest.items():
            if hashlib.sha256(archive.read(rel)).hexdigest()!=row['sha256']:raise ValueError('ZIP readback differs')
    versions={}
    for name in ('numpy','scipy','finufft','matplotlib','pythonnet','clr_loader'):
        try:versions[name]=importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:versions[name]='not installed in this runtime'
    save(a.output/'manifest.json',{'python':sys.version,'executable':sys.executable,'platform':platform.platform(),
         'packages':versions,'files':manifest,'zip_sha256':sha(a.output/'source_snapshot.zip'),
         'previous_manifest_path':str(previous),'previous_manifest_sha256':sha(previous),
         'native_inputs':'../native_initial_01/ and ../packed_initial_01/: referenced, not copied',
         'readback_pass':True,'portable_software_installation':False})
    print(json.dumps({'files':len(manifest),'readback_pass':True,'zip_bytes':(a.output/'source_snapshot.zip').stat().st_size}),flush=True)
