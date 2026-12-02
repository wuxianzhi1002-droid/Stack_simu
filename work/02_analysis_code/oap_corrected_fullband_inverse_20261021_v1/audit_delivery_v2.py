"""Audit exact native I/O recovery without rewriting either failure ledger."""
from pathlib import Path
source=Path(__file__).with_name('audit_delivery.py')
text=source.read_text(encoding='utf-8')
text=text.replace("OUT/'native_run01/series.json'","OUT/'native_resume02/series.json'")
text=text.replace("OUT/'pack_run01/pack_state.json'","OUT/'pack_resume02/pack_state.json'")
text=text.replace("sorted((OUT/'native_run01').rglob('*'))","sorted(list((OUT/'native_run01').rglob('*'))+list((OUT/'native_resume02').rglob('*')))")
exec(compile(text,str(source)+' [exact I/O recovery audit v2]','exec'),
     {'__name__':'__main__','__file__':__file__})
