"""One bounded authoritative status/log query, or explicit output retrieval."""
from pathlib import Path
import argparse,datetime,json,subprocess,tarfile
from remote_ops import OUT,SSH
state=json.loads((OUT/'submission.json').read_text());job=state['job_id'];remote=state['remote']
ap=argparse.ArgumentParser();ap.add_argument('--collect',action='store_true');args=ap.parse_args()
stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S');label='collection' if args.collect else 'status'
if args.collect:
    command=f'cd {remote} && tar -cf - output realism01_{job}.out realism01_{job}.err'
else:
    command=(f'date -Is; timeout 6s sacct -j {job} --format=JobID,JobName,State,ExitCode,Submit,Start,End,Elapsed -P; '
      f'timeout 6s squeue -j {job} -h -o "%i|%T|%R|%M"; '
      f'timeout 6s sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090; '
      f'cd {remote}; for f in realism01_{job}.out realism01_{job}.err output/closure.json output/continuation.json output/progress_interior_A.json output/progress_zero_tilt.json; do if test -f "$f"; then echo "FILE=$f"; tail -c 5000 "$f"; fi; done')
try:
    p=subprocess.run(SSH+[command],capture_output=True,timeout=35)
except subprocess.TimeoutExpired as e:
    (OUT/f'{label}_{stamp}.stdout').write_bytes(e.stdout or b'');(OUT/f'{label}_{stamp}.stderr').write_bytes(e.stderr or b'')
    raise RuntimeError('UNKNOWN: query/collection timed out; not evidence of PENDING')
(OUT/f'{label}_{stamp}.stdout').write_bytes(p.stdout);(OUT/f'{label}_{stamp}.stderr').write_bytes(p.stderr)
if p.returncode:raise RuntimeError(p.stderr.decode(errors='replace'))
if args.collect:
    archive=OUT/f'job_{job}_{stamp}.tar';archive.write_bytes(p.stdout)
    target=OUT/f'collected_{stamp}';target.mkdir()
    with tarfile.open(archive) as data:
        for member in data.getmembers():
            dest=(target/member.name).resolve()
            if not dest.is_relative_to(target.resolve()):raise ValueError(member.name)
            if member.isdir():dest.mkdir(parents=True,exist_ok=True)
            elif member.isfile():
                dest.parent.mkdir(parents=True,exist_ok=True)
                with data.extractfile(member) as stream:dest.write_bytes(stream.read())
            else:raise ValueError('Links not permitted')
    print(str(target))
else:print(p.stdout.decode('utf-8',errors='replace'),flush=True)
