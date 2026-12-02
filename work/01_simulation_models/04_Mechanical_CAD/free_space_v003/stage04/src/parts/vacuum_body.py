from ..core import Part,Frame,cylinder,ring,holes,polar
from ..parameters import REVISION

def lid_holes(p):
    r=p.chamber_inner_diameter_mm/2+p.chamber_wall_mm+p.chamber_flange_width_mm/2
    return [polar(r,i*360/p.chamber_lid_bolt_count) for i in range(p.chamber_lid_bolt_count)]

def build(p):
    bottom=p.chamber_bottom_z_mm; top=p.chamber_lid_bottom_z_mm
    outer=p.chamber_inner_diameter_mm+2*p.chamber_wall_mm
    s=cylinder(outer,top-bottom,(0,0,bottom))
    s=s.cut(cylinder(p.chamber_inner_diameter_mm,top-bottom,(0,0,bottom+p.chamber_floor_mm)))
    s=s.fuse(ring(outer+2*p.chamber_flange_width_mm,p.chamber_inner_diameter_mm,p.chamber_floor_mm,top-p.chamber_floor_mm))
    s=holes(s,[(x,y,top-p.chamber_floor_mm-1) for x,y,_ in lid_holes(p)],p.chamber_lid_bolt_clearance_mm,p.chamber_floor_mm+2)
    s=s.cut(cylinder(p.chamber_pump_bore_mm,p.chamber_wall_mm+4,(outer/2+1,0,20),(-1,0,0)))
    s=s.cut(cylinder(p.chamber_gauge_bore_mm,p.chamber_wall_mm+4,(0,outer/2+1,20),(0,-1,0)))
    return Part('FS-VACBODY-001',REVISION,s.clean(),{'lid':Frame((0,0,top)), 'bottom':Frame((0,0,bottom)),
      'pump_port':Frame((outer/2,0,20),(0,1,0),(1,0,0)), 'gauge_port':Frame((0,outer/2,20),(1,0,0),(0,1,0))},
      notes=['Concept pressure shell. No seals or CF/KF knife edges; not for vacuum manufacture.'],color=(0.58,0.66,0.73,0.22))
