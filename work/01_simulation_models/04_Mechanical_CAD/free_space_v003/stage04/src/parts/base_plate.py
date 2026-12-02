from ..core import Part,Frame,box,holes,hole_frames
from ..parameters import REVISION

def build(p,mount_points):
    l,w,t=p.base_length_mm,p.base_width_mm,p.base_thickness_mm
    shape=box(l,w,t,(-l/2,-w/2,-t))
    shape=holes(shape,[(x,y,-t-1) for x,y in mount_points],p.m6_clearance_mm,t+2)
    frames={'top':Frame(description='Mechanical base only; not height reference')}
    frames.update(hole_frames([(x,y,0) for x,y in mount_points]))
    return Part('FS-BASE-001',REVISION,shape,frames,notes=['Custom through-hole layout, no commercial hole grid assumed.'])
