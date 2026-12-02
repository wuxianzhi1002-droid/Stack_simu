"""Native layout of final all-forward model, with correct relocated-reference EPD."""
from pathlib import Path
source=Path(__file__).with_name('export_layout.py')
text=source.read_text(encoding='utf-8')
text=text.replace('from model_v2 import connect,build,geometry','from model_v5 import connect,build,geometry')
text=text.replace("OUT/'native_layout_01'","OUT/'native_layout_03'")
text=text.replace('        import System\n        Z,c,app=connect();s=app.PrimarySystem','        Z,c,app=connect();s=app.PrimarySystem\n        import System')
text=text.replace("[('actual_pupil',1.),('coverage_view_only',22.86)]","[('actual_pupil',183.2/203.2),('coverage_view_only',22.86*183.2/203.2)]")
text=text.replace("'observation_only':pupil!=1.","'observation_only':name!='actual_pupil'")
exec(compile(text,str(source)+' [model v5 native layout]','exec'),{'__name__':'__main__','__file__':__file__})
