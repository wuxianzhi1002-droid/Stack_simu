"""Permit retry into an empty output directory left by a failed source gate."""
from pathlib import Path
p=Path(__file__).with_name('compare.py')
s=p.read_text(encoding='utf-8')
s=s.replace('args.output.mkdir(parents=True)','args.output.mkdir(parents=True,exist_ok=True)')
p.write_text(s,encoding='utf-8')
