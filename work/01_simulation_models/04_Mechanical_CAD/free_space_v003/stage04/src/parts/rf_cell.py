from ..core import Part,Frame,ring,box,cylinder,polar,holes,hole_frames
from ..parameters import REVISION

def build(p):
    z=p.rf_cell_bottom_z_mm; top=z+p.rf_cell_height_mm
    shape=ring(p.rf_cell_outer_diameter_mm,p.rf_cell_inner_diameter_mm,p.rf_cell_height_mm,z)
    mounts=[]
    for angle in (0,120,240):
        ear=box(p.rf_hanger_radius_mm-p.rf_cell_outer_diameter_mm/2+8,p.rf_ear_width_mm,p.rf_ear_thickness_mm,
                (p.rf_cell_outer_diameter_mm/2-2,-p.rf_ear_width_mm/2,top-p.rf_ear_thickness_mm)).rotate((0,0,0),(0,0,1),angle)
        shape=shape.fuse(ear)
        mounts.append(polar(p.rf_hanger_radius_mm,angle,top))
        outer=polar(p.rf_cell_outer_diameter_mm/2+1,angle,p.rf_contact_z_mm)
        direction=tuple(-v for v in polar(1,angle))
        shape=shape.cut(cylinder(p.m4_proxy_diameter_mm,15,outer,direction))
    shape=holes(shape,[(x,y,z-1) for x,y,_ in mounts],p.m4_clearance_mm,p.rf_cell_height_mm+2)
    frames={'RF_datum':Frame(description='RF lower surface z=0; cell is above this plane'), 'top':Frame((0,0,top))}
    frames.update(hole_frames(mounts,'hanger'))
    for i,a in enumerate((0,120,240)):
        frames[f'radial_clamp_{i+1}']=Frame(polar(p.rf_diameter_mm/2,a,p.rf_contact_z_mm),(0,0,1),polar(1,a))
    return Part('FS-RFCELL-001',REVISION,shape.clean(),frames,notes=['Concept radial grip; friction/preload/thermal stress not certified.'],threads=[{'pattern':'radial_clamp_1..3','thread':'M4','representation':'major-diameter cylinder'}])
