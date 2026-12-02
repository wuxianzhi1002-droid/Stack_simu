"""Freeze installed environment after v1 offline installer; no scientific model execution."""
import hashlib,json,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
assert Path(sys.executable).parent.parent==root/'.venv_gpu'
freeze=subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True)
assert freeze==(root/'environment_freeze.txt').read_text()
with (root/'environment.sha256').open('x') as f:
    f.write(hashlib.sha256(freeze.encode()).hexdigest()+'  environment_freeze.txt\n')
print('Environment freeze pinned; GPU qualification still required',flush=True)
