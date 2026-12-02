"""Independent all-forward-reference corrected model, retains geometry_03."""
from pathlib import Path
source=Path(__file__).with_name('run_geometry.py')
text=source.read_text(encoding='utf-8').replace('from model import connect,build,geometry','from model_v4 import connect,build,geometry')
text=text.replace("OUT/'geometry_01'","OUT/'geometry_04'")
exec(compile(text,str(source)+' [model v4]','exec'),{'__name__':'__main__','__file__':__file__})
