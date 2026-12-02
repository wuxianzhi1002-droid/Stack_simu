"""Explicit allowlist upload and durable one-job submission receipt."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
REMOTE='/vast/scxl838/multi_roi_gpu_20261010_v01'
TARGET=REMOTE+'/work/02_analysis_code/'+HERE.name
SSH=['ssh','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=15','Paratera-scxl838']
SCP=['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=15']
def call(command):
    p=subprocess.run(command,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=180)
    print(p.stdout,flush=True)
    if p.returncode:raise RuntimeError(p.stderr)
    return p.stdout.strip()
if (HERE/'submission.json').exists():raise RuntimeError('Submission already exists; inspect before re-submitting')
gate=ROOT/'work/02_analysis_code/multi_roi_gpu_20261010/web_device_gate.py'
shutil.copyfile(gate,HERE/'web_device_gate.py')
files=sorted([*HERE.glob('*.py'),*HERE.glob('*.json'),HERE/'remote_batch.sbatch'])
freeze={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
(HERE/'freeze_manifest.json').write_text(json.dumps(freeze,indent=2),encoding='utf-8');files.append(HERE/'freeze_manifest.json')
call(SSH+['mkdir -p '+TARGET])
call(SCP+[*(str(p) for p in files),'Paratera-scxl838:'+TARGET+'/'])
call(SSH+[f"cd {TARGET} && /data/home/scxl838/.conda/envs/tmm5090/bin/python -m compileall -q . && /data/home/scxl838/.conda/envs/tmm5090/bin/python -c \"import json,hashlib,pathlib; f=json.load(open('freeze_manifest.json')); assert all(hashlib.sha256(pathlib.Path(k).read_bytes()).hexdigest()==v for k,v in f.items()); import run_batch,run_noise; from source_bridge import verify_sources; verify_sources(); print('IMPORT_AND_FREEZE_OK')\""])
receipt=TARGET+'/slurm_receipt.txt'
sid=call(SSH+[f'cd {REMOTE} && if test -s {receipt}; then cat {receipt}; else sbatch --parsable {TARGET}/remote_batch.sbatch | tee {receipt}; fi']).split(';')[0]
if not sid.isdigit():raise RuntimeError('Unexpected submission receipt: '+sid)
record=dict(slurm_id=sid,remote_project=REMOTE,remote_code=TARGET,remote_output=REMOTE+'/work/04_results_and_datasets/multi_roi_stage3_expanded_resume_v3',
            local_results=str(ROOT/'work/04_results_and_datasets'/'multi_roi_stage3_expanded_resume_v3'),
            clean_cases=28,clean_inverse_runs=56,noise_factor_levels=40,legacy_variants=7,
            status='submitted_not_numerically_verified',partition_policy='gpu_5090,gpu_4090; one GPU; 6 CPU cores; device gate mandatory')
(HERE/'submission.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps(record,ensure_ascii=False,indent=2),flush=True)
