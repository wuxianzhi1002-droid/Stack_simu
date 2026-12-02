"""Final branch, fixed one-time native translation alignment, unchanged conic."""
from pathlib import Path
source=Path(__file__).with_name('run_geometry.py')
text=source.read_text(encoding='utf-8').replace('from model import connect,build,geometry','from model_v3 import connect,build,geometry')
text=text.replace("folder=OUT/'geometry_01'","folder=OUT/'geometry_03'")
exec(compile(text,str(source)+' [model v3]','exec'),{'__name__':'__main__','__file__':__file__})
