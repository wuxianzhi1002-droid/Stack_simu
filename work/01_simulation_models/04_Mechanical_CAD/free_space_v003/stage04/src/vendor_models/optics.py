import math
from ..core import Part,Frame,wedge,cylinder,ring
from ..parameters import REVISION

def reference_flat(p):
    slope=math.tan(math.radians(p.rf_wedge_deg))
    return Part('VENDOR-10Q20-NL',REVISION,wedge(p.rf_diameter_mm,p.rf_center_thickness_mm,p.rf_wedge_deg),
       {'lower':Frame(description='Absolute relative-height datum'),
        'upper_center':Frame((0,0,p.rf_center_thickness_mm),(0,1,0),(-slope/(1+slope*slope)**.5,0,1/(1+slope*slope)**.5)),
        'rim_axis':Frame()},'catalogue_partial_interface_proxy',['Thickness treated as centre thickness; confirmation pending.'],(.24,.76,.91,.35),'vendor')

def aperture(p,hole,model,iris=False):
    od=p.iris_proxy_diameter_mm if iris else p.aperture_housing_diameter_mm
    t=p.iris_proxy_depth_mm if iris else p.aperture_proxy_housing_length_mm
    s=ring(od,p.sm1_major_diameter_mm-2,t,-t/2)
    s=s.fuse(ring(p.sm1_major_diameter_mm-1,hole,p.aperture_foil_thickness_mm,-p.aperture_foil_thickness_mm/2))
    return Part(f'VENDOR-{model}',REVISION,s,{'aperture':Frame(),'SM1_axis':Frame(status='diameter_known_axial_shoulder_pending')},
      'catalogue_partial_interface_proxy',['Aperture exact nominal; body length/shoulder position proxy. Iris blades omitted.'],(.22,.25,.28,1),'vendor',
      [{'datum':'SM1_axis','thread':'1.035-40 SM1','nominal_major_mm':p.sm1_major_diameter_mm,'representation':'axis metadata only'}])

def shutter(p):
    return Part('VENDOR-SHBH025',REVISION,ring(p.shutter_diameter_mm,p.shutter_aperture_mm,p.shutter_thickness_mm,-p.shutter_thickness_mm/2),
      {'beam_axis':Frame()},'catalogue_envelope_proxy',['Open state only. Two D1.6 holes omitted because positions unknown.'],(.3,.32,.37,1),'vendor')

def lmr(p):
    s=ring(p.lmr_proxy_outer_diameter_mm,p.lmr_optic_diameter_mm,p.lmr_proxy_depth_mm,0)
    s=s.fuse(ring(p.lmr_proxy_outer_diameter_mm,p.lmr_clear_diameter_mm,1,-1))
    return Part('VENDOR-LMR1-M',REVISION,s,{'optic_front':Frame(),'optic_axis':Frame()},
      'catalogue_partial_interface_proxy',['Optic diameter and clear aperture known; retaining lip/body exterior and post datum not confirmed.'],(.20,.22,.26,1),'vendor')

def viewport(p):
    flange=Part('VENDOR-VPZL-275DU-FLANGE',REVISION,ring(p.viewport_flange_diameter_mm,p.viewport_clear_diameter_mm,p.viewport_proxy_flange_thickness_mm),
      {'seat':Frame(),'glass_lower':Frame((0,0,p.viewport_proxy_glass_inset_mm))},'catalogue_envelope_proxy',
      ['No invented CF bolt circle, knife edge, sleeve or seal. Flange thickness and glass inset are placeholders.'],(.64,.68,.72,.55),'vendor')
    glass=Part('VENDOR-VPZL-275DU-GLASS',REVISION,cylinder(p.viewport_clear_diameter_mm,p.viewport_glass_thickness_mm),
      {'lower':Frame(),'upper':Frame((0,0,p.viewport_glass_thickness_mm))},'catalogue_envelope_proxy',
      ['Only clear zone shown; actual glass OD and seal interface unknown.'],(.3,.8,.95,.25),'vendor')
    return flange,glass
