import json, hashlib, pathlib, platform, sys
from importlib import metadata
import numpy as np
import scipy
import matplotlib
import threadpoolctl
import optiland

out = pathlib.Path(__file__).resolve().parent
# Preserve v1; normalize duplicated count fields in a versioned v2 record.
src = json.loads((out / 'results_execution_summary_v1.json').read_text(encoding='utf-8'))
correct = 25_651_200
for key in ('total_native_ray_histories', 'total_native_ray_histories_including_saved-attempt-recreation', 'total_native_ray_histories_including_original_and_pilot_preservation_rerun', 'total_native_ray_histories_including_saved_attempt_recreation'):
    if key in src:
        src[key] = correct
src['supersedes'] = 'results_execution_summary_v1.json count fields only; v1 retained unchanged.'
src['count_correction_note'] = 'The earlier duplicate key value 25,635,840 was inconsistent with the component sum. Recomputed: formal 11,489,280 + virtual 11,489,280 + marginal guard 1,436,160 + extra guard label traces 253,440 + local96 921,600 + exact-wavelength support 30,720 + original and preservation-rerun pilot 30,720 = 25,651,200.'
(out / 'results_execution_summary_v2.json').write_text(json.dumps(src, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

try:
    dist_version = metadata.version('optiland')
except metadata.PackageNotFoundError:
    dist_version = None
env = {
  'python': sys.version.split()[0], 'platform': platform.platform(),
  'packages': {'numpy': np.__version__, 'scipy': scipy.__version__, 'matplotlib': matplotlib.__version__, 'threadpoolctl': threadpoolctl.__version__,
               'optiland_import_module_version': getattr(optiland, '__version__', None),
               'optiland_distribution_metadata_version': dist_version,
               'optiland_module_file': str(pathlib.Path(optiland.__file__).resolve()),
               'version_note': 'Module __version__ and distribution metadata differ; execution imported the module version shown above. Original environment_versions.json retained.'}}
(out / 'environment_versions_v2.json').write_text(json.dumps(env, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

files=[]
for p in sorted(x for x in out.rglob('*') if x.is_file() and x.name not in {'manifest_M1_v2.json','manifest_M1_v2.sha256'}):
    b=p.read_bytes()
    files.append({'path':p.relative_to(out).as_posix(),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
manifest={'task_id':'TASK_OPTILAND_FIVE_FIBER_M1_FIXED_OPTICS_20261112_01','supersedes':'manifest_M1_v1.json for archive completeness; v1 retained unchanged','baseline_sha256':'bda2e3350cc04b2c894f291d2e4a93a54baebcd730f6cb46fc937b2aed9ed06e','formal_orders':88,'virtual_orders':88,'corrected_total_native_ray_histories':correct,'file_count':len(files),'files':files}
mp=out/'manifest_M1_v2.json'
mp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
mp.with_suffix('.sha256').write_text(hashlib.sha256(mp.read_bytes()).hexdigest()+'  '+mp.name+'\n',encoding='ascii')
# Self-check v2 manifest and companion digest.
check=json.loads(mp.read_text(encoding='utf-8'))
bad=[x['path'] for x in check['files'] if not (out/x['path']).is_file() or (out/x['path']).stat().st_size!=x['bytes'] or hashlib.sha256((out/x['path']).read_bytes()).hexdigest()!=x['sha256']]
expected=hashlib.sha256(mp.read_bytes()).hexdigest()
actual=(out/'manifest_M1_v2.sha256').read_text(encoding='ascii').split()[0]
print(json.dumps({'manifest_file_count':len(files),'listed':len(check['files']),'mismatches':bad,'manifest_digest_valid':expected==actual,'optiland_module_version':env['packages']['optiland_import_module_version'],'optiland_distribution_version':dist_version,'corrected_ray_histories':correct},ensure_ascii=False))
if bad or expected!=actual or len(files)!=manifest['file_count']:
    raise SystemExit(1)
