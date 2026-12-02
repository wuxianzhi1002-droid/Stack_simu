"""Unchanged strict all-segment gate, model v5 source support preserved."""
from pathlib import Path
source=Path(__file__).with_name('audit_all_segments.py')
text=source.read_text(encoding='utf-8').replace('from model_v3 import connect, build, geometry, trace','from model_v5 import connect, build, geometry, trace')
exec(compile(text,str(source)+' [model v5]','exec'),{'__name__':'__main__','__file__':__file__})
