"""Keep source focus fixed when moving the empty initial reference 20mm upstream."""
from pathlib import Path
source=Path(__file__).with_name('native_fields.py')
text=source.read_text(encoding='utf-8').replace('p.SurfaceToBeam=-203.2 if beamfile is None','p.SurfaceToBeam=-183.2 if beamfile is None')
assert 'p.SurfaceToBeam=-183.2 if beamfile is None' in text
exec(compile(text,str(source)+' [physical source unchanged, reference moved]','exec'),globals())
