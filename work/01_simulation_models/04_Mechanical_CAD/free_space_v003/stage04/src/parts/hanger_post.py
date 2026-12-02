from ..core import Part,Frame,cylinder
from ..parameters import REVISION

def build(p,length):
    if length<=2*p.oap_thread_depth_mm: raise ValueError('hanger too short')
    s=cylinder(p.hanger_diameter_mm,length)
    s=s.cut(cylinder(p.m4_proxy_diameter_mm,p.oap_thread_depth_mm))
    s=s.cut(cylinder(p.m4_proxy_diameter_mm,p.oap_thread_depth_mm,(0,0,length),(0,0,-1)))
    return Part('FS-HANGER-001',REVISION,s,{'lower':Frame(),'upper':Frame((0,0,length))},threads=[{'ends':'lower;upper','thread':'M4','depth_mm':p.oap_thread_depth_mm}])
