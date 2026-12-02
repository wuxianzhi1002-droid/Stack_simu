from ..core import Part,Frame,cylinder
from ..parameters import REVISION

def build(p):
    return Part('FS-RFPAD-001',REVISION,cylinder(p.rf_contact_pad_diameter_mm,p.rf_contact_pad_length_mm),
                {'contact':Frame(),'back':Frame((0,0,p.rf_contact_pad_length_mm))},
                notes=['Nominal tangent contact only; pad material/preload pending.'],color=(0.9,0.76,0.30,1))
