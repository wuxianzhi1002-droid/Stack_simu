"""Finite spherical-surface tracing matched to CAD; explicit non-factory proxy.

No paraxial CCD-point substitution. All displayed spectral segments connect actual
surface intersections. Small sampled pupil, NOT the rated f/10 acceptance.
"""
import math
import numpy as np
from parameters import BeamParameters
from external_rays import unit, plane, reflection, refraction
from spectrometer_proxy import prescription as old_prescription, caf2_index

def reference_prescription(b):
    q = old_prescription(b)
    chief = q['central_path']
    dm = chief['exit'] + chief['direction'] * b.spec_camera_distance_from_prism_mm
    axis = unit(np.asarray(b.spec_camera_target_mm)-dm)
    q.update(detector_mirror=dm, camera_axis=axis,
             detector_center=dm+axis*b.spec_focal_length_mm,
             camera_normal=unit(axis-chief['direction']),
             collimator_normal=unit(q['prism_axis']-unit(q['collimator']-q['fold'])),
             fold_normal=unit(unit(q['collimator']-q['fold'])-unit(q['fold']-q['slit'])))
    q['detector_x'] = unit(q['prism_edge']-axis*np.dot(q['prism_edge'],axis))
    q['detector_y'] = unit(np.cross(axis,q['detector_x']))
    q['mirror_radius_of_curvature_mm'] = b.spec_mirror_radius_of_curvature_mm
    return q

def prescription(b):
    """90-degree entrance fold, with a rigidly reoriented downstream block.

    Optical path slit-fold-collimator remains 400 mm. Rotation is proper (det=1),
    retaining all downstream relative distances, disperser incidence and mirror
    powers. Actual external rays are then traced anew, not rigidly rotated.
    """
    q=reference_prescription(b)
    old_c=q['collimator'].copy(); old_direction=unit(old_c-q['fold'])
    turn=math.radians(b.spec_fold_deflection_deg)
    target=unit((math.sin(turn),0.,math.cos(turn)))
    cross=np.cross(old_direction,target); cosine=np.dot(old_direction,target)
    if cosine<=-1+1e-10: raise ValueError('Antiparallel rotation requires a specified axis')
    x,y,z=cross
    skew=np.array(((0.,-z,y),(z,0.,-x),(-y,x,0.)))
    rotation=np.eye(3)+skew+skew@skew/(1+cosine)
    # Roll about the outgoing entrance axis to put the returning/dispersed
    # branches on the far side of the fold rather than beside the field stop.
    roll=math.radians(b.spec_downstream_roll_deg)
    x,y,z=target
    spin=np.array(((0.,-z,y),(z,0.,-x),(-y,x,0.)))
    rotation=(np.eye(3)+math.sin(roll)*spin+(1-math.cos(roll))*(spin@spin))@rotation
    distance=b.spec_focal_length_mm-np.linalg.norm(q['fold']-q['slit'])
    if distance<=0: raise ValueError('Entrance distance exceeds folded focal path')
    new_c=q['fold']+target*distance
    positions=('collimator','prism_center','prism_front','prism_back','grating','detector_mirror','detector_center')
    directions=('prism_axis','prism_wedge','prism_edge','prism_back_normal','grating_normal','grating_tangent',
                'grating_groove','camera_axis','camera_normal','collimator_normal','detector_x','detector_y')
    for key in positions: q[key]=new_c+rotation@(q[key]-old_c)
    for key in directions: q[key]=rotation@q[key]
    central=q['central_path']
    central['points']=[new_c+rotation@(p-old_c) for p in central['points']]
    central['exit']=new_c+rotation@(central['exit']-old_c)
    central['direction']=rotation@central['direction']
    q['fold_normal']=unit(target-unit(q['fold']-q['slit']))
    q['downstream_rotation_from_reference']=rotation
    q['fold_deflection_deg']=b.spec_fold_deflection_deg
    q['fold_incidence_deg']=float(np.degrees(np.arccos(abs(np.dot(unit(q['fold']-q['slit']),q['fold_normal'])))))
    q['folded_input_path_mm']=float(np.linalg.norm(q['fold']-q['slit'])+np.linalg.norm(q['collimator']-q['fold']))
    return q

def sphere_hit(origin, direction, vertex, front_normal, b):
    """First positive sphere hit on the clear-aperture cap; front normal faces ray."""
    origin, direction = np.asarray(origin), unit(direction)
    center = vertex + front_normal * b.spec_mirror_radius_of_curvature_mm
    delta = origin-center
    h = np.dot(delta,direction)
    disc = h*h-np.dot(delta,delta)+b.spec_mirror_radius_of_curvature_mm**2
    if disc < 0: raise ValueError('Ray misses spherical parent')
    roots = sorted([-h-math.sqrt(disc),-h+math.sqrt(disc)])
    for t in roots:
        if t <= 1e-7: continue
        p = origin+t*direction
        v = p-vertex
        axial = np.dot(v,front_normal)
        radial = np.linalg.norm(v-axial*front_normal)
        if abs(axial)<2. and radial<=b.spec_mirror_diameter_mm/2:
            normal = unit(center-p)
            if np.dot(direction,normal)>=0: raise ValueError('Mirror back-side hit')
            return p,normal,reflection(direction,normal)
    raise ValueError('Ray misses finite mirror cap')

def disperse(q,b,wavelength_nm,order,origin=None,direction=None):
    n = caf2_index(wavelength_nm)
    o = q['collimator'] if origin is None else origin
    d = q['prism_axis'] if direction is None else direction
    points = [o]
    o=plane(o,d,q['prism_front'],q['prism_axis']); points.append(o)
    d=refraction(d,q['prism_axis'],1,n)
    o=plane(o,d,q['prism_back'],q['prism_back_normal']); points.append(o)
    d=refraction(d,q['prism_back_normal'],n,1)
    o=plane(o,d,q['grating'],q['grating_normal']); points.append(o)
    g=np.dot(d,q['grating_groove'])
    t=np.dot(d,q['grating_tangent'])-order*wavelength_nm*b.spec_grooves_per_mm/1e6
    if 1-g*g-t*t<=0: raise ValueError('Non-propagating diffraction order')
    out=unit(g*q['grating_groove']+t*q['grating_tangent']+math.sqrt(1-g*g-t*t)*q['grating_normal'])
    residual=max(abs(np.dot(out,q['grating_tangent'])-t),abs(np.dot(out,q['grating_groove'])-g))
    o=plane(o,out,q['prism_back'],q['prism_back_normal']); points.append(o)
    d=refraction(out,q['prism_back_normal'],1,n)
    o=plane(o,d,q['prism_front'],q['prism_axis']); points.append(o)
    d=refraction(d,q['prism_axis'],n,1)
    return {'points':points,'exit':o,'direction':d,'grating_equation_residual':float(residual)}

def input_ray(q,b,pupil_xy):
    incident=unit(q['collimator']-q['fold'])
    virtual_slit=q['fold']-incident*np.linalg.norm(q['fold']-q['slit'])
    x=unit(np.cross(incident,(0.,1.,0.))); y=unit(np.cross(incident,x))
    aim=q['collimator']+x*pupil_xy[0]+y*pupil_xy[1]
    hit,n,out=sphere_hit(virtual_slit,unit(aim-virtual_slit),q['collimator'],q['collimator_normal'],b)
    fh=plane(hit,unit(virtual_slit-hit),q['fold'],q['fold_normal'])
    real_in=unit(fh-q['slit'])
    err=float(np.linalg.norm(reflection(real_in,q['fold_normal'])-unit(hit-fh)))
    return {'points':[q['slit'],fh,hit], 'direction':out,
            'fold_reflection_residual':err,'collimator_normal':n,
            'collimation_deviation_rad':float(math.acos(np.clip(np.dot(out,q['prism_axis']),-1,1)))}

def trace_input_state(q,b,origin,direction):
    """Continue a measured/externally traced state, without resetting its direction."""
    origin=np.asarray(origin); direction=unit(direction)
    fh=plane(origin,direction,q['fold'],q['fold_normal'])
    folded=reflection(direction,q['fold_normal'])
    hit,n,out=sphere_hit(fh,folded,q['collimator'],q['collimator_normal'],b)
    return {'points':[origin,fh,hit],'direction':out,'collimator_normal':n,
            'fold_reflection_residual':float(np.linalg.norm(folded-unit(hit-fh))),
            'collimation_deviation_rad':float(math.acos(np.clip(np.dot(out,q['prism_axis']),-1,1)))}

def spectral_rays(q,b,pupil_radius_mm=0.,input_states=None):
    offsets=[(0.,0.)]
    if pupil_radius_mm:
        offsets += [(pupil_radius_mm*math.cos(a),pupil_radius_mm*math.sin(a))
                    for a in np.linspace(0,2*math.pi,b.spec_pupil_ring_samples,endpoint=False)]
    rows=[]
    for order in b.spectral_orders:
        for fraction in b.fractional_order_samples:
            lam=q['blaze_constant_nm']/(order+fraction)
            samples=[input_ray(q,b,xy) for xy in offsets] if input_states is None else [trace_input_state(q,b,s['origin'],s['direction']) for s in input_states]
            for k,inp in enumerate(samples):
                r=disperse(q,b,lam,order,inp['points'][-1],inp['direction'])
                hit,n,out=sphere_hit(r['exit'],r['direction'],q['detector_mirror'],q['camera_normal'],b)
                image=plane(hit,out,q['detector_center'],q['camera_axis'])
                xy=np.array([np.dot(image-q['detector_center'],v) for v in (q['detector_x'],q['detector_y'])])
                error=float(np.linalg.norm(unit(image-hit)-out))
                rows.append({'order':order,'fraction':fraction,'wavelength_nm':lam,'pupil_sample':k,
                    'input_kind':'point_slit_pupil_ring' if input_states is None else 'continued_external_ray',
                    'pupil_xy_mm':offsets[k] if input_states is None else None,
                    'points':inp['points'][:-1]+r['points']+[hit,image],
                    'camera_normal':n,'collimator_normal':inp['collimator_normal'],
                    'detector_xy_mm':xy,'inside_active_area':bool(abs(xy[0])<b.ccd_active_width_mm/2 and abs(xy[1])<b.ccd_active_height_mm/2),
                    'grating_equation_residual':r['grating_equation_residual'],
                    'camera_reflection_residual':error,'fold_reflection_residual':inp['fold_reflection_residual'],
                    'collimation_deviation_rad':inp['collimation_deviation_rad']})
    return rows

def optical_solids(q,b):
    import cadquery as cq
    from cad_geometry import vec,plate,prism,basis
    out={}
    # Plate body extends opposite to the front-facing normal.
    out['FOLD']=plate(q['fold'],-q['fold_normal'],basis(q['fold_normal'])[0],b.spec_fold_width_mm,b.spec_fold_height_mm,b.spec_fold_thickness_mm)
    for name,vertex,normal in [('COLLIMATOR',q['collimator'],q['collimator_normal']),('CAMERA',q['detector_mirror'],q['camera_normal'])]:
        back=b.spec_mirror_back_thickness_mm
        blank=cq.Solid.makeCylinder(b.spec_mirror_diameter_mm/2,back+2,vec(vertex-normal*back),vec(normal))
        # Explicit FULL sphere: default CadQuery sphere limits can create a hemisphere.
        vacuum=cq.Solid.makeSphere(b.spec_mirror_radius_of_curvature_mm,vec(vertex+normal*b.spec_mirror_radius_of_curvature_mm),angleDegrees1=-90,angleDegrees2=90)
        out[name]=blank.cut(vacuum)
    out['PRISM']=prism(q,b)
    out['GRATING']=plate(q['grating'],-q['grating_normal'],q['grating_tangent'],b.spec_grating_width_mm,b.spec_grating_height_mm,5.)
    out['CCD']=plate(q['detector_center'],q['camera_axis'],q['detector_x'],b.ccd_active_width_mm,b.ccd_active_height_mm,b.ccd_proxy_thickness_mm)
    return out

def check_obstructions(rows,solids,trim_mm=.005):
    """Exact trimmed centreline vs all solids. Includes intended reflective bodies.

    Only the two intentional prism-internal segments are exempted for the prism.
    Endpoints are trimmed 5 um to avoid numerical tangent contacts; never use
    display-ray radius as a physical ray or a collision tolerance.
    """
    import cadquery as cq
    from cad_geometry import vec
    failures=[]; tested=0; narrow_phase=0
    bounds={name:solid.BoundingBox() for name,solid in solids.items()}
    for k,row in enumerate(rows):
        for j,(a,z) in enumerate(zip(row['points'],row['points'][1:])):
            d=unit(z-a)
            edge=cq.Edge.makeLine(vec(a+d*trim_mm),vec(z-d*trim_mm))
            for name,solid in solids.items():
                if name=='PRISM' and j in (3,6): continue
                tested+=1
                bb=bounds[name]; e=1e-6
                lo=np.minimum(a,z); hi=np.maximum(a,z)
                if any(hi[k]<lower-e or lo[k]>upper+e for k,(lower,upper) in enumerate(((bb.xmin,bb.xmax),(bb.ymin,bb.ymax),(bb.zmin,bb.zmax)))): continue
                narrow_phase+=1
                common=edge.intersect(solid)
                length=sum(e.Length() for e in common.Edges())
                if length>1e-5:
                    failures.append({'ray':k,'segment':j,'solid':name,'interior_length_mm':length})
    return {'tested_segment_solid_pairs':tested,'exact_brep_pairs':narrow_phase,'failures':failures,'trim_mm':trim_mm}

def check_surface_contacts(rows,solids):
    """All interaction endpoints must lie on an actual BRep face, not just its plane."""
    import cadquery as cq
    mapping={1:'FOLD',2:'COLLIMATOR',3:'PRISM',4:'PRISM',5:'GRATING',6:'PRISM',7:'PRISM',8:'CAMERA',9:'CCD'}
    worst=0.; failures=[]
    for k,row in enumerate(rows):
        for j,name in mapping.items():
            vertex=cq.Vertex.makeVertex(*[float(v) for v in row['points'][j]])
            distance=min(face.distance(vertex) for face in solids[name].Faces())
            worst=max(worst,distance)
            if distance>1e-6: failures.append({'ray':k,'interaction':j,'solid':name,'surface_distance_mm':distance})
    return {'max_surface_distance_mm':worst,'failures':failures}

