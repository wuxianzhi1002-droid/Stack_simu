"""Preserve unlaunched v1 CRLF failure; mechanical LF-only deployment repair."""
from pathlib import Path
import ast

old = Path(__file__).resolve().parent
new = old.with_name(old.name[:-2]+'v2')
new.mkdir(exist_ok=False)
for name in ('config.json', 'diagnostic.py', 'launch.sh', 'prepare.py'):
    text = (old/name).read_text(encoding='utf-8')
    if name in ('config.json', 'launch.sh'):
        text = text.replace('oap_incident_collimation_20261023_v1', new.name)
    if name == 'prepare.py':
        text = text.replace("encoding='utf-8')\n    old =", "encoding='utf-8', newline='\\n')\n    old =")
        text = text.replace("write_text(checks, encoding='utf-8')", "write_text(checks, encoding='utf-8', newline='\\n')")
        text = text.replace("        for p, name in files[-2:]:\n            tar.add(p, 'inputs/'+name)\n", '')
        text = text.replace("for _, name in files[:6])", "for _, name in files[:6])\n    links += ' && ' + ' && '.join(f'ln -s /mnt/stack_simu_data/STACK_simu/oap_incident_collimation_20261023_v1/inputs/{name} inputs/{name}' for _, name in files[-2:])")
    if name.endswith('.py'):
        ast.parse(text)
    (new/name).write_text(text, encoding='utf-8', newline='\n')
print(new)
