from ..core import Part,Frame,ring
from ..parameters import REVISION

def build(p):
    length=p.spectrometer_proxy_front_setback_mm
    return Part('FS-ENTRANCE-001',REVISION,ring(40,32,length),{'focus':Frame(),'body_front':Frame((0,0,length))},
      evidence='unresolved_proxy',notes=['Mechanical reservation only. No vendor free-space flange or relay verified.'],color=(1,.45,.1,.6))
