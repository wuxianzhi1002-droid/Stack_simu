"""Layout-only second rendering; preserve figure_01 and its original script."""
from pathlib import Path
source=Path(__file__).with_name('draw_figure.py')
text=source.read_text(encoding='utf-8')
changes={"bbox_to_anchor=(.5,-.18)":"bbox_to_anchor=(.5,-.11)",
         "b.text(.595,.395":"b.text(.565,.445",
         "Position $j$ represents one source contribution, not a finite pixel or a single ray.":
         "White dashed contour: half-maximum brightness."}
for old,new in changes.items():
    assert text.count(old)==1,old
    text=text.replace(old,new)
exec(compile(text,str(source)+' [layout-only v2]','exec'),{'__name__':'__main__','__file__':__file__})
