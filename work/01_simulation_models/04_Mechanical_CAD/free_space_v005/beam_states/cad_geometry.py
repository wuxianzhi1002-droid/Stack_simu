"""Named display BReps and projected geometric-ray envelopes."""
import cadquery as cq
import numpy as np
from external_rays import unit

def vec(p): return cq.Vector(*[float(x) for x in p])
def basis(axis):
    z=unit(axis); trial=np.array((1.,0.,0.)) if abs(z[0])<.9 else np.array((0.,1.,0.))
    x=unit(trial-z*np.dot(trial,z)); return x,np.cross(z,x)
def disk(origin,normal,radius,thickness=3):
    return cq.Solid.makeCylinder(radius,thickness,vec(np.asarray(origin)-unit(normal)*thickness),vec(normal))
def plate(origin,normal,x_axis,width,height,thickness):
    return cq.Workplane(cq.Plane(vec(origin),xDir=vec(x_axis),normal=vec(normal))).box(width,height,thickness,centered=(True,True,False)).val()
def cone(a,b,ra,rb):
    a,b=np.array(a),np.array(b); d=b-a; length=float(np.linalg.norm(d))
    if length<1e-7: return None
    if abs(ra-rb)<1e-8: return cq.Solid.makeCylinder(max(ra,.001),length,vec(a),vec(unit(d)))
    return cq.Solid.makeCone(max(ra,.001),max(rb,.001),length,vec(a),vec(unit(d)))
def hull(points):
    p=sorted(set(tuple(float(x) for x in q) for q in points))
    if len(p)<3: return p
    def cross(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lower=[]; upper=[]
    for q in p:
        while len(lower)>=2 and cross(lower[-2],lower[-1],q)<=1e-12: lower.pop()
        lower.append(q)
    for q in reversed(p):
        while len(upper)>=2 and cross(upper[-2],upper[-1],q)<=1e-12: upper.pop()
        upper.append(q)
    return lower[:-1]+upper[:-1]
def ray_envelope(a,b,section_a,section_b):
    a,b=np.array(a),np.array(b); axis=unit(b-a); x,y=basis(axis)
    wires=[]
    for centre,cloud in [(a,section_a),(b,section_b)]:
        offsets=np.array(cloud)-centre
        polygon=hull([(np.dot(v,x),np.dot(v,y)) for v in offsets])
        if len(polygon)<3 or max(np.linalg.norm(v) for v in polygon)<.001:
            wires.append(cq.Wire.makeCircle(.001,vec(centre),vec(axis)))
        else:
            wires.append(cq.Wire.makePolygon([vec(centre+x*u+y*v) for u,v in polygon],close=True))
    solid=cq.Solid.makeLoft(wires,ruled=True)
    if not solid.isValid(): raise ValueError('Invalid projected ray envelope')
    return solid
def prism(q,b):
    # Trapezoidal prism with exact modeled front/back planes, finite clear aperture.
    w=b.spec_prism_width_mm; h=b.spec_prism_height_mm; t=b.spec_prism_center_thickness_mm
    a=np.deg2rad(b.spec_prism_apex_deg)
    face=cq.Workplane('YZ').polyline([(-h/2,-t/2),(h/2,-t/2),(h/2,t/2+h/2*np.tan(a)),(-h/2,t/2-h/2*np.tan(a))]).close().extrude(w/2,both=True).val()
    location=cq.Location(cq.Plane(vec(q['prism_center']),xDir=vec(-q['prism_edge']),normal=vec(q['prism_axis'])))
    return face.moved(location)
