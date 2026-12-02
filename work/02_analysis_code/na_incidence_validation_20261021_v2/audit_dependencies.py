"""Read-only frozen instrument source/hash audit, archived locally before delivery."""
from pathlib import Path
import hashlib
import json
import shutil
from cloud_ops import HERE, OUT, OLD, query, record

analysis = HERE.parent
relative = ['gpu_acc/v16_optimizer/eq99x_spectrometer.py',
    'gpu_acc/v10_gpu/backend/v10_source.py', 'gpu_acc/v10_gpu/spectrometer/numpy_backend.py',
    'tmm_joint_inversion_v10.py']
frozen = OLD+'/payload/dependencies/system_realism_stage01_20261017_v2/frozen_snapshot/work/02_analysis_code/'
expected = {p: hashlib.sha256((analysis/p).read_bytes()).hexdigest() for p in relative}
target = OUT/'instrument_source_provenance'; target.mkdir(exist_ok=False)
for p in relative:
    shutil.copy2(analysis/p, target/Path(p).name)
record(target/'expected_hashes.json', expected)
script = 'set -e\n'+OLD+'/environment/bin/python - <<\'PY\'\nimport hashlib,json,pathlib\n'
script += 'root=pathlib.Path('+repr(frozen)+')\nexpected='+repr(expected)+'\n'
script += 'actual={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in expected}\n'
script += 'print(json.dumps(actual,indent=2))\nassert actual==expected\nprint("FROZEN_INSTRUMENT_SOURCE_MATCH")\nPY\n'
query('instrument_source_audit', script)
