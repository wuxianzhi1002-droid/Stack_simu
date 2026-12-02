"""Traceable mechanical new-version copy, preserving the failed v1 source/output."""
from pathlib import Path
import shutil

source = Path(__file__).resolve().parent
target = source.with_name('na_incidence_validation_20261021_v2')
target.mkdir(exist_ok=False)
names = ['config.json', 'generator_truth.json', 'angular_model.py', 'inverse.py',
    'prepare_instrument.py', 'run.py', 'cloud_ops.py', 'run_cloud.sh', 'readback.py', 'finish_deployment.py']
for name in names:
    text = (source/name).read_text(encoding='utf-8')
    text = text.replace('na_incidence_validation_20261021_v1', 'na_incidence_validation_20261021_v2')
    if name == 'prepare_instrument.py':
        assert 'margin = float(data[\'margin\'])*1000' in text
        text = text.replace("margin = float(data['margin'])*1000", "margin = float(data['margin'])  # already nanometres, per original instrument()")
        text = text.replace('internal = model.internal_nm',
            "internal = model.internal_nm\n    assert internal[0] > 190 and internal[-1] < 610\n    assert np.all(np.isfinite(model.electron_weight))")
    if name == 'run.py':
        text = text.replace("closure = float(np.max(abs(a-b)))", "assert np.all(np.isfinite(a)) and np.all(np.isfinite(b))\n    closure = float(np.max(abs(a-b)))")
    if name == 'cloud_ops.py':
        text = text.replace("'test ! -e '+REMOTE+'\\nmkdir '+REMOTE+'\\n'", "'test ! -e '+REMOTE+'\\nsudo -n mkdir '+REMOTE+'\\nsudo -n chown ubuntu:ubuntu '+REMOTE+'\\n'")
    (target/name).write_text(text, encoding='utf-8', newline='\n')
print(target)
