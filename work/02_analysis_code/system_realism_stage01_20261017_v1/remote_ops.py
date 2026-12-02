"""Bounded read-only preflight and exact source retrieval for stage 0-1."""
from pathlib import Path
import argparse
import datetime
import json
import subprocess

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OUT=ROOT/'work/04_results_and_datasets/system_realism_stage01_20261017_v1'
OUT.mkdir(parents=True,exist_ok=True)
SSH=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=10',
     '-o','ServerAliveInterval=10','-o','ServerAliveCountMax=3','Paratera-scxl838']
REMOTE='/vast/scxl838/multi_roi_gpu_20261010_v01'
FILES=['work/02_analysis_code',
       'work/04_results_and_datasets/height_identifiability_20260915_inputs/input.npz',
       'work/04_results_and_datasets/multi_roi_stage3_stable_1692389/interior_A/observations.npz',
       'work/04_results_and_datasets/multi_roi_stage3_stable_1692389/zero_tilt/observations.npz']
def ssh(command,label,timeout=50):
    stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    p=subprocess.run(SSH+[command],capture_output=True,timeout=timeout)
    (OUT/f'{label}_{stamp}.stdout').write_bytes(p.stdout)
    (OUT/f'{label}_{stamp}.stderr').write_bytes(p.stderr)
    if p.returncode:raise RuntimeError(p.stderr.decode('utf-8',errors='replace'))
    return p.stdout
def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['preflight','fetch']);args=parser.parse_args()
    if args.action=='preflight':
        command=('date -Is; timeout 8s squeue -u scxl838 -h -o "%i|%j|%T|%R"; '
          'timeout 8s sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090; '
          'df -B1 /vast/scxl838 /data/run01/scxl838; '
          'ls -ld /data/run01/scxl838; '
          f'ls -l {REMOTE}/work/02_analysis_code/multi_roi_stage3_stable_sampling_20261012/stable_backend.py; '
          'timeout 6s sbatch --test-only --account=hp5090 --partition=hp_5090 --gres=gpu:1 --cpus-per-task=8 --time=01:00:00 --wrap=/bin/true; printf "HP5090_RC=%s\\n" "$?"; '
          'timeout 6s sbatch --test-only --account=hp4090 --partition=hp_4090 --gres=gpu:1 --cpus-per-task=6 --time=01:00:00 --wrap=/bin/true; printf "HP4090_RC=%s\\n" "$?"')
        print(ssh(command,'preflight').decode('utf-8',errors='replace'),flush=True)
    else:
        if (OUT/'frozen_sources.tar').exists():raise RuntimeError('Preserve existing source retrieval')
        data=ssh(f'cd {REMOTE} && tar -cf - '+' '.join(FILES),'fetch',timeout=65)
        (OUT/'frozen_sources.tar').write_bytes(data)
        print(json.dumps(dict(archive=str(OUT/'frozen_sources.tar'),bytes=len(data),paths=FILES)),flush=True)
if __name__=='__main__':main()
