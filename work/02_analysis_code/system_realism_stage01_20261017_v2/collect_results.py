"""Collect science outputs/logs without numerous regenerable Gram cache files."""
from pathlib import Path
import datetime,json,subprocess,tarfile
OUT=Path(__file__).resolve().parents[3]/'work/04_results_and_datasets/system_realism_stage01_20261017_v2'
state=json.loads((OUT/'submission.json').read_text());job=state['job_id'];remote=state['remote']
SSH=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','Paratera-scxl838']
stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
command=f"cd {remote} && tar --exclude='output/checkpoints_*' -cf - output realism01_{job}.out realism01_{job}.err"
try:p=subprocess.run(SSH+[command],capture_output=True,timeout=55)
except subprocess.TimeoutExpired as e:
    (OUT/f'collection_partial_{stamp}.stdout').write_bytes(e.stdout or b'');(OUT/f'collection_partial_{stamp}.stderr').write_bytes(e.stderr or b'')
    raise RuntimeError('UNKNOWN collection timeout: no result assumed')
(OUT/f'collection_{stamp}.stderr').write_bytes(p.stderr)
if p.returncode:raise RuntimeError(p.stderr.decode(errors='replace'))
archive=OUT/f'science_outputs_{job}_{stamp}.tar';archive.write_bytes(p.stdout)
target=OUT/f'science_{stamp}';target.mkdir()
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
