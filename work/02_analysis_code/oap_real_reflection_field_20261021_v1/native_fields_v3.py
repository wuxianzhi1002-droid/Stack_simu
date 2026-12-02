"""Double the source computation window to refine the actual OAP-plane spacing.

The Gaussian waist, source normalization, physical apertures and 3.2mm downstream
window remain unchanged. Higher input N alone leaves native far-field dx almost
unchanged; the saved ZBF dx, not the point count, must define refinement.
"""
from pathlib import Path
source=Path(__file__).with_name('native_fields.py')
text=source.read_text(encoding='utf-8')
text=text.replace('p.XWidth=.6 if beamfile is None else 3.2','p.XWidth=1.2 if beamfile is None else 3.2')
assert 'p.XWidth=1.2 if beamfile is None else 3.2' in text
exec(compile(text,str(source)+' [1.2mm source computational window]','exec'),globals())
