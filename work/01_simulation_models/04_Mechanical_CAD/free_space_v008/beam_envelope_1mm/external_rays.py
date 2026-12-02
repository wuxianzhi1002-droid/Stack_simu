"""Geometric specular rays on v003 paraboloids/plane interfaces, NOT coherent TMM."""
import math
import numpy as np

def unit(v):
    v=np.asarray(v,dtype=float); return v/np.linalg.norm(v)
def reflection(d,n):
    n=unit(n); return unit(d-2*np.dot(d,n)*n)
def refraction(d,n,n1,n2):
    n=unit(n)
    if np.dot(d,n)>0: n=-n
    c=-np.dot(d,n); eta=n1/n2; q=1-eta*eta*(1-c*c)
    if q<0: raise ValueError('Total internal reflection')
    return unit(eta*d+(eta*c-math.sqrt(q))*n)
def plane(o,d,p,n):
    t=np.dot(np.asarray(p)-o,n)/np.dot(d,n)
    if t < -1e-7: raise ValueError('Plane behind ray')
    return o+t*d
def matrix(frame):
    return np.column_stack((frame.x,np.cross(frame.z,frame.x),frame.z))
def world(frame,p): return np.asarray(frame.origin)+matrix(frame)@np.asarray(p)
def local(frame,p): return matrix(frame).T@(np.asarray(p)-frame.origin)
def paraboloid_hit(o,d,frame,f):
    a=local(frame,o); b=matrix(frame).T@d
    coefficients=[(b[0]**2+b[1]**2)/(2*f), (a[0]*b[0]+a[1]*b[1])/f+b[0]-b[2],
                  (a[0]**2+a[1]**2)/(2*f)+a[0]-a[2]]
    roots=np.roots(np.trim_zeros(coefficients,'f'))
    possible=[]
    for r in roots:
        if abs(r.imag)<1e-7 and r.real>1e-7:
            p=a+b*r.real
            if np.hypot(p[0],p[1])<19.05: possible.append((r.real,p))
    if not possible: raise ValueError('Missed OAP aperture')
    t,p=min(possible,key=lambda v:v[0])
    n=matrix(frame)@unit((-(1+p[0]/f),-p[1]/f,1))
    return o+t*d,reflection(d,n)

def trace_illumination(model,p,xy,source_offset=(0,0),check_apertures=True):
    m1=model.get('M1').pose; f=p.m1_efl_mm
    source=world(m1,(-f,source_offset[0],source_offset[1]))
    x,y=xy; surface=world(m1,(x,y,x+(x*x+y*y)/(2*f)))
    direction=unit(surface-source)
    n=matrix(m1)@unit((-(1+x/f),-y/f,1))
    direction=reflection(direction,n); origin=surface
    points=[source,surface]
    for name in ('ILLUM_AP','SHUTTER'):
        fr=model.get(name).pose; q=plane(origin,direction,fr.origin,fr.z)
        if check_apertures and np.linalg.norm(local(fr,q)[:2])>((p.illumination_diameter_mm if name=='ILLUM_AP' else p.shutter_aperture_mm)/2+1e-6):
            raise ValueError('Illumination aperture clipped')
        if name=='ILLUM_AP': points.append(q)  # Explicit 1 mm bundle-defining plane
    bs=model.get('BS').pose
    origin=plane(origin,direction,bs.origin,bs.z); points.append(origin)
    direction=reflection(direction,np.asarray(bs.z))
    window=model.get('VIEWPORT_GLASS').pose.origin[2]
    gamma=math.radians(p.rf_wedge_deg); nr=unit((-math.tan(gamma),0,1))
    for point,normal,n1,n2 in [((0,0,window+p.viewport_glass_thickness_mm),(0,0,1),1,p.layout_fused_silica_index),
        ((0,0,window),(0,0,1),p.layout_fused_silica_index,1),
        ((0,0,p.rf_center_thickness_mm),nr,1,p.layout_fused_silica_index),
        ((0,0,0),(0,0,1),p.layout_fused_silica_index,1)]:
        origin=plane(origin,direction,point,normal); points.append(origin)
        direction=refraction(direction,normal,n1,n2)
    origin=plane(origin,direction,(0,0,-p.gap_mm),(0,0,1)); points.append(origin)
    return points,direction

def trace_return(model,p,illumination,incoming):
    origin=illumination[-1]; d=reflection(incoming,(0,0,1)); points=[origin]
    gamma=math.radians(p.rf_wedge_deg); nr=unit((-math.tan(gamma),0,1)); n=p.layout_fused_silica_index
    wz=model.get('VIEWPORT_GLASS').pose.origin[2]
    for pt,norm,n1,n2 in [((0,0,0),(0,0,1),1,n),((0,0,p.rf_center_thickness_mm),nr,n,1),
                         ((0,0,wz),(0,0,1),1,n),((0,0,wz+p.viewport_glass_thickness_mm),(0,0,1),n,1)]:
        origin=plane(origin,d,pt,norm); points.append(origin); d=refraction(d,norm,n1,n2)
    bs=model.get('BS').pose
    origin=plane(origin,d,bs.origin,bs.z); points.append(origin); d=refraction(d,bs.z,1,n)
    origin=plane(origin,d,world(bs,(0,0,p.rf_center_thickness_mm)),matrix(bs)@nr)
    points.append(origin); d=refraction(d,matrix(bs)@nr,n,1)
    origin,d=paraboloid_hit(origin,d,model.get('M2').pose,p.m2_efl_mm); points.append(origin)
    ap=model.get('RECEIVE_AP').pose; pupil=plane(origin,d,ap.origin,ap.z)
    pupil_radius=float(np.linalg.norm(local(ap,pupil)[:2]))
    points.append(pupil)
    origin,d=paraboloid_hit(origin,d,model.get('M3').pose,p.m3_efl_mm); points.append(origin)
    stop=model.get('FIELD_STOP').pose; origin=plane(origin,d,stop.origin,stop.z); points.append(origin)
    image_xy=local(stop,origin)[:2]
    return points,d,{'field_stop_xy_mm':image_xy.tolist(), 'pupil_radius_mm':pupil_radius,
                    'passes_field_stop':bool(np.linalg.norm(image_xy)<=p.field_stop_diameter_mm/2),
                    'passes_receive_pupil':bool(pupil_radius<=p.receive_pupil_mm/2)}

def shoot_to_wafer(model,p,target_xy,source_offset):
    xy=np.zeros(2)
    for _ in range(10):
        pts,d=trace_illumination(model,p,xy,source_offset)
        error=pts[-1][:2]-target_xy
        if np.linalg.norm(error)<1e-9: return xy,pts,d
        jac=np.column_stack([(trace_illumination(model,p,xy+np.eye(2)[j]*1e-4,source_offset)[0][-1][:2]-pts[-1][:2])/1e-4 for j in (0,1)])
        xy-=np.linalg.solve(jac,error)
    raise ValueError('Ray targeting failed')

def shoot_to_aperture(model,p,target_xy,source_offset):
    xy=np.asarray(target_xy,dtype=float).copy(); frame=model.get('ILLUM_AP').pose
    for _ in range(10):
        pts,d=trace_illumination(model,p,xy,source_offset,check_apertures=False)
        current=local(frame,pts[2])[:2]; error=current-target_xy
        if np.linalg.norm(error)<1e-10:
            return trace_illumination(model,p,xy,source_offset)
        jac=np.column_stack([(local(frame,trace_illumination(model,p,xy+np.eye(2)[j]*1e-5,source_offset,check_apertures=False)[0][2])[:2]-current)/1e-5 for j in (0,1)])
        xy-=np.linalg.solve(jac,error)
    raise ValueError('Aperture targeting failed')

def generate(model,p,b):
    rays=[]; failures=[]
    for k in range(b.pupil_samples):
        a=2*math.pi*k/b.pupil_samples
        # Slightly inside aperture to avoid floating point tangency clipping.
        xy=(b.illumination_radius_mm*.998*math.cos(a),b.illumination_radius_mm*.998*math.sin(a))
        try:
            inc,d=trace_illumination(model,p,xy)
            ret,dr,check=trace_return(model,p,inc,d)
            rays.append({'family':'illumination_boundary','illumination':inc,'return':ret,'output_direction':dr,'check':check})
        except ValueError as e: failures.append({'family':'illumination_boundary','index':k,'error':str(e)})
    # Deterministic contour samples, not a Monte Carlo / power-weighted distribution.
    sources=[(0,0),(b.source_fwhm_short_mm/2,0),(-b.source_fwhm_short_mm/2,0),
             (0,b.source_fwhm_long_mm/2),(0,-b.source_fwhm_long_mm/2)]
    # Show finite-source spreading around the nominal 1 mm on-axis bundle.
    # FWHM contour points are samples, not a hard edge or a power distribution.
    for offset in sources[1:]:
        for k in range(b.pupil_samples):
            a=2*math.pi*k/b.pupil_samples
            target=np.array((math.cos(a),math.sin(a)))*b.illumination_radius_mm*.998
            try:
                inc,d=shoot_to_aperture(model,p,target,offset)
                ret,dr,check=trace_return(model,p,inc,d)
                rays.append({'family':'illumination_source_boundary','source_offset_mm':offset,
                             'illumination':inc,'return':ret,'output_direction':dr,'check':check})
            except ValueError as e: failures.append({'family':'illumination_source_boundary','index':k,'source_offset_mm':offset,'error':str(e)})
    for offset in sources:
        for target in [(0,0)]+[(b.roi_radius_mm*math.cos(k*math.pi/4),b.roi_radius_mm*math.sin(k*math.pi/4)) for k in range(8)]:
            try:
                xy,inc,d=shoot_to_wafer(model,p,np.array(target),offset)
                ret,dr,check=trace_return(model,p,inc,d)
                rays.append({'family':'ROI_source_contour','source_offset_mm':offset,'wafer_target_mm':target,
                             'illumination':inc,'return':ret,'output_direction':dr,'check':check})
            except ValueError as e: failures.append({'family':'ROI_source_contour','target':target,'error':str(e)})
    return rays,failures
