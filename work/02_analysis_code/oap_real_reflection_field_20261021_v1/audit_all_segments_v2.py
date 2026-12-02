"""Same strict per-segment gate on the physically invariant reference relocation."""
from pathlib import Path
source=Path(__file__).with_name('audit_all_segments.py')
text=source.read_text(encoding='utf-8').replace('from model_v3 import connect, build, geometry, trace','from model_v4 import connect, build, geometry, trace')
exec(compile(text,str(source)+' [model v4]','exec'),{'__name__':'__main__','__file__':__file__})
