"""Native corrected layout from the final fixed 400nm alignment version."""
from pathlib import Path
source=Path(__file__).with_name('export_layout.py')
text=source.read_text(encoding='utf-8').replace('from model_v2 import connect,build,geometry','from model_v3 import connect,build,geometry')
text=text.replace("folder=OUT/'native_layout_01'","folder=OUT/'native_layout_02'")
text=text.replace('        import System\n','').replace('Z,c,app=connect();s=app.PrimarySystem','Z,c,app=connect();import System;s=app.PrimarySystem')
exec(compile(text,str(source)+' [model v3]','exec'),{'__name__':'__main__','__file__':__file__})
