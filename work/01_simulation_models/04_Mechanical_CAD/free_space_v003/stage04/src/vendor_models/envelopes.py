from ..core import Part,Frame,box,cylinder
from ..parameters import REVISION

def source(p):
    s=box(p.source_width_mm,p.source_height_mm,p.source_depth_mm,(-p.source_width_mm/2,-p.source_height_mm/2,p.source_proxy_front_from_focus_mm-p.source_depth_mm))
    return Part('VENDOR-EQ99X-QZ-S',REVISION,s,{'plasma_proxy':Frame(status='unverified_optical_offset'),'output_axis':Frame((0,0,p.source_proxy_front_from_focus_mm),status='proxy')},
      'catalogue_envelope_proxy',['Actual mounting holes omitted. Catalogue housing only; cables/gas and optical focus offset unconfirmed.'],(.81,.79,.65,1),'vendor')

def spectrometer(p):
    s=box(p.spectrometer_width_mm,p.spectrometer_height_mm,p.spectrometer_length_mm,
      (-p.spectrometer_width_mm/2,-p.spectrometer_height_mm/2,p.spectrometer_proxy_front_setback_mm))
    return Part('VENDOR-ARYELLE400-SETUP3',REVISION,s,{'entrance_proxy':Frame(status='UNCONFIRMED_FREE_SPACE_INPUT'),
        'body_front_proxy':Frame((0,0,p.spectrometer_proxy_front_setback_mm),status='proxy')},'catalogue_envelope_proxy',
        ['Body dimensions exclude detector. Entrance-to-body position assumed; no invented flange or bolt holes.'],(.93,.61,.24,.85),'vendor')

def equipment(number,dimensions,notes):
    l,w,h=dimensions
    return Part(number,REVISION,box(l,w,h,(-l/2,-w/2,0)),{'bottom':Frame(status='envelope_only')},
       'envelope_only',notes,(.91,.59,.24,.85),'vendor')
