"""All-forward reference placement with unchanged physical ray angular support."""
from pathlib import Path
source=Path(__file__).with_name('run_geometry.py')
text=source.read_text(encoding='utf-8').replace('from model import connect,build,geometry','from model_v5 import connect,build,geometry')
text=text.replace("OUT/'geometry_01'","OUT/'geometry_05'")
exec(compile(text,str(source)+' [model v5]','exec'),{'__name__':'__main__','__file__':__file__})
