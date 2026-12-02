"""Design centreline through plane interfaces at one index, not full optical design."""
import math
from .core import vec,unit,xyz,Frame,along_axis

def reflect(d,n):
    d,n=unit(d),unit(n); return d-n*(2*d.dot(n))

def refract(d,n,n1,n2):
    d,n=unit(d),unit(n)
    if d.dot(n)>0: n=-n
    eta=n1/n2; c=-d.dot(n); discriminant=1-eta*eta*(1-c*c)
    if discriminant<0: raise ValueError('total internal reflection in layout')
    return unit(d*eta+n*(eta*c-math.sqrt(discriminant)))

def hit(origin,direction,plane_origin,plane_normal):
    o,d,n=vec(origin),unit(direction),unit(plane_normal)
    t=(vec(plane_origin)-o).dot(n)/d.dot(n)
    if t < -1e-7: raise ValueError('ray plane behind origin')
    return o+d*t

def layout(p):
    theta=math.radians(p.gap_incidence_deg); gamma=math.radians(p.rf_wedge_deg)
    normal_rf=(-math.sin(gamma),0,math.cos(gamma)); n=p.layout_fused_silica_index
    sample=vec((0,0,-p.gap_mm))
    window_z=p.chamber_lid_bottom_z_mm+p.chamber_lid_thickness_mm+p.viewport_proxy_glass_inset_mm
    def upwards(sign):
        origin=sample; d=vec((sign*math.sin(theta),0,math.cos(theta)))
        points=[origin]; reduced=0
        for point,normal,n1,n2 in [((0,0,0),(0,0,1),1,n),((0,0,p.rf_center_thickness_mm),normal_rf,n,1),
                                  ((0,0,window_z),(0,0,1),1,n),((0,0,window_z+p.viewport_glass_thickness_mm),(0,0,1),n,1)]:
            nextp=hit(origin,d,point,normal); reduced+=(nextp-origin).Length/n1
            points.append(nextp); d=refract(d,normal,n1,n2); origin=nextp
        return points,d,reduced
    inc,back_to_source,_=upwards(-1)
    bs=hit(inc[-1],back_to_source,(0,0,p.bs_center_z_mm),(0,0,1)); inc.append(bs)
    illumination=vec((0,1,0)); normal_bs=unit(illumination+back_to_source)
    bs_frame=along_axis(bs,normal_bs,(1,0,0))
    ret,d,reduced=upwards(1)
    front=hit(ret[-1],d,bs,normal_bs); reduced+=(front-ret[-1]).Length; ret.append(front)
    inglass=refract(d,normal_bs,1,n)
    back=bs_frame.point((0,0,p.rf_center_thickness_mm))
    backnormal=bs_frame.direction(normal_rf)
    exitpoint=hit(front,inglass,back,backnormal); reduced+=(exitpoint-front).Length/n; ret.append(exitpoint)
    dout=refract(inglass,backnormal,n,1)
    free_distance=p.m2_efl_mm-reduced
    if free_distance<30: raise ValueError('M2 focal distance leaves insufficient external clearance')
    m2=exitpoint+dout*free_distance
    collimated=unit(vec((1,0,0))-dout*dout.dot(vec((1,0,0))))
    m3=m2+collimated*(p.m2_efl_mm+p.m3_efl_mm)
    final_dir=unit(vec((0,1,0))-collimated*collimated.dot(vec((0,1,0))))
    focus=m3+final_dir*p.m3_efl_mm
    m1=bs-illumination*p.illumination_m1_to_bs_mm
    source=m1-vec((1,0,0))*p.m1_efl_mm
    poses={'RF':Frame(), 'BS':bs_frame,'M1':Frame(xyz(m1),(1,0,0),(0,1,0)),
           'M2':Frame(xyz(m2),xyz(dout),xyz(collimated)),
           'M3':Frame(xyz(m3),xyz(-final_dir),xyz(-collimated)),
           'SOURCE':along_axis(source,(1,0,0)), 'FIELD_STOP':along_axis(focus,final_dir),
           'ILLUM_AP':along_axis(m1+illumination*70,illumination),
           'SHUTTER':along_axis(m1+illumination*105,illumination),
           'RECEIVE_AP':along_axis(m2+collimated*p.m2_efl_mm,collimated)}
    paths={'illumination':[xyz(source),xyz(m1),xyz(bs)]+[xyz(x) for x in reversed(inc[:-1])],
           'return':[xyz(x) for x in ret]+[xyz(m2),xyz(m3),xyz(focus)]}
    reflection_error=(reflect(illumination,normal_bs)+back_to_source).Length
    return poses,paths,{'bs_reflection_vector_error':reflection_error,'reduced_sample_to_bs_mm':reduced,
        'm2_external_distance_mm':free_distance,'layout_index':n,'method':'plane Snell chief rays; paraxial reduced distance; NOT broadband imaging certification'}
