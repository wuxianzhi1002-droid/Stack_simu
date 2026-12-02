from ..core import Part,Frame,box,cylinder
from ..parameters import REVISION

def build(p,span,label):
    """Custom horizontal arm, local X from post to carrier centre."""
    width=p.cantilever_width_mm; t=p.support_plate_thickness_mm
    lo=min(0,span)-20; hi=max(0,span)+20
    s=box(hi-lo,width,t,(lo,-width/2,-t))
    for x in (0,span): s=s.cut(cylinder(p.m4_clearance_mm,t+2,(x,0,-t-1)))
    return Part(f'FS-ARM-{label}',REVISION,s,{'post':Frame((0,0,-t)),'carrier':Frame((span,0,0))},
                notes=['Nominal carrier contact. Actual commercial clamping still needs vendor datum closure.'])
