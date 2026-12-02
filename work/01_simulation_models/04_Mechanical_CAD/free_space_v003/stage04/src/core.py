"""Explicit datum frames and BRep primitives; no topological face indexing."""
from dataclasses import dataclass, field
import math
import cadquery as cq

def vec(v): return v if isinstance(v,cq.Vector) else cq.Vector(*v)
def unit(v): return vec(v).normalized()
def xyz(v): return tuple(float(x) for x in vec(v).toTuple())

@dataclass(frozen=True)
class Frame:
    origin: tuple=(0.,0.,0.)
    x: tuple=(1.,0.,0.)
    z: tuple=(0.,0.,1.)
    status: str='design'
    description: str=''
    def plane(self): return cq.Plane(self.origin,xDir=self.x,normal=self.z)
    def location(self): return cq.Location(self.plane())
    def point(self,p):
        p=vec(p); x=unit(self.x); z=unit(self.z); y=z.cross(x)
        return vec(self.origin)+x*p.x+y*p.y+z*p.z
    def direction(self,d): return self.point(d)-vec(self.origin)
    def compose(self,child):
        return Frame(xyz(self.point(child.origin)),xyz(self.direction(child.x)),xyz(self.direction(child.z)),child.status,child.description)
    def to_dict(self):
        return {'origin_mm':self.origin,'x_axis':self.x,'y_axis':xyz(unit(self.z).cross(unit(self.x))), 'z_axis':self.z,'status':self.status,'description':self.description}

@dataclass
class Part:
    number: str
    revision: str
    shape: cq.Shape
    frames: dict=field(default_factory=dict)
    evidence: str='design'
    notes: list=field(default_factory=list)
    color: tuple=(0.55,0.60,0.68,1.0)
    category: str='custom'
    threads: list=field(default_factory=list)

def cylinder(diameter,height,origin=(0,0,0),axis=(0,0,1)):
    return cq.Solid.makeCylinder(diameter/2,height,vec(origin),vec(axis))

def box(l,w,h,origin=(0,0,0)):
    return cq.Solid.makeBox(l,w,h,vec(origin))

def ring(outer,inner,height,z=0):
    return cylinder(outer,height,(0,0,z)).cut(cylinder(inner,height+2,(0,0,z-1)))

def polar(radius,angle,z=0):
    a=math.radians(angle); return (radius*math.cos(a),radius*math.sin(a),z)

def holes(shape,positions,diameter,depth,direction=(0,0,1)):
    for pt in positions: shape=shape.cut(cylinder(diameter,depth,pt,direction))
    return shape

def hole_frames(positions,prefix='mount',normal=(0,0,1),status='design'):
    x=(1,0,0) if abs(normal[0])<0.9 else (0,1,0)
    return {f'{prefix}_{i+1}':Frame(tuple(pt),x,normal,status) for i,pt in enumerate(positions)}

def cut_above_plane(shape,origin,normal,extent=1000):
    tool=cq.Workplane(cq.Plane(origin,xDir=(0,1,0),normal=normal)).box(extent,extent,extent,centered=(True,True,False)).val()
    return shape.cut(tool)

def wedge(diameter,thickness,wedge_deg):
    slope=math.tan(math.radians(wedge_deg))
    body=cylinder(diameter,thickness+diameter*abs(slope))
    return cut_above_plane(body,(0,0,thickness),(-slope,0,1))

def along_axis(origin,axis,x_hint=(1,0,0),status='design'):
    z=unit(axis); x=vec(x_hint)-z*vec(x_hint).dot(z)
    if x.Length<1e-8: x=vec((0,1,0))-z*vec((0,1,0)).dot(z)
    return Frame(xyz(origin),xyz(x.normalized()),xyz(z),status)
