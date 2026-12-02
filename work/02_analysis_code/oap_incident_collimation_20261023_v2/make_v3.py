"""Independent CuPy ufunc compatibility fix; no physics/threshold change."""
from pathlib import Path
import ast

old = Path(__file__).resolve().parent
new = old.with_name(old.name[:-2]+'v3')
new.mkdir(exist_ok=False)
for name in ('config.json', 'diagnostic.py', 'launch.sh', 'prepare.py'):
    text = (old/name).read_text(encoding='utf-8')
    if name in ('config.json', 'launch.sh'):
        text = text.replace('oap_incident_collimation_20261023_v2', new.name)
    if name == 'diagnostic.py':
        a = "c = xp.divide(kx, kt, out=xp.ones_like(kt), where=kt > 0)\n    s = xp.divide(ky, kt, out=xp.zeros_like(kt), where=kt > 0)"
        b = "safe_kt = xp.where(kt > 0, kt, 1.)\n    c = xp.where(kt > 0, kx/safe_kt, 1.)\n    s = xp.where(kt > 0, ky/safe_kt, 0.)"
        assert text.count(a) == 1
        text = text.replace(a, b)
    if name == 'prepare.py':
        text = text.replace("f'tar -xzf upload.tar.gz && {links}", "f'tar -xzf upload.tar.gz && mkdir inputs && {links}")
    if name.endswith('.py'):
        ast.parse(text)
    (new/name).write_text(text, encoding='utf-8', newline='\n')
print(new)
