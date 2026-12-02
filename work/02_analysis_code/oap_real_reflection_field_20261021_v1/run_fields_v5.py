"""Final fixed RF alignment, unchanged 3.2mm baseline field-sampling comparison."""
from pathlib import Path
source=Path(__file__).with_name('run_fields.py')
text=source.read_text(encoding='utf-8').replace('from model import connect,build,geometry','from model_v3 import connect,build,geometry')
exec(compile(text,str(source)+' [model v3, baseline window]','exec'),{'__name__':'__main__','__file__':__file__})
