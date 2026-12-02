"""Independent 6.4mm downstream-window check; preserve 3.2mm native fields.

The physical stop remains D1mm, no renormalization or threshold changes.
Only downstream computational extent changes, with higher sampling retained.
"""
from pathlib import Path
source=Path(__file__).with_name('native_fields.py')
text=source.read_text(encoding='utf-8')
text=text.replace('p.XWidth=.6 if beamfile is None else 3.2','p.XWidth=.6 if beamfile is None else 6.4')
text=text.replace('stop=resample_stop(up[\'path\'],stopped,grid,3.2)','stop=resample_stop(up[\'path\'],stopped,grid,6.4)')
assert 'else 6.4' in text and "stopped,grid,6.4" in text
exec(compile(text,str(source)+' [6.4mm window v2]','exec'),globals())
