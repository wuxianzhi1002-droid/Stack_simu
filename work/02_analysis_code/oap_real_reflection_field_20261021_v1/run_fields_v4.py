"""Fixed 400nm alignment and independent 6.4mm computation window; native POP only."""
from pathlib import Path
source=Path(__file__).with_name('run_fields.py')
text=source.read_text(encoding='utf-8').replace('from model import connect,build,geometry','from model_v3 import connect,build,geometry')
text=text.replace('from native_fields import case,READER,OLD','from native_fields_v2 import case,READER,OLD')
exec(compile(text,str(source)+' [model v3, window v2]','exec'),{'__name__':'__main__','__file__':__file__})
