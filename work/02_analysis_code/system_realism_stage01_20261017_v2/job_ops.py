"""Bounded v2 sacct/queue/worker log inspection and immutable local collection."""
from pathlib import Path
import argparse,datetime,json,subprocess,tarfile
OUT=Path(__file__).resolve().parents[3]/'work/04_results_and_datasets/system_realism_stage01_20261017_v2'
if not (OUT/'submission.json').exists():
    raise SystemExit('NOT_SUBMITTED: deployment has no submission receipt; not PENDING')
state=json.loads((OUT/'submission.json').read_text());job=state['job_id'];remote=state['remote']
SSH=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','Paratera-scxl838']
ap=argparse.ArgumentParser();ap.add_argument('--collect',action='store_true');a=ap.parse_args()
stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S');label='collect' if a.collect else 'status'
command=f'cd {remote} && tar -cf - output realism01_{job}.out realism01_{job}.err' if a.collect else (
 f'date -Is; timeout 6s sacct -j {job} -P -o JobID,State,ExitCode,Submit,Start,End,Elapsed; '
 f'timeout 6s squeue -j {job} -h -o "%i|%T|%R|%M"; '
 f'timeout 6s sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090; cd {remote}; '
 f'for f in realism01_{job}.err output/closure.stderr.log output/closure.json output/continuation.json output/progress_interior_A.json output/progress_zero_tilt.json; do if test -f "$f"; then echo "FILE=$f"; tail -c 5000 "$f"; fi; done')
try:p=subprocess.run(SSH+[command],capture_output=True,timeout=35)
except subprocess.TimeoutExpired as e:
    (OUT/f'{label}_{stamp}.stdout').write_bytes(e.stdout or b'');(OUT/f'{label}_{stamp}.stderr').write_bytes(e.stderr or b'')
    raise RuntimeError('UNKNOWN timeout, not PENDING; no automatic resubmission')
(OUT/f'{label}_{stamp}.stdout').write_bytes(p.stdout);(OUT/f'{label}_{stamp}.stderr').write_bytes(p.stderr)
if p.returncode:raise RuntimeError(p.stderr.decode(errors='replace'))
if not a.collect:print(p.stdout.decode(errors='replace'),flush=True)
else:
    archive=OUT/f'job_{job}_{stamp}.tar';archive.write_bytes(p.stdout);target=OUT/f'collected_{stamp}';target.mkdir()
    with tarfile.open(archive) as data:
        for m in data.getmembers():
            dest=(target/m.name).resolve()
            if not dest.is_relative_to(target.resolve()):raise ValueError(m.name)
            if m.isdir():dest.mkdir(parents=True,exist_ok=True)
            elif m.isfile():
                dest.parent.mkdir(parents=True,exist_ok=True)
                with data.extractfile(m) as stream:dest.write_bytes(stream.read())
            else:raise ValueError('No links')
    print(str(target))
