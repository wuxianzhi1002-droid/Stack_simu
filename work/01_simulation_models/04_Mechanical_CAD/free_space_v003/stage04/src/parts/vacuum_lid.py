from ..core import Part,Frame,ring,holes,polar,hole_frames
from ..parameters import REVISION
from .vacuum_body import lid_holes

def build(p):
    d=p.chamber_inner_diameter_mm+2*(p.chamber_wall_mm+p.chamber_flange_width_mm)
    s=ring(d,p.viewport_clear_diameter_mm,p.chamber_lid_thickness_mm)
    mount=[(x,y,0) for x,y,_ in lid_holes(p)]
    hanger=[polar(p.rf_hanger_radius_mm,a) for a in (0,120,240)]
    s=holes(s,[(x,y,-1) for x,y,_ in mount],p.chamber_lid_bolt_clearance_mm,p.chamber_lid_thickness_mm+2)
    s=holes(s,[(x,y,-1) for x,y,_ in hanger],p.m4_clearance_mm,p.chamber_lid_thickness_mm+2)
    frames={'lower':Frame(),'window_seat':Frame((0,0,p.chamber_lid_thickness_mm))}
    frames.update(hole_frames(mount,'body_bolt')); frames.update(hole_frames(hanger,'hanger'))
    return Part('FS-VACLID-001',REVISION,s,frames,notes=['Hanger penetrations require vacuum seal design. CF bolt pattern omitted pending vendor drawing.'],color=(0.65,0.7,0.75,0.25))
