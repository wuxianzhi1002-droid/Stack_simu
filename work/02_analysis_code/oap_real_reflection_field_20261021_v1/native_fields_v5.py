"""All-forward model source offset; independent OAP output-spacing refinement."""
from pathlib import Path
source=Path(__file__).with_name('native_fields_v4.py')
base=Path(__file__).with_name('native_fields.py')
text=base.read_text(encoding='utf-8')
text=text.replace('p.SurfaceToBeam=-203.2 if beamfile is None','p.SurfaceToBeam=-183.2 if beamfile is None')
text=text.replace('p.XWidth=.6 if beamfile is None else 3.2','p.XWidth=1.2 if beamfile is None else 3.2')
assert 'p.SurfaceToBeam=-183.2 if beamfile is None' in text and 'p.XWidth=1.2' in text
exec(compile(text,str(source)+' [actual output-spacing refinement]','exec'),globals())
