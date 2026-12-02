from ..core import Part,Frame,box,cylinder,holes,hole_frames
from ..parameters import REVISION

def build(p,height,label='OPTIC'):
    a=p.pedestal_foot_size_mm; t=p.pedestal_foot_thickness_mm
    if height<=t: raise ValueError('pedestal height must exceed foot thickness')
    s=box(a,a,t,(-a/2,-a/2,0)).fuse(cylinder(2*p.pedestal_post_radius_mm,height-t,(0,0,t)))
    points=[(-a*.32,-a*.32,0),(a*.32,-a*.32,0),(-a*.32,a*.32,0),(a*.32,a*.32,0)]
    s=holes(s,[(x,y,-1) for x,y,_ in points],p.m6_clearance_mm,t+2)
    s=s.cut(cylinder(p.m4_proxy_diameter_mm,p.oap_thread_depth_mm,(0,0,height),(0,0,-1)))
    frames={'foot':Frame(),'top':Frame((0,0,height))}; frames.update(hole_frames(points))
    return Part(f'FS-POST-{label}',REVISION,s,frames,threads=[{'datum':'top','thread':'M4','depth_mm':p.oap_thread_depth_mm}])
