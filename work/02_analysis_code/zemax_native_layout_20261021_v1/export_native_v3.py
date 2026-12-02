"""Independent display-only repair; retain v2's strict guard failure unchanged.

Changing ray-coverage EPD can update auto-sized computational reference-plane
semi-diameters. Exclude only those reference outlines from geometry comparison;
the actual mirror/physical apertures and every position/material/conic are gated.
Disable native arrowheads, which are ambiguous across folded coordinate frames.
"""
from pathlib import Path
source=Path(__file__).with_name('export_native_v2.py')
text=source.read_text(encoding='utf-8')
text=text.replace("folder=OUT/'native_export_02'","folder=OUT/'native_export_03'")
text=text.replace("'semi_diameter':float(r.SemiDiameter)","'semi_diameter':float(r.SemiDiameter) if i not in (0,1,5,16) else None")
text=text.replace('tool.FletchRays=True','tool.FletchRays=False')
assert "native_export_03" in text and 'tool.FletchRays=True' not in text
exec(compile(text,str(source)+' [independent display v3]','exec'),{'__name__':'__main__','__file__':__file__})
