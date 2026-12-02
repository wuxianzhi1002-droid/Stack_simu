"""Bounded saved status/collection helper; timeout is UNKNOWN, never PENDING."""
from pathlib import Path
import argparse,datetime,json,subprocess,tarfile
OUT=Path(__file__).resolve().parents[3]/'work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1'
ap=argparse.ArgumentParser();ap.add_argument('--collect',action='store_true');ap.add_argument('--receipt',type=Path,required=True);a=ap.parse_args()
assert a.receipt.resolve().parent==OUT.resolve()
s=json.loads(a.receipt.read_text());job=s.get('job_id')
if not job:raise RuntimeError('UNKNOWN submission: reconcile before querying assumed job')
dest=s['remote'];stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
ssh=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','Paratera-scxl838']
cmd=(f'cd {dest} && tar -cf - output realism01_{job}.out realism01_{job}.err' if a.collect else
     f'date -Is; timeout 8s sacct -j {job} -P -o JobID,State,ExitCode,Submit,Start,End,Elapsed; timeout 8s squeue -j {job} -h -o "%i|%T|%R|%M"; timeout 8s sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090; cd {dest}; tail -c 6000 realism01_{job}.err realism01_{job}.out; if test -f output/continuation.json; then cat output/continuation.json; fi')
label='collection' if a.collect else 'status'
try:p=subprocess.run(ssh+[cmd],capture_output=True,timeout=130)
except subprocess.TimeoutExpired as e:
    (OUT/f'{label}_{stamp}.stdout').write_bytes(e.stdout or b'');(OUT/f'{label}_{stamp}.stderr').write_bytes(e.stderr or b'')
    raise RuntimeError('UNKNOWN timeout; no automatic resubmission')
(OUT/f'{label}_{stamp}.stderr').write_bytes(p.stderr)
if not a.collect:
    (OUT/f'{label}_{stamp}.stdout').write_bytes(p.stdout)
    print(p.stdout.decode(errors='replace'))
else:
    archive=OUT/f'job_{job}_{stamp}.tar';archive.write_bytes(p.stdout)
    if p.returncode:raise RuntimeError('Non-atomic or failed archive preserved; recollect later')
    target=OUT/f'collected_{stamp}';target.mkdir()
    with tarfile.open(archive) as tf:
        for m in tf.getmembers():
            path=(target/m.name).resolve();assert path.is_relative_to(target.resolve())
            if m.isdir():path.mkdir(parents=True,exist_ok=True)
            elif m.isfile():
                path.parent.mkdir(parents=True,exist_ok=True)
                with tf.extractfile(m) as stream:path.write_bytes(stream.read())
            else:raise ValueError('No links allowed')
    print(target)
if p.returncode:raise RuntimeError('Query failed, not evidence of PENDING')
