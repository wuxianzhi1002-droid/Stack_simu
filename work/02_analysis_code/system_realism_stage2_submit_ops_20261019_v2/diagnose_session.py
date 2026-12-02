"""Read-only diagnosis of login-shell versus Python-child metadata commands."""
from pathlib import Path
import base64
import importlib.util
import shlex

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
spec = importlib.util.spec_from_file_location('pilot_ops', ROOT / 'work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v1/ops.py')
ops = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ops)
BODY = '''
from pathlib import Path
import subprocess
for command in [['file','/usr/bin/sinfo'], ['ls','-l','/usr/bin/sinfo']]:
    result = subprocess.run(command,capture_output=True,timeout=10)
    print(result.stdout.decode(errors='replace'),result.stderr.decode(errors='replace'))
path=Path('/usr/bin/sinfo')
data=path.read_bytes()
if data.startswith(b'#!'):
    print('WRAPPER_SOURCE',data[:10000].decode(errors='replace'))
for explicit_stdin in [False,True]:
    kwargs={'stdin':subprocess.DEVNULL} if explicit_stdin else {}
    result=subprocess.run(['bash','-lc','timeout 20s sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090'],capture_output=True,timeout=25,**kwargs)
    print('EXPLICIT_DEVNULL',explicit_stdin,'RC',result.returncode,'STDOUT',repr(result.stdout),'STDERR',repr(result.stderr))
'''
command = '/data/home/scxl838/.conda/envs/tmm5090/bin/python -c ' + shlex.quote(
    'import base64;exec(base64.b64decode(' + repr(base64.b64encode(BODY.encode()).decode()) + '))')
if __name__ == '__main__':
    ops.query(command, 'diagnose_child_metadata', limit=65)
