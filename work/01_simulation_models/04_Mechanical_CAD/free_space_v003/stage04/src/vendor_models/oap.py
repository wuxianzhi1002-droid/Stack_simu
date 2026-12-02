"""Analytic parent paraboloid cropped into an off-axis circular blank.

Local centre is (0,0,0), focus=(-EFL,0,0), outgoing collimated axis=+Z.
Local sag z=x+(x*x+y*y)/(2*EFL). Incoming +X reflects to +Z.
The exact quadratic Bezier is revolved; this is not a flat 45-degree mirror.
"""
import cadquery as cq
from ..core import Part,Frame,vec,cylinder,polar,holes,hole_frames
from ..parameters import REVISION

def build(p,efl,model):
    f=efl/2; r=efl+p.oap_diameter_mm; ztop=r*r/(4*f)
    curve=cq.Edge.makeBezier([vec((0,0,0)),vec((r/2,0,0)),vec((r,0,ztop))])
    edges=[curve,cq.Edge.makeLine((r,0,ztop),(r,0,ztop+10)),
           cq.Edge.makeLine((r,0,ztop+10),(0,0,ztop+10)),cq.Edge.makeLine((0,0,ztop+10),(0,0,0))]
    above=cq.Solid.revolve(cq.Wire.assembleEdges(edges),[],360,(0,0,0),(0,0,1)).translate((-efl,0,-f))
    back=-p.oap_back_from_optical_center_mm
    blank=cylinder(p.oap_diameter_mm,p.oap_diameter_mm+abs(back),(0,0,back))
    s=blank.cut(above)
    mounts=[polar(p.oap_mount_pcd_mm/2,p.oap_mount_clocking_deg+i*120,back) for i in range(3)]
    s=holes(s,mounts,p.oap_thread_proxy_diameter_mm,p.oap_thread_depth_mm)
    frames={'optical_center':Frame(),'focus':Frame((-efl,0,0),(0,1,0),(1,0,0)),
      'collimated_axis':Frame(), 'back':Frame((0,0,back),status='proxy_datum_pending')}
    frames.update(hole_frames(mounts,status='catalogue_PCD_clocking_pending'))
    return Part(f'VENDOR-{model}',REVISION,s,frames,'catalogue_partial_interface_proxy',
      ['Analytic paraboloid; manufacturer surface figure not reproduced.','4-40 bores use nominal major diameter; no thread helix.','Clocking vs optical direction remains provisional.'],
      (.72,.77,.84,1),'vendor',[{'pattern':'mount_1..3','thread':'4-40 UNC-2B','pitch_mm':p.thread_pitch_4_40_mm,'depth_mm':p.oap_thread_depth_mm}])

def adapter(p):
    # Circular circumscribed envelope. Actual lobes/flats omitted rather than guessed.
    s=cylinder(p.upa_envelope_diameter_mm,p.upa_thickness_mm,(0,0,-p.upa_thickness_mm))
    mounts=[polar(p.oap_mount_pcd_mm/2,p.oap_mount_clocking_deg+i*120,0) for i in range(3)]
    s=holes(s,[(x,y,-p.upa_thickness_mm-1) for x,y,_ in mounts],p.upa_clearance_hole_mm,p.upa_thickness_mm+2)
    frames={'mirror_back':Frame(),'rear':Frame((0,0,-p.upa_thickness_mm))}
    frames.update(hole_frames(mounts,status='catalogue_PCD'))
    return Part('VENDOR-UPA2-OAP',REVISION,s,frames,'catalogue_partial_interface_proxy',
       ['Only PCD and thickness represented. M4/8-32 radial holes omitted: clocking/position not yet registered.'],(.26,.29,.34,1),'vendor')
