"""Evidence-based ARYELLE-family topology; internal prescription is OUR proxy.

Slit -> fold -> collimator -> CaF2 prism -> echelle -> prism -> camera mirror -> CCD.
Snell/grating equations used; imaging mirror is an ideal paraxial operator.
Never label this prescription as a factory ARYELLE 400 optical design.
"""
import math
import numpy as np
from external_rays import unit,plane,reflection,refraction

def caf2_index(wavelength_nm):
    # Malitson CaF2 (1963), lambda in micrometres. Public material model, not a melt certificate.
    if not 230 <= wavelength_nm <= 9700: raise ValueError('Outside validated Malitson CaF2 wavelength interval')
    l2=(wavelength_nm/1000.)**2
    return math.sqrt(1+.5675888*l2/(l2-.050263605**2)+.4710914*l2/(l2-.1003909**2)+3.8484723*l2/(l2-34.649040**2))

def prescription(b):
    s=np.array((0.,0.,0.)); fold=np.array((0.,0.,b.spec_fold_z_mm))
    rest=b.spec_focal_length_mm-b.spec_fold_z_mm
    c=np.array((b.spec_collimator_x_mm,0.,b.spec_fold_z_mm+math.sqrt(rest**2-b.spec_collimator_x_mm**2)))
    pc=np.array(b.spec_prism_center_mm)
    axis=unit(pc-c)
    wedge=unit(np.array((0.,1.,0.))-axis*axis[1]); edge=unit(np.cross(axis,wedge))
    front=pc-axis*b.spec_prism_center_thickness_mm/2
    back=pc+axis*b.spec_prism_center_thickness_mm/2
    backnormal=unit(axis-math.tan(math.radians(b.spec_prism_apex_deg))*wedge)
    n=caf2_index(b.wavelength_reference_nm)
    p1=plane(c,axis,front,axis); d1=refraction(axis,axis,1,n)
    p2=plane(p1,d1,back,backnormal); d2=refraction(d1,backnormal,n,1)
    g=p2+d2*b.spec_prism_to_grating_mm
    # Small conical angle separates camera/collimator paths; explicit design parameter.
    groove=unit(wedge-d2*np.dot(wedge,d2)+d2*b.spec_conical_tangent)
    axial=unit(d2-groove*np.dot(d2,groove)); across=unit(np.cross(groove,axial))
    alpha=math.radians(b.spec_incidence_deg)
    normal=-axial*math.cos(alpha)+across*math.sin(alpha)
    tangent=axial*math.sin(alpha)+across*math.cos(alpha)
    blaze_constant_nm=2*np.dot(d2,tangent)*1e6/b.spec_grooves_per_mm
    q={'slit':s,'fold':fold,'collimator':c,'prism_center':pc,'prism_axis':axis,'prism_wedge':wedge,
       'prism_edge':edge,'prism_front':front,'prism_back':back,'prism_back_normal':backnormal,
       'grating':g,'grating_normal':normal,'grating_tangent':tangent,'grating_groove':groove,
       'blaze_constant_nm':blaze_constant_nm}
    central=disperse(q,b,b.wavelength_reference_nm,round(blaze_constant_nm/b.wavelength_reference_nm))
    # Design choice, not inferred from manufacturer picture scale.
    dm=central['exit']+central['direction']*280.
    desired_ccd=np.array((-45.,15.,b.spec_ccd_local_z_mm))
    camera_axis=unit(desired_ccd-dm)
    ccd=dm+camera_axis*b.spec_focal_length_mm
    camera_normal=unit(central['direction']-camera_axis)
    detector_x=unit(edge-camera_axis*np.dot(edge,camera_axis)); detector_y=unit(np.cross(camera_axis,detector_x))
    q.update({'detector_mirror':dm,'detector_center':ccd,'camera_axis':camera_axis,'camera_normal':camera_normal,
              'detector_x':detector_x,'detector_y':detector_y,'central_path':central})
    return q

def disperse(q,b,wavelength_nm,order):
    n=caf2_index(wavelength_nm); d=q['prism_axis']; o=q['collimator']; points=[o]
    o=plane(o,d,q['prism_front'],q['prism_axis']); points.append(o); d=refraction(d,q['prism_axis'],1,n)
    o=plane(o,d,q['prism_back'],q['prism_back_normal']); points.append(o); d=refraction(d,q['prism_back_normal'],n,1)
    o=plane(o,d,q['grating'],q['grating_normal']); points.append(o)
    groove_component=np.dot(d,q['grating_groove'])
    tangential_component=np.dot(d,q['grating_tangent'])-order*wavelength_nm*b.spec_grooves_per_mm/1e6
    normal_squared=1-groove_component**2-tangential_component**2
    if normal_squared<=0: raise ValueError('Non-propagating diffraction order')
    d=unit(groove_component*q['grating_groove']+tangential_component*q['grating_tangent']+math.sqrt(normal_squared)*q['grating_normal'])
    residual=np.dot(d,q['grating_tangent'])-(tangential_component)
    o=plane(o,d,q['prism_back'],q['prism_back_normal']); points.append(o); d=refraction(d,q['prism_back_normal'],1,n)
    o=plane(o,d,q['prism_front'],q['prism_axis']); points.append(o); d=refraction(d,q['prism_axis'],n,1)
    return {'points':points,'exit':o,'direction':d,'grating_equation_residual':float(residual)}

def spectral_rays(q,b):
    rows=[]
    for order in b.spectral_orders:
        for fraction in b.fractional_order_samples:
            lam=q['blaze_constant_nm']/(order+fraction)
            ray=disperse(q,b,lam,order)
            hit=plane(ray['exit'],ray['direction'],q['detector_mirror'],q['camera_normal'])
            out=reflection(ray['direction'],q['camera_normal'])
            # Ideal angular-to-position imaging. Not a traced factory mirror prescription.
            image=plane(q['detector_mirror'],out,q['detector_center'],q['camera_axis'])
            xy=np.array([np.dot(image-q['detector_center'],v) for v in (q['detector_x'],q['detector_y'])])
            rows.append({'order':order,'wavelength_nm':lam,'fraction':fraction,'points':ray['points']+[hit,image],
                         'detector_xy_mm':xy,'inside_active_area':bool(abs(xy[0])<=b.ccd_active_width_mm/2 and abs(xy[1])<=b.ccd_active_height_mm/2),
                         'grating_equation_residual':ray['grating_equation_residual']})
    return rows
