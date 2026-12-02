"""Use independently versioned RF coordinate correction; never edit an active batch."""
from pathlib import Path
source=Path(__file__).with_name('run_fields.py')
text=source.read_text(encoding='utf-8').replace('from model import connect,build,geometry','from model_v2 import connect,build,geometry')
exec(compile(text,str(source)+' [model v2]','exec'),{'__name__':'__main__','__file__':__file__})
