from ..core import Part,Frame,box,cylinder
from ..parameters import REVISION

def build(p,width=None,depth=None,label='OPTIC',post_centres=None):
    w=width or p.support_plate_width_mm; d=depth or p.support_plate_depth_mm; t=p.support_plate_thickness_mm
    s=box(w,d,t,(-w/2,-d/2,-t)); frames={'top':Frame()}
    for j,(x,y) in enumerate(post_centres or [(0,0)],1):
        s=s.cut(cylinder(p.m4_clearance_mm,t+2,(x,y,-t-1)))
        frames[f'post_{j}']=Frame((x,y,-t))
    return Part(f'FS-SUPPORT-{label}',REVISION,s,frames,notes=['Nominal support; vendor fixation beyond published datums remains provisional.'])
